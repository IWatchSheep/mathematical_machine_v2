"""Fixture M and its named variants, as rows. README §G.7.1, §G.7.3, §G.8, §F.5.1.

Supplied data only. Every expected answer stands in the tests, not here.
"""

from fractions import Fraction as F


def sounds(row_id, *groups):
    """``groups``: one list of (start, end) pairs for each group."""

    return [
        {"row_id": row_id, "group_index": g, "sound_index": s, "start": F(a), "end": F(b)}
        for g, group in enumerate(groups) for s, (a, b) in enumerate(group)
    ]


ROWS = [{"row_id": "row2", "phase": "A"}, {"row_id": "row3", "phase": "B"}]
ROW2 = [[("0", "3/2"), ("3/2", "2")], [("2", "7/2"), ("7/2", "4")]]
ROW3 = [
    [("4", "5"), ("5", "11/2")], [("11/2", "13/2"), ("13/2", "7")],
    [("7", "8"), ("8", "17/2")], [("17/2", "19/2"), ("19/2", "10")],
]
SOUNDS = sounds("row2", *ROW2) + sounds("row3", *ROW3)
PIECE = {"piece_id": "piece", "span_start": F(0), "span_end": F(13), "terminal_end": F(13)}
COMPOSITION = [2, 2, 2]

STATES = ["A", "A1", "M", "B1", "B2", "B3", "B"]
EDGES = [("A", "A1"), ("A1", "M"), ("M", "B1"), ("B1", "B2"), ("B2", "B3"), ("B3", "B"), ("B", "B3")]
PATH = ["A", "A1", "M", "B1", "B2", "B3", "B"]
STEP_GROUPS = [("row2", 0), ("row2", 1), ("row3", 0), ("row3", 1), ("row3", 2), ("row3", 3)]

CATALOGUE = {
    "E1": ("completed", "success", "affine"),
    "E2": ("completed", "success", "non-affine"),
    "E3": ("completed", "disappointment", "affine"),
    "E4": ("completed", "disappointment", "non-affine"),
}
COMPLEMENTS = [("completed", "incomplete"), ("success", "disappointment"), ("affine", "non-affine")]
IMPLICATIONS = [
    ("success-affine", ["success"], ["affine"]), ("affine-success", ["affine"], ["success"]),
    ("incomplete-success", ["incomplete"], ["success"]),
]


def shifted(rows, by):
    """Every time moved by one constant. Used for S-1 and S-2."""

    return [dict(row, start=row["start"] + by, end=row["end"] + by) for row in rows]


def story(path=PATH, step_groups=None):
    """The journey tables of one path."""

    groups = STEP_GROUPS[:len(path) - 1] if step_groups is None else step_groups
    return {
        "states": [{"state": s} for s in STATES],
        "edges": [{"from_state": a, "to_state": b} for a, b in EDGES],
        "goals": [{"state": "B"}],
        "path": [{"step_index": k, "state": s} for k, s in enumerate(path)],
        "step_groups": [{"step": k + 1, "row_id": r, "group_index": g} for k, (r, g) in enumerate(groups)],
    }
