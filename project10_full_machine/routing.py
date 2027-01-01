"""One edge over one producer document, and the assembly of one request.

README §G.4.4.4: start, join, filter, expect, status, maps; routed, blocked, or
routing-error; then the union of all contributions, never a silent overwrite.
§G.1.4: the checks X.V1 to X.V4 read the two documents again as JSON text. What
the request must hold is worked out by ``recheck``, not by this router.
"""

import hashlib
import json
from dataclasses import dataclass, field

from machine_component.adapter import admit, key_parts, plain, wire
from machine_exchange import Document, decode_document, encode_document, incoming, tagged
from machine_sorter.generate import registry_for
from machine_sorter.schemas import DASH
from machine_sorter.support import WriterContext

from project10_full_machine.edges import CARDINALITIES, FIT_MODE
from project10_full_machine.recheck import Mismatch, expected, held, pair
from project10_integration.report import ASSUMPTIONS

CHECKS = ("X.V1", "X.V2", "X.V3", "X.V4", "version", "units", "assumptions")


class RoutingFault(Exception):
    """A defect of routing. It is never a statement about the mathematics."""


@dataclass
class Producer:
    """One document that rows are copied from: a fixture or a published result."""

    component: str
    bundle: str
    data: bytes
    fixture_id: str
    container: object
    program: object
    run_id: str | None = None
    stage_id: str = ""
    sha256: str = ""
    fields: dict = field(default_factory=dict)

    def __post_init__(self):
        self.sha256 = hashlib.sha256(self.data).hexdigest()
        document = decode_document(self.data, registry_for(self.container.registry, self.bundle))
        if type(document) is not Document:
            raise RoutingFault("the document of %s cannot be read" % (self.stage_id or self.fixture_id))
        self.fields = {name: plain(value) for name, value in document.payload.fields}

    def table(self, name):
        for row in self.container.index["bundles"]:
            if row["bundle"] == self.bundle and row.get("table") == name:
                return list(self.fields.get(row["field"]) or ())
        raise RoutingFault("no table " + name)


@dataclass
class Row:
    """One row, or part of one, that a contribution writes."""

    field: str
    key: tuple
    cells: dict
    source_table: str
    source_key: tuple
    role: str


@dataclass
class Contribution:
    contribution_id: str
    edge: object
    producer: Producer
    outcome: str = "routed"
    reason: str = ""
    rows: list = field(default_factory=list)
    scalars: dict = field(default_factory=dict)
    empty: set = field(default_factory=set)
    fit_mode: str = ""


def _tuples(producer, steps, fit_mode):
    """Evaluate the steps in order. Returns (tuples, None) or (None, blocked reason)."""

    found = []
    for step in steps:
        if step.op == "start":
            found = [{step.table: row} for row in producer.table(step.table)]
        elif step.op == "join":
            rows = producer.table(step.table)
            found = [
                {**here, step.table: row} for here in found for row in rows
                if all(here[t].get(c) is not None and here[t].get(c) == row.get(rc)
                       for (t, c), (_rt, rc) in zip(step.left, step.right))
            ]
        elif step.op == "filter":
            values = {fit_mode if value == FIT_MODE else value for value in step.values}
            found = [here for here in found if here[step.table].get(step.column) in values]
        elif step.op == "expect":
            low, high = CARDINALITIES[step.cardinality]
            if len(found) < low or high is not None and len(found) > high:
                raise RoutingFault("expected %s, found %d" % (step.cardinality, len(found)))
        else:
            for here in found:
                value = here[step.table].get(step.column)
                if value in step.blocked:
                    return None, "%s.%s is %s" % (step.table, step.column, value)
                if value not in step.values:
                    raise RoutingFault("unknown status %r" % (value,))
    return found, None


def _row(made, here, producer, source_keys, target_keys):
    source = here[made.table]
    own = tuple(source[name] for name in source_keys[made.table])
    cells = {}
    for item in made.items:
        value = item.literal if item.literal is not None else here[item.table].get(item.column)
        if value is not None:
            cells[item.to] = value
    if made.key == "built":
        key = tuple(cells.pop(name) for name in target_keys)
    else:
        key = (producer.fixture_id, *own) if made.key == "fixture" else own
    return Row(made.field, key, cells, made.table, own, made.role)


def evaluate(edge, producer, source_shape, target_shape, fit_mode, contribution_id):
    """S.OP.ROUTE for one edge. A blocked pipeline blocks the edge; a defect wins."""

    made, blocked = Contribution(contribution_id, edge, producer, fit_mode=fit_mode), None
    fields = target_shape.fields[edge.to_bundle]
    try:
        for _name, steps, maps in edge.pipelines:
            found, reason = _tuples(producer, steps, fit_mode)
            if reason is not None:
                blocked = blocked or reason
                continue
            for item in maps:
                if not item.table:
                    for here in found:
                        value = here[item.items[0].table].get(item.items[0].column)
                        if value is not None:
                            made.scalars[item.field] = value
                    continue
                keys = target_shape.keys[fields[item.field]["table"]]
                rows = [_row(item, here, producer, source_shape.keys, keys) for here in found]
                if len({row.key for row in rows}) != len(rows):
                    raise RoutingFault("map-collision in " + item.field)
                made.rows += rows
                if not rows:
                    made.empty.add(item.field)
    except RoutingFault as fault:
        return Contribution(contribution_id, edge, producer, "routing-error", str(fault))
    if blocked is not None:
        return Contribution(contribution_id, edge, producer, "blocked", blocked)
    return made


def assemble(contributions, program, container, shape, bundle, stage_id):
    """S.OP.ASSEMBLE: the union, then the full SORT. Returns the request bytes."""

    rows, scalars, claimed, refs = {}, {}, set(), []
    fields = shape.fields[bundle]
    for made in contributions:
        for name, value in made.scalars.items():
            if name in scalars:
                raise RoutingFault("contribution-conflict: two sources for " + name)
            scalars[name] = value
        for row in made.rows:
            cells = rows.setdefault(row.field, {}).setdefault(row.key, {})
            marks = {(row.field, row.key, name) for name in row.cells} or {(row.field, row.key, None)}
            if marks & claimed:
                raise RoutingFault("contribution-conflict: two sources for a cell of " + row.field)
            claimed |= marks
            cells.update(row.cells)
            refs.append((made.producer, row))
    for made in contributions:
        for name in made.empty:
            rows.setdefault(name, {})
    body = dict((name, wire(value)) for name, value in scalars.items())
    for name, found in rows.items():
        table = fields[name]["table"]
        body[name] = [
            tagged(table, {**dict(zip(shape.keys[table], map(wire, key))), **{c: wire(v) for c, v in cells.items()}})
            for key, cells in found.items()
        ]
    if refs:
        body["sources"] = [_reference(number, producer, row, container, fields) for number, (producer, row) in enumerate(refs, 1)]
    header = (program.schema, program.schema_version)
    registry = registry_for(container.registry, bundle)
    plain_bytes = encode_document(incoming(*header, tagged(bundle, body)), registry)
    if type(plain_bytes) is not bytes:
        raise RoutingFault("the request is not encodable: %s" % [(f.location, f.message) for f in plain_bytes.faults][:3])
    command = stage_id.split(".", 1)[1]
    payload, refused = admit(container, bundle, plain_bytes, WriterContext(
        "fixture", container.rules_sha256, command=command,
        fixture_document_sha256=hashlib.sha256(plain_bytes).hexdigest(), to_stage=stage_id,
    ))
    if payload is None:
        raise RoutingFault("request-level SORT: %s" % [(getattr(f, "location", ""), getattr(f, "message", "")) for f in refused][:3])
    final = encode_document(incoming(*header, payload), registry)
    if type(final) is not bytes:
        raise RoutingFault("the sorted request is not encodable")
    return final


def _reference(number, producer, row, container, fields):
    ref = {
        "ref_id": "s%d" % number, "derived_table": fields[row.field]["table"],
        "derived_key": key_parts(container, fields[row.field]["table"], row.key), "role": row.role,
        "origin": "fixture" if producer.run_id is None else "upstream",
        "source_document_sha256": producer.sha256, "source_table": row.source_table,
        "source_key": key_parts(producer.container, row.source_table, row.source_key),
    }
    if producer.run_id is not None:
        ref["source_run"] = producer.run_id
    return tagged("SourceRef", ref)


def _raw(data):
    return json.loads(data.decode("utf-8"))


def _part(part):
    return part["column"], next((kind, part[kind]) for kind in ("int", "rat", "text") if kind in part)


def raw_rows(document, table):
    """Every row of one table in a document's JSON text."""

    return [
        row for name, value in document["payload"].items() if name != "sources" and type(value) is list
        for row in value if type(row) is dict and row.get("type") == table
    ]


def matches(document, table, key):
    """The rows a typed key names."""

    wanted = {column: value for column, (_kind, value) in map(_part, key)}
    return [row for row in raw_rows(document, table) if all(row.get(c) == v and type(row.get(c)) is type(v) for c, v in wanted.items())]


def _kinds(shape, table, key):
    slots = {"int": ("INT", "NAT", "POS"), "rat": ("RAT", "TIME", "WIDTH", "HEIGHT")}
    columns = shape.columns.get(table, {})
    if tuple(column for column, _value in map(_part, key)) != shape.keys.get(table):
        return False
    return all(
        columns[column]["column_type"] in slots.get(kind, ("ID", "ENUM", "TEXT", "BOOL", "SHA", "RUN"))
        for column, (kind, _value) in map(_part, key)
    )


def wanted(made, source_shape, target_shape, fit_mode=None):
    """The ``Expected`` of one contribution, from the published bytes and the trusted rules only."""

    producer = made.producer
    identity = hashlib.sha256(producer.data).hexdigest(), producer.run_id
    return expected(made.edge, _raw(producer.data), identity, producer.fixture_id, source_shape, target_shape, fit_mode or made.fit_mode)


def check_routed(made, request_bytes, source_shape, target_shape, fit_mode=None):
    """X.V1 to X.V4, version, units, assumptions for one routed contribution.

    X.V1  the references name this published document, this run, and are as many as the rows
    X.V2  each source key names exactly one row there
    X.V3  every scalar, key, literal, copied, and joined cell is the source's, and each
          reference joins the row that was chosen with the row that was written
    X.V4  the typed keys have the columns and kinds of the tables
    """

    edge, producer = made.edge, made.producer
    request, source = _raw(request_bytes), _raw(producer.data)
    refs = [
        ref for ref in request["payload"].get("sources", ())
        if ref["source_document_sha256"] == producer.sha256 and ref["role"] in {m.role for _n, _s, maps in edge.pipelines for m in maps}
    ]
    maps = {
        (target_shape.fields[edge.to_bundle][item.field]["table"], item.table, item.role)
        for _name, _steps, found in edge.pipelines for item in found if item.table
    }
    refs = [ref for ref in refs if (ref["derived_table"], ref["source_table"], ref["role"]) in maps]
    same_run = all(ref.get("source_run") == producer.run_id and ref["origin"] == ("fixture" if producer.run_id is None else "upstream") for ref in refs)
    intact = hashlib.sha256(producer.data).hexdigest() == producer.sha256
    try:
        right, fault = wanted(made, source_shape, target_shape, fit_mode), ""
    except (Mismatch, KeyError, TypeError) as broken:
        right, fault = None, str(broken) or type(broken).__name__
    found = {"X.V1": (intact and same_run and right is not None and len(refs) == len(right.refs), "%d references to the published document" % len(refs))}
    unique = [matches(source, ref["source_table"], ref["source_key"]) for ref in refs]
    found["X.V2"] = (all(len(rows) == 1 for rows in unique), "each key names one row")
    if right is None:
        found["X.V3"] = (False, "the rules do not give this route: " + fault)
    else:
        cells, problems = held(right, request, edge, target_shape)
        known = {pair(ref) for ref in right.refs}
        if any(pair(ref) not in known for ref in refs):
            problems.append("a reference joins rows that the rules do not join")
        found["X.V3"] = (not problems, problems[0] if problems else "%d copied values are equal" % cells)
    found["X.V4"] = (all(
        _kinds(source_shape, ref["source_table"], ref["source_key"]) and _kinds(target_shape, ref["derived_table"], ref["derived_key"])
        for ref in refs
    ), "key kinds follow the key columns")
    found["version"] = version_check(producer)
    found["units"] = unit_check(edge, source_shape, target_shape)
    found["assumptions"] = assumption_check(edge)
    return found


def unit_check(edge, source_shape, target_shape):
    """Each copied column has the unit of its source, or one of the two is dimensionless (U2)."""

    kept, dropped, good = 0, 0, True
    for _name, _steps, maps in edge.pipelines:
        for made in maps:
            field = target_shape.fields[edge.to_bundle][made.field]
            for item in made.items:
                if item.literal is None:
                    unit = source_shape.columns[item.table][item.column]["unit"]
                    other = target_shape.columns[field["table"]][item.to]["unit"] if made.table else field["scalar_unit"]
                    kept, dropped = kept + item.unit, dropped + (not item.unit)
                    good = good and (unit == other if item.unit else unit != other and DASH in (unit, other))
    return good, "%d columns keep their unit, %d have it recorded by their role" % (kept, dropped)


def version_check(producer):
    """The document names the pinned schema, and a result names the pinned program."""

    document, program = _raw(producer.data), producer.program
    good = (document["schema"], document["schema_version"]) == (program.schema, program.schema_version)
    if producer.run_id is not None:
        given = document.get("provenance", {}).get("producer", {})
        good = good and (given.get("component"), given.get("interface_version"), given.get("artifact_version")) == (
            program.component, program.interface_version, program.artifact_version)
    return good, "%s %s, program %s" % (program.schema, program.schema_version, program.artifact_version)


def assumption_check(edge):
    known = {name for name, _text in ASSUMPTIONS}
    return set(edge.assumptions) <= known, "uses " + (", ".join(edge.assumptions) or "no recorded assumption")


def key_problem(shape, table, key):
    """Whether a typed key has exactly the key columns of the table, each in its own slot."""

    return table not in shape.keys or not _kinds(shape, table, key)


def check_lineage(line, made, others):
    """The document that a producer's row came from is the one another edge used."""

    other = [item for item in others if item.edge.edge_id == line.source_edge and item.producer.fixture_id == made.producer.fixture_id]
    if not other or other[0].outcome != "routed":
        return None
    given = [
        ref["source_document_sha256"] for ref in _raw(made.producer.data)["payload"].get("sources", ())
        if ref["derived_table"] == line.table and ref["role"] == line.role
    ]
    if not given and not raw_rows(_raw(made.producer.data), line.table):
        return None
    if given and set(given) == {other[0].producer.sha256}:
        return None
    return "%s does not come from the same %s document as %s" % (line.table, line.role, line.source_edge)
