"""PROJECT-07 core: main journeys, terminal journeys, episodes.

Governing text: README 06 §7; 04 Defs 1.1-1.4; 04a M1, M3, M9; 05a P4, P7;
§F.3 PROJECT-07; §G.5.7. Step names S0..S5 are those of design/PSEUDOCODE.md.
A path is supplied, its phases are supplied, and a longer path is never
silently cut down to the main journey inside it.
"""

from dataclasses import dataclass
from fractions import Fraction

from project01_ordered_units import Chain, chain_from_composition


@dataclass(frozen=True)
class StoryGraph:
    """States are labels. 04 Definition 1.1."""

    states: frozenset
    edges: frozenset

    def __post_init__(self):
        if not self.states:
            raise ValueError("a story space has at least one state")
        if any(end not in self.states for edge in self.edges for end in edge):
            raise ValueError("an edge names an unknown state")


@dataclass(frozen=True)
class JourneyStatus:
    """main-journey, not-first-arrival, or not-arrived. All three are answers."""

    status: str
    first_arrival: int | None
    last: int

    @property
    def phased_steps(self):
        """The steps of the main journey in the path: up to the first arrival, or all."""
        return self.last if self.first_arrival is None else self.first_arrival


@dataclass(frozen=True)
class Phase:
    step: int
    phase: str
    start_abs: int
    end_abs: int


@dataclass(frozen=True)
class Episode:
    """(gamma, eta) and its three-block skeleton (n2, n3, N1). 05a P7."""

    n2: int
    n3: int
    n1: int
    skeleton: Chain
    terminal_steps: tuple


@dataclass(frozen=True)
class Scale:
    """What the group spans of one Row 1 determine: its lines and the start of the piece."""

    width: Fraction
    origin: Fraction
    start_abs: int

    def line(self, index):
        return self.origin + index * self.width

    def has(self, t):
        return ((t - self.origin) / self.width).denominator == 1


def check_spans(rows):
    """S0 — the routed GroupSpan rows are spans of one Row 1. 02 Def 2; §G.5.4; AR-14.

    Time and absolute index are one affine map with its origin in [0, width),
    and the piece index is the absolute index less one constant. Groups of one
    row have one phase, the indices 0, 1, 2, ..., and do not overlap.
    """

    by_row = {}
    for row in rows:
        by_row.setdefault(row["row_id"], []).append(row)
        if not (row["span_start"] < row["span_end"] and row["start_abs"] < row["end_abs"]):
            raise ValueError("group %s %d is not a positive span" % (row["row_id"], row["group_index"]))
    first = rows[0]
    width = Fraction(first["span_end"] - first["span_start"]) / (first["end_abs"] - first["start_abs"])
    scale = Scale(width, first["span_start"] - first["start_abs"] * width, first["start_abs"] - first["start_piece"])
    if not 0 <= scale.origin < width:
        raise ValueError("line 0 of Row 1 is not the first line at or after time 0")
    for row in rows:
        for time, index, local in (("span_start", "start_abs", "start_piece"), ("span_end", "end_abs", "end_piece")):
            if row[time] != scale.line(row[index]):
                raise ValueError("the times and absolute indices of the groups are not one column scale")
            if row[index] - row[local] != scale.start_abs or row[local] < 0:
                raise ValueError("the piece indices of the groups are not counted from one piece start")
    for name, groups in by_row.items():
        groups = sorted(groups, key=lambda row: row["group_index"])
        if [row["group_index"] for row in groups] != list(range(len(groups))):
            raise ValueError("the groups of row %s are not 0, 1, 2, ..." % name)
        if len({row["phase"] for row in groups}) != 1:
            raise ValueError("row %s has two phases" % name)
        if any(a["end_abs"] > b["start_abs"] for a, b in zip(groups, groups[1:])):
            raise ValueError("the groups of row %s overlap" % name)
    return scale


def check_terminal(row, scale):
    """S0 — a TerminalSpan agrees with its own status and with the scale. §G.5.4 D; AR-4.

    The end of the piece is no column of the request, so "outside-piece" is
    checked only as far as the supplied values allow.
    """

    status, finish = row["status"], row["finish"]
    if finish != scale.line(row["finish_abs"]):
        raise ValueError("the finish time and its absolute index are two different lines")
    if status == "absent":
        return
    start, end = row["terminal_start"], row["terminal_end"]
    if (start != finish) != (status == "not-at-finish"):
        raise ValueError("the status %s contradicts the terminal start and the finish" % status)
    if status == "not-at-finish":
        return
    if scale.has(end) == (status == "off-grid"):
        raise ValueError("the status %s contradicts the place of the terminal end" % status)
    if status != "off-grid" and (end <= start) != (status == "invalid-span"):
        raise ValueError("the status %s contradicts the order of the terminal ends" % status)
    if status in ("valid", "invalid-span"):
        if row["start_abs"] != row["finish_abs"] or end != scale.line(row["end_abs"]):
            raise ValueError("the terminal times and absolute indices are not one column scale")
    if status == "valid":
        if (row["start_piece"], row["end_piece"]) != (row["start_abs"] - scale.start_abs, row["end_abs"] - scale.start_abs) or row["start_piece"] < 0:
            raise ValueError("the piece indices of the terminal are not counted from the piece start")
        if row["n1"] != row["end_abs"] - row["start_abs"]:
            raise ValueError("n1 is not the number of columns of the terminal")


def check_curve(curve, knots, terminal):
    """S0 — the curve is a composition of this terminal, and its knots are (C_j, j/J). 02a K6.

    Returns the knot columns.
    """

    parts = curve["composition"]
    if terminal is None or terminal["status"] != "valid":
        raise ValueError("a terminal curve without a valid terminal")
    if sum(parts) != curve["n1"] or curve["n1"] != terminal["n1"]:
        raise ValueError("the curve is not a composition of the terminal's n1")
    rows = sorted((row["j"], row["column"], row["height"]) for row in knots if row["curve_id"] == curve["curve_id"])
    if len(rows) != len(knots) or [row[:2] for row in rows] != [(j, sum(parts[:j])) for j in range(len(parts) + 1)]:
        raise ValueError("the knots are not the partial sums of the composition")
    if any(height != Fraction(j, len(parts)) for j, _column, height in rows):
        raise ValueError("a knot height is not its level divided by the number of parts")
    return [column for _j, column, _height in rows]


def journey(graph, path, goals):
    """P07.OP.JOURNEY — edges, then the first goal state. 04a M1. S1, S2."""

    if not path:
        raise ValueError("a path has at least its first state")
    if not goals or not set(goals) <= graph.states:
        raise ValueError("the goal is a non-empty set of known states")
    for state in path:
        if state not in graph.states:
            raise ValueError("unknown state " + state)
    for left, right in zip(path, path[1:]):
        if (left, right) not in graph.edges:
            raise ValueError("no edge %s -> %s" % (left, right))
    last = len(path) - 1
    first = next((index for index, state in enumerate(path) if state in goals), None)
    status = "not-arrived" if first is None else "main-journey" if first == last else "not-first-arrival"
    return JourneyStatus(status, first, last)


def phases(status, step_groups, spans):
    """P07.OP.PHASES — each supplied step group looked up on Row 1. E-8. S3.

    ``step_groups``: step -> (row_id, group_index). ``spans``: that pair ->
    (phase, start_abs, end_abs). The steps are those of the main journey; the
    steps of a path after its first arrival carry no phase (04a M1).
    """

    wanted = set(range(1, status.phased_steps + 1))
    if set(step_groups) != wanted:
        raise ValueError("each of the steps 1 to %d needs one group, and no other step has one" % status.phased_steps)
    found = []
    for step in sorted(wanted):
        if step_groups[step] not in spans:
            raise ValueError("step %d names a group that is not on Row 1" % step)
        found.append(Phase(step, *spans[step_groups[step]]))
    for left, right in zip(found, found[1:]):
        if left.phase == "B" and right.phase == "A":
            raise ValueError("a phase A step comes after a phase B step")
        if left.end_abs != right.start_abs:
            raise ValueError("step %d does not start where step %d ends" % (right.step, left.step))
    if status.status == "main-journey" and {item.phase for item in found} != {"A", "B"}:
        raise ValueError("a main journey has at least one step in each phase")
    return tuple(found)


def episode(found, finish_abs, n1, knot_columns):
    """P07.OP.EPISODE — terminal steps and the skeleton chain. 05a P7. S4, S5."""

    if found[-1].end_abs != finish_abs:
        raise ValueError("the last phase B step does not end at the finish line")
    if knot_columns[0] != 0 or knot_columns[-1] != n1 or any(a >= b for a, b in zip(knot_columns, knot_columns[1:])):
        raise ValueError("the knots do not rise from 0 to n1")
    n2, n3 = (sum(item.end_abs - item.start_abs for item in found if item.phase == name) for name in "AB")
    steps = tuple((level, term, finish_abs + term) for level, term in enumerate(knot_columns))
    return Episode(n2, n3, n1, chain_from_composition([n2, n3, n1]), steps)
