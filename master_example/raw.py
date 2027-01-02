"""Keep the raw files of one native run, and check a kept set without the machine. D77-06.

    python -m master_example.raw verify FOLDER ...

A kept set holds everything a run left except the copies of the programs: the
given fixtures, the planned request, the report, the request, input, and output
of every launch, the store with its ledger, and the exits and streams of both
processes. Each program is named by the digest of its manifest. MANIFEST.json
lists every kept file. The configuration is the only file that names folders;
its names are replaced, and the digest of the private original is listed.

``verify`` imports nothing of the machine. It reads JSON and digests only, and
takes the key columns of the tables from the rule documents. It finds a set that
contradicts itself. A forger who changes every file, the manifest, and the
expected values together is found only by a digest kept elsewhere; the record in
master_example/evidence/ holds the digests of the request and the report.

A file, a row, or a record of a wrong shape is a problem with a name. The checks
go on where they can, and the exit status is 1 (R79-02). Types count: false is
not 0, true is not 1, and 0.0 is not 0, and a digest is 64 lowercase hexadecimal
digits (D80-01). This is a check of consistency. It does not authenticate who
made a set.
"""

import hashlib
import json
import math
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

from master_example import expected

ROOT = Path(__file__).resolve().parents[1]
CHECKS = ("X.V1", "X.V2", "X.V3", "X.V4", "version", "units", "assumptions")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def _finite(text):
    value = float(text)
    if not math.isfinite(value):
        raise ValueError("the number %s is not finite" % text[:20])
    return value


def _no_constant(name):
    raise ValueError("%s is not a JSON number" % name)


def _read(text):
    """JSON without NaN, Infinity, or a number too large to be finite."""

    return json.loads(text, parse_float=_finite, parse_constant=_no_constant)


def _same(one, other):
    """Equal values of equal types. Python alone says that False == 0 == 0.0. D80-01."""

    return json.dumps(one, sort_keys=True) == json.dumps(other, sort_keys=True)


def _is_digest(value):
    return type(value) is str and len(value) == 64 and not set(value) - set("0123456789abcdef")


def hidden(text, folders):
    """The text with every spelling of each private folder replaced."""

    for name, folder in folders.items():
        for form in (str(folder).replace("\\", "\\\\"), str(folder), Path(folder).as_posix()):
            text = text.replace(form, "<%s>" % name)
    return text


def keep(work, target, folders, about):
    """Copy the files of a run to a new folder. ``folders``: name -> private path, longest first."""

    target = Path(target)
    target.mkdir(parents=True)
    rows, replaced = [], []
    for path in sorted(path for path in Path(work).rglob("*") if path.is_file()):
        name = path.relative_to(work).as_posix()
        if "programs" in name.split("/")[:-1]:
            continue
        data = path.read_bytes()
        if name.endswith("config.json"):
            made = hidden(data.decode("utf-8"), folders).encode("utf-8")
            replaced.append({"path": name, "original_sha256": sha(data), "changed": made != data})
            data = made
        if hidden(data.decode("utf-8", "replace"), folders) != data.decode("utf-8", "replace"):
            raise SystemExit("refused: %s names a private folder" % name)
        place = target / name
        place.parent.mkdir(parents=True, exist_ok=True)
        with open(place, "xb") as handle:
            handle.write(data)
        rows.append({"path": name, "sha256": sha(data), "size": len(data)})
    with open(target / "MANIFEST.json", "x", encoding="utf-8", newline="\n") as handle:
        json.dump(dict(about, files=rows, private_originals=replaced, not_kept=["copies of the programs, see manifests"]), handle, indent=1, sort_keys=True)
        handle.write("\n")


def _rows(value, what, cells, say):
    """The rows of a table that are objects with these text cells. ``say`` gets a sentence for each other one."""

    if type(value) is not list:
        say("%s: not a list" % what)
        return []
    good = []
    for k, row in enumerate(value):
        if type(row) is not dict:
            say("%s: row %d is not an object" % (what, k))
        elif any(type(row.get(name)) is not str for name in cells):
            say("%s: row %d has no text in %s" % (what, k, ", ".join(name for name in cells if type(row.get(name)) is not str)))
        else:
            good.append(row)
    return good


def _shape(about):
    """What is wrong with the shape of a MANIFEST.json. Nothing is read from a manifest before this is empty."""

    wrong = []
    if type(about) is not dict:
        return ["the manifest is not an object"]
    files = _rows(about.get("files"), "files of the manifest", ("path", "sha256"), wrong.append)
    if any(type(row.get("size")) is not int for row in files):
        wrong.append("files of the manifest: a size is not an integer")
    if len({row["path"] for row in files}) != len(files):
        wrong.append("files of the manifest: a path stands there twice")
    if "cases" in about:
        cases = _rows(about["cases"], "cases of the manifest", ("case",), wrong.append)
        if len({row["case"] for row in cases}) != len(cases):
            wrong.append("cases of the manifest: a case stands there twice")
        for row in cases:
            if not {"exit", "expected_exit", "passed"} <= set(row):
                wrong.append("cases of the manifest: %s has no exit, expected_exit, or passed" % row["case"])
                continue
            for name, kind in (("exit", int), ("expected_exit", int), ("passed", bool)):
                if type(row[name]) is not kind:
                    wrong.append("cases of the manifest: %s of %s is not of type %s" % (name, row["case"], kind.__name__))
            for name in ("input_sha256", "output_sha256", "program_sha256"):
                if name in row and not _is_digest(row[name]):
                    wrong.append("cases of the manifest: %s of %s is not a SHA-256 digest" % (name, row["case"]))
        return wrong
    for row in _rows(about.get("processes"), "processes of the manifest", ("command",), wrong.append):
        if not {"exit", "stdout", "stderr"} <= set(row):
            wrong.append("processes of the manifest: %s has no exit, stdout, or stderr" % row["command"])
            continue
        for name, kind in (("exit", int), ("stdout", str), ("stderr", str)):
            if type(row[name]) is not kind:
                wrong.append("processes of the manifest: %s of %s is not of type %s" % (name, row["command"], kind.__name__))
    for name in ("fixtures", "pairs"):
        if type(about.get(name)) is not list or any(type(item) is not str for item in about[name]):
            wrong.append("%s of the manifest: not a list of names" % name)
    if type(about.get("artifact_version")) is not str:
        wrong.append("the manifest has no artifact_version")
    return wrong


def _reason(broken):
    return "%s is missing" % broken.args[0] if type(broken) is KeyError and broken.args else "cannot be read, %s: %s" % (type(broken).__name__, str(broken)[:80])


@lru_cache(None)
def key_columns():
    """(component -> table -> key columns, digests of the rule documents), read from the rule documents as data."""

    found, digests = {}, set()
    for path in sorted([*ROOT.glob("project*/rules/p*.rules.json"), *(ROOT / "project01_ordered_units/integration_design/data").glob("p01.n*.rules.json")]):
        data = path.read_bytes()
        digests.add(sha(data))
        found.setdefault(path.name[:3].upper(), {}).update({row["table"]: tuple(row["key_columns"]) for row in json.loads(data)["payload"]["tables"]})
    return found, digests


def _names_one(document, keys, table, key, seen=None):
    """The reference names each key column of the table once, in the rules' order, and exactly one row has these values.

    ``seen`` keeps the counted keys of each document and table between calls.
    """

    columns = keys.get(table)
    if tuple(part["column"] for part in key) != columns:
        return False
    seen = {} if seen is None else seen
    if (id(document), table) not in seen:
        rows = [row for value in document["payload"].values() if type(value) is list for row in value if type(row) is dict and row.get("type") == table]
        seen[id(document), table] = Counter(tuple(json.dumps(row[name]) if name in row else None for name in columns) for row in rows)
    return seen[id(document), table][tuple(json.dumps(next(part[slot] for slot in ("int", "rat", "text") if slot in part)) for part in key)] == 1


def identities(programs):
    """Program -> the digest of its manifest, its source digest, and its version."""

    found = {}
    for path in sorted(Path(programs).glob("project*/manifest.json")):
        data = path.read_bytes()
        row = json.loads(data)
        found[path.parent.name] = {"manifest_sha256": sha(data), "source": row["source_commit"], "artifact_version": row["artifact_version"]}
    return found


def _since_0_2_0(version, report, results, check):
    """What Assignment 78 added to the report and to PROJECT-09, and what Assignment 79 changed."""

    scope = "; rows of published results" if version == "0.2.0" else "; compares the supplied rows, does not authenticate their sources"
    ran = {(row["fixture_id"], row["stage_id"]) for row in report["stages"] if "run_id" in row}
    for row in report["contributions"]:
        if row["outcome"] == "routed" and (row["fixture_id"], row["to_stage"]) in ran:
            check(_same(row.get("checks_passed"), 7), "seven passed checks of source %s of %s %s" % (row["contribution_id"], row["fixture_id"], row["to_stage"]))
    for (_fixture, stage), payload in results.items():
        if stage == "P09.correspond":
            check(all(row["method"].endswith(scope) for row in payload["correspondences"]), "scope of correspond")
        for row in payload.get("witnesses", ()) if stage == "P09.project" else ():
            check(row["not_compared"] == ["w1", "durations", "sound-attributes", "offsets", "fit-mode", "states", "graph", "goal", "valence"], "what the witness does not compare")


def verify_direct(files, about, check):
    """The cases of ``run_direct``: each expected exit, and each input and output by its digest.

    This shows that the record and the kept files agree, and what exits were
    recorded. It does not start a program again, and it is no independent proof
    of which executable answered.
    """

    known = {sha(data) for data in files.values()}
    for row in about["cases"]:
        check(row["exit"] == row["expected_exit"] and row["passed"], "case " + row["case"])
        for name in ("input_sha256", "output_sha256"):
            check(name not in row or row[name] in known, "%s of %s" % (name, row["case"]))


class Kept:
    """One kept set of a machine run, and the checks on it. Each check names what is wrong."""

    def __init__(self, files, about, check):
        self.files, self.about, self.check = files, about, check
        self.keys, self.rules = key_columns()
        self.report, self.request = _read(files["run/output.json"]), _read(files["run/input.json"])
        payload, say = self.report["payload"], lambda text: check(False, "report, " + text)
        self.stages = _rows(payload.get("stages"), "stages", ("fixture_id", "stage_id", "schedule"), say)
        for row in [row for row in self.stages if "run_id" in row and type(row["run_id"]) is not str]:
            say("stages: the run_id of %s %s is not text" % (row["fixture_id"], row["stage_id"]))
            self.stages.remove(row)
        self.tables = {name: _rows(payload.get(name), name, cells, say) for name, cells in (
            ("edges", ("fixture_id", "to_stage", "from_fixture", "edge_id", "outcome")), ("edge_items", ("fixture_id", "to_stage", "from_fixture", "edge_id", "check")),
            ("contributions", ("fixture_id", "to_stage", "contribution_id", "outcome")), ("status", ("status",)))}
        self.documents, self.results, self.ledger, self.seen, self.read = {}, {}, {}, {}, []

    def guard(self, what, job, *given):
        """A missing or malformed file is a problem with a name, not the end of the checks."""

        try:
            job(*given)
        except Exception as broken:  # noqa: BLE001  whatever a malformed document causes is a problem of the set, never a pass
            self.check(False, "%s: %s" % (what, _reason(broken)))

    def run(self):
        self.guard("report", self.whole)
        self.guard("ledger", self.chain)
        for row in self.stages:
            self.guard("%s %s" % (row["fixture_id"], row["stage_id"]), self.stage, row)
        for row in self.stages:
            if "run_id" in row:
                self.guard("%s %s sources" % (row["fixture_id"], row["stage_id"]), self.sources, row)
        self.guard("edges", self.edges)
        self.guard("additions since 0.2.0", self.additions)

    def whole(self):
        files, check, request, report = self.files, self.check, self.request, self.report
        given = {sha(data): data for name, data in files.items() if name.startswith("given/")}
        self.documents.update({digest: (None, "P10", _read(data)) for digest, data in given.items()})
        check({name: sha(data) for name, data in files.items() if name.startswith("run/fixtures/")} == {"run/fixtures/%s.json" % d: d for d in given}, "the fixtures of the run are the given ones")
        check({row["document_sha256"] for row in request["payload"]["fixtures"]} == set(given), "the request names the given fixtures")
        check([row["sha256"] for row in report["provenance"]["inputs"]] == [sha(files["run/input.json"])] + [row["document_sha256"] for row in request["payload"]["fixtures"]], "inputs of the report")
        producer = report["provenance"]["producer"]
        check(producer["component"] == "P10" and producer["artifact_version"] == self.about["artifact_version"], "producer of the report")
        runs = [row["run_id"] for row in self.stages if "run_id" in row]
        check(len(set(runs)) == len(runs) and {name.split("/")[1] for name in files if name.startswith("w/") and name.count("/") == 2 and name.split("/")[1] not in ("requests", "store", "programs")} == set(runs), "one run folder for each launch")
        check({name for name in files if name.startswith("w/requests/")} == {"w/requests/%s.json" % run for run in runs}, "one kept request for each launch")

    def chain(self):
        """The ledger: 1, 2, 3, ..., each entry bound to the one before, one entry for each completed stage and no other."""

        files, check = self.files, self.check
        entries = {int(name[len("w/store/ledger/"):-5]): data for name, data in files.items() if name.startswith("w/store/ledger/")}
        completed = [row["run_id"] for row in self.stages if row["schedule"] == "completed"]
        check(sorted(entries) == list(range(1, len(completed) + 1)), "the ledger has one entry for each result, 1, 2, 3, ...")
        before, runs, paths = None, [], []
        for k in sorted(entries):
            entry = _read(entries[k])["payload"]
            data = files.get("w/store/" + entry["path"], b"")
            check(_same([entry["seq"], entry.get("previous_entry_sha256"), entry["sha256"], entry["size"]], [k, before, sha(data), len(data)]), "ledger entry %d" % k)
            before = sha(entries[k])
            runs.append(entry["run_id"])
            paths.append("w/store/" + entry["path"])
            self.ledger[entry["run_id"]] = entry
        check(sorted(runs) == sorted(completed), "the ledger names exactly the completed runs, each once")
        check(sorted(paths) == sorted(name for name in files if name.startswith("w/store/sections/")), "the stored results are exactly those of the ledger")

    def stage(self, row):
        files, check, name = self.files, self.check, "%s %s" % (row["fixture_id"], row["stage_id"])
        state = row["schedule"], row.get("execution"), row.get("publication")
        if "run_id" not in row:
            check(row["schedule"] not in ("completed", "failed") and not {"execution", "publication", "input_sha256", "output_sha256"} & set(row), name + ": a stage without a run has no result")
            return
        run = row["run_id"]
        entry = files["w/%s/input.json" % run]
        check(files["w/requests/%s.json" % run] == entry, name + ": the program read the request that was kept")
        check(row["input_sha256"] == sha(entry), name + ": the input digest of the report is the one of the kept request")
        if row["schedule"] != "completed":
            check(row["schedule"] == "failed" and row["publication"] != "accepted" and "output_sha256" not in row, name + ": a stage that is not completed has no accepted publication")
            check(run not in self.ledger and not [n for n in files if n.startswith("w/store/") and run in n] and "w/%s/output.json" % run not in files, name + ": a stage that is not completed has no published or stored result")
            if row["execution"] == "input-error":
                check({"w/%s/problems.csv" % run, "w/%s/output.json.partial" % run} <= set(files), name + ": the refusal kept its two documents")
            return
        check(state == ("completed", "ok", "accepted"), name + ": a completed stage ran and was accepted")
        output = files["w/%s/output.json" % run]
        found = _read(output)
        check(sha(output) == row["output_sha256"], name + ": the output is the reported one")
        check([(r["name"], r["sha256"]) for r in found["provenance"]["inputs"]] == [("input.json", sha(entry))], name + ": the output names its request")
        # The accepted PROJECT-01 release writes no producer header; see docs/CANDIDATE_78.md.
        check(found["provenance"].get("producer", {"component": "P01"})["component"] == row["stage_id"][:3], name + ": producer")
        held, (component, command) = self.ledger[run], row["stage_id"].split(".")
        check((held["component"], held["command"], held["instance_id"], held["sha256"]) == (component, command, run, sha(output)), name + ": its ledger entry names this component, command, run, and output")
        check(held["path"] == "sections/%s/%s/%s.json" % (held["ruleset_id"], held["bundle"], run) and held["bundle"] == found["payload"]["type"] and files["w/store/" + held["path"]] == output, name + ": the stored result is the output")
        if self.about["artifact_version"] not in ("0.1.0", "0.2.0"):
            check(held["ruleset_sha256"] in self.rules, name + ": the rules of its ledger entry are those whose keys are used here")
        self.documents[sha(output)] = run, component, found
        self.results[row["fixture_id"], row["stage_id"]] = found["payload"]

    def sources(self, row):
        """Every source reference of a request and of a result names one row of a known document, by its complete key."""

        own = self.keys[row["stage_id"][:3]]
        places = [("request", "w/requests/%s.json")] + ([("output", "w/%s/output.json")] if row["schedule"] == "completed" else [])
        for kind, place in places:
            document = _read(self.files[place % row["run_id"]])
            self.read.append(document)  # Held, so that its id stays its own.
            for ref in document["payload"].get("sources", ()):
                run, component, source = self.documents.get(ref["source_document_sha256"], ("unknown", None, None))
                good = (source is not None and ref.get("source_run") == run and ref["origin"] == ("fixture" if run is None else "upstream")
                        and _names_one(source, self.keys[component], ref["source_table"], ref["source_key"], self.seen) and _names_one(document, own, ref["derived_table"], ref["derived_key"], self.seen))
                self.check(good, "%s %s %s: source %s" % (row["fixture_id"], row["stage_id"], kind, ref["ref_id"]))
            if row["stage_id"] == "P09.correspond" and kind == "request":
                used = {self.documents.get(ref["source_document_sha256"], (None, None))[1] for ref in document["payload"].get("sources", ())}
                self.check(used == {"P01", "P05", "P06"}, row["fixture_id"] + " P09.correspond: its rows are rows of the kept results of PROJECT-01, 05, and 06")

    def edges(self):
        judged = {}
        for row in self.tables["edge_items"]:
            judged.setdefault(tuple(row[k] for k in ("fixture_id", "to_stage", "from_fixture", "edge_id")), {})[row["check"]] = row["passed"]
        for row in self.tables["edges"]:
            if row["outcome"] == "routed" and "to_run" in row:
                key = tuple(row[k] for k in ("fixture_id", "to_stage", "from_fixture", "edge_id"))
                self.check(_same(judged.get(key), dict.fromkeys(CHECKS, True)), "seven passed checks of %s %s %s %s" % key)

    def additions(self):
        if self.about["artifact_version"] != "0.1.0":
            _since_0_2_0(self.about["artifact_version"], {"stages": self.stages, "contributions": self.tables["contributions"]}, self.results, self.check)


def record_problems(folder):
    """The published record of this set, in master_example/evidence/, names the same request, report, and cases."""

    folder = Path(folder)
    try:
        about = _read((folder / "MANIFEST.json").read_text(encoding="utf-8"))
        kind = "direct" if "cases" in about else "native"
        label = about["label"]
    except (OSError, KeyError, ValueError, TypeError, RecursionError):
        return ["no manifest that names a record"]
    if type(label) is not str or Path(label).name != label:
        return ["no manifest that names a record"]
    path = ROOT / ("master_example/evidence/%s_%s.json" % (kind, label))
    if not path.is_file():
        return ["the record %s is missing" % path.name]
    try:
        record = _read(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RecursionError) as broken:
        return ["the record %s: %s" % (path.name, _reason(broken))]
    if type(record) is not dict:
        return ["the record %s is not an object" % path.name]
    if kind == "direct":
        return [] if type(record.get("cases")) is list and _same(record["cases"], about["cases"]) else ["the record has other cases"]
    return ["the record names another %s" % name for name, place in (("request", "input"), ("report", "output"))
            if not (folder / ("run/%s.json" % place)).is_file() or record.get(name + "_sha256") != sha((folder / ("run/%s.json" % place)).read_bytes())]


def verify(folder):
    """(checks made, problems) of one kept set."""

    folder = Path(folder)
    try:
        about = _read((folder / "MANIFEST.json").read_text(encoding="utf-8"))
        files = {path.relative_to(folder).as_posix(): path.read_bytes() for path in folder.rglob("*") if path.is_file()}
        files.pop("MANIFEST.json")
    except (OSError, ValueError, RecursionError) as broken:
        return 1, ["the kept set or its manifest cannot be read: %s %s" % (type(broken).__name__, str(broken)[:80])]
    return inspect(files, about)


def inspect(files, about):
    """``files``: name -> bytes of everything but the manifest. ``about``: the manifest."""

    wrong = _shape(about)
    if wrong:
        return len(wrong), wrong
    problems, made = [], 0

    def check(good, text):
        nonlocal made
        made += 1
        if not good:
            problems.append(text)

    listed = {row["path"]: (row["sha256"], row["size"]) for row in about["files"]}
    check(set(files) == set(listed), "the files are not those of the manifest")
    for name, data in files.items():
        check(listed.get(name) == (sha(data), len(data)), "digest of " + name)
    if "cases" in about:
        verify_direct(files, about, check)
        return made, problems
    for row in about["processes"]:
        check(row["exit"] == 0 and not row["stdout"] and not row["stderr"], "exit and streams of " + row["command"])
    try:
        kept = Kept(files, about, check)
    except Exception as broken:  # noqa: BLE001  as in Kept.guard
        check(False, "no readable report and request: %s %s" % (type(broken).__name__, str(broken)[:80]))
        return made, problems
    kept.run()

    def mathematics():
        nonlocal made, problems
        count, wrong = expected.compare(kept.results, about["fixtures"] + about["pairs"])
        made, problems = made + count, problems + wrong
        shown = {}
        for row in kept.stages:
            shown.setdefault(row["fixture_id"], {})[row["stage_id"]] = row["schedule"]
        for name in about["fixtures"] + about["pairs"]:
            check(shown.get(name) == expected.schedules(name), "stages of " + name)
        check([row["status"] for row in kept.tables["status"]] == [expected.machine_status(about["fixtures"])], "machine status")

    kept.guard("expected values", mathematics)
    return made, problems


def main(argv):
    if argv[:1] != ["verify"] or not argv[1:]:
        print(__doc__, file=sys.stderr)
        return 1
    bad = 0
    for item in argv[1:]:
        number, faults = verify(item)
        faults = faults + record_problems(item)
        bad += bool(faults)
        print(Path(item).name, number + 1, "checks", len(faults), "problems")
        for line in faults[:20]:
            print("   ", line.encode("ascii", "backslashreplace").decode("ascii"))
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
