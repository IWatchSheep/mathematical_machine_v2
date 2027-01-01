"""Routing, assembly, and the checks X.V1 to X.V4. README §G.1.4, §G.4.4.4."""

import json
import unittest
from dataclasses import replace

from project10_full_machine.edges import Map, Item
from project10_full_machine.routing import CHECKS, RoutingFault, assemble, check_lineage, check_routed, evaluate, unit_check, version_check
from project10_full_machine.tests.standin import cached, registry


def edge(name, consumer=None):
    return next(e for e in registry().edges if e.edge_id == name and consumer in (None, e.consumer + "." + e.to_bundle))


def producer(stage, fixture="M"):
    return cached("M", "Twin", pairs=(("M", "Twin"),))[1].stages[fixture, stage].producer


def routed(name, stage, **change):
    made = replace(edge(name), **change) if change else edge(name)
    return evaluate(made, producer(stage), registry().shape(made.producer), registry().shape(made.consumer), "G", name)


def joined(text, old, new):
    data = text.replace(old, new, 1)
    if data == text:
        raise AssertionError("nothing replaced: %r" % old)
    return data


class Evaluate(unittest.TestCase):
    def test_i_01_selects_by_phase_and_fit_mode(self):
        for mode, width in (("G", "2"), ("S", "1/2")):
            made = evaluate(edge("I-01"), producer("P02.fit-rows"), registry().shape("P02"), registry().shape("P03"), mode, "I-01")
            self.assertEqual((made.outcome, made.scalars["lattice_a"], str(made.rows[0].cells["width"])), ("routed", "row2." + mode, width))

    def test_missing_fit_mode_is_a_routing_error_not_a_no(self):
        made = evaluate(edge("I-01"), producer("P02.fit-rows"), registry().shape("P02"), registry().shape("P03"), "X", "I-01")
        self.assertEqual(made.outcome, "routing-error")
        self.assertIn("expected exactly-one, found 0", made.reason)

    def test_cardinality_and_collision(self):
        name, steps, maps = edge("I-04").pipelines[0]
        wrong = tuple(replace(step, cardinality="zero-or-one") if step.op == "expect" else step for step in steps)
        self.assertIn("found 2", routed("I-04", "P02.fit-rows", pipelines=((name, wrong, maps),)).reason)
        one = Map("rows", "Row", "built", "row", (Item("row_id", literal="same"), Item("phase", "Row", "phase")))
        made = routed("I-04", "P02.fit-rows", pipelines=((name, steps, (one,)),))
        self.assertEqual((made.outcome, made.reason), ("routing-error", "map-collision in rows"))

    def test_status_blocks_and_an_unknown_status_is_a_defect(self):
        source = cached("N4")[1].stages["N4", "P04.row1"].producer
        made = evaluate(edge("I-05"), source, registry().shape("P04"), registry().shape("P05"), "G", "I-05")
        self.assertEqual((made.outcome, made.reason, made.rows), ("blocked", "TerminalSpan.status is off-grid", []))
        name, steps, maps = edge("I-05").pipelines[0]
        wrong = tuple(replace(step, blocked=("absent",)) if step.op == "status" else step for step in steps)
        made = evaluate(replace(edge("I-05"), pipelines=((name, wrong, maps),)), source, registry().shape("P04"), registry().shape("P05"), "G", "I-05")
        self.assertEqual(made.outcome, "routing-error")

    def test_a_defect_in_one_pipeline_wins_over_a_block_in_another(self):
        source = cached("N4")[1].stages["N4", "P04.row1"].producer
        good = edge("I-05").pipelines[0]
        name, steps, maps = good
        broken = (name + "2", (steps[0], replace(steps[1], cardinality="exactly-one"), replace(steps[2], values=(), blocked=())), maps)
        made = evaluate(replace(edge("I-05"), pipelines=(good, broken)), source, registry().shape("P04"), registry().shape("P05"), "G", "I-05")
        self.assertEqual(made.outcome, "routing-error")


class Assemble(unittest.TestCase):
    def build(self, *made):
        return assemble(list(made), registry().program("P03"), registry().container("P03"), registry().shape("P03"), "MergeRequest", "P03.merge")

    def test_two_edges_fill_one_request(self):
        data = json.loads(self.build(routed("I-01", "P02.fit-rows"), routed("I-02", "P02.fit-rows")))
        self.assertEqual([row["lattice_id"] for row in data["payload"]["lattices"]], ["row2.G", "row3.G"])
        self.assertEqual({row["role"] for row in data["payload"]["sources"]}, {"lattice_a", "lattice_b"})

    def test_conflicts_are_never_an_overwrite(self):
        one = routed("I-01", "P02.fit-rows")
        with self.assertRaisesRegex(RoutingFault, "contribution-conflict"):
            self.build(one, one, routed("I-02", "P02.fit-rows"))
        rows_only = routed("I-02", "P02.fit-rows")
        rows_only.rows = one.rows + rows_only.rows
        with self.assertRaisesRegex(RoutingFault, "contribution-conflict: two sources for a cell"):
            self.build(one, rows_only)

    def test_a_missing_contribution_is_a_routing_error(self):
        with self.assertRaises(RoutingFault):
            self.build(routed("I-01", "P02.fit-rows"))


class Checks(unittest.TestCase):
    """One copied request is damaged at a time. The checks read raw JSON."""

    def setUp(self):
        self.stage = cached("M", "Twin", pairs=(("M", "Twin"),))[1].stages["M", "P04.row1"]
        self.request = self.stage.request.decode("utf-8")

    def result(self, name, source, text, **change):
        made = routed(name, source)
        for key, value in change.items():
            setattr(made, key, value)
        return check_routed(made, text.encode("utf-8"), registry().shape(made.edge.producer), registry().shape("P04"))

    def failed(self, name, source, text):
        found = self.result(name, source, text)
        self.assertEqual(set(found), set(CHECKS))
        return {check for check in CHECKS if not found[check][0]}

    def test_the_real_request_passes(self):
        self.assertEqual(self.failed("I-03", "P03.merge", self.request), set())
        self.assertEqual(self.failed("I-04", "P02.fit-rows", self.request), set())

    def test_x_v1_wrong_run_document_or_number_of_references(self):
        run = self.stage_run("P03.merge")
        self.assertEqual(self.failed("I-03", "P03.merge", joined(self.request, run, "a" * 32)), {"X.V1"})
        sha = producer("P03.merge").sha256
        self.assertIn("X.V1", self.failed("I-03", "P03.merge", joined(self.request, sha, "0" * 64)))
        document = json.loads(self.request)
        document["payload"]["sources"] = [r for r in document["payload"]["sources"] if r["role"] != "group"]
        self.assertEqual(self.failed("I-04", "P02.fit-rows", json.dumps(document)), {"X.V1"})

    def stage_run(self, stage):
        return producer(stage).run_id

    def test_x_v1_changed_producer_bytes(self):
        from copy import copy
        other = copy(producer("P03.merge"))
        other.data = other.data.replace(b'"width":"1/2"', b'"width":"1/3"')
        found = self.result("I-03", "P03.merge", self.request, producer=other)
        self.assertFalse(found["X.V1"][0])
        self.assertFalse(found["X.V3"][0])

    def test_x_v2_key_names_no_row(self):
        document = json.loads(self.request)
        ref = next(r for r in document["payload"]["sources"] if r["role"] == "group")
        next(p for p in ref["source_key"] if p["column"] == "group_index")["int"] = 99
        self.assertLessEqual({"X.V2", "X.V3"}, self.failed("I-04", "P02.fit-rows", json.dumps(document)))

    def test_x_v3_changed_value_or_wrong_row(self):
        for field, column in (("lattice", "width"), ("lattice", "offset")):
            document = json.loads(self.request)
            document["payload"][field][0][column] = "7/5"
            self.assertEqual(self.failed("I-03", "P03.merge", json.dumps(document)), {"X.V3"})
        document = json.loads(self.request)
        document["payload"]["groups"][1]["span_end"] = "5"
        self.assertEqual(self.failed("I-04", "P02.fit-rows", json.dumps(document)), {"X.V3"})
        document = json.loads(self.request)
        ref = next(r for r in document["payload"]["sources"] if r["role"] == "group")
        next(p for p in ref["source_key"] if p["column"] == "group_index")["int"] = 1
        self.assertEqual(self.failed("I-04", "P02.fit-rows", json.dumps(document)), {"X.V3"})

    def test_x_v4_wrong_kind_of_key(self):
        document = json.loads(self.request)
        ref = next(r for r in document["payload"]["sources"] if r["role"] == "group")
        part = next(p for p in ref["source_key"] if p["column"] == "group_index")
        part["text"] = str(part.pop("int"))
        self.assertIn("X.V4", self.failed("I-04", "P02.fit-rows", json.dumps(document)))

    def test_version(self):
        from copy import copy
        for old, new in ((b'"artifact_version":"1.0.0"', b'"artifact_version":"9.9.9"'), (b'"component":"P03"', b'"component":"P04"'), (b'"schema_version":"1.0.0"', b'"schema_version":"1.0.1"')):
            other = copy(producer("P03.merge"))
            self.assertIn(old, other.data)
            other.data = other.data.replace(old, new, 1)
            self.assertFalse(version_check(other)[0])
        self.assertTrue(version_check(producer("P03.merge"))[0])

    def test_units(self):
        for made in registry().edges:
            self.assertTrue(unit_check(made, registry().shape(made.producer, 6), registry().shape(made.consumer, 6))[0])
        name, steps, maps = edge("I-05").pipelines[0]
        items = tuple(replace(i, unit=False) if i.to == "n1" else i for i in maps[0].items)
        wrong = replace(edge("I-05"), pipelines=((name, steps, (replace(maps[0], items=items),)),))
        self.assertFalse(unit_check(wrong, registry().shape("P04"), registry().shape("P05"))[0])

    def test_unknown_assumption(self):
        made = routed("I-03", "P03.merge", assumptions=("A9",))
        found = check_routed(made, self.request.encode(), registry().shape("P03"), registry().shape("P04"))
        self.assertFalse(found["assumptions"][0])


class Lineage(unittest.TestCase):
    """§G.6 preconditions: the same run, the same curve."""

    def test_rows_of_another_fixture_run_are_refused(self):
        line = next(l for l in registry().lineages if (l.edge_id, l.role) == ("I-03", "lattice_a"))
        one, fit = routed("I-03", "P03.merge"), routed("I-04", "P02.fit-rows")
        self.assertIsNone(check_lineage(line, one, [one, fit]))
        other = evaluate(edge("I-04"), producer("P02.fit-rows", "Twin"), registry().shape("P02"), registry().shape("P04"), "G", "I-04")
        other.producer = replace(other.producer, fixture_id="M")
        self.assertIn("does not come from the same", check_lineage(line, one, [one, other]))


if __name__ == "__main__":
    unittest.main()
