"""Test-only helpers for the real P01.count binding. Not production code.

The approved executable is never launched. Most tests replace the runner's
process function with a recorder. A few compile a harmless C stand-in. Unless a
test says otherwise, the installation is synthetic: the same 26 names and 4
directories with small contents, and only the installed digests are patched.
"""

import contextlib
import hashlib
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from machine_exchange import encode_document, incoming, tagged
from machine_runner import core as runner_core
from machine_runner.process import Outcome
from machine_sorter.schemas import (
    CONTRIBUTORS_ID, CONTRIBUTORS_VERSION, LEDGER_ID, LEDGER_VERSION,
    contributor_schema, ledger_schema,
)
from machine_sorter.store import StoreOutcome, verify_ledger_snapshot

from project10_integration import real_config, real_count, real_pins as pins
from project10_integration.tests.helpers import ROOT, read_data

DESIGN = Path(ROOT) / "project10_integration" / "p01_binding_design"
CONTAINER = Path(ROOT) / "project01_ordered_units" / "integration_design" / "data"
INSTALLED = Path(ROOT) / "dist" / "project01" / "v1.0.0"
STANDIN = b"a" * 32


def digest(data):
    return hashlib.sha256(data).hexdigest()


def design_data(name):
    return (DESIGN / "data" / name).read_bytes()


REQUEST = design_data("count_n6.request.json")
RESULT = design_data("count_n6.result.json")
RULES = (CONTAINER / "p01.n6.rules.json").read_bytes()
ARCHITECTURE = (CONTAINER / "p01.n6.architecture.json").read_bytes()
REQUESTS = {
    "R02": design_data("R02.MachineRequest.json"),
    "R03": design_data("R03.subset.MachineRequest.json"),
}
SUCCESS = {
    "R02": design_data("R02.MachineReport.standin.json"),
    "R03": design_data("R03.subset.MachineReport.standin.json"),
}
REAL_KEY = ("P01", "count", "real")


def negative(scope, case):
    names = list((DESIGN / "negative").glob("%s.%s.MachineReport.standin.json" % (scope, case)))
    if len(names) != 1:
        raise AssertionError("one pinned report for " + scope + " " + case)
    return names[0].read_bytes()


OK = Outcome(False, False, False, 0, False, False, False)


def outcome(start_failed=False, timed_out=False, signaled=False, exit_code=0):
    return Outcome(start_failed, timed_out, signaled, exit_code, False, False, False)


def error_document():
    return encode_document(incoming(
        runner_core.ERROR_SCHEMA, runner_core.ERROR_SCHEMA_VERSION,
        tagged("ErrorReport", {"errors": (tagged("Error", {
            "category": "input", "kind": "k", "message": "m", "location": "l",
        }),)}),
    ), runner_core._error_registry())


def synthetic_names():
    """25 artifact names in the approved directory shape."""

    names = ["project01.exe"]
    for number in (1, 4, 6, 12):
        for kind in ("rules", "architecture"):
            names.append("_internal/integration_design/data/p01.n%d.%s.json" % (number, kind))
    names += ["_internal/part%02d.bin" % index for index in range(16)]
    return sorted(names)


def folder_digest(rows):
    return digest(json.dumps(
        [{"path": n, "sha256": s, "size": z} for n, s, z in rows],
        sort_keys=True, separators=(",", ":"),
    ).encode("utf-8"))


def synthetic_install(version_root, executable=b"synthetic stand-in, not a program\n"):
    """Write the synthetic installation and return the pins that describe it."""

    rows = []
    for name in synthetic_names():
        body = executable if name == "project01.exe" else ("synthetic " + name).encode()
        path = version_root / pins.ARTIFACT_FOLDER / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(body)
        rows.append((name, digest(body), len(body)))
    os.chmod(version_root / pins.ARTIFACT_FOLDER / "project01.exe", 0o755)
    manifest = json.dumps({
        "artifact_version": "1.0.0", "build_recipe": "synthetic", "bundled": [],
        "component": "P01",
        "files": [{"path": n, "sha256": s, "size": z} for n, s, z in rows],
        "interface_version": "1.0.0", "packaging_tool_version": "none",
        "python_version": "synthetic", "source_commit": "0" * 64,
        "verification_results": "synthetic",
    }, sort_keys=True, separators=(",", ":")).encode("utf-8")
    (version_root / "manifest.json").write_bytes(manifest)
    program = next(row for row in rows if row[0] == "project01.exe")
    return {
        "MANIFEST_SHA256": digest(manifest), "MANIFEST_SIZE": len(manifest),
        "FOLDER_SHA256": folder_digest(rows),
        "EXECUTABLE_SHA256": program[1], "EXECUTABLE_SIZE": program[2],
    }


def padded(base, length, tail):
    """``base`` extended to exactly ``length`` with segments of at most 80."""

    room = length - len(base) - len(tail)
    if room < 2:
        raise unittest.SkipTest("the temporary directory is too long for this case")
    text = base
    while room:
        size = min(room - 1, 80)
        if room - 1 - size == 1:
            size -= 1
        text += "/" + "s" * size
        room -= size + 1
    return text + tail


class Site:
    """One disposable work root, section root, and anchor."""

    def __init__(self, genuine=False, executable=None, work_length=None, section_length=None):
        self.base = Path(tempfile.mkdtemp(prefix="p38"))
        self.work = self.base / "dist"
        if work_length is not None:
            self.work = Path(padded(self.base.as_posix(), work_length, "/dist"))
        self.version = self.work / "project01" / "v1.0.0"
        self.section = self.base / "sec"
        if section_length is not None:
            self.section = Path(padded(self.base.as_posix(), section_length, "/sec"))
        self.section.mkdir(parents=True)
        self.anchor = self.base / "held" / "anchor.json"
        self.anchor.parent.mkdir()
        self.launches = []
        self._patches = []
        if genuine:
            shutil.copytree(INSTALLED, self.version)
        else:
            options = {} if executable is None else {"executable": executable}
            changed = synthetic_install(self.version, **options)
            self._patches.append(mock.patch.multiple(pins, **changed))
        for patch in self._patches:
            patch.start()

    def close(self):
        for patch in reversed(self._patches):
            patch.stop()
        shutil.rmtree(self.base, ignore_errors=True)

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.close()

    @property
    def executable(self):
        return self.version / pins.ARTIFACT_FOLDER / "project01.exe"

    def config(self, **changes):
        config = {
            "mode": "real", "availability": {REAL_KEY: "integrated"}, "timeout_ms": 8000,
            "work_root": self.work.as_posix(), "section_root": self.section.as_posix(),
            "anchor_path": self.anchor.as_posix(), "reserved_roots": (),
            "coordinator_rule_bytes": read_data("p10.coordinator.rules.json"),
            "coordinator_architecture_bytes": read_data("p10.coordinator.architecture.json"),
            "inventory_bytes": read_data("p10.planned-inventory.json"),
            "p01_n6_rule_bytes": RULES, "p01_n6_architecture_bytes": ARCHITECTURE,
            "count_request_bytes": REQUEST,
        }
        config.update(changes)
        return config

    def recorder(self, result=OK, output=RESULT, raises=None):
        def replaced(executable, argv, work, timeout):
            self.launches.append(executable)
            if raises is not None:
                raise raises
            if output is not None:
                Path(argv[-1]).write_bytes(output)
            return result
        return mock.patch.object(runner_core, "run_process", replaced)

    def run(self, scope="R02", result=OK, output=RESULT, raises=None, **changes):
        from project10_integration import run_machine
        with self.recorder(result, output, raises):
            return run_machine(REQUESTS.get(scope, scope), self.config(**changes))

    def tree(self):
        """Every name below the base, without following links, and file bytes."""

        found = {}
        stack = [str(self.base)]
        while stack:
            with os.scandir(stack.pop()) as entries:
                for entry in entries:
                    # The cached entry can be stale on Windows. lstat is not.
                    state = os.lstat(entry.path)
                    plain = not entry.is_symlink() and not entry.is_junction()
                    body = None
                    if plain and entry.is_dir():
                        stack.append(entry.path)
                    elif plain and entry.is_file():
                        body = Path(entry.path).read_bytes()
                    found[entry.path] = (state.st_mode, state.st_mtime_ns, body)
        return found

    def files(self):
        """Section, ledger, and anchor bytes."""

        found = {}
        for folder in (self.section, self.anchor.parent):
            for path in folder.rglob("*"):
                if path.is_file():
                    found[path.relative_to(self.base).as_posix()] = path.read_bytes()
        return found

    def runs(self):
        return [p for p in self.work.iterdir() if p.name != "project01"]

    def view(self):
        return real_config.p01_n6_container_view(RULES, ARCHITECTURE)


@contextlib.contextmanager
def store_seam(side, act):
    """Replace one STORE call. ``act(real_store, kwargs)`` gives its outcome."""

    real_store = real_count.store

    def replaced(kind, **kwargs):
        if kind != side:
            return real_store(kind, **kwargs)
        return act(lambda **changes: real_store(kind, **{**kwargs, **changes}), kwargs)
    with mock.patch.object(real_count, "store", replaced):
        yield


def after_execute(act):
    """Run ``act(work_directory)`` after the accepted execute returned."""

    from machine_runner import Runner
    real_execute = Runner.execute

    def replaced(self, run_id):
        result = real_execute(self, run_id)
        act(Path(result.work_directory))
        return result
    return mock.patch.object(Runner, "execute", replaced)


def before_execute(act):
    from machine_runner import Runner
    real_execute = Runner.execute

    def replaced(self, run_id):
        act(Path(self._invocations[run_id].work_directory))
        return real_execute(self, run_id)
    return mock.patch.object(Runner, "execute", replaced)


def forge(section, stored, change, sibling=None):
    """Rewrite the newest entry coherently, as a faulty store could."""

    section = str(section).replace("\\", "/")
    row = dict(verify_ledger_snapshot(section)[str(stored.seq) + ".json"][3])
    old = row["path"]
    row.update(change)
    row = {key: value for key, value in row.items() if value is not None}
    row["path"] = "sections/%s/%s/%s.json" % (
        row["ruleset_id"], row["bundle"], row["instance_id"])
    if row["path"] != old:
        os.makedirs(os.path.dirname(section + "/" + row["path"]), exist_ok=True)
        os.replace(section + "/" + old, section + "/" + row["path"])
    if sibling is not None:
        body = encode_document(incoming(
            CONTRIBUTORS_ID, CONTRIBUTORS_VERSION, tagged("ContributorList", {
                "contributors": (tagged("Contributor", {
                    "contributor_index": 1, "kind": "fixture", "seq": stored.seq,
                }),)})), contributor_schema())
        Path(section + "/ledger/%d.contributors.json" % stored.seq).write_bytes(body)
        if sibling == "recorded":
            row["contributors_sha256"] = digest(body)
    data = encode_document(
        incoming(LEDGER_ID, LEDGER_VERSION, tagged("SectionRecord", row)), ledger_schema())
    if type(data) is not bytes:
        raise AssertionError("the ledger schema refused " + repr(change))
    Path(section + "/ledger/%d.json" % stored.seq).write_bytes(data)
    return StoreOutcome(
        "accepted", seq=stored.seq, sha256=stored.sha256, size=stored.size, head=digest(data))


def anchor_bytes(seq, head):
    return ('{"head":"%s","seq":%d}\n' % (head, seq)).encode()


def fake_accepted():
    return SimpleNamespace(status="accepted")
