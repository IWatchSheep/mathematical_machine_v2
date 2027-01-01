"""Assignment 71. The corrections of D70-01 to D70-03.

The groups are those of p10_boundary_design/TEST_PLAN.md. No test launches the approved
executable, and none is a proof.
"""

import json
import os
import subprocess
import sys
import types
import unittest
from unittest import mock

from machine_runner import core as runner_core

from project10_integration import real_config, real_count, real_pins as pins, real_trust, verification
from project10_integration.records import ConfigurationRefusal, InputRejection, MachineRun, TrustRefusal
from project10_integration.tests.describe_helpers import UNEXPECTED_STARTS, guarded_process
from project10_integration.tests.helpers import ROOT
from project10_integration.tests.operation_helpers import ALL, CaseSite, case_of, scopes_of
from project10_integration.tests.test_assignment_68 import Verification

GONE = object()
WRONG = (("absent", GONE), ("None", None), ("an object", object()), ("a text", "x"))


def setUpModule():
    guard = mock.patch.object(runner_core, "run_process", guarded_process)
    guard.start()
    unittest.addModuleCleanup(guard.stop)


def tearDownModule():
    if UNEXPECTED_STARTS:
        raise AssertionError("process starts without a recorder: %r" % UNEXPECTED_STARTS)


def put(opened, field, value):
    if value is not GONE:
        setattr(opened, field, value)
    elif hasattr(opened, field):
        delattr(opened, field)


def changing(at, act):
    """``act`` changes the opened run after the opening, before it is bound, or after."""

    if at == "opening":
        real = real_count.open_real_configuration

        def replaced(config):
            opened = real(config)
            act(opened)
            return opened
        return mock.patch.object(real_count, "open_real_configuration", replaced)
    real = real_count.bind_run

    def replaced(opened):
        if at == "before":
            act(opened)
            return real(opened)
        bound = real(opened)
        act(opened)
        return bound
    return mock.patch.object(real_count, "bind_run", replaced)


class Malformed:
    """D70-01. A mixin: one class for each case, so that they can run beside each other."""

    name = None

    def refused(self, field, value, at, scope, reason="wrong container"):
        with CaseSite(self.name) as site:
            before = site.files()
            with changing(at, lambda opened: put(opened, field, value)):
                result = site.run(scope)
            self.assertIs(type(result), ConfigurationRefusal)
            self.assertEqual(result.reason, reason)
            self.assertEqual((site.launches, site.argv, site.entries()), ([], [], 0))
            self.assertEqual(site.files(), before)

    def test_case_and_view(self):
        for scope in scopes_of(self.name):
            for field in ("case", "view"):
                for title, value in WRONG:
                    for at in ("opening", "before", "after"):
                        with self.subTest(scope=scope, field=field, value=title, at=at):
                            self.refused(field, value, at, scope)

    def test_the_other_fields(self):
        for number, scope in enumerate(scopes_of(self.name)):
            for field in ("base", "runner"):
                for title, value in WRONG:
                    at = ("opening", "before", "after")[number]
                    with self.subTest(scope=scope, field=field, value=title, at=at):
                        self.refused(field, value, at, scope)
            for field in ("request_registry", "result_registry"):
                with self.subTest(scope=scope, field=field):
                    self.refused(field, GONE, "opening", scope)
            with self.subTest(scope=scope, field="request_bytes"):
                self.refused("request_bytes", GONE, "opening", scope,
                             pins.operation_of(case_of(self.name)).reason_pin)

    def test_views_with_a_missing_part(self):
        for part in real_config.RealContainerView.__slots__:
            with self.subTest(part=part), CaseSite(self.name) as site:
                with changing("opening", lambda opened: put(opened.view, part, GONE)):
                    result = site.run(scopes_of(self.name)[1])
                self.assertEqual((type(result), result.reason, site.argv, site.entries()),
                                 (ConfigurationRefusal, "wrong container", [], 0))

    def test_the_whole_record(self):
        class Almost(real_config.RealOpened):
            __slots__ = ()
        for scope in scopes_of(self.name):
            for value in (None, object(), {}, types.SimpleNamespace(), Almost()):
                with self.subTest(scope=scope, value=type(value).__name__), CaseSite(self.name) as site:
                    before = site.files()
                    with mock.patch.object(
                            real_count, "open_real_configuration", lambda _config: value):
                        result = site.run(scope)
                    self.assertEqual((type(result), result.reason),
                                     (ConfigurationRefusal, "wrong container"))
                    self.assertEqual((site.files(), site.argv), (before, []))

    def test_a_foreign_record_with_every_right_value(self):
        class Almost(real_config.RealOpened):
            __slots__ = ()
        real = real_count.open_real_configuration
        for scope in scopes_of(self.name):
            for kind in (Almost, types.SimpleNamespace):
                def foreign(config):
                    opened, other = real(config), kind()
                    for field in real_config.RealOpened.__slots__:
                        setattr(other, field, getattr(opened, field))
                    return other
                with self.subTest(scope=scope, kind=kind.__name__), CaseSite(self.name) as site:
                    before = site.files()
                    with mock.patch.object(real_count, "open_real_configuration", foreign):
                        result = site.run(scope)
                    self.assertEqual((type(result), getattr(result, "reason", None)),
                                     (ConfigurationRefusal, "wrong container"))
                    self.assertEqual((site.files(), site.argv), (before, []))

    def test_an_unchanged_run(self):
        for scope in scopes_of(self.name):
            with CaseSite(self.name) as site:
                with changing("opening", lambda opened: None):
                    result = site.run(scope)
                self.assertEqual((type(result), len(site.argv), site.entries()), (MachineRun, 1, 2))


for _name in ALL:
    globals()["Malformed_" + _name] = type(
        "Malformed_" + _name, (Malformed, unittest.TestCase), {"name": _name, "__module__": __name__})


class Priorities(unittest.TestCase):
    """E71.4. What had a reason before keeps it, also beside a malformed field."""

    def reason(self, name, field, value, other=None, **changes):
        with CaseSite(name) as site:
            def act(opened):
                put(opened, field, value)
                if other is not None:
                    other(opened)
            with changing("opening", act):
                result = site.run(**changes)
            self.assertEqual((site.argv, site.entries()), ([], 0))
            return type(result), getattr(result, "reason", None)

    def test_well_formed_and_wrong(self):
        for name, sibling in (("n4", "n6"), ("comp_31", "n4_cut2"), ("equal_n6", "equal_n4_d3")):
            self.assertEqual(self.reason(name, "case", case_of(sibling)),
                             (ConfigurationRefusal, pins.operation_of(case_of(name)).reason_pin))
            changed = case_of(name)._replace(request_sha256="0" * 64)
            self.assertEqual(self.reason(name, "case", changed),
                             (ConfigurationRefusal, "wrong container"))
            for value in (None, b"", bytearray(b"x")):
                self.assertEqual(self.reason(name, "request_bytes", value),
                                 (ConfigurationRefusal, pins.operation_of(case_of(name)).reason_pin))

    def test_a_request_is_refused_before_the_tools(self):
        for field in ("runner", "request_registry", "call"):
            with self.subTest(field=field), CaseSite("n4") as site:
                with changing("opening", lambda opened: put(opened, field, GONE)):
                    result = real_count.run_bound(b"{}", site.config(), "bound")
                self.assertIs(type(result), InputRejection)
                self.assertEqual((site.argv, site.entries()), ([], 0))

    def test_another_selection_is_first(self):
        for field in ("view", "base", "runner"):
            with self.subTest(field=field), CaseSite("n4") as site:
                with changing("opening", lambda opened: put(opened, field, None)):
                    result = real_count.run_bound(b"{}", site.config(), "bound-describe")
                self.assertEqual((type(result), result.reason),
                                 (ConfigurationRefusal, "operation selection mismatch"))

    def test_the_two_questions_themselves(self):
        with CaseSite("n4") as site:
            opened = real_config.open_real_configuration(site.config())
            self.assertIsNone(real_trust.opened_problem(opened))
            self.assertIsNone(real_trust.tools_problem(opened))
            self.assertIs(type(real_trust.bind_run(opened)), real_trust.RunBinding)

            class Tuple(tuple):
                request_sha256 = "x"
            for value in (Tuple(), tuple(opened.case), type("View", (), {})()):
                for field in ("case", "view", "base"):
                    kept = getattr(opened, field)
                    put(opened, field, value)
                    self.assertEqual(real_trust.opened_problem(opened), "wrong container")
                    self.assertIsNone(real_trust.bind_run(opened))
                    put(opened, field, kept)
            for value in (None, object()):
                self.assertEqual(real_trust.opened_problem(value), "wrong container")
                self.assertIsNone(real_trust.bind_run(value))


class LaterChecks(unittest.TestCase):
    """E71.2. A field that is gone before one of the nine checks is a refusal, not a crash."""

    def test_before_each_check(self):
        for name in ("n4", "comp_31", "equal_n6"):
            for field in ("case", "view", "request_bytes"):
                for number in range(1, 10):
                    with self.subTest(case=name, field=field, check=number), CaseSite(name) as site:
                        real, seen = real_count.run_refusal, []

                        def check(state, opened, *rest):
                            seen.append(1)
                            if len(seen) == number:
                                put(opened, field, GONE)
                            return real(state, opened, *rest)
                        with mock.patch.object(real_count, "run_refusal", check):
                            result = site.run(scopes_of(name)[1])
                        self.assertIs(type(result), TrustRefusal)
                        # The process starts only after the fifth check.
                        self.assertEqual(len(site.argv), int(number > 5))


HEAD = "import unittest\nclass A(unittest.TestCase):\n"
TEST = "    def test_a(self): pass\n    def test_b(self): pass\n"


def hook(name, body, place="class"):
    if place == "module":
        return "def %sModule(): %s\n" % (name, body)
    return "    @classmethod\n    def %sClass(cls): %s\n" % (name, body)


class FixtureEvents(unittest.TestCase):
    """D70-02. Every small module really runs in a process of its own."""

    def check(self, body, state, outcomes, fixtures, pending=None):
        tests = Verification().run_small(body)
        self.assertEqual(verification._state(tests), state, tests)
        self.assertEqual(tuple(tests.outcomes.values()), outcomes)
        self.assertEqual([row[:2] for row in tests.fixtures], fixtures)
        self.assertEqual((tests.passed, tests.skipped, len(tests.not_run)),
                         tuple(map(outcomes.count, ("passed", "skipped", "not-run"))))
        if pending is not None:
            self.assertEqual(verification._unproved(tests), pending)
        return tests

    def test_an_ending_that_is_skipped(self):
        skip = "raise unittest.SkipTest('not cleaned')"
        for body, event in (
                (HEAD + hook("tearDown", skip) + TEST, "tearDownClass (small.test_one.A)"),
                ("import unittest\n" + hook("tearDown", skip, "module") + HEAD + TEST,
                 "tearDownModule (small.test_one)"),
                (HEAD + hook("setUp", "cls.addClassCleanup(cls.end)") + "    @classmethod\n"
                 "    def end(cls): " + skip + "\n" + TEST, "tearDownClass (small.test_one.A)")):
            with self.subTest(event=event):
                self.check(body, "pending", ("passed", "passed"), [(event, "skipped")],
                           ("%s: skipped, not cleaned" % event,))

    def test_an_ending_that_fails(self):
        for body, event in (
                (HEAD + hook("tearDown", "raise KeyError('x')") + TEST, "tearDownClass (small.test_one.A)"),
                ("import unittest\n" + hook("tearDown", "raise KeyError('x')", "module") + HEAD + TEST,
                 "tearDownModule (small.test_one)")):
            tests = self.check(body, "failed", ("passed", "passed"), [(event, "failed")])
            self.assertEqual([name for name, _text in tests.failures], [event])
            self.assertIn("KeyError", tests.failures[0][1])
            self.assertEqual(tests.failed, 0)

    def test_a_set_up(self):
        for place, event in (("class", "setUpClass (small.test_one.A)"),
                             ("module", "setUpModule (small.test_one)")):
            for what, outcome, state, each in (
                    ("raise unittest.SkipTest('why')", "skipped", "pending", "skipped"),
                    ("raise KeyError", "failed", "failed", "not-run")):
                line = hook("setUp", what, place)
                body = (HEAD + line if place == "class" else "import unittest\n" + line + HEAD) + TEST
                with self.subTest(event=event, outcome=outcome):
                    tests = self.check(body, state, (each, each), [(event, outcome)])
                    self.assertEqual(tests.ran, 0)
                    if outcome == "skipped":
                        self.assertEqual([text for _name, text in tests.skips], ["why", "why"])

    def test_a_skipped_set_up_and_a_skipped_ending(self):
        body = ("import unittest\n" + hook("tearDown", "raise unittest.SkipTest('late')", "module")
                + HEAD + hook("setUp", "raise unittest.SkipTest('why')") + TEST)
        tests = self.check(body, "pending", ("skipped", "skipped"), [
            ("setUpClass (small.test_one.A)", "skipped"), ("tearDownModule (small.test_one)", "skipped")])
        self.assertEqual([text for _name, text in tests.skips], ["why", "why"])

    def test_a_skipped_set_up_with_a_cleanup_that_fails(self):
        body = (HEAD + "    @classmethod\n    def setUpClass(cls):\n"
                "        cls.addClassCleanup(lambda: 1 / 0)\n        raise unittest.SkipTest('why')\n" + TEST)
        tests = Verification().run_small(body)
        self.assertEqual(verification._state(tests), "failed")
        self.assertEqual((tests.passed, tests.skipped), (0, 0))

    def test_an_ending_of_one_test(self):
        """tearDown of a test belongs to the test. It is not an event of its own."""

        for what, outcome, state in (("self.skipTest('x')", "skipped", "pending"), ("1 / 0", "failed", "failed")):
            self.check(HEAD + "    def tearDown(self): %s\n" % what + TEST, state, (outcome, outcome), [])

    def test_nothing_to_report(self):
        self.check(HEAD + hook("setUp", "pass") + hook("tearDown", "pass") + TEST, "passed",
                   ("passed", "passed"), [], ())

    def test_a_class_inside_a_class(self):
        body = ("import unittest\nclass A:\n    class B(unittest.TestCase):\n        @classmethod\n"
                "        def tearDownClass(cls): raise unittest.SkipTest('x')\n"
                "        def test_a(self): pass\nB = A.B\n")
        self.check(body, "pending", ("passed",), [("tearDownClass (small.test_one.A.B)", "skipped")])


class Nested(unittest.TestCase):
    """The module of a class that stands inside another class."""

    def test_an_ending_of_the_module(self):
        body = ("import unittest\ndef tearDownModule(): raise unittest.SkipTest('x')\n"
                "class A:\n    class B(unittest.TestCase):\n        def test_a(self): pass\nB = A.B\n")
        tests = Verification().run_small(body)
        self.assertEqual((verification._state(tests), tests.passed), ("pending", 1))
        self.assertEqual(tests.fixtures, [("tearDownModule (small.test_one)", "skipped", "x")])


class Answers(unittest.TestCase):
    """D70-02. Answers of a test process that no honest run gives, and some that one does."""

    IDS = ["m.A.a", "m.A.b"]

    def ask(self, events, ran=2):
        names = self.IDS[:ran]
        text = json.dumps({"tests": [[name, "passed", ""] for name in names], "started": names,
                           "others": events})
        found, started, rows = verification.class_outcomes(self.IDS, 0, text, "")
        return tuple(found[name][0] for name in self.IDS), started, rows

    def test_a_missing_test_is_not_explained_by_an_ending(self):
        for event in ("tearDownClass (m.A)", "tearDownModule (m)"):
            self.assertEqual(self.ask([[event, "skipped", "late"]], 1),
                             (("passed", "not-run"), 1, [(event, "skipped", "late")]))
            self.assertEqual(self.ask([[event, "skipped", "late"]], 0)[0], ("not-run", "not-run"))

    def test_events_of_something_else(self):
        for name in ("tearDownClass (m.B)", "tearDownClass (m)", "tearDownModule (m.A)", "tearDownModule (n)",
                     "setUpClass (m.A.a)", "tearDown (m.A)", "endClass (m.A)", "tearDownClass (m.A) ",
                     "tearDownClass(m.A)", "tearDownClass ()", "", "m.A.b", "xsetUpClass (m.A)"):
            for outcome in ("skipped", "failed"):
                for ran in (0, 1, 2):
                    with self.subTest(name=name, outcome=outcome, ran=ran):
                        found, started, rows = self.ask([[name, outcome, "why"]], ran)
                        self.assertEqual((found, started, len(rows)), (("not-run", "not-run"), 0, 1))
                        self.assertEqual(rows[0][1], "failed")

    def test_outcomes_that_an_event_cannot_have(self):
        for outcome in ("passed", "expected-failure", "unexpected-success"):
            self.assertEqual(self.ask([["tearDownClass (m.A)", outcome, ""]])[0], ("not-run", "not-run"))

    def test_a_set_up_that_was_not_done_although_tests_ran(self):
        for name in ("setUpClass (m.A)", "setUpModule (m)"):
            for outcome in ("skipped", "failed"):
                for ran in (1, 2):
                    self.assertEqual(self.ask([[name, outcome, "why"]], ran)[0], ("not-run", "not-run"))
            self.assertEqual(self.ask([[name, "skipped", "why"]], 0)[0], ("skipped", "skipped"))
            self.assertEqual(self.ask([[name, "failed", "why"]], 0)[0], ("not-run", "not-run"))
            self.assertEqual(self.ask([[name, "skipped", "why"], [name, "failed", "x"]], 0)[0],
                             ("not-run", "not-run"))

    def test_the_gate(self):
        row = verification.TestRecord(1, 1, 1, 0, 0, [], [], [], [], [], {"a": "passed"})
        self.assertEqual((row.fixtures, verification._state(row)), ((), "passed"))
        late = row._replace(fixtures=[("tearDownClass (m.A)", "skipped", "late")])
        with mock.patch.object(verification, "run_tests", return_value=late):
            record = verification.verify_component("P01")
        self.assertEqual((record.state, record.pending, record.tests.passed),
                         ("pending", ("tearDownClass (m.A): skipped, late",), 1))


COLD = """
import sys
def watch(event, _args):
    if event in ("subprocess.Popen", "os.system", "os.fork", "os.forkpty", "os.posix_spawn", "os.exec",
                 "os.spawn", "os.startfile", "_winapi.CreateProcess", "pty.spawn"):
        raise SystemExit("process start: " + event)
sys.addaudithook(watch)
from project10_integration import verification
found = verification.source_identity()
verification.native_evidence()
verification.run_source()
assert "platform" not in sys.modules or not sys.modules["platform"]._uname_cache
print(len(found["files"]), found["python"], "|", found["system"])
"""


class NoProcess(unittest.TestCase):
    """D70-03."""

    def cold(self, code):
        return subprocess.run(
            [sys.executable, "-B", "-c", code], cwd=ROOT, capture_output=True, text=True,
            env={**os.environ, "PYTHONPATH": str(ROOT), "PYTHONDONTWRITEBYTECODE": "1"})

    def test_a_new_interpreter(self):
        done = self.cold(COLD)
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        files, rest = done.stdout.split(" ", 1)
        self.assertGreater(int(files), 500)
        self.assertTrue(rest.startswith(sys.version.split()[0] + " | "))

    def test_the_watch_would_see_one(self):
        done = self.cold(COLD.split("from project10")[0] + "import subprocess\nsubprocess.run([sys.executable, '-V'])\n")
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("process start", done.stderr)

    def test_both_forms(self):
        names = types.SimpleNamespace(sysname="Linux", release="6.1", machine="x86_64")
        with mock.patch.object(os, "uname", lambda: names, create=True):
            self.assertEqual(verification._system(), "Linux 6.1 x86_64")
        if not hasattr(os, "uname"):
            self.assertRegex(verification._system(), r"^Windows \d+\.\d+\.\d+, (32|64) bit$")


if __name__ == "__main__":
    unittest.main()
