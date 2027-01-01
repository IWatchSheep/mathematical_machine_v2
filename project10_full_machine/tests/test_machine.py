"""The whole machine on every fixture, with a stand-in launcher.

README §F.5, §F.6 F, §G.5.10, §G.7, §G.8. No program is started here; the
native evidence is separate. Expected schedules are typed by hand.
"""

import hashlib
import json
import unittest
from collections import Counter
from unittest import mock

from master_example import fixtures
from project10_full_machine.machine import LIMITATIONS, Launched, Machine, fixture_document, machine_request, run_machine, verify_report
from project10_full_machine.plan import PlanFault
from project10_full_machine.registry import ConfigurationFault
from project10_full_machine.tests.standin import StandIn, cached, documents, every, machine, registry, table

NINE = ("P02.fit-rows", "P02.skeleton", "P03.merge", "P04.row1", "P05.trajectory", "P06.arithmetic", "P07.journey", "P08.outcome", "P09.project")
PAIR = ("M", "Twin")


def schedules(name):
    return {row["stage_id"]: row["schedule"] for row in cached(name)[0]["stages"]}


def pair():
    return cached(*PAIR, pairs=(PAIR,))


class Checkpoints(unittest.TestCase):
    """§F.6 A to F on fixture M: the values that the routed documents carry."""

    def rows(self, stage, field, fixture="M"):
        return table(pair()[1], fixture, stage, field)

    def test_a_fitting(self):
        self.assertEqual({r["lattice_id"]: (r["width"], r["offset"]) for r in self.rows("P02.fit-rows", "lattices")},
                         {"row2.G": ("2", "0"), "row2.S": ("1/2", "0"), "row3.G": ("3/2", "1"), "row3.S": ("1/2", "0")})
        self.assertEqual([(r["n"], r["cuts"]) for r in self.rows("P02.skeleton", "chains")], [(2, [1]), (4, [1, 2, 3])])

    def test_b_merger_and_row_1(self):
        self.assertEqual(self.rows("P03.merge", "m1")[0]["width"], "1/2")
        self.assertEqual(self.rows("P03.merge", "m2")[0]["cycle_units"], 12)
        self.assertEqual(self.rows("P03.merge", "chains")[0]["cuts"], [3, 4, 6, 8, 9])
        self.assertEqual(self.rows("P04.row1", "row1")[0]["column_count"], 26)
        self.assertEqual(self.rows("P04.row1", "terminal")[0]["n1"], 6)

    def test_c_shape_and_arithmetic(self):
        self.assertEqual([r["class"] for r in self.rows("P05.trajectory", "shapes")], ["affine", "mixed"])
        self.assertEqual({r["integer_id"]: (r["value"], r["role"]) for r in self.rows("P06.arithmetic", "integers")},
                         {"a": (4, "row-units"), "b": (3, "row-units"), "cycle": (12, "cycle-count"), "terminal": (6, "terminal-count")})
        check = self.rows("P06.arithmetic", "pair_checks")[0]
        self.assertEqual((check["coprime"], check["product_integer_id"], check["is_coprime_pair_of_product"]), (True, "cycle", True))

    def test_d_journey_outcome_catalogue(self):
        row = self.rows("P07.journey", "episode")[0]
        self.assertEqual((row["n2"], row["n3"], row["n1"]), (8, 12, 6))
        self.assertEqual([r["knot_abs"] for r in self.rows("P07.journey", "terminal_steps")], [20, 22, 24, 26])
        row = self.rows("P08.outcome", "outcome")[0]
        self.assertEqual((row["outcome"], row["shape"], row["training_match"]), ("success", "affine", True))
        self.assertEqual(self.rows("P08.catalogue", "shared"), [{"attribute": "completed"}])
        self.assertEqual({r["implication_id"]: r.get("counterexample") for r in self.rows("P08.catalogue", "implications")},
                         {"success-affine": "E2", "affine-success": "E3", "incomplete-success": None})

    def test_e_common_language(self):
        chains = {r["chain_id"]: (r["n"], r["cuts"]) for r in self.rows("P09.project", "chains")}
        self.assertEqual(chains, {"M.row1-columns": (26, [8, 20]), "M.arithmetic": (26, [8, 20]), "M.story-steps": (6, [2]), "M.boundary-union": (12, [3, 4, 6, 8, 9])})
        self.assertEqual({r["name"]: (r["left_count"], r["right_count"]) for r in self.rows("P09.correspond", "correspondences")},
                         {"cuts-compositions": (32, 32), "equal-divisors": (4, 4), "affine-divisors": (4, 4), "coprime-subsets": (4, 4), "factor-square": (4, 4)})
        found = {r["property"]: r["status"] for r in self.rows("P09.losses", "losses", "M-Twin")}
        self.assertEqual({name for name, status in found.items() if status == "forgotten"}, {"w1", "durations"})
        witness = self.rows("P09.project", "witnesses", "M-Twin")[0]
        self.assertTrue(witness["same_skeleton"] and witness["differs_in"])

    def test_f_whole_report(self):
        report, made, launcher = pair()
        self.assertEqual(report["status"][0]["status"], "complete")
        self.assertEqual((len(report["stages"]), Counter(r["schedule"] for r in report["stages"])), (24, {"completed": 24}))
        self.assertEqual(len(launcher.calls), 24)
        self.assertEqual([r["assumption_id"] for r in report["assumptions"]], ["A1", "A2", "A3", "A4", "A5", "A6"])
        self.assertEqual(len(report["limitations"]), len(LIMITATIONS))
        self.assertTrue(all(item["passed"] for item in report["edge_items"]))
        self.assertEqual(len(report["edge_items"]), 7 * len(report["edges"]))
        self.assertGreater(made.followed, 600)

    def test_m_h4_everything_that_can_be_forgotten(self):
        _report, made, _launcher = cached("M", "Other", pairs=(("M", "Other"),))
        found = {r["property"]: (r["differs"], r["status"]) for r in table(made, "M-Other", "P09.losses", "losses")}
        kept = {"n", "block-order", "block-lengths", "equality", "cuts"}
        self.assertEqual({name for name, value in found.items() if value == (False, "preserved")}, kept)
        self.assertEqual({name for name, value in found.items() if value == (True, "forgotten")}, set(found) - kept)
        self.assertEqual(len(found), 15)


class Fixtures(unittest.TestCase):
    """What becomes of each stage, for every fixture of §F.5.3 and §G.8."""

    def test_completed_variants(self):
        for name in ("E2", "E3", "E4", "S1", "S2", "S1c", "Mprime", "Gap"):
            self.assertEqual(schedules(name), dict.fromkeys(NINE, "completed"), name)
            self.assertEqual(cached(name)[0]["status"][0]["status"], "complete", name)

    def test_e1_to_e4_outcome_and_shape(self):
        for name, outcome, shape in (("M", "success", "affine"), ("E2", "success", "convex"), ("E3", "disappointment", "affine"), ("E4", "disappointment", "convex")):
            made = pair()[1] if name == "M" else cached(name)[1]
            row = table(made, name, "P08.outcome", "outcome")[0]
            self.assertEqual((row["outcome"], row["shape"]), (outcome, shape))

    def test_e5_incomplete(self):
        self.assertEqual(schedules("E5"), dict(dict.fromkeys(NINE, "completed"), **{"P09.project": "blocked"}))
        report, made, _l = cached("E5")
        self.assertEqual(report["status"][0]["status"], "complete-with-nonexistence")
        self.assertEqual(table(made, "E5", "P08.outcome", "outcome"), [{"evaluation": "evaluated", "outcome": "incomplete"}])

    def test_n_4_n_5_no_terminal_count(self):
        for name, status in (("N4", "off-grid"), ("N5a", "invalid-span"), ("N5b", "not-at-finish")):
            self.assertEqual(schedules(name), dict(dict.fromkeys(NINE, "completed"), **{"P05.trajectory": "blocked", "P09.project": "blocked"}))
            report, made, launcher = cached(name)
            blocked = {r["stage_id"]: r for r in report["stages"] if r["schedule"] == "blocked"}
            self.assertEqual(blocked["P05.trajectory"]["blocked_by"], "P04.row1")
            self.assertIn(status, blocked["P05.trajectory"]["reason"])
            self.assertTrue(all("run_id" not in row for row in blocked.values()))
            self.assertNotIn("P05.trajectory", launcher.calls)
            self.assertEqual(table(made, name, "P04.row1", "terminal")[0]["status"], status)
            self.assertEqual(table(made, name, "P07.journey", "journey")[0]["episode_status"], "terminal-not-valid")
            self.assertEqual({r["role"] for r in table(made, name, "P06.arithmetic", "integers")}, {"row-units", "cycle-count"})
            self.assertEqual({(r["stage_id"], r["note_id"]) for r in report["notes"]}, {
                ("P06.arithmetic", "I-09." + name), ("P07.journey", "I-07." + name), ("P08.outcome", "I-10." + name)})
            self.assertEqual(report["status"][0]["status"], "complete-with-nonexistence")

    def test_n_6_not_first_arrival(self):
        self.assertEqual(schedules("N6"), dict(dict.fromkeys(NINE, "completed"), **{"P09.project": "blocked"}))
        made = cached("N6")[1]
        row = table(made, "N6", "P07.journey", "journey")[0]
        self.assertEqual((row["status"], row["first_arrival_index"], row["last_index"]), ("not-first-arrival", 6, 8))
        self.assertEqual(table(made, "N6", "P08.outcome", "outcome")[0]["evaluation"], "not-evaluated")

    def test_n_7_a_refused_input_is_a_failure_not_a_no(self):
        self.assertEqual(schedules("N7"), dict(dict.fromkeys(NINE, "completed"), **{"P07.journey": "failed", "P08.outcome": "not-run", "P09.project": "not-run"}))
        report = cached("N7")[0]
        failed = next(r for r in report["stages"] if r["schedule"] == "failed")
        self.assertEqual((failed["execution"], failed["publication"]), ("input-error", "refused"))
        self.assertIn("no edge A -> M", failed["reason"])
        self.assertEqual(report["status"][0]["status"], "incomplete")

    def test_n_10_missing_valence(self):
        self.assertEqual(schedules("N10"), dict(dict.fromkeys(NINE, "completed"), **{"P08.outcome": "failed"}))
        self.assertEqual(cached("N10")[0]["status"][0]["status"], "incomplete")

    def test_s_1_s_2_coordinates(self):
        base = pair()[1]
        for name, offset, m2 in (("S1", 8, "2"), ("S2", -6, "1")):
            made = cached(name)[1]
            for stage, field, absolute, local in (
                ("P04.row1", "columns", "abs_index", "piece_index"), ("P04.row1", "group_spans", "start_abs", "start_piece"), ("P07.journey", "terminal_steps", "knot_abs", "knot_term"),
            ):
                pairs = list(zip(table(made, name, stage, field), table(base, "M", stage, field)))
                self.assertTrue(pairs and all((a[absolute] - b[absolute], a[local]) == (offset, b[local]) for a, b in pairs))
            self.assertEqual(table(made, name, "P03.merge", "m2")[0]["base"], m2)
            self.assertEqual(table(made, name, "P07.journey", "chains"), table(base, "M", "P07.journey", "chains"))
        self.assertEqual(table(cached("S1c")[1], "S1c", "P03.merge", "union")[0]["start"], "8")

    def test_m_prime_and_gap(self):
        rows = table(cached("Mprime")[1], "Mprime", "P04.row1", "alignments")
        self.assertEqual([r["t"] for r in rows if r["status"] == "non-aligned"], ["5/4"])
        self.assertEqual(table(cached("Mprime")[1], "Mprime", "P04.row1", "row1")[0]["column_count"], 26)
        self.assertEqual(table(cached("Gap")[1], "Gap", "P04.row1", "terminal")[0]["n1"], 6)


class Partial(unittest.TestCase):
    """A fixture plans only the stages its data can feed."""

    def planned(self, **change):
        fields = {key: value for key, value in dict(fixtures.fixture("F"), **change).items() if value is not None}
        data = fixture_document(registry(), fields)
        request = machine_request(registry(), [data])
        report, _m = run_machine(registry(), StandIn(), request, {hashlib.sha256(data).hexdigest(): data})
        return {row["stage_id"]: row["schedule"] for row in json.loads(report)["payload"]["stages"]}

    def test_music_without_story(self):
        story = dict.fromkeys(("states", "edges", "goals", "path", "step_groups", "valuation"))
        self.assertEqual(set(self.planned(**story)), {"P02.fit-rows", "P02.skeleton", "P03.merge", "P04.row1", "P05.trajectory", "P06.arithmetic"})

    def test_no_composition(self):
        setting = [{"fixture_id": "F", "fit_mode": "G", "modes": ["G"]}]
        valuation = [{"episode_ref": "episode", "valence": "success"}]
        found = self.planned(setting=setting, valuation=valuation)
        self.assertNotIn("P05.trajectory", found)
        self.assertEqual(found["P07.journey"], "failed")

    def test_s_fit_when_not_requested_is_a_routing_error(self):
        setting = [{"fixture_id": "F", "fit_mode": "S", "modes": ["G"], "composition": [2, 2, 2]}]
        found = self.planned(setting=setting)
        self.assertEqual((found["P03.merge"], found["P04.row1"]), ("routing-error", "not-run"))


class Scope(unittest.TestCase):
    def test_correspond_and_witness_say_what_they_compared(self):
        """O77-02: routed rows are results of one document each; a witness names what it did not compare."""

        _report, made, _launcher = machine("M", "Twin", pairs=(("M", "Twin"),))
        rows = table(made, "M", "P09.correspond", "correspondences")
        self.assertTrue(len(rows) == 5 and all(row["method"].endswith("; compares the supplied rows, does not authenticate their sources") for row in rows))
        # D78-01: that the rows are published ones is said by the machine, which read the documents.
        judged = {(row["edge_id"], row["check"]): row["passed"] for row in _report["edge_items"] if (row["fixture_id"], row["to_stage"]) == ("M", "P09.correspond")}
        self.assertEqual(judged, {(edge, check): True for edge in ("I-13", "I-14", "I-20") for check in ("X.V1", "X.V2", "X.V3", "X.V4", "version", "units", "assumptions")})
        self.assertIn("X.V1 to X.V3", next(row["statement"] for row in _report["limitations"] if row["limitation_id"] == "L9"))
        witness = table(made, "M-Twin", "P09.project", "witnesses")[0]
        self.assertEqual(witness["not_compared"], ["w1", "durations", "sound-attributes", "offsets", "fit-mode", "states", "graph", "goal", "valence"])


class Defects(unittest.TestCase):
    """A defect is never read as a mathematical no. §G.5.10 rules table."""

    def run_with(self, stage, change, name="M"):
        report, _made, launcher = machine(name, launcher=StandIn({stage: change}))
        return report, {r["stage_id"]: r for r in report["stages"]}, launcher

    def test_each_execution_failure_stops_its_dependants(self):
        for status in ("timeout", "abnormal-termination", "missing-output", "invalid-output", "internal-error", "start-failed", "artifact-refused"):
            report, stages, launcher = self.run_with("P05.trajectory", lambda made, status=status: Launched(made.run_id, status, "refused", None, status))
            self.assertEqual((stages["P05.trajectory"]["schedule"], stages["P05.trajectory"]["execution"]), ("failed", status))
            for name in ("P07.journey", "P08.outcome", "P09.project"):
                self.assertEqual(stages[name]["schedule"], "not-run", name)
                self.assertNotIn(name, launcher.calls)
            self.assertEqual(stages["P06.arithmetic"]["schedule"], "completed")
            self.assertEqual(report["status"][0]["status"], "incomplete")

    def test_refused_publication_is_a_failure(self):
        _r, stages, _l = self.run_with("P03.merge", lambda made: Launched(made.run_id, "ok", "refused", None, "store: refused"))
        self.assertEqual((stages["P03.merge"]["schedule"], stages["P04.row1"]["schedule"]), ("failed", "not-run"))

    def test_unreadable_output_is_a_failure(self):
        _r, stages, _l = self.run_with("P03.merge", lambda made: Launched(made.run_id, "ok", "accepted", made.output[:-5]))
        self.assertEqual((stages["P03.merge"]["schedule"], stages["P03.merge"]["publication"]), ("failed", "refused"))

    def test_another_producer_is_refused_also_at_a_leaf(self):
        """D77-04: a result nobody routes from is bound to its program as well."""

        for stage in ("P03.merge", "P08.catalogue", "P09.correspond"):
            number = stage[:3].encode()
            for old, new in ((b'"artifact_version":"1.0.0"', b'"artifact_version":"9.9.9"'), (b'"interface_version":"1.0.0"', b'"interface_version":"9.9.9"'), (b'"component":"' + number + b'"', b'"component":"P05"')):
                def other(made, old=old, new=new):
                    self.assertIn(old, made.output)
                    return Launched(made.run_id, "ok", "accepted", made.output.replace(old, new))
                _report, stages, launcher = self.run_with(stage, other)
                self.assertEqual((stages[stage]["schedule"], stages[stage]["publication"]), ("failed", "refused"))
                self.assertIn("another program", stages[stage]["reason"])
        self.assertEqual(stages["P04.row1"]["schedule"], "completed")

    def test_a_result_needs_a_run_of_its_own(self):
        first = []
        def again(made):
            return Launched(first[0], "ok", "accepted", made.output)
        def keep(made):
            first.append(made.run_id)
            return made
        report, _made, _launcher = machine("M", launcher=StandIn({"P02.fit-rows": keep, "P03.merge": again}))
        stages = {r["stage_id"]: r for r in report["stages"]}
        self.assertEqual((stages["P03.merge"]["schedule"], stages["P03.merge"]["reason"]), ("failed", "the result has no run of its own"))

    def test_a_routed_document_of_another_version_is_a_routing_error(self):
        """The edge checks the version again. The result's own check is put aside here."""

        def other(made):
            return Launched(made.run_id, "ok", "accepted", made.output.replace(b'"artifact_version":"1.0.0"', b'"artifact_version":"9.9.9"'))
        with mock.patch.object(Machine, "_unbound", return_value=""):
            report, stages, launcher = self.run_with("P03.merge", other)
        self.assertEqual((stages["P04.row1"]["schedule"], "run_id" in stages["P04.row1"]), ("routing-error", False))
        self.assertNotIn("P04.row1", launcher.calls)
        self.assertEqual(stages["P05.trajectory"]["schedule"], "not-run")
        self.assertIn("version", stages["P04.row1"]["reason"])
        edges = [r for r in report["edges"] if (r["edge_id"], r["to_stage"]) == ("I-03", "P04.row1")]
        self.assertEqual([(r["outcome"], "to_run" in r) for r in edges], [("routing-error", False)])

    def test_a_result_of_another_request_is_refused(self):
        other = pair()[1].stages["Twin", "P03.merge"]
        _r, stages, _l = self.run_with("P03.merge", lambda made: Launched(made.run_id, "ok", "accepted", other.producer.data))
        self.assertEqual((stages["P03.merge"]["schedule"], stages["P03.merge"]["publication"]), ("failed", "refused"))
        self.assertIn("another input document", stages["P03.merge"]["reason"])
        self.assertEqual(stages["P04.row1"]["schedule"], "not-run")

    def test_a_wrong_stored_copy_stops_the_report(self):
        data = documents("M")
        with self.assertRaisesRegex(ConfigurationFault, "the stored result"):
            run_machine(registry(), StandIn(), machine_request(registry(), data), {hashlib.sha256(d).hexdigest(): d for d in data}, reload=lambda stage: b"other")

    def test_an_invented_source_is_refused(self):
        for column, value in (("source_document_sha256", "0" * 64), ("source_table", "Sound"), ("derived_table", "Shared")):
            def other(made, column=column, value=value):
                document = json.loads(made.output)
                document["payload"]["sources"][0][column] = value
                return Launched(made.run_id, "ok", "accepted", json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())
            report, stages, _l = self.run_with("P08.catalogue", other)
            self.assertEqual((stages["P08.catalogue"]["schedule"], report["status"][0]["status"]), ("failed", "incomplete"))
            self.assertIn("reference s1", stages["P08.catalogue"]["reason"])


class Requests(unittest.TestCase):
    """A request that is not its own plan is refused (exit 2)."""

    def setUp(self):
        self.data = documents("M", "Twin")
        self.held = {hashlib.sha256(d).hexdigest(): d for d in self.data}
        self.request = machine_request(registry(), self.data, [PAIR])

    def refused(self, text, request=None, held=None):
        launcher = StandIn()
        with self.assertRaisesRegex(PlanFault, text):
            run_machine(registry(), launcher, request or self.request, self.held if held is None else held)
        self.assertEqual(launcher.calls, [])

    def changed(self, change):
        document = json.loads(self.request)
        change(document["payload"])
        return json.dumps(document, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")

    def test_documents(self):
        self.refused("is not supplied", held={})
        self.refused("is not supplied", held=dict.fromkeys(self.held, b"{}"))

    def test_edge_rule_set(self):
        self.refused("another edge rule set", self.changed(lambda p: p.update(edges="0" * 64)))

    def test_requirements(self):
        self.refused("are not the edges", self.changed(lambda p: p["requirements"].pop()))
        self.refused("are not the edges", self.changed(lambda p: p["requirements"][0].update(mode="optional")))

    def test_plan(self):
        self.refused("is not planned|are not the edges|missing-reference", self.changed(lambda p: p["plan"].pop(3)))
        self.refused("cannot be planned", self.changed(lambda p: p["plan"].append({"type": "StagePlan", "fixture_id": "Twin", "stage_id": "P08.catalogue", "component": "P08", "command": "catalogue"})))
        self.refused("cannot be planned", self.changed(lambda p: p["plan"].append({"type": "StagePlan", "fixture_id": "Ghost", "stage_id": "P02.fit-set", "component": "P02", "command": "fit-set"})))

    def test_pairs(self):
        self.refused("does not name two fixtures", self.changed(lambda p: p["pairs"][0].update(fixture_b="M")))
        with self.assertRaises(PlanFault):
            machine_request(registry(), self.data, [("M", "Nobody")])

    def test_fixture_documents(self):
        for change, text in (
            ({"setting": [dict(every()["M"]["setting"][0], correspond_n=5)]}, "accepts only n"),
            ({"setting": [dict(every()["M"]["setting"][0], fixture_id="x" * 25)]}, "at most 24"),
        ):
            with self.assertRaisesRegex(PlanFault, text):
                machine_request(registry(), [fixture_document(registry(), dict(every()["M"], **change))])
        with self.assertRaises(PlanFault):
            fixture_document(registry(), dict(every()["M"], setting=[]))
        with self.assertRaises(PlanFault):
            machine_request(registry(), [b"{}"])

    def test_malformed_request(self):
        self.refused("MachineRequest", b"{}")
        self.refused("MachineRequest", self.request[:-3])


class Report(unittest.TestCase):
    """P10.V1 to P10.V5 on damaged reports."""

    def test_each_rule_finds_its_damage(self):
        whole, blocked = pair()[0], cached("N4")[0]
        self.assertEqual((verify_report(whole, []), verify_report(blocked, [])), ([], []))
        def damaged(source, change):
            copy = json.loads(json.dumps(source))
            change(copy)
            return verify_report(copy, [])
        def row(copy, schedule):
            return next(r for r in copy["stages"] if r["schedule"] == schedule)
        self.assertEqual(verify_report(whole, ["a problem"]), ["P10.V1"])
        self.assertIn("P10.V1", damaged(whole, lambda c: c["stages"][0].update(execution="timeout")))
        self.assertIn("P10.V2", damaged(whole, lambda c: c["edge_items"][0].update(passed=False)))
        self.assertIn("P10.V2", damaged(whole, lambda c: c["edge_items"].pop()))
        self.assertIn("P10.V2", damaged(whole, lambda c: c["contributions"][0].update(checks_passed=6)))
        fixed = next(k for k, row in enumerate(whole["contributions"]) if row["source"] == "fixture")
        self.assertIn("P10.V2", damaged(whole, lambda c: c["contributions"][fixed].pop("checks_passed")))
        self.assertIn("P10.V3", damaged(blocked, lambda c: row(c, "blocked").update(run_id="a" * 32)))
        self.assertIn("P10.V3", damaged(blocked, lambda c: row(c, "blocked").update(schedule="failed", execution="timeout", run_id="a" * 32)))
        self.assertIn("P10.V4", damaged(whole, lambda c: c["stages"][0].pop("run_id")))
        self.assertIn("P10.V4", damaged(whole, lambda c: c["edges"][0].update(to_run="b" * 32)))
        self.assertIn("P10.V5", damaged(whole, lambda c: c["assumptions"].pop()))
        self.assertIn("P10.V5", damaged(whole, lambda c: c.update(limitations=[])))


if __name__ == "__main__":
    unittest.main()
