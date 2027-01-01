"""P04.V1 to P04.V7 on the result tables themselves."""


def _lattice(request):
    return request.rows("lattice")[0]


def _line(request, index):
    """The time of a column line. The checks go from indices back to times."""

    return _lattice(request)["offset"] + index * _lattice(request)["width"]


def _ends(request):
    """Every source boundary, straight from the sounds: (row, kind) -> sorted times."""

    found, groups = {}, {}
    for row in request.rows("sounds"):
        found.setdefault((row["row_id"], "sound"), set()).update((row["start"], row["end"]))
        groups.setdefault((row["row_id"], row["group_index"]), []).append(row)
    for (row_id, _group), rows in groups.items():
        found.setdefault((row_id, "group"), set()).update((min(r["start"] for r in rows), max(r["end"] for r in rows)))
    return {key: sorted(times) for key, times in found.items()}


def v1(request, fields):
    piece, row1, columns = request.rows("piece")[0], fields["row1"][0], fields["columns"]
    return (
        _line(request, row1["start_abs"]) == piece["span_start"]
        and _line(request, row1["start_abs"] + row1["column_count"]) == piece["span_end"]
        and columns[0]["start"] == piece["span_start"] and columns[-1]["end"] == piece["span_end"]
        and len(columns) == row1["column_count"]
        and all(a["end"] == b["start"] for a, b in zip(columns, columns[1:]))
        and all(row["end"] - row["start"] == _lattice(request)["width"] for row in columns)
    )


def v2(request, fields):
    kind = {"G": "group", "S": "sound"}[request.scalar("fit_mode")]
    return all(
        row["required"] == (row["kind"] == kind) and (not row["required"] or row["status"] == "aligned")
        for row in fields["alignments"]
    )


def v3(request, fields):
    """Every source time is present, unaltered; alignment is decided on the line itself."""

    found = {}
    for row in sorted(fields["alignments"], key=lambda row: row["boundary_index"]):
        found.setdefault((row["row_id"], row["kind"]), []).append(row["t"])
    def aligned(row):
        if row["status"] == "aligned":
            return _line(request, row["abs_index"]) == row["t"]
        here = (row["t"] - _lattice(request)["offset"]) // _lattice(request)["width"]
        return _line(request, here) < row["t"] < _line(request, here + 1)
    return found == _ends(request) and all(aligned(row) for row in fields["alignments"])


def v4(request, fields):
    """t* is a line, and it is b3 when the piece does not name another finish. A4."""

    terminal, piece = fields["terminal"][0], request.rows("piece")[0]
    if piece.get("finish") is None:
        last = [row["row_id"] for row in request.rows("rows") if row["phase"] == "B"]
        finish = max(row["end"] for row in request.rows("sounds") if [row["row_id"]] == last)
    else:
        finish = piece["finish"]
    return terminal["finish"] == finish and _line(request, terminal["finish_abs"]) == finish


def v5(request, fields):
    base = fields["row1"][0]["start_abs"]
    pairs = [(row["abs_index"], row["piece_index"]) for row in fields["columns"]]
    pairs += [(row["abs_index"], row["piece_index"]) for row in fields["alignments"] if row["status"] == "aligned"]
    pairs += [(row[a], row[p]) for row in fields["group_spans"] for a, p in (("start_abs", "start_piece"), ("end_abs", "end_piece"))]
    terminal = fields["terminal"][0]
    if terminal["status"] == "valid":
        pairs += [(terminal["start_abs"], terminal["start_piece"]), (terminal["end_abs"], terminal["end_piece"])]
    return all(absolute - local == base for absolute, local in pairs)


def v6(request, fields):
    """The one status, from its defining conditions and not from the order of tests."""

    row, piece = fields["terminal"][0], request.rows("piece")[0]
    end = piece.get("terminal_end")
    start = piece.get("terminal_start")
    start = row["finish"] if start is None else start
    def line(t):
        return ((t - _lattice(request)["offset"]) / _lattice(request)["width"]).denominator == 1
    given = end is not None
    at, grid = given and start == row["finish"], given and line(start) and line(end)
    forward = given and start < end
    inside = given and piece["span_start"] <= start and end <= piece["span_end"]
    truth = {
        "absent": not given, "not-at-finish": given and not at, "off-grid": at and not grid,
        "invalid-span": at and grid and not forward, "outside-piece": at and grid and forward and not inside,
        "valid": at and grid and forward and inside,
    }
    if row["status"] != "valid":
        return truth[row["status"]] and row.get("n1") is None
    return (
        truth["valid"] and row["n1"] == row["end_abs"] - row["start_abs"] > 0
        and row["n1"] * _lattice(request)["width"] == end - start
    )


def v7(request, fields):
    """Coverage is not occupancy: no table of the result says where sound is."""

    return set(fields) == {"row1", "columns", "alignments", "group_spans", "terminal"} and all(
        "sound" not in name and "occup" not in name for row in fields["columns"] for name in row
    )


CHECKS = {"P04.V%d" % (number + 1): check for number, check in enumerate((v1, v2, v3, v4, v5, v6, v7))}
