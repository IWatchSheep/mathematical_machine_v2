"""Tests of the shared shell: declaration language, adapter, process contract.

README §F.2.6, §G.12. The mathematics is tested in the projects.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from machine_component import Link, Result, handle, one_document
from machine_component.adapter import InputError, key_conditions
from machine_component.cli import run_command
from machine_component.rules import RulesFault, build, parse
from machine_component.testing import problems, request_bytes, rows, run
from machine_exchange import BYTE_LIMIT, fingerprint_of_bytes, rational
from machine_sorter import check
from project05_trajectories.component import COMPONENT as P05
from project06_divisibility.component import COMPONENT as P06
from project08_outcomes_logic.component import COMPONENT as P08

ROOT = Path(__file__).resolve().parents[2]
PROJECTS = sorted(ROOT.glob("project0[2-9]_*"))
SMALL = """ruleset t 1.0.0 t.io 1.0.0
component T
command go Ask Answer
table A T.T.A one row = one thing
  a | ID | - | R | PK
  kind | ENUM(x,y) | - | R
  n | POS | - | C
table B T.T.B one row = one list
  a | ID | - | R | PK
  parts | LIST(POS) nonempty | - | R
fk B.a -> A
when A.n : kind = x
bundle Ask
  things | A | R | 1..
bundle Answer
  things | A | R | 1..
  lists | B | O | 0..3
"""


class Declarations(unittest.TestCase):
    def test_every_generated_document_is_its_declaration(self):
        for folder in PROJECTS + [ROOT / "project10_full_machine"]:
            source = next((folder / "rules").glob("*.tables.txt"))
            made = build(source.read_text(encoding="utf-8"))
            for data, kind in zip(made, ("rules.json", "architecture.json", "columns.csv")):
                path = source.with_name(source.name.replace("tables.txt", kind))
                self.assertEqual(path.read_bytes(), data, path.name)
            self.assertTrue(check(made[0], made[1]).passed, source.name)

    def test_small_declaration(self):
        rules, architecture, table = build(SMALL)
        self.assertTrue(check(rules, architecture).passed)
        self.assertEqual(table.decode().splitlines()[1], "T.T.A,a,ID,,\u2014,required,PK,,")

    def test_more_unreadable_lines(self):
        """A comment line counts; an empty type, a bad relation, and a constrained scalar are refused."""

        for text, number in (
            ("# note\n" + SMALL.replace("POS | - | C", "POS | - | Q"), 8), (SMALL.replace("n | POS", "n | "), 7),
            (SMALL + "relation A : n lt\n", 18), (SMALL.replace("POS | - | C", "pos | - | C"), 7),
            (SMALL.rstrip() + "\n  x | POS nonzero | - | R\n", 18),
        ):
            with self.assertRaisesRegex(RulesFault, r"^line %d:" % number):
                parse(text)
        with self.assertRaisesRegex(RulesFault, "rule language refused"):
            build(SMALL.replace("ruleset t 1.0.0", "ruleset t 1.x.0"))

    def test_unreadable_lines_name_their_number(self):
        for old, new in (
            ("ID | - | R | PK", "ID | - | R | KEY"), ("POS | - | C", "POS | - | Q"), ("ENUM(x,y)", "ENUM"), ("LIST(POS)", "LIST"),
            ("nonempty", "nonempti"), ("fk B.a -> A", "fk B.a => A"), ("when A.n : kind = x", "when A.n kind"), ("component T", "komponent T"),
        ):
            with self.assertRaisesRegex(RulesFault, r"line \d+"):
                parse(SMALL.replace(old, new, 1))
        with self.assertRaises(RulesFault):
            parse("ruleset t 1.0.0 t.io 1.0.0\n  a | ID | - | R\n")


class Adapter(unittest.TestCase):
    data = request_bytes(P05, "census", {"n": 6})

    def test_every_project_opens_with_its_pins(self):
        import importlib
        for folder in PROJECTS:
            component = importlib.import_module(folder.name + ".component").COMPONENT
            self.assertIsNotNone(component.open(), folder.name)
            self.assertEqual((component.interface_version, component.artifact_version), ("1.0.0", "1.0.0"))

    def test_answer_names_its_producer_and_its_input(self):
        out = run(P05, "census", self.data)
        header = json.loads(out.result)["provenance"]
        self.assertEqual(header["producer"], {"component": "P05", "interface_version": "1.0.0", "artifact_version": "1.0.0"})
        self.assertEqual(header["inputs"][0]["sha256"], fingerprint_of_bytes(self.data))

    def test_same_request_same_bytes(self):
        self.assertEqual(run(P05, "census", self.data).result, run(P05, "census", self.data).result)

    def test_changed_rule_documents_are_not_trusted(self):
        # The pin covers the canonical content, as in the accepted sorter: an
        # added space is the same document, any other change is another one.
        self.assertEqual(handle(replace(P05, rules=P05.rules + b" "), "census", self.data).status, "success")
        other = P05.rules.replace(b"one term", b"ONE term", 1) if b"one term" in P05.rules else P05.rules.replace(b"one row", b"ONE row", 1)
        self.assertNotEqual(other, P05.rules)
        for change in (
            {"rules": other}, {"rules": P05.rules[:-1]}, {"architecture": P05.architecture[:-1]}, {"rules": P06.rules},
            {"architecture": P05.rules}, {"rules_sha256": "0" * 64}, {"architecture_sha256": "0" * 64},
        ):
            out = handle(replace(P05, **change), "census", self.data)
            self.assertEqual((out.status, out.result), ("internal-failure", None))

    def test_a_failed_check_publishes_nothing(self):
        for check_ in (lambda request, fields: False, lambda request, fields: None, lambda request, fields: fields["nothing"]):
            out = handle(replace(P05, checks=dict(P05.checks, extra=check_)), "census", self.data)
            self.assertEqual((out.status, out.result), ("internal-failure", None))

    def test_a_program_defect_is_not_an_input_refusal(self):
        def broken(_request):
            raise ValueError("a defect")
        self.assertEqual(handle(replace(P05, operations={"census": broken}), "census", self.data).status, "internal-failure")

    def test_a_result_that_breaks_the_rules_is_not_published(self):
        good = {"class": "affine", "count": 4}
        for wrong in ([dict(good, n=0)], [dict(good, n=6)], [dict(good, n=6, other=1)] * 4):
            component = replace(P05, operations={"census": lambda _r, wrong=wrong: Result({"census": wrong})}, checks={})
            self.assertEqual(handle(component, "census", self.data).status, "internal-failure")

    def test_a_wrong_link_is_not_published(self):
        rows_ = [{"n": 6, "class": c, "count": 1} for c in ("affine", "convex", "concave", "mixed")]
        bad = Link("CensusRow", (6,), "CensusRow", (6, "affine"))
        component = replace(P05, operations={"census": lambda _r: Result({"census": rows_}, [bad])}, checks={})
        self.assertEqual(handle(component, "census", self.data).status, "internal-failure")

    def test_hostile_requests(self):
        for bad in (
            b"", b"{", b"[]", b"null", b"\xff\xfe", b"\xef\xbb\xbf" + self.data, self.data + b"x", self.data[:-2],
            self.data.replace(b'"n":6', b'"n":6,"n":7'), self.data.replace(b'"n":6', b'"n":NaN'), self.data.replace(b'"n":6', b'"n":6,"extra":1'),
            self.data.replace(b"project05.io", b"project06.io"), self.data.replace(b'"n":6', b'"n":' + b"9" * 5000), b"[" * 100000, b" " * (BYTE_LIMIT + 1),
        ):
            out = handle(P05, "census", bad)
            self.assertEqual(out.status, "input-refusal", bad[:40])
            self.assertTrue(out.error and out.csv)
            self.assertIsNone(out.result)

    def test_order_of_rows_does_not_matter(self):
        ints = [{"integer_id": "i%d" % k, "value": k, "role": "other"} for k in range(1, 30)]
        one, two = (run(P06, "arithmetic", {"integers": order}) for order in (ints, ints[::-1]))
        self.assertEqual(rows(one, "divisors"), rows(two, "divisors"))

    def test_an_answer_over_the_document_limit_is_refused_not_cut(self):
        ints = [{"integer_id": "i%d" % k, "value": 720720, "role": "other"} for k in range(40)]
        out = run(P06, "arithmetic", {"integers": ints})
        self.assertEqual(out.status, "input-refusal")
        self.assertIn("document limit", problems(out)[0][1])

    def test_sources_of_the_request_are_passed_on(self):
        """An upstream source stays the source; a new role replaces the old one only when it is named."""

        def key(name):
            return [{"column": "integer_id", "text": name}]
        ref = {
            "ref_id": "s1", "derived_table": "Integer", "derived_key": key("x"), "role": "n1", "origin": "upstream",
            "source_document_sha256": "ab" * 32, "source_run": "c" * 32, "source_table": "TerminalSpan",
            "source_key": [{"column": "finish", "rat": rational(3, 2)}],
        }
        fields = {"integers": [{"integer_id": "x", "value": 6, "role": "other"}, {"integer_id": "y", "value": 5, "role": "other"}], "sources": [ref]}
        found = rows(run(P06, "arithmetic", fields), "sources")
        self.assertEqual([row["ref_id"] for row in found], ["s1", "s2", "s3", "s4"])
        by = {(row["derived_table"], row["derived_key"][0]["text"]): row for row in found}
        for table in ("Integer", "Class"):
            row = by[table, "x"]
            self.assertEqual((row["role"], row["origin"], row["source_document_sha256"], row["source_run"], row["source_table"]), ("n1", "upstream", "ab" * 32, "c" * 32, "TerminalSpan"))
            self.assertEqual([(part["column"], part["rat"]) for part in row["source_key"]], [("finish", "3/2")])
            self.assertEqual((by[table, "y"]["origin"], by[table, "y"]["role"]), ("fixture", "integer"))

    def test_the_same_source_is_named_once(self):
        link = Link("Integer", ("x",), "Integer", ("x",), "first")
        component = replace(P06, operations={"arithmetic": lambda request: (lambda made: Result(made.fields, [link, link, replace(link, role="second")]))(P06.operations["arithmetic"](request))})
        found = rows(run(component, "arithmetic", {"integers": [{"integer_id": "x", "value": 6, "role": "other"}]}), "sources")
        self.assertEqual([(row["ref_id"], row["role"]) for row in found], [("s1", "first"), ("s2", "second")])

    def test_messages(self):
        out = run(P05, "nothing", self.data)
        self.assertEqual((out.status, out.message), ("input-refusal", "unknown command"))
        extra = replace(P05, operations={"census": lambda _r: Result({"elsewhere": []})}, checks={})
        out = handle(extra, "census", self.data)
        self.assertEqual(out.status, "internal-failure")
        self.assertIn("a result field is not in CensusResult", out.message)

    def test_sources_point_at_the_request_when_it_has_none(self):
        out = run(P06, "arithmetic", {"integers": [{"integer_id": "x", "value": 6, "role": "other"}]})
        refs = rows(out, "sources")
        self.assertTrue(refs and all(ref["origin"] == "fixture" for ref in refs))


class Lineage(unittest.TestCase):
    """``one_document``: rows that one producer document must have given. Assignment 78."""

    PRODUCERS = {"Curve": ("Curve", "terminal_curve"), "Knot": ("Knot", "terminal_curve")}
    ROWS = [("Curve", ("c",)), ("Knot", ("c", 0))]

    def ref(self, table, *key, sha="1", run_id="a", origin="upstream", role="terminal_curve", source=None):
        slots = [{("int" if type(part) is int else "text"): part, "column": "x"} for part in key]
        found = {"derived_table": table, "derived_key": slots, "role": role, "origin": origin, "source_document_sha256": sha * 64, "source_table": source or table}
        return dict(found, source_run=run_id * 32) if run_id else found

    def origin(self, *refs):
        class Given:
            def rows(self, name):
                return refs
        return one_document(Given(), self.ROWS, self.PRODUCERS)

    def test_origins(self):
        curve, knot = self.ref("Curve", "c"), self.ref("Knot", "c", 0)
        self.assertEqual(self.origin(), "request")
        self.assertEqual(self.origin(curve, knot), "upstream")
        self.assertEqual(self.origin(self.ref("Curve", "c", origin="fixture", run_id=None, role="any"), self.ref("Knot", "c", 0, origin="fixture", run_id=None, role="any")), "fixture")
        self.assertEqual(self.origin(curve, knot, self.ref("Knot", "c", 1, sha="2"), self.ref("Curve", "d", sha="2")), "upstream")
        self.assertEqual(self.origin(self.ref("Curve", "d", sha="2")), "request")

    def test_refusals(self):
        curve, knot = self.ref("Curve", "c"), self.ref("Knot", "c", 0)
        for refs in (
            (curve,), (knot,), (curve, self.ref("Knot", "c", 0, sha="2")), (curve, self.ref("Knot", "c", 0, run_id="b")), (curve, knot, self.ref("Knot", "c", 0, sha="2")),
            (curve, self.ref("Knot", "c", 0, origin="fixture", run_id=None)), (curve, self.ref("Knot", "c", 1)),
        ):
            with self.assertRaisesRegex(InputError, "do not come from one document"):
                self.origin(*refs)
        for wrong in (self.ref("Knot", "c", 0, role="curve"), self.ref("Knot", "c", 0, source="Curve")):
            with self.assertRaisesRegex(InputError, "another table or role"):
                self.origin(curve, wrong)


class KeyConditions(unittest.TestCase):
    """O78-01: `when` rules whose deciding column is a key column. The accepted sorter passes over them."""

    def test_every_rule_of_every_component(self):
        """Each rule alone: the cell is missing where it must stand, and stands where it must not."""

        import importlib
        from machine_exchange import tagged
        judged = 0
        for folder in PROJECTS:
            container = importlib.import_module(folder.name + ".component").COMPONENT.open()
            columns = {(r["table"], r["column"]): r for r in container.index["columns"]}
            for rule in container.index["conditions"]:
                if not columns[rule["table"], rule["when_column"]]["is_key"]:
                    continue
                judged += 1
                here = [r for r in container.index["conditions"] if (r["table"], r["when_column"]) == (rule["table"], rule["when_column"])]
                for status in {v for r in here for v in r["when_values"]} | {"some-other-status"}:
                    right = {rule["when_column"]: status, **{r["column"]: "x" for r in here if status in r["when_values"]}}
                    wrong = {k: v for k, v in right.items() if k != rule["column"]} if status in rule["when_values"] else dict(right, **{rule["column"]: "x"})
                    for cells, count in ((right, 0), (wrong, 1)):
                        payload = tagged("Any", {"t": [tagged(rule["table"], cells)], "n": 3})
                        self.assertEqual(len(key_conditions(container, payload)), count, (folder.name, rule, status))
        self.assertGreater(judged, 10)


class ProcessContract(unittest.TestCase):
    """The statuses of the real program, started as a separate process."""

    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix="mc77"))
        self.addCleanup(shutil.rmtree, self.root)
        self.place = self.root / ("a" * 32)
        self.place.mkdir()

    def argv(self, command, place=None):
        here = (place or self.place).as_posix()
        return ["program", command, "--input", here + "/input.json", "--output", here + "/output.json.partial"]

    def call(self, module, command, data):
        (self.place / "input.json").write_bytes(data)
        done = subprocess.run([sys.executable, "-B", "-m", module, *self.argv(command)[1:]], cwd=self.place,
                              env=dict(os.environ, PYTHONPATH=str(ROOT)), capture_output=True, timeout=60)
        return done, sorted(path.name for path in self.place.iterdir())

    def test_exit_0(self):
        done, files = self.call("project05_trajectories.cli", "census", request_bytes(P05, "census", {"n": 6}))
        self.assertEqual((done.returncode, done.stdout, done.stderr, files), (0, b"", b"", ["input.json", "output.json.partial"]))

    def test_exit_0_for_a_mathematical_no(self):
        fields = {"items": [{"item_id": "E2", "attribute": "success"}], "implications": [{"implication_id": "i", "premise": ["success"], "conclusion": ["affine"]}]}
        done, files = self.call("project08_outcomes_logic.cli", "catalogue", request_bytes(P08, "catalogue", fields))
        self.assertEqual((done.returncode, files), (0, ["input.json", "output.json.partial"]))

    def test_exit_2(self):
        done, files = self.call("project05_trajectories.cli", "census", request_bytes(P05, "census", {"n": 17}))
        self.assertEqual((done.returncode, files), (2, ["input.json", "output.json.partial", "problems.csv"]))

    def test_the_three_statuses_in_this_process(self):
        for n, status, files in ((6, 0, ["input.json", "output.json.partial"]), (17, 2, ["input.json", "output.json.partial", "problems.csv"])):
            (self.place / "input.json").write_bytes(request_bytes(P05, "census", {"n": n}))
            self.assertEqual(run_command(P05, self.argv("census"), str(self.place)), status)
            self.assertEqual(sorted(path.name for path in self.place.iterdir()), files)
            for path in self.place.iterdir():
                path.unlink()

    def test_an_input_over_the_limit_is_refused(self):
        data = request_bytes(P05, "census", {"n": 6})
        (self.place / "input.json").write_bytes(data + b" " * (BYTE_LIMIT + 1 - len(data)))
        self.assertEqual(run_command(P05, self.argv("census"), str(self.place)), 2)

    def test_something_in_the_way_during_the_work(self):
        """A file that appears while the answer is computed is kept, and the status is 1."""

        data = request_bytes(P05, "census", {"n": 6})
        for name in ("output.json.partial", "output.json", "problems.csv"):
            (self.place / "input.json").write_bytes(data)
            def late(request, name=name):
                (self.place / name).write_bytes(b"kept")
                return P05.operations["census"](request)
            component = replace(P05, operations={"census": late})
            self.assertEqual(run_command(component, self.argv("census"), str(self.place)), 1, name)
            self.assertEqual(sorted(path.name for path in self.place.iterdir()), sorted(["input.json", name]))
            self.assertEqual((self.place / name).read_bytes(), b"kept")
            (self.place / name).unlink()

    def test_a_write_that_fails(self):
        """Status 1 whichever file cannot be written, and whatever the failure looks like."""

        from unittest import mock
        from machine_component import cli
        for n, failing in ((6, "output.json.partial"), (17, "output.json.partial"), (17, "problems.csv")):
            for broken in (OSError("disk"), "exists"):
                (self.place / "input.json").write_bytes(request_bytes(P05, "census", {"n": n}))
                real = cli.create_exclusive
                def write(path, data):
                    if not path.endswith("/" + failing):
                        return real(path, data)
                    if type(broken) is str:
                        return broken
                    raise broken
                with mock.patch.object(cli, "create_exclusive", write):
                    self.assertEqual(run_command(P05, self.argv("census"), str(self.place)), 1)
                for path in self.place.iterdir():
                    path.unlink()

    def test_an_input_that_stops_being_readable(self):
        from unittest import mock
        from machine_component import cli
        (self.place / "input.json").write_bytes(request_bytes(P05, "census", {"n": 6}))
        for answer in (("filesystem", None), (cli.ORDINARY, None)):
            with mock.patch.object(cli, "read_ordinary", lambda _path, _limit, answer=answer: answer):
                self.assertEqual(run_command(P05, self.argv("census"), str(self.place)), 1)
        self.assertEqual([path.name for path in self.place.iterdir()], ["input.json"])

    def test_exit_1_and_nothing_written_when_the_call_is_wrong(self):
        data = request_bytes(P05, "census", {"n": 6})
        (self.place / "input.json").write_bytes(data)
        good, here = self.argv("census"), str(self.place)
        other = self.root / ("b" * 32)
        other.mkdir()
        named = self.root / "run"
        named.mkdir()
        (named / "input.json").write_bytes(data)
        for argv, cwd in (
            (good[:-1], here), (good + ["x"], here), ([*good[:2], "--in", *good[3:]], here), (good, str(self.root)), (good, str(other)),
            (self.argv("census", named), str(named)), ([*good[:3], "input.json", *good[4:]], here),
            ([*good[:5], good[5][:-8]], here), ([*good[:5], (other / "output.json.partial").as_posix()], here),
        ):
            self.assertEqual(run_command(P05, argv, cwd), 1, argv)
        self.assertEqual([path.name for path in self.place.iterdir()], ["input.json"])

    def test_nothing_is_overwritten(self):
        (self.place / "input.json").write_bytes(request_bytes(P05, "census", {"n": 6}))
        for name in ("output.json.partial", "output.json", "problems.csv"):
            path = self.place / name
            path.write_bytes(b"kept")
            self.assertEqual(run_command(P05, self.argv("census"), str(self.place)), 1)
            self.assertEqual(path.read_bytes(), b"kept")
            path.unlink()

    def test_missing_input_and_folder_input(self):
        self.assertEqual(run_command(P05, self.argv("census"), str(self.place)), 1)
        (self.place / "input.json").mkdir()
        self.assertEqual(run_command(P05, self.argv("census"), str(self.place)), 1)

    def test_exit_1_for_an_internal_failure_leaves_a_report(self):
        (self.place / "input.json").write_bytes(request_bytes(P05, "census", {"n": 6}))
        bad = replace(P05, checks={"x": lambda _r, _f: False})
        self.assertEqual(run_command(bad, self.argv("census"), str(self.place)), 1)
        self.assertEqual(sorted(p.name for p in self.place.iterdir()), ["input.json", "output.json.partial"])

    def test_unknown_command(self):
        done, files = self.call("project05_trajectories.cli", "sensus", request_bytes(P05, "census", {"n": 6}))
        self.assertEqual(done.returncode, 2)


class Boundaries(unittest.TestCase):
    def test_components_import_only_what_is_declared(self):
        """Standard library, shared infrastructure, and named earlier projects."""

        import ast
        allowed = {"02": {"01"}, "03": {"01", "02"}, "04": {"01", "02"}, "05": {"01"}, "06": set(), "07": {"01"}, "08": set(), "09": {"01"}}
        for folder in PROJECTS:
            number = folder.name[7:9]
            for path in folder.glob("*.py"):
                if path.name == "demo.py":
                    continue
                for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                    names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module] if isinstance(node, ast.ImportFrom) else []
                    for name in (n.split(".")[0] for n in names):
                        if name.startswith("project"):
                            self.assertIn(name[7:9], allowed[number] | {number}, path)
                        else:
                            self.assertTrue(name in sys.stdlib_module_names or name in ("machine_component", "machine_exchange", "machine_sorter", "machine_runner"), (path, name))

    def test_no_float_in_any_core(self):
        import ast
        for folder in PROJECTS:
            for path in folder.glob("*.py"):
                for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                    self.assertFalse(isinstance(node, ast.Constant) and type(node.value) is float, path)
                    self.assertFalse(isinstance(node, ast.Name) and node.id in ("float", "round"), path)


if __name__ == "__main__":
    unittest.main()
