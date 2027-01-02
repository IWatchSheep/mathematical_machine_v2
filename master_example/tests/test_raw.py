"""The checker of kept evidence must find a set that contradicts itself. D77-06, D78-03.

The set is made here from a stand-in run, in the form that a real run leaves.
It is not native evidence. Each damage is made the way a careful forger would:
the digests, the manifest, and the ledger chain are corrected afterwards, and
the test asks for the one sentence that names the contradiction.
"""

import contextlib
import copy
import hashlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from master_example import raw
from project10_full_machine.machine import machine_request, run_machine
from project10_full_machine.tests.standin import StandIn, documents, registry

REPORT = "run/output.json"
ROOT = Path(raw.__file__).resolve().parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def packed(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


class Keeping(StandIn):
    """Keeps what a run folder holds. The published PROJECT-01 result gets the name of this request."""

    def __init__(self):
        super().__init__()
        self.files, self.entries = {}, []

    def __call__(self, program, command, bundles, container, request):
        made = super().__call__(program, command, bundles, container, request)
        self.files["w/requests/%s.json" % made.run_id] = self.files["w/%s/input.json" % made.run_id] = request
        if made.output is None:
            self.files.update({"w/%s/%s" % (made.run_id, name): b"{}" for name in ("output.json.partial", "problems.csv")})
            return made
        found = json.loads(made.output)
        if program.component == "P01":
            made.output = made.output.replace(found["provenance"]["inputs"][0]["sha256"].encode(), sha(request).encode())
        stem, bundle = program.stem.replace(".", "-"), found["payload"]["type"]
        self.entries.append({
            "component": program.component, "command": command, "instance_id": made.run_id, "run_id": made.run_id, "bundle": bundle, "ruleset_id": stem,
            "ruleset_sha256": program.rules_sha256, "path": "sections/%s/%s/%s.json" % (stem, bundle, made.run_id), "sha256": sha(made.output), "size": len(made.output),
        })
        self.files["w/%s/output.json" % made.run_id] = self.files["w/store/" + self.entries[-1]["path"]] = made.output
        return made


def chained(files, entries):
    """The files with a ledger of these entries, numbered and chained again."""

    files, before = {name: data for name, data in files.items() if not name.startswith("w/store/ledger/")}, None
    for k, entry in enumerate(entries, 1):
        files["w/store/ledger/%d.json" % k] = packed({"payload": dict(entry, seq=k, **({"previous_entry_sha256": before} if before else {}))})
        before = sha(files["w/store/ledger/%d.json" % k])
    return files


def problems(files, **change):
    """What the checker says when the manifest lists exactly these files."""

    about = dict({
        "artifact_version": registry().program("P10").artifact_version, "fixtures": ["M", "N7"], "pairs": [], "label": "made-here",
        "processes": [{"command": name, "exit": 0, "stdout": "", "stderr": ""} for name in ("plan", "machine")],
        "files": [{"path": name, "sha256": sha(data), "size": len(data)} for name, data in files.items()],
    }, **change)
    made, wrong = raw.inspect(files, about)
    return wrong


class Evidence(unittest.TestCase):
    """M with every stage, and N7 with one refused stage and stages that did not run after it."""

    @classmethod
    def setUpClass(cls):
        given, launcher = documents("M", "N7"), Keeping()
        request = machine_request(registry(), given, ())
        report, _made = run_machine(registry(), launcher, request, {sha(d): d for d in given})
        cls.entries, cls.report = launcher.entries, json.loads(report)
        cls.files = chained(dict(launcher.files, **{REPORT: report, "run/input.json": request, "config.json": b"{}"}, **{"given/%d.json" % k: d for k, d in enumerate(given)}, **{"run/fixtures/%s.json" % sha(d): d for d in given}), launcher.entries)
        rows = cls.report["payload"]["stages"]
        cls.failed = next(row for row in rows if row["schedule"] == "failed")
        cls.done = [row for row in rows if row["schedule"] == "completed"]
        cls.idle = next(row for row in rows if "run_id" not in row)

    def reported(self, stage, drop=(), **cells):
        """The set with other cells in one stage row of the report."""

        report = copy.deepcopy(self.report)
        row = next(row for row in report["payload"]["stages"] if (row["fixture_id"], row["stage_id"]) == (stage["fixture_id"], stage["stage_id"]))
        row.update(cells)
        for name in drop:
            del row[name]
        return dict(self.files, **{REPORT: packed(report)})

    def name(self, row):
        return row["fixture_id"] + " " + row["stage_id"]

    def test_a_right_set_has_no_problem(self):
        self.assertEqual(problems(self.files), [])
        self.assertEqual((self.failed["stage_id"], self.failed["execution"], self.failed["publication"]), ("P07.journey", "input-error", "refused"))

    def test_d78_03_the_input_digest_of_every_stage(self):
        for row in self.done + [self.failed]:
            self.assertEqual(problems(self.reported(row, input_sha256="0" * 64)), [self.name(row) + ": the input digest of the report is the one of the kept request"])

    def test_the_output_digest_of_every_stage(self):
        for row in self.done:
            self.assertIn(self.name(row) + ": the output is the reported one", problems(self.reported(row, output_sha256="0" * 64)))

    def test_a_refused_stage_has_no_accepted_publication(self):
        row, sentence = self.failed, self.name(self.failed) + ": a stage that is not completed has no accepted publication"
        for files in (self.reported(row, publication="accepted"), self.reported(row, output_sha256="0" * 64), self.reported(row, schedule="blocked")):
            self.assertIn(sentence, problems(files))

    def test_a_refused_stage_has_no_stored_result(self):
        run, sentence = self.failed["run_id"], self.name(self.failed) + ": a stage that is not completed has no published or stored result"
        entry = dict(self.entries[0], run_id=run, instance_id=run)
        self.assertIn(sentence, problems(chained(self.files, self.entries + [entry])))
        self.assertIn(sentence, problems(dict(self.files, **{"w/store/sections/p07/JourneyResult/%s.json" % run: b"{}"})))
        self.assertIn(sentence, problems(dict(self.files, **{"w/%s/output.json" % run: b"{}"})))

    def test_a_refused_stage_keeps_its_refusal(self):
        for name in ("problems.csv", "output.json.partial"):
            files = dict(self.files)
            del files["w/%s/%s" % (self.failed["run_id"], name)]
            self.assertEqual(problems(files), [self.name(self.failed) + ": the refusal kept its two documents"])

    def test_a_completed_stage_was_accepted(self):
        row = self.done[0]
        for cells in ({"publication": "refused"}, {"execution": "input-error"}):
            self.assertEqual(problems(self.reported(row, **cells)), [self.name(row) + ": a completed stage ran and was accepted"])

    def test_a_stage_without_a_run_has_no_result(self):
        sentence = self.name(self.idle) + ": a stage without a run has no result"
        for cells in ({"input_sha256": "0" * 64}, {"output_sha256": "0" * 64}, {"publication": "accepted"}, {"schedule": "completed"}, {"schedule": "failed"}):
            self.assertIn(sentence, problems(self.reported(self.idle, **cells)))

    def test_each_cell_of_every_ledger_entry(self):
        """Renumbered and chained again, so that only the link to the stage is wrong."""

        rows = {row["run_id"]: row for row in self.done}
        for k, entry in enumerate(self.entries):
            row = rows[entry["run_id"]]
            for column, value in (("component", "P99"), ("command", "other"), ("instance_id", "0" * 32)):
                wrong = self.entries[:k] + [dict(entry, **{column: value})] + self.entries[k + 1:]
                self.assertEqual(problems(chained(self.files, wrong)), [self.name(row) + ": its ledger entry names this component, command, run, and output"])
            wrong = self.entries[:k] + [dict(entry, ruleset_sha256="0" * 64)] + self.entries[k + 1:]
            self.assertEqual(problems(chained(self.files, wrong)), [self.name(row) + ": the rules of its ledger entry are those whose keys are used here"])

    def test_the_ledger_and_the_completed_stages_are_one_to_one(self):
        sentence = "the ledger names exactly the completed runs, each once"
        twice, lost = self.entries[:-1] + self.entries[:1], self.entries[:-1]
        stranger = self.entries[:-1] + [dict(self.entries[-1], run_id="0" * 32)]
        for entries in (twice, lost, stranger):
            self.assertIn(sentence, problems(chained(self.files, entries)))
        a, b = self.entries[:2]
        swapped = [dict(a, run_id=b["run_id"]), dict(b, run_id=a["run_id"])] + self.entries[2:]
        self.assertTrue(any("its ledger entry names" in line for line in problems(chained(self.files, swapped))))

    def test_the_chain_and_the_stored_files(self):
        name = "w/store/ledger/2.json"
        entry = json.loads(self.files[name])
        entry["payload"]["previous_entry_sha256"] = "0" * 64
        self.assertIn("ledger entry 2", problems(dict(self.files, **{name: packed(entry)})))
        self.assertEqual(problems(dict(self.files, **{"w/store/sections/p02/FitRowsResult/more.json": b"{}"})), ["the stored results are exactly those of the ledger"])
        moved = dict(self.entries[0], path="sections/p02/Other/%s.json" % self.entries[0]["run_id"])
        files = dict(self.files)
        files["w/store/" + moved["path"]] = files.pop("w/store/" + self.entries[0]["path"])
        self.assertTrue(any("the stored result is the output" in line for line in problems(chained(files, [moved] + self.entries[1:]))))

    def test_an_incomplete_source_key_names_nothing(self):
        """Half of a key can still match one row by chance. The complete key is asked for, in the rules' order."""

        keys = {"T": ("a", "b")}
        document = {"payload": {"type": "X", "t": [{"type": "T", "a": 1, "b": "x"}, {"type": "T", "a": 2, "b": "y"}]}}
        a, b = {"column": "a", "int": 1}, {"column": "b", "text": "x"}
        self.assertTrue(raw._names_one(document, keys, "T", [a, b]))
        for key in ([a], [b], [b, a], [a, a], [a, b, b], [], [a, {"column": "b", "text": "y"}], [{"column": "a", "text": "1"}, b], [a, {"column": "c", "text": "x"}], [{"column": "b", "int": 1}, {"column": "a", "text": "x"}]):
            self.assertFalse(raw._names_one(document, keys, "T", key), key)
        self.assertFalse(raw._names_one(document, keys, "U", [a, b]))
        document["payload"]["t"].append({"type": "T", "a": 1, "b": "x"})
        self.assertFalse(raw._names_one(document, keys, "T", [a, b]))

    def changed_request(self, row, change):
        """A changed request, with its digest corrected in the report and in the result that names it."""

        run = row["run_id"]
        document = json.loads(self.files["w/%s/input.json" % run])
        change(document["payload"]["sources"])
        old, new = self.files["w/%s/input.json" % run], packed(document)
        files = dict(self.reported(row, input_sha256=sha(new)), **{"w/%s/input.json" % run: new, "w/requests/%s.json" % run: new})
        self.assertNotEqual(old, new)
        return files

    def test_source_references_of_a_request(self):
        for stage, k in (("P09.correspond", 0), ("P03.merge", -1), ("P07.journey", 1)):
            row = next(r for r in self.done + [self.failed] if r["stage_id"] == stage)
            for change in (
                lambda refs: refs[k].update(source_document_sha256="0" * 64), lambda refs: refs[k].update(source_run="0" * 32),
                lambda refs: refs[k]["source_key"].pop(), lambda refs: refs[k]["derived_key"].pop(), lambda refs: refs[k].update(source_table="Other"),
            ):
                found = problems(self.changed_request(row, change))
                self.assertTrue(any(line.startswith(self.name(row) + " request: source ") for line in found), (stage, found))

    def test_correspond_rests_on_three_kept_results(self):
        row = next(r for r in self.done if r["stage_id"] == "P09.correspond")
        sentence = "M P09.correspond: its rows are rows of the kept results of PROJECT-01, 05, and 06"
        self.assertIn(sentence, problems(self.changed_request(row, lambda refs: refs.clear())))
        self.assertIn(sentence, problems(self.changed_request(row, lambda refs: refs.__delitem__(slice(0, None)) or refs.append({"ref_id": "s1", "source_document_sha256": "0" * 64, "origin": "upstream"}))))

    def test_missing_and_broken_files_are_named(self):
        run = self.done[3]["run_id"]
        for name, text in ((("w/%s/input.json" % run), "w/%s/input.json is missing" % run), ("w/requests/%s.json" % run, "w/requests/%s.json is missing" % run), ("w/%s/output.json" % run, "w/%s/output.json is missing" % run)):
            files = dict(self.files)
            del files[name]
            self.assertTrue(any(line.startswith(self.name(self.done[3])) and text in line for line in problems(files)), name)
            self.assertTrue(any("cannot be read" in line or "is the" in line or "names its" in line for line in problems(dict(self.files, **{name: b"{"}))), name)
        for name in (REPORT, "run/input.json"):
            for files in ({n: d for n, d in self.files.items() if n != name}, dict(self.files, **{name: b"no json"})):
                found = problems(files)
                self.assertEqual(len(found), 1)
                self.assertIn("no readable report and request", found[0])

    def test_other_launches_and_requests(self):
        self.assertIn("one run folder for each launch", problems(dict(self.files, **{"w/%s/input.json" % ("0" * 32): b"{}"})))
        self.assertIn("one kept request for each launch", problems(dict(self.files, **{"w/requests/%s.json" % ("0" * 32): b"{}"})))

    def test_the_scope_of_correspond_by_version(self):
        self.assertIn("scope of correspond", problems(self.files, artifact_version="0.2.0"))

    def test_the_edges_and_the_contributions(self):
        """Every routed edge into a stage that ran has its seven passed checks, and each source says so."""

        def changed(table, change, pick=lambda row: True):
            report = copy.deepcopy(self.report)
            rows = report["payload"][table]
            row = next(row for row in rows if pick(row))
            change(rows, row)
            return row, problems(dict(self.files, **{REPORT: packed(report)}))

        for change in (lambda rows, row: row.update(passed=False), lambda rows, row: rows.remove(row), lambda rows, row: row.update(check="X.V9")):
            row, found = changed("edge_items", change, lambda row: row["fixture_id"] == "M")
            self.assertEqual(found, ["seven passed checks of %s %s %s %s" % tuple(row[k] for k in ("fixture_id", "to_stage", "from_fixture", "edge_id"))])
        ran = {(row["fixture_id"], row["stage_id"]) for row in self.done + [self.failed]}
        row, found = changed("contributions", lambda rows, row: row.update(checks_passed=6), lambda row: (row["fixture_id"], row["to_stage"]) in ran and row["outcome"] == "routed")
        self.assertEqual(found, ["seven passed checks of source %s of %s %s" % (row["contribution_id"], row["fixture_id"], row["to_stage"])])
        for pick in (lambda row: row["outcome"] == "routed" and "to_run" not in row, lambda row: row["outcome"] != "routed"):
            if any(pick(row) for row in self.report["payload"]["edges"]):
                self.assertEqual(changed("edges", lambda rows, row: None, pick)[1], [])

    def test_what_was_not_routed_needs_no_checks(self):
        """A blocked source of a stage that ran, and a routed one of a stage that did not run."""

        said = []
        stages = [{"fixture_id": "M", "stage_id": "a", "run_id": "1"}, {"fixture_id": "M", "stage_id": "b"}]
        given = [{"fixture_id": "M", "contribution_id": "c", "to_stage": stage, "outcome": outcome} for stage, outcome in (("a", "blocked"), ("b", "routed"))]
        raw._since_0_2_0("1.0.0", {"stages": stages, "contributions": given}, {}, lambda *about: said.append(about))
        self.assertEqual(said, [])
        kept = object.__new__(raw.Kept)
        edge = dict(fixture_id="M", to_stage="b", from_fixture="M", edge_id="I-01")
        kept.tables = {"edge_items": [], "edges": [dict(edge, outcome="routed"), dict(edge, outcome="blocked", to_run="1")]}
        kept.check = lambda *about: said.append(about)
        kept.edges()
        self.assertEqual(said, [])

    def test_what_a_witness_must_say(self):
        names = ["w1", "durations", "sound-attributes", "offsets", "fit-mode", "states", "graph", "goal", "valence"]
        for given, stage, wrong in ((names, "P09.project", 0), (names[1:], "P09.project", 1), (names[1:], "P09.losses", 0)):
            found = []
            raw._since_0_2_0("1.0.0", {"stages": [], "contributions": []}, {("x", stage): {"witnesses": [{"not_compared": given}]}}, lambda good, text: good or found.append(text))
            self.assertEqual(found, ["what the witness does not compare"] * wrong)

    def test_processes_and_producer(self):
        for cells in ({"exit": 1}, {"stdout": "x"}, {"stderr": "x"}):
            rows = [dict({"command": "machine", "exit": 0, "stdout": "", "stderr": ""}, **cells)]
            self.assertEqual(problems(self.files, processes=rows), ["exit and streams of machine"])
        for cells in ({"component": "P09"}, {"artifact_version": "9.9.9"}):
            report = copy.deepcopy(self.report)
            report["provenance"]["producer"].update(cells)
            self.assertEqual(problems(dict(self.files, **{REPORT: packed(report)})), ["producer of the report"])

    def test_the_expected_values_are_compared(self):
        with mock.patch.object(raw.expected, "compare", lambda results, names: (1000, ["a wrong value"])):
            self.assertEqual(problems(self.files), ["a wrong value"])
            made = raw.inspect({}, {"files": [], "cases": [{"case": "a", "exit": 0, "expected_exit": 0, "passed": True}]})[0]
        self.assertEqual(made, 4)  # the file list, the exit, and two digests that are not claimed

    def test_direct_cases(self):
        files = {"a/input.json": b"1", "a/output.json.partial": b"2"}
        row = {"case": "a", "exit": 2, "expected_exit": 2, "passed": True, "input_sha256": sha(b"1"), "output_sha256": sha(b"2")}
        self.assertEqual(problems(files, cases=[row]), [])
        for cells, text in (({"exit": 0}, "case a"), ({"passed": False}, "case a"), ({"input_sha256": "0" * 64}, "input_sha256 of a"), ({"output_sha256": "0" * 64}, "output_sha256 of a")):
            self.assertEqual(problems(files, cases=[dict(row, **cells)]), [text])
        self.assertEqual(problems(files, cases=[{k: v for k, v in row.items() if "sha256" not in k}]), [])

    def test_the_published_record_and_the_command(self):
        """The record in ``evidence/`` names the same request, report, and cases."""

        with tempfile.TemporaryDirectory(prefix="raw") as top, mock.patch.object(raw, "ROOT", Path(top)):
            evidence, kept = Path(top, "master_example/evidence"), Path(top, "kept")
            evidence.mkdir(parents=True)
            kept.mkdir()

            def command(*words):
                with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
                    return raw.main(list(words)), out.getvalue()

            def put(about, **record):
                (kept / "MANIFEST.json").write_text(json.dumps(dict({"label": "x", "files": []}, **about)), encoding="utf-8")
                (evidence / ("%s_x.json" % ("direct" if "cases" in about else "native"))).write_text(json.dumps(record), encoding="utf-8")
                return raw.record_problems(kept)

            case = {"case": "a", "exit": 0, "expected_exit": 0, "passed": True}
            self.assertEqual(put({"cases": [case]}, cases=[case]), [])
            self.assertEqual(command("verify", str(kept)), (0, "kept 5 checks 0 problems\n"))
            self.assertEqual(put({"cases": [case]}, cases=[]), ["the record has other cases"])
            self.assertEqual(command("verify", str(kept), str(kept))[0], 1)
            self.assertIn("    the record has other cases", command("verify", str(kept))[1])
            for words in ((), ("verify",), ("other", str(kept)), (str(kept),)):
                self.assertEqual(command(*words), (1, ""))
            self.assertEqual(len(put({}, request_sha256=sha(b"1"), report_sha256=sha(b"2"))), 2)
            (kept / "run").mkdir()
            (kept / "run/input.json").write_bytes(b"1")
            (kept / "run/output.json").write_bytes(b"2")
            self.assertEqual(raw.record_problems(kept), [])
            self.assertEqual(put({}, request_sha256=sha(b"1"), report_sha256="0" * 64), ["the record names another report"])
            self.assertEqual(put({}, request_sha256="0" * 64, report_sha256=sha(b"2")), ["the record names another request"])
            (kept / "MANIFEST.json").write_text("[]", encoding="utf-8")
            self.assertEqual(raw.record_problems(kept), ["no manifest that names a record"])

    def test_keep_hides_private_folders_and_leaves_programs_out(self):
        with tempfile.TemporaryDirectory(prefix="raw") as top:
            work = Path(top, "work")
            (work / "w/programs/project02").mkdir(parents=True)
            (work / "w/programs/project02/a.txt").write_bytes(b"x")
            (work / "programs").write_bytes(b"a file with that name is kept")
            (work / "config.json").write_text(json.dumps({"programs": str(work)}), encoding="utf-8")
            kept = Path(top, "deep/kept")
            raw.keep(work, kept, {"work": work}, {"label": "x"})
            about = json.loads((kept / "MANIFEST.json").read_text(encoding="utf-8"))
            self.assertEqual([row["path"] for row in about["files"]], ["config.json", "programs"])
            self.assertEqual((kept / "config.json").read_bytes(), b'{"programs": "<work>"}')
            self.assertEqual(about["private_originals"], [{"path": "config.json", "original_sha256": sha((work / "config.json").read_bytes()), "changed": True}])
            (work / "note.txt").write_text("in " + work.as_posix(), encoding="utf-8")
            with self.assertRaisesRegex(SystemExit, "names a private folder"):
                raw.keep(work, Path(top, "more"), {"work": work}, {"label": "x"})

    def test_r79_02_malformed_tables_of_the_report(self):
        """A row or a table of a wrong shape is named. The other checks go on, and nothing is raised."""

        for table, cells in (("stages", "fixture_id, stage_id, schedule"), ("edges", "fixture_id, to_stage, from_fixture, edge_id, outcome"), ("edge_items", "fixture_id, to_stage, from_fixture, edge_id, check"), ("contributions", "fixture_id, to_stage, contribution_id, outcome"), ("status", "status")):
            for wrong, text in ((None, "row 0 is not an object"), ([], "row 0 is not an object"), ("x", "row 0 is not an object"), (7, "row 0 is not an object"), ({}, "row 0 has no text in " + cells)):
                report = copy.deepcopy(self.report)
                report["payload"][table][0] = wrong
                self.assertIn("report, %s: %s" % (table, text), problems(dict(self.files, **{REPORT: packed(report)})))
            for wrong in (None, {}, "x", 7):
                report = copy.deepcopy(self.report)
                report["payload"][table] = wrong
                self.assertIn("report, %s: not a list" % table, problems(dict(self.files, **{REPORT: packed(report)})))
            report = copy.deepcopy(self.report)
            del report["payload"][table]
            self.assertIn("report, %s: not a list" % table, problems(dict(self.files, **{REPORT: packed(report)})))

    def test_r79_02_malformed_cells_of_a_stage(self):
        row = self.done[0]
        for wrong in (None, 7, [], {}):
            self.assertIn("report, stages: the run_id of %s is not text" % self.name(row), problems(self.reported(row, run_id=wrong)))
            self.assertIn("report, stages: row 0 has no text in schedule", problems(self.reported(self.report["payload"]["stages"][0], schedule=wrong)))
            for cell in ("execution", "publication", "input_sha256", "output_sha256"):
                self.assertTrue(problems(self.reported(row, **{cell: wrong})), cell)
        for cell in ("execution", "publication", "input_sha256", "output_sha256"):
            self.assertTrue(problems(self.reported(row, drop=(cell,))), cell)
        self.assertIn("%s: publication is missing" % self.name(self.failed), problems(self.reported(self.failed, drop=("publication",))))

    def test_r79_02_malformed_documents(self):
        """Every kept document replaced by another JSON value, one at a time of each kind."""

        run = self.done[3]["run_id"]
        for name in (REPORT, "run/input.json", "w/%s/input.json" % run, "w/requests/%s.json" % run, "w/%s/output.json" % run, "w/store/ledger/2.json", "given/0.json", "w/store/ledger/x.json"):
            for wrong in (b"null", b"[]", b"{}", b"7", b'"x"', b'{"payload":null}', b'{"payload":{"stages":[null]}}', b"\xff", b"[" * 100000):
                self.assertTrue(problems(dict(self.files, **{name: wrong})), (name, wrong[:30]))

    def test_r79_02_malformed_manifests(self):
        """A manifest of a wrong shape is refused before anything else of the set is read."""

        row = {"path": "a", "sha256": sha(b"1"), "size": 1}
        native = {"files": [row], "processes": [], "fixtures": [], "pairs": [], "artifact_version": "1.0.0"}
        case = {"case": "a", "exit": 0, "expected_exit": 0, "passed": True}
        for about, text in (
            (None, "the manifest is not an object"), ([], "the manifest is not an object"), ({}, "files of the manifest: not a list"),
            (dict(native, files=[None]), "files of the manifest: row 0 is not an object"), (dict(native, files=[dict(row, path=1)]), "files of the manifest: row 0 has no text in path"),
            (dict(native, files=[dict(row, size="1")]), "files of the manifest: a size is not an integer"), (dict(native, files=[row, row]), "files of the manifest: a path stands there twice"),
            (dict(native, processes=None), "processes of the manifest: not a list"), (dict(native, processes=[{"command": "plan"}]), "processes of the manifest: plan has no exit, stdout, or stderr"),
            (dict(native, fixtures=[["M"]]), "fixtures of the manifest: not a list of names"), (dict(native, pairs="M-Twin"), "pairs of the manifest: not a list of names"), (dict(native, artifact_version=1), "the manifest has no artifact_version"),
            ({"files": [], "cases": None}, "cases of the manifest: not a list"), ({"files": [], "cases": [7]}, "cases of the manifest: row 0 is not an object"),
            ({"files": [], "cases": [{"case": "a"}]}, "cases of the manifest: a has no exit, expected_exit, or passed"),
        ):
            self.assertIn(text, raw.inspect({"a": b"1"}, about)[1])
        self.assertEqual(raw.inspect({}, {"files": [], "cases": [case]})[1], [])

    def test_r79_02_the_command_line(self):
        """The real command in a process of its own: 0 for a right set, 1 and a named problem for a malformed one, no traceback."""

        kept = ROOT / "master_example/tests/_no_set_here"
        with tempfile.TemporaryDirectory(prefix="raw") as top:
            good, lines = Path(top, "good"), {}
            good.mkdir()
            case = {"case": "a", "exit": 0, "expected_exit": 0, "passed": True}
            texts = {"null": "null", "list": "[]", "cases": json.dumps({"label": "x", "files": [], "cases": [None]}), "broken": "{", "label": json.dumps({"label": "../x", "files": [], "cases": [case]}), "stage": None}
            (good / "MANIFEST.json").write_text(json.dumps({"label": "x", "files": [], "cases": [case]}), encoding="utf-8")
            for name, text in texts.items():
                Path(top, name).mkdir()
                if text is not None:
                    Path(top, name, "MANIFEST.json").write_text(text, encoding="utf-8")

            def command(*words):
                done = subprocess.run([sys.executable, "-B", "-m", "master_example.raw", *map(str, words)], cwd=ROOT, capture_output=True, text=True)
                self.assertNotIn("Traceback", done.stderr)
                return done.returncode, done.stdout

            with mock.patch.object(raw, "record_problems", lambda folder: []):
                self.assertEqual(raw.verify(good)[1], [])
            self.assertEqual(command(), (1, ""))
            self.assertEqual(command("verify"), (1, ""))
            self.assertEqual(command("verify", kept)[0], 1)
            code, text = command("verify", *(Path(top, name) for name in texts))
            self.assertEqual((code, text.count("problems")), (1, len(texts)))
            self.assertNotIn(" 0 problems", text)

    def test_r79_02_malformed_published_records(self):
        with tempfile.TemporaryDirectory(prefix="raw") as top, mock.patch.object(raw, "ROOT", Path(top)):
            evidence, kept = Path(top, "master_example/evidence"), Path(top, "kept")
            evidence.mkdir(parents=True)
            kept.mkdir()
            (kept / "MANIFEST.json").write_text(json.dumps({"label": "x", "files": [], "cases": []}), encoding="utf-8")
            for text, sentence in (("null", "is not an object"), ("[]", "is not an object"), ("{", "cannot be read"), ("[" * 100000, "cannot be read")):
                (evidence / "direct_x.json").write_text(text, encoding="utf-8")
                self.assertEqual(len([line for line in raw.record_problems(kept) if line.startswith("the record direct_x.json") and sentence in line]), 1, text[:9])
            for text in ("{}", '{"cases":null}', '{"cases":[null]}'):
                (evidence / "direct_x.json").write_text(text, encoding="utf-8")
                self.assertEqual(raw.record_problems(kept), ["the record has other cases"])
            (evidence / "direct_x.json").write_text('{"cases":[]}', encoding="utf-8")
            self.assertEqual(raw.record_problems(kept), [])
            for label in (None, 7, [], "a/b", "..", ""):
                (kept / "MANIFEST.json").write_text(json.dumps({"label": label, "files": [], "cases": []}), encoding="utf-8")
                self.assertTrue(raw.record_problems(kept), label)

    def test_d80_01_types_of_a_direct_case(self):
        """False is not 0, 1 is not True, and a digest is text of 64 lowercase hexadecimal digits."""

        files = {"a/input.json": b"1", "a/output.json.partial": b"2"}
        row = {"case": "a", "exit": 0, "expected_exit": 0, "passed": True, "input_sha256": sha(b"1"), "output_sha256": sha(b"2"), "program_sha256": "a" * 64}
        self.assertEqual(problems(files, cases=[row]), [])
        where = "cases of the manifest: %s of a is not "
        for name in ("exit", "expected_exit"):
            for value in (False, 0.0, "0", None, [0]):
                self.assertEqual(problems(files, cases=[dict(row, **{name: value})]), [where % name + "of type int"], value)
        for value in (1, 1.0, "true", None, [True]):
            self.assertEqual(problems(files, cases=[dict(row, passed=value)]), [where % "passed" + "of type bool"], value)
        for name in ("input_sha256", "output_sha256", "program_sha256"):
            for value in ([], {}, None, 7, True, "", "0" * 63, "0" * 65, "A" * 64, "g" * 64, " " + "0" * 63):
                self.assertEqual(problems(files, cases=[dict(row, **{name: value})]), [where % name + "a SHA-256 digest"], value)
        self.assertEqual(problems(files, cases=[row, row]), ["cases of the manifest: a case stands there twice"])
        self.assertEqual(len(problems(files, cases=[dict(row, exit=False, expected_exit=False, passed=1)])), 3)

    def test_d80_01_types_of_a_process(self):
        good = {"command": "plan", "exit": 0, "stdout": "", "stderr": ""}
        self.assertEqual(problems(self.files, processes=[good]), [])
        for name, kind, values in (("exit", "int", (False, 0.0, "0", None)), ("stdout", "str", (None, 0, False, [])), ("stderr", "str", (None, 0, False, {}))):
            for value in values:
                self.assertEqual(problems(self.files, processes=[dict(good, **{name: value})]), ["processes of the manifest: %s of plan is not of type %s" % (name, kind)], value)

    def test_d80_01_types_in_the_ledger_and_the_report(self):
        """The same confusion of 1 and true in the files of a machine run."""

        name = "w/store/ledger/1.json"
        entry = json.loads(self.files[name])
        for cells in ({"seq": True}, {"seq": 1.0}, {"size": float(entry["payload"]["size"])}):
            self.assertIn("ledger entry 1", problems(dict(self.files, **{name: packed({"payload": dict(entry["payload"], **cells)})})), cells)
        for table, column, value, text in (("edge_items", "passed", 1, "seven passed checks of M"), ("contributions", "checks_passed", 7.0, "seven passed checks of source")):
            report = copy.deepcopy(self.report)
            next(row for row in report["payload"][table] if row["fixture_id"] == "M" and column in row)[column] = value
            found = problems(dict(self.files, **{REPORT: packed(report)}))
            self.assertEqual([line for line in found if line.startswith(text)], found, table)
            self.assertEqual(len(found), 1, table)

    def test_d80_01_numbers_that_are_not_finite(self):
        for text in (b"NaN", b"Infinity", b"-Infinity", b"1e999", b'{"a":[-1e999]}'):
            with self.assertRaises(ValueError, msg=text):
                raw._read(text)
        self.assertEqual(raw._read(b'{"a":[1,0.5,true]}'), {"a": [1, 0.5, True]})
        self.assertTrue(raw._same({"b": 1, "a": [2]}, {"a": [2], "b": 1}) and raw._same({"a": [2], "b": 1}, {"b": 1, "a": [2]}))  # the order of the cells does not count
        self.assertTrue(any("is not finite" in line for line in problems(dict(self.files, **{REPORT: b'{"payload":1e999}'}))))

    def test_d80_01_the_record_and_the_command_line(self):
        """The two counterexamples of the review, the same damage in the published record, and controls, by the real command."""

        rows = [{"case": "a", "exit": 0, "expected_exit": 0, "passed": True, "input_sha256": sha(b"1")}, {"case": "b", "exit": 2, "expected_exit": 2, "passed": True}]
        about = {"label": "x", "files": [{"path": "a/input.json", "sha256": sha(b"1"), "size": 1}], "cases": rows}
        def text(**cells):
            return json.dumps(dict(about, cases=[dict(rows[0], **cells), rows[1]]))
        good, bad = json.dumps(about), dict(exit=False, expected_exit=False, passed=1)
        sets = {  # name -> (manifest, record, exit status, sentence)
            "good": (good, good, 0, "0 problems"),
            "list-digest": (text(input_sha256=[]), good, 1, "input_sha256 of a is not a SHA-256 digest"),
            "list-digest-in-both": (text(input_sha256=[]), text(input_sha256=[]), 1, "input_sha256 of a is not a SHA-256 digest"),
            "booleans-in-both": (text(**bad), text(**bad), 1, "exit of a is not of type int"),
            "false-in-the-record": (good, text(exit=False), 1, "the record has other cases"),
            "one-in-the-record": (good, text(passed=1), 1, "the record has other cases"),
            "float-in-the-record": (good, text(expected_exit=0.0), 1, "the record has other cases"),
            "nan-in-the-record": (good, good.replace('"exit": 0', '"exit": NaN', 1), 1, "the record direct_x.json: cannot be read"),
            "nan-in-the-manifest": (good.replace('"exit": 0', '"exit": NaN', 1), good, 1, "NaN is not a JSON number"),
            "too-large": (good.replace('"exit": 0', '"exit": 1e999', 1), good, 1, "is not finite"),
        }
        program = "import sys; from pathlib import Path; from master_example import raw; raw.ROOT = Path(sys.argv[1]); raise SystemExit(raw.main(sys.argv[2:]))"
        with tempfile.TemporaryDirectory(prefix="raw") as top:
            for name, (manifest, record, status, sentence) in sets.items():
                place = Path(top, name)
                (place / "kept/a").mkdir(parents=True)
                (place / "master_example/evidence").mkdir(parents=True)
                (place / "kept/a/input.json").write_bytes(b"1")
                (place / "kept/MANIFEST.json").write_text(manifest, encoding="utf-8")
                (place / "master_example/evidence/direct_x.json").write_text(record, encoding="utf-8")
                done = subprocess.run([sys.executable, "-B", "-c", program, str(place), "verify", str(place / "kept")], cwd=ROOT, capture_output=True, text=True)
                self.assertEqual((done.returncode, done.stderr), (status, ""), name)
                self.assertIn(sentence, done.stdout, name)

    def test_on_the_disk(self):
        """``keep`` and ``verify``: a byte, a file, and the manifest itself."""

        with tempfile.TemporaryDirectory(prefix="raw") as top:
            work, kept = Path(top, "work"), Path(top, "kept")
            for name, data in self.files.items():
                path = work / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
            about = {"artifact_version": registry().program("P10").artifact_version, "fixtures": ["M", "N7"], "pairs": [], "label": "made-here", "processes": []}
            raw.keep(work, kept, {}, about)
            self.assertEqual(raw.verify(kept)[1], [])
            self.assertEqual(raw.record_problems(kept), ["the record native_made-here.json is missing"])
            path = kept / REPORT
            path.write_bytes(path.read_bytes().replace(b"completed", b"Completed", 1))
            self.assertIn("digest of " + REPORT, raw.verify(kept)[1])
            (kept / "more.txt").write_bytes(b"x")
            self.assertIn("the files are not those of the manifest", raw.verify(kept)[1])
            for text in ("{", "[]", "{}"):
                (kept / "MANIFEST.json").write_text(text, encoding="utf-8")
                self.assertTrue(raw.verify(kept)[1], text)
            (kept / "MANIFEST.json").unlink()
            self.assertIn("cannot be read", raw.verify(kept)[1][0])


if __name__ == "__main__":
    unittest.main()
