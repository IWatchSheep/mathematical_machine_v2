"""Build the candidate programs of PROJECT-02 to PROJECT-10.

    <locked python> packaging_candidates/build.py <new output folder> 02 03 ... | 10

The locked interpreter is CPython 3.15.2 with the hash-locked wheels of
project01_ordered_units/packaging_design/packaging-lock.txt. The recipe is the
accepted PROJECT-01 recipe with the component's own name and rule documents.
Output: <folder>/projectNN/manifest.json and <folder>/projectNN/projectNN_v0.3.0/.
An existing target is refused; nothing accepted is written to.

These are candidates. Version 0.3.0 states that no release was accepted.
"""

import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION = "0.3.0"
SHARED = ("machine_exchange", "machine_runner", "machine_sorter", "machine_component")
ACCEPTED = ("machine_exchange", "machine_runner", "machine_sorter", "project01_ordered_units")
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


def source_digest(number):
    """A digest of every source file the program can contain. The tree is not committed."""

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


def clean_environment():
    """Only the system folders on PATH, so no other program's DLLs are collected."""

    windows = os.environ["SystemRoot"]
    kept = {name: os.environ[name] for name in ("SystemRoot", "TEMP", "TMP", "LOCALAPPDATA", "APPDATA", "USERPROFILE", "COMSPEC") if name in os.environ}
    return dict(kept, PATH=";".join((windows + "\\System32", windows)))


def _move(source, target):
    """Windows can refuse for a moment while a scanner holds a new executable open."""

    for _attempt in range(20):
        try:
            return source.rename(target)
        except PermissionError:
            time.sleep(0.5)
    return source.rename(target)


def build(number, output):
    name = "project" + number
    target, staging = output / name, output / "staging" / name
    if target.exists() or staging.exists():
        raise SystemExit("refused: %s exists" % target)
    staging.mkdir(parents=True)
    done = subprocess.run(
        [sys.executable, *command(number, staging.as_posix(), ROOT.as_posix())], cwd=staging, capture_output=True, text=True,
        env=clean_environment(),
    )
    (staging / "build.log").write_text(done.stdout + done.stderr, encoding="utf-8")
    if done.returncode:
        raise SystemExit("the build of %s failed; see its build.log" % name)
    target.mkdir()
    folder = target / ("%s_v%s" % (name, VERSION))
    _move(staging / "dist" / name, folder)
    files = [
        {"path": path.relative_to(folder).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "size": path.stat().st_size}
        for path in sorted(folder.rglob("*")) if path.is_file()
    ]
    manifest = {
        "artifact_version": VERSION, "interface_version": VERSION, "component": "P" + number,
        "build_recipe": " ".join(["<locked-python>", *command(number, "<staging-root>", "<checkout>")]),
        "bundled": [[item, "1.0.0" if item in ACCEPTED else VERSION] for item in SHARED + USES[number]],
        "files": files, "packaging_tool_version": version("pyinstaller"), "python_version": platform.python_version(),
        "source_commit": source_digest(number),
        "verification_results": "Unaccepted candidate of Assignment 79. source_commit is a digest of the source files, because nothing was committed. Test results stand in the review records, not here.",
    }
    data = json.dumps(manifest, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    (target / "manifest.json").write_bytes(data)
    print(name, len(files), "files, manifest", hashlib.sha256(data).hexdigest(), flush=True)


if __name__ == "__main__":
    where = Path(sys.argv[1]).resolve()
    where.mkdir(parents=True, exist_ok=True)
    for item in sys.argv[2:]:
        build(item, where)
