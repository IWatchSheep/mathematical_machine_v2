"""P02.V1 to P02.V8 on the result tables themselves.

Each condition is tested on the rows that would be published, by its own
formula where one exists, not by calling the operation that made the rows.
"""

from math import gcd

from project02_uniform_fitting.core import rational_gcd


def _by(rows, *names):
    return {tuple(row[name] for name in names): row for row in rows}


def _sets(fields):
    points = {}
    for row in sorted(fields.get("boundaries", ()), key=lambda row: row["boundary_index"]):
        points.setdefault(row["set_id"], []).append(row["t"])
    return points


def _lattice(fields, fit):
    return next(row for row in fields["lattices"] if row["lattice_id"] == fit["lattice_id"])


def _fitted(fields):
    return [(fit, _lattice(fields, fit)) for fit in fields.get("fits", ()) if fit["status"] == "fitted"]


def v1(request, fields):
    return all(row["end"] > row["start"] for row in request.rows("sounds"))


def v2(request, fields):
    points = _sets(fields)
    return all(
        set(points[name]) <= set(points[name[:-1] + "S"])
        for name in points if name.endswith(".G") and name[:-1] + "S" in points
    )


def v3(request, fields):
    lattices = {fit["set_id"]: lattice for fit, lattice in _fitted(fields)}
    found = _by(fields.get("memberships", ()), "set_id", "boundary_index")
    return all(
        type(found[row["set_id"], row["boundary_index"]]["native_index"]) is int
        and lattices[row["set_id"]]["offset"] + found[row["set_id"], row["boundary_index"]]["native_index"] * lattices[row["set_id"]]["width"] == row["t"]
        for row in fields.get("boundaries", ()) if row["set_id"] in lattices
    )


def v4(request, fields):
    points, good = _sets(fields), True
    for fit, lattice in _fitted(fields):
        rows = sorted((row for row in fields["gaps"] if row["set_id"] == fit["set_id"]), key=lambda row: row["gap_index"])
        here = points[fit["set_id"]]
        good = good and [row["gap"] for row in rows] == [b - a for a, b in zip(here, here[1:])]
        good = good and all(row["multiple"] * lattice["width"] == row["gap"] for row in rows)
        good = good and gcd(*(row["multiple"] for row in rows)) == 1
    return good


def v5(request, fields):
    width = {(fit.get("row_id"), fit["mode"]): lattice["width"] for fit, lattice in _fitted(fields) if fit.get("row_id")}
    return all(
        (width[row, "G"] / width[row, "S"]).denominator == 1
        for row, mode in width if mode == "G" and (row, "S") in width
    )


def v6(request, fields):
    return all(0 <= row["offset"] < row["width"] for row in fields.get("lattices", ()))


def v7(request, fields):
    groups = sorted(fields.get("groups", ()), key=lambda row: (row["row_id"], row["group_index"]))
    return all(
        left["span_end"] <= right["span_start"]
        for left, right in zip(groups, groups[1:]) if left["row_id"] == right["row_id"]
    )


def v8(request, fields):
    """Each block against the sounds: the running position is the block's start."""

    good = True
    for skeleton in fields.get("skeletons", ()):
        sounds = {}
        for row in request.rows("sounds"):
            if row["row_id"] == skeleton["row_id"]:
                sounds.setdefault(row["group_index"], []).append(row)
        spans = {k: (min(r["start"] for r in v), max(r["end"] for r in v)) for k, v in sounds.items()}
        ends = sorted({end for span in spans.values() for end in span})
        width = rational_gcd(*(b - a for a, b in zip(ends, ends[1:])))
        blocks = sorted((b for b in fields["blocks"] if b["row_id"] == skeleton["row_id"]), key=lambda b: b["block_index"])
        at, before, seen = ends[0], None, []
        for block in blocks:
            if block["kind"] == "group":
                seen.append(block["group_index"])
                good = good and spans[block["group_index"]] == (at, at + block["length"] * width)
            else:
                good = good and before != "gap"
            before = block["kind"]
            at += block["length"] * width
        chain = next(c for c in fields["chains"] if c["chain_id"] == skeleton["chain_id"])
        sums = [sum(b["length"] for b in blocks[:k]) for k in range(1, len(blocks) + 1)]
        good = good and at == ends[-1] and seen == sorted(spans) and list(chain["cuts"]) + [chain["n"]] == sums
    return good


CHECKS = {"P02.V%d" % (number + 1): check for number, check in enumerate((v1, v2, v3, v4, v5, v6, v7, v8))}
