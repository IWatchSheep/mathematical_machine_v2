"""PROJECT-08 tests, named by the IDs of README §F.5, §G.5.8, §G.7, §G.8."""

import unittest
from itertools import combinations

from machine_component.testing import problems, rows, run, sweep, undeclared, undetected
from master_example import m
from project05_trajectories import trajectory
from project08_outcomes_logic import implication, outcome, polygon_class, shared
from project08_outcomes_logic.component import COMPONENT


def request(parts=(2, 2, 2), shape="affine", valence="success", reference=2, status="main-journey", episode="produced"):
    n = sum(parts)
    journey = {"journey_id": "journey", "status": status, "last_index": 8 if status == "not-first-arrival" else 6, "episode_status": episode}
    if status != "not-arrived":
        journey["first_arrival_index"] = 6
    fields = {"journey": [journey], "valuation": [{"episode_ref": "episode", "valence": valence, "reference_c": reference}]}
    if episode == "produced":
        fields["episode"] = [{"episode_id": "episode", "journey_id": "journey", "n2": 8, "n3": 12, "n1": n, "skeleton_chain_id": "skeleton"}]
        fields["curve"] = [{"curve_id": "terminal", "n1": n, "composition": list(parts)}]
        fields["shape"] = [{"curve_id": "terminal", "representation": "polygon", "class": shape}]
    return fields


def catalogue(items=m.CATALOGUE, rules=m.IMPLICATIONS, complements=m.COMPLEMENTS):
    return {
        "items": [{"item_id": i, "attribute": a} for i, have in items.items() for a in have],
        "complements": [{"attribute": a, "complement": b} for a, b in complements],
        "implications": [{"implication_id": i, "premise": p, "conclusion": c} for i, p, c in rules],
    }


def answer(case, **change):
    out = run(COMPONENT, "outcome", request(**change))
    case.assertEqual(out.status, "success", out.message)
    return rows(out, "outcome")[0]


class Outcomes(unittest.TestCase):
    def test_m_g1(self):
        self.assertEqual(answer(self), {"evaluation": "evaluated", "outcome": "success", "shape": "affine", "training_match": True})

    def test_m_g2_all_four_combinations(self):
        for parts, shape in (((2, 2, 2), "affine"), ((3, 2, 1), "convex")):
            for valence in ("success", "disappointment"):
                row = answer(self, parts=parts, shape=shape, valence=valence, reference=None)
                self.assertEqual((row["outcome"], row["shape"]), (valence, shape))
                self.assertNotIn("training_match", row)

    def test_m_g3_n_11_incomplete(self):
        row = answer(self, status="not-arrived", episode="not-arrived", valence=None, reference=None)
        self.assertEqual(row, {"evaluation": "evaluated", "outcome": "incomplete"})

    def test_m_g4_n_9_affine_without_training_match(self):
        for parts in ((1,) * 6, (3, 3, 3)):
            row = answer(self, parts=parts)
            self.assertEqual((row["shape"], row["training_match"]), ("affine", False))

    def test_n_6_not_evaluated(self):
        row = answer(self, status="not-first-arrival", episode="journey-not-main", valence=None, reference=None)
        self.assertEqual((row["evaluation"], "outcome" in row), ("not-evaluated", False))
        self.assertIn("reason", row)

    def test_completed_without_terminal_still_has_its_supplied_outcome(self):
        row = answer(self, episode="terminal-not-valid", reference=None)
        self.assertEqual(row, {"evaluation": "evaluated", "outcome": "success"})

    def refused(self, text, fields, command="outcome"):
        out = run(COMPONENT, command, fields)
        self.assertEqual(out.status, "input-refusal")
        self.assertIn(text, problems(out)[0][1])

    def test_n_10_valence_is_supplied_never_inferred(self):
        self.refused("never inferred", request(valence=None))
        self.refused("only for a completed", request(status="not-arrived", episode="not-arrived", reference=None))
        self.refused("only for a completed", request(status="not-first-arrival", episode="journey-not-main", reference=None))

    def test_e_malformed(self):
        self.refused("needs the terminal curve", request(episode="terminal-not-valid"))
        self.refused("contradicts the composition", request(shape="convex"))
        self.refused("contradict each other", request(episode="not-arrived", reference=None))
        fields = request()
        fields["curve"][0]["n1"] = 5
        self.refused("not a composition", fields)
        fields = request()
        fields["shape"][0]["representation"] = "staircase"
        self.refused("polygon class", fields)
        fields = request()
        del fields["episode"]
        self.refused("present exactly when", fields)
        self.refused("exactly one of", catalogue({"E1": ("completed", "incomplete", "success", "affine")}), "catalogue")


    def test_lineage_of_the_outcome(self):
        import json
        def tables(**change):
            out = run(COMPONENT, "outcome", request(**change))
            return sorted(row["source_table"] for row in json.loads(out.result)["payload"]["sources"] if row["derived_table"] == "Outcome")
        self.assertEqual(tables(), ["Curve", "Episode", "Journey", "Shape", "Valuation"])
        self.assertEqual(tables(status="not-arrived", episode="not-arrived", valence=None, reference=None), ["Journey", "Valuation"])

    def test_an_episode_needs_its_own_curve(self):
        for missing in (("curve", "shape"), ("shape",)):
            fields = request()
            for name in missing:
                del fields[name]
            out = run(COMPONENT, "outcome", fields)
            self.assertEqual(out.status, "input-refusal")
            self.assertIn("needs its terminal curve and shape", problems(out)[0][1])
        fields = request()
        fields["curve"][0]["composition"] = [1, 2, 2]
        self.refused("not a composition", fields)
        fields = request()
        fields["episode"][0]["n1"] = 5
        self.refused("not a composition", fields)

class Supplied(unittest.TestCase):
    """D77-02: statuses, class, identifiers, and sources agree before an outcome is given."""

    def refused(self, text, location, fields):
        out = run(COMPONENT, "outcome", fields)
        self.assertEqual((out.status, problems(out)[0][0]), ("input-refusal", location), out.message)
        self.assertIn(text, problems(out)[0][1])

    def test_the_status_matrix(self):
        """§G.5.7 B and D: five of the fifteen pairs exist."""

        right = {("main-journey", "produced"), ("main-journey", "terminal-not-valid"), ("main-journey", "no-terminal-supplied"), ("not-first-arrival", "journey-not-main"), ("not-arrived", "not-arrived")}
        for status in ("main-journey", "not-first-arrival", "not-arrived"):
            for episode in ("produced", "journey-not-main", "not-arrived", "terminal-not-valid", "no-terminal-supplied"):
                fields = request(status=status, episode=episode, valence="success" if status == "main-journey" else None, reference=None)
                if (status, episode) in right:
                    self.assertEqual(run(COMPONENT, "outcome", fields).status, "success")
                else:
                    self.refused("contradict each other", "/payload/journey", fields)

    def test_arrival_indices(self):
        none = dict(valence=None, reference=None)
        for change, cells in (
            ({}, {"first_arrival_index": 5}), ({}, {"last_index": 7}), ({}, {"first_arrival_index": 7}),
            (dict(status="not-first-arrival", episode="journey-not-main", **none), {"last_index": 6}),
        ):
            fields = request(**change)
            fields["journey"][0].update(cells)
            self.refused("arrival indices contradict", "/payload/journey", fields)
        fields = request()
        fields["journey"][0].update(first_arrival_index=1, last_index=1)
        self.refused("one step in each phase", "/payload/journey", fields)
        fields["journey"][0].update(first_arrival_index=2, last_index=2)
        self.assertEqual(run(COMPONENT, "outcome", fields).status, "success")

    def test_every_class_of_every_composition_to_eight(self):
        """The classes of PROJECT-05 are only compared here; PROJECT-08 does not import it."""

        names = ("affine", "convex", "concave", "mixed")
        for n in range(1, 9):
            for mask in range(2 ** (n - 1)):
                stops = [0] + [k for k in range(1, n) if mask >> (k - 1) & 1] + [n]
                parts = tuple(b - a for a, b in zip(stops, stops[1:]))
                self.assertEqual(polygon_class(parts), trajectory(parts).shapes["polygon"], parts)
        for parts, shape in (((2, 2, 2), "affine"), ((3, 2, 1), "convex"), ((1, 2, 3), "concave"), ((2, 1, 3), "mixed"), ((6,), "affine"), ((2, 2, 1, 1), "convex"), ((1, 1, 2, 2), "concave"), ((1, 2, 1), "mixed")):
            for name in names:
                fields = request(parts=parts, shape=name, reference=None)
                if name == shape:
                    self.assertEqual(rows(run(COMPONENT, "outcome", fields), "outcome")[0]["shape"], shape)
                    self.assertIs(COMPONENT.checks["P08.V5"](Given(fields), {}), True)
                else:
                    self.refused("contradicts the composition", "/payload/shape", fields)
                    self.assertIs(COMPONENT.checks["P08.V5"](Given(fields), {}), False)

    def test_the_valuation_names_the_episode(self):
        fields = request()
        fields["valuation"][0]["episode_ref"] = "unrelated"
        self.refused("another episode", "/payload/valuation/unrelated", fields)
        fields = request()
        fields["episode"][0]["episode_id"] = fields["valuation"][0]["episode_ref"] = "other"
        self.assertEqual(run(COMPONENT, "outcome", fields).status, "success")
        none = dict(status="not-arrived", episode="not-arrived", valence=None, reference=None)
        fields = request(**none)
        fields["valuation"][0]["episode_ref"] = "other"
        self.refused("another episode", "/payload/valuation/other", fields)

    def test_a_curve_without_an_episode_is_checked_and_not_used(self):
        """§G.5.8: the curve is optional without an episode. E5 and N-6 of the full machine supply one."""

        def fields(**more):
            return dict(request(status="not-arrived", episode="not-arrived", valence=None, reference=None), **more)
        whole = {name: request()[name] for name in ("curve", "shape")}
        self.assertEqual(rows(run(COMPONENT, "outcome", fields(**whole)), "outcome"), [{"evaluation": "evaluated", "outcome": "incomplete"}])
        self.refused("never alone", "/payload/curve", fields(curve=whole["curve"]))
        wrong = [dict(whole["shape"][0], **{"class": "convex"})]
        self.refused("contradicts the composition", "/payload/shape", fields(curve=whole["curve"], shape=wrong))
        bad = [dict(whole["curve"][0], n1=7)]
        self.refused("not a composition", "/payload/curve/terminal", fields(curve=bad, shape=whole["shape"]))
        fields = request()
        fields["episode"][0]["journey_id"] = "other"
        self.assertEqual(run(COMPONENT, "outcome", fields).status, "input-refusal")

    def test_sources_of_two_documents_with_one_count(self):
        """P08.V5: a second curve with the same n1 and the same composition is another curve."""

        def source(k, table, column, name, role, sha, run_id="a" * 32, **more):
            key = [{"column": column, "text": name}] + [{"column": "representation", "text": "polygon"}] * (table == "Shape")
            return dict({"ref_id": "s%d" % k, "derived_table": table, "derived_key": key, "role": role, "origin": "upstream", "source_document_sha256": sha * 64,
                         "source_run": run_id, "source_table": table, "source_key": key}, **more)
        def fields(**wrong):
            refs = {"journey": source(1, "Journey", "journey_id", "journey", "journey", "7"), "episode": source(2, "Episode", "episode_id", "episode", "episode", "7"),
                    "curve": source(3, "Curve", "curve_id", "terminal", "terminal_curve", "5"), "shape": source(4, "Shape", "curve_id", "terminal", "terminal_shape", "5")}
            for name, change in wrong.items():
                refs[name].update(change)
            return dict(request(), sources=list(refs.values()))
        self.assertEqual(run(COMPONENT, "outcome", fields()).status, "success")
        for change, text in (
            ({"shape": {"source_document_sha256": "6" * 64}}, "one document"), ({"curve": {"source_run": "b" * 32}}, "one document"), ({"journey": {"source_document_sha256": "6" * 64}}, "one document"),
            ({"curve": {"role": "curve"}}, "another table or role"), ({"shape": {"source_table": "Curve"}}, "another table or role"),
            ({"curve": {"source_key": [{"column": "curve_id", "text": "second"}]}}, "two curves"),
        ):
            self.refused(text, "/payload/sources", fields(**change))
        partly = fields()
        del partly["sources"][2]
        self.refused("one document", "/payload/sources", partly)

    def test_sweep_one_cell_at_a_time(self):
        """What may change alone: n2, n3, and the chain name, which this request cannot compare, and the valuation itself."""

        free = {"episode.n2", "episode.n3", "episode.skeleton_chain_id", "valuation.valence"}
        self.assertEqual(sweep(COMPONENT, "outcome", request()), (free | {"valuation.reference_c"}, []))
        self.assertEqual(sweep(COMPONENT, "outcome", request(parts=(3, 2, 1), shape="convex", reference=None)), (free, []))
        none = request(status="not-arrived", episode="not-arrived", valence=None, reference=None)
        self.assertEqual(sweep(COMPONENT, "outcome", none), ({"journey.journey_id", "journey.last_index"}, []))


class Given:
    """A request made of plain rows, for the checks alone."""

    def __init__(self, tables):
        self.tables = tables

    def rows(self, name):
        return self.tables.get(name, [])


class Limits(unittest.TestCase):
    def test_unknown_status(self):
        with self.assertRaisesRegex(ValueError, "unknown journey status"):
            outcome("arrived", None, None, None)


class Catalogues(unittest.TestCase):
    def test_m_g5(self):
        out = run(COMPONENT, "catalogue", catalogue())
        self.assertEqual(rows(out, "shared"), [{"attribute": "completed"}])
        found = {r["implication_id"]: (r["valid"], r["vacuous"], r.get("counterexample")) for r in rows(out, "implications")}
        self.assertEqual(found, {
            "success-affine": (False, False, "E2"), "affine-success": (False, False, "E3"), "incomplete-success": (True, True, None),
        })

    def test_05_prop_11_2_and_fact_11_3(self):
        """Larger catalogues allow fewer implications; Armstrong's rules hold."""

        attributes = "abc"
        sets = [frozenset(s) for k in range(4) for s in combinations(attributes, k)]
        for chosen in combinations(sets, 3):
            items = {"i%d" % k: have for k, have in enumerate(chosen)}
            smaller = {k: items[k] for k in ("i0", "i1")}
            self.assertEqual(set(shared(items)), set(chosen[0] & chosen[1] & chosen[2]))
            for x in sets:
                for y in sets:
                    holds = implication(items, x, y)
                    self.assertEqual(holds.valid, all(y <= have for have in chosen if x <= have))
                    self.assertEqual(holds.vacuous, not any(x <= have for have in chosen))
                    if holds.valid:
                        self.assertTrue(implication(smaller, x, y).valid)
                        self.assertTrue(all(implication(items, x | z, y | z).valid for z in sets))
                    if y <= x:
                        self.assertTrue(holds.valid)
                    for z in sets:
                        if holds.valid and implication(items, y, z).valid:
                            self.assertTrue(implication(items, x, z).valid)

    def test_sets_with_an_empty_side(self):
        out = run(COMPONENT, "catalogue", catalogue(rules=[("all", [], ["completed"]), ("none", ["success"], [])]))
        self.assertEqual([r["valid"] for r in rows(out, "implications")], [True, True])


class Verification(unittest.TestCase):
    def test_each_check_refuses_damage(self):
        def put(field, index, **cells):
            return lambda fields: fields[field][index].update(cells)
        self.assertEqual(undetected(COMPONENT, "outcome", request(), [
            ("P08.V1", put("outcome", 0, outcome="disappointment")), ("P08.V1", put("outcome", 0, evaluation="not-evaluated")),
            ("P08.V2", put("outcome", 0, training_match=False)), ("P08.V2", put("outcome", 0, shape="convex")), ("P08.V2", put("outcome", 0, training_match=None)),
        ]), [])
        self.assertEqual(undetected(COMPONENT, "catalogue", catalogue(), [
            ("P08.V3", put("implications", 0, valid=True)), ("P08.V3", put("implications", 0, counterexample="E1")),
            ("P08.V3", put("implications", 2, vacuous=True)), ("P08.V3", lambda f: f["shared"].append({"attribute": "affine"})),
            ("P08.V3", lambda f: f["implications"].pop()),
        ]), [])

    def test_v4_v5_are_about_the_request(self):
        bad = catalogue({"E1": ("completed", "incomplete")})
        self.assertFalse(COMPONENT.checks["P08.V4"](Given(bad), {}))
        bad = request()
        bad["curve"][0]["n1"] = 7
        self.assertFalse(COMPONENT.checks["P08.V5"](Given(bad), {}))

    def test_checks_accept_every_right_answer(self):
        for change in (dict(parts=(3, 2, 1), shape="convex"), dict(reference=3), dict(parts=(1,) * 6), dict(status="not-arrived", episode="not-arrived", valence=None, reference=None)):
            self.assertEqual(undetected(COMPONENT, "outcome", request(**change), []), [])

    def test_v2_refuses_a_shape_without_an_episode(self):
        none = dict(status="not-arrived", episode="not-arrived", valence=None, reference=None)
        for cells in ({"shape": "affine"}, {"training_match": True}):
            self.assertEqual(undetected(COMPONENT, "outcome", request(**none), [("P08.V2", lambda f, cells=cells: f["outcome"][0].update(cells))]), [])

    def test_declared_columns_are_those_of_the_readme(self):
        self.assertEqual(undeclared("p08", __file__), [])


if __name__ == "__main__":
    unittest.main()
