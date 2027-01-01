"""PROJECT-04 core: Row 1 and boundary preservation (Stage C).

Governing text: README 06 §3; 02 Def 2, Def 14, Def 15, Prop 11; 02a K1, K4,
K5; §F.3 PROJECT-04; §G.5.4. Step names S1..S5 are those of
design/PSEUDOCODE.md. Source times are kept as given and never rounded.
"""

from dataclasses import dataclass
from fractions import Fraction

from project02_uniform_fitting import FitMode, Lattice, OffGrid, RowData, boundaries, exact

COLUMN_LIMIT = 5000


@dataclass(frozen=True)
class Piece:
    """The piece span and the optional finish and terminal times. AR-3, AR-4."""

    start: Fraction
    end: Fraction
    finish: Fraction | None = None
    terminal_start: Fraction | None = None
    terminal_end: Fraction | None = None

    def __post_init__(self):
        for name in ("start", "end", "finish", "terminal_start", "terminal_end"):
            value = getattr(self, name)
            if value is not None:
                object.__setattr__(self, name, exact(value))
        if self.end <= self.start:
            raise ValueError("the piece ends after it starts")


@dataclass(frozen=True)
class Alignment:
    """One source boundary seen on Row 1. ``index`` is ``OffGrid`` when it is not a line."""

    row_id: str
    kind: str
    boundary_index: int
    t: Fraction
    required: bool
    index: object


@dataclass(frozen=True)
class GroupSpan:
    row_id: str
    group_index: int
    start: Fraction
    end: Fraction
    start_abs: int
    end_abs: int


@dataclass(frozen=True)
class TerminalSpan:
    """The terminal interval, or why there is no column count. One status only."""

    status: str
    finish: Fraction
    finish_abs: int
    start: Fraction | None = None
    end: Fraction | None = None
    start_abs: int | None = None
    end_abs: int | None = None
    reason: str | None = None

    @property
    def n1(self):
        return self.end_abs - self.start_abs if self.status == "valid" else None


@dataclass(frozen=True)
class Row1:
    """Λ1 over the piece. It covers the piece; it does not claim sound anywhere. K4."""

    lattice: Lattice
    mode: FitMode
    start_abs: int
    column_count: int
    alignments: tuple
    group_spans: tuple
    terminal: TerminalSpan

    def piece(self, index):
        """An absolute index as a local one: a difference, never the same number. AR-14."""
        return index - self.start_abs

    def columns(self):
        """(piece index, absolute index, start, end) of every column."""
        for k in range(self.column_count):
            index = self.start_abs + k
            left = self.lattice.offset + index * self.lattice.width
            yield k, index, left, left + self.lattice.width


def on_line(lattice, t, what):
    index = lattice.index_of(t)
    if type(index) is OffGrid:
        raise ValueError("%s %s is not on a Row 1 column line" % (what, t))
    return index


def finish_line(piece, rows):
    """t*: the given finish, or the end of the unique phase-B row. AR-4. S2."""

    if piece.finish is not None:
        return piece.finish
    last = [row for row, phase in rows if phase == "B"]
    if len(last) != 1:
        raise ValueError("without a given finish there must be exactly one phase-B row")
    return last[0].spans[-1].end


def terminal(lattice, piece, finish):
    """P04.OP.TERMINAL — the first status that applies, in the order of §G.5.4. S5."""

    finish_abs = on_line(lattice, finish, "the finish")
    if piece.terminal_end is None:
        return TerminalSpan("absent", finish, finish_abs, reason="no terminal end is given")
    start = finish if piece.terminal_start is None else piece.terminal_start
    end = piece.terminal_end
    times = (finish, finish_abs, start, end)
    if start != finish:
        return TerminalSpan("not-at-finish", *times, reason="the terminal does not start at the finish")
    indices = (lattice.index_of(start), lattice.index_of(end))
    if any(type(index) is OffGrid for index in indices):
        return TerminalSpan("off-grid", *times, reason="a terminal end is not on a Row 1 column line")
    if end <= start:
        return TerminalSpan("invalid-span", *times, *indices, reason="the terminal does not end after it starts")
    if start < piece.start or end > piece.end:
        return TerminalSpan("outside-piece", *times, reason="the terminal is not inside the piece")
    return TerminalSpan("valid", *times, *indices)


def build_row1(lattice, mode, rows, piece):
    """P04.OP.ROW1 — columns, alignments, group spans, terminal. S1-S5.

    ``rows`` is a tuple of (RowData, phase).
    """

    if type(mode) is not FitMode or type(lattice) is not Lattice:
        raise TypeError("a FitMode and a Lattice are required")
    start_abs = on_line(lattice, piece.start, "the piece start")
    count = on_line(lattice, piece.end, "the piece end") - start_abs
    if count > COLUMN_LIMIT:
        raise ValueError("the piece would have more than %d columns; unsupported size" % COLUMN_LIMIT)
    alignments, spans = [], []
    for row, _phase in rows:
        if type(row) is not RowData:
            raise TypeError("a row is RowData")
        for kind, source in (("group", FitMode.G), ("sound", FitMode.S)):
            for k, t in enumerate(boundaries(row, source)):
                if not piece.start <= t <= piece.end:
                    raise ValueError("row %s has a sound outside the piece at %s" % (row.row_id, t))
                required = source is mode
                index = on_line(lattice, t, "the required boundary") if required else lattice.index_of(t)
                alignments.append(Alignment(row.row_id, kind, k, t, required, index))
        for k, span in enumerate(row.spans):
            spans.append(GroupSpan(
                row.row_id, k, span.start, span.end,
                on_line(lattice, span.start, "the group start"), on_line(lattice, span.end, "the group end"),
            ))
    return Row1(
        lattice, mode, start_abs, count, tuple(alignments), tuple(spans),
        terminal(lattice, piece, finish_line(piece, rows)),
    )
