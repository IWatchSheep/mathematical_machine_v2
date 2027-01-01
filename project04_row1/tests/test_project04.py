"""PROJECT-04 tests, named by the IDs of README §F.5, §G.5.4, §G.7, §G.8."""

import unittest
from fractions import Fraction as F
from itertools import product

from machine_component.testing import problems, rows, run, sweep, undeclared, undetected
from master_example import m
from project02_uniform_fitting import FitMode, Lattice, OffGrid
from project04_row1 import COLUMN_LIMIT, Piece, build_row1, terminal
from project04_row1.component import COMPONENT


def spans(sounds):
    found = {}
    for s in sounds:
        found.setdefault((s["row_id"], s["group_index"]), []).append(s)
    return [{"row_id": r, "group_index": g, "span_start": min(s["start"] for s in v), "span_end": max(s["end"] for s in v)} for (r, g), v in found.items()]


def request(sounds=m.SOUNDS, mode="G", width="1/2", offset="0", **piece):
    return {
        "lattice": [{"lattice_id": "m1", "width": F(width), "offset": F(offset)}], "fit_mode": mode, "rows": m.ROWS,
        "sounds": sounds, "groups": spans(sounds), "piece": [dict(m.PIECE, **piece)],
    }


def shifted(by, offset="0"):
    return request(m.shifted(m.SOUNDS, by), offset=offset, span_start=F(0) + by, span_end=F(13) + by, terminal_end=F(13) + by)


class Mathematics(unittest.TestCase):
    def test_terminal_status_against_its_definitions(self):
        """Every status from its own condition, over a grid of spans."""

        lattice, seen = Lattice(F(0), F(1, 2)), set()
        for start, end in product([None, F(2), F(5, 2), F(9, 4)], [None, *[F(k, 4) for k in range(0, 26)]]):
            made = terminal(lattice, Piece(0, 5, None, start, end), F(2))
            seen.add(made.status)
            begin = F(2) if start is None else start
            if end is None:
                expected = "absent"
            elif begin != 2:
                expected = "not-at-finish"
            elif (2 * end).denominator != 1:
                expected = "off-grid"
            elif end <= 2:
                expected = "invalid-span"
            else:
                expected = "outside-piece" if end > 5 else "valid"
            self.assertEqual(made.status, expected, (start, end))
            self.assertEqual(made.n1, (end - 2) * 2 if expected == "valid" else None)
        self.assertEqual(len(seen), 6)

    def test_columns_cover_the_piece_without_gap(self):
        from project02_uniform_fitting import Interval, RowData
        for offset, width in ((F(0), F(1)), (F(1, 3), F(1, 2)), (F(1, 4), F(3, 4))):
            lattice, a = Lattice(offset, width), offset - 4 * width
            row = RowData("b", ((Interval(a, a + width),),))
            made = build_row1(lattice, FitMode.G, ((row, "B"),), Piece(a, a + 7 * width))
            columns = list(made.columns())
            self.assertEqual((len(columns), columns[0][2], columns[-1][3]), (7, a, a + 7 * width))
            self.assertEqual([c[0] for c in columns], list(range(7)))
            self.assertEqual([c[1] for c in columns], list(range(-4, 3)))

    def test_unsupported_size(self):
        out = run(COMPONENT, "row1", request(span_end=F(COLUMN_LIMIT)))
        self.assertIn("unsupported size", problems(out)[0][1])


class Limits(unittest.TestCase):
    """Direct calls of the core: exact types, exact borders."""

    def setUp(self):
        from project02_uniform_fitting import Interval, RowData
        self.lattice = Lattice(F(0), F(1))
        self.row = RowData("b", ((Interval(1, 2),),))

    def build(self, piece, mode=FitMode.G, lattice=None, row=None):
        return build_row1(lattice or self.lattice, mode, ((row or self.row, "B"),), piece)

    def test_the_border_of_the_column_count(self):
        self.assertEqual((COLUMN_LIMIT, self.build(Piece(0, COLUMN_LIMIT)).column_count), (5000, 5000))
        with self.assertRaisesRegex(ValueError, "unsupported size"):
            self.build(Piece(0, COLUMN_LIMIT + 1))

    def test_exact_piece(self):
        self.assertTrue(all(type(value) is F for value in (Piece(0, 1).start, Piece(0, 1).end)))
        for end in (0, -1):
            with self.assertRaisesRegex(ValueError, "ends after it starts"):
                Piece(0, end)

    def test_types(self):
        for call in (lambda: self.build(Piece(0, 3), mode="G"), lambda: self.build(Piece(0, 3), lattice="l"), lambda: self.build(Piece(0, 3), row="row")):
            with self.assertRaises(TypeError):
                call()

    def test_a_sound_may_touch_both_ends_of_the_piece(self):
        made = self.build(Piece(1, 2))
        self.assertEqual([a.index for a in made.alignments], [1, 2, 1, 2])
        self.assertEqual(terminal(self.lattice, Piece(1, 2, None, None, 2), F(1)).status, "valid")
        for piece in (Piece(0, 1), Piece(2, 3)):
            with self.assertRaisesRegex(ValueError, "outside the piece"):
                self.build(piece)

    def test_a_terminal_before_the_piece_is_outside(self):
        self.assertEqual(terminal(self.lattice, Piece(1, 5, 0, None, 3), F(0)).status, "outside-piece")


class MasterExample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = run(COMPONENT, "row1", request())

    def aligned(self, out, kind, row_id, column="abs_index"):
        return [r[column] for r in rows(out, "alignments") if (r["kind"], r["row_id"]) == (kind, row_id) and r["status"] == "aligned"]

    def test_m_c1_columns(self):
        row = rows(self.out, "row1")[0]
        self.assertEqual((row["start_abs"], row["column_count"], row["fit_mode"]), (0, 26, "G"))
        self.assertEqual(len(rows(self.out, "columns")), 26)

    def test_m_c2_required_boundaries(self):
        self.assertEqual(self.aligned(self.out, "group", "row2"), [0, 4, 8])
        self.assertEqual(self.aligned(self.out, "group", "row3"), [8, 11, 14, 17, 20])
        self.assertTrue(all(r["required"] == (r["kind"] == "group") for r in rows(self.out, "alignments")))

    def test_m_c2s_sound_boundaries(self):
        self.assertEqual(self.aligned(self.out, "sound", "row2"), [0, 3, 4, 7, 8])
        self.assertEqual(self.aligned(self.out, "sound", "row3"), [8, 10, 11, 13, 14, 16, 17, 19, 20])

    def test_m_c3_m_c4_terminal(self):
        self.assertEqual(rows(self.out, "terminal"), [{
            "status": "valid", "finish": "10", "finish_abs": 20, "terminal_start": "10", "terminal_end": "13",
            "start_abs": 20, "end_abs": 26, "start_piece": 20, "end_piece": 26, "n1": 6,
        }])

    def test_m_c5_m_prime(self):
        sounds = m.sounds("row2", [("0", "5/4"), ("5/4", "2")], m.ROW2[1]) + m.sounds("row3", *m.ROW3)
        out = run(COMPONENT, "row1", request(sounds))
        off = [r for r in rows(out, "alignments") if r["status"] == "non-aligned"]
        self.assertEqual(off, [{"row_id": "row2", "kind": "sound", "boundary_index": 1, "t": "5/4", "required": False, "status": "non-aligned"}])
        self.assertEqual(rows(out, "row1")[0]["column_count"], 26)

    def test_gap_in_group_is_valid(self):
        sounds = m.sounds("row2", [("0", "1/2"), ("3/2", "2")], m.ROW2[1]) + m.sounds("row3", *m.ROW3)
        out = run(COMPONENT, "row1", request(sounds))
        self.assertEqual(self.aligned(out, "group", "row2"), [0, 4, 8])

    def test_s_fit_makes_sound_boundaries_required(self):
        out = run(COMPONENT, "row1", request(mode="S"))
        self.assertTrue(all(r["required"] == (r["kind"] == "sound") for r in rows(out, "alignments")))

    def test_g_7_3_s1_s2_absolute_and_piece_indices(self):
        plain = self.out
        for by, offset in ((4, 8), (-3, -6)):
            out = run(COMPONENT, "row1", shifted(by))
            self.assertEqual(rows(out, "row1")[0]["start_abs"], offset)
            for field, absolute, local in (("columns", "abs_index", "piece_index"), ("group_spans", "start_abs", "start_piece"), ("terminal", "end_abs", "end_piece")):
                for a, b in zip(rows(out, field), rows(plain, field)):
                    self.assertEqual((a[absolute] - b[absolute], a[local]), (offset, b[local]))
            self.assertEqual((rows(out, "row1")[0]["column_count"], rows(out, "terminal")[0]["n1"]), (26, 6))


class Terminals(unittest.TestCase):
    def status(self, **piece):
        out = run(COMPONENT, "row1", request(**piece))
        self.assertEqual(out.status, "success", out.message)
        return rows(out, "terminal")[0]

    def test_n_4_off_grid(self):
        row = self.status(terminal_end=F(53, 4))
        self.assertEqual(row["status"], "off-grid")
        self.assertNotIn("n1", row)

    def test_n_5a_invalid_span(self):
        row = self.status(terminal_end=F(10))
        self.assertEqual((row["status"], row["start_abs"], row["end_abs"]), ("invalid-span", 20, 20))

    def test_n_5b_not_at_finish(self):
        self.assertEqual(self.status(terminal_start=F(21, 2))["status"], "not-at-finish")

    def test_absent_and_outside_piece(self):
        self.assertEqual(self.status(terminal_end=None)["status"], "absent")
        self.assertEqual(self.status(terminal_end=F(14))["status"], "outside-piece")

    def test_a_given_finish_replaces_the_default(self):
        row = self.status(finish=F(11))
        self.assertEqual((row["finish"], row["n1"]), ("11", 4))

    def test_e_malformed(self):
        for change, text in (
            (dict(span_start=F(1, 4)), "not on a Row 1 column line"), (dict(finish=F(41, 4)), "not on a Row 1 column line"),
            (dict(span_end=F(9)), "outside the piece"), (dict(span_end=F(0)), "relation"),
        ):
            out = run(COMPONENT, "row1", request(**change))
            self.assertEqual(out.status, "input-refusal")
            self.assertIn(text, problems(out)[0][1])
        out = run(COMPONENT, "row1", request(width="1"))
        self.assertIn("required boundary", problems(out)[0][1])
        wrong = request()
        wrong["groups"][0]["span_end"] = F(3)
        self.assertIn("not the spans", problems(run(COMPONENT, "row1", wrong))[0][1])
        two = dict(request(), rows=[dict(r, phase="B") for r in m.ROWS])
        self.assertIn("exactly one phase-B row", problems(run(COMPONENT, "row1", two))[0][1])

    def test_gaps_in_the_numbering(self):
        for column in ("sound_index", "group_index"):
            wrong = request()
            last = max(row[column] for row in wrong["sounds"] if row["row_id"] == "row2")
            wrong["sounds"] = [dict(row, **{column: 5}) if row["row_id"] == "row2" and row[column] == last else row for row in wrong["sounds"]]
            out = run(COMPONENT, "row1", wrong)
            self.assertEqual(out.status, "input-refusal")
            if column == "sound_index":
                self.assertIn("indices are not", problems(out)[0][1])

    def test_an_off_grid_line_is_never_an_index(self):
        self.assertIs(type(Lattice(F(0), F(1, 2)).index_of(F(53, 4))), OffGrid)


class Supplied(unittest.TestCase):
    """Assignment 78: each supplied cell or row changed alone. No change may break the program inside."""

    def test_sweep_one_cell_at_a_time(self):
        """Width, offset, phases, and group spans cannot change alone: the sounds contradict them.

        An inner end of a sound may leave a gap, and the piece and the terminal
        may end elsewhere; each of these has a result of its own."""

        self.assertEqual(sweep(COMPONENT, "row1", request()), ({"lattice.lattice_id", "piece.piece_id", "piece.span_end", "piece.terminal_end", "sounds.end", "sounds.start"}, []))


class Verification(unittest.TestCase):
    def test_each_check_refuses_damage(self):
        def put(field, index, **cells):
            return lambda fields: fields[field][index].update(cells)
        self.assertEqual(undetected(COMPONENT, "row1", request(), [
            ("P04.V1", put("row1", 0, column_count=25)), ("P04.V1", lambda f: f["columns"].pop(3)), ("P04.V1", put("columns", 2, end=F(9))),
            ("P04.V2", put("alignments", 0, required=False)), ("P04.V3", put("alignments", 0, t=F(1))), ("P04.V3", put("alignments", 1, abs_index=5)),
            ("P04.V3", lambda f: f["alignments"].pop()), ("P04.V3", put("alignments", 4, status="non-aligned")),
            ("P04.V4", put("terminal", 0, finish=F(9))), ("P04.V4", put("terminal", 0, finish_abs=19)),
            ("P04.V5", put("columns", 0, piece_index=1)), ("P04.V5", put("group_spans", 0, start_piece=3)),
            ("P04.V6", put("terminal", 0, n1=5)), ("P04.V6", put("terminal", 0, status="off-grid")),
            ("P04.V7", put("columns", 0, sound="row2")),
        ]), [])

    def test_v6_refuses_every_wrong_status(self):
        for name in ("absent", "not-at-finish", "off-grid", "invalid-span", "outside-piece"):
            def damage(fields, name=name):
                fields["terminal"][0].update(status=name, n1=None)
            self.assertEqual(undetected(COMPONENT, "row1", request(), [("P04.V6", damage)]), [])

    def test_checks_accept_every_right_answer(self):
        prime = m.sounds("row2", [("0", "5/4"), ("5/4", "2")], m.ROW2[1]) + m.sounds("row3", *m.ROW3)
        quarter = dict(offset="1/4", span_start=F(1, 4), span_end=F(53, 4), terminal_end=F(53, 4))
        for fields in (request(m.shifted(prime, F(1, 4)), **quarter), request(finish=F(0)), shifted(F(1, 6), "1/6")):
            self.assertEqual(undetected(COMPONENT, "row1", fields, []), [])

    def test_v5_v6_on_the_terminal(self):
        self.assertEqual(undetected(COMPONENT, "row1", request(), [("P04.V5", lambda f: f["terminal"][0].update(start_piece=3))]), [])
        for change, n1 in ((dict(terminal_end=F(14)), 8), (dict(terminal_end=F(10)), 0), (dict(terminal_end=F(9)), -2), (dict(terminal_start=F(21, 2)), 5), (dict(terminal_end=F(53, 4)), F(13, 2))):
            def claimed(fields, n1=n1):
                fields["terminal"][0].update(status="valid", n1=n1, start_abs=20, end_abs=20 + n1)
            self.assertEqual(undetected(COMPONENT, "row1", request(**change), [("P04.V6", claimed)]), [])

    def test_declared_columns_are_those_of_the_readme(self):
        self.assertEqual(undeclared("p04", __file__, {"Row1.width", "Row1.offset"}), [])


if __name__ == "__main__":
    unittest.main()
