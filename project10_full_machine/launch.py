"""Start pinned programs through INFRA-02 and keep their results through INFRA-03.

One fresh work root holds everything of one machine run:

    <root>/programs/<program>/   a copy of each program that was needed
    <root>/<run id>/             input.json and the program's own files
    <root>/store/                the ledgered results (S.OP.STORE)
    <root>/requests/<run id>.json  the request again, outside the run folder

Nothing is ever started from the folder the programs are supplied in, so no
accepted release is written to. The pinned manifest digest decides, not the path.
Every program that a plan needs is compared with its pin, file by file, before
the work root is made.
"""

import json

from machine_exchange import Document
from machine_runner import CallerFault, Runner, call_digest, call_record
from machine_runner.paths import ORDINARY, read_ordinary
from machine_sorter import load, store
from machine_sorter.generate import registry_for

from project10_full_machine.machine import LOCAL_RUN, Launched
from project10_full_machine.places import READ_LIMIT, Supplied, exact, new_folder, separate
from project10_full_machine.registry import ConfigurationFault

LONGEST_RUN_MS = 86400000


class Native:
    """Launch real executables. An instance belongs to one run."""

    def __init__(self, programs, root, timeout_ms=60000):
        if type(timeout_ms) is not int or not 1 <= timeout_ms <= LONGEST_RUN_MS:
            raise ConfigurationFault("timeout_ms is a whole number from 1 to %d" % LONGEST_RUN_MS)
        self.programs, self.root, self.timeout_ms = exact(programs), exact(root), timeout_ms
        separate(program_folder=self.programs, work_root=self.root)
        self.supplied, self.folders, self.installed = {}, None, {}
        self.stored, self.head = {}, None

    def prepare(self, needed):
        """Judge every needed program, then make the work root. ``needed``: pinned programs."""

        for program in needed:
            if program.program not in self.supplied:
                self.supplied[program.program] = Supplied(self.programs, program)
        root = new_folder(self.root)
        self.folders = {name: root.folder(name) for name in ("programs", "requests", "store")}

    def _install(self, name):
        if name not in self.installed:
            self.installed[name] = self.supplied[name].install(self.folders["programs"])
        return self.installed[name]

    def __call__(self, program, command, bundles, container, request):
        if self.folders is None or program.program not in self.supplied:
            raise ConfigurationFault("the program %s was not prepared" % program.program)
        folder = self._install(program.program)
        call = call_record(
            approved_root=self.root, artifact_path="%s/%s_v%s" % (folder, program.program, program.artifact_version),
            artifact_version=program.artifact_version, command=command, component=program.component,
            executable_path=program.program + ".exe", interface_version=program.interface_version,
            manifest_path=folder + "/manifest.json", manifest_sha256=program.manifest_sha256,
            schema=program.schema, schema_version=program.schema_version,
        )
        runner = Runner(registry_for(container.registry, bundles[1]), [self.root])
        prepared = runner.prepare(call, request, self.timeout_ms, call_digest(call))
        run_id = prepared.run_id
        if prepared.invocation is None:
            raise ConfigurationFault("the program %s was refused: %s" % (
                program.program, [(f.kind, f.path.replace(self.root, "<root>")) for f in prepared.findings][:3]))
        self.folders["requests"].create(run_id + ".json", request)
        result = runner.execute(run_id)
        if result.status != "ok":
            message = runner.evidence(run_id)
            return Launched(run_id, result.status, "refused", None, _reason(message, result))
        kind, output = read_ordinary(prepared.invocation.work_directory + "/output.json", READ_LIMIT)
        if kind != ORDINARY or type(output) is not bytes:
            return Launched(run_id, "ok", "refused", None, "the output cannot be read")
        saved = store(
            "output", runner=runner, result=result, offered_bytes=output, expected_invocation=prepared.invocation,
            section_root=self.root + "/store", **self._container(container, program),
        )
        status = getattr(saved, "status", type(saved).__name__)
        if status != "accepted":
            return Launched(run_id, "ok", "refused", None, "store: " + status)
        self.head = saved.head
        self.stored[run_id] = (program, container, bundles[1])
        return Launched(run_id, "ok", "accepted", output)

    @staticmethod
    def _container(container, program):
        rules, architecture = program.documents()
        return {
            "rule_bytes": rules, "architecture_bytes": architecture,
            "rules_sha256": container.rules_sha256, "architecture_sha256": container.architecture_sha256,
        }

    def reload(self, stage):
        """The stored bytes of one completed stage, through the ledger."""

        program, container, bundle = self.stored[stage.run.run_id]
        found = load(program_ruleset(container), bundle, stage.run.run_id, self.root + "/store", trusted_head=self.head)
        return found.document if getattr(found, "status", "") == "accepted" else None


def program_ruleset(container):
    return container.index["ruleset_id"]


def _reason(message, result):
    """The first located error of the program's own error report."""

    if message is None:
        return result.status
    try:
        first = json.loads(message)["payload"]["errors"][0]
        return "%s at %s: %s" % (result.status, first["location"], first["message"])
    except (ValueError, KeyError, IndexError, TypeError):
        return result.status
