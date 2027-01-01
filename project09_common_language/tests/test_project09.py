"""PROJECT-09 tests, named by the IDs of README §F.5, §G.5.9, §G.7, §G.8."""

import unittest
from fractions import Fraction as F
from types import SimpleNamespace

from machine_exchange import rational
from machine_component import InputError
from machine_component.testing import problems, rows, run, sweep, undeclared, undetected
from project01_ordered_units import equal_partition_count, partition_count
from project05_trajectories import census
from project06_divisibility import analyse
from project09_common_language import component
from project09_common_language import PROPERTIES, SKELETON_PROPERTIES, enumerated_compositions, polygon_class
from project09_common_language.component import COMPONENT, COUNTED, PRODUCERS, SCOPE

PHASES = ("A", "A", "B", "B", "B", "B")


def steps(name, n2=8, n3=12, phases=PHASES):
    """The steps of one fixture: each phase is cut into equal steps, the last one takes the rest."""

    found, at = [], 0
    for letter, whole in (("A", n2), ("B", n3)):
        count = phases.count(letter)
        for k in range(count):
            end = at + (whole // count if k < count - 1 else whole - (count - 1) * (whole // count))
            found.append({"fixture_id": name, "step": len(found) + 1, "phase": letter, "start_abs": at, "end_abs": end})
            at = end
    return found


def resized(fields, name, n2, n3):
    """Another skeleton for one fixture, in all the rows that state it."""

    n1 = next(r for r in fields["episodes"] if r["fixture_id"] == name)["n1"]
    next(r for r in fields["episodes"] if r["fixture_id"] == name).update(n2=n2, n3=n3)
    next(r for r in fields["chains"] if (r["fixture_id"], r["chain_id"]) == (name, "skeleton")).update(n=n2 + n3 + n1, cuts=[n2, n2 + n3])
    fields["phases"] = [r for r in fields["phases"] if r["fixture_id"] != name] + steps(name, n2, n3)
    for row in fields.get("row1", ()):
        if row["fixture_id"] == name:
            row["column_count"] = n2 + n3 + n1
    return fields


def readings(*names, parts=None, union=True):
    """Rows of the fixtures of M; ``parts`` changes one terminal composition."""

    parts, found = parts or {}, {key: [] for key in ("readings", "episodes", "chains", "phases", "unions")}
    for name in names:
        found["readings"].append({"fixture_id": name, "composition": parts.get(name, [2, 2, 2])})
        found["episodes"].append({"fixture_id": name, "episode_id": "episode", "n2": 8, "n3": 12, "n1": 6, "skeleton_chain_id": "skeleton"})
        found["chains"].append({"fixture_id": name, "chain_id": "skeleton", "n": 26, "cuts": [8, 20]})
        found["phases"] += steps(name)
        if union:
            found["unions"].append({"fixture_id": name, "start": F(4), "chain_id": "union", "uniform": False})
            found["chains"].append({"fixture_id": name, "chain_id": "union", "n": 12, "cuts": [3, 4, 6, 8, 9]})
    if not union:
        del found["unions"]
    return found


def pair(**change):
    """M and a full object that equals it except in the named tables."""

    found = readings("M", "X", union=False, parts=change.pop("parts", None))
    sound = {"row_id": "row2", "group_index": 0, "sound_index": 0, "start": F(0), "end": F(2)}
    row1 = {"row1_id": "row1", "fit_mode": "G", "start_abs": 0, "column_count": 26, "width": F(1, 2), "offset": F(0)}
    other = {
        "sounds": [dict(sound)], "row1": [dict(row1)], "journeys": [{"journey_id": "journey", "status": "main-journey"}],
        "states": [{"state": "A"}, {"state": "B"}], "edges": [{"from_state": "A", "to_state": "B"}], "goals": [{"state": "B"}],
        "outcomes": [{"evaluation": "evaluated", "outcome": "success", "shape": "affine"}],
    }
    for name, rows_ in other.items():
        found[name] = [dict(row, fixture_id="M") for row in rows_] + [dict(row, fixture_id="X") for row in change.get(name, rows_)]
    return found


def counted(n):
    """The upstream rows of `correspond`, computed by the three components."""

    facts = analyse(n)
    name = {"integer_id": "n1"}
    return {
        "n": n, "counts": [{"n": n, "partitions": partition_count(n), "equal_partitions": equal_partition_count(n)}],
        "census": [{"n": n, "class": c, "count": k} for c, k in census(n).items()],
        "integers": [dict(name, value=n, role="terminal-count")],
        "classes": [dict(name, **{"class": facts.kind, "tau": facts.tau, "omega": facts.omega, "B": facts.coprime_count, "squarefree": facts.squarefree})],
        "coprime_pairs": [dict(name, a=a, b=b) for a, b in facts.coprime_pairs],
        "factor_pairs": [dict(name, a=a, b=b) for a, b in facts.factor_pairs],
        "square_factors": [dict(name, d=d, u=u, v=v) for d, u, v in facts.square_factors],
    }


class Project(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = run(COMPONENT, "project", readings("M"))

    def chain(self, name):
        row = next(r for r in rows(self.out, "projections") if r["reading"] == name)
        found = next(r for r in rows(self.out, "chains") if r["chain_id"] == row["chain_id"])
        return found["n"], found["cuts"], row["unit"], row["equals_row1"]

    def test_m_h1_row1_and_arithmetic(self):
        self.assertEqual(self.chain("row1-columns"), (26, [8, 20], "cols1", True))
        self.assertEqual(self.chain("arithmetic"), (26, [8, 20], "unit(n)", True))

    def test_m_h2_story_steps_differ(self):
        self.assertEqual(self.chain("story-steps"), (6, [2], "step", False))

    def test_boundary_union_is_informational(self):
        self.assertEqual(self.chain("boundary-union"), (12, [3, 4, 6, 8, 9], "cols1", False))

    def test_m_h3_witnesses(self):
        out = run(COMPONENT, "project", readings("E1", "E2", parts={"E2": [3, 2, 1]}))
        self.assertEqual([(r["same_skeleton"], r["differs_in"]) for r in rows(out, "witnesses")], [(True, ["heights"])])
        one = readings("M", "Twin")
        one["unions"][1]["start"] = F(8)
        out = run(COMPONENT, "project", one)
        self.assertEqual([(r["same_skeleton"], r["differs_in"]) for r in rows(out, "witnesses")], [(True, ["boundary-union"])])

    def test_three_fixtures_have_three_witnesses(self):
        out = run(COMPONENT, "project", readings("a", "b", "c", union=False))
        self.assertEqual([(r["fixture_a"], r["fixture_b"]) for r in rows(out, "witnesses")], [("a", "b"), ("a", "c"), ("b", "c")])

    def refused(self, command, fields, text):
        out = run(COMPONENT, command, fields)
        self.assertEqual(out.status, "input-refusal")
        self.assertIn(text, problems(out)[0][1])

    def test_e_malformed(self):
        wrong = readings("M")
        wrong["chains"][0]["n"] = 27
        self.refused("project", wrong, "disagree")
        wrong = readings("M", parts={"M": [2, 2]})
        self.refused("project", wrong, "does not sum")
        wrong = readings("M", "N")
        wrong["episodes"].pop()
        self.refused("project", wrong, "exactly one row")
        wrong = readings("M")
        wrong["phases"] = wrong["phases"][:2]
        self.refused("project", wrong, "both phases")
        wrong = readings("M")
        wrong["episodes"][0]["skeleton_chain_id"] = "other"
        self.refused("project", wrong, "missing-reference")


class Correspond(unittest.TestCase):
    def test_g_7_2_h_for_six(self):
        out = run(COMPONENT, "correspond", counted(6))
        self.assertEqual({r["name"]: (r["left_count"], r["right_count"], r["holds"]) for r in rows(out, "correspondences")}, {
            "cuts-compositions": (32, 32, True), "equal-divisors": (4, 4, True), "affine-divisors": (4, 4, True),
            "coprime-subsets": (4, 4, True), "factor-square": (4, 4, True),
        })

    def test_v3_for_every_n_to_16(self):
        for n in (*range(1, 13), 16):
            out = run(COMPONENT, "correspond", counted(n))
            self.assertTrue(all(r["holds"] for r in rows(out, "correspondences")), n)

    def test_the_enumeration_is_its_own(self):
        self.assertEqual([enumerated_compositions(n) for n in range(1, 11)], [2 ** (n - 1) for n in range(1, 11)])
        for bad in (0, 17, True, 2.0):
            with self.assertRaises(ValueError):
                enumerated_compositions(bad)

    def test_contradicting_rows_are_refused(self):
        def put(field, **cells):
            fields = counted(6)
            fields[field][0].update(cells)
            return fields
        refused = Project.refused
        refused(self, "correspond", put("counts", partitions=31), "contradict")
        refused(self, "correspond", put("counts", equal_partitions=5), "contradict")
        refused(self, "correspond", put("classes", tau=5), "contradict")
        refused(self, "correspond", dict(counted(6), n=7), "not for this n")
        refused(self, "correspond", put("integers", value=7), "no integer has")
        fields = counted(6)
        fields["factor_pairs"].pop()
        refused(self, "correspond", fields, "contradict")


class Supplied(unittest.TestCase):
    """D77-03 and its neighbours: incomplete, contradicting, or mixed rows are refused."""

    def refused(self, command, text, location, fields):
        out = run(COMPONENT, command, fields)
        self.assertEqual((out.status, problems(out)[0][0]), ("input-refusal", location), out.message)
        self.assertIn(text, problems(out)[0][1])

    def test_r79_03_squarefree_against_the_square_factors(self):
        """Every other table agrees with a prime, but the square factors are those of a number with a square. ChatGPT's example."""

        name, fields = {"integer_id": "n1"}, counted(12)
        fields["counts"][0]["equal_partitions"] = 2
        fields["classes"][0].update(tau=2, omega=1, B=2, squarefree=True, **{"class": "prime"})
        affine, mixed = (next(row for row in fields["census"] if row["class"] == kind) for kind in ("affine", "mixed"))
        affine["count"], mixed["count"] = 2, mixed["count"] + affine["count"] - 2
        fields["factor_pairs"] = [dict(name, a=1, b=12), dict(name, a=12, b=1)]
        fields["coprime_pairs"] = [dict(row) for row in fields["factor_pairs"]]
        fields["square_factors"] = [dict(name, d=2, u=1, v=3), dict(name, d=2, u=3, v=1)]
        self.refused("correspond", "squarefree and the square factors", "/payload", fields)

    def test_the_reviewers_two_probes(self):
        fields = counted(6)
        fields["counts"][0]["equal_partitions"] = fields["classes"][0]["tau"] = 99
        next(r for r in fields["census"] if r["class"] == "affine")["count"] = 99
        self.refused("correspond", "contradict each other", "/payload", fields)
        fields = counted(6)
        fields["factor_pairs"], fields["square_factors"] = fields["factor_pairs"][:1], fields["square_factors"][:1]
        self.refused("correspond", "factor pairs of n are not complete", "/payload", fields)

    def test_each_table_is_complete(self):
        for field, text in (("factor_pairs", "factor pairs"), ("coprime_pairs", "coprime pairs"), ("square_factors", "square-factor triples")):
            for k in range(len(counted(12)[field])):
                fields = counted(12)
                del fields[field][k]
                self.refused("correspond", text, "/payload", fields)
        for field, index, cells, text in (
            ("factor_pairs", 1, {"b": 5}, "factor pairs"), ("coprime_pairs", 0, {"b": 5}, "coprime pairs"), ("square_factors", 0, {"v": 5}, "square-factor triples"),
            ("classes", 0, {"class": "prime"}, "class, tau"), ("classes", 0, {"omega": 1}, "class, tau"), ("classes", 0, {"B": 2}, "class, tau"),
            ("classes", 0, {"squarefree": True}, "class, tau"), ("census", 1, {"count": 0}, "census total"), ("counts", 0, {"partitions": 2047}, "census total"),
        ):
            fields = counted(12)
            fields[field][index].update(cells)
            self.refused("correspond", text, "/payload", fields)
        fields = counted(12)
        fields["classes"][0].update(omega=3, B=8)
        self.refused("correspond", "class, tau", "/payload", fields)
        one = counted(1)
        one["classes"][0].update(tau=2, **{"class": "prime"})
        self.refused("correspond", "class, tau", "/payload", one)
        for role in ("row-units", "cycle-count", "other"):
            fields = counted(6)
            fields["integers"][0]["role"] = role
            self.refused("correspond", "terminal-count", "/payload/integers", fields)

    def test_sizes_are_judged_before_any_power_is_made(self):
        """D78-01: a huge n or omega is refused by comparison. Nothing here computes 2 to a huge power."""

        for n in (17, 10 ** 12):
            fields = counted(6)
            fields["n"] = n
            self.refused("correspond", "above 16", "/payload/n", fields)
        for n, omega in ((1, 1), (6, 3), (12, 4), (6, 10 ** 15)):
            fields = counted(n)
            fields["classes"][0]["omega"] = omega
            self.refused("correspond", "class, tau", "/payload", fields)

        class Watched(int):
            def __rpow__(self, base, modulus=None):
                raise AssertionError("a power was made of an unjudged omega")

        fields = counted(6)
        fields["classes"][0]["omega"] = Watched(10 ** 15)
        request = SimpleNamespace(rows=lambda name: fields[name])
        with self.assertRaisesRegex(InputError, "class, tau"):
            component._arithmetic(request, 6)
        fields["classes"][0]["omega"] = Watched(2)
        with self.assertRaisesRegex(AssertionError, "a power was made"):
            component._arithmetic(request, 6)

    def test_products_that_are_not_n(self):
        """Symmetric and as many as tau, but 3 * 5 is not 12."""

        fields = counted(12)
        for row in fields["factor_pairs"]:
            row.update({(3, 4): {"b": 5}, (4, 3): {"a": 5}}.get((row["a"], row["b"]), {}))
        self.refused("correspond", "factor pairs", "/payload", fields)

    def test_the_class_of_every_composition_to_eight(self):
        """The same classes as PROJECT-05, which is only imported here."""

        from project05_trajectories import trajectory
        for n in range(1, 9):
            for mask in range(2 ** (n - 1)):
                stops = [0] + [k for k in range(1, n) if mask >> (k - 1) & 1] + [n]
                parts = tuple(b - a for a, b in zip(stops, stops[1:]))
                self.assertEqual(polygon_class(parts), trajectory(parts).shapes["polygon"], parts)

    def false_rows(self):
        """Six called a prime, in every table. Nothing in the rows contradicts anything else."""

        fields, name = counted(6), {"integer_id": "n1"}
        fields["counts"][0]["equal_partitions"] = 2
        fields["classes"][0].update(tau=2, omega=1, B=2, **{"class": "prime"})
        change = {"affine": -2, "mixed": 2}
        for row in fields["census"]:
            row["count"] += change.get(row["class"], 0)
        fields["factor_pairs"] = [dict(name, a=1, b=6), dict(name, a=6, b=1)]
        fields["coprime_pairs"] = [dict(row) for row in fields["factor_pairs"]]
        fields["square_factors"] = [dict(name, d=1, u=1, v=6), dict(name, d=1, u=6, v=1)]
        return fields

    def test_holds_is_about_the_supplied_rows(self):
        """A coherent false table passes as a comparison, and the answer says that nothing authenticated it.

        D78-01: also when every row names a published source. The names are
        made up here, and the program cannot know that.
        """

        self.assertEqual(SCOPE, "; compares the supplied rows, does not authenticate their sources")
        fabricated = rows(run(COMPONENT, "correspond", self.sourced(fields=self.false_rows())), "correspondences")
        found = rows(run(COMPONENT, "correspond", self.false_rows()), "correspondences")
        for given in (found, fabricated):
            self.assertEqual(len(given), 5)
            self.assertTrue(all(row["holds"] and row["method"].endswith(SCOPE) for row in given))
        self.assertEqual(found, fabricated)
        self.assertNotEqual(analyse(6).tau, next(row["right_count"] for row in found if row["name"] == "equal-divisors"))

    def sourced(self, wrong=None, lose=None, fields=None):
        fields, refs = fields or counted(6), []
        for field, (table, keys, role) in COUNTED.items():
            for row in fields[field]:
                key = [{"column": name, ("int" if type(row[name]) is int else "text"): row[name]} for name in keys]
                sha = {"counts": "1", "census": "5", "arithmetic": "6"}[role]
                refs.append({"ref_id": "s%d" % len(refs), "derived_table": table, "derived_key": key, "role": role, "origin": "upstream",
                             "source_document_sha256": sha * 64, "source_run": sha * 32, "source_table": table, "source_key": key})
        for k, change in (wrong or {}).items():
            refs[k].update(change)
        if lose is not None:
            refs = [ref for k, ref in enumerate(refs) if k not in lose]
        return dict(fields, sources=refs)

    def test_no_answer_claims_a_published_source(self):
        """Complete references change no word of the answer. Contradicting ones are refused."""

        out = run(COMPONENT, "correspond", self.sourced())
        self.assertEqual(rows(out, "correspondences"), rows(run(COMPONENT, "correspond", counted(6)), "correspondences"))
        self.assertNotIn(b"published", out.result)
        for k, change, text in ((1, {"source_document_sha256": "7" * 64}, "one document"), (6, {"source_run": "7" * 32}, "one document"), (9, {"role": "census"}, "another table or role"), (0, {"source_table": "CensusRow"}, "another table or role")):
            self.refused("correspond", text, "/payload/sources", self.sourced({k: change}))
        for k in range(len(self.sourced()["sources"])):
            out = run(COMPONENT, "correspond", self.sourced(lose={k}))
            self.assertEqual((out.status, problems(out)[0][0]), ("input-refusal", "/payload/sources"), k)
        self.refused("correspond", "some do not", "/payload/sources", self.sourced(lose=set(range(1, 5))))

    def test_phases_union_and_chains_of_a_reading(self):
        def put(field, index, **cells):
            fields = readings("M", "N")
            fields[field][index].update(cells)
            return fields
        for fields, text, where in (
            (put("phases", 2, step=9), "1, 2, 3", "phases"), (put("phases", 1, phase="B"), "not as long", "phases"), (put("phases", 3, phase="A"), "A before B", "phases"),
            (put("phases", 1, start_abs=5), "contiguous", "phases"), (put("phases", 5, end_abs=21), "not as long", "phases"), (put("phases", 0, start_abs=4), "contiguous", "phases"),
            (put("episodes", 0, n2=12, n3=8), "not as long", "phases"), (put("chains", 0, cuts=[9, 20]), "disagree", "chains"), (put("unions", 0, uniform=True), "uniform flag", "unions"), (put("unions", 0, chain_id="skeleton"), "skeleton chain and the union's chain", "chains"),
        ):
            self.refused("project", text, "/payload/%s/M" % where, fields)
        lost = readings("M", "N")
        del lost["unions"][0]
        self.refused("project", "skeleton chain and the union's chain", "/payload/chains/M", lost)
        even = readings("M")
        even["chains"][1].update(n=3, cuts=[1, 2])
        even["unions"][0]["uniform"] = True
        self.assertEqual(run(COMPONENT, "project", even).status, "success")

    def test_the_objects_of_losses(self):
        for change, text, where in (
            ({"outcomes": [{"evaluation": "evaluated", "outcome": "success", "shape": "convex"}]}, "contradicts its composition", "outcomes"),
            ({"outcomes": [{"evaluation": "evaluated", "outcome": "success"}]}, "contradicts its composition", "outcomes"),
            ({"row1": [{"row1_id": "row1", "fit_mode": "G", "start_abs": 0, "column_count": 25, "width": F(1, 2), "offset": F(0)}]}, "not inside its Row 1", "row1"),
            ({"row1": [{"row1_id": "row1", "fit_mode": "G", "start_abs": 1, "column_count": 26, "width": F(1, 2), "offset": F(0)}]}, "not inside its Row 1", "row1"),
            ({"edges": [{"from_state": "A", "to_state": "Z"}]}, "missing-reference", None), ({"journeys": [{"journey_id": "journey", "status": "not-arrived"}]}, "no completed", "outcomes"),
            ({"row1": [{"row1_id": "row1", "fit_mode": "G", "start_abs": 0, "column_count": 26, "width": F(1, 2), "offset": F(1, 2)}]}, "relation", None),
        ):
            out = run(COMPONENT, "losses", pair(**change))
            self.assertEqual(out.status, "input-refusal", change)
            self.assertIn(text, problems(out)[0][1])
            if where:
                self.assertEqual(problems(out)[0][0], "/payload/" + where)
        wide = {"row1_id": "row1", "fit_mode": "G", "start_abs": -4, "column_count": 30, "width": F(1, 2), "offset": F(0)}
        self.assertEqual(run(COMPONENT, "losses", pair(row1=[wide])).status, "success")

    def test_one_document_for_each_part_of_a_reading(self):
        def sourced(change=None):
            fields, refs = readings("M"), []
            for field, table, source, role, keys, sha in (
                ("episodes", "FixtureEpisode", "Episode", "episode", ("episode_id",), "7"), ("chains", "FixtureChain", "Chain", "episode", ("chain_id",), "7"),
                ("phases", "FixturePhase", "Phase", "phases", ("step",), "7"), ("unions", "FixtureUnion", "Union", "union", ("start",), "3"),
            ):
                for row in fields[field]:
                    own = [{"column": name, {int: "int", str: "text", F: "rat"}[type(row[name])]: row[name]} for name in keys]
                    own = [dict(part, rat=rational(part["rat"].numerator, part["rat"].denominator)) if "rat" in part else part for part in own]
                    union = row.get("chain_id") == "union"
                    refs.append({"ref_id": "s%d" % len(refs), "derived_table": table, "derived_key": [{"column": "fixture_id", "text": "M"}] + own, "role": "union" if union else role, "origin": "upstream",
                                 "source_document_sha256": ("3" if union else sha) * 64, "source_run": "a" * 32, "source_table": source, "source_key": own})
            for k, cells in (change or {}).items():
                refs[k].update(cells)
            return dict(fields, sources=refs)
        self.assertEqual(run(COMPONENT, "project", sourced()).status, "success")
        for k, cells, text in ((1, {"source_document_sha256": "8" * 64}, "one document"), (2, {"source_document_sha256": "8" * 64}, "one document"), (4, {"source_document_sha256": "8" * 64}, "one document"),
                               (9, {"source_document_sha256": "8" * 64}, "one document"), (0, {"role": "journey"}, "another table or role")):
            self.refused("project", text, "/payload/sources", sourced({k: cells}))

    def test_journey_and_episode_of_a_full_object_are_one_document(self):
        """The episode of this fixture is meant, also when the other fixture names its own differently."""

        def sourced(**documents):
            fields, refs = pair(), []
            next(row for row in fields["episodes"] if row["fixture_id"] == "X")["episode_id"] = "second"
            for field, table, columns in (
                ("episodes", "Episode", ("episode_id",)), ("journeys", "Journey", ("journey_id",)), ("chains", "Chain", ("chain_id",)), ("phases", "Phase", ("step",)),
                ("states", "State", ("state",)), ("edges", "Edge", ("from_state", "to_state")), ("goals", "Goal", ("state",)),
            ):
                for row in fields[field]:
                    own = [{"column": column, "int" if column == "step" else "text": row[column]} for column in columns]
                    source, role = PRODUCERS["Fixture" + table]
                    refs.append({
                        "ref_id": "s%d" % len(refs), "derived_table": "Fixture" + table, "derived_key": [{"column": "fixture_id", "text": row["fixture_id"]}] + own,
                        "role": role, "origin": "upstream", "source_run": "a" * 32, "source_table": source, "source_key": own,
                        "source_document_sha256": documents.get(row["fixture_id"] + table, "7" if row["fixture_id"] == "M" else "8") * 64,
                    })
            return dict(fields, sources=refs)
        self.assertEqual(run(COMPONENT, "losses", sourced()).status, "success")
        for change in ({"XJourney": "9"}, {"XEpisode": "9"}, {"MJourney": "9"}, {"MEpisode": "9"}):
            self.refused("losses", "one document", "/payload/sources", sourced(**change))

    def test_a_witness_says_what_it_cannot_compare(self):
        elsewhere = ["w1", "durations", "sound-attributes", "offsets", "fit-mode", "states", "graph", "goal", "valence"]
        row = rows(run(COMPONENT, "project", readings("M", "N")), "witnesses")[0]
        self.assertEqual((row["differs_in"], row["not_compared"]), ([], elsewhere))
        one = readings("M", "N")
        del one["unions"][1]
        one["chains"] = [r for r in one["chains"] if (r["fixture_id"], r["chain_id"]) != ("N", "union")]
        row = rows(run(COMPONENT, "project", one), "witnesses")[0]
        self.assertEqual((row["differs_in"], row["not_compared"]), ([], elsewhere + ["boundary-union"]))
        row = rows(run(COMPONENT, "project", resized(readings("M", "N"), "N", 12, 8)), "witnesses")[0]
        self.assertEqual((row["same_skeleton"], row["differs_in"]), (False, ["block-order", "cuts"]))
        row = rows(run(COMPONENT, "project", resized(readings("M", "N"), "N", 6, 6)), "witnesses")[0]
        self.assertEqual((row["same_skeleton"], row["differs_in"]), (False, ["n", "block-order", "block-lengths", "equality", "cuts"]))
        self.assertEqual(rows(run(COMPONENT, "project", resized(readings("M", "N"), "M", 6, 6)), "witnesses")[0]["differs_in"], row["differs_in"])

    def test_sweep_one_cell_at_a_time(self):
        """The places where one change alone is still a right request, with the reason."""

        accepted, broken = sweep(COMPONENT, "correspond", counted(6))
        self.assertEqual((accepted, broken), (set(), []))
        accepted, broken = sweep(COMPONENT, "project", readings("M", "N"))
        # Names, and the one cycle start, are data of their own. The union is another object than the episode.
        self.assertEqual((accepted, broken), ({"episodes.episode_id", "unions.start", "chains.cuts", "chains.n"}, []))
        accepted, broken = sweep(COMPONENT, "losses", pair())
        self.assertEqual((accepted, broken), (FREE_IN_LOSSES, []))


# Each of these belongs to one fixture alone, so `losses` can only compare it.
FREE_IN_LOSSES = {
    "episodes.episode_id", "sounds.row_id", "sounds.group_index", "sounds.sound_index", "sounds.start", "sounds.end",
    "row1.row1_id", "row1.fit_mode", "row1.column_count", "row1.width", "row1.offset", "journeys.journey_id",
    "edges -row", "outcomes.outcome",
}


class Losses(unittest.TestCase):
    def status(self, **change):
        out = run(COMPONENT, "losses", pair(**change))
        self.assertEqual(out.status, "success", out.message)
        return {r["property"]: (r["differs"], r["status"]) for r in rows(out, "losses")}

    def test_equal_objects_forget_nothing(self):
        found = self.status()
        self.assertEqual(set(found), set(PROPERTIES))
        self.assertEqual(set(found.values()), {(False, "preserved")})

    def test_m_h4_each_property_alone(self):
        sound = {"row_id": "row2", "group_index": 0, "sound_index": 0, "start": F(0), "end": F(2)}
        row1 = {"row1_id": "row1", "fit_mode": "G", "start_abs": 0, "column_count": 26, "width": F(1, 2), "offset": F(0)}
        for name, change in {
            "w1": {"row1": [dict(row1, width=F(1))]}, "offsets": {"row1": [dict(row1, offset=F(1, 4))]}, "fit-mode": {"row1": [dict(row1, fit_mode="S")]},
            "durations": {"sounds": [dict(sound, end=F(3))]}, "sound-attributes": {"sounds": [dict(sound, attribute="loud")]},
            "heights": {"parts": {"X": [3, 2, 1]}, "outcomes": [{"evaluation": "evaluated", "outcome": "success", "shape": "convex"}]}, "states": {"states": [{"state": "A"}, {"state": "B"}, {"state": "C"}]},
            "graph": {"edges": []}, "goal": {"goals": [{"state": "A"}]}, "valence": {"outcomes": [{"evaluation": "evaluated", "outcome": "disappointment", "shape": "affine"}]},
        }.items():
            found = self.status(**change)
            self.assertEqual({key for key, value in found.items() if value == (True, "forgotten")}, {name})
            self.assertEqual(sum(value == (False, "preserved") for value in found.values()), 14)

    def test_the_two_episodes_may_have_different_names(self):
        fields = pair()
        next(row for row in fields["episodes"] if row["fixture_id"] == "X")["episode_id"] = "second"
        self.assertEqual(run(COMPONENT, "losses", fields).status, "success")

    def test_different_skeletons_forget_nothing(self):
        fields = resized(pair(), "X", 9, 12)
        out = run(COMPONENT, "losses", fields)
        found = {r["property"]: (r["differs"], r["status"]) for r in rows(out, "losses")}
        self.assertEqual(found["n"], (True, "preserved"))
        self.assertTrue(all(status == "preserved" for _d, status in found.values()))

    def test_equality_of_blocks_is_one_of_the_properties(self):
        fields = resized(pair(), "X", 6, 6)
        found = {r["property"]: r["differs"] for r in rows(run(COMPONENT, "losses", fields), "losses")}
        self.assertEqual({name for name in SKELETON_PROPERTIES if found[name]}, {"n", "block-order", "block-lengths", "equality", "cuts"})
        resized(fields, "X", 9, 12)
        found = {r["property"]: r["differs"] for r in rows(run(COMPONENT, "losses", fields), "losses")}
        self.assertFalse(found["equality"])

    def test_an_incomplete_fixture_has_no_losses(self):
        fields = pair(outcomes=[{"evaluation": "evaluated", "outcome": "incomplete"}])
        Project.refused(self, "losses", fields, "no completed and evaluated episode")


class Verification(unittest.TestCase):
    def test_each_check_refuses_damage(self):
        def put(field, index, **cells):
            return lambda fields: fields[field][index].update(cells)
        fixtures = readings("M", "N", parts={"N": [3, 2, 1]})
        self.assertEqual(undetected(COMPONENT, "project", fixtures, [
            ("P09.V1", put("chains", 0, cuts=(8, 19))), ("P09.V1", put("projections", 1, unit="step")), ("P09.V2", put("projections", 2, unit="cols1")),
            ("P09.V2", put("projections", 2, equals_row1=True)), ("P09.V2", put("chains", 3, cuts=(3, 4))),
            ("P09.V4", put("witnesses", 0, same_skeleton=False)), ("P09.V4", put("witnesses", 0, differs_in=())), ("P09.V4", lambda f: f["witnesses"].pop()),
        ]), [])
        self.assertEqual(undetected(COMPONENT, "correspond", counted(6), [
            ("P09.V3", put("correspondences", 1, holds=False)), ("P09.V3", put("correspondences", 0, left_count=31)),
            ("P09.V3", put("correspondences", 0, left_count=33, right_count=33)),
        ]), [])
        self.assertEqual(undetected(COMPONENT, "losses", pair(parts={"X": [3, 2, 1]}, outcomes=[{"evaluation": "evaluated", "outcome": "success", "shape": "convex"}]), [
            ("P09.V5", put("losses", 0, status="forgotten")), ("P09.V5", put("losses", 5, differs=True)), ("P09.V5", lambda f: f["losses"].pop()),
        ]), [])
        self.assertEqual(SKELETON_PROPERTIES, PROPERTIES[:5])

    def test_lineage_of_every_command(self):
        """Derived and source table of each reference, counted by hand."""

        import json
        from collections import Counter
        def lineage(command, fields):
            found = json.loads(run(COMPONENT, command, fields).result)["payload"]["sources"]
            for row in found:
                derived, source = ({p["column"]: p.get("text") for p in row[key]} for key in ("derived_key", "source_key"))
                if row["derived_table"] == "Projection":
                    self.assertEqual(derived["fixture_id"], source["fixture_id"])
            return Counter((row["derived_table"], row["source_table"]) for row in found)
        self.assertEqual(lineage("project", readings("M", "N")), {
            ("FixtureReading", "FixtureReading"): 2, ("Projection", "FixtureEpisode"): 4, ("Projection", "FixturePhase"): 12,
            ("Projection", "FixtureUnion"): 2, ("Witness", "FixtureEpisode"): 2,
        })
        self.assertEqual(lineage("losses", pair()), {
            ("FixtureReading", "FixtureReading"): 2, ("Loss", "FixtureEpisode"): 10, ("Loss", "FixtureRow1"): 6, ("Loss", "FixtureJourney"): 6,
            ("Loss", "FixtureSound"): 4, ("Loss", "FixtureReading"): 2, ("Loss", "FixtureOutcome"): 2,
        })
        self.assertEqual(lineage("correspond", counted(6)), {
            ("Correspondence", "Count"): 2, ("Correspondence", "Class"): 3, ("Correspondence", "CensusRow"): 1, ("Correspondence", "Integer"): 1,
        })

    def test_lineage_of_two_unlike_fixtures(self):
        """Each reference names a row that exists, also when the fixtures have other episodes and step counts."""

        import json
        fields = readings("M", "N")
        next(r for r in fields["episodes"] if r["fixture_id"] == "N")["episode_id"] = "second"
        fields["phases"] = steps("M") + steps("N", phases=PHASES + ("B",))
        found = json.loads(run(COMPONENT, "project", fields).result)["payload"]["sources"]
        named = {"FixtureEpisode": set(), "FixturePhase": set()}
        for row in found:
            if row["source_table"] in named:
                named[row["source_table"]].add(tuple(part.get("text", part.get("int")) for part in row["source_key"]))
        self.assertEqual(named["FixtureEpisode"], {("M", "episode"), ("N", "second")})
        self.assertEqual(named["FixturePhase"], {("M", k) for k in range(1, 7)} | {("N", k) for k in range(1, 8)})

    def test_durations_do_not_depend_on_the_start(self):
        moved = {"row_id": "row2", "group_index": 0, "sound_index": 0, "start": F(1), "end": F(3)}
        found = {r["property"]: r["differs"] for r in rows(run(COMPONENT, "losses", pair(sounds=[moved])), "losses")}
        self.assertFalse(found["durations"])

    def test_names_and_missing_rows(self):
        for length, status in ((49, "success"), (50, "input-refusal")):
            self.assertEqual(run(COMPONENT, "project", readings("r" * length)).status, status)
        first = readings("M", "N")
        self.assertEqual([r["witness_id"] for r in rows(run(COMPONENT, "project", first), "witnesses")], ["w1"])
        for length, status in ((62, "success"), (63, "input-refusal")):
            fields = {name: [dict(row, fixture_id="r" * length) if type(row) is dict and row["fixture_id"] == "X" else row for row in value] for name, value in pair().items()}
            self.assertEqual(run(COMPONENT, "losses", fields).status, status)
        fields = counted(6)
        fields["census"] = [dict(row, n=5) for row in fields["census"]]
        self.assertEqual(run(COMPONENT, "correspond", fields).status, "input-refusal")
        fields = counted(6)
        fields["integers"].append({"integer_id": "n0", "value": 6, "role": "row-units"})
        out = run(COMPONENT, "correspond", fields)
        self.assertEqual(out.status, "input-refusal")
        self.assertIn("exactly one integer", problems(out)[0][1])

    def test_declared_columns_are_those_of_the_readme(self):
        self.assertEqual(undeclared("p09", __file__, {"FixtureReading.composition", "Projection.equals_row1", "Loss.differs", "Witness.not_compared"}), [])


if __name__ == "__main__":
    unittest.main()
