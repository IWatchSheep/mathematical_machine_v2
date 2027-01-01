"""PROJECT-07 tests, named by the IDs of README §F.5, §G.5.7, §G.7, §G.8."""

import unittest
from fractions import Fraction as F
from itertools import product

from machine_component.testing import problems, rows, run, sweep, undeclared, undetected
from master_example import m
from project07_journeys import Phase, StoryGraph, check_spans, check_terminal, episode, journey
from project07_journeys.component import COMPONENT

ENDS = {("row2", 0): ("A", 0, 4), ("row2", 1): ("A", 4, 8), ("row3", 0): ("B", 8, 11), ("row3", 1): ("B", 11, 14), ("row3", 2): ("B", 14, 17), ("row3", 3): ("B", 17, 20)}
SPANS = [
    {"row_id": r, "group_index": g, "phase": p, "span_start": F(a, 2), "span_end": F(b, 2), "start_abs": a, "end_abs": b, "start_piece": a, "end_piece": b}
    for (r, g), (p, a, b) in ENDS.items()
]
VALID = {"status": "valid", "finish": F(10), "finish_abs": 20, "terminal_start": F(10), "terminal_end": F(13), "start_abs": 20, "end_abs": 26, "start_piece": 20, "end_piece": 26, "n1": 6}


def request(path=m.PATH, groups=None, terminal=VALID, parts=(2, 2, 2)):
    sums = [sum(parts[:j]) for j in range(len(parts) + 1)] if parts else []
    fields = dict(m.story(path, groups), group_spans=[dict(row) for row in SPANS])
    if terminal:
        fields["terminal"] = [dict(terminal)]
    if parts:
        fields["curve"] = [{"curve_id": "terminal", "n1": sums[-1], "composition": list(parts)}]
        fields["knots"] = [{"curve_id": "terminal", "j": j, "column": c, "height": F(j, len(parts))} for j, c in enumerate(sums)]
    return fields


class Mathematics(unittest.TestCase):
    def test_04a_m1_status_for_every_short_path(self):
        graph = StoryGraph(frozenset("abg"), frozenset((x, y) for x in "abg" for y in "abg"))
        for length in range(1, 6):
            for path in product("abg", repeat=length):
                made = journey(graph, path, {"g"})
                first = "".join(path).find("g")
                expected = "not-arrived" if first < 0 else "main-journey" if first == length - 1 else "not-first-arrival"
                self.assertEqual((made.status, made.first_arrival, made.last), (expected, None if first < 0 else first, length - 1))

    def test_04_def_1_1_bad_graphs(self):
        with self.assertRaises(ValueError):
            StoryGraph(frozenset(), frozenset())
        with self.assertRaises(ValueError):
            StoryGraph(frozenset("a"), frozenset({("a", "b")}))


class Limits(unittest.TestCase):
    """Direct calls of the core, which the tables already guard."""

    def test_journey_arguments(self):
        graph = StoryGraph(frozenset("ab"), frozenset({("a", "b")}))
        for path, goals, text in (([], {"b"}, "at least its first state"), (["a"], set(), "non-empty set"), (["a"], {"z"}, "non-empty set"), (["z"], {"b"}, "unknown state z")):
            with self.assertRaisesRegex(ValueError, text):
                journey(graph, path, goals)
        self.assertEqual(journey(graph, ["b"], {"a", "b"}).status, "main-journey")

    def test_episode_arguments(self):
        found = (Phase(1, "A", 0, 4), Phase(2, "B", 4, 6))
        self.assertEqual(episode(found, 6, 3, [0, 1, 3]).skeleton.cuts, (4, 6))
        for columns in ([1, 3], [0, 2], [0, 3, 2, 3], [0, 2, 2, 3]):
            with self.assertRaisesRegex(ValueError, "do not rise"):
                episode(found, 6, 3, columns)


class MasterExample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = run(COMPONENT, "journey", request())

    def test_m_f1_journey(self):
        self.assertEqual(rows(self.out, "journey"), [{"journey_id": "journey", "status": "main-journey", "first_arrival_index": 6, "last_index": 6, "episode_status": "produced"}])

    def test_m_f2_phases(self):
        self.assertEqual([(r["step"], r["phase"], r["start_abs"], r["end_abs"]) for r in rows(self.out, "phases")],
                         [(1, "A", 0, 4), (2, "A", 4, 8), (3, "B", 8, 11), (4, "B", 11, 14), (5, "B", 14, 17), (6, "B", 17, 20)])
        row = rows(self.out, "episode")[0]
        self.assertEqual((row["n2"], row["n3"], row["n1"]), (8, 12, 6))

    def test_m_f3_terminal_journey(self):
        self.assertEqual([(r["level"], r["knot_term"], r["knot_abs"]) for r in rows(self.out, "terminal_steps")], [(0, 0, 20), (1, 2, 22), (2, 4, 24), (3, 6, 26)])

    def test_m_f4_skeleton(self):
        self.assertEqual(rows(self.out, "chains"), [{"chain_id": "skeleton", "n": 26, "cuts": [8, 20]}])


class Variants(unittest.TestCase):
    def status(self, **change):
        out = run(COMPONENT, "journey", request(**change))
        self.assertEqual(out.status, "success", out.message)
        return out, rows(out, "journey")[0]

    def test_n_6_not_first_arrival(self):
        out, row = self.status(path=m.PATH + ["B3", "B"], groups=m.STEP_GROUPS)
        self.assertEqual((row["status"], row["first_arrival_index"], row["last_index"], row["episode_status"]), ("not-first-arrival", 6, 8, "journey-not-main"))
        self.assertEqual([r["state"] for r in rows(out, "prefix")], m.PATH)
        self.assertEqual(len(rows(out, "phases")), 6)
        self.assertIsNone(rows(out, "episode"))

    def test_n_11_not_arrived(self):
        out, row = self.status(path=m.PATH[:4])
        self.assertEqual((row["status"], row["last_index"], row["episode_status"]), ("not-arrived", 3, "not-arrived"))
        self.assertNotIn("first_arrival_index", row)
        for name in ("episode", "terminal_steps", "chains", "prefix"):
            self.assertIsNone(rows(out, name))

    def test_terminal_absent_or_not_valid(self):
        _out, row = self.status(terminal=None, parts=None)
        self.assertEqual(row["episode_status"], "no-terminal-supplied")
        off = {"status": "off-grid", "finish": F(10), "finish_abs": 20, "terminal_start": F(10), "terminal_end": F(53, 4), "reason": "x"}
        _out, row = self.status(terminal=off, parts=None)
        self.assertEqual((row["status"], row["episode_status"]), ("main-journey", "terminal-not-valid"))

    def refused(self, text, fields):
        out = run(COMPONENT, "journey", fields)
        self.assertEqual(out.status, "input-refusal")
        self.assertIn(text, problems(out)[0][1])

    def test_n_7_missing_edge(self):
        self.refused("no edge A -> M", request(path=["A", "M", "B1", "B2", "B3", "B"]))

    def test_e_malformed(self):
        self.refused("needs one group", request(groups=m.STEP_GROUPS[:5]))
        self.refused("after a phase B step", request(groups=[("row3", 0), *m.STEP_GROUPS[1:]]))
        self.refused("does not start where", request(groups=[("row2", 0), ("row2", 0), *m.STEP_GROUPS[2:]]))
        self.refused("not on Row 1", request(groups=[("row9", 0), *m.STEP_GROUPS[1:]]))
        self.refused("needs its curve", request(parts=None))
        self.refused("not a composition of the terminal", request(parts=(2, 2)))
        wrong = request()
        wrong["knots"][1]["column"] = 3
        self.refused("partial sums", wrong)
        gap = request()
        gap["path"][3]["step_index"] = 9
        self.refused("0, 1, 2", gap)
        self.refused("missing-reference", dict(request(), goals=[{"state": "Z"}]))
        self.refused("cardinality", dict(request(), goals=[]))

    def test_main_journey_needs_both_phases(self):
        fields = request(path=["B3", "B"], groups=[("row3", 3)])
        self.refused("each phase", fields)

    def test_last_step_must_end_at_the_finish(self):
        fields = dict(request(path=["M", "B1", "B2", "B3", "B"], groups=[("row2", 1), ("row3", 0), ("row3", 1), ("row3", 2)]))
        self.refused("does not end at the finish", fields)


class Supplied(unittest.TestCase):
    """D77-01: the routed rows agree with each other before an episode is computed."""

    def refused(self, text, location, fields):
        out = run(COMPONENT, "journey", fields)
        self.assertEqual((out.status, problems(out)[0][0]), ("input-refusal", location), out.message)
        self.assertIn(text, problems(out)[0][1])

    def changed(self, field, index, **cells):
        fields = request()
        fields[field][index].update(cells)
        return fields

    def test_the_reviewers_three_probes(self):
        self.refused("height is not its level", "/payload/curve/terminal", self.changed("knots", 1, height=F(1, 2)))
        self.refused("terminal times and absolute indices", "/payload/terminal", self.changed("terminal", 0, end_abs=25))
        self.refused("not one column scale", "/payload/group_spans", self.changed("group_spans", 0, span_end=F(1)))

    def test_group_spans(self):
        for index, cells, text in (
            (2, {"end_abs": 8, "span_end": F(4)}, "not a positive span"), (3, {"start_abs": 10}, "not one column scale"), (3, {"end_piece": 15}, "one piece start"),
            (1, {"phase": "B"}, "two phases"), (1, {"group_index": 2}, "are not 0, 1, 2"), (1, {"start_abs": 3, "start_piece": 3, "span_start": F(3, 2)}, "overlap"),
        ):
            self.refused(text, "/payload/group_spans", self.changed("group_spans", index, **cells))
        early = request()
        for row in early["group_spans"]:
            row.update(start_piece=row["start_piece"] - 1, end_piece=row["end_piece"] - 1)
        self.refused("one piece start", "/payload/group_spans", early)
        other = request()
        for row in other["group_spans"]:
            row.update(start_abs=row["start_abs"] + 1, end_abs=row["end_abs"] + 1)
        self.refused("line 0 of Row 1", "/payload/group_spans", other)
        lost = request()
        del lost["group_spans"][0]
        self.refused("are not 0, 1, 2", "/payload/group_spans", lost)
        extra = request()
        extra["group_spans"].append(dict(SPANS[5], group_index=4))
        self.refused("overlap", "/payload/group_spans", extra)

    def test_one_wrong_field_of_a_valid_terminal(self):
        for cells, text in (
            ({"finish": F(21, 2)}, "two different lines"), ({"finish_abs": 21}, "two different lines"), ({"terminal_start": F(21, 2)}, "valid contradicts the terminal start"),
            ({"terminal_end": F(53, 4)}, "contradicts the place"), ({"terminal_end": F(9)}, "contradicts the order"), ({"terminal_end": F(27, 2)}, "not one column scale"),
            ({"start_abs": 19}, "not one column scale"), ({"start_piece": 19}, "counted from the piece start"), ({"end_piece": 25}, "counted from the piece start"),
            ({"n1": 7}, "number of columns"), ({"end_abs": 25, "end_piece": 25, "n1": 5}, "not one column scale"),
        ):
            self.refused(text, "/payload/terminal", self.changed("terminal", 0, **cells))

    def test_the_other_statuses(self):
        """Each status as PROJECT-04 reports it, and the same row under every other status."""

        base = {"finish": F(10), "finish_abs": 20, "terminal_start": F(10), "reason": "x"}
        right = {
            "absent": {"finish": F(10), "finish_abs": 20, "reason": "x"}, "not-at-finish": dict(base, terminal_start=F(21, 2), terminal_end=F(13)),
            "off-grid": dict(base, terminal_end=F(53, 4)), "invalid-span": dict(base, terminal_end=F(10), start_abs=20, end_abs=20), "outside-piece": dict(base, terminal_end=F(14)),
        }
        for status, row in right.items():
            out = run(COMPONENT, "journey", request(terminal=dict(row, status=status), parts=None))
            self.assertEqual((out.status, rows(out, "journey")[0]["episode_status"]), ("success", "terminal-not-valid"))
            for other in {"valid", *right} - {status}:
                out = run(COMPONENT, "journey", request(terminal=dict(row, status=other), parts=None))
                self.assertEqual(out.status, "input-refusal", (status, other))
        self.refused("without a valid terminal", "/payload/curve/terminal", request(terminal=dict(right["absent"], status="absent")))
        self.refused("without a valid terminal", "/payload/curve/terminal", request(terminal=None))

    def test_a_start_off_the_finish_says_nothing_about_the_end(self):
        """PROJECT-04 gives the first reason only: the end may then lie anywhere."""

        for end in (F(53, 4), F(1)):
            row = {"status": "not-at-finish", "finish": F(10), "finish_abs": 20, "terminal_start": F(21, 2), "terminal_end": end, "reason": "x"}
            self.assertEqual(run(COMPONENT, "journey", request(terminal=row, parts=None)).status, "success")

    def test_a_scale_whose_first_line_is_not_time_0(self):
        """Every time an eighth later: the first line is 1/8, a quarter of a column."""

        def later(by, **more):
            fields = request(**more)
            for row in fields["group_spans"] + fields["terminal"]:
                row.update({key: value + by for key, value in row.items() if key in ("span_start", "span_end", "finish", "terminal_start", "terminal_end")})
            return fields
        self.assertEqual(run(COMPONENT, "journey", later(F(1, 8))).status, "success")
        for by in (F(1, 2), F(-1, 8)):
            self.refused("line 0 of Row 1", "/payload/group_spans", later(by))

    def test_the_checks_themselves(self):
        """What the trusted rules refuse before them. The functions may be called without those rules."""

        for cells in ({"span_end": F(0)}, {"end_abs": 0}, {"span_end": F(0), "end_abs": 0}):
            with self.assertRaisesRegex(ValueError, "not a positive span"):
                check_spans([dict(SPANS[0], **cells)])
        scale = check_spans(SPANS)
        row = request()["terminal"][0]
        check_terminal(row, scale)
        before = {key: value - 21 if key in ("finish_abs", "start_abs", "end_abs", "start_piece", "end_piece") else value - F(21, 2) if type(value) is F else value for key, value in row.items()}
        with self.assertRaisesRegex(ValueError, "counted from the piece start"):
            check_terminal(before, scale)

    def test_a_status_requires_its_columns(self):
        """`when` rules decided by a key column; the accepted sorter does not judge those."""

        for column in ("terminal_start", "terminal_end", "start_abs", "end_abs", "start_piece", "end_piece", "n1"):
            fields = request()
            del fields["terminal"][0][column]
            self.refused("condition: status is valid", "/payload/TerminalSpan/" + column, fields)
        self.refused("condition: status is valid", "/payload/TerminalSpan/reason", self.changed("terminal", 0, reason="x"))

    def test_curve_and_knots(self):
        for field, index, cells, text in (
            ("curve", 0, {"composition": [1, 2, 3]}, "partial sums"), ("curve", 0, {"n1": 5}, "not a composition"), ("knots", 1, {"column": 3}, "partial sums"),
            ("knots", 1, {"j": 4}, "partial sums"), ("knots", 3, {"height": F(0)}, "not its level"),
        ):
            self.refused(text, "/payload/curve/terminal", self.changed(field, index, **cells))
        fields = request()
        del fields["knots"][2]
        self.refused("partial sums", "/payload/curve/terminal", fields)
        fields = request()
        del fields["curve"]
        self.assertEqual(run(COMPONENT, "journey", fields).status, "input-refusal")

    def test_rows_of_two_documents(self):
        """§G.6 I-06 and I-07: one producer document for spans and terminal, one for curve and knots."""

        def source(k, table, key, sha, role, source_table=None):
            return {"ref_id": "s%d" % k, "derived_table": table, "derived_key": key, "role": role, "origin": "upstream", "source_document_sha256": sha * 64,
                    "source_run": "a" * 32, "source_table": source_table or table, "source_key": key}
        def fields(**wrong):
            made = request()
            refs = [source(k, "GroupSpan", [{"column": "row_id", "text": r["row_id"]}, {"column": "group_index", "int": r["group_index"]}], "1", "group_span") for k, r in enumerate(SPANS)]
            refs.append(source(10, "TerminalSpan", [{"column": "status", "text": "valid"}], "1", "terminal_span"))
            refs.append(source(11, "Curve", [{"column": "curve_id", "text": "terminal"}], "2", "terminal_curve"))
            refs += [source(12 + j, "Knot", [{"column": "curve_id", "text": "terminal"}, {"column": "j", "int": j}], "2", "terminal_curve") for j in range(4)]
            for index, change in wrong.items():
                refs[int(index[1:])] = dict(refs[int(index[1:])], **change)
            return dict(made, sources=refs)
        self.assertEqual(run(COMPONENT, "journey", fields()).status, "success")
        for index, change, text in (
            ("r6", {"source_document_sha256": "3" * 64}, "do not come from one document"), ("r8", {"source_document_sha256": "1" * 64}, "do not come from one document"),
            ("r0", {"source_run": "b" * 32}, "do not come from one document"), ("r7", {"role": "curve"}, "another table or role"), ("r2", {"source_table": "Group"}, "another table or role"),
        ):
            self.refused(text, "/payload/sources", fields(**{index: change}))
        lost = fields()
        del lost["sources"][0]
        self.refused("do not come from one document", "/payload/sources", lost)

    def test_sweep_one_cell_at_a_time(self):
        """Free alone: an edge that the path does not use, and the last state of a path that goes on after its arrival."""

        self.assertEqual(sweep(COMPONENT, "journey", request()), ({"edges -row"}, []))
        accepted, broken = sweep(COMPONENT, "journey", request(path=m.PATH + ["B3", "B"], groups=m.STEP_GROUPS))
        self.assertEqual((accepted, broken), ({"path -row"}, []))


class Verification(unittest.TestCase):
    def test_each_check_refuses_damage(self):
        def put(field, index, **cells):
            return lambda fields: fields[field][index].update(cells)
        self.assertEqual(undetected(COMPONENT, "journey", request(), [
            ("P07.V1", lambda f: f["edges"].pop(0)), ("P07.V1", put("goals", 0, state="A")), ("P07.V2", put("journey", 0, status="not-first-arrival")),
            ("P07.V2", put("journey", 0, first_arrival_index=5)), ("P07.V3", put("phases", 0, phase="B")), ("P07.V3", put("phases", 2, start_abs=9)),
            ("P07.V3", lambda f: f["phases"].pop()), ("P07.V4", put("terminal_steps", 1, knot_abs=23)), ("P07.V4", put("terminal_steps", 1, knot_term=3)),
            ("P07.V5", put("episode", 0, n2=9)), ("P07.V5", put("chains", 0, cuts=(8, 19))), ("P07.V6", put("journey", 0, episode_status="not-arrived")),
            ("P07.V6", lambda f: f.pop("episode")),
        ]), [])
        self.assertEqual(undetected(COMPONENT, "journey", request(path=m.PATH + ["B3", "B"], groups=m.STEP_GROUPS), [
            ("P07.V2", lambda f: f["prefix"].pop()),
        ]), [])

    def test_checks_accept_every_right_answer(self):
        """A piece that starts at column 3, half a time unit per column, and a path that ends in phase A."""

        moved = request()
        for row in moved["group_spans"] + moved["terminal"]:
            row.update({key: value + 3 for key, value in row.items() if key in ("start_abs", "end_abs", "finish_abs")})
            row.update({key: value + F(3, 2) for key, value in row.items() if key in ("span_start", "span_end", "finish", "terminal_start", "terminal_end")})
        self.assertEqual(undetected(COMPONENT, "journey", moved, []), [])
        self.assertEqual(undetected(COMPONENT, "journey", request(path=m.PATH[:2], groups=m.STEP_GROUPS[:1]), []), [])

    def test_v1_looks_at_the_last_step(self):
        last = {"from_state": m.PATH[-2], "to_state": m.PATH[-1]}
        self.assertEqual(undetected(COMPONENT, "journey", request(), [
            ("P07.V1", lambda f: f.update(edges=[row for row in f["edges"] if row != last])),
        ]), [])

    def test_declared_columns_are_those_of_the_readme(self):
        self.assertEqual(undeclared("p07", __file__), [])


if __name__ == "__main__":
    unittest.main()
