"""D77-05 and O77-06: aliases, exchanged folders, stale files, and changed trust are refused before any write."""

import contextlib
import hashlib
import io
import json
import os
import shutil
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest import mock

from project10_full_machine import command, places, registry as trust
from project10_full_machine.launch import Native
from project10_full_machine.places import Folder, Supplied, belongs, new_folder, read, separate
from project10_full_machine.registry import HERE, ConfigurationFault, Registry
from project10_full_machine.tests import test_command
from project10_full_machine.tests.standin import registry


def link(target, place):
    """A second name for a folder: a junction on Windows, which needs no privilege, a symbolic link elsewhere."""

    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(target), str(place))
    else:
        os.symlink(target, place, target_is_directory=True)


def unlink(place):
    os.rmdir(place) if os.name == "nt" else os.unlink(place)


def tree(folder):
    return sorted(path.relative_to(folder).as_posix() for path in Path(folder).rglob("*"))


class Files(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="p10p"))
        self.addCleanup(shutil.rmtree, self.root)
        self.at = self.root.as_posix()
        (self.root / "real" / "in").mkdir(parents=True)
        link(self.root / "real", self.root / "alias")
        self.addCleanup(unlink, self.root / "alias")

    def refused(self, text, call, *given, **named):
        before = tree(self.root)
        with self.assertRaisesRegex(ConfigurationFault, text):
            call(*given, **named)
        self.assertEqual(tree(self.root), before)


class Judging(Files):
    def test_folders(self):
        Folder(self.at + "/real/in")
        (self.root / "file").write_bytes(b"x")
        for path in ("/alias", "/alias/in", "/none", "/file", "/file/in"):
            self.refused("not an ordinary folder", Folder, self.at + path)
        for path in ("real", "", ".", self.at + "/real/../real", self.at + "/real/", self.at + "//real", self.at + "/./real", "//server/share"):
            self.refused("not an exact absolute path", Folder, path)

    def test_another_spelling(self):
        """Another case is another name for the same folder on Windows and no folder on Linux; a short 8.3 name is refused too."""

        made = Folder(self.at + "/real")
        with mock.patch.object(places.os.path, "realpath", return_value=self.at + "/other"):
            self.refused("another spelling", Folder, self.at + "/real")
        with mock.patch.object(places.os.path, "realpath", side_effect=OSError):
            self.refused("cannot be judged", Folder, self.at + "/real")
        with mock.patch.object(places, "chain", return_value=(places.UNKNOWN,)):
            self.refused("cannot be judged", Folder, self.at + "/real")
        made.check()

    def test_a_folder_that_was_exchanged(self):
        """The folder, or one above it, is replaced between the check and the write."""

        for exchanged in ("real/in", "real"):
            made = Folder(self.at + "/real/in")
            (self.root / exchanged).rename(self.root / "moved")
            (self.root / "real/in").mkdir(parents=True)
            for call, given in ((made.create, ("a", b"x")), (made.publish, ("a", b"x")), (made.folder, ("a",)), (made.names, ())):
                self.refused("was exchanged", call, *given)
            shutil.rmtree(self.root / exchanged)
            link(self.root / "moved", self.root / exchanged)
            self.refused("was exchanged", made.create, "a", b"x")
            unlink(self.root / exchanged)
            (self.root / "moved").rename(self.root / exchanged)
            made.create("a", b"x")
            (self.root / "real/in/a").unlink()

    def test_a_folder_is_known_with_every_folder_above_it(self):
        above = [self.root / "real/in", *(self.root / "real/in").parents]
        self.assertEqual(Folder(self.at + "/real/in").identities, tuple(places.file_identity(path.as_posix()) for path in above))
        self.assertGreater(len(above), 3)

    def test_nothing_is_replaced(self):
        made = Folder(self.at + "/real/in")
        made.publish("out", b"one")
        self.refused("stale-output", made.create, "out", b"two")
        with self.assertRaisesRegex(ConfigurationFault, "exists already"):
            made.publish("out", b"two")
        self.assertEqual(tree(self.root / "real/in"), ["out", "out.partial"])
        self.assertEqual((self.root / "real/in/out").read_bytes(), b"one")
        self.refused("stale-output", made.publish, "out", b"three")
        self.refused("was not made", made.folder, "out")
        with mock.patch.object(places.os, "rename" if os.name == "nt" else "link", side_effect=PermissionError):
            with self.assertRaisesRegex(ConfigurationFault, "PermissionError"):
                made.publish("other", b"x")
        self.assertNotIn("other", tree(self.root / "real/in"))

    def test_new_folders(self):
        self.assertEqual(new_folder(self.at + "/real/new").path, self.at + "/real/new")
        for path, text in (("/real/new", "exists already"), ("/alias", "exists already"), ("/alias/new", "not an ordinary"), ("/none/new", "not an ordinary")):
            self.refused(text, new_folder, self.at + path)
        self.refused("not a new folder", new_folder, Path(self.at).anchor.replace("\\", "/"))

    def test_separate(self):
        (self.root / "two").mkdir()
        separate(one=self.at + "/real", two=self.at + "/two")
        separate(one=self.at + "/real/a", two=self.at + "/real/b")
        separate(one=self.at + "/real/in2", two=self.at + "/real/in")
        for a, b in (("/real", "/real"), ("/real", "/real/in"), ("/real/in", "/real"), ("/real", "/real/new"), ("/real/new", "/real")):
            self.refused("the a and the other b are not separate", separate, a=self.at + a, other_b=self.at + b)
        for a, b in (("/alias", "/two"), ("/two", "/alias/new"), ("/two", "/none/new")):
            self.refused("not an ordinary folder", separate, a=self.at + a, b=self.at + b)
        # Two names of one folder that no spelling shows, for example a mounted volume.
        real = Folder(self.at + "/real").identities
        with mock.patch.object(places, "chain", lambda path: real):
            self.refused("not separate", separate, a=self.at + "/real", b=self.at + "/two")

    def test_reading(self):
        (self.root / "real/f").write_bytes(b"data")
        self.assertEqual(read(self.at + "/real/f"), b"data")
        self.assertEqual(read(self.at + "/real/f", 4), b"data")
        self.refused("size limit", read, self.at + "/real/f", 3)
        for path in ("/alias/f", "/real/none", "/real/in", "/none/f"):
            self.refused("ordinary", read, self.at + path)

    def test_places_that_belong_to_something(self):
        self.assertFalse(belongs(self.at + "/real/in"))
        (self.root / "real/manifest.json").write_bytes(b"{}")
        self.assertFalse(belongs(self.at + "/real/in"))
        (self.root / "real/real_v1").mkdir()
        self.assertTrue(belongs(self.at + "/real/in") and belongs(self.at + "/real"))
        for name in ("programs", "requests"):
            (self.root / "two" / name).mkdir(parents=True)
        self.assertFalse(belongs(self.at + "/two"))
        (self.root / "two/store").mkdir()
        self.assertTrue(belongs(self.at + "/two/programs"))


class Programs(Files):
    """One small supplied program. Each difference from its pinned manifest refuses it."""

    def setUp(self):
        super().setUp()
        self.inner = self.root / "real/project05/project05_v0.3.0"
        (self.inner / "_internal/deep").mkdir(parents=True)
        self.content = {"project05.exe": b"MZ", "_internal/a.dll": b"aa", "_internal/deep/b": b""}
        for name, data in self.content.items():
            (self.inner / name).write_bytes(data)
        self.pin = None
        self.manifest([(name, hashlib.sha256(data).hexdigest(), len(data)) for name, data in self.content.items()])

    def manifest(self, rows):
        data = json.dumps({"files": [{"path": a, "sha256": b, "size": c} for a, b, c in rows]}).encode("utf-8")
        (self.inner.parent / "manifest.json").write_bytes(data)
        self.pin = replace(registry().program("P05"), manifest_sha256=hashlib.sha256(data).hexdigest())

    def test_installed_as_it_is(self):
        made = Supplied(self.at + "/real", self.pin)
        place = made.install(new_folder(self.at + "/w"))
        self.assertEqual(place, self.at + "/w/project05")
        self.assertEqual(tree(self.root / "w/project05"), tree(self.inner.parent))
        for name, data in self.content.items():
            self.assertEqual((self.root / "w/project05/project05_v0.3.0" / name).read_bytes(), data)

    def test_each_difference(self):
        def call(text):
            self.refused("the program project05 was refused: .*" + text, Supplied, self.at + "/real", self.pin)
        (self.inner / "project05.exe").write_bytes(b"MY")
        call("not the file of its manifest")
        (self.inner / "project05.exe").write_bytes(b"MZ!")
        call("not the file of its manifest")
        (self.inner / "project05.exe").write_bytes(b"MZ")
        for extra in (self.inner / "new", self.inner / "_internal/deep/new", self.inner.parent / "new", self.inner.parent / "other/new"):
            extra.parent.mkdir(exist_ok=True)
            extra.write_bytes(b"")
            call("not those of its manifest")
            extra.unlink()
        link(self.root / "real/in", self.inner / "_internal/linked")
        call("linked is a")
        unlink(self.inner / "_internal/linked")
        (self.inner / "_internal/a.dll").unlink()
        call("not those of its manifest")
        (self.inner / "_internal/a.dll").write_bytes(b"aa")
        (self.inner.parent / "manifest.json").write_bytes((self.inner.parent / "manifest.json").read_bytes() + b" ")
        call("not the pinned one")
        for path in ("../in/x", "/x", "C:/x", "a//b", "con\\x"):
            self.manifest([(path, "0" * 64, 0)])
            call("unsafe path")

    def test_names_and_pins(self):
        self.refused("no built program is pinned", Supplied, self.at + "/real", replace(self.pin, manifest_sha256="0" * 64))
        self.refused("is not supplied", Supplied, self.at + "/real/in", self.pin)
        self.refused("ordinary folder", Supplied, self.at + "/alias", self.pin)

    def test_a_file_exchanged_after_the_check(self):
        made, target = Supplied(self.at + "/real", self.pin), new_folder(self.at + "/w")
        (self.inner / "_internal/a.dll").write_bytes(b"bb")
        with self.assertRaisesRegex(ConfigurationFault, "not the file of its manifest"):
            made.install(target)
        self.assertFalse((self.root / "w/project05/manifest.json").exists())


class Calls(test_command.Base):
    """The reviewer's probe and its neighbours: exit 1 and not one new file or folder."""

    def refused(self, text, call, *given):
        before = tree(self.root)
        self.assertEqual(call(*given), 1, self.error)
        self.assertRegex(self.error, text)
        self.assertEqual(tree(self.root), before)

    def setUp(self):
        super().setUp()
        link(self.root / "run", self.root / "alias")
        self.addCleanup(unlink, self.root / "alias")

    def test_plan_through_an_alias(self):
        self.refused("ordinary folder", self.call, "plan", "--fixtures", self.fixture, "--output", self.root / "alias")
        (self.run / "in").mkdir()
        self.refused("ordinary folder", self.call, "plan", "--fixtures", self.fixture, "--output", self.root / "alias/in")
        self.refused("not empty", self.call, "plan", "--fixtures", self.fixture, "--output", self.run)
        link(self.root, self.root / "programs/up")
        self.refused("ordinary", self.call, "plan", "--fixtures", self.root / "programs/up/m.json", "--output", self.run / "in")
        unlink(self.root / "programs/up")

    def test_plan_into_a_program_or_an_earlier_run(self):
        (self.root / "programs/project05/project05_v1").mkdir(parents=True)
        (self.root / "programs/project05/manifest.json").write_bytes(b"{}")
        self.refused("belongs to an installed program", self.call, "plan", "--fixtures", self.fixture, "--output", self.root / "programs/project05/project05_v1")
        (self.root / "own/here").mkdir(parents=True)
        with mock.patch.object(command, "own_folder", return_value=(self.root / "own").as_posix()):
            self.refused("not separate", self.call, "plan", "--fixtures", self.fixture, "--output", self.root / "own/here")

    def test_machine_through_an_alias(self):
        self.plan()
        alias = (self.root / "alias").as_posix()
        for change in ({"work_root": alias + "/w"}, {"programs": alias}, {"work_root": alias}):
            self.refused("ordinary folder", self.machine, self.configuration(**change))
        config = self.configuration()
        self.refused("ordinary folder", self.call, "machine", "--config", config, "--input", alias + "/input.json", "--output", alias + "/output.json")
        link(self.root, self.root / "programs/up")
        self.refused("ordinary folder", self.machine, self.root / "programs/up/config.json")
        unlink(self.root / "programs/up")

    def test_places_inside_each_other(self):
        self.plan()
        at = self.root.as_posix()
        for change in ({"work_root": at + "/run/w"}, {"work_root": at + "/programs/w"}, {"programs": at}, {"programs": at + "/run"}, {"programs": at + "/run/fixtures"}):
            self.refused("not separate", self.machine, self.configuration(**change))
        for name in ("programs", "requests", "store"):
            (self.root / "old" / name).mkdir(parents=True)
        self.refused("earlier run", self.machine, self.configuration(work_root=at + "/old/w"))

    def test_stale_and_foreign_files(self):
        self.plan()
        config = self.configuration()
        for name in ("problems.csv", "output.json.partial", "more"):
            (self.run / name).write_bytes(b"old")
            self.refused("and nothing else", self.machine, config)
            (self.run / name).unlink()
        one = next((self.run / "fixtures").iterdir())
        for name in ("0" * 64 + ".json", "notes.txt"):
            (self.run / "fixtures" / name).write_bytes(one.read_bytes())
            self.refused("not named by its digest", self.machine, config)
            (self.run / "fixtures" / name).unlink()
        one.write_bytes(one.read_bytes() + b" ")
        self.refused("not named by its digest", self.machine, config)
        (self.run / "input.json").unlink()
        self.refused("and nothing else", self.machine, config)

    def test_configurations(self):
        self.plan()
        for change in ({"timeout_ms": 0}, {"timeout_ms": -1}, {"timeout_ms": 86400001}):
            self.refused("a whole number from 1", self.machine, self.configuration(**change))
        config = self.configuration()
        text = config.read_text(encoding="utf-8")
        for wrong in (text[:-1] + ', "timeout_ms": 5}', "{", "\ufeff" + text, "[" * 100000):
            config.write_text(wrong, encoding="utf-8")
            self.refused("the configuration", self.machine, config)
        config.write_bytes(b"\xff\xfe")
        self.refused("no JSON document", self.machine, config)

    def test_the_time_limits_themselves(self):
        for limit in (1, 86400000):
            self.assertEqual(Native((self.root / "programs").as_posix(), (self.root / "w").as_posix(), limit).timeout_ms, limit)

    def test_a_request_without_its_fixtures_is_refused(self):
        """Exit 2: the paths are right, and the request names a document that is not there."""

        self.plan()
        shutil.rmtree(self.run / "fixtures")
        self.assertEqual(self.machine(self.configuration()), 2)
        self.assertEqual(sorted(path.name for path in self.run.iterdir()), ["input.json", "output.json", "problems.csv"])

    def test_programs_are_judged_before_the_work_root(self):
        self.plan()
        self.refused("no built program is pinned|is not supplied", self.machine, self.configuration())

    def test_a_native_launcher_writes_nothing_when_it_is_made(self):
        alias = (self.root / "alias").as_posix()
        for programs, work in ((self.root / "programs", alias + "/w"), (alias, self.root / "w"), (self.root / "programs", self.root / "programs/w")):
            before = tree(self.root)
            with self.assertRaises(ConfigurationFault):
                Native(Path(programs).as_posix(), Path(work).as_posix())
            self.assertEqual(tree(self.root), before)
        before = tree(self.root)
        Native((self.root / "programs").as_posix(), (self.root / "w").as_posix())
        self.assertEqual(tree(self.root), before)


class Trust(test_command.Base):
    """A changed rule text, pin, or rule document stops both commands before any write."""

    def stopped(self, text):
        with contextlib.redirect_stderr(io.StringIO()) as error:
            code = command.main(["plan", "--fixtures", self.fixture.as_posix(), "--output", self.run.as_posix()])
        self.assertEqual((code, self.names()), (1, []))
        self.assertIn(text, error.getvalue())

    def test_the_rule_texts(self):
        here = self.root / "rules"
        for name in ("edges.txt", "programs.txt"):
            shutil.copytree(HERE, here)
            with mock.patch.object(trust, "HERE", here):
                Registry()
                (here / name).write_bytes((here / name).read_bytes() + b"\n")
                self.stopped("the rule text %s is not the pinned one" % name)
                (here / name).unlink()
                self.stopped("the rule text %s cannot be read" % name)
            shutil.rmtree(here)

    def test_the_rule_documents_of_every_component(self):
        """One changed letter, a missing file, and another schema version, for all thirteen pins."""

        lines = (HERE / "programs.txt").read_text(encoding="utf-8").splitlines()
        rows = [line for line in lines if line and not line.startswith("#")]
        self.assertEqual(len(rows), 13)
        real = Path.read_bytes
        for row in rows:
            _component, folder, stem, *_rest = row.split()
            wanted = (trust.ROOT / folder / (stem + ".rules.json"))
            with mock.patch.object(Path, "read_bytes", lambda path: real(path).replace(b"P", b"Q", 1) if path == wanted else real(path)):
                self.stopped("the rule documents of %s are not the pinned ones" % stem)
            def gone(path):
                if path == wanted:
                    raise FileNotFoundError(path)
                return real(path)
            with mock.patch.object(Path, "read_bytes", gone):
                self.stopped("the rule documents of %s cannot be read" % stem)
            cells = row.split()
            cells[6] = "1.0.1"
            with self.assertRaisesRegex(ConfigurationFault, "another schema"):
                Registry(programs="\n".join(" ".join(cells) if line == row else line for line in lines)).open_all()


if __name__ == "__main__":
    unittest.main()
