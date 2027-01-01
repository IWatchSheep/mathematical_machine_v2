"""PROJECT-02 commands: request tables -> core -> result tables. §G.5.2."""

from machine_component import Component, InputError, Link, Result, located
from machine_component.cli import load
from project02_uniform_fitting import INTERFACE_VERSION
from project02_uniform_fitting.core import (
    FitMode, Fitted, Interval, RowData, boundaries, fit, skeleton,
)
from project02_uniform_fitting.verify import CHECKS

ARTIFACT_VERSION = "1.0.0"
RULES_SHA256 = "ea83fe0f80bb3dbbd1996eb3b7a40f7565eabd72955a748d261beae3476ea942"
ARCHITECTURE_SHA256 = "13b360b3feaa26f7684174ae5ecc5a861e3d31aa1f94750e49ffae0914536126"


def read_rows(rows, sounds):
    """Rows and sounds as ``RowData``, in row_id order. P02.E1."""

    grouped = {row["row_id"]: {} for row in rows}
    for sound in sounds:
        grouped[sound["row_id"]].setdefault(sound["group_index"], {})[sound["sound_index"]] = sound
    found = []
    for row in rows:
        here, groups = "/payload/sounds/" + row["row_id"], grouped[row["row_id"]]
        if not groups:
            raise InputError("the row has no sounds", here)
        for what, indices in [("group", groups)] + [("sound", groups[index]) for index in sorted(groups)]:
            if sorted(indices) != list(range(len(indices))):
                raise InputError("the %s indices are not 0 to %d" % (what, len(indices) - 1), here)
        with located(here):
            found.append(RowData(row["row_id"], tuple(
                tuple(Interval(groups[g][s]["start"], groups[g][s]["end"]) for s in sorted(groups[g]))
                for g in sorted(groups)
            )))
    return found


def _name(text, location):
    if len(text) > 64:
        raise InputError("the identifier is too long for its derived identifiers", location)
    return text


def _fit_tables(sets):
    """Fits and everything derived from them. ``sets``: (set_id, row_id, mode, points)."""

    fields = {name: [] for name in ("fits", "boundaries", "lattices", "memberships", "gaps")}
    for set_id, row_id, mode, points in sets:
        answer = fit(points)
        row = {"set_id": set_id, "row_id": row_id, "mode": mode}
        fields["boundaries"] += [{"set_id": set_id, "boundary_index": k, "t": t} for k, t in enumerate(answer.points)]
        if type(answer) is Fitted:
            row.update(status="fitted", lattice_id=set_id)
            fields["lattices"].append({"lattice_id": set_id, "width": answer.lattice.width, "offset": answer.lattice.offset})
            fields["memberships"] += [
                {"set_id": set_id, "boundary_index": k, "native_index": index} for k, index in enumerate(answer.indices)
            ]
            fields["gaps"] += [
                {"set_id": set_id, "gap_index": k, "gap": gap, "multiple": multiple}
                for k, (gap, multiple) in enumerate(zip(answer.gaps, answer.multiples))
            ]
        else:
            row.update(status="unconstrained", reason=answer.reason)
        fields["fits"].append(row)
    return fields


def copies(table, rows, keys, role):
    """Links for rows copied unchanged from the request."""

    return [Link(table, key, table, key, default=role) for key in (tuple(row[k] for k in keys) for row in rows)]


def fit_rows(request):
    rows, sounds, modes = request.rows("rows"), request.rows("sounds"), request.scalar("modes")
    if not modes or len(set(modes)) != len(modes) or any(mode not in ("G", "S") for mode in modes):
        raise InputError("modes lists G, S, or both, once each", "/payload/modes")
    data = read_rows(rows, sounds)
    sets = [
        (_name(row.row_id + "." + mode, "/payload/rows/" + row.row_id), row.row_id, mode, boundaries(row, FitMode(mode)))
        for row in data for mode in sorted(modes)
    ]
    fields = {"rows": rows, "sounds": sounds, "groups": [
        {"row_id": row.row_id, "group_index": k, "span_start": span.start, "span_end": span.end}
        for row in data for k, span in enumerate(row.spans)
    ]}
    fields.update(_fit_tables(sets))
    links = copies("Row", rows, ("row_id",), "row")
    links += copies("Sound", sounds, ("row_id", "group_index", "sound_index"), "sound")
    links += [
        Link("Group", (s["row_id"], s["group_index"]), "Sound", (s["row_id"], s["group_index"], s["sound_index"]), "sound", "sound")
        for s in sounds
    ]
    links += [Link("Fit", (set_id,), "Row", (row_id,), "row", "row") for set_id, row_id, _mode, _points in sets]
    return Result(fields, links)


def fit_set(request):
    sets = request.rows("sets")
    for row in sets:
        if any(a >= b for a, b in zip(row["points"], row["points"][1:])):
            raise InputError("the points are not strictly increasing", "/payload/sets/" + row["set_id"])
    fields = _fit_tables([(row["set_id"], None, row["mode"], row["points"]) for row in sets])
    return Result(fields, [Link("Fit", (row["set_id"],), "BoundarySet", (row["set_id"],), "boundary_set") for row in sets])


def skeletons(request):
    rows = request.rows("rows")
    phases = [row["phase"] for row in rows]
    if len(set(phases)) != len(phases):
        raise InputError("at most one row has each phase", "/payload/rows")
    fields = {"skeletons": [], "chains": [], "blocks": []}
    for row in read_rows(rows, request.rows("sounds")):
        made = skeleton(row)
        chain_id = _name(row.row_id + ".skeleton", "/payload/rows/" + row.row_id)
        fields["skeletons"].append({"row_id": row.row_id, "chain_id": chain_id})
        fields["chains"].append({"chain_id": chain_id, "n": made.chain.N, "cuts": made.chain.cuts})
        fields["blocks"] += [
            {"row_id": row.row_id, "block_index": k, "kind": b.kind, "group_index": b.group_index, "length": b.length}
            for k, b in enumerate(made.blocks)
        ]
    return Result(fields, [Link("GroupSkeleton", (row["row_id"],), "Row", (row["row_id"],), "row", "row") for row in rows])


RULES, ARCHITECTURE = load(__file__, "p02")
COMPONENT = Component(
    "P02", INTERFACE_VERSION, ARTIFACT_VERSION, RULES, ARCHITECTURE, RULES_SHA256,
    ARCHITECTURE_SHA256,
    {"fit-rows": fit_rows, "fit-set": fit_set, "skeleton": skeletons}, CHECKS,
)
