"""The command line of the full machine and its launcher's refusals.

Exit 0 a report, 2 a refused request, 1 a broken configuration or call. The
runs of real programs are native evidence and stand in the evidence folders.
"""

import contextlib
import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from project10_full_machine import command
from project10_full_machine.launch import Native
from project10_full_machine.machine import fixture_document
from project10_full_machine.registry import HERE, ConfigurationFault, Registry
from project10_full_machine.tests.standin import StandIn, every, registry


def pinned_registry():
    """The real rules, with a digest in the place of every manifest that is not built yet."""

    lines = (HERE / "programs.txt").read_text(encoding="utf-8")
    return Registry(programs=lines.replace(" " + "0" * 64, " " + "1" * 64))


class Base(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="p10c"))
        self.addCleanup(shutil.rmtree, self.root)
        self.run = self.root / "run"
        self.run.mkdir()
        (self.root / "programs").mkdir()
        self.fixture = self.root / "m.json"
        self.fixture.write_bytes(fixture_document(registry(), every()["E3"]))

    def call(self, *argv):
        with contextlib.redirect_stderr(io.StringIO()) as error:
            code = command.main([str(word) for word in argv])
        self.error = error.getvalue()
        return code

    def names(self):
        return sorted(path.name for path in self.run.iterdir())

    def configuration(self, **change):
        path = self.root / "config.json"
        path.write_text(json.dumps(dict({"programs": (self.root / "programs").as_posix(), "work_root": (self.root / "work").as_posix(), "timeout_ms": 60000}, **change)), encoding="utf-8")
        return path

    def plan(self):
        self.assertEqual(self.call("plan", "--fixtures", self.fixture, "--output", self.run), 0, getattr(self, "error", ""))

    def machine(self, config):
        return self.call("machine", "--config", config, "--input", self.run / "input.json", "--output", self.run / "output.json")


class Plan(Base):
    def test_exit_0(self):
        self.plan()
        self.assertEqual(self.names(), ["fixtures", "input.json"])

    def test_exit_2_for_a_refused_fixture(self):
        self.fixture.write_bytes(b'{"not":"a fixture"}')
        self.assertEqual(self.call("plan", "--fixtures", self.fixture, "--output", self.run), 2)
        self.assertEqual(self.names(), ["output.json", "problems.csv"])

    def test_exit_2_for_a_pair_that_names_nobody(self):
        self.assertEqual(self.call("plan", "--fixtures", self.fixture, "--pairs", "E3-Twin", "--output", self.run), 2)

    def test_exit_1_for_a_wrong_call(self):
        for argv in ((), ("plan",), ("machine", "--config"), ("plan", "--fixtures", self.fixture), ("go", "--fixtures", self.fixture, "--output", self.run),
                     ("plan", "--fixtures", "m.json", "--output", self.run), ("plan", "--fixtures", self.root / "none.json", "--output", self.run)):
            self.assertEqual(self.call(*argv), 1, argv)
            self.assertTrue(self.error)
        (self.run / "here").write_bytes(b"x")
        self.assertEqual(self.call("plan", "--fixtures", self.fixture, "--output", self.run), 1)
        self.assertEqual(self.names(), ["here"])


class Flags(Base):
    """D78-02: a flag given twice is a wrong call. Nothing is written, and no value is silently lost."""

    def test_the_flags_of_plan(self):
        other = self.root / "other"
        other.mkdir()
        good = [("--fixtures", self.fixture), ("--output", self.run)]
        for more in (("--fixtures", self.root / "none.json"), ("--fixtures", self.fixture), ("--output", other), ("--output", self.run)):
            for place in range(3):
                words = good[:place] + [more] + good[place:]
                self.assertEqual(self.call("plan", *(word for pair in words for word in pair)), 1, words)
                self.assertIn(more[0] + " is given more than once", self.error)
        self.assertEqual(self.call("plan", "--pairs", "A-B", "--fixtures", self.fixture, "--pairs", "", "--output", self.run), 1)
        self.assertIn("--pairs is given more than once", self.error)
        self.assertEqual((self.names(), list(other.iterdir())), ([], []))

    def test_the_flags_of_machine(self):
        self.plan()
        words = ["--config", self.configuration(), "--input", self.run / "input.json", "--output", self.run / "output.json"]
        for k in (0, 2, 4):
            self.assertEqual(self.call("machine", *words, *words[k:k + 2]), 1)
            self.assertIn(words[k] + " is given more than once", self.error)
        self.assertEqual(self.names(), ["fixtures", "input.json"])
        self.assertFalse((self.root / "work").exists())

    def test_unknown_and_missing_flags(self):
        for words in (("--fixtures", self.fixture, "--output", self.run, "--more", "x"), ("--fixtures", self.fixture, "--output", self.run, "--pairs"), ("--fixtures", self.fixture, "--config", "x"), ("--output", self.run)):
            self.assertEqual(self.call("plan", *words), 1)
            self.assertIn("usage", self.error)
        self.assertEqual(self.call("machine", "--input", self.run / "input.json", "--output", self.run / "output.json"), 1)
        self.assertEqual(self.names(), [])
        self.plan()
        for word in ("plan", "other", ""):
            self.assertEqual(self.call(word, "--config", self.configuration(), "--input", self.run / "input.json", "--output", self.run / "output.json"), 1)
            self.assertIn("usage", self.error)
        self.assertEqual(self.names(), ["fixtures", "input.json"])
        self.assertFalse((self.root / "work").exists())

    def test_the_order_of_the_flags_does_not_matter(self):
        made = []
        for k, order in enumerate(((0, 1), (1, 0))):
            folder = self.root / ("run%d" % k)
            folder.mkdir()
            words = [("--fixtures", self.fixture), ("--output", folder)]
            self.assertEqual(self.call("plan", *(word for i in order for word in words[i])), 0, self.error)
            made.append((folder / "input.json").read_bytes())
        self.assertEqual(made[0], made[1])


class Machine(Base):
    def test_exit_0_with_a_report(self):
        """The command around a stand-in launcher: files, statuses, nothing native."""

        class Fake(StandIn):
            def __init__(self, *_given):
                super().__init__()
            def prepare(self, needed):
                self.needed = [program.program for program in needed]
            def reload(self, stage):
                return stage.producer.data
        self.plan()
        with mock.patch.object(command, "Native", Fake):
            self.assertEqual(self.machine(self.configuration()), 0, self.error)
            report = json.loads((self.run / "output.json").read_bytes())
            self.assertEqual(report["payload"]["status"][0]["status"], "complete")
            self.assertEqual(report["provenance"]["producer"], {"component": "P10", "interface_version": "0.3.0", "artifact_version": "0.3.0"})
            self.assertEqual(self.machine(self.configuration()), 1)

    def test_exit_2_for_a_refused_request(self):
        self.plan()
        for path in (self.run / "fixtures").iterdir():
            path.unlink()
        self.assertEqual(self.machine(self.configuration()), 2)
        self.assertIn("problems.csv", self.names())
        self.assertFalse((self.root / "work").exists())

    def test_exit_1_for_a_broken_configuration(self):
        self.plan()
        for change in ({"timeout_ms": "60"}, {"timeout_ms": True}, {"extra": 1}, {"programs": "programs"}, {"work_root": (self.root / "run").as_posix()}):
            self.assertEqual(self.machine(self.configuration(**change)), 1, change)
            self.assertNotIn("output.json", self.names())

    def test_exit_1_when_a_program_is_missing(self):
        self.plan()
        with mock.patch.object(command, "Registry", pinned_registry):
            self.assertEqual(self.machine(self.configuration()), 1)
        self.assertIn("is not supplied", self.error)
        self.assertFalse((self.root / "work").exists())
        self.assertNotIn("output.json", self.names())


class Launcher(Base):
    def native(self, *needed):
        made = Native((self.root / "programs").as_posix(), (self.root / "work").as_posix())
        made.prepare(needed)
        return made

    def test_no_pin_no_start(self):
        from dataclasses import replace
        pin = replace(registry().program("P05"), manifest_sha256="0" * 64)
        with self.assertRaisesRegex(ConfigurationFault, "no built program is pinned"):
            self.native(pin)
        self.assertFalse((self.root / "work").exists())
        with self.assertRaisesRegex(ConfigurationFault, "was not prepared"):
            self.native()(pin, "census", ("CensusRequest", "CensusResult"), registry().container("P05"), b"{}")

    def test_another_program_under_the_right_name_is_refused(self):
        folder = self.root / "programs" / "project05"
        (folder / "project05_v0.3.0").mkdir(parents=True)
        (folder / "project05_v0.3.0" / "project05.exe").write_bytes(b"MZ not the program")
        (folder / "manifest.json").write_bytes(b"{}")
        from dataclasses import replace
        pin = replace(registry().program("P05"), manifest_sha256="1" * 64)
        with self.assertRaisesRegex(ConfigurationFault, "was refused"):
            self.native(pin)
        self.assertFalse((self.root / "work").exists())

    def test_paths(self):
        for programs, root in (("programs", "C:/x/work"), ((self.root / "programs").as_posix(), "work"), ((self.root / "programs").as_posix(), self.run.as_posix())):
            with self.assertRaises(ConfigurationFault):
                Native(programs, root).prepare([])

    def test_every_rule_document_of_the_machine_is_packaged(self):
        text = (HERE.parents[1] / "packaging_candidates" / "build.py").read_text(encoding="utf-8")
        for name in ("edges.txt", "programs.txt", "p10.rules.json", "p10.architecture.json"):
            self.assertTrue((HERE / name).is_file() and name in text)
        self.assertTrue(os.path.isdir(HERE))


if __name__ == "__main__":
    unittest.main()
