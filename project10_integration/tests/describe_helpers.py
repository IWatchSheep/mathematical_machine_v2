"""Test-only helpers for native P01.describe with two n = 4 witnesses. Not production code.

The approved executable is never launched. Every process is a recorder, and
``guarded_process`` refuses any other start. The expected bytes are the frozen data
of p01_describe_design. They are not computed from the binding.
"""

import hashlib
import json
from pathlib import Path
from unittest import mock

from machine_runner import call_record
from machine_runner import core as runner_core

from project10_integration import real_pins as pins, run_machine
from project10_integration.tests import count_helpers, real_helpers
from project10_integration.tests.real_helpers import OK, ROOT, Site, digest, padded

DESIGN = Path(ROOT) / "project10_integration" / "p01_describe_design"
DATA = DESIGN / "data"
NAMES = ("n4_cut2", "comp_31")
COUNTS = ("n1", "n4", "n6", "n12")
SIX = COUNTS + NAMES
FILES = {"n4_cut2": "describe_n4_cut2", "comp_31": "describe_comp_31"}
FOLDERS = {
    "n1": "p01-n1", "n4": "p01-n4", "n6": "p01-n6", "n12": "p01-n12",
    "n4_cut2": "p01-describe-n4-cut2", "comp_31": "p01-describe-comp-31",
}
DESCRIBE = ("P01", "describe", "real")
COUNT = ("P01", "count", "real")


def data(name):
    return (DATA / name).read_bytes()


REQUEST = {name: data(FILES[name] + ".request.json") for name in NAMES}
RESULT = {name: data(FILES[name] + ".result.json") for name in NAMES}
PLANS = {
    "D02": data("D02.MachineRequest.json"), "D03": data("D03.subset.MachineRequest.json"),
    **real_helpers.REQUESTS,
}
REPORTS = {
    "D02": data("D02.MachineReport.standin.json"),
    "D03": data("D03.subset.MachineReport.standin.json"),
}
N4 = count_helpers.DOCS[4]
# Taken when this file is loaded. Site changes the pin for its synthetic program.
APPROVED_PROGRAM = "97111f0350e86a87c14ba92860c073c260db49d7341be5b9c640cbec8330a9ee"
UNEXPECTED_STARTS = []
_real_process = runner_core.run_process


def other(name):
    return NAMES[1 - NAMES.index(name)]


def case_of(name):
    """The approved record of any of the six cases."""

    if name in NAMES:
        return pins.approved_describe_case(name)
    return pins.approved_case(name)


def count_doc(name):
    return count_helpers.DOCS[int(name[1:])]


def guarded_process(executable, *_args, **_kwargs):
    """Fail closed. No test may reach the process function without a recorder."""

    UNEXPECTED_STARTS.append(str(executable))
    raise AssertionError("a process start without a recorder: " + str(executable))


def stand_in_process(executable, *args, **kwargs):
    """The real process function, for a compiled stand-in only."""

    found = hashlib.sha256(Path(executable).read_bytes()).hexdigest()
    if found == APPROVED_PROGRAM:
        return guarded_process(executable)
    return _real_process(executable, *args, **kwargs)


def canonical(document):
    return json.dumps(
        document, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")


def changed(name, act):
    """The correct result of a case with a changed payload, canonical again."""

    document = json.loads(RESULT[name])
    act(document["payload"])
    return canonical(document)


def call_like(call, **changes):
    fields = {name: getattr(call, name) for name in (
        "approved_root", "artifact_path", "artifact_version", "command", "component",
        "executable_path", "interface_version", "manifest_path", "manifest_sha256",
        "schema", "schema_version",
    )}
    return call_record(**{**fields, **changes})


def case_keys(name):
    """The configuration keys that belong to one case."""

    if name in NAMES:
        return {
            "availability": {DESCRIBE: "integrated"}, "describe_case": name,
            "describe_request_bytes": REQUEST[name], **N4.keys(),
        }
    doc = count_doc(name)
    return {"availability": {COUNT: "integrated"}, "count_request_bytes": doc.request, **doc.keys()}


class CaseSite(Site):
    """A disposable site for one of the six cases.

    ``tail`` is the place of the section root below the base. Without it, the store
    is the named folder of the case.
    """

    def __init__(self, name, tail=None, length=None, **options):
        super().__init__(**options)
        self.name = name
        self.argv = []
        tail = "/%s/section" % FOLDERS[name] if tail is None else tail
        base = self.base.as_posix()
        self.place(base + tail if length is None else padded(base, length, tail))

    def place(self, section):
        self.section = Path(section)
        self.section.mkdir(parents=True, exist_ok=True)
        self.anchor = self.section.parent / "anchor.json"

    def config(self, **changes):
        config = {
            key: value for key, value in super().config().items()
            if not key.startswith("p01_n6") and key not in ("availability", "count_request_bytes")
        }
        return {**config, **case_keys(self.name), **changes}

    def recorder(self, result=OK, output=None, raises=None):
        body = output
        if body is None:
            body = RESULT[self.name] if self.name in NAMES else count_doc(self.name).result

        def replaced(executable, argv, work, timeout):
            self.launches.append(executable)
            self.argv.append((list(argv[1:]), Path(argv[3]).read_bytes(), timeout))
            if raises is not None:
                raise raises
            if body is not False:
                Path(argv[-1]).write_bytes(body)
            return result
        return mock.patch.object(runner_core, "run_process", replaced)

    def run(self, scope=None, result=OK, output=None, raises=None, **changes):
        """``output`` None is the correct one, False is no file."""

        scope = scope or ("D03" if self.name in NAMES else "R03")
        with self.recorder(result, output, raises):
            return run_machine(PLANS.get(scope, scope), self.config(**changes))

    def files(self):
        """Section bytes by relative name, and the anchor."""

        found = {
            path.relative_to(self.section).as_posix(): path.read_bytes()
            for path in self.section.rglob("*") if path.is_file()
        }
        if self.anchor.is_file():
            found["anchor.json"] = self.anchor.read_bytes()
        return found

    def entries(self):
        return sum(name.startswith("ledger/") for name in self.files())


__all__ = (
    "APPROVED_PROGRAM", "COUNT", "COUNTS", "DATA", "DESCRIBE", "DESIGN", "FILES", "FOLDERS", "N4",
    "NAMES", "PLANS", "REPORTS", "REQUEST", "RESULT", "SIX", "UNEXPECTED_STARTS", "CaseSite",
    "call_like", "canonical", "case_of", "changed", "count_doc", "digest", "guarded_process",
    "other", "stand_in_process",
)
