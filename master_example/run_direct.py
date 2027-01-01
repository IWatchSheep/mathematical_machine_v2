"""Every command of the built programs, started directly. README §F.5, §G.8.

    python -m master_example.run_direct LABEL PROGRAMS WORK RAW [GROUP ...]

Each case starts one executable as the runner does: a run folder with a 32-hex
name, input.json in it, the folder as working directory. The cases that the
full machine does not plan are here: fit-set, refine, the refused inputs, and
the N-IDs of one component. The group ``machine`` starts project10.exe with
damaged programs and wrong calls. The record names no folder of this computer.
"""

import hashlib
import json
import platform
import shutil
import subprocess
import sys
import time
import uuid
from fractions import Fraction as F
from importlib import import_module
from pathlib import Path

from machine_component.testing import request_bytes
from master_example import fixtures, m, raw
from master_example.expected import pick
from project10_full_machine.machine import fixture_document
from project10_full_machine.registry import Registry

def changed(field, index, **cells):
    """The accepted journey of M with one contradicting row. D77-01."""

    from project07_journeys.tests.test_project07 import request
    fields = request()
    fields[field][index].update(cells)
    return fields


def counted(**change):
    """Row counts for n = 6; ``change``: field -> function of its rows. D77-03."""

    from project09_common_language.tests.test_project09 import counted as rows
    fields = rows(6)
    for name, edit in change.items():
        edit(fields[name])
    return fields


NAMES = {
    "02": "project02_uniform_fitting", "03": "project03_subdivisions_cycles", "04": "project04_row1", "05": "project05_trajectories",
    "06": "project06_divisibility", "07": "project07_journeys", "08": "project08_outcomes_logic", "09": "project09_common_language",
}


def lattices(a, b, **more):
    rows = [{"lattice_id": name, "width": F(w), "offset": F(o)} for name, (w, o) in (("a1", a), ("b1", b))]
    return dict({"lattices": rows, "lattice_a": "a1", "lattice_b": "b1"}, **more)


def sets(*points):
    return {"sets": [{"set_id": "s%d" % k, "mode": "given", "points": [F(t) for t in item]} for k, item in enumerate(points)]}


def outcome(parts, shape, reference, valence="success"):
    n = sum(parts)
    return {
        "journey": [{"journey_id": "journey", "status": "main-journey", "first_arrival_index": 6, "last_index": 6, "episode_status": "produced"}],
        "valuation": [{"episode_ref": "episode", "valence": valence, "reference_c": reference}],
        "episode": [{"episode_id": "episode", "journey_id": "journey", "n2": 8, "n3": 12, "n1": n, "skeleton_chain_id": "skeleton"}],
        "curve": [{"curve_id": "terminal", "n1": n, "composition": list(parts)}],
        "shape": [{"curve_id": "terminal", "representation": "polygon", "class": shape}],
    }


def curve(*parts):
    return [{"curve_id": "c", "n1": sum(parts), "composition": list(parts)}]


def integers(*values):
    return [{"integer_id": "i%d" % k, "value": v, "role": "other"} for k, v in enumerate(values)]


def piece(**change):
    return dict({key: value for key, value in m.PIECE.items()}, **change)


def classes(payload):
    return [dict(pick(payload, "shapes", "representation", "class", curve_id=c)) for c in pick(payload, "curves", "curve_id")]


# (group, case, number, command, request fields or bytes change, expected exit, check of the payload or text of the refusal)
CASES = [
    ("fit", "N-2 empty and singleton", "02", "fit-set", sets((), ("0",)), 0, lambda p: pick(p, "fits", "status") == ["unconstrained"] * 2),
    ("fit", "fit-set of three sets", "02", "fit-set", sets(("0", "2", "4"), ("4", "11/2", "7"), ("1/3", "5/6")), 0, lambda p: pick(p, "lattices", "width", "offset") == [("2", "0"), ("3/2", "1"), ("1/2", "1/3")]),
    ("fit", "points not increasing", "02", "fit-set", sets(("1", "0")), 2, "increasing"),
    ("fit", "N-3 a float", "02", "fit-rows", ({"rows": [m.ROWS[0]], "sounds": m.sounds("row2", [("0", "1/2")]), "modes": ["G"]}, b'"1/2"', b"0.5"), 2, "/payload/sounds/0/end"),
    ("fit", "skeleton with a gap", "02", "skeleton", {"rows": [m.ROWS[0]], "sounds": m.sounds("row2", [("0", "2")], [("3", "4")], [("4", "6")])}, 0, lambda p: pick(p, "chains", "n", "cuts") == [(6, [2, 3, 4])]),
    ("merge", "M-0", "03", "merge", lattices(("4", 0), ("3", 0)), 0, lambda p: (pick(p, "m1", "width"), pick(p, "period", "lcm"), pick(p, "chains", "cuts")) == (["1"], ["12"], [[3, 4, 6, 8, 9]])),
    ("merge", "N-1 no common cycle", "03", "merge", lattices(("2", 0), ("3/2", "5/4")), 0, lambda p: (pick(p, "m1", "width"), pick(p, "m2", "status"), sorted(pick(p, "row_units", "units")), "union" in p) == (["1/4"], ["no-common-cycle"], [6, 8], False)),
    ("merge", "N-12 uniform union", "03", "merge", lattices(("1/2", 0), ("3/2", 0)), 0, lambda p: (pick(p, "union", "uniform"), pick(p, "chains", "n", "cuts")) == ([True], [(3, [1, 2])])),
    ("merge", "a start that is not shared", "03", "merge", lattices(("2", 0), ("3/2", "1"), cycle_start=F(2)), 0, lambda p: (pick(p, "cycle_check", "status"), "union" in p) == (["not-shared"], False)),
    ("merge", "the same lattice twice", "03", "merge", dict(lattices(("2", 0), ("3/2", "1")), lattice_b="a1"), 2, "name the same lattice"),
    ("shape", "N-8 (3, 2)", "05", "trajectory", {"curves": curve(3, 2)}, 0, lambda p: classes(p)[0]["polygon"] == "convex"),
    ("shape", "M-D5 (2, 1, 3)", "05", "trajectory", {"curves": curve(2, 1, 3)}, 0, lambda p: (classes(p), pick(p, "samples", "height", representation="polygon")) == ([{"polygon": "mixed", "staircase": "mixed"}], ["0", "1/6", "1/3", "2/3", "7/9", "8/9", "1"])),
    ("shape", "M-D6 (2, 2, 2)", "05", "refine", {"curve": curve(2, 2, 2), "factor": 2}, 0, lambda p: pick(p, "refined", "polygon_class_same", "staircase_class_same") == [(True, True)]),
    ("shape", "M-D6 (1, 1, 1, 1, 1, 1)", "05", "refine", {"curve": curve(1, 1, 1, 1, 1, 1), "factor": 2}, 0, lambda p: pick(p, "refined", "polygon_class_same", "staircase_class_same") == [(True, False)]),
    ("shape", "census of 16", "05", "census", {"n": 16}, 0, lambda p: dict(pick(p, "census", "class", "count")) == {"affine": 5, "convex": 226, "concave": 226, "mixed": 32311}),
    ("shape", "census of 17", "05", "census", {"n": 17}, 2, "unsupported size"),
    ("shape", "sum is not n1", "05", "trajectory", {"curves": [{"curve_id": "c", "n1": 5, "composition": [2, 2]}]}, 2, "sum"),
    ("integer", "N-8 five, one, 36", "06", "arithmetic", {"integers": integers(5, 1, 36)}, 0, lambda p: pick(p, "classes", "class", "tau", "omega", "B", "squarefree") == [("prime", 2, 1, 2, True), ("unit", 1, 0, 1, True), ("composite", 9, 2, 4, False)]),
    ("integer", "N-1 eight and six", "06", "arithmetic", {"integers": integers(8, 6), "pairs": [{"pair_id": "p", "m_id": "i0", "n_id": "i1"}]}, 0, lambda p: pick(p, "pair_checks", "coprime", "product", "product_integer_id") == [(False, 48, None)]),
    ("integer", "a value over the limit", "06", "arithmetic", {"integers": integers(10 ** 12 + 1)}, 2, "unsupported"),
    ("integer", "row 1 alone, M", "04", "row1", {"lattice": [{"lattice_id": "m1", "width": F(1, 2), "offset": F(0)}], "fit_mode": "G", "rows": m.ROWS, "sounds": m.SOUNDS, "groups": [
        {"row_id": r, "group_index": g, "span_start": min(s["start"] for s in m.SOUNDS if (s["row_id"], s["group_index"]) == (r, g)), "span_end": max(s["end"] for s in m.SOUNDS if (s["row_id"], s["group_index"]) == (r, g))}
        for r, g in sorted({(s["row_id"], s["group_index"]) for s in m.SOUNDS})], "piece": [piece()]}, 0, lambda p: (pick(p, "row1", "column_count"), pick(p, "terminal", "n1")) == ([26], [6])),
    ("logic", "N-9 affine without a match", "08", "outcome", outcome((3, 3, 3), "affine", 2), 0, lambda p: pick(p, "outcome", "outcome", "shape", "training_match") == [("success", "affine", False)]),
    ("logic", "N-10 no valence", "08", "outcome", outcome((2, 2, 2), "affine", 2, None), 2, "valence"),
    ("logic", "a shape that contradicts the composition", "08", "outcome", outcome((3, 2, 1), "affine", None), 2, "contradicts"),
    ("logic", "the right shape of (3, 2, 1)", "08", "outcome", outcome((3, 2, 1), "convex", None), 0, lambda p: pick(p, "outcome", "outcome", "shape") == [("success", "convex")]),
    ("logic", "a valuation of another episode", "08", "outcome", dict(outcome((2, 2, 2), "affine", 2), valuation=[{"episode_ref": "other", "valence": "success", "reference_c": 2}]), 2, "another episode"),
    ("join", "M's journey", "07", "journey", changed("knots", 0), 0, lambda p: pick(p, "episode", "n2", "n3", "n1") == [(8, 12, 6)]),
    ("join", "a knot at another height", "07", "journey", changed("knots", 1, height=F(1, 2)), 2, "height is not its level"),
    ("join", "a terminal at other columns", "07", "journey", changed("terminal", 0, end_abs=25), 2, "not one column scale"),
    ("join", "a group of another width", "07", "journey", changed("group_spans", 0, span_end=F(1)), 2, "one column scale"),
    ("join", "the five equalities of 6", "09", "correspond", counted(), 0, lambda p: len(p["correspondences"]) == 5 and all(row["holds"] and row["method"].endswith("does not authenticate their sources") for row in p["correspondences"])),
    ("join", "counts of 99", "09", "correspond", counted(counts=lambda r: r[0].update(equal_partitions=99), classes=lambda r: r[0].update(tau=99)), 2, "contradict"),
    ("join", "factor pairs are missing", "09", "correspond", counted(factor_pairs=lambda r: r.pop(), square_factors=lambda r: r.pop()), 2, "not complete"),
    ("logic", "unknown command", "08", "outcomes", outcome((2, 2, 2), "affine", 2), 2, "unknown command"),
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def direct(programs, work, case):
    _group, name, number, command, fields, status, check = case
    change = None
    if type(fields) is tuple:
        fields, *change = fields
    component = import_module(NAMES[number] + ".component").COMPONENT
    data = request_bytes(component, command if command in component.operations else "outcome", fields)
    if change:
        if data.count(change[0]) != 1:
            raise SystemExit("the change of %s does not apply once" % name)
        data = data.replace(*change)
    folder = work / uuid.uuid4().hex
    folder.mkdir()
    (folder / "input.json").write_bytes(data)
    program = programs / ("project" + number) / ("project%s_v%s" % (number, component.artifact_version)) / ("project%s.exe" % number)
    began = time.monotonic()
    done = subprocess.run([str(program), command, "--input", (folder / "input.json").as_posix(), "--output", (folder / "output.json.partial").as_posix()], cwd=folder, capture_output=True, timeout=60)
    seconds = round(time.monotonic() - began, 2)
    files = sorted(path.name for path in folder.iterdir())
    partial = folder / "output.json.partial"
    output = partial.read_bytes() if partial.exists() else b"{}"
    if status == 0:
        good = done.returncode == 0 and files == ["input.json", "output.json.partial"] and check(json.loads(output)["payload"])
    else:
        good = done.returncode == status and files == ["input.json", "output.json.partial", "problems.csv"] and check in output.decode("utf-8")
    return {
        "case": name, "program": "project" + number, "program_sha256": sha(program.read_bytes()), "command": command, "expected_exit": status, "exit": done.returncode,
        "files": files, "input_sha256": sha(data), "output_sha256": sha(output), "quiet": not done.stdout and not done.stderr, "seconds": seconds, "passed": bool(good and not done.stdout and not done.stderr),
    }


def machine(programs, work):
    """project10.exe: exit 1 and exit 2, and programs that are not the pinned ones."""

    registry = Registry()
    version = registry.program("P10").artifact_version
    program = programs / ("project10/project10_v%s/project10.exe" % version)
    request = work / "request"
    request.mkdir()
    given = work / "M.json"
    given.write_bytes(fixture_document(registry, fixtures.master()))
    bad = dict(fixtures.master(), setting=[dict(fixtures.master()["setting"][0], correspond_n=5)])
    (work / "bad.json").write_bytes(fixture_document(registry, bad))
    found = []
    def start(name, status, folder, *words, files=None, text=""):
        done = subprocess.run([str(program), *words], cwd=program.parent, capture_output=True, text=True, timeout=120)
        have = sorted(path.name for path in folder.iterdir()) if folder else None
        good = done.returncode == status and (files is None or have == files) and text in done.stderr + ((folder / "output.json").read_text(encoding="utf-8") if folder and "output.json" in have else "")
        found.append({"case": name, "program": "project10", "expected_exit": status, "exit": done.returncode, "files": have, "stderr": done.stderr[-300:], "passed": good})
    start("no words", 1, None, text="usage")
    start("plan M", 0, request, "plan", "--fixtures", given.as_posix(), "--output", request.as_posix(), files=["fixtures", "input.json"])
    refused = work / "refused"
    refused.mkdir()
    start("PROJECT-01 has no n = 5", 2, refused, "plan", "--fixtures", (work / "bad.json").as_posix(), "--output", refused.as_posix(), files=["output.json", "problems.csv"], text="correspond_n")
    def damaged(name, change, text):
        folder = work / name
        folder.mkdir()
        shutil.copytree(programs / "project01", folder / "programs/project01")
        shutil.copytree(programs / "project02", folder / "programs/project02")
        change(folder / "programs/project02")
        shutil.copytree(request, folder / "run")
        (folder / "config.json").write_text(json.dumps({"programs": (folder / "programs").as_posix(), "work_root": (folder / "w").as_posix(), "timeout_ms": 60000}), encoding="utf-8")
        start(name, 1, folder / "run", "machine", "--config", (folder / "config.json").as_posix(), "--input", (folder / "run/input.json").as_posix(), "--output", (folder / "run/output.json").as_posix(), files=["fixtures", "input.json"], text=text)
    inside = "project02_v%s/" % registry.program("P02").artifact_version
    def one_byte(folder):
        data = bytearray((folder / inside / "project02.exe").read_bytes())
        data[-1] ^= 1
        (folder / inside / "project02.exe").write_bytes(data)
    def manifest(folder):
        text = (folder / "manifest.json").read_text(encoding="utf-8")
        (folder / "manifest.json").write_text(text.replace('"%s"' % version, '"9.9.9"', 1), encoding="utf-8", newline="")
    damaged("changed-byte", one_byte, "was refused")
    damaged("changed-manifest", manifest, "was refused")
    damaged("file-added", lambda folder: (folder / inside / "extra.txt").write_text("x"), "was refused")
    damaged("file-missing", lambda folder: (folder / inside / "_internal/base_library.zip").unlink(), "was refused")
    damaged("program-missing", lambda folder: folder.rename(folder.with_name("other")), "not supplied")
    aliases(programs, work, request, given, start)
    return found


def aliases(programs, work, request, given, start):
    """D77-05: a second name of a folder, a stale file, and places inside each other. Nothing may be written."""

    from project10_full_machine.tests.test_places import link, unlink
    folder = work / "aliases"
    for name in ("empty", "programs"):
        (folder / name).mkdir(parents=True)
    shutil.copytree(request, folder / "run")
    link(folder, work / "alias")
    alias = (work / "alias").as_posix()

    def go(name, text, programs_=programs.as_posix(), root=(folder / "w").as_posix(), run=(folder / "run").as_posix()):
        place = folder / (name.replace(" ", "-") + ".config.json")
        place.write_text(json.dumps({"programs": programs_, "work_root": root, "timeout_ms": 60000}), encoding="utf-8")
        start(name, 1, folder / "run", "machine", "--config", place.as_posix(), "--input", run + "/input.json", "--output", run + "/output.json", files=["fixtures", "input.json"], text=text)
        if (folder / "w").exists() or any((folder / "empty").iterdir()):
            raise SystemExit("the refused call %s wrote something" % name)

    start("plan through an alias", 1, folder / "empty", "plan", "--fixtures", given.as_posix(), "--output", alias + "/empty", files=[], text="not an ordinary folder")
    start("fixture through an alias", 1, folder / "empty", "plan", "--fixtures", alias + "/run/input.json", "--output", (folder / "empty").as_posix(), files=[], text="not an ordinary folder")
    go("work root through an alias", "not an ordinary folder", root=alias + "/w")
    go("run folder through an alias", "not an ordinary folder", run=alias + "/run")
    go("programs through an alias", "not an ordinary folder", programs_=alias + "/programs")
    go("work root in the run folder", "not separate", root=(folder / "run/w").as_posix())
    go("work root in the programs", "not separate", root=programs.as_posix() + "/w")
    unlink(work / "alias")
    (folder / "run/problems.csv").write_bytes(b"old")
    place = folder / "programs-through-an-alias.config.json"
    start("a stale file in the run folder", 1, folder / "run", "machine", "--config", place.as_posix(), "--input", (folder / "run/input.json").as_posix(), "--output", (folder / "run/output.json").as_posix(), files=["fixtures", "input.json", "problems.csv"], text="nothing else")


def main(argv):
    label, programs, work, kept, groups = argv[0], Path(argv[1]).resolve(), Path(argv[2]).resolve(), Path(argv[3]).resolve() / argv[0], argv[4:]
    folder = Path(__file__).resolve().parent / "evidence"
    folder.mkdir(exist_ok=True)
    record = open(folder / ("direct_%s.json" % label), "x", encoding="utf-8", newline="\n")
    work.mkdir()
    found = [direct(programs, work, case) for case in CASES if case[0] in groups]
    if "machine" in groups:
        found += machine(programs, work)
    private = {"work": work, "programs": programs, "checkout": Path(__file__).resolve().parents[1]}
    about = {"label": label, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "system": platform.platform(), "groups": groups, "programs": raw.identities(programs), "cases": found}
    text = raw.hidden(json.dumps(about, indent=1, sort_keys=True, ensure_ascii=False), private)
    record.write(text + "\n")
    record.close()
    raw.keep(work, kept, private, json.loads(text))
    print("raw files:", *raw.verify(kept))
    bad = [row for row in found if not row["passed"]]
    print(label, len(found), "cases,", len(bad), "failed")
    for row in bad:
        print("  ", row)
    return 1 if bad or not found else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
