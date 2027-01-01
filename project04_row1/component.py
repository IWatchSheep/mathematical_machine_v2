"""PROJECT-04 command ``row1``: request tables -> core -> result tables. §G.5.4."""

from machine_component import Component, InputError, Link, Result, located
from machine_component.cli import load
from project02_uniform_fitting import FitMode, Interval, Lattice, RowData
from project04_row1 import INTERFACE_VERSION
from project04_row1.core import Piece, build_row1
from project04_row1.verify import CHECKS

ARTIFACT_VERSION = "0.3.0"
RULES_SHA256 = "92d8727479b8ad91cbdb87ad3e89a9b8e798050227425fc929d77a358721d25e"
ARCHITECTURE_SHA256 = "34699033d7bb35ad890b9ae9a2f151d998e7545df1e371d959c8e12a534e27e0"


def _read(request):
    """Rows with phases. The copied groups must be the spans of the copied sounds."""

    sounds = {row["row_id"]: {} for row in request.rows("rows")}
    for row in request.rows("sounds"):
        sounds[row["row_id"]].setdefault(row["group_index"], {})[row["sound_index"]] = row
    given = {(row["row_id"], row["group_index"]): (row["span_start"], row["span_end"]) for row in request.rows("groups")}
    found, spans = [], {}
    for row in request.rows("rows"):
        name, groups = row["row_id"], sounds[row["row_id"]]
        here = "/payload/sounds/" + name
        if sorted(groups) != list(range(len(groups))) or any(sorted(g) != list(range(len(g))) for g in groups.values()):
            raise InputError("the group or sound indices are not 0, 1, 2, ...", here)
        with located(here):
            data = RowData(name, tuple(
                tuple(Interval(groups[g][s]["start"], groups[g][s]["end"]) for s in sorted(groups[g])) for g in sorted(groups)
            ))
        found.append((data, row["phase"]))
        spans.update({(name, k): (span.start, span.end) for k, span in enumerate(data.spans)})
    if spans != given:
        raise InputError("the groups are not the spans of the sounds", "/payload/groups")
    return tuple(found)


def row1(request):
    source, piece_row = request.rows("lattice")[0], request.rows("piece")[0]
    rows = _read(request)
    with located("/payload/piece"):
        piece = Piece(*(piece_row.get(name) for name in ("span_start", "span_end", "finish", "terminal_start", "terminal_end")))
        made = build_row1(Lattice(source["offset"], source["width"]), FitMode(request.scalar("fit_mode")), rows, piece)
    end, phases = made.terminal, {row.row_id: phase for row, phase in rows}
    span = {
        "status": end.status, "finish": end.finish, "finish_abs": end.finish_abs, "terminal_start": end.start,
        "terminal_end": end.end, "start_abs": end.start_abs, "end_abs": end.end_abs, "n1": end.n1, "reason": end.reason,
    }
    if end.status == "valid":
        span.update(start_piece=made.piece(end.start_abs), end_piece=made.piece(end.end_abs))
    alignments = []
    for item in made.alignments:
        row = {"row_id": item.row_id, "kind": item.kind, "boundary_index": item.boundary_index, "t": item.t, "required": item.required}
        if type(item.index) is int:
            row.update(status="aligned", abs_index=item.index, piece_index=made.piece(item.index))
        else:
            row["status"] = "non-aligned"
        alignments.append(row)
    fields = {
        "row1": [{
            "row1_id": "row1", "fit_mode": made.mode.value, "start_abs": made.start_abs,
            "column_count": made.column_count, "width": made.lattice.width, "offset": made.lattice.offset,
        }],
        "columns": [{"piece_index": k, "abs_index": i, "start": a, "end": b} for k, i, a, b in made.columns()],
        "alignments": alignments,
        "group_spans": [{
            "row_id": s.row_id, "group_index": s.group_index, "phase": phases[s.row_id],
            "span_start": s.start, "span_end": s.end, "start_abs": s.start_abs, "end_abs": s.end_abs,
            "start_piece": made.piece(s.start_abs), "end_piece": made.piece(s.end_abs),
        } for s in made.group_spans],
        "terminal": [span],
    }
    lattice, piece_key = (source["lattice_id"],), (piece_row["piece_id"],)
    links = []
    for table, key in (("Row1", ("row1",)), ("TerminalSpan", (end.status,))):
        links += [Link(table, key, "Lattice", lattice, "row1_lattice"), Link(table, key, "Piece", piece_key, "piece")]
    for s in made.group_spans:
        key = (s.row_id, s.group_index)
        links += [Link("GroupSpan", key, "Group", key, "group"), Link("GroupSpan", key, "Row", (s.row_id,), "row")]
    return Result(fields, links)


RULES, ARCHITECTURE = load(__file__, "p04")
COMPONENT = Component(
    "P04", INTERFACE_VERSION, ARTIFACT_VERSION, RULES, ARCHITECTURE, RULES_SHA256,
    ARCHITECTURE_SHA256, {"row1": row1}, CHECKS,
)
