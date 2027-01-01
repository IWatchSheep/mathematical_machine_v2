"""Assignment 68. The command, the demonstration, and the verification entry points.

Test groups M1 to M3 of coordinator_completion_design/TEST_PLAN.md. No test launches
the approved executable, and none is a proof.
"""

import contextlib
import io
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from machine_exchange import Document, decode_document
from machine_runner import core as runner_core

from project10_integration import command, demo, real_pins as pins, verification
from project10_integration.tests.describe_helpers import UNEXPECTED_STARTS, guarded_process
from project10_integration.tests.operation_helpers import ALL, PLANS, CaseSite, command_of, digest, scopes_of
from project10_integration.tests import describe_helpers
from project10_integration.tests.helpers import ROOT, read_data
from project10_integration.tests.real_helpers import outcome

REQUESTS = {**describe_helpers.PLANS, **PLANS}
REFUSED = ("ConfigurationRefusal", "configuration")


def setUpModule():
    # The demonstration compiles and starts its own labeled process, so it is asked in
    # another process. Everything else here must not start one.
    guard = mock.patch.object(runner_core, "run_process", guarded_process)
    guard.start()
    unittest.addModuleCleanup(guard.stop)


def tearDownModule():
    if UNEXPECTED_STARTS:
        raise AssertionError("process starts without a recorder: %r" % UNEXPECTED_STARTS)


class CommandSite:
    """A site with a request folder and an operator's configuration outside it."""

    def __init__(self, name):
        self.site = CaseSite(name if name is not None else "n6")
        self.name = name
        self.folder = self.site.base / "request"
        self.folder.mkdir()
        # A folder of its own. The request may not stand below it. D68-01.
        (self.site.base / "operator").mkdir()
        self.config = self.site.base / "operator" / "operator.json"
        self.document = {
            "interface_version": "1", "case": name, "timeout_ms": 8000,
            "section_root": self.site.section.as_posix(), "anchor_path": self.site.anchor.as_posix()}
        if name is not None:
            self.document.update(work_root=self.site.work.as_posix(), reserved_roots=[])

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.site.close()

    def run(self, request=None, document=None, body=None, folder=None, **answer):
        folder = folder or self.folder
        if request is not None:
            (folder / "input.json").write_bytes(request)
        if body is None:
            body = json.dumps(self.document if document is None else document).encode()
        self.config.write_bytes(body)
        with self.site.recorder(**answer), contextlib.redirect_stderr(io.StringIO()) as errors:
            code = command.main(["machine", "--config", self.config.as_posix(), "--input",
                                 folder.as_posix() + "/input.json", "--output",
                                 folder.as_posix() + "/output.json"])
        self.errors = errors.getvalue()
        return code

    def names(self):
        return sorted(path.name for path in self.folder.iterdir())

    def error(self):
        decoded = decode_document(
            (self.folder / "output.json").read_bytes(), runner_core._error_registry())
        if type(decoded) is not Document:
            raise AssertionError("not an error document")
        [row] = json.loads((self.folder / "output.json").read_bytes())["payload"]["errors"]
        return row


class Command(unittest.TestCase):
    """M1. Exit codes and files."""

    def test_every_case_from_files_to_files(self):
        for number, name in enumerate(ALL):
            scope = scopes_of(name)[number % 2]
            with self.subTest(case=name, scope=scope), CommandSite(name) as place:
                self.assertEqual(place.run(REQUESTS[scope]), 0, place.errors)
                self.assertEqual(place.names(), ["evidence.json", "input.json", "output.json"])
                report = json.loads((place.folder / "output.json").read_bytes())["payload"]
                evidence = json.loads((place.folder / "evidence.json").read_bytes())
                [done] = [s for s in report["stages"] if s["schedule"] == "completed"]
                self.assertEqual(done["stage_id"], "P01." + command_of(name))
                self.assertEqual(done["run_id"], evidence["attempts"][0]["run_id"])
                self.assertEqual((evidence["plan_scope"], evidence["seq"], evidence["launches"]), (scope, 2, 1))
                self.assertEqual(place.site.argv[0][0][0], command_of(name))
                self.assertEqual(len(report["assumptions"]), 6)

    def test_the_held_pair_of_the_operator(self):
        with CommandSite("n4") as place:
            place.run(REQUESTS["R03"])
            evidence = json.loads((place.folder / "evidence.json").read_bytes())
            held = {"trusted_seq": evidence["seq"], "trusted_head": evidence["head"]}
            for number, (pair, code) in enumerate((
                    (held, 0), (held, 1), ({**held, "trusted_seq": 9}, 1))):
                folder = place.site.base / ("next%d" % number)
                folder.mkdir()
                self.assertEqual(place.run(REQUESTS["R03"], {**place.document, **pair}, folder=folder), code)
                if code:
                    # The store has moved on, or was never there. That is a trust failure.
                    row = json.loads((folder / "output.json").read_bytes())["payload"]["errors"][0]
                    self.assertEqual((row["category"], row["kind"]), ("trust", "TrustRefusal"))
                    self.assertTrue((folder / "evidence.json").is_file())
            self.assertEqual(len(place.site.launches), 2)

    def test_a_failed_stage_is_still_a_report(self):
        """G.5.10 F. PROJECT-10 itself exits 0 with the report."""

        for name in ALL[::3]:
            with self.subTest(case=name), CommandSite(name) as place:
                self.assertEqual(place.run(
                    REQUESTS[scopes_of(name)[1]], result=outcome(timed_out=True, exit_code=None),
                    output=False), 0)
                [stage] = json.loads((place.folder / "output.json").read_bytes())["payload"]["stages"]
                self.assertEqual((stage["schedule"], stage["execution"]), ("failed", "timeout"))

    def test_a_real_plan_without_a_case(self):
        with CommandSite(None) as place:
            self.assertEqual(place.run(read_data("T01.MachineRequest.json")), 0, place.errors)
            report = json.loads((place.folder / "output.json").read_bytes())["payload"]
            self.assertEqual([s["schedule"] for s in report["stages"]], ["not-run"] * 10)
            self.assertEqual(place.site.launches, [])

    def test_refused_requests(self):
        for name in (None, "n4", "refine_n4"):
            for body in (b"", b"{}", b"\xff", REQUESTS["R02"][:-1], REQUESTS["D03"].replace(b"P01", b"P11")):
                with self.subTest(case=name, body=body[:9]), CommandSite(name) as place:
                    self.assertEqual(place.run(body), 2, place.errors)
                    self.assertEqual(place.names(), ["input.json", "output.json", "problems.csv"])
                    row = place.error()
                    self.assertEqual((row["category"], row["kind"], row["location"]),
                                     ("input", "InputRejection", "input.json"))
                    table = (place.folder / "problems.csv").read_text(encoding="utf-8").splitlines()
                    self.assertEqual(len(table), 2)
                    self.assertIn(row["message"], table[1])
                    self.assertEqual((place.site.entries(), place.site.launches), (0, []))
        with CommandSite("n4") as place:
            self.assertEqual(place.run(), 2)
            self.assertEqual(place.error()["message"], "request unreadable")

    def test_refused_configurations(self):
        with CommandSite("n4") as place:
            good = place.document
            text = json.dumps(good)
        # Only with a readable document are the protected places known. Without it there
        # is a message and no file. D68-01.
        written = [{**good, **change} for change in (
            {"timeout_ms": 0}, {"case": "n5"}, {"case": ""}, {"case": "n12"},
            {"work_root": good["section_root"]})]
        bad = [b"", b"[]", b"\xff", b"{", b"[" * 100000, text.replace("8000", "8000.0").encode(),
               text.replace("8000", "NaN").encode(), text.replace('"case"', '"case": "n4", "case"').encode(),
               b" " * 65537]
        bad += [{k: v for k, v in good.items() if k != gone} for gone in good]
        bad += [{**good, **change} for change in (
            {"note": 1}, {"trusted_seq": 0}, {"timeout_ms": "8000"}, {"timeout_ms": True},
            {"reserved_roots": "x"}, {"reserved_roots": [1]}, {"case": 4}, {"case": None},
            {"interface_version": "2"}, {"section_root": "relative"},
            {"manifest_sha256": pins.MANIFEST_SHA256})]
        for change in bad + written:
            raw = change if type(change) is bytes else None
            with self.subTest(change=repr(change)[:60]), CommandSite("n4") as place:
                document = None
                if raw is None:
                    # The places are those of this site, unless the change is about them.
                    document = {k: place.document[k] if v == good.get(k) and k in place.document else v
                                for k, v in change.items()}
                before = place.site.files()
                self.assertEqual(place.run(REQUESTS["R03"], document, raw), 1)
                self.assertEqual((place.site.files(), place.site.launches), (before, []))
                if change in written:
                    self.assertEqual((place.error()["kind"], place.error()["category"]), REFUSED)
                    self.assertEqual(place.names(), ["input.json", "output.json"])
                else:
                    self.assertEqual(place.names(), ["input.json"])
                    self.assertIn("Nothing was written", place.errors)

    def test_the_types_are_checked_here_too(self):
        """The coordinator checks most of them again. This layer does not rely on it."""

        with CommandSite("n4") as place:
            good = place.document
        self.assertIs(type(command.read_configuration(json.dumps(good).encode())), dict)
        for change in ({"timeout_ms": True}, {"timeout_ms": None}, {"section_root": 1}, {"anchor_path": None},
                       {"trusted_seq": True, "trusted_head": ""}, {"trusted_seq": 0, "trusted_head": None},
                       {"work_root": []}, {"reserved_roots": {}}, {"case": False}):
            with self.subTest(change=change):
                found = command.read_configuration(json.dumps({**good, **change}).encode())
                self.assertEqual((type(found).__name__, getattr(found, "reason", None)),
                                 ("ConfigurationRefusal", "malformed configuration document"))

    def test_places(self):
        for blocker in ("output.json", "output.json.partial", "problems.csv", "evidence.json"):
            with self.subTest(old=blocker), CommandSite("n4") as place:
                (place.folder / blocker).write_bytes(b"old")
                (place.folder / "input.json").write_bytes(REQUESTS["R03"])
                before = place.site.tree()
                self.assertEqual(place.run(), 1)
                after = place.site.tree()
                after.pop(str(place.config))
                self.assertEqual({k: v[2] for k, v in after.items()}, {k: v[2] for k, v in before.items()})
                self.assertEqual(place.site.launches, [])
        with CommandSite("n4") as place:
            (place.folder / "input.json").write_bytes(REQUESTS["R03"])
            place.run()
            good = place.folder.as_posix()
            for one, two in ((good + "/x.json", good + "/output.json"), ("input.json", "output.json"),
                             (good + "/input.json", good + "/y.json"),
                             (good + "/input.json", place.site.base.as_posix() + "/output.json")):
                with contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(command.main(
                        ["machine", "--config", place.config.as_posix(), "--input", one, "--output", two]), 1)
            for argv in ([], ["machine"], ["count"] + ["x"] * 6,
                         ["machine", "--input", "a", "--config", "b", "--output", "c"]):
                with contextlib.redirect_stderr(io.StringIO()) as errors:
                    self.assertEqual(command.main(argv), 1)
                self.assertIn("usage", errors.getvalue())

    def test_a_configuration_beside_the_request_is_not_trusted(self):
        with CommandSite("n4") as place:
            place.config = place.folder / "operator.json"
            self.assertEqual(place.run(REQUESTS["R03"]), 1)
            self.assertIn("not separate from a protected place", place.errors)
            self.assertEqual(place.names(), ["input.json", "operator.json"])

    def test_broken_trust(self):
        with CommandSite("n4") as place:
            place.site.executable.write_bytes(b"other")
            self.assertEqual(place.run(REQUESTS["R03"]), 1)
            self.assertEqual(place.error()["message"], "artifact not approved")
        with CommandSite("n4") as place:
            place.site.anchor.write_bytes(b"{}")
            self.assertEqual(place.run(REQUESTS["R03"]), 1)
            self.assertEqual((place.error()["category"], place.error()["message"]),
                             ("trust", "malformed anchor"))

    def test_an_unexpected_error_is_shown(self):
        with CommandSite("n4") as place, mock.patch.object(command, "run_machine", side_effect=KeyError("x")):
            self.assertEqual(place.run(REQUESTS["R03"]), 1)
            self.assertIn("KeyError", place.errors)
            self.assertEqual(place.names(), ["input.json"])

    def test_a_changed_held_document(self):
        """The package holds the documents, and their digests are held in the code."""

        with CommandSite("refine_n4") as place:
            real = command._held_document
            for part, reason in ((".rules.json", None), ("request.json", "refine request pin mismatch"),
                                 ("p10.planned-inventory.json", "planned inventory not approved")):
                folder = place.site.base / part.strip(".")
                folder.mkdir()
                with self.subTest(part=part), mock.patch.object(
                        command, "_held_document",
                        lambda path: real(path) + (b" " if str(path).endswith(part) else b"")):
                    self.assertEqual(place.run(REQUESTS["F03"], folder=folder), 1)
                row = json.loads((folder / "output.json").read_bytes())["payload"]["errors"][0]
                self.assertEqual(row["category"], "configuration")
                if reason:
                    self.assertEqual(row["message"], reason)

    def test_the_request_files_are_the_pinned_ones(self):
        files = command.request_files()
        self.assertEqual(set(files), set(ALL))
        for name, path in files.items():
            self.assertEqual(digest(path.read_bytes()), command._any_case(name).request_sha256)

    def test_as_a_program(self):
        """A real start of the module. The case is None, so no component can start."""

        with CommandSite(None) as place:
            (place.folder / "input.json").write_bytes(read_data("T01.MachineRequest.json"))
            place.config.write_text(json.dumps(place.document), encoding="utf-8")
            done = subprocess.run(
                [sys.executable, "-B", "-m", "project10_integration", "machine", "--config",
                 str(place.config), "--input", str(place.folder / "input.json"), "--output",
                 str(place.folder / "output.json")], cwd=ROOT, capture_output=True, text=True)
            self.assertEqual((done.returncode, done.stdout, done.stderr), (0, "", ""))
            self.assertEqual(place.names(), ["evidence.json", "input.json", "output.json"])


class Demonstration(unittest.TestCase):
    """M2."""

    def test_the_demonstration(self):
        done = subprocess.run([sys.executable, "-B", "-m", "project10_integration.demo"], cwd=ROOT,
                              capture_output=True, text=True, encoding="utf-8",
                              env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        if done.returncode == 2:
            self.skipTest("gcc is not available")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("status complete-with-nonexistence, processes 2", done.stdout)
        self.assertIn("status incomplete, processes 0", done.stdout)
        self.assertIn("demonstration as expected", done.stdout)

    def test_it_can_fail(self):
        wrong = (("x", "T01.MachineRequest.json", "real", "complete", 0, 0, 10),)
        with mock.patch.object(demo, "EXPECTED", wrong), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(demo.main(), 1)


class Verification(unittest.TestCase):
    """M3. The entry points, asked with small stand-in packages."""

    def package(self, base, body):
        (base / "small").mkdir()
        (base / "small" / "__init__.py").write_text("", encoding="utf-8")
        (base / "small" / "test_one.py").write_text(body, encoding="utf-8")

    GOOD = "import unittest\nclass A(unittest.TestCase):\n    def test_a(self): pass\n    def test_b(self): pass\n"

    def run_small(self, body):
        import tempfile
        with tempfile.TemporaryDirectory() as temp, mock.patch.object(verification, "ROOT", Path(temp)), \
                mock.patch.object(sys, "path", [temp] + sys.path), mock.patch.dict(sys.modules):
            sys.modules.pop("small", None)
            sys.modules.pop("small.test_one", None)
            self.package(Path(temp), body)
            return verification.run_tests(("small",), 2)

    def test_the_counts(self):
        tests = self.run_small(self.GOOD)
        self.assertEqual(tests[:5], (2, 2, 2, 0, 0))
        self.assertEqual(verification._state(tests), "passed")
        self.assertEqual(verification._state(tests, ("a gate",)), "pending")
        tests = self.run_small(self.GOOD + "    @unittest.skip('why')\n    def test_c(self): pass\n")
        self.assertEqual((tests[:5], tests.skips[0][1]), ((3, 3, 2, 1, 0), "why"))
        for bad in ("    def test_c(self): self.fail('x')\n", "    def test_c(self): raise KeyError\n",
                    "    @unittest.expectedFailure\n    def test_c(self): pass\n"):
            tests = self.run_small(self.GOOD + bad)
            self.assertEqual((tests.failed, tests.passed, verification._state(tests)), (1, 2, "failed"))
            self.assertEqual(verification._state(tests, ("a gate",)), "failed")

    def test_nothing_is_passed_over(self):
        tests = self.run_small(self.GOOD + "    def test_c(self): import os; os._exit(0)\n")
        self.assertEqual((tests.discovered, tests.ran, verification._state(tests)), (3, 0, "failed"))
        self.assertEqual(verification._state(self.run_small("")), "failed")
        with self.assertRaises(ValueError):
            self.run_small("import no_such_module\n")

    def test_unavailable_components_and_edges(self):
        for number in range(2, 10):
            record = verification.verify_component("P%02d" % number)
            self.assertEqual((record.state, record.tests), ("pending", None))
        for bad in ("P00", "P10", "P1", None, 1):
            with self.assertRaises(ValueError):
                verification.verify_component(bad)
        edges = verification._connections()
        self.assertEqual({record.subject for record in edges},
                         {"I-%02d" % n for n in range(1, 22)} - {"I-16"})
        self.assertEqual({record.state for record in edges}, {"pending"})
        [link] = verification.verify_connection("I-20").pending
        self.assertIn("PROJECT-09", link)
        for bad in ("I-16", "I-22", None):
            with self.assertRaises(ValueError):
                verification.verify_connection(bad)

    def test_the_entry_points(self):
        rest = ([], [], [], [], [], {})
        for tests, one, two in ((verification.TestRecord(5, 5, 5, 0, 0, *rest), "passed", "pending"),
                                (verification.TestRecord(5, 4, 4, 0, 0, *rest), "failed", "failed")):
            with mock.patch.object(verification, "run_tests", return_value=tests) as run:
                self.assertEqual(verification.verify_component("P01").state, one)
                self.assertEqual(run.call_args[0][0], ("project01_ordered_units.tests",))
                integrated = verification.verify_integrated()
                self.assertEqual((integrated.state, len(integrated.pending)), (two, 20))
                self.assertEqual(len(run.call_args[0][0]), 5)
                complete = verification.verify_complete()
                self.assertEqual((complete.state, len(complete.pending)), (two, 16 + 20 + 8))
                self.assertEqual(complete.identity["manifest_sha256"], pins.MANIFEST_SHA256)
                self.assertEqual(set(complete.identity["cases"]), set(ALL))

    def test_every_test_module_is_covered(self):
        packages = verification.COMPONENT_TESTS["P01"] + verification.INFRASTRUCTURE_TESTS \
            + verification.COORDINATOR_TESTS
        found = {name.rpartition(".")[0] for name in verification.discover(packages)}
        files = {".".join(path.relative_to(ROOT).with_suffix("").parts)
                 for part in ("project01_ordered_units", "machine_exchange", "machine_runner",
                              "machine_sorter", "project10_integration")
                 for path in (Path(ROOT) / part).rglob("test_*.py")
                 # Preserved originals of earlier assignments are records, not tests.
                 if "previous" not in path.parts}
        self.assertEqual(found, files)


if __name__ == "__main__":
    unittest.main()
