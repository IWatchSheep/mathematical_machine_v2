"""The build recipe: the Git identity, the clean checkout, the toolchain, and the manifest. No program is built here. R79-01."""

import base64
import contextlib
import hashlib
import io
import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from machine_runner.core import _parse_manifest
from packaging_candidates import build

PAYLOAD = (
    b"tree 4b825dc642cb6eb9a060e54bf8d69288fbee4904\n"
    b"author A <a@example.invalid> 1798761600 +0000\ncommitter A <a@example.invalid> 1798761600 +0000\n\nAn example.\n"
)
# From `git hash-object -t commit --stdin` and from `sha256sum`, not from this program.
SHA1, SHA256 = "d2c03eb4579eed488fab43e45b7b83fa8a664fb1", "9d65ac164926e0eae866e0887bf278f32d60e8f3c6b5cdf39adae3f32fecab95"
LISTED = [{"path": "project02.exe", "sha256": "0" * 64, "size": 1}]


class Identity(unittest.TestCase):
    """OD-23-2."""

    def test_the_identity_of_a_commit(self):
        self.assertEqual(build.identity(PAYLOAD), (SHA1, SHA256))

    def test_every_byte_counts(self):
        for other in (PAYLOAD[:-1], PAYLOAD + b"\n", PAYLOAD.replace(b"\n", b"\r\n")):
            self.assertFalse(set(build.identity(other)) & {SHA1, SHA256})

    def test_the_runner_reads_this_identity_and_no_other(self):
        """The accepted runner wants 64 lower-case digits. The usual 40-digit commit ID is no source_commit."""

        made = json.loads(build.manifest("02", LISTED, SHA256, "6.22.3"))
        self.assertIsNotNone(_parse_manifest(made))
        for wrong in (SHA1, SHA256.upper(), SHA256[:-1], SHA256 + "0", "", None, "g" * 64):
            self.assertIsNone(_parse_manifest(dict(made, source_commit=wrong)), wrong)


class Manifest(unittest.TestCase):
    def test_every_component(self):
        for number in [*build.NAMES, "10"]:
            made = json.loads(build.manifest(number, LISTED, SHA256, "6.22.3"))
            self.assertIsNotNone(_parse_manifest(made))
            self.assertEqual((made["component"], made["artifact_version"], made["interface_version"]), ("P" + number, build.VERSION, build.VERSION))
            self.assertTrue(made["build_recipe"].startswith("PYTHONHASHSEED=1 SOURCE_DATE_EPOCH=1798761600 <locked-python> -m PyInstaller --clean"))
            self.assertNotIn(build.ROOT.as_posix(), build.manifest(number, LISTED, SHA256, "6.22.3").decode("utf-8"))
            self.assertIn("It is no acceptance", made["verification_results"])

    def test_the_version_is_the_one_of_the_components(self):
        import importlib

        for number, name in build.NAMES.items():
            component = importlib.import_module(name + ".component").COMPONENT
            self.assertEqual((component.interface_version, component.artifact_version), (build.VERSION, build.VERSION), number)
        full = importlib.import_module("project10_full_machine")
        self.assertEqual((full.INTERFACE_VERSION, full.ARTIFACT_VERSION), (build.VERSION, build.VERSION))

    def test_the_environment_is_fixed(self):
        with mock.patch.dict(build.os.environ, {"SystemRoot": "C:\\Windows", "PYTHONHASHSEED": "7", "SOURCE_DATE_EPOCH": "1", "PYTHONPATH": "x", "PATH": "x"}):
            made = build.clean_environment(Path("s"))
        self.assertEqual({name: made[name] for name in build.FIXED}, {"PYTHONHASHSEED": "1", "SOURCE_DATE_EPOCH": "1798761600"})
        self.assertEqual((made["PATH"], "PYTHONPATH" in made, made["PYINSTALLER_CONFIG_DIR"]), ("C:\\Windows\\System32;C:\\Windows", False, str(Path("s/config"))))


@unittest.skipUnless(shutil.which("git"), "git is not installed")
class Checkout(unittest.TestCase):
    """Only the committed files, byte for byte, and no other file."""

    def setUp(self):
        held = tempfile.TemporaryDirectory(prefix="build", ignore_cleanup_errors=True)
        self.addCleanup(held.cleanup)
        self.root = Path(held.name).resolve() / "r"
        (self.root / "a").mkdir(parents=True)
        for name, data in ((".gitattributes", b"* text=auto eol=lf\n"), (".gitignore", b"*.pyc\n"), ("a/one.txt", b"1\n2\n"), ("two.bin", b"\0\1")):
            (self.root / name).write_bytes(data)
        self.git("init", "--quiet", "--object-format=sha1")
        self.git("add", ".")
        self.git("-c", "user.name=A", "-c", "user.email=a@example.invalid", "-c", "commit.gpgsign=false", "commit", "--quiet", "-m", "An example.")

    def git(self, *words):
        return subprocess.run(["git", *words], cwd=self.root, check=True, capture_output=True).stdout

    def refused(self, text, root=None):
        with self.assertRaisesRegex(SystemExit, text):
            build.checkout(root or self.root)

    def test_a_clean_checkout(self):
        found = build.checkout(self.root)
        self.assertEqual((found["commit"], found["tree"], found["files"]), (self.git("rev-parse", "HEAD").decode().strip(), self.git("rev-parse", "HEAD^{tree}").decode().strip(), 4))
        self.assertEqual(found["source_commit"], build.identity(self.git("cat-file", "commit", "HEAD"))[1])
        self.assertEqual(len(found["source_commit"]), 64)

    def test_another_file_even_an_ignored_one(self):
        for name in ("more.txt", "a/more.pyc"):
            (self.root / name).write_bytes(b"x")
            self.refused("not a clean checkout")
            (self.root / name).unlink()

    def test_a_missing_or_changed_file(self):
        (self.root / "two.bin").write_bytes(b"\0\2")
        self.refused("two.bin does not have the committed bytes")
        (self.root / "two.bin").unlink()
        self.refused("not a clean checkout")

    def test_line_endings_count(self):
        """Git calls this file unchanged. Its bytes are not the committed ones."""

        (self.root / "a/one.txt").write_bytes(b"1\r\n2\r\n")
        self.git("add", ".")
        self.assertEqual(self.git("status", "--porcelain"), b"")
        self.refused("a/one.txt does not have the committed bytes")

    def test_a_folder_inside_a_checkout_or_outside_of_any(self):
        self.refused("not the top of a Git checkout", self.root / "a")
        with tempfile.TemporaryDirectory(prefix="build") as other:
            self.refused("refused: git rev-parse", other)

    def test_the_output_is_outside(self):
        for place in (build.ROOT, build.ROOT / "dist/new"):
            with self.assertRaisesRegex(SystemExit, "inside the checkout"):
                build.main([str(place), "02"])

    def test_an_object_of_another_name(self):
        with mock.patch.object(build, "identity", return_value=("0" * 40, "0" * 64)):
            self.refused("does not have the name of the commit")


class Toolchain(unittest.TestCase):
    """Stand-ins for the installed wheels and the interpreter. The real ones are judged at each build."""

    def setUp(self):
        held = tempfile.TemporaryDirectory(prefix="build")
        self.addCleanup(held.cleanup)
        self.base = Path(held.name)
        for name in ("python.exe", "python315.dll", "vcruntime140.dll", "wheel.py"):
            (self.base / name).write_bytes(name.encode("ascii"))
        text = (build.ROOT / build.LOCK).read_text(encoding="utf-8")
        self.pins = dict(line.split()[0].split("==") for line in text.splitlines() if "==" in line.split("#")[0])
        self.hash = base64.urlsafe_b64encode(hashlib.sha256(b"wheel.py").digest()).decode("ascii").rstrip("=")
        self.python = {"python_implementation": "CPython", "python_version": "3.15.2", "machine": "AMD64"}
        self.free_threaded = 0

    def run_it(self):
        item = SimpleNamespace(hash=SimpleNamespace(value=self.hash), locate=lambda: self.base / "wheel.py")
        with contextlib.ExitStack() as held:
            held.enter_context(mock.patch.object(build, "version", self.pins.get))
            held.enter_context(mock.patch.object(build, "files", lambda name: [item, SimpleNamespace(hash=None)]))
            held.enter_context(mock.patch.object(build.sys, "base_prefix", str(self.base)))
            held.enter_context(mock.patch.object(build.sysconfig, "get_config_var", lambda name: self.free_threaded))
            for name, value in self.python.items():
                held.enter_context(mock.patch.object(build.platform, name, lambda value=value: value))
            return build.toolchain()

    def refused(self, text):
        with self.assertRaisesRegex(SystemExit, text):
            self.run_it()

    def test_the_locked_one(self):
        found = self.run_it()
        self.assertIn("pyinstaller", found["wheels"])
        self.assertEqual(found["wheels"], {name: {"version": pin, "files": 1} for name, pin in self.pins.items()})
        self.assertEqual(found["interpreter"]["files"]["python.exe"], hashlib.sha256(b"python.exe").hexdigest())
        self.assertEqual(found["lock_sha256"], hashlib.sha256((build.ROOT / build.LOCK).read_bytes()).hexdigest())

    def test_another_version_of_a_wheel(self):
        self.pins["pyinstaller"] = "0"
        self.refused("pyinstaller is 0, the lock has")

    def test_a_changed_installed_file(self):
        (self.base / "wheel.py").write_bytes(b"other")
        self.refused("installed files differ from their wheels")

    def test_another_interpreter(self):
        for name, value in (("python_implementation", "PyPy"), ("python_version", "3.15.1"), ("machine", "ARM64")):
            with self.subTest(name):
                right, self.python = self.python, dict(self.python, **{name: value})
                self.refused("another interpreter")
                self.python = right
        self.free_threaded = 1
        self.refused("another interpreter")


class Build(unittest.TestCase):
    """The steps around the packaging tool, with a stand-in for that tool. No program is made."""

    SOURCE = {"commit": "c" * 40, "source_commit": SHA256, "tree": "t" * 40, "files": 1}

    def run_it(self, code=0, after=None, existing=None):
        held = tempfile.TemporaryDirectory(prefix="build", ignore_cleanup_errors=True)
        self.addCleanup(held.cleanup)
        output = self.output = Path(held.name) / "out"
        for name in existing or ():
            (output / name).mkdir(parents=True)

        def tool(words, cwd, env, **_kept):
            self.assertEqual(words[2:], build.command("02", cwd.as_posix(), build.ROOT.as_posix()))
            self.assertEqual({name: env[name] for name in build.FIXED}, build.FIXED)
            (cwd / "dist/project02/_internal").mkdir(parents=True)
            (cwd / "dist/project02/project02.exe").write_bytes(b"program")
            (cwd / "dist/project02/_internal/a.zip").write_bytes(b"more")
            return SimpleNamespace(stdout="out ", stderr="err", returncode=code)

        with mock.patch.object(build.subprocess, "run", tool), mock.patch.object(build, "checkout", lambda: after or self.SOURCE), \
                mock.patch.object(build, "version", lambda name: "6.22.3"), mock.patch.dict(build.os.environ, {"SystemRoot": "C"}), contextlib.redirect_stdout(io.StringIO()):
            build.build("02", output, self.SOURCE, {"t": 1})

    def test_the_manifest_and_the_record(self):
        self.run_it()
        data = (self.output / "project02/manifest.json").read_bytes()
        made, record = json.loads(data), json.loads((self.output / "records/project02.json").read_bytes())
        self.assertEqual(made["files"], [
            {"path": "_internal/a.zip", "sha256": hashlib.sha256(b"more").hexdigest(), "size": 4},
            {"path": "project02.exe", "sha256": hashlib.sha256(b"program").hexdigest(), "size": 7},
        ])
        self.assertEqual((made["source_commit"], record["manifest_sha256"]), (SHA256, hashlib.sha256(data).hexdigest()))
        self.assertEqual({name: record[name] for name in self.SOURCE}, self.SOURCE)
        self.assertEqual(record["source_digest"], build.source_digest("02"))
        self.assertEqual((self.output / "project02/project02_v1.0.0/project02.exe").read_bytes(), b"program")
        self.assertEqual((self.output / "staging/project02/build.log").read_text(encoding="utf-8"), "out err")

    def test_nothing_is_overwritten(self):
        for name in ("project02", "staging/project02"):
            with self.assertRaisesRegex(SystemExit, "project02 exists"):
                self.run_it(existing=[name])

    def test_a_failed_tool_and_a_changed_checkout_give_no_manifest(self):
        for change, text in (({"code": 1}, "the build of project02 failed"), ({"after": dict(self.SOURCE, files=2)}, "the checkout changed during the build")):
            with self.assertRaisesRegex(SystemExit, text):
                self.run_it(**change)
            self.assertFalse((self.output / "project02/manifest.json").exists())
            self.assertFalse((self.output / "records").exists())

    def test_the_source_digest_names_every_program_by_its_own_files(self):
        found = [build.source_digest(number) for number in [*build.NAMES, "10"]]
        self.assertEqual(len(set(found)), 9)
        self.assertEqual(build.source_digest("02"), found[0])

    def test_the_rules_of_all_four_counts_are_packaged(self):
        listed = [source.rpartition("/")[2] for source, _place in build.data_files("10")]
        self.assertEqual([n for n in range(20) if "p01.n%d.rules.json" % n in listed and "p01.n%d.architecture.json" % n in listed], [1, 4, 6, 12])


if __name__ == "__main__":
    unittest.main()
