"""PROJECT-02 tests, named by the IDs of README §F.5, §G.5.2, §G.7, §G.8."""

import unittest
from fractions import Fraction as F
from itertools import product

from machine_component.testing import answer, problems, rows, run, sweep, undeclared, undetected
from master_example import m
from project02_uniform_fitting import (
    FitMode, Fitted, Interval, Lattice, OffGrid, RowData, Unconstrained, UnsupportedInput,
    boundaries, fit, lattice_through, rational_gcd, skeleton,
)
from project02_uniform_fitting.component import COMPONENT

FIXTURE = {"rows": m.ROWS, "sounds": m.SOUNDS, "modes": ["G", "S"]}


def scanned_width(points):
    """Oracle: the largest width through all points, by trying them in order.

    Every fitting width divides the first gap, so it is gap/n for some n.
    """

    gaps = [b - a for a, b in zip(points, points[1:])]
    n = 1
    while True:
        width = gaps[0] / n
        if all((gap / width).denominator == 1 for gap in gaps):
            return width
        n += 1


def row(*groups):
    return RowData("r", tuple(tuple(Interval(F(a), F(b)) for a, b in group) for group in groups))


class Mathematics(unittest.TestCase):
    def test_oracle_width_is_the_coarsest_over_many_sets(self):
        times = [F(k, d) for d in (1, 2, 3, 4) for k in range(-3, 7)]
        seen = 0
        for a, b, c in product(sorted(set(times)), repeat=3):
            if a < b < c:
                made = fit((a, b, c))
                width = scanned_width([a, b, c])
                self.assertEqual(made.lattice.width, width)
                self.assertEqual(made.lattice, lattice_through(a, width))
                self.assertTrue(all(made.lattice.contains(t) for t in (a, b, c)))
                seen += 1
        self.assertGreater(seen, 1000)

    def test_cor_2_1_every_other_fitting_width_is_a_fraction_of_it(self):
        points = (F(0), F(3, 2), F(5))
        g = fit(points).lattice.width
        for top, bottom in product(range(1, 13), repeat=2):
            width = F(top, bottom)
            fits = all((p / width).denominator == 1 for p in points)
            self.assertEqual(fits, (g / width).denominator == 1)

    def test_gcd_is_symmetric_and_ignores_signs_and_zero(self):
        self.assertEqual(rational_gcd(F(2), F(-3, 2)), F(1, 2))
        self.assertEqual(rational_gcd(F(-3, 2), F(2)), F(1, 2))
        self.assertEqual(rational_gcd(F(0), F(3, 4)), F(3, 4))
        self.assertEqual(rational_gcd(F(0)), 0)

    def test_02a_k1_modes_are_separate_and_required(self):
        one = row([(0, 1), (F(3, 2), 2)])
        self.assertEqual(boundaries(one, FitMode.G), (0, 2))
        self.assertEqual(boundaries(one, FitMode.S), (0, 1, F(3, 2), 2))
        with self.assertRaises(TypeError):
            boundaries(one, "G")

    def test_02_remark_2_3_degenerate_sets(self):
        self.assertIs(type(fit(())), Unconstrained)
        self.assertIs(type(fit((F(5),))), Unconstrained)
        self.assertIs(type(fit((F(5), F(6)))), Fitted)

    def test_index_of_never_rounds(self):
        lattice = Lattice(F(1), F(3, 2))
        self.assertEqual(lattice.index_of(F(4)), 2)
        self.assertEqual(lattice.index_of(F(-2)), -2)
        for t in (F(0), F(5, 4), F(3)):
            self.assertIs(type(lattice.index_of(t)), OffGrid)

    def test_unsupported_numbers(self):
        for bad in (0.5, True, "1/2", 1j, None):
            with self.assertRaises(UnsupportedInput):
                fit((0, bad))

    def test_rejected_structures(self):
        for bad in (lambda: Interval(1, 1), lambda: Interval(2, 1), lambda: RowData("r", ()), lambda: RowData("r", ((),)),
                    lambda: row([(0, 2)], [(1, 3)]), lambda: Lattice(F(1), F(1)), lambda: Lattice(F(-1), F(2)), lambda: Lattice(F(0), F(0)),
                    lambda: fit((1, 1)), lambda: fit((2, 1))):
            with self.assertRaises((ValueError, TypeError)):
                bad()

    def test_r2_3_skeleton_keeps_gaps_between_groups(self):
        made = skeleton(row([(0, 2)], [(3, 4)], [(4, 6)]))
        self.assertEqual([(b.kind, b.group_index, b.length) for b in made.blocks],
                         [("group", 0, 2), ("gap", None, 1), ("group", 1, 1), ("group", 2, 2)])
        self.assertEqual((made.chain.N, made.chain.cuts), (6, (2, 3, 4)))

    def test_sounds_may_overlap_inside_a_group(self):
        made = row([(0, 2), (1, 3)], [(3, 4)])
        self.assertEqual([(s.start, s.end) for s in made.spans], [(0, 3), (3, 4)])


class Limits(unittest.TestCase):
    """Direct calls of the core: exact types, exact borders."""

    def test_integers_become_fractions(self):
        made = fit((0, 2, 5))
        self.assertTrue(all(type(value) is F for value in (*made.points, *made.gaps, made.lattice.width, made.lattice.offset)))

    def test_refusals_name_their_reason(self):
        for call, kind, text in (
            (lambda: Lattice(F(0), F(0)), ValueError, "width is positive"), (lambda: Lattice(F(0), F(-1)), ValueError, "width is positive"),
            (lambda: Lattice(F(2), F(2)), ValueError, "canonical offset"), (lambda: RowData("r", (("sound",),)), UnsupportedInput, "is an Interval"),
        ):
            with self.assertRaisesRegex(kind, text):
                call()

    def test_a_row_with_one_group(self):
        made = skeleton(row([(3, 5)]))
        self.assertEqual((made.chain.N, made.chain.cuts, [b.kind for b in made.blocks]), (1, (), ["group"]))


class MasterExample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = run(COMPONENT, "fit-rows", FIXTURE)

    def points(self, name):
        return [r["t"] for r in rows(self.out, "boundaries") if r["set_id"] == name]

    def test_m_a1_boundaries(self):
        self.assertEqual(self.points("row2.G"), ["0", "2", "4"])
        self.assertEqual(self.points("row3.G"), ["4", "11/2", "7", "17/2", "10"])
        self.assertEqual(self.points("row2.S"), ["0", "3/2", "2", "7/2", "4"])
        self.assertEqual(self.points("row3.S"), ["4", "5", "11/2", "13/2", "7", "8", "17/2", "19/2", "10"])

    def test_m_a2_m_a3_lattices(self):
        self.assertEqual({r["lattice_id"]: (r["width"], r["offset"]) for r in rows(self.out, "lattices")}, {
            "row2.G": ("2", "0"), "row2.S": ("1/2", "0"), "row3.G": ("3/2", "1"), "row3.S": ("1/2", "0"),
        })

    def test_g_7_2_a_native_indices_and_multiples(self):
        def column(field, name, value):
            return [r[value] for r in rows(self.out, field) if r["set_id"] == name]
        self.assertEqual(column("memberships", "row2.G", "native_index"), [0, 1, 2])
        self.assertEqual(column("memberships", "row3.G", "native_index"), [2, 3, 4, 5, 6])
        self.assertEqual(column("gaps", "row2.G", "multiple"), [1, 1])
        self.assertEqual(column("gaps", "row2.S", "multiple"), [3, 1, 3, 1])
        self.assertEqual(column("gaps", "row3.G", "multiple"), [1, 1, 1, 1])
        self.assertEqual(column("gaps", "row3.S", "multiple"), [2, 1, 2, 1, 2, 1, 2, 1])

    def test_m_a4_skeletons(self):
        out = run(COMPONENT, "skeleton", {"rows": m.ROWS, "sounds": m.SOUNDS})
        self.assertEqual({r["chain_id"]: (r["n"], r["cuts"]) for r in rows(out, "chains")},
                         {"row2.skeleton": (2, [1]), "row3.skeleton": (4, [1, 2, 3])})

    def test_groups_rows_and_sounds_are_repeated_for_row1(self):
        self.assertEqual([len(rows(self.out, name)) for name in ("rows", "sounds", "groups")], [2, 12, 6])

    def test_m_prime_sound_end_5_4(self):
        sounds = m.sounds("row2", [("0", "5/4"), ("5/4", "2")], m.ROW2[1]) + m.sounds("row3", *m.ROW3)
        out = run(COMPONENT, "fit-rows", dict(FIXTURE, sounds=sounds))
        widths = {r["lattice_id"]: r["width"] for r in rows(out, "lattices")}
        self.assertEqual((widths["row2.S"], widths["row2.G"]), ("1/4", "2"))

    def test_gap_in_group_leaves_the_span(self):
        sounds = m.sounds("row2", [("0", "1/2"), ("3/2", "2")], m.ROW2[1]) + m.sounds("row3", *m.ROW3)
        out = run(COMPONENT, "fit-rows", dict(FIXTURE, sounds=sounds))
        self.assertEqual(rows(out, "groups")[0], {"row_id": "row2", "group_index": 0, "span_start": "0", "span_end": "2"})

    def test_g_7_3_s1_s2_offsets(self):
        for by, offsets in ((4, ("0", "1/2")), (-3, ("1", "1"))):
            out = run(COMPONENT, "fit-rows", dict(FIXTURE, sounds=m.shifted(m.SOUNDS, by), modes=["G"]))
            self.assertEqual(tuple(r["offset"] for r in rows(out, "lattices")), offsets)


class Requests(unittest.TestCase):
    def test_n_2_unconstrained_is_an_answer(self):
        out = run(COMPONENT, "fit-set", {"sets": [
            {"set_id": "none", "mode": "given", "points": []}, {"set_id": "one", "mode": "given", "points": [F(0)]},
        ]})
        self.assertEqual([(r["status"], r["reason"]) for r in rows(out, "fits")], [("unconstrained", "fewer than 2 boundary points")] * 2)

    def test_n_3_float_is_refused_with_its_place(self):
        from machine_component.testing import request_bytes
        data = request_bytes(COMPONENT, "fit-rows", FIXTURE)
        for bad in (b'"start":0.5', b'"start":"0.5"', b'"start":1'):
            out = run(COMPONENT, "fit-rows", data.replace(b'"start":"3/2"', bad, 1))
            self.assertEqual(out.status, "input-refusal")
            self.assertTrue(problems(out)[0][0].startswith("/payload/sounds/1/start") or "/payload" in problems(out)[0][0])

    def refused(self, command, fields, text):
        out = run(COMPONENT, command, fields)
        self.assertEqual(out.status, "input-refusal")
        self.assertIn(text, problems(out)[0][1])

    def test_e_malformed_requests(self):
        bad = [dict(m.SOUNDS[0], group_index=2), *m.SOUNDS[1:]]
        self.refused("fit-rows", dict(FIXTURE, sounds=bad), "indices are not")
        self.refused("fit-rows", dict(FIXTURE, modes=["G", "G"]), "once each")
        self.refused("fit-rows", dict(FIXTURE, modes=["X"]), "once each")
        self.refused("fit-rows", dict(FIXTURE, rows=m.ROWS + [{"row_id": "row4", "phase": "B"}]), "no sounds")
        self.refused("fit-rows", dict(FIXTURE, sounds=m.sounds("row2", [("0", "2")], [("1", "3")]) + m.sounds("row3", *m.ROW3)), "do not overlap")
        self.refused("fit-rows", dict(FIXTURE, sounds=m.SOUNDS + m.sounds("row9", [("0", "1")])), "missing-reference")
        self.refused("fit-set", {"sets": [{"set_id": "s", "mode": "given", "points": [F(1), F(0)]}]}, "increasing")
        self.refused("skeleton", {"rows": [dict(r, phase="A") for r in m.ROWS], "sounds": m.SOUNDS}, "one row has each phase")

    def test_length_of_an_identifier(self):
        for length, status in ((62, "success"), (63, "input-refusal")):
            out = run(COMPONENT, "fit-rows", {"rows": [{"row_id": "r" * length, "phase": "A"}], "sounds": m.sounds("r" * length, [("0", "1")]), "modes": ["G"]})
            self.assertEqual(out.status, status)

    def test_unknown_command(self):
        from machine_component import handle
        self.assertEqual(handle(COMPONENT, "fits", b"{}").status, "input-refusal")


class Supplied(unittest.TestCase):
    """Assignment 78: each supplied cell or row changed alone. No change may break the program inside."""

    def test_sweep_one_cell_at_a_time(self):
        """A point that moves gives another fit, and no source states the old one. Names and modes are free."""

        fields = {"rows": m.ROWS, "sounds": m.SOUNDS, "modes": ["G", "S"]}
        self.assertEqual(sweep(COMPONENT, "fit-rows", fields), ({"modes", "rows.phase", "sounds -row", "sounds.end", "sounds.start"}, []))
        self.assertEqual(sweep(COMPONENT, "skeleton", {"rows": m.ROWS, "sounds": m.SOUNDS}), ({"sounds -row", "sounds.end", "sounds.start"}, []))
        self.assertEqual(sweep(COMPONENT, "fit-set", {"sets": [{"set_id": "s", "mode": "given", "points": [F(0), F(2), F(4)]}]}), ({"sets.mode", "sets.points", "sets.set_id"}, []))


class Verification(unittest.TestCase):
    def test_each_check_accepts_the_answer_and_refuses_damage(self):
        def put(field, index, **cells):
            return lambda fields: fields[field][index].update(cells)
        self.assertEqual(undetected(COMPONENT, "fit-rows", FIXTURE, [
            ("P02.V2", put("boundaries", 0, t=F(1, 7))), ("P02.V3", put("memberships", 1, native_index=9)),
            ("P02.V3", put("lattices", 0, offset=F(1, 3))), ("P02.V4", put("gaps", 0, multiple=2)),
            ("P02.V4", put("gaps", 1, gap=F(9))), ("P02.V5", put("lattices", 0, width=F(5, 3))),
            ("P02.V6", put("lattices", 0, offset=F(2))), ("P02.V7", put("groups", 0, span_end=F(3))),
        ]), [])
        self.assertEqual(undetected(COMPONENT, "skeleton", {"rows": m.ROWS, "sounds": m.SOUNDS}, [
            ("P02.V8", put("blocks", 0, length=2)), ("P02.V8", put("chains", 0, cuts=(1, 2))),
            ("P02.V8", put("blocks", 0, kind="gap")), ("P02.V8", lambda f: f["blocks"].pop()),
        ]), [])

    def test_v4_notices_a_width_that_is_not_the_coarsest(self):
        def halved(fields):
            for name in ("lattices", "gaps", "memberships"):
                for item in fields[name]:
                    if item.get("set_id", item.get("lattice_id")) == "row2.G":
                        item.update({k: v / 2 if k == "width" else v * 2 for k, v in item.items() if k in ("width", "multiple", "native_index")})
        self.assertEqual(undetected(COMPONENT, "fit-rows", FIXTURE, [("P02.V4", halved)]), [])

    def test_v1_is_about_the_request(self):
        class Wrong:
            def rows(self, _name):
                return [{"start": F(1), "end": F(1)}]
        self.assertFalse(COMPONENT.checks["P02.V1"](Wrong(), {}))

    def test_checks_accept_every_right_answer(self):
        one = {"rows": [m.ROWS[0]], "sounds": m.sounds("row2", [("0", "1")], [("2", "3")])}
        for modes in (["G"], ["S"], ["G", "S"]):
            self.assertEqual(undetected(COMPONENT, "fit-rows", dict(one, modes=modes), []), [])

    def test_v8_refuses_two_neighbouring_gap_blocks(self):
        def split(fields):
            at = next(k for k, row in enumerate(fields["blocks"]) if row["kind"] == "gap")
            gap = fields["blocks"][at]
            after = [dict(row, block_index=row["block_index"] + 1) for row in fields["blocks"][at + 1:]]
            fields["blocks"][at:] = [dict(gap, length=1), dict(gap, length=gap["length"] - 1, block_index=gap["block_index"] + 1), *after]
            fields["chains"][0]["cuts"] = (1, 2, 3)
        wide = {"rows": [m.ROWS[0]], "sounds": m.sounds("row2", [("0", "1")], [("3", "4")])}
        self.assertEqual(undetected(COMPONENT, "skeleton", wide, [("P02.V8", split)]), [])

    def test_declared_columns_are_those_of_the_readme(self):
        self.assertEqual(undeclared("p02", __file__), [])

    def test_request_rows_are_sorted_before_the_mathematics(self):
        _request, one = answer(COMPONENT, "fit-rows", FIXTURE)
        _request, two = answer(COMPONENT, "fit-rows", {"rows": m.ROWS[::-1], "sounds": m.SOUNDS[::-1], "modes": ["S", "G"]})
        self.assertEqual(one["fits"], two["fits"])


if __name__ == "__main__":
    unittest.main()
