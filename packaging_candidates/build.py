"""Build the programs of PROJECT-02 to PROJECT-10 from a clean Git checkout.

    <locked python> -B packaging_candidates/build.py <new output folder> 02 03 ... | 10

Run it in a fresh checkout that holds the committed files and nothing else. The
locked interpreter is CPython 3.15.2 with the hash-locked wheels of
project01_ordered_units/packaging_design/packaging-lock.txt. The recipe is the
accepted PROJECT-01 recipe with the component's own name and rule documents, and
with a fixed hash seed and a fixed build time, so that two builds of one commit
have equal bytes. Output, outside the checkout:

    <folder>/projectNN/manifest.json
    <folder>/projectNN/projectNN_v1.0.0/
    <folder>/records/projectNN.json   commit, tree, source digest, toolchain

``source_commit`` in the manifest is the 64-digit identity of OD-23-2: SHA-256
of the exact bytes of the Git commit object. SHA-1 of the same bytes has to be
the commit ID. PROJECT-10 holds the manifest digests of PROJECT-02 to 09, so
these are built first, from an earlier commit than PROJECT-10.

Building is not accepting. A manifest says nothing about an acceptance; that is
in the completion records. An existing target is refused.
"""

import base64
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import sysconfig
import time
from importlib.metadata import files, version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "1.0.0"
FIXED = {"PYTHONHASHSEED": "1", "SOURCE_DATE_EPOCH": "1798761600"}  # 2027-01-01T00:00:00Z
LOCK = "project01_ordered_units/packaging_design/packaging-lock.txt"
SHARED = ("machine_exchange", "machine_runner", "machine_sorter", "machine_component")
NAMES = {
    "02": "project02_uniform_fitting", "03": "project03_subdivisions_cycles", "04": "project04_row1",
    "05": "project05_trajectories", "06": "project06_divisibility", "07": "project07_journeys",
    "08": "project08_outcomes_logic", "09": "project09_common_language",
}
USES = {
    "02": ("project01_ordered_units",), "03": ("project01_ordered_units", NAMES["02"]), "04": ("project01_ordered_units", NAMES["02"]),
    "05": ("project01_ordered_units",), "06": (), "07": ("project01_ordered_units",), "08": (), "09": ("project01_ordered_units",), "10": (),
}


def data_files(number):
    """The rule documents a program reads beside its code, at the same relative place."""

    if number != "10":
        folder = NAMES[number] + "/rules"
        return [(folder + "/p%s.%s.json" % (number, kind), folder) for kind in ("rules", "architecture")]
    full = "project10_full_machine/rules"
    found = [(full + "/" + name, full) for name in ("edges.txt", "programs.txt", "p10.rules.json", "p10.architecture.json")]
    counts = "project01_ordered_units/integration_design/data"
    found += [(counts + "/p01.n%d.%s.json" % (n, kind), counts) for n in (1, 4, 6, 12) for kind in ("rules", "architecture")]
    for other in NAMES:
        found += data_files(other)
    return found


def identity(payload):
    """(SHA-1, SHA-256) of the Git commit object with these exact payload bytes. OD-23-2."""

    data = b"commit " + str(len(payload)).encode("ascii") + b"\0" + payload
    return hashlib.sha1(data).hexdigest(), hashlib.sha256(data).hexdigest()


def _git(*words, root=None):
    done = subprocess.run(["git", *words], cwd=root or ROOT, capture_output=True)
    if done.returncode:
        raise SystemExit("refused: git %s: %s" % (words[0], done.stderr.decode("utf-8", "replace").strip()))
    return done.stdout


def checkout(root=None):
    """The commit, its identity, and its tree. Every file has to be the committed one, byte for byte, and no other may be there."""

    root = Path(root or ROOT)
    if Path(_git("rev-parse", "--show-toplevel", root=root).decode("utf-8").strip()).resolve() != root.resolve():
        raise SystemExit("refused: not the top of a Git checkout")
    commit = _git("rev-parse", "HEAD", root=root).decode("ascii").strip()
    sha1, sha256 = identity(_git("cat-file", "commit", commit, root=root))
    if sha1 != commit:
        raise SystemExit("refused: the commit object does not have the name of the commit")
    wanted = {}
    for row in _git("ls-tree", "-r", "-z", commit, root=root).split(b"\0")[:-1]:
        about, name = row.split(b"\t", 1)
        wanted[name.decode("utf-8")] = about.split()[2].decode("ascii")
    found = {path.relative_to(root).as_posix() for path in root.rglob("*") if path.is_file() and path.relative_to(root).parts[0] != ".git"}
    if found != set(wanted):
        raise SystemExit("refused: not a clean checkout: %s" % sorted(found ^ set(wanted))[:5])
    for name, blob in wanted.items():
        data = (root / name).read_bytes()
        if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != blob:
            raise SystemExit("refused: %s does not have the committed bytes" % name)
    return {"commit": commit, "source_commit": sha256, "tree": _git("rev-parse", commit + "^{tree}", root=root).decode("ascii").strip(), "files": len(wanted)}


def toolchain():
    """The interpreter and the installed wheels. Each version has to be the locked one, and each installed file the one its wheel listed."""

    pins = dict(re.findall(r"^([a-z0-9-]+)==(\S+)", (ROOT / LOCK).read_text(encoding="utf-8"), re.M))
    wheels, changed = {}, []
    for name, pin in pins.items():
        if version(name) != pin:
            raise SystemExit("refused: %s is %s, the lock has %s" % (name, version(name), pin))
        listed = [item for item in files(name) if item.hash is not None]
        changed += [str(item) for item in listed if base64.urlsafe_b64encode(hashlib.sha256(item.locate().read_bytes()).digest()).rstrip(b"=").decode("ascii") != item.hash.value]
        wheels[name] = {"version": pin, "files": len(listed)}
    if changed:
        raise SystemExit("refused: installed files differ from their wheels: %s" % changed[:5])
    found = {"implementation": platform.python_implementation(), "version": platform.python_version(), "machine": platform.machine(), "Py_GIL_DISABLED": sysconfig.get_config_var("Py_GIL_DISABLED") or 0}
    if found != {"implementation": "CPython", "version": "3.15.2", "machine": "AMD64", "Py_GIL_DISABLED": 0}:
        raise SystemExit("refused: another interpreter: %s" % found)
    base = Path(sys.base_prefix)
    found["files"] = {name: hashlib.sha256((base / name).read_bytes()).hexdigest() for name in ("python.exe", "python315.dll", "vcruntime140.dll")}
    return {"interpreter": found, "wheels": wheels, "lock_sha256": hashlib.sha256((ROOT / LOCK).read_bytes()).hexdigest()}


def source_digest(number):
    """A digest of every source file the program can contain. It stands in the build record, beside the commit."""

    folders = SHARED + USES[number] + ((NAMES[number],) if number != "10" else ("project10_integration", "project10_full_machine"))
    files = sorted(path for folder in folders for path in (ROOT / folder).rglob("*.py") if "tests" not in path.parts)
    files += [ROOT / name for name, _place in data_files(number)]
    lines = ["%s %s" % (hashlib.sha256(path.read_bytes()).hexdigest(), path.relative_to(ROOT).as_posix()) for path in files]
    return hashlib.sha256("\n".join(sorted(set(lines))).encode("utf-8")).hexdigest()


def command(number, staging, root):
    name = "project" + number
    entry = "project10_full_machine/__main__.py" if number == "10" else NAMES[number] + "/cli.py"
    words = [
        "-m", "PyInstaller", "--clean", "--onedir", "--name", name, "--contents-directory", "_internal",
        "--distpath", staging + "/dist", "--workpath", staging + "/work", "--specpath", staging + "/spec", "--paths", root,
    ]
    for source, place in data_files(number):
        words += ["--add-data", "%s/%s:%s" % (root, source, place)]
    return words + [root + "/" + entry]


def clean_environment(staging):
    """Only the system folders on PATH, so no other program's DLLs are collected. A fixed hash seed and build time; a cache of its own."""

    windows = os.environ["SystemRoot"]
    kept = {name: os.environ[name] for name in ("SystemRoot", "TEMP", "TMP", "LOCALAPPDATA", "APPDATA", "USERPROFILE", "COMSPEC") if name in os.environ}
    return dict(kept, PATH=";".join((windows + "\\System32", windows)), PYINSTALLER_CONFIG_DIR=str(staging / "config"), PYTHONDONTWRITEBYTECODE="1", **FIXED)


def _move(source, target):
    """Windows can refuse for a moment while a scanner holds a new executable open."""

    for _attempt in range(20):
        try:
            return source.rename(target)
        except PermissionError:
            time.sleep(0.5)
    return source.rename(target)


def manifest(number, listed, source_commit, tool_version):
    """The bytes of manifest.json, in the form that the accepted runner reads."""

    recipe = ["%s=%s" % pair for pair in sorted(FIXED.items())] + ["<locked-python>", *command(number, "<staging-root>", "<checkout>")]
    return json.dumps({
        "artifact_version": VERSION, "interface_version": VERSION, "component": "P" + number, "build_recipe": " ".join(recipe),
        "bundled": [[item, VERSION] for item in SHARED + USES[number]],
        "files": listed, "packaging_tool_version": tool_version, "python_version": platform.python_version(), "source_commit": source_commit,
        "verification_results": "Not recorded here. This manifest was written at the end of the build, before any test of the program. It is no acceptance; see the completion record of the component.",
    }, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def build(number, output, source, tools):
    name = "project" + number
    target, staging = output / name, output / "staging" / name
    if target.exists() or staging.exists():
        raise SystemExit("refused: %s exists" % target)
    staging.mkdir(parents=True)
    done = subprocess.run(
        [sys.executable, "-B", *command(number, staging.as_posix(), ROOT.as_posix())], cwd=staging, capture_output=True, text=True,
        env=clean_environment(staging),
    )
    (staging / "build.log").write_text(done.stdout + done.stderr, encoding="utf-8")
    if done.returncode:
        raise SystemExit("the build of %s failed; see its build.log" % name)
    target.mkdir()
    folder = target / ("%s_v%s" % (name, VERSION))
    _move(staging / "dist" / name, folder)
    listed = [
        {"path": path.relative_to(folder).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "size": path.stat().st_size}
        for path in sorted(folder.rglob("*")) if path.is_file()
    ]
    if checkout() != source:
        raise SystemExit("refused: the checkout changed during the build")
    data = manifest(number, listed, source["source_commit"], version("pyinstaller"))
    (target / "manifest.json").write_bytes(data)
    record = dict(source, component="P" + number, artifact_version=VERSION, manifest_sha256=hashlib.sha256(data).hexdigest(), source_digest=source_digest(number), environment=FIXED, toolchain=tools)
    (output / "records").mkdir(exist_ok=True)
    (output / "records" / (name + ".json")).write_text(json.dumps(record, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(name, len(listed), "files, manifest", record["manifest_sha256"], "commit", source["commit"], flush=True)


def main(words):
    where = Path(words[0]).resolve()
    if where == ROOT or ROOT in where.parents:
        raise SystemExit("refused: the output folder is inside the checkout")
    source, tools = checkout(), toolchain()
    where.mkdir(parents=True, exist_ok=True)
    for item in words[1:]:
        build(item, where, source, tools)


if __name__ == "__main__":
    main(sys.argv[1:])
