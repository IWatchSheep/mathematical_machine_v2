"""What a request must hold, worked out a second time from JSON text. README §G.1.4, X.V1 to X.V4.

``routing.evaluate`` and ``routing.assemble`` make a request. This module uses
neither. It reads the published bytes again, applies the trusted edge rules in
another way (every combination of rows is listed, then kept or dropped), and
says which cells, scalars, keys, and source references the request must have.
The two answers must be the same, or the consumer is not started.
"""

import json
from dataclasses import dataclass, field
from itertools import product

from project10_full_machine.edges import CARDINALITIES, FIT_MODE

SLOTS = {"INT": "int", "NAT": "int", "POS": "int", "RAT": "rat", "TIME": "rat", "WIDTH": "rat", "HEIGHT": "rat"}


class Mismatch(Exception):
    """The rules do not give the routed outcome for these bytes."""


@dataclass
class Expected:
    """Everything one contribution writes. Rows: (field, key) -> cells, all in JSON spelling."""

    rows: dict = field(default_factory=dict)
    scalars: dict = field(default_factory=dict)
    empty: set = field(default_factory=set)
    refs: list = field(default_factory=list)


def text(value):
    """One spelling for each JSON value, so that 1, true, and "1" are three values."""

    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _table(payload, name):
    return [row for key, value in payload.items() if key != "sources" and type(value) is list
            for row in value if type(row) is dict and row.get("type") == name]


def _kept(here, step, fit_mode):
    """Whether one combination of rows satisfies one step."""

    if step.op == "join":
        return all(
            a_column in here[a] and b_column in here[b] and text(here[a][a_column]) == text(here[b][b_column])
            for (a, a_column), (b, b_column) in zip(step.left, step.right)
        )
    if step.op == "filter":
        return here[step.table].get(step.column) in [fit_mode if value == FIT_MODE else value for value in step.values]
    return True


def _combinations(payload, steps, fit_mode):
    """Every combination of one row per table that satisfies all the steps given."""

    names = [step.table for step in steps if step.op in ("start", "join")]
    return [here for here in (dict(zip(names, rows)) for rows in product(*(_table(payload, name) for name in names)))
            if all(_kept(here, step, fit_mode) for step in steps)]


def _key(shape, table, values):
    """A typed key in the spelling of a SourceRef."""

    return [
        {"type": "KeyPart", "column": name, SLOTS.get(shape.columns[table][name]["column_type"], "text"): value}
        for name, value in zip(shape.keys[table], values)
    ]


def expected(edge, source, identity, fixture_id, source_shape, target_shape, fit_mode):
    """The Expected of one routed edge. ``identity``: (sha256, run or None) of the source document."""

    made, payload = Expected(), source["payload"]
    sha256, run = identity
    for _name, steps, maps in edge.pipelines:
        for k, step in enumerate(steps):
            if step.op == "expect":
                low, high = CARDINALITIES[step.cardinality]
                count = len(_combinations(payload, steps[:k], fit_mode))
                if count < low or high is not None and count > high:
                    raise Mismatch("%d rows where %s is required" % (count, step.cardinality))
            if step.op == "status" and any(
                    here[step.table].get(step.column) not in step.values for here in _combinations(payload, steps[:k], fit_mode)):
                raise Mismatch("a status that does not allow the route")
        found = _combinations(payload, steps, fit_mode)
        for item in maps:
            if not item.table:
                for here in found:
                    value = here[item.items[0].table].get(item.items[0].column)
                    if value is not None:
                        made.scalars[item.field] = value
                continue
            goal = target_shape.fields[edge.to_bundle][item.field]["table"]
            if not found:
                made.empty.add(item.field)
            for here in found:
                row = here[item.table]
                cells = {}
                for cell in item.items:
                    value = cell.literal if cell.literal is not None else here[cell.table].get(cell.column)
                    if value is not None:
                        cells[cell.to] = value
                own = [row[name] for name in source_shape.keys[item.table]]
                key = {"same": own, "fixture": [fixture_id, *own]}.get(item.key)
                if key is None:
                    key = [cells[name] for name in target_shape.keys[goal]]
                cells.update(zip(target_shape.keys[goal], key))
                place = item.field, text(key)
                if place in made.rows:
                    raise Mismatch("two rows for one key of " + item.field)
                made.rows[place] = cells
                ref = {
                    "type": "SourceRef", "derived_table": goal, "derived_key": _key(target_shape, goal, key), "role": item.role,
                    "origin": "fixture" if run is None else "upstream", "source_document_sha256": sha256,
                    "source_table": item.table, "source_key": _key(source_shape, item.table, own),
                }
                made.refs.append(ref if run is None else dict(ref, source_run=run))
    return made


def pair(ref):
    """Which row a reference is about and which row it names, without the document."""

    return text([ref["derived_table"], ref["derived_key"], ref["role"], ref["source_table"], ref["source_key"]])


def held(made, request, edge, target_shape):
    """(number of equal cells, problems): the contribution's cells in the assembled request."""

    payload, problems, count = request["payload"], [], 0
    for name, value in made.scalars.items():
        count += 1
        if text(payload.get(name)) != text(value):
            problems.append("the scalar %s is not the source's" % name)
    for (name, _key_text), cells in made.rows.items():
        table = target_shape.fields[edge.to_bundle][name]["table"]
        keys = target_shape.keys[table]
        rows = [row for row in payload.get(name) or () if all(text(row.get(k)) == text(cells[k]) for k in keys)]
        count += len(cells)
        if len(rows) != 1 or any(text(rows[0].get(k)) != text(v) for k, v in cells.items()):
            problems.append("a row of %s is not the source's" % name)
    return count, problems


def whole(request, parts, program, bundle, shape):
    """The request is the union of its contributions and nothing else. Returns the problems.

    ``parts``: the Expected of every contribution. Each cell has one of them, an
    absent optional cell is absent, and no row, cell, scalar, or reference is left over.
    """

    problems, rows, scalars, refs, empty = [], {}, {}, [], set()
    for made in parts:
        for name, value in made.scalars.items():
            if name in scalars:
                problems.append("two sources for " + name)
            scalars[name] = value
        for (name, key), cells in made.rows.items():
            here = rows.setdefault(name, {}).setdefault(key, {})
            keys = shape.keys[shape.fields[bundle][name]["table"]]
            if (set(here) & set(cells)) - set(keys):
                problems.append("two sources for a cell of " + name)
            here.update(cells)
        refs += [text(ref) for ref in made.refs]
        empty |= made.empty
    payload = dict(request["payload"])
    if (request.get("schema"), request.get("schema_version"), payload.pop("type", None)) != (program.schema, program.schema_version, bundle):
        problems.append("the request has another header or type")
    given = [dict(ref) for ref in payload.pop("sources", ())]
    names = [ref.pop("ref_id", None) for ref in given]
    if len(set(names)) != len(names) or sorted(map(text, given)) != sorted(refs):
        problems.append("the source references are not those of the routed rows")
    if set(payload) != set(scalars) | set(rows) | empty:
        problems.append("the request has other fields than its contributions")
    for name, value in payload.items():
        if name in scalars:
            good = text(value) == text(scalars[name])
        else:
            table = (shape.fields[bundle].get(name) or {}).get("table")
            wanted = [dict(cells, type=table) for cells in rows.get(name, {}).values()]
            good = type(value) is list and sorted(map(text, value)) == sorted(map(text, wanted))
        if not good:
            problems.append("the field %s is not what its contributions give" % name)
    return problems
