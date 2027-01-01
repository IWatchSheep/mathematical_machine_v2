"""Fixtures through the real project10.exe, compared with the expected values.

    python -m master_example.run_native LABEL PROGRAMS WORK RAW NAME ... [--pair A-B ...]

LABEL     a new record, master_example/evidence/native_LABEL.json
PROGRAMS  the folder with project01/ to project10/
WORK      a new short folder for the work root; it is left in place
RAW       a folder that receives the raw files as RAW/LABEL (see master_example.raw)

Both commands of the program are started as processes of their own. Everything
compared is read from the files they left. The record is created exclusively and
names no folder of this computer.
"""

import hashlib
import json
import os
import platform
import subprocess
import sys
import time
from pathlib import Path

from master_example import expected, fixtures, raw
from project10_full_machine.machine import fixture_document
from project10_full_machine.registry import Registry

EVIDENCE = Path(__file__).resolve().parent / "evidence"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def every():
    return dict(fixtures.variants(), M=fixtures.master(), Twin=fixtures.twin(), Other=fixtures.other())


def call(program, *words):
    began = time.monotonic()
    done = subprocess.run([str(program), *words], capture_output=True, text=True, timeout=240, cwd=program.parent)
    return {"exit": done.returncode, "stdout": done.stdout, "stderr": done.stderr, "seconds": round(time.monotonic() - began, 1)}


def main(argv):
    pairs = [argv[k + 1] for k, word in enumerate(argv) if word == "--pair"]
    label, programs, work, kept = argv[0], Path(argv[1]).resolve(), Path(argv[2]).resolve(), Path(argv[3]).resolve() / argv[0]
    names = [word for word in argv[4:] if word != "--pair" and word not in pairs]
    EVIDENCE.mkdir(exist_ok=True)
    record = open(EVIDENCE / ("native_%s.json" % label), "x", encoding="utf-8", newline="\n")
    work.mkdir()
    for name in ("given", "run"):
        (work / name).mkdir()
    registry, given = Registry(), []
    for name in names:
        path = work / "given" / (name + ".json")
        path.write_bytes(fixture_document(registry, every()[name]))
        given.append(path.as_posix())
    version = registry.program("P10").artifact_version
    program = programs / "project10" / ("project10_v" + version) / "project10.exe"
    words = ["--fixtures", ",".join(given)] + (["--pairs", ",".join(pairs)] if pairs else [])
    planned = call(program, "plan", *words, "--output", (work / "run").as_posix())
    (work / "config.json").write_text(json.dumps({"programs": programs.as_posix(), "work_root": (work / "w").as_posix(), "timeout_ms": 60000}), encoding="utf-8")
    ran = call(program, "machine", "--config", (work / "config.json").as_posix(), "--input", (work / "run/input.json").as_posix(), "--output", (work / "run/output.json").as_posix())
    found = {
        "label": label, "utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "system": platform.platform(), "python_of_this_script": platform.python_version(),
        "fixtures": names, "pairs": pairs, "program_sha256": sha(program.read_bytes()),
        "manifests": {path.parent.name: sha(path.read_bytes()) for path in sorted(programs.glob("project*/manifest.json"))},
        "plan": planned, "machine": ran, "differences": [], "comparisons": 0,
    }
    if (planned["exit"], ran["exit"]) == (0, 0):
        output = (work / "run/output.json").read_bytes()
        document = json.loads(output)
        report = document["payload"]
        results, stages = {}, {}
        for row in report["stages"]:
            stages.setdefault(row["fixture_id"], {})[row["stage_id"]] = row["schedule"]
            if row["schedule"] == "completed":
                data = (work / "w" / row["run_id"] / "output.json").read_bytes()
                if sha(data) != row["output_sha256"]:
                    found["differences"].append("the output file of %s %s is not the reported one" % (row["fixture_id"], row["stage_id"]))
                results[row["fixture_id"], row["stage_id"]] = json.loads(data)["payload"]
        made, wrong = expected.compare(results, names + pairs)
        for name in names + pairs:
            made += 1
            if stages.get(name) != expected.schedules(name):
                wrong.append("%s: stages %r" % (name, stages.get(name)))
        made += 3
        if report["status"][0]["status"] != expected.machine_status(names):
            wrong.append("machine status " + report["status"][0]["status"])
        if document["provenance"]["producer"] != {"component": "P10", "interface_version": version, "artifact_version": version}:
            wrong.append("producer header")
        if [row["assumption_id"] for row in report["assumptions"]] != ["A1", "A2", "A3", "A4", "A5", "A6"] or not report["limitations"]:
            wrong.append("assumptions or limitations")
        launched = [row for row in report["stages"] if "run_id" in row]
        found.update(
            comparisons=made, report_sha256=sha(output), request_sha256=sha((work / "run/input.json").read_bytes()), status=report["status"][0],
            edges=len(report["edges"]), edge_items=len(report["edge_items"]), failed_items_of_routed_edges=0, notes=report["notes"],
            launches=len(launched), stages=report["stages"],
        )
        routed = {(r["fixture_id"], r["to_stage"], r["from_fixture"], r["edge_id"]) for r in report["edges"] if r["outcome"] == "routed" and "to_run" in r}
        found["failed_items_of_routed_edges"] = sum(1 for r in report["edge_items"] if (r["fixture_id"], r["to_stage"], r["from_fixture"], r["edge_id"]) in routed and not r["passed"])
        found["differences"] += wrong
    good = (planned["exit"], ran["exit"]) == (0, 0) and not found["differences"] and not found.get("failed_items_of_routed_edges")
    found["passed"] = good
    private = {"work": work, "programs": programs, "checkout": Path(__file__).resolve().parents[1]}
    record.write(raw.hidden(json.dumps(found, indent=1, sort_keys=True, ensure_ascii=False), private) + "\n")
    record.close()
    streams = [{"command": name, "exit": row["exit"], "stdout": raw.hidden(row["stdout"], private), "stderr": raw.hidden(row["stderr"], private)} for name, row in (("plan", planned), ("machine", ran))]
    raw.keep(work, kept, private, {
        "label": label, "utc": found["utc"], "fixtures": names, "pairs": pairs, "artifact_version": version, "program_sha256": found["program_sha256"],
        "programs": raw.identities(programs), "processes": streams, "record": "master_example/evidence/native_%s.json" % label,
    })
    if good:
        number, problems = raw.verify(kept)
        good = not problems
        print("raw files:", number, "checks", problems[:5])
    print(label, "passed" if good else "FAILED", "launches", found.get("launches"), "comparisons", found["comparisons"], "seconds", planned["seconds"] + ran["seconds"])
    for line in found["differences"][:20] + ([ran["stderr"][-400:]] if ran["exit"] else []):
        print("  ", line)
    return 0 if good else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
