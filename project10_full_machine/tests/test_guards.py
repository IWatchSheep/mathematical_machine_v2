"""Guards that a changed program showed to be untested. Assignment 77, mutation round _a.

Each test states one rule of the full machine. Nothing here starts a program.
"""

import contextlib
import hashlib
import io
import json
import unittest
from copy import copy
from dataclasses import replace
from types import SimpleNamespace
from unittest import mock

from project10_full_machine import command, launch, machine as full, places, routing
from project10_full_machine.edges import CARDINALITIES, EdgeFault, Item, _fits, parse
from project10_full_machine.machine import LOCAL_RUN, Launched, Stage, fixture_document, machine_request, run_machine
from project10_full_machine.plan import PlanFault, order, requirements, stage_rows, stages_of
from project10_full_machine.registry import COUNTABLE, ConfigurationFault, Registry
from project10_full_machine.tests import test_command
from project10_full_machine.tests.standin import StandIn, cached, documents, every, machine, registry
from project10_full_machine.tests.test_routing import edge, producer, routed
from project10_full_machine.tests.test_rules import TEXT


class Launch(test_command.Base):
    """``Native`` around a runner and a store that only answer."""

    def launched(self, status="ok", kind=launch.ORDINARY, output=b"{}", stored="accepted", evidence=None):
        pin = registry().program("P05")
        runner = mock.Mock()
        runner.prepare.return_value = SimpleNamespace(run_id="a" * 32, findings=(), invocation=SimpleNamespace(work_directory="W"))
        runner.execute.return_value = SimpleNamespace(status=status)
        runner.evidence.return_value = evidence
        self.native = launch.Native((self.root / "programs").as_posix(), (self.root / "work").as_posix())
        self.native.prepare([])
        self.native.supplied["project05"] = SimpleNamespace(install=lambda folder: folder.path + "/project05")
        with mock.patch.object(launch, "Runner", return_value=runner), mock.patch.object(launch, "read_ordinary", return_value=(kind, output)) as read, \
                mock.patch.object(launch, "store", return_value=SimpleNamespace(status=stored, head="h1")) as kept:
            made = self.native(pin, "census", ("CensusRequest", "CensusResult"), registry().container("P05"), b"request")
        self.timeout, self.read, self.kept = runner.prepare.call_args.args[2], read, kept
        self.assertEqual((self.root / "work" / "requests" / ("a" * 32 + ".json")).read_bytes(), b"request")
        return made

    def test_an_accepted_result(self):
        self.assertEqual(self.launched(), Launched("a" * 32, "ok", "accepted", b"{}"))
        self.assertEqual((self.timeout, self.read.call_args.args), (60000, ("W/output.json", 1048576)))
        stage = SimpleNamespace(run=SimpleNamespace(run_id="a" * 32))
        for status, expected in (("accepted", b"kept"), ("refused", None)):
            with mock.patch.object(launch, "load", return_value=SimpleNamespace(status=status, document=b"kept")) as load:
                self.assertEqual(self.native.reload(stage), expected)
            self.assertEqual((load.call_args.args[1], load.call_args.kwargs["trusted_head"]), ("CensusResult", "h1"))

    def test_a_failed_run_is_never_stored(self):
        text = json.dumps({"payload": {"errors": [{"location": "/payload/n", "message": "too large"}, {"location": "/x", "message": "y"}]}})
        made = self.launched(status="input-error", evidence=text)
        self.assertEqual(made, Launched("a" * 32, "input-error", "refused", None, "input-error at /payload/n: too large"))
        self.assertEqual((self.read.called, self.kept.called, self.native.stored), (False, False, {}))

    def test_a_failed_run_without_a_report(self):
        for evidence in (None, "", "{}", '{"payload":{"errors":[]}}', "[]"):
            self.assertEqual(launch._reason(evidence, SimpleNamespace(status="timeout")), "timeout")

    def test_an_output_that_is_no_ordinary_file(self):
        made = self.launched(kind="link")
        self.assertEqual((made.publication, made.output, made.reason, self.kept.called), ("refused", None, "the output cannot be read", False))

    def test_an_output_that_cannot_be_read(self):
        self.assertEqual(self.launched(output=None).publication, "refused")
        self.assertFalse(self.kept.called)

    def test_a_result_that_the_store_refuses(self):
        made = self.launched(stored="tampered")
        self.assertEqual((made.publication, made.output, made.reason, self.native.stored, self.native.head), ("refused", None, "store: tampered", {}, None))


class Command(test_command.Base):
    def test_size_limit(self):
        self.assertEqual(places.READ_LIMIT, 1048576)
        path = self.root / "big"
        path.write_bytes(b" " * 1048576)
        self.assertEqual(len(command.read(path.as_posix())), 1048576)
        path.write_bytes(b" " * 1048577)
        with self.assertRaisesRegex(ConfigurationFault, "size limit"):
            command.read(path.as_posix())

    def test_the_reason_is_told(self):
        self.assertEqual(self.call("plan", "--fixtures", "m.json", "--output", self.run), 1)
        self.assertIn("not an exact absolute path", self.error)
        self.plan()
        for text in ("[]", "{}", '{"programs":"C:/p","work_root":"C:/w"}'):
            path = self.root / "config.json"
            path.write_text(text, encoding="utf-8")
            self.assertEqual(self.machine(path), 1)
            self.assertIn("the configuration has programs", self.error)
        self.assertEqual(self.machine(self.configuration(timeout_ms=1.5)), 1)
        self.assertIn("the configuration has programs", self.error)

    def test_input_and_output_stand_in_one_folder(self):
        self.plan()
        (self.root / "other").mkdir()
        config = self.configuration()
        for source, output in ((self.run / "input.json", self.root / "other" / "output.json"), (self.run / "input.json", self.run / "out.json"), (self.fixture, self.root / "output.json")):
            self.assertEqual(self.call("machine", "--config", config, "--input", source, "--output", output), 1)
            self.assertIn("stand in one folder", self.error)
        (self.run / "output.json").write_bytes(b"older")
        self.assertEqual(self.machine(config), 1)
        self.assertIn("stand in one folder", self.error)
        self.assertEqual((self.run / "output.json").read_bytes(), b"older")

    def test_a_pair_has_two_names(self):
        for text in ("E3", "E3-E3-E3"):
            self.assertEqual(self.call("plan", "--fixtures", self.fixture, "--pairs", text, "--output", self.run), 2, text)
            for name in self.names():
                (self.run / name).unlink()

    def test_a_word_too_many_is_a_wrong_call(self):
        self.assertEqual(self.call("plan", "--fixtures", self.fixture, "--output", self.run, "more"), 1)
        self.assertIn("usage", self.error)
        self.assertEqual(self.names(), [])
        self.plan()
        self.assertEqual(self.call("machine", "--config", "a", "--config", self.configuration(), "--input", self.run / "input.json", "--output", self.run / "output.json"), 1)
        self.assertIn("--config is given more than once", self.error)
        self.assertEqual(self.names(), ["fixtures", "input.json"])

    def test_a_file_that_cannot_be_written_is_exit_1(self):
        real = places.create_exclusive
        for name in ("input.json", "output.json", "problems.csv"):
            def write(path, data, name=name):
                return "denied" if path.endswith(("/" + name, "/" + name + ".partial")) else real(path, data)
            (self.root / name).mkdir()
            self.run = self.root / name
            if name != "input.json":
                self.fixture.write_bytes(b"{}")
            with mock.patch.object(places, "create_exclusive", write):
                self.assertEqual(self.call("plan", "--fixtures", self.fixture, "--output", self.run), 1, name)

    def test_a_report_that_cannot_be_written_is_exit_1(self):
        self.plan()
        for report in (None, b"report"):
            with mock.patch.object(command, "Native"), mock.patch.object(command, "execute", return_value=(report, None)), mock.patch.object(places, "create_exclusive", return_value="denied"):
                self.assertEqual(self.machine(self.configuration()), 1)
        with mock.patch.object(command, "Native"), mock.patch.object(command, "execute", return_value=(None, None)):
            self.assertEqual(self.machine(self.configuration()), 1)
        self.assertEqual(self.names(), ["fixtures", "input.json"])


class Rules(unittest.TestCase):
    def test_cardinalities(self):
        """§G.4.4.4."""

        self.assertEqual(CARDINALITIES, {"exactly-one": (1, 1), "zero-or-one": (0, 1), "one-or-more": (1, None), "zero-or-more": (0, None)})

    def test_units(self):
        """U2: a unit is kept, or one of the two is dimensionless."""

        kinds = lambda a, b: (("RAT", None, a), ("RAT", None, b))
        keep, drop = Item("x"), Item("x", unit=False)
        dash = "—"
        self.assertEqual([_fits(*kinds("u", "u"), keep), _fits(*kinds("u", "v"), keep), _fits(*kinds("u", dash), keep)], [True, False, False])
        self.assertEqual([_fits(*kinds("u", dash), drop), _fits(*kinds(dash, "u"), drop), _fits(*kinds("u", "v"), drop), _fits(*kinds(dash, dash), drop)], [True, True, False, False])
        for item, a, b, good in ((keep, "u", "u", True), (drop, "u", "v", False), (drop, "u", dash, True), (drop, "u", "u", False)):
            made = replace(edge("I-03"), pipelines=(("p", (), (SimpleNamespace(field="f", table="T", items=(replace(item, table="T", column="c"),)),)),))
            source = SimpleNamespace(columns={"T": {"c": {"unit": a}}})
            target = SimpleNamespace(columns={"T": {"x": {"unit": b}}}, fields={made.to_bundle: {"f": {"table": "T"}}})
            found = routing.unit_check(made, source, target)
            self.assertEqual(found, (good, "%d columns keep their unit, %d have it recorded by their role" % (item.unit, not item.unit)))

    def test_bad_lines(self):
        head = "edge a P b -> Q c # one # two\n\npipeline p\n"
        for bad in ("rows f T key same role r : a=", "rows f T key same role r : a='x", "rows f T key same role r : a=x'", "rows f T key same role r", "scalar n ? T.c", "scalar n = T.c more", "scalar n", "filter T.c ~ a", "filter T.c = a b",
                    "status T.c fine a blocked b", "status T.c ok a not b", "status T.c ok a", "join T in A.b = T.b", "rows f T key same part r : a", "lineage a b c", "lineage a b c d e"):
            with self.assertRaisesRegex(EdgeFault, r"line 4\b", msg=bad):
                parse(head + bad)
        self.assertEqual(parse(head + "rows f T key same role r : a='x'")[0][0].pipelines[0][2][0].items, (Item("a", literal="x"),))

    def test_the_checker_says_what_is_wrong(self):
        block = TEXT[TEXT.index("edge I-03"):TEXT.index("edge I-04")]
        for old, new, text in (
            ("start M1", "start M1\n    start M1", "one start, first"), ("    start M1\n", "", "one start, first"),
            ("start M1", "start M9", "table M9"), ("rows lattice M1 key", "rows lattice Union key", "table Union is not in the tuples"),
            ("row1_lattice : width offset", "row1_lattice : width offset colour=M1.width", "unknown destination lattice.colour"),
            ("row1_lattice : width offset", "row1_lattice : width offset=M1.colour", "unknown M1.colour"),
            ("row1_lattice : width offset", "row1_lattice : width offset=RowUnits.units", "unknown RowUnits.units"),
            (block, "", r"Row1Request: nothing fills lattice\b"),
        ):
            self.assertIn(old, TEXT)
            with self.assertRaisesRegex(ConfigurationFault, text):
                Registry(edges=TEXT.replace(old, new, 1).encode("utf-8"))

    def test_countable_and_commands(self):
        self.assertEqual(COUNTABLE, (1, 4, 6, 12))
        for number in range(1, 10):
            name = "P0%d" % number
            for command_name in registry().container(name, 1).index["commands"]:
                for side, bundle in zip(("request", "result"), registry().bundles(name, command_name)):
                    self.assertEqual(registry().command_of(name, bundle, side), command_name)


class Plan(unittest.TestCase):
    def stages(self, **change):
        fields = dict(every()["M"], **change)
        return ["%s.%s" % stage for stage in stages_of({name: value for name, value in fields.items() if value is not None})]

    def test_the_stages_follow_from_the_supplied_data(self):
        """README §G.5.10 and the demands of each request in §G.5."""

        music = ["P02.fit-rows", "P02.skeleton", "P03.merge", "P06.arithmetic", "P04.row1"]
        plain = [{key: value for key, value in every()["M"]["setting"][0].items() if key != "correspond_n"}]
        self.assertEqual(self.stages(setting=plain), music + ["P05.trajectory", "P07.journey", "P08.outcome", "P09.project", "P08.catalogue"])
        self.assertEqual(self.stages(items=None, path=None, setting=plain), music + ["P05.trajectory"])
        setting = [{key: value for key, value in plain[0].items() if key != "composition"}]
        self.assertEqual(self.stages(items=None, setting=setting, valuation=None), music + ["P07.journey"])
        self.assertEqual(self.stages(items=None, rows=every()["M"]["rows"][:1], setting=plain), music[:2])
        self.assertEqual(self.stages(items=None, piece=None, setting=plain), music[:4])

    def test_a_count_needs_a_piece(self):
        setting = [dict(every()["M"]["setting"][0], correspond_n=6)]
        self.assertEqual(self.stages(setting=setting)[-3:], ["P01.count", "P05.census", "P09.correspond"])
        with self.assertRaisesRegex(PlanFault, "needs a piece"):
            self.stages(setting=setting, piece=None)

    def test_a_missing_producer(self):
        """A required one is a fault; an optional one only leaves its edge out."""

        plan = stage_rows("F", (("P03", "merge"), ("P06", "arithmetic")))
        with self.assertRaisesRegex(PlanFault, "P03.merge of F needs P02.fit-rows of F"):
            requirements(plan, [], registry())
        plan = stage_rows("F", (("P02", "fit-rows"), ("P03", "merge"), ("P06", "arithmetic")))
        self.assertEqual([(r["stage_id"], r["edge_id"], r["mode"]) for r in requirements(plan, [], registry())], [
            ("P03.merge", "I-01", "required"), ("P03.merge", "I-02", "required"), ("P06.arithmetic", "I-08", "required")])

    def test_a_cycle_has_no_order(self):
        plan = [{"fixture_id": "F", "stage_id": name} for name in "ab"]
        needs = [{"fixture_id": "F", "stage_id": a, "requires_fixture": "F", "requires_stage": b} for a, b in ("ab", "ba")]
        self.assertEqual(order(plan, needs[:1]), [("F", "b"), ("F", "a")])
        with self.assertRaisesRegex(PlanFault, "cycle"):
            order(plan, needs)


class Route(unittest.TestCase):
    def test_an_empty_collection_is_an_explicit_field(self):
        name, steps, maps = edge("I-04").pipelines[0]
        none = tuple(replace(step, cardinality="zero-or-more") if step.op == "expect" else step for step in steps)
        none = (none[0], SimpleNamespace(op="filter", table="Row", column="phase", values=("nobody",), blocked=()), *none[1:])
        made = routed("I-04", "P02.fit-rows", pipelines=((name, none, maps),))
        self.assertEqual((made.outcome, made.empty), ("routed", {maps[0].field}))
        self.assertEqual(routed("I-04", "P02.fit-rows").empty, set())

    def test_two_sources_of_one_scalar(self):
        one, two = routed("I-01", "P02.fit-rows"), routed("I-02", "P02.fit-rows")
        other = copy(one)
        other.rows = []
        build = lambda *made: routing.assemble(list(made), registry().program("P03"), registry().container("P03"), registry().shape("P03"), "MergeRequest", "P03.merge")
        with self.assertRaisesRegex(routing.RoutingFault, "two sources for lattice_a"):
            build(one, two, other)
        sources = json.loads(build(one, two))["payload"]["sources"]
        self.assertEqual([row["ref_id"] for row in sources], ["s%d" % k for k in range(1, len(sources) + 1)])

    def test_the_whole_request_is_sorted(self):
        """Each contribution is good alone; a sound whose row is missing is found by the SORT of the union."""

        given = cached("M", "Twin", pairs=(("M", "Twin"),))[1].fixtures["M"]
        fixed = routing.evaluate(edge("fixture", "P04.Row1Request"), given, registry().shape("P10"), registry().shape("P04"), "G", "fixture")
        rows = routed("I-04", "P02.fit-rows")
        build = lambda: routing.assemble([fixed, routed("I-03", "P03.merge"), rows], registry().program("P04"), registry().container("P04"), registry().shape("P04"), "Row1Request", "P04.row1")
        self.assertTrue(build())
        first = next(row for row in rows.rows if row.field == "rows")
        rows.rows = [row for row in rows.rows if row is not first]
        with self.assertRaisesRegex(routing.RoutingFault, "request-level SORT"):
            build()

    def test_what_the_checks_report(self):
        stage = cached("M", "Twin", pairs=(("M", "Twin"),))[1].stages["M", "P04.row1"]
        made = routed("I-03", "P03.merge")
        found = routing.check_routed(made, stage.request, registry().shape("P03"), registry().shape("P04"))
        keys = len(registry().shape("P03").keys["M1"])
        self.assertEqual(found["X.V3"], (True, "%d copied values are equal" % (2 + keys)))
        self.assertEqual(found["X.V1"][1], "1 references to the published document")
        self.assertEqual(found["assumptions"], (True, "uses A2"))
        every_one = replace(edge("I-03"), assumptions=("A1", "A2", "A3", "A4", "A5", "A6"))
        self.assertEqual(routing.assumption_check(every_one), (True, "uses A1, A2, A3, A4, A5, A6"))
        self.assertEqual(routing.assumption_check(replace(every_one, assumptions=())), (True, "uses no recorded assumption"))

    def test_key_columns(self):
        shape = SimpleNamespace(keys={"T": ("a",)}, columns={"T": {"a": {"column_type": "ID"}, "b": {"column_type": "ID"}}})
        self.assertTrue(routing._kinds(shape, "T", [{"column": "a", "text": "x"}]))
        for key in ([{"column": "b", "text": "x"}], [], [{"column": "a", "int": 1}]):
            self.assertIs(routing._kinds(shape, "T", key), False)

    def test_lineage(self):
        line = SimpleNamespace(edge_id="I-03", table="T", role="r", source_edge="I-04")
        def document(refs, rows=True):
            payload = {"sources": [{"derived_table": table, "role": role, "source_document_sha256": sha} for table, role, sha in refs], "ts": [{"type": "T"}] if rows else []}
            return SimpleNamespace(producer=SimpleNamespace(fixture_id="M", data=json.dumps({"payload": payload}).encode()))
        source = SimpleNamespace(edge=SimpleNamespace(edge_id="I-04"), outcome="routed", producer=SimpleNamespace(fixture_id="M", sha256="1"))
        check = lambda made, *others: routing.check_lineage(line, made, others)
        self.assertIsNone(check(document([("T", "r", "1")]), source))
        self.assertIsNone(check(document([("T", "r", "1"), ("T", "other", "2"), ("U", "r", "2")]), source))
        self.assertIsNone(check(document([], rows=False), source))
        self.assertIsNone(check(document([("T", "r", "2")])))
        self.assertIsNone(check(document([("T", "r", "2")]), SimpleNamespace(**dict(vars(source), outcome="blocked"))))
        for refs in ([("T", "r", "2")], [("T", "r", "1"), ("T", "r", "2")], [], [("T", "other", "1")]):
            self.assertIn("does not come from the same", check(document(refs), source))


class Run(unittest.TestCase):
    def test_a_failed_check_starts_no_program(self):
        """P10.V2: the consumer runs only after every check of its edges passed."""

        real = routing.check_routed
        self.assertEqual({row["checks_passed"] for row in machine("M")[0]["contributions"]}, {7})
        for check in ("X.V1", "assumptions"):
            def damaged(made, request, source, target, mode, check=check):
                found = real(made, request, source, target, mode)
                return dict(found, **{check: (False, "damaged")}) if made.edge.edge_id == "I-03" else found
            with mock.patch.object(full, "check_routed", damaged):
                report, _made, launcher = machine("M")
            stages = {row["stage_id"]: row for row in report["stages"]}
            self.assertEqual((stages["P04.row1"]["schedule"], "run_id" in stages["P04.row1"]), ("routing-error", False))
            self.assertIn("failed " + check, stages["P04.row1"]["reason"])
            self.assertNotIn("P04.row1", launcher.calls)

    def test_a_broken_lineage_starts_no_program(self):
        asked = []
        def wrong(line, made, _others):
            asked.append((line.edge_id, made.edge.edge_id, made.outcome))
            return "another run" if line.edge_id == "I-03" else None
        with mock.patch.object(full, "check_lineage", wrong):
            report, _made, launcher = machine("M")
        stages = {row["stage_id"]: row for row in report["stages"]}
        self.assertEqual((stages["P04.row1"]["schedule"], stages["P04.row1"]["reason"]), ("routing-error", "I-03: another run"))
        self.assertNotIn("P04.row1", launcher.calls)
        self.assertTrue(asked)
        self.assertEqual({(a == b, outcome) for a, b, outcome in asked}, {(True, "routed")})

    def test_checks_that_were_not_made_are_not_passed(self):
        broken = StandIn({"P03.merge": lambda made: Launched(made.run_id, "ok", "accepted", made.output.replace(b'"artifact_version":"0.3.0"', b'"artifact_version":"9.9.9"'))})
        with mock.patch.object(full.Machine, "_unbound", return_value=""):
            report = machine("M", launcher=broken)[0]
        items = [row for row in report["edge_items"] if (row["edge_id"], row["to_stage"]) == ("I-03", "P04.row1")]
        found = {row["check"]: (row["passed"], row["detail"]) for row in items}
        self.assertEqual({name for name, value in found.items() if value == (False, "not-performed")}, {"X.V1", "X.V2", "X.V3", "X.V4", "units"})
        self.assertEqual((found["version"][0], found["assumptions"][0]), (False, True))

    def test_a_required_input_of_a_blocked_stage_blocks(self):
        """§G.5.10 rules table. No plan of the present fixtures has this case, so it is built by hand."""

        report, made, launcher = machine("M")
        need = next(row for row in report["requirements"] if row["stage_id"] == "P05.trajectory") if "requirements" in report else {
            "fixture_id": "M", "stage_id": "P05.trajectory", "requires_fixture": "M", "requires_stage": "P04.row1", "edge_id": "I-05", "mode": "required"}
        made.stages["M", "P04.row1"].schedule = "blocked"
        before = len(launcher.calls)
        stage = Stage(made.stages["M", "P05.trajectory"].row)
        made._stage(stage, [need])
        self.assertEqual((stage.schedule, stage.blocked_by, stage.reason), ("blocked", "P04.row1", "I-05: no mathematical result exists to route"))
        self.assertEqual(len(launcher.calls), before)

    def test_counts_inputs_and_followed_references(self):
        data = documents("M", "Twin")
        held = {hashlib.sha256(d).hexdigest(): d for d in data}
        request = machine_request(registry(), data, [("M", "Twin")])
        raw, made = run_machine(registry(), StandIn(), request, held)
        report = json.loads(raw)
        status = report["payload"]["status"][0]
        self.assertEqual((status["completed"], status["blocked"], status["not_run"], status["routing_error"], status["failed"]), (len(made.stages), 0, 0, 0, 0))
        self.assertEqual({row["name"]: row["sha256"] for row in report["provenance"]["inputs"]}, {
            "input.json": hashlib.sha256(request).hexdigest(), "fixture-1.json": json.loads(request)["payload"]["fixtures"][0]["document_sha256"],
            "fixture-2.json": json.loads(request)["payload"]["fixtures"][1]["document_sha256"]})
        texts = [text for stage in made.stages.values() for text in (stage.request, stage.producer.data)]
        self.assertEqual(made.followed, sum(len(json.loads(text)["payload"].get("sources", ())) for text in texts))
        self.assertEqual((made.count_n("M"), made.count_n("M-Twin"), LOCAL_RUN), (6, 1, "f" * 32))
        self.assertEqual(cached("Other")[1].count_n("Other"), every()["Other"]["setting"][0].get("correspond_n", 1))

    def test_a_document_under_another_name(self):
        data = documents("M", "Twin")
        held = {hashlib.sha256(d).hexdigest(): d for d in data}
        document = json.loads(machine_request(registry(), data))
        first, second = document["payload"]["fixtures"]
        first["document_sha256"], second["document_sha256"] = second["document_sha256"], first["document_sha256"]
        request = json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        with self.assertRaisesRegex(PlanFault, "names another fixture"):
            run_machine(registry(), StandIn(), request, held)

    def test_a_name_of_24_characters(self):
        setting = [dict(every()["M"]["setting"][0], fixture_id="x" * 24)]
        self.assertTrue(machine_request(registry(), [fixture_document(registry(), dict(every()["M"], setting=setting))]))


if __name__ == "__main__":
    unittest.main()
