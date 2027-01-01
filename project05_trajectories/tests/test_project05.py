"""PROJECT-05 tests, named by the IDs of README §F.5, §G.5.5, §G.7, §G.8."""

import unittest
from fractions import Fraction as F
from itertools import product

from machine_component.testing import problems, rows, run, sweep, undeclared, undetected
from project05_trajectories import CENSUS_LIMIT, SAMPLE_LIMIT, census, classify, polygon, refine, staircase, trajectory
from project05_trajectories.component import COMPONENT


def curve(*parts):
    return {"curves": [{"curve_id": "t", "n1": sum(parts), "composition": list(parts)}]}


def compositions(n):
    """Oracle: ordered positive parts of n, without cuts or PROJECT-01."""

    if n == 0:
        yield ()
    for first in range(1, n + 1):
        for rest in compositions(n - first):
            yield (first,) + rest


def partitions(n, largest=None):
    """Oracle: p(n), by listing partitions with falling parts."""

    largest = n if largest is None else largest
    return 1 if n == 0 else sum(partitions(n - k, k) for k in range(1, min(n, largest) + 1))


def kind(parts):
    """Oracle: the class from the order of the parts. 02 Prop 13; 03 Prop 5.4."""

    falling, rising = list(parts) == sorted(parts, reverse=True), list(parts) == sorted(parts)
    return "affine" if falling and rising else "convex" if falling else "concave" if rising else "mixed"


class Mathematics(unittest.TestCase):
    def test_prop_13_for_every_composition_up_to_10(self):
        for n in range(1, 11):
            for parts in compositions(n):
                made = trajectory(parts)
                self.assertEqual(made.shapes["polygon"], kind(parts))
                self.assertEqual(made.shapes["staircase"] == "affine", set(parts) == {1})
                for heights in made.samples.values():
                    self.assertEqual((len(heights), heights[0], heights[-1]), (n + 1, 0, 1))
                    self.assertTrue(all(a <= b for a, b in zip(heights, heights[1:])))

    def test_both_agree_at_knots_and_the_staircase_is_never_above(self):
        for parts in compositions(8):
            made = trajectory(parts)
            for _j, column, height in made.knots:
                self.assertEqual((made.samples["polygon"][column], made.samples["staircase"][column]), (height, height))
            self.assertTrue(all(s <= p for s, p in zip(made.samples["staircase"], made.samples["polygon"])))

    def test_the_staircase_classes(self):
        """Convex exactly for c_1 > 1 and ones after it; concave never."""

        for n in range(1, 11):
            for parts in compositions(n):
                expected = "affine" if set(parts) == {1} else "convex" if set(parts[1:]) <= {1} else "mixed"
                self.assertEqual(classify(staircase(parts)), expected)

    def test_prop_5_4_census(self):
        for n in range(1, 13):
            made = census(n)
            direct = dict.fromkeys(made, 0)
            for parts in compositions(n):
                direct[kind(parts)] += 1
            self.assertEqual(made, direct)
            self.assertEqual(made["affine"] + made["convex"], partitions(n))
            self.assertEqual(made["affine"], sum(1 for d in range(1, n + 1) if n % d == 0))

    def test_prop_14_refinement(self):
        for parts, factor in product(compositions(6), (1, 2, 3)):
            finer = tuple(c * factor for c in parts)
            self.assertEqual(classify(polygon(finer)), classify(polygon(parts)))
            self.assertEqual(polygon(finer)[::factor], polygon(parts))
            self.assertEqual(staircase(finer)[::factor], staircase(parts))

    def test_rejected_compositions(self):
        for bad in ((), (0,), (2, -1), (1.0,), (True,)):
            with self.assertRaises((ValueError, TypeError)):
                trajectory(bad)


class Limits(unittest.TestCase):
    def test_borders(self):
        self.assertEqual((SAMPLE_LIMIT, len(trajectory((SAMPLE_LIMIT,)).samples["polygon"])), (2000, 2001))
        with self.assertRaisesRegex(ValueError, "unsupported size"):
            trajectory((SAMPLE_LIMIT + 1,))
        self.assertEqual((CENSUS_LIMIT, sum(census(16).values())), (16, 2 ** 15))
        with self.assertRaisesRegex(ValueError, "unsupported size"):
            census(CENSUS_LIMIT + 1)

    def test_refused_numbers(self):
        for bad in (0, -1, True, 2.0, "2"):
            with self.assertRaisesRegex(ValueError, "positive integer"):
                census(bad)
            with self.assertRaisesRegex(ValueError, "positive integer"):
                refine((1, 2), bad)
        self.assertEqual(refine((1, 2), 1), (1, 2))


class MasterExample(unittest.TestCase):
    def case(self, parts, polygon_class, staircase_class, heights=None):
        out = run(COMPONENT, "trajectory", curve(*parts))
        self.assertEqual([r["class"] for r in rows(out, "shapes")], [polygon_class, staircase_class])
        if heights:
            self.assertEqual([r["height"] for r in rows(out, "samples") if r["representation"] == "polygon"], heights.split())
        return out

    def test_m_d1(self):
        out = self.case((2, 2, 2), "affine", "mixed", "0 1/6 1/3 1/2 2/3 5/6 1")
        self.assertEqual([r["height"] for r in rows(out, "samples") if r["representation"] == "staircase"], "0 0 1/3 1/3 2/3 2/3 1".split())
        self.assertEqual([r["value"] for r in rows(out, "second_differences") if r["representation"] == "staircase"], "1/3 -1/3 1/3 -1/3 1/3".split())
        self.assertEqual([(r["j"], r["column"], r["height"]) for r in rows(out, "knots")], [(0, 0, "0"), (1, 2, "1/3"), (2, 4, "2/3"), (3, 6, "1")])

    def test_m_d2_to_m_d5(self):
        self.case((1,) * 6, "affine", "affine")
        self.case((3, 2, 1), "convex", "mixed", "0 1/9 2/9 1/3 1/2 2/3 1")
        self.case((1, 2, 3), "concave", "mixed", "0 1/3 1/2 2/3 7/9 8/9 1")
        self.case((2, 1, 3), "mixed", "mixed", "0 1/6 1/3 2/3 7/9 8/9 1")

    def test_m_d6_refine(self):
        for parts, finer, classes in (((2, 2, 2), [4, 4, 4], (True, True)), ((1,) * 6, [2] * 6, (True, False))):
            out = run(COMPONENT, "refine", {"curve": curve(*parts)["curves"], "factor": 2})
            row = rows(out, "refined")[0]
            self.assertEqual((row["polygon_class_same"], row["staircase_class_same"]), classes)
            self.assertEqual([r["composition"] for r in rows(out, "curves") if r["curve_id"] == row["refined_curve_id"]], [finer])

    def test_m_d7_census(self):
        out = run(COMPONENT, "census", {"n": 6})
        self.assertEqual({r["class"]: r["count"] for r in rows(out, "census")}, {"affine": 4, "convex": 7, "concave": 7, "mixed": 14})

    def test_n_8_prime_count_is_not_always_linear(self):
        self.case((3, 2), "convex", "mixed")

    def test_one_column(self):
        out = self.case((1,), "affine", "affine", "0 1")
        self.assertEqual(rows(out, "second_differences"), [])


class Requests(unittest.TestCase):
    def refused(self, command, fields, text):
        out = run(COMPONENT, command, fields)
        self.assertEqual(out.status, "input-refusal")
        self.assertIn(text, problems(out)[0][1])

    def test_e_malformed(self):
        self.refused("trajectory", {"curves": [{"curve_id": "t", "n1": 5, "composition": [2, 2]}]}, "do not sum")
        self.refused("trajectory", {"curves": [{"curve_id": "t", "n1": 5, "composition": []}]}, "constraint")
        self.refused("trajectory", curve(2001), "unsupported size")
        self.refused("census", {"n": CENSUS_LIMIT + 1}, "unsupported size")

    def test_length_of_an_identifier(self):
        for length, status in ((61, "success"), (62, "input-refusal")):
            self.assertEqual(run(COMPONENT, "refine", {"curve": [{"curve_id": "c" * length, "n1": 2, "composition": [1, 1]}], "factor": 3}).status, status)

    def test_zero_is_not_positive(self):
        from machine_component.testing import request_bytes
        data = request_bytes(COMPONENT, "census", {"n": 6}).replace(b'"n":6', b'"n":0')
        self.assertEqual(run(COMPONENT, "census", data).status, "input-refusal")

    def test_several_curves_in_one_request(self):
        fields = {"curves": [dict(curve(2, 1)["curves"][0], curve_id="a"), dict(curve(1, 2)["curves"][0], curve_id="b")]}
        out = run(COMPONENT, "trajectory", fields)
        self.assertEqual([r["class"] for r in rows(out, "shapes") if r["representation"] == "polygon"], ["convex", "concave"])


class Supplied(unittest.TestCase):
    """Assignment 78: each supplied cell or row changed alone. No change may break the program inside."""

    def test_sweep_one_cell_at_a_time(self):
        """The count and the composition state each other."""

        self.assertEqual(sweep(COMPONENT, "trajectory", {"curves": [{"curve_id": "c", "n1": 6, "composition": [2, 2, 2]}]}), ({"curves.curve_id"}, []))


class Verification(unittest.TestCase):
    def test_each_check_refuses_damage(self):
        def put(field, index, **cells):
            return lambda fields: fields[field][index].update(cells)
        self.assertEqual(undetected(COMPONENT, "trajectory", curve(3, 2, 1), [
            ("P05.V1", put("samples", 2, height=F(1, 2))), ("P05.V1", put("knots", 1, column=2)), ("P05.V1", lambda f: f["samples"].pop()),
            ("P05.V2", put("shapes", 0, **{"class": "affine"})), ("P05.V3", put("shapes", 1, **{"class": "affine"})),
            ("P05.V3", put("second_differences", 0, value=F(1, 9))), ("P05.V3", put("shapes", 1, **{"class": "convex"})),
        ]), [])
        self.assertEqual(undetected(COMPONENT, "refine", {"curve": curve(1, 1)["curves"], "factor": 3}, [
            ("P05.V4", put("refined", 0, staircase_class_same=True)), ("P05.V4", put("curves", 1, composition=(3, 4))),
            ("P05.V4", put("refined", 0, polygon_class_same=False)),
        ]), [])
        self.assertEqual(undetected(COMPONENT, "census", {"n": 6}, [
            ("P05.V5", put("census", 0, count=5)), ("P05.V5", put("census", 2, n=5)),
        ]), [])

    def test_checks_look_at_every_curve(self):
        two = {"curves": [dict(curve(2, 1)["curves"][0], curve_id="a"), dict(curve(1, 2)["curves"][0], curve_id="b")]}
        def wrong(at):
            return lambda fields: fields["shapes"][at].update({"class": "affine"})
        changes = [("P05.V2" if at % 2 == 0 else "P05.V3", wrong(at)) for at in range(4)]
        self.assertEqual(undetected(COMPONENT, "trajectory", two, changes), [])
        def without_turns(at):
            def damage(fields):
                fields.pop("second_differences")
                wrong(at)(fields)
            return damage
        self.assertEqual(undetected(COMPONENT, "trajectory", two, [("P05.V3", without_turns(1)), ("P05.V3", without_turns(3))]), [])

    def test_declared_columns_are_those_of_the_readme(self):
        self.assertEqual(undeclared("p05", __file__), [])


if __name__ == "__main__":
    unittest.main()
