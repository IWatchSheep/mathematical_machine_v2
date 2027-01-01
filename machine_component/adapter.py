"""One request document in, one result document or one refusal out.

decode -> TAG -> SORT -> operation -> verification -> encode -> TAG -> SORT ->
encode with the producer header. README §G.12. No mathematical operation, no
file, no process, and no argument list. The operation is the project's own.

Three ways a request can end:
  success          the operation answered; "does not exist" is an answer.
  input-refusal    malformed or unsupported input. Nothing is published.
  internal-failure the program is wrong or its trusted rules are damaged.
"""

from contextlib import contextmanager
from dataclasses import dataclass, field
from fractions import Fraction

from machine_exchange import (
    BYTE_LIMIT, Document, Rational, Rejection, Tagged, decode_document,
    encode_document, fault, fingerprint_of_bytes, incoming, input_item,
    provenance, rational, rejection_package, tagged,
)
from machine_sorter.container import open_container
from machine_sorter.generate import registry_for
from machine_sorter.schemas import INTEGER_TYPES, RATIONAL_TYPES
from machine_sorter.sort import encode_tagged, sort_tagged, tag_payload
from machine_sorter.schemas import tagged_schema
from machine_sorter.support import Container, WriterContext, freeze

LOCAL_RUN = "f" * 32


class InputError(ValueError):
    """Malformed or unsupported input, with the place in the request."""

    def __init__(self, message, location="/payload"):
        super().__init__(message)
        self.location = location


@contextmanager
def located(location):
    """Turn a core's refusal of its arguments into a located input refusal.

    Only calls that build or check *supplied* values belong inside. A
    ``ValueError`` outside this block is an internal failure, not an input one.
    """

    try:
        yield
    except InputError:
        raise
    except (ValueError, TypeError) as refused:
        raise InputError(str(refused), location) from refused


@dataclass(frozen=True)
class Link:
    """One result row came from one request row.

    ``role`` None means: the row is a copy, keep the roles its sources had.
    ``default`` is the role used when the request row has no source of its own.
    """

    table: str
    key: tuple
    source_table: str
    source_key: tuple
    role: str | None = None
    default: str = "source"


@dataclass
class Result:
    """Result tables by field name, and the links to request rows."""

    fields: dict
    links: list = field(default_factory=list)


@dataclass(frozen=True)
class Component:
    """Trusted identity of one component.

    ``operations``: command -> function of the request. ``checks``: verification
    ID -> function of (request, result fields), true when the condition holds.
    Every check runs on every answer before anything is published. A false one
    is a defect of this program, so it ends as an internal failure.
    """

    component: str
    interface_version: str
    artifact_version: str
    rules: bytes
    architecture: bytes
    rules_sha256: str
    architecture_sha256: str
    operations: dict
    checks: dict

    def open(self):
        found = open_container(
            self.rules, self.architecture, self.rules_sha256, self.architecture_sha256,
        )
        return found if type(found) is Container else None


@dataclass(frozen=True)
class Outcome:
    status: str
    result: bytes | None = None
    error: bytes | None = None
    csv: bytes | None = None
    message: str = ""


class Request:
    """The sorted request. Rationals are ``Fraction``. Absent is ``None``."""

    def __init__(self, payload):
        self._fields = {name: plain(value) for name, value in payload.fields}

    def rows(self, name):
        """The rows of one table field; empty when the field is absent."""
        return list(self._fields.get(name) or ())

    def has(self, name):
        return name in self._fields

    def scalar(self, name):
        return self._fields.get(name)


def plain(value):
    if type(value) is Rational:
        return Fraction(value.numerator, value.denominator)
    if type(value) is Tagged:
        return {name: plain(item) for name, item in value.fields}
    if type(value) is tuple:
        return tuple(plain(item) for item in value)
    return value


def wire(value):
    if type(value) is Fraction:
        return rational(value.numerator, value.denominator)
    if type(value) in (tuple, list):
        return [wire(item) for item in value]
    return value


def one_document(request, rows, producers, location="/payload/sources"):
    """Refuse rows that one producer document must have given and did not. §G.1.4, §G.6.

    ``rows``: (table, key) of request rows. ``producers``: table -> (source
    table, role) of the edge that fills it. Returns the origin of the rows:
    "upstream", "fixture", or "request" when no row has a source of its own.
    Part of the rows with a source and part without is a broken lineage.
    """

    known = {}
    for ref in request.rows("sources"):
        key = tuple(next(part[name] for name in ("int", "rat", "text") if name in part) for part in ref["derived_key"])
        known.setdefault((ref["derived_table"], key), []).append(ref)
    found = set()
    for table, key in rows:
        refs = known.get((table, tuple(key)), ())
        if not refs:
            found.add(("request", None, None))
        for ref in refs:
            if ref["origin"] == "upstream" and (ref["source_table"], ref["role"]) != producers[table]:
                raise InputError("a %s row names a source of another table or role" % table, location)
            found.add((ref["origin"], ref["source_document_sha256"], ref.get("source_run")))
    if len(found) != 1:
        raise InputError("the %s rows do not come from one document" % ", ".join(sorted({table for table, _key in rows})), location)
    return found.pop()[0]


def _refusal(items):
    packed = rejection_package(items)
    return Outcome("input-refusal", error=packed.error_bytes, csv=packed.csv_bytes, message=items[0].message or "")


def _internal(message):
    packed = rejection_package([fault("type-constraint", "/internal", message=message)])
    return Outcome("internal-failure", error=packed.error_bytes, csv=packed.csv_bytes, message=message)


def _place(row):
    return "/" + "/".join(str(part) for part in ("payload", row.table, row.key, row.column) if part)


def admit(container, bundle, data, context):
    """Decode, TAG, SORT. Returns the payload, or the refusals to report."""

    document = decode_document(data, registry_for(container.registry, bundle))
    if type(document) is not Document:
        if type(document) is not Rejection:
            raise RuntimeError("the generated schema is not usable")
        return None, document
    records, sources = tag_payload(document, container, bundle)
    wire = encode_tagged(container, bundle, records, sources)
    again = decode_document(wire, tagged_schema()) if type(wire) is bytes else wire
    if type(again) is not Document:
        raise RuntimeError("TAG did not give a tagged document")
    outcome = sort_tagged(freeze(again.payload), context, container)
    if outcome.accepted is not True:
        return None, [
            fault("type-constraint", _place(row), message=row.check + (": " + row.reason if row.reason else ""))
            for row in outcome.rejections
        ]
    wrong = key_conditions(container, outcome.payload)
    return (None, wrong) if wrong else (outcome.payload, None)


def key_conditions(container, payload):
    """The `when` rules whose deciding column is a key column. README §G.4.4.1, SORT step 8.

    The accepted sorter judges the conditions of ordinary columns. It does not
    judge one whose deciding column belongs to the primary key, such as
    TerminalSpan.status, so the rest of the rule is enforced here. Nothing of
    the accepted sorter is changed.
    """

    keys = {(row["table"], row["column"]) for row in container.index["columns"] if row["is_key"]}
    rules = [row for row in container.index["conditions"] if (row["table"], row["when_column"]) in keys]
    found = []
    for name, value in payload.fields:
        for row in value if type(value) is tuple else ():
            if type(row) is not Tagged:
                continue
            cells = dict(row.fields)
            for rule in rules:
                if rule["table"] == row.type_name and (rule["column"] in cells) != (cells[rule["when_column"]] in rule["when_values"]):
                    found.append(fault("type-constraint", "/payload/%s/%s" % (row.type_name, rule["column"]), message="condition: %s is %s" % (
                        rule["when_column"], cells[rule["when_column"]])))
    return found


def key_parts(container, table, key):
    columns = {row["column"]: row for row in container.index["columns"] if row["table"] == table}
    names = next(row["key_columns"] for row in container.index["tables"] if row["table"] == table)
    if len(names) != len(key):
        raise RuntimeError("a link does not name the whole key of " + table)
    parts = []
    for name, value in zip(names, key):
        kind = columns[name]["column_type"]
        slot = "int" if kind in INTEGER_TYPES else "rat" if kind in RATIONAL_TYPES else "text"
        parts.append(tagged("KeyPart", {"column": name, slot: wire(value)}))
    return parts


def source_refs(container, links, request, request_sha256):
    """README §G.1.4: point at the original sources, not at this request.

    A request row without sources of its own was supplied by the person or the
    test. Its request document is then the source, with origin ``fixture``.
    """

    known = {}
    for ref in request.rows("sources"):
        key = tuple(next(part[name] for name in ("int", "rat", "text") if name in part) for part in ref["derived_key"])
        known.setdefault((ref["derived_table"], key), []).append(ref)
    found, seen = [], set()
    for link in links:
        here = known.get((link.source_table, tuple(link.source_key)))
        for ref in here or [None]:
            if ref is None:
                row = {
                    "role": link.role or link.default, "origin": "fixture",
                    "source_document_sha256": request_sha256, "source_table": link.source_table,
                }
                source_key = key_parts(container, link.source_table, link.source_key)
            else:
                row = {name: ref[name] for name in ("origin", "source_document_sha256", "source_run", "source_table") if name in ref}
                row["role"] = link.role or ref["role"]
                source_key = [tagged("KeyPart", {n: wire(v) for n, v in part.items()}) for part in ref["source_key"]]
            identity = (link.table, tuple(link.key), row["role"], row["source_document_sha256"], row["source_table"], repr(source_key))
            if identity in seen:
                continue
            seen.add(identity)
            row.update(
                ref_id="s%d" % (len(found) + 1), derived_table=link.table,
                derived_key=key_parts(container, link.table, link.key), source_key=source_key,
            )
            found.append(tagged("SourceRef", row))
    return found


def tagged_fields(container, bundle, fields):
    tables = {row["field"]: row.get("table") for row in container.index["bundles"] if row["bundle"] == bundle}
    if set(fields) - set(tables):
        raise RuntimeError("a result field is not in " + bundle)
    body = {}
    for name, value in fields.items():
        if tables[name] is None:
            body[name] = wire(value)
        else:
            body[name] = [
                tagged(tables[name], {key: wire(cell) for key, cell in row.items() if cell is not None})
                for row in value
            ]
    return body


def handle(component, command, data, run_id=LOCAL_RUN):
    """Answer one request. Every outcome is explicit; nothing is guessed."""

    if command not in component.operations:
        return _refusal([fault("type-constraint", "/command", message="unknown command")])
    try:
        return _handle(component, command, data, run_id)
    except Exception as broken:  # noqa: BLE001  one boundary; reported as exit 1
        return _internal("%s: %s" % (type(broken).__name__, broken))


def _handle(component, command, data, run_id):
    container = component.open()
    if container is None:
        return _internal("the trusted rule documents are not the pinned ones")
    rule = container.index["commands"][command]
    name = component.component
    payload, refused = admit(container, rule["request_bundle"], data, WriterContext(
        "fixture", component.rules_sha256, command=command,
        fixture_document_sha256=fingerprint_of_bytes(data), to_stage=name + "." + command,
    ))
    if type(refused) is Rejection:
        return Outcome("input-refusal", error=refused.error_bytes, csv=refused.csv_bytes, message="exchange")
    if payload is None:
        return _refusal(refused)
    request = Request(payload)
    try:
        answer = component.operations[command](request)
    except InputError as error:
        return _refusal([fault("type-constraint", error.location, message=str(error))])
    for identity, holds in component.checks.items():
        if holds(request, answer.fields) is not True:
            return _internal("verification failed: " + identity)
    bundle = rule["result_bundle"]
    body = tagged_fields(container, bundle, answer.fields)
    sources = source_refs(container, answer.links, request, fingerprint_of_bytes(data))
    if sources:
        body["sources"] = sources
    header = (container.index["schema"], container.index["schema_version"])
    registry = registry_for(container.registry, bundle)
    plain = encode_document(incoming(*header, tagged(bundle, body)), registry)
    if type(plain) is not bytes:
        if type(plain) is Rejection and any(item.class_name == "resource-limit" for item in plain.faults):
            return _refusal([fault("type-constraint", "/payload", message="the result would exceed the %d byte document limit" % BYTE_LIMIT)])
        return _internal("the result is not encodable: %r" % (getattr(plain, "faults", plain),))
    payload, refused = admit(container, bundle, plain, WriterContext(
        "invocation", component.rules_sha256, component=name, command=command, run_id=run_id,
    ))
    if payload is None:
        return _internal("the result does not satisfy its own rules: %r" % (refused,))
    final = encode_document(incoming(*header, payload, provenance(
        name, component.interface_version, component.artifact_version,
        [input_item("input.json", fingerprint_of_bytes(data))],
    )), registry)
    if type(final) is not bytes:
        return _refusal([fault("type-constraint", "/payload", message="the result would exceed the %d byte document limit" % BYTE_LIMIT)])
    return Outcome("success", result=final)
