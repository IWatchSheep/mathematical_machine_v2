"""The four permanent entry points of progressive verification. ED-16, ED-68-7 to ED-68-10.

    verify_component(component_id)   the component's own tests
    verify_connection(edge_id)       one approved DATA edge
    verify_integrated()              what is integrated, with everything accepted before it
    verify_complete()                the complete permanent suite, and the state of every gate

These are library functions. They return records and print nothing. A test that passed,
one that was skipped, and a check that does not apply yet are three different things. A
pending gate is never a pass, and a passing test is not a proof. Nothing here starts the
accepted executable: native evidence is recorded separately, and only compared here.
"""

import hashlib
import json
import os
import re
import subprocess
import sys
import unittest
from collections import Counter, namedtuple
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from project10_integration import real_pins as pins

ROOT = Path(__file__).resolve().parent.parent
INVENTORY = Path(__file__).resolve().parent / "design" / "data" / "p10.planned-inventory.json"

PASSED, FAILED, PENDING = "passed", "failed", "pending"

# ``tests`` is None, or a TestRecord. ``pending`` names what could not be checked and why.
# ``source``, ``evidence``, and ``gaps`` belong to the gate record. ED-70-9.
Record = namedtuple("Record", (
    "entry_point", "subject", "state", "tests", "identity", "pending", "source", "evidence", "gaps",
))
# The first numbers are counts of tests. ``failed`` includes an unexpected success.
# ``outcomes`` names every test with its one outcome. ED-70-8. ``fixtures`` has the set-up
# and the ending of a class or module when one was skipped or failed. ED-71-3.
TestRecord = namedtuple("TestRecord", (
    "discovered", "ran", "passed", "skipped", "failed", "skips", "failures",
    "expected_failures", "unexpected_successes", "not_run", "outcomes", "fixtures",
), defaults=((),))

COMPONENT_TESTS = {"P01": ("project01_ordered_units.tests",)}
INFRASTRUCTURE_TESTS = ("machine_exchange.tests", "machine_runner.tests", "machine_sorter.tests")
COORDINATOR_TESTS = ("project10_integration.tests",)
PACKAGES = (
    "project01_ordered_units", "machine_exchange", "machine_runner", "machine_sorter",
    "project10_integration",
)
# Recorded native runs: folder in review/, digest of all its files, digest of the code
# that made it if that was recorded, accepted by the Author, launches of each case.
EVIDENCE = (
    ("native_39",
     "4440e4f1bb538ad877cdaa6ebe7a076cb7ab36075634b3484aa97dcf9b1036d7",
     None, True, (("n6", 2),)),
    ("native_50",
     "7f956c0a2fff893e3d4e69dca2e085133eaef9137909ec73b69a79bc1ddc9f40",
     None, True, (("n1", 2), ("n4", 2), ("n12", 2))),
    ("native_63",
     "e2a992dcd335eaa544416ae1bf7cf8bae92d79a7291e052aec4d99eac32f8e91",
     None, True, (("n4_cut2", 2), ("comp_31", 2))),
    ("native_69",
     "c301182330b0fb5544798267f946d899252365eff4919dca7578a30696d5d7a6",
     "2bc99b6a9085c483ee375fdb05349f2e52dc59eafd20030499953eae8cf7d2fd", True, (
         ("equal_n6", 2), ("equal_n4_d3", 2), ("refine_n4", 2), ("joinmeet_n12", 2),
         ("n1", 1), ("n4", 1), ("n6", 1), ("n12", 1), ("n4_cut2", 1), ("comp_31", 1))),
    ("native_72",
     "7a72982be653151da145e2a10f48493df7cf393a0871b635535231d389a05ef9",
     "5638f9d4e462823cf74d9615d90cc1c4b58e810a4c14dddc80f1a101b8de9bb9", True, (
         ("n1", 1), ("n4", 1), ("n6", 1), ("n12", 1), ("n4_cut2", 1), ("comp_31", 1),
         ("equal_n6", 1), ("equal_n4_d3", 1), ("refine_n4", 1), ("joinmeet_n12", 1))),
)
GAPS = (
    "E-D.5: the report of PROJECT-10 names no producer and no input digest",
    "a second environment: one call of this function shows one computer only",
)
_UNAVAILABLE = "PROJECT-%s is not started in this repository. It has no accepted artifact."


def _inventory():
    body = INVENTORY.read_bytes()
    if hashlib.sha256(body).hexdigest() != pins.INVENTORY_SHA256:
        raise ValueError("planned inventory not approved")
    return json.loads(body)


def _cases(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite):
            yield from _cases(item)
        else:
            yield item


def discover(packages):
    """Test identifiers by class. A module that cannot be loaded is an error."""

    found = {}
    for package in packages:
        folder = ROOT.joinpath(*package.split("."))
        for path in sorted(folder.glob("test_*.py")):
            module = package + "." + path.stem
            for case in _cases(unittest.defaultTestLoader.loadTestsFromName(module)):
                if type(case).__module__ == "unittest.loader":
                    raise ValueError("test module cannot be loaded: " + module)
                # Some accepted modules import a test class of another one. Once is enough.
                found.setdefault(type(case).__module__ + "." + type(case).__qualname__, {})[case.id()] = None
    return {name: list(ids) for name, ids in found.items()}


# One test has exactly one of these outcomes. Only the first one is a pass. ED-70-8.
OUTCOMES = ("passed", "skipped", "expected-failure", "unexpected-success", "failed")
NOT_RUN = "not-run"

_CHILD = """
import json, os, sys, unittest
channel = os.dup(1)
os.dup2(2, 1)
tests, started, others = {}, [], []
ORDER = ("failed", "unexpected-success", "skipped", "expected-failure", "passed")

class Result(unittest.TextTestResult):
    def note(self, test, outcome, text=""):
        case = getattr(test, "test_case", test)
        text = str(text)[-2000:]
        if not isinstance(case, unittest.TestCase):
            others.append([str(test), outcome, text])
            return
        old = tests.get(case.id())
        if old is None or ORDER.index(outcome) < ORDER.index(old[0]):
            tests[case.id()] = [outcome, text]
    def startTest(self, test):
        started.append(test.id())
        super().startTest(test)
    def addSuccess(self, test):
        super().addSuccess(test)
        self.note(test, "passed")
    def addError(self, test, err):
        super().addError(test, err)
        self.note(test, "failed", self.errors[-1][1])
    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.note(test, "failed", self.failures[-1][1])
    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.note(test, "skipped", reason)
    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self.note(test, "expected-failure", self.expectedFailures[-1][1])
    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self.note(test, "unexpected-success", "unexpected success")
    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is not None:
            self.note(test, "failed", str(subtest) + " " + repr(err[1]))

suite = unittest.defaultTestLoader.loadTestsFromNames(json.load(sys.stdin))
unittest.TextTestRunner(stream=sys.stderr, verbosity=0, resultclass=Result).run(suite)
answer = {"tests": [[name, *row] for name, row in tests.items()], "started": started, "others": others}
with os.fdopen(channel, "w", encoding="utf-8") as out:
    json.dump(answer, out)
"""


def _rows_ok(rows):
    return type(rows) is list and all(
        type(row) is list and len(row) == 3 and all(type(value) is str for value in row)
        and row[1] in OUTCOMES for row in rows
    )


_EVENT = re.compile(r"(setUp|tearDown)(Class|Module) \((.+)\)")


def _holders(ids):
    """The class of these tests, and its module. Discovery has loaded the module."""

    owner = ids[0].rpartition(".")[0]
    module = owner.rpartition(".")[0]
    while module and module not in sys.modules and "." in module:
        module = module.rpartition(".")[0]
    return {"Class": owner, "Module": module if module in sys.modules else owner.rpartition(".")[0]}


def class_outcomes(ids, returncode, stdout, stderr):
    """``({test: (outcome, text)}, started, events)`` of one process. ED-70-8, ED-71-3.

    A process that did not end with 0, or whose answer is not exact, proves nothing.
    An event is ``(name, outcome, text)``: the set-up or the ending of the class or its
    module, or the process itself. It never changes the outcome of a test that ran.
    """

    def nothing(why):
        text = "%s\n%s" % (why, stderr[-2000:])
        return {name: (NOT_RUN, why) for name in ids}, 0, [(ids[0], "failed", text)]

    if returncode != 0:
        return nothing("the test process ended with %d" % returncode)
    try:
        answer = json.loads(stdout)
    except (ValueError, RecursionError):
        return nothing("the test process gave no answer")
    if type(answer) is not dict or set(answer) != {"tests", "started", "others"}:
        return nothing("the answer of the test process is malformed")
    tests, started, others = answer["tests"], answer["started"], answer["others"]
    if (
        not _rows_ok(tests) or not _rows_ok(others) or type(started) is not list
        or any(type(name) is not str for name in started)
    ):
        return nothing("the answer of the test process is malformed")
    names = [row[0] for row in tests]
    if (
        len(set(names)) != len(names) or sorted(names) != sorted(started)
        or not set(names) <= set(ids)
    ):
        return nothing("the tests that ran are not the tests that were asked for")
    found = {name: (outcome, text) for name, outcome, text in tests}
    holders, set_up = _holders(ids), {"skipped": [], "failed": []}
    for name, outcome, text in others:
        event = _EVENT.fullmatch(name)
        if event is None or outcome not in set_up or event[3] != holders[event[2]]:
            return nothing("the test process reported an event of something else: " + name)
        if event[1] == "setUp":
            if started:
                return nothing("tests ran although this was not done: " + name)
            set_up[outcome].append(text)
    # Only a set-up that was skipped explains a test that is missing. ED-71-4.
    explained = set_up["skipped"] and not set_up["failed"]
    for name in ids:
        if name not in found:
            found[name] = ("skipped", set_up["skipped"][0]) if explained else (NOT_RUN, "it did not run")
    return found, len(started), [tuple(row) for row in others]


def _run_class(ids):
    """One test class in a fresh process. A process that dies is a failure, not a gap."""

    done = subprocess.run(
        [sys.executable, "-B", "-c", _CHILD], input=json.dumps(ids), cwd=ROOT, text=True,
        capture_output=True, encoding="utf-8", errors="replace",
        env={**os.environ, "PYTHONPATH": str(ROOT), "PYTHONDONTWRITEBYTECODE": "1"},
    )
    return class_outcomes(ids, done.returncode, done.stdout, done.stderr)


def run_tests(packages, workers=None):
    """Every discovered test, each class in its own process."""

    classes = discover(packages)
    with ThreadPoolExecutor(workers or max(1, (os.cpu_count() or 2) - 2)) as pool:
        results = list(pool.map(_run_class, classes.values()))
    outcomes = {name: row for found, _started, _events in results for name, row in found.items()}
    events = [row for _found, _started, rows in results for row in rows]
    named = {kind: sorted((name, text) for name, (outcome, text) in outcomes.items() if outcome == kind)
             for kind in OUTCOMES + (NOT_RUN,)}
    failed = sorted(named["failed"] + named["unexpected-success"])
    return TestRecord(
        sum(map(len, classes.values())), sum(started for _found, started, _events in results),
        len(named["passed"]), len(named["skipped"]), len(failed), named["skipped"],
        sorted(failed + [(name, text) for name, outcome, text in events if outcome == "failed"]),
        named["expected-failure"], named["unexpected-success"],
        [name for name, _text in named[NOT_RUN]],
        {name: outcome for name, (outcome, _text) in sorted(outcomes.items())},
        sorted(row for row in events if _EVENT.fullmatch(row[0])),
    )


def _unproved(tests):
    """Skipped tests, expected failures, and a set-up or ending that was skipped.

    They are no passes, so the gate stays open.
    """

    return tuple("%s: skipped, %s" % row for row in tests.skips) + tuple(
        "%s: expected failure" % name for name, _text in tests.expected_failures) + tuple(
        "%s: skipped, %s" % (name, text) for name, outcome, text in tests.fixtures
        if outcome == "skipped")


def _state(tests, pending=()):
    accounted = tests.passed + tests.skipped + tests.failed + len(tests.expected_failures)
    if (
        tests.failures or tests.failed or tests.not_run or tests.unexpected_successes
        or not tests.discovered or accounted != tests.discovered
    ):
        return FAILED
    return PENDING if pending or _unproved(tests) else PASSED


def _system():
    """The system in words, read without starting a process. ED-71-5.

    ``platform.platform()`` starts one on Linux when it is asked for the first time.
    """

    if hasattr(os, "uname"):
        found = os.uname()
        return " ".join((found.sysname, found.release, found.machine))
    version = sys.getwindowsversion()
    return "Windows %d.%d.%d, %d bit" % (
        version.major, version.minor, version.build, 64 if sys.maxsize > 2 ** 32 else 32)


def source_identity(packages=PACKAGES):
    """The digest of every file of the five packages, and where it was checked. ED-70-9."""

    files = {}
    for package in packages:
        for path in sorted((ROOT / package).rglob("*")):
            if path.is_file() and "__pycache__" not in path.parts:
                files[path.relative_to(ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return {
        "files": files, "sha256": _tree_digest(files), "python": sys.version.split()[0],
        "system": _system(),
    }


def _tree_digest(files):
    return hashlib.sha256("".join(
        "%s %s\n" % (files[name], name) for name in sorted(files)).encode("utf-8")).hexdigest()


def run_source():
    """The digest of the code that a run of the coordinator uses."""

    return _tree_digest({
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in (ROOT / "project10_integration").glob("*.py")
        if path.name not in ("verification.py", "demo.py")
    })


def native_evidence():
    """Every recorded native run: absent, verified, or changed. Nothing is started. ED-70-9.

    ``verified`` means that the record is the pinned one and that its outputs are the
    pinned outputs. Whether the program really ran rests on the record itself.
    """

    wanted = {case.result_sha256: case.name for case in _all_cases()}
    rows = []
    for name, digest, source, accepted, launches in EVIDENCE:
        folder = ROOT / "review" / name
        state, found = "absent", Counter()
        if folder.is_dir():
            files = {path.relative_to(folder).as_posix(): path.read_bytes()
                     for path in folder.rglob("*") if path.is_file()}
            hashes = {path: hashlib.sha256(body).hexdigest() for path, body in files.items()}
            found.update(wanted[value] for path, value in hashes.items()
                         if path.rpartition("/")[2] == "output.json" and value in wanted)
            exact = _tree_digest(hashes) == digest and dict(found) == dict(launches)
            state = "verified" if exact else "changed"
        rows.append({
            "record": name, "state": state, "sha256": digest, "accepted": accepted,
            "run_source": source, "launches": dict(launches),
        })
    return tuple(rows)


def _evidence_gaps(rows):
    gaps = ["%s: the native record is not on this computer" % row["record"]
            for row in rows if row["state"] == "absent"]
    gaps += ["%s: this native record is not accepted yet" % row["record"]
             for row in rows if not row["accepted"]]
    if run_source() not in [row["run_source"] for row in rows if row["state"] == "verified"]:
        gaps.append("no recorded native run was made with the present source")
    return tuple(gaps)


def _checked(entry_point, subject, packages, workers, pending=(), native=True):
    """Run the tests and make the gate record. ED-70-9."""

    before = source_identity()
    tests = run_tests(packages, workers)
    evidence = native_evidence() if native else ()
    gaps = GAPS + _evidence_gaps(evidence) if native else ()
    state = _state(tests, tuple(pending) + gaps)
    if source_identity() != before or any(row["state"] == "changed" for row in evidence):
        state = FAILED
    return Record(
        entry_point, subject, state, tests, _p01_identity(), tuple(pending) + _unproved(tests),
        before, evidence, gaps,
    )


def _all_cases():
    cases = [pins.approved_case(name) for name in pins.CASE_NAMES]
    cases += [pins.approved_describe_case(name) for name in pins.DESCRIBE_CASE_NAMES]
    return cases + [pins.approved_table_case(name) for name in pins.TABLE_CASE_NAMES]


def _p01_identity():
    """The exact artifact, its interface, and the approved rule pins of every case."""

    return {
        "component": pins.COMPONENT, "artifact_version": pins.ARTIFACT_VERSION,
        "interface_version": pins.COMPONENT_INTERFACE_VERSION,
        "manifest_sha256": pins.MANIFEST_SHA256, "executable_sha256": pins.EXECUTABLE_SHA256,
        "cases": {case.name: {
            "command": pins.operation_of(case).command, "rules_sha256": case.rules_sha256,
            "architecture_sha256": case.architecture_sha256,
        } for case in _all_cases()},
    }


def verify_component(component_id, workers=None):
    """The component's own mathematical tests, or pending when it does not exist yet."""

    known = {"P%02d" % number for number in range(1, 10)}
    if type(component_id) is not str or component_id not in known:
        raise ValueError("unknown component")
    if component_id not in COMPONENT_TESTS:
        reason = _UNAVAILABLE % component_id[1:]
        return Record(
            "verify_component", component_id, PENDING, None, None, (reason,), None, (), ())
    return _checked(
        "verify_component", component_id, COMPONENT_TESTS[component_id], workers, native=False)


def verify_connection(edge_id):
    """One carrying DATA edge. Both of its components must exist first. ED-68-9."""

    rows = [row for row in _inventory()["carrying_edges"] if row["edge_id"] == edge_id]
    if len(rows) != 1:
        raise ValueError("unknown carrying edge")
    missing = sorted({rows[0][side + "_component"] for side in ("producer", "consumer")}
                     - set(COMPONENT_TESTS))
    if not missing:
        # Reached only when a later project is integrated without its connection tests.
        reason = ("both components exist, and no connection test is registered",)
    else:
        reason = tuple(_UNAVAILABLE % name[1:] for name in missing)
    return Record("verify_connection", edge_id, PENDING, None, rows[0], reason, None, (), ())


def _connections():
    return tuple(verify_connection(row["edge_id"]) for row in _inventory()["carrying_edges"])


def verify_integrated(workers=None):
    """The integrated component, the infrastructure below it, and its invocation tests."""

    packages = COMPONENT_TESTS["P01"] + INFRASTRUCTURE_TESTS + COORDINATOR_TESTS
    return _checked("verify_integrated", "P01", packages, workers, tuple(
        "%s: %s" % (record.subject, " ".join(record.pending)) for record in _connections()))


# README F.6 and F.8, item by item. None of them can hold today. ED-68-10.
GATES = (
    ("F.6 A", "after PROJECT-02"), ("F.6 B", "after PROJECT-04"), ("F.6 C", "after PROJECT-06"),
    ("F.6 D", "after PROJECT-08"), ("F.6 E", "after PROJECT-09"),
    ("F.6 F", "the complete report for the master example, after PROJECT-10"),
    ("F.8 1", "all ten components accepted and published"),
    ("F.8 1a", "an accepted, frozen executable of every component"),
    ("F.8 2", "every interface of F.3 at its version"),
    ("F.8 3", "checkpoints A to F passed"),
    ("F.8 4", "every value of F.5.2 and F.5.3 reproduced and verified independently"),
    ("F.8 5", "the complete suite in repeated processes on two environments"),
    ("F.8 6", "every report names its assumptions and limitations, also of real stages"),
    ("F.8 7", "no empirical conclusion is drawn, stated for the complete machine"),
    ("F.8 8", "no new claim about the Riemann hypothesis, stated for the complete machine"),
    ("F.8 9", "the abstract machine is not an audio, visual, or storytelling system"),
)


def verify_complete(workers=None):
    """The permanent suite. ``passed`` is impossible while any gate is pending."""

    packages = COMPONENT_TESTS["P01"] + INFRASTRUCTURE_TESTS + COORDINATOR_TESTS
    pending = tuple("%s: %s" % gate for gate in GATES)
    pending += tuple("%s: %s" % (record.subject, " ".join(record.pending)) for record in _connections())
    pending += tuple(_UNAVAILABLE % ("%02d" % number) for number in range(2, 10))
    return _checked("verify_complete", "F.8", packages, workers, pending)
