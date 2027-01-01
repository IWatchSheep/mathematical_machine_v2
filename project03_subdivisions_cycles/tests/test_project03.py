"""PROJECT-03 tests, named by the IDs of README §F.5, §G.5.3, §G.7, §G.8."""

import unittest
from fractions import Fraction as F
from itertools import product
from math import gcd

from machine_component.testing import problems, rows, run, sweep, undeclared, undetected
from project02_uniform_fitting import Lattice
from project03_subdivisions_cycles import (
    UNION_LIMIT, CommonCycle, NoCommonCycle, common_cycle, common_period, common_subdivision, merge, union_on_cycle,
)
from project03_subdivisions_cycles.component import COMPONENT


def request(a, b, start=None):
    found = {"lattices": [
        {"lattice_id": name, "width": F(w), "offset": F(o)} for name, (w, o) in (("one", a), ("two", b))
    ], "lattice_a": "one", "lattice_b": "two"}
    return found if start is None else dict(found, cycle_start=F(start))


M = request(("2", "0"), ("3/2", "1"))
WIDTHS = [F(1), F(2), F(3), F(4), F(6), F(1, 2), F(3, 2), F(3, 4), F(5, 2)]


def lattices():
    for width in WIDTHS:
        for part in range(4):
            yield Lattice(width * F(part, 4), width)


def scanned_cycle(a, b):
    """Oracle: every line of a in one long stretch that is a line of b."""

    stretch = a.width.numerator * b.width.numerator * a.width.denominator * b.width.denominator
    lines = [a.offset + k * a.width for k in range(int(2 * stretch / a.width) + 2)]
    shared = [t for t in lines if (t - b.offset) % b.width == 0]
    return shared[:2]


class Mathematics(unittest.TestCase):
    def test_prop_7_8_9_against_a_scan(self):
        seen = {CommonCycle: 0, NoCommonCycle: 0}
        for a, b in product(lattices(), repeat=2):
            m1, m2, period = common_subdivision(a, b), common_cycle(a, b), common_period(a, b)
            for row in (a, b):
                self.assertTrue(m1.contains(row.offset) and m1.contains(row.offset + row.width))
            shared = scanned_cycle(a, b)
            seen[type(m2)] += 1
            if type(m2) is NoCommonCycle:
                self.assertEqual(shared, [])
                continue
            self.assertEqual(shared[1] - shared[0], m2.period)
            self.assertEqual(shared[0] % m2.period, m2.base)
            self.assertEqual(m2.period, period)
            m, n = int(a.width / m1.width), int(b.width / m1.width)
            self.assertEqual((gcd(m, n), m2.units), (1, m * n))
        self.assertGreater(min(seen.values()), 300)

    def test_prop_7_m1_is_the_coarsest(self):
        for a, b in product(lattices(), repeat=2):
            m1 = common_subdivision(a, b)
            for k in (2, 3, 5):
                wider = Lattice(a.offset % (m1.width * k), m1.width * k)
                self.assertFalse(all(wider.contains(row.offset + j * row.width) for row in (a, b) for j in (0, 1)))

    def test_lcm_is_the_least_common_multiple(self):
        for v, w in product(WIDTHS, repeat=2):
            multiples = [k * v for k in range(1, 200) if (k * v / w).denominator == 1]
            self.assertEqual(common_period(Lattice(F(0), v), Lattice(F(0), w)), multiples[0])

    def test_05_prop_6_1_union_and_when_it_is_uniform(self):
        for m, n in product(range(1, 9), repeat=2):
            if gcd(m, n) == 1:
                a, b = Lattice(F(0), F(m)), Lattice(F(0), F(n))
                union = union_on_cycle(a, b, common_cycle(a, b), F(0))
                self.assertEqual(union.chain.cuts, tuple(k for k in range(1, m * n) if k % m == 0 or k % n == 0))
                self.assertEqual(union.uniform, min(m, n) == 1)

    def test_unsupported_size(self):
        with self.assertRaisesRegex(ValueError, "unsupported size"):
            merge(Lattice(F(0), F(10007)), Lattice(F(0), F(10009)))


class Limits(unittest.TestCase):
    def test_the_border_of_the_union_size(self):
        a, b = Lattice(F(0), F(3)), Lattice(F(0), F(UNION_LIMIT - 3))
        self.assertEqual((UNION_LIMIT, merge(a, b).union.chain.N), (10000, 3 * (UNION_LIMIT - 3)))
        with self.assertRaisesRegex(ValueError, "unsupported size"):
            merge(Lattice(F(0), F(3)), Lattice(F(0), F(UNION_LIMIT - 2)))


class MasterExample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = run(COMPONENT, "merge", M)

    def test_m_b1_m1(self):
        self.assertEqual(rows(self.out, "m1"), [{"lattice_id": "m1", "width": "1/2", "offset": "0"}])

    def test_m_b2_row_units(self):
        self.assertEqual([(r["lattice"], r["units"]) for r in rows(self.out, "row_units")], [("a", 4), ("b", 3)])

    def test_m_b3_m2(self):
        self.assertEqual(rows(self.out, "m2"), [{"status": "exists", "base": "4", "period": "6", "cycle_units": 12}])
        self.assertEqual(rows(self.out, "period"), [{"lcm": "6"}])

    def test_m_b4_identities(self):
        self.assertEqual([(r["applicable"], r["holds"]) for r in rows(self.out, "identities")], [(True, True)] * 4)

    def test_m_b5_union_is_not_row_1(self):
        self.assertEqual(rows(self.out, "union"), [{"start": "4", "chain_id": "union", "uniform": False}])
        self.assertEqual(rows(self.out, "chains"), [{"chain_id": "union", "n": 12, "cuts": [3, 4, 6, 8, 9]}])

    def test_m_0_common_origin(self):
        out = run(COMPONENT, "merge", request(("4", "0"), ("3", "0")))
        self.assertEqual((rows(out, "m1")[0]["width"], rows(out, "period")[0]["lcm"]), ("1", "12"))
        self.assertEqual(rows(out, "chains")[0]["cuts"], [3, 4, 6, 8, 9])


class Variants(unittest.TestCase):
    def test_n_1_no_common_cycle(self):
        out = run(COMPONENT, "merge", request(("2", "0"), ("3/2", "5/4")))
        self.assertEqual(rows(out, "m1")[0]["width"], "1/4")
        self.assertEqual([r["units"] for r in rows(out, "row_units")], [8, 6])
        self.assertEqual(rows(out, "m2")[0]["status"], "no-common-cycle")
        self.assertEqual({r["identity"] for r in rows(out, "identities") if r["applicable"]}, {"width-product"})
        self.assertTrue(all("holds" not in r for r in rows(out, "identities") if not r["applicable"]))
        self.assertIsNone(rows(out, "union"))
        self.assertIsNone(rows(out, "chains"))

    def test_n_12_uniform_union(self):
        out = run(COMPONENT, "merge", request(("1/2", "0"), ("3/2", "0")))
        self.assertEqual([r["units"] for r in rows(out, "row_units")], [1, 3])
        self.assertEqual((rows(out, "m2")[0]["cycle_units"], rows(out, "union")[0]["uniform"]), (3, True))
        self.assertEqual(rows(out, "chains")[0]["cuts"], [1, 2])

    def test_v7_cycle_start(self):
        for start, status, uses in (("10", "shared", "10"), ("4", "shared", "4"), ("2", "not-shared", None), ("-2", "shared", "-2"), ("1/3", "not-shared", None)):
            out = run(COMPONENT, "merge", dict(M, cycle_start=F(start)))
            self.assertEqual(rows(out, "cycle_check")[0]["status"], status)
            self.assertEqual(rows(out, "union") and rows(out, "union")[0]["start"], uses)
            self.assertEqual(rows(out, "m2")[0]["base"], "4")

    def test_cycle_start_when_no_cycle_exists(self):
        out = run(COMPONENT, "merge", request(("2", "0"), ("3/2", "5/4"), "0"))
        self.assertEqual(rows(out, "cycle_check")[0], {"cycle_start": "0", "on_a": True, "on_b": False, "status": "not-shared"})

    def test_s1_s2_bases(self):
        for offsets, base in ((("0", "1/2"), "2"), (("1", "1"), "1")):
            out = run(COMPONENT, "merge", request(("2", offsets[0]), ("3/2", offsets[1])))
            self.assertEqual(rows(out, "m2")[0]["base"], base)

    def test_e_malformed(self):
        for change, text in (
            ({"lattice_b": "one"}, "same lattice"), ({"lattice_a": "other"}, "no lattice"),
            ({"lattices": [dict(M["lattices"][0], offset=F(2)), M["lattices"][1]]}, "relation"),
            ({"lattices": [dict(M["lattices"][0], width=F(0), offset=F(0)), M["lattices"][1]]}, "constraint"),
            ({"lattices": M["lattices"][:1]}, "cardinality"),
        ):
            out = run(COMPONENT, "merge", dict(M, **change))
            self.assertEqual(out.status, "input-refusal")
            self.assertIn(text, problems(out)[0][1])


class Supplied(unittest.TestCase):
    """Assignment 78: each supplied cell or row changed alone. No change may break the program inside."""

    def test_sweep_one_cell_at_a_time(self):
        """Another width or offset is another lattice. The names must still be the two that are asked for."""

        self.assertEqual(sweep(COMPONENT, "merge", request(("2", "0"), ("3/2", "1"), "4")), ({"cycle_start", "lattices.offset", "lattices.width"}, []))


class Verification(unittest.TestCase):
    def test_each_check_refuses_damage(self):
        def put(field, index, **cells):
            return lambda fields: fields[field][index].update(cells)
        fixture = dict(M, cycle_start=F(10))
        self.assertEqual(undetected(COMPONENT, "merge", fixture, [
            ("P03.V1", put("m1", 0, width=F(1, 3))), ("P03.V1", put("row_units", 0, units=5)), ("P03.V2", put("m1", 0, width=F(1, 4))),
            ("P03.V3", put("period", 0, lcm=F(12))), ("P03.V3", put("identities", 0, holds=False)), ("P03.V4", put("m2", 0, base=F(2))),
            ("P03.V4", put("m2", 0, cycle_units=6)), ("P03.V4", put("m2", 0, base=F(10))), ("P03.V5", put("m2", 0, status="no-common-cycle")),
            ("P03.V6", put("union", 0, uniform=True)), ("P03.V6", put("chains", 0, cuts=(3, 4, 6, 8))), ("P03.V7", put("cycle_check", 0, on_a=False)),
            ("P03.V7", put("union", 0, start=F(4))), ("P03.V7", lambda f: f.pop("union")),
        ]), [])

    def test_checks_accept_every_right_answer(self):
        """Offsets other than 0, equal offsets, and lines that only look shared."""

        for a, b in ((("2", "1/4"), ("2", "3/4")), (("3", "0"), ("2", "1/3")), (("2", "1"), ("3/2", "1")), (("1/2", "0"), ("3/2", "0"))):
            self.assertEqual(undetected(COMPONENT, "merge", request(a, b), []), [])

    def test_checks_refuse_a_wrong_cycle(self):
        def put(field, index, **cells):
            return lambda fields: fields[field][index].update(cells)
        def denied(fields):
            fields["m2"][0].update(status="no-common-cycle")
            for name in ("union", "chains"):
                fields.pop(name)
            for row in fields["identities"]:
                row["applicable"] = row["identity"] == "width-product"
        def stray(fields):
            fields["cycle_check"] = [{}]
        def claimed(fields):
            fields["union"] = [{}]
        self.assertEqual(undetected(COMPONENT, "merge", M, [
            ("P03.V5", denied), ("P03.V7", stray), ("P03.V7", put("union", 0, start=F(10))), ("P03.V4", put("identities", 1, holds=False)),
            ("P03.V4", put("identities", 1, applicable=False)), ("P03.V7", lambda f: f.pop("union")),
        ]), [])
        self.assertEqual(undetected(COMPONENT, "merge", request(("2", "0"), ("3", "0")), [("P03.V4", put("m2", 0, base=F(6)))]), [])
        self.assertEqual(undetected(COMPONENT, "merge", request(("2", "0"), ("3/2", "5/4")), [
            ("P03.V5", claimed), ("P03.V5", put("identities", 1, applicable=True)),
        ]), [])

    def test_declared_columns_are_those_of_the_readme(self):
        self.assertEqual(undeclared("p03", __file__), [])


if __name__ == "__main__":
    unittest.main()
