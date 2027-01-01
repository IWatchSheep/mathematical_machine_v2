"""D77-04: every cell of every assembled request is checked a second time.

The requests of a stand-in run of M with its twin are changed one place at a
time. ``recheck`` works from the published bytes and the trusted rules; the
expected answers of the first class are written by hand.
"""

import copy
import json
import unittest
from dataclasses import replace
from functools import lru_cache
from unittest import mock

from project10_full_machine import machine as full, routing
from project10_full_machine.edges import Step
from project10_full_machine.machine import CHECKS, Machine
from project10_full_machine.recheck import Mismatch, expected, held, whole
from project10_full_machine.tests.standin import StandIn, machine, registry
from project10_full_machine.tests.test_routing import edge, producer


@lru_cache(None)
def assembled():
    """(stage, program, bundle, shape, [(made, source shape, mode, Expected)], request bytes) of each stage."""

    found, real = {}, full.check_routed
    def seen(made, request, source, target, mode):
        found.setdefault(request, (target, []))[1].append((made, source, mode, routing.wanted(made, source, target, mode)))
        return real(made, request, source, target, mode)
    with mock.patch.object(full, "check_routed", seen):
        _report, made, _launcher = machine("M", "Twin", pairs=(("M", "Twin"),))
    return [
        ((name, stage.row["stage_id"]), registry().program(stage.row["component"], 6), registry().bundles(stage.row["component"], stage.row["command"])[0], *found[stage.request], stage.request)
        for (name, _stage), stage in made.stages.items()
    ]


def changed(value):
    """Another JSON value of the same kind."""

    if type(value) is bool:
        return not value
    if type(value) is int:
        return value + 1
    if type(value) is str:
        return value + "1" if value != "1" else "2"
    if type(value) is list:
        return value + value[:1] if value else ["x"]
    return dict(value, more=1) if type(value) is dict else 0


class ByHand(unittest.TestCase):
    """What the rules give for M, without the router. README §G.6 and §H."""

    def wanted(self, edge_id, consumer, stage, fixture="M", component=None):
        made = machine("M")[1].stages["M", stage].producer
        return expected(edge(edge_id), json.loads(made.data), ("0" * 64, "a" * 32), fixture, registry().shape(component or stage[:3]), registry().shape(consumer), "G")

    def test_i_08_integers(self):
        cells = sorted((r["integer_id"], r["role"], r["value"]) for r in self.wanted("I-08", "P06", "P03.merge").rows.values())
        self.assertEqual(cells, [("a", "row-units", 4), ("b", "row-units", 3), ("cycle", "cycle-count", 12)])

    def test_i_05_curve(self):
        found = self.wanted("I-05", "P05", "P04.row1")
        self.assertEqual(list(found.rows.values()), [{"curve_id": "terminal", "n1": 6}])
        self.assertEqual([(r["origin"], r["source_run"], r["source_document_sha256"], r["role"]) for r in found.refs], [("upstream", "a" * 32, "0" * 64, "terminal_span")])

    def test_i_01_lattice_of_the_asked_mode(self):
        found = self.wanted("I-01", "P03", "P02.fit-rows")
        self.assertEqual((list(found.rows.values()), found.scalars), ([{"lattice_id": "row2.G", "width": "2", "offset": "0"}], {"lattice_a": "row2.G"}))

    def test_a_rule_that_does_not_hold(self):
        source = json.loads(machine("M")[1].stages["M", "P03.merge"].producer.data)
        source["payload"]["m1"] = []
        with self.assertRaises(Mismatch):
            expected(edge("I-03"), source, ("0" * 64, "a" * 32), "M", registry().shape("P03"), registry().shape("P04"), "G")

    def direct(self, edge_id, consumer, stage, change, pipelines=None):
        source = json.loads(machine("M")[1].stages["M", stage].producer.data)
        change(source["payload"])
        rule = edge(edge_id) if pipelines is None else replace(edge(edge_id), pipelines=pipelines)
        return expected(rule, source, ("0" * 64, "a" * 32), "M", registry().shape(stage[:3]), registry().shape(consumer), "G")

    def test_a_status_that_blocks(self):
        for status in ("absent", "invalid-span"):
            with self.assertRaisesRegex(Mismatch, "a status"):
                self.direct("I-05", "P05", "P04.row1", lambda payload, status=status: payload["terminal"][0].update(status=status))

    def test_two_rows_for_one_key(self):
        with self.assertRaisesRegex(Mismatch, "two rows for one key of integers"):
            self.direct("I-08", "P06", "P03.merge", lambda payload: payload["row_units"].append(dict(payload["row_units"][0])))

    def test_a_field_without_a_row_is_empty_and_not_absent(self):
        name, steps, maps = edge("I-04").pipelines[0]
        none = tuple(replace(step, cardinality="zero-or-more") if step.op == "expect" else step for step in steps)
        none = (none[0], Step("filter", table="Row", column="phase", values=("nobody",)), *none[1:])
        self.assertEqual(self.direct("I-04", "P04", "P02.fit-rows", lambda payload: None, ((name, none, maps),)).empty, {maps[0].field})
        self.assertEqual(self.direct("I-04", "P04", "P02.fit-rows", lambda payload: None).empty, set())

    def test_two_sources_for_one_cell(self):
        found = self.wanted("I-05", "P05", "P04.row1")
        name = next(iter(found.rows))[0]
        request = {"schema": "s", "schema_version": "1.0.0", "payload": {"type": "CurveRequest", name: [dict(row, type="Curve") for row in found.rows.values()], "sources": []}}
        bundle, program, shape = edge("I-05").to_bundle, registry().program("P05"), registry().shape("P05")
        self.assertNotIn("two sources for a cell of " + name, whole(request, [found], program, bundle, shape))
        self.assertIn("two sources for a cell of " + name, whole(request, [found, found], program, bundle, shape))

    def test_two_sources_for_one_scalar(self):
        found = self.wanted("I-01", "P03", "P02.fit-rows")
        request = json.loads(machine("M")[1].stages["M", "P03.merge"].request)
        bundle, program, shape = edge("I-01").to_bundle, registry().program("P03"), registry().shape("P03")
        self.assertNotIn("two sources for lattice_a", whole(request, [found], program, bundle, shape))
        self.assertIn("two sources for lattice_a", whole(request, [found, found], program, bundle, shape))

    def test_the_number_of_cells(self):
        """One lattice with a key and two cells, and one scalar."""

        found = self.wanted("I-01", "P03", "P02.fit-rows")
        request = json.loads(machine("M")[1].stages["M", "P03.merge"].request)
        self.assertEqual(held(found, request, edge("I-01"), registry().shape("P03")), (4, []))


class EveryCell(unittest.TestCase):
    def test_the_unchanged_requests_pass(self):
        """Seven checks for each contribution, and the whole request; all cells belong to one of them."""

        stages = assembled()
        self.assertEqual(len(stages), 24)
        for name, program, bundle, shape, parts, request in stages:
            self.assertEqual(whole(json.loads(request), [p[3] for p in parts], program, bundle, shape), [], name)
            for made, source, mode, _right in parts:
                found = routing.check_routed(made, request, source, shape, mode)
                self.assertEqual((set(found), all(good for good, _detail in found.values())), (set(CHECKS), True), (name, made.contribution_id))

    def test_each_cell_changed_alone(self):
        """A changed value, a lost cell, an added cell: the whole check names each one, and X.V3 every routed one."""

        tried = {"cell": 0, "scalar": 0}
        for name, program, bundle, shape, parts, request in assembled():
            right, document = [p[3] for p in parts], json.loads(request)
            for field_name, rows in document["payload"].items():
                if field_name in ("type", "sources"):
                    continue
                places = [(k, column) for k, row in enumerate(rows) for column in row] if type(rows) is list and rows and type(rows[0]) is dict else [(None, None)]
                for k, column in places:
                    for lose in (False, True):
                        wrong = copy.deepcopy(document)
                        at, key = (wrong["payload"], field_name) if k is None else (wrong["payload"][field_name][k], column)
                        if lose:
                            del at[key]
                        else:
                            at[key] = changed(at[key])
                        self.assertTrue(whole(wrong, right, program, bundle, shape), (name, field_name, k, column, lose))
                        if column != "type" and (k is not None or field_name in {s for part in right for s in part.scalars}):
                            self.assertTrue(any(held(part, wrong, p[0].edge, shape)[1] for part, p in zip(right, parts)), (name, field_name, k, column, lose))
                        tried["scalar" if k is None else "cell"] += 1
                    if k is not None:
                        wrong = copy.deepcopy(document)
                        wrong["payload"][field_name][k]["unknown"] = 1
                        self.assertTrue(whole(wrong, right, program, bundle, shape))
        self.assertGreater(tried["cell"], 1000)
        self.assertGreater(tried["scalar"], 5)

    def test_rows_and_fields(self):
        for name, program, bundle, shape, parts, request in assembled():
            right, document = [p[3] for p in parts], json.loads(request)
            for field_name, rows in list(document["payload"].items()):
                if type(rows) is not list or not rows or type(rows[0]) is not dict:
                    continue
                for change in (lambda r: r.pop(), lambda r: r.append(dict(r[0])), lambda r: r.clear()):
                    wrong = copy.deepcopy(document)
                    change(wrong["payload"][field_name])
                    self.assertTrue(whole(wrong, right, program, bundle, shape), (name, field_name))
            for wrong in (
                dict(document, schema="other.io"), dict(document, schema_version="9.0.0"), dict(document, payload=dict(document["payload"], type="Other")),
                dict(document, payload=dict(document["payload"], extra=[])),
            ):
                self.assertTrue(whole(wrong, right, program, bundle, shape), name)

    def test_each_part_of_each_reference(self):
        """Document, run, table, role, origin, and both typed keys."""

        for name, program, bundle, shape, parts, request in assembled():
            right, document = [p[3] for p in parts], json.loads(request)
            for k, ref in enumerate(document["payload"].get("sources", ())):
                for column in ref:
                    if column == "ref_id":
                        continue
                    for lose in (False, True):
                        wrong = copy.deepcopy(document)
                        at = wrong["payload"]["sources"][k]
                        if lose:
                            del at[column]
                        elif column in ("derived_key", "source_key"):
                            slot = next(s for s in ("text", "int", "rat") if s in at[column][0])
                            at[column][0][slot] = changed(at[column][0][slot])
                        else:
                            at[column] = changed(at[column])
                        self.assertTrue(whole(wrong, right, program, bundle, shape), (name, k, column))
            if len(document["payload"].get("sources", ())) > 1:
                wrong = copy.deepcopy(document)
                wrong["payload"]["sources"][0]["ref_id"] = wrong["payload"]["sources"][-1]["ref_id"]
                self.assertTrue(whole(wrong, right, program, bundle, shape))

    def test_two_sources_for_one_cell(self):
        name, program, bundle, shape, parts, request = next(s for s in assembled() if s[0] == ("M", "P04.row1"))
        right = [p[3] for p in parts]
        self.assertTrue(whole(json.loads(request), right + right[:1], program, bundle, shape))
        self.assertTrue(whole(json.loads(request), right[1:], program, bundle, shape))


class ReviewersProbe(unittest.TestCase):
    """The three changes of ChatGPT's probe, through the coordinator."""

    def run_changed(self, stage, change):
        real = full.assemble
        def assemble(ready, program, container, shape, bundle, name):
            data = real(ready, program, container, shape, bundle, name)
            if (program.component, bundle) != stage:
                return data
            found = json.loads(data)
            change(found["payload"])
            return json.dumps(found, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
        with mock.patch.object(full, "assemble", assemble):
            report, _made, launcher = machine("M", launcher=StandIn())
        return report, {r["stage_id"]: r for r in report["stages"]}, launcher

    def test_literal_role_and_joined_phase(self):
        def role(payload):
            next(r for r in payload["integers"] if r["integer_id"] == "a")["role"] = "other"
        def phase(payload):
            payload["group_spans"][0]["phase"] = "B"
        def value(payload):
            next(r for r in payload["integers"] if r["integer_id"] == "cycle")["value"] = 9
        for stage, name, change, edge_id in ((("P06", "ArithmeticRequest"), "P06.arithmetic", role, "I-08"), (("P07", "JourneyRequest"), "P07.journey", phase, "I-06"), (("P06", "ArithmeticRequest"), "P06.arithmetic", value, "I-08")):
            report, stages, launcher = self.run_changed(stage, change)
            self.assertEqual(stages[name]["schedule"], "routing-error")
            self.assertNotIn(name, launcher.calls)
            self.assertEqual([r["check"] for r in report["edge_items"] if (r["to_stage"], r["edge_id"]) == (name, edge_id) and not r["passed"]], ["X.V3"])

    def test_an_added_row_that_belongs_to_nobody(self):
        """No contribution has lost anything, so only the check of the whole request can see it."""

        def more(payload):
            payload["integers"].append({"type": "Integer", "integer_id": "zz", "value": 5, "role": "other"})
        report, stages, launcher = self.run_changed(("P06", "ArithmeticRequest"), more)
        self.assertEqual(stages["P06.arithmetic"]["schedule"], "routing-error")
        self.assertIn("request: the field integers", stages["P06.arithmetic"]["reason"])
        self.assertNotIn("P06.arithmetic", launcher.calls)


class Results(unittest.TestCase):
    """A result may name only the sources of its own request, with complete typed keys."""

    def refused(self, stage, change):
        def other(made):
            found = json.loads(made.output)
            change(found["payload"]["sources"])
            return full.Launched(made.run_id, "ok", "accepted", json.dumps(found, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8"))
        report, _made, _launcher = machine("M", launcher=StandIn({stage: other}))
        row = {r["stage_id"]: r for r in report["stages"]}[stage]
        self.assertEqual(row["schedule"], "failed")
        return row["reason"]

    def test_a_forged_partial_key(self):
        """The old check looked for one matching row, so a part of a key could be enough."""

        made = json.loads(machine("M")[1].stages["M", "P04.row1"].producer.data)["payload"]["sources"]
        at = next(k for k, ref in enumerate(made) if len(ref["source_key"]) > 1)
        self.assertIn("does not name one row", self.refused("P04.row1", lambda refs: refs[at]["source_key"].pop()))
        self.assertIn("about no row", self.refused("P04.row1", lambda refs: next(r for r in refs if len(r["derived_key"]) > 1)["derived_key"].pop()))
        def slot(refs):
            part = next(p for r in refs for p in r["source_key"] if "int" in p)
            part["text"] = str(part.pop("int"))
        self.assertIn("does not name one row", self.refused("P04.row1", slot))

    def test_a_source_that_the_request_did_not_have(self):
        """A row that exists in a known document, but was not routed to this stage."""

        known = machine("M")[1]
        foreign = json.loads(known.stages["M", "P02.fit-rows"].request)["payload"]["sources"][0]
        name = {k: foreign[k] for k in ("origin", "source_document_sha256", "source_table", "source_key")}
        def change(refs):
            refs[0].pop("source_run", None)
            refs[0].update(name)
        self.assertIn("did not have", self.refused("P05.trajectory", change))

    def test_a_complete_key_that_names_no_row(self):
        made = machine("M")[1]
        stage = made.stages["M", "P04.row1"]
        shape, document = registry().shape("P04"), json.loads(stage.producer.data)
        self.assertEqual(full.source_problems(document, shape, made.known), [])
        ref = document["payload"]["sources"][0]
        for part in ref["derived_key"]:
            part.update({slot: 999 if slot == "int" else "nobody" for slot in part if slot != "column"})
        self.assertEqual(full.source_problems(document, shape, made.known), ["reference %s is about no row" % ref["ref_id"]])

    def test_typed_keys(self):
        shape = registry().shape("P04")
        right = [{"column": "row_id", "text": "row2"}, {"column": "group_index", "int": 0}]
        table = next(name for name, keys in shape.keys.items() if keys == ("row_id", "group_index"))
        self.assertFalse(routing.key_problem(shape, table, right))
        for name, key in (("Nobody", right), (table, right[:1]), (table, right[::-1]), (table, [right[0], {"column": "group_index", "text": "0"}]), (table, [])):
            self.assertTrue(routing.key_problem(shape, name, key), (name, key))

    def test_a_route_that_the_rules_do_not_give(self):
        """The router's own answer is put beside bytes for which the rules give none."""

        made = machine("M")[1]
        stage = made.stages["M", "P05.trajectory"]
        source = json.loads(made.stages["M", "P04.row1"].producer.data)
        for change, reason in (({"status": "absent"}, "a status that does not allow the route"), (None, "")):
            wrong = copy.deepcopy(source)
            if change:
                wrong["payload"]["terminal"][0].update(change)
            data = json.dumps(wrong).encode("utf-8")
            route = routing.evaluate(edge("I-05"), made.stages["M", "P04.row1"].producer, registry().shape("P04"), registry().shape("P05"), "G", "I-05")
            route.producer = replace(route.producer, data=data)
            if change is None:
                with mock.patch.object(routing, "expected", side_effect=KeyError()):
                    found = routing.check_routed(route, stage.request, registry().shape("P04"), registry().shape("P05"), "G")
                reason = "KeyError"
            else:
                found = routing.check_routed(route, stage.request, registry().shape("P04"), registry().shape("P05"), "G")
            self.assertEqual(found["X.V3"], (False, "the rules do not give this route: " + reason))
            self.assertFalse(found["X.V1"][0])

    def test_the_asked_fit_mode_goes_first(self):
        producer, source, target = machine("M")[1].stages["M", "P02.fit-rows"].producer, registry().shape("P02"), registry().shape("P03")
        made = routing.evaluate(edge("I-01"), producer, source, target, "S", "I-01")
        self.assertEqual([routing.wanted(made, source, target, mode).scalars["lattice_a"] for mode in ("G", "S", None)], ["row2.G", "row2.S", "row2.S"])

    def test_known_documents_start_with_the_fixtures(self):
        made = Machine(registry(), None, machine("M")[1].fixtures)
        self.assertEqual([run for run, _document, _shape in made.known.values()], [None])


if __name__ == "__main__":
    unittest.main()
