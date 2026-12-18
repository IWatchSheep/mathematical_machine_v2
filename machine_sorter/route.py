"""S.OP.ROUTE and S.OP.ASSEMBLE. Selection, joins, and copying only."""

import hashlib
import re

from machine_exchange import Document, decode_document

from machine_sorter.container import open_container
from machine_sorter.generate import registry_for
from machine_sorter.schemas import (
    DASH,
    INTEGER_TYPES,
    RATIONAL_TYPES,
    TEXT_TYPES,
    tagged_schema,
)
from machine_sorter.sort import SortOutcome, sort_tagged, tag_payload
from machine_sorter.support import (
    RejectionRow,
    WriterContext,
    freeze,
    maybe,
    order_rejections,
    rejection_csv,
    same_value,
)

_RECORD_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")

# Removing the cardinality check is the route mutation. S.V9.
ROUTE_STEPS = {}


class RouteOutcome:
    __slots__ = (
        "outcome", "records", "rejections", "csv_bytes", "problems",
        "identity_only", "step", "sources",
    )

    def __init__(self, outcome, records=(), rejections=(), csv_bytes=b"",
                 problems=(), identity_only=(), step=0, sources=()):
        self.outcome = outcome
        self.records = records
        self.rejections = rejections
        self.csv_bytes = csv_bytes
        self.problems = problems
        self.identity_only = identity_only
        self.step = step
        self.sources = sources

    @property
    def complete(self):
        return self.outcome == "routed" and not self.problems and not self.identity_only


def route(producer_bytes, edge_id, source_context, rule_bytes,
          architecture_bytes, rules_sha256, architecture_sha256, caller):
    container = open_container(
        rule_bytes, architecture_bytes, rules_sha256, architecture_sha256,
    )
    if not _container_ok(container):
        return container
    edge = container.index["edges"].get(edge_id)
    if edge is None or not _reader_ok(container, edge, caller):
        row = RejectionRow("unauthorized-reader", step=0, rule_id=edge_id or "")
        return RouteOutcome("unauthorized-reader", rejections=(row,),
                            csv_bytes=rejection_csv((row,)))
    producer = _decode_producer(producer_bytes, container, edge["from_bundle"])
    if type(producer) is not Document:
        return producer
    steps = [
        row for row in container.index["edge_steps"] if row["edge_id"] == edge_id
    ]
    pipelines = {}
    for step in steps:
        pipelines.setdefault(step["pipeline"], []).append(step)
    records = []
    problems = []
    identity_only = []
    sources = []
    for pipeline in sorted(pipelines):
        group = sorted(pipelines[pipeline], key=lambda item: item["step"])
        outcome = _pipeline(
            group, producer, edge, source_context, producer_bytes,
            container, records, problems, identity_only, sources,
        )
        if outcome is not None:
            return outcome
    map_rows = [
        row for row in container.index["edge_maps"] if row["edge_id"] == edge_id
    ]
    verified_problems, verified_identity, _complete = verify_sources(
        producer, sources, map_rows, producer_bytes, container, records,
    )
    problems.extend(verified_problems)
    identity_only.extend(verified_identity)
    rejections = _contribution_checks(
        records, container, edge["to_bundle"], source_context,
    )
    if rejections:
        ordered = order_rejections(rejections)
        return RouteOutcome(
            "routing-error", (), ordered, rejection_csv(ordered),
        )
    if problems or identity_only:
        return RouteOutcome(
            "routed", tuple(records), (), b"", tuple(problems),
            tuple(identity_only), sources=tuple(sources),
        )
    return RouteOutcome(
        "routed", tuple(records), (), b"", (), (), sources=tuple(sources),
    )


def _container_ok(container):
    return type(container).__name__ == "Container"


def _reader_ok(container, edge, caller):
    section = container.index["sections"].get(edge["to_bundle"])
    if section is None:
        return False
    if caller == section["owner"]:
        return True
    for row in container.index["tables"]:
        if caller in row.get("consumers", ()):
            return True
    return False


def _decode_producer(data, container, bundle):
    registry = registry_for(container.registry, bundle)
    return decode_document(data, registry)


def _pipeline(steps, producer, edge, context, producer_bytes, container,
              records, problems, identity_only, sources):
    tuples = []
    for step in steps:
        op = step["op"]
        if op == "start":
            tuples = _rows(producer, step["table"])
        elif op == "join":
            tuples = _join(tuples, producer, step)
        elif op == "filter":
            tuples = _filter(tuples, step)
            if step.get("cardinality"):
                failed = _expect(tuples, step, edge["edge_id"])
                if failed is not None:
                    return failed
        elif op == "expect":
            failed = _expect(tuples, step, edge["edge_id"])
            if failed is not None:
                return failed
        elif op == "status":
            failed = _status(tuples, step, edge["edge_id"])
            if failed is not None:
                return failed
    last = _last_cardinality(steps)
    maps = [
        row for row in container.index["edge_maps"]
        if row["edge_id"] == edge["edge_id"] and row["pipeline"] == steps[0]["pipeline"]
    ]
    if not tuples and last in {"zero-or-more", "zero-or-one"} and any(
        item["to_kind"] == "cell" for item in maps
    ):
        table = maps[0].get("to_table")
        if table:
            records.append({
                "record_id": edge["edge_id"] + "-" + steps[0]["pipeline"] + "-empty",
                "kind": "empty-table",
                "tag": table,
            })
        return None
    digest = hashlib.sha256(producer_bytes).hexdigest()
    for item in maps:
        for row in tuples:
            built = _map_one(
                item, row, context, edge, digest, producer_bytes, container,
            )
            if built is None:
                problems.append(item["item"])
                continue
            cell, source, problem = built
            if _collision(records, cell):
                row_rejection = RejectionRow(
                    "routing-error", step=item.get("step", 0),
                    record=cell["record_id"], reason="map-collision",
                    table=cell.get("_table", ""), column=cell.get("_column", ""),
                )
                return RouteOutcome(
                    "routing-error", (), (row_rejection,),
                    rejection_csv((row_rejection,)), step=step_number(steps),
                )
            records.append(cell)
            if source is not None:
                sources.append(source)
            if problem == "identity_only":
                identity_only.append(item["item"])
            elif problem:
                problems.append(problem)
    return None


def step_number(steps):
    return steps[-1]["step"] if steps else 0


def _rows(producer, table):
    value = None
    try:
        value = producer.payload.get(table)
    except KeyError:
        # The bundle field may differ from the table name.
        for key, item in producer.payload.fields:
            if key == table:
                value = item
    if value is None:
        for key, item in producer.payload.fields:
            if type(item) is tuple and item and getattr(item[0], "type_name", "") == table:
                value = item
                break
    if not value:
        return []
    found = []
    for row in value:
        found.append({table: freeze(row)})
    return found


def _join(tuples, producer, step):
    rights = _rows(producer, step["table"])
    joined = []
    for left in tuples:
        for right in rights:
            if _join_equal(left, right, step):
                merged = dict(left)
                merged.update(right)
                joined.append(merged)
    return joined


def _join_equal(left, right, step):
    for one, two in zip(step.get("on_left", ()), step.get("on_right", ())):
        if _column_value(left, one) != _column_value(right, two):
            if not same_value(_column_value(left, one), _column_value(right, two)):
                return False
    return True


def _filter(tuples, step):
    allowed = [_literal(item) for item in step.get("values", ())]
    return [
        row for row in tuples
        if _column_value(row, step["column"]) in allowed
        or any(same_value(_column_value(row, step["column"]), item) for item in allowed)
    ]


def _expect(tuples, step, edge_id):
    current = ROUTE_STEPS.get("expect", _expect_count)
    return current(tuples, step, edge_id)


def _expect_count(tuples, step, edge_id):
    count = len(tuples)
    cardinality = step.get("cardinality")
    ok = (
        (cardinality == "exactly-one" and count == 1)
        or (cardinality == "zero-or-one" and count <= 1)
        or (cardinality == "one-or-more" and count >= 1)
        or (cardinality == "zero-or-more")
    )
    if ok:
        return None
    row = RejectionRow(
        "routing-error", step=step["step"], rule_id=edge_id,
        reason=cardinality or "expect",
    )
    return RouteOutcome(
        "routing-error", (), (row,), rejection_csv((row,)), step=step["step"],
    )


def _status(tuples, step, edge_id):
    ok_values = [_literal(item) for item in step.get("ok_values", ())]
    blocked = [_literal(item) for item in step.get("blocked_values", ())]
    unknown = False
    blocked_hit = False
    for row in tuples:
        value = _column_value(row, step["column"])
        if value not in ok_values and value not in blocked:
            unknown = True
        elif value in blocked:
            blocked_hit = True
    if unknown:
        rejection = RejectionRow(
            "routing-error", step=step["step"], rule_id=edge_id, reason="status",
        )
        return RouteOutcome(
            "routing-error", (), (rejection,), rejection_csv((rejection,)),
            step=step["step"],
        )
    if blocked_hit:
        rejection = RejectionRow(
            "blocked", step=step["step"], rule_id=edge_id, reason="status",
        )
        return RouteOutcome(
            "blocked", (), (rejection,), rejection_csv((rejection,)),
            step=step["step"],
        )
    return None


def _last_cardinality(steps):
    found = None
    for step in steps:
        if step.get("cardinality"):
            found = step["cardinality"]
    return found


def _column_value(row, ref):
    if ref is None:
        return None
    if "." in ref:
        table, column = ref.split(".", 1)
        body = row.get(table, {})
        return body.get(column)
    for body in row.values():
        if type(body) is dict and ref in body:
            return body[ref]
    return None


def _literal(value):
    if type(value) is not dict:
        return value
    for name in ("text", "int", "bool", "rat"):
        if name in value:
            return value[name]
    return None


def _map_one(item, row, context, edge, digest, producer_bytes, container):
    del producer_bytes
    value = _column_value(row, item["from_ref"])
    if value is None:
        return None
    table = item["from_ref"].split(".", 1)[0]
    source_key = _declared_key(row.get(table, {}), container, table)
    record_id = _fit_id(
        edge["edge_id"] + "-" + item["pipeline"] + "-" + item["item"]
        + "-" + _key_token(source_key)
    )
    if item["to_kind"] == "scalar":
        cell = {
            "record_id": record_id,
            "kind": "scalar",
            "tag": item.get("to_field", ""),
            "_value": value,
        }
        # The consumer tag is Bundle.field. The caller stores to_field as that tag.
        if "." not in cell["tag"] and item.get("to_field"):
            cell["tag"] = item["to_field"]
    else:
        key = _destination_key(item, row, context, table, container)
        cell = {
            "record_id": record_id,
            "kind": "cell",
            "tag": item.get("to_table", "") + "." + item.get("to_column", ""),
            "key": key,
            "_table": item.get("to_table", ""),
            "_column": item.get("to_column", ""),
            "_value": value,
        }
    unit = _destination_unit(item, container)
    if unit is not None:
        cell["unit"] = unit
    # The destination tag keeps two columns of one source key distinct.
    if item["to_kind"] == "scalar":
        derived_table = cell["tag"] or table
    else:
        derived_table = cell["tag"] or item.get("to_table") or table
    if _RECORD_ID.fullmatch(derived_table) is None:
        derived_table = table
    source = {
        "ref_id": record_id,
        "derived_table": derived_table,
        "derived_key": cell.get("key", ()),
        "role": item["role"],
        "origin": "upstream",
        "source_document_sha256": digest,
        "source_run": context.from_run,
        "source_table": table,
        "source_key": source_key,
    }
    return cell, source, None


def _declared_key(fields, container, table):
    """Primary-key parts in the declared column order. Non-key fields are not copied."""

    names = ()
    for row in container.index["tables"]:
        if row["table"] == table:
            names = tuple(row["key_columns"])
            break
    types = {
        row["column"]: row["column_type"]
        for row in container.index["columns"]
        if row["table"] == table
    }
    parts = []
    for name in names:
        parts.append(_one_part(name, fields.get(name), types.get(name, "TEXT")))
    return tuple(parts)


def _one_part(name, value, kind):
    part = {"column": name}
    if kind in INTEGER_TYPES and type(value) is int and type(value) is not bool:
        part["int"] = value
    elif kind in RATIONAL_TYPES:
        part["rat"] = value
    else:
        part["text"] = value
    return part


def _key_token(parts):
    bits = []
    for part in parts:
        if "text" in part:
            bits.append(str(part["text"]))
        elif "int" in part:
            bits.append(str(part["int"]))
        elif "rat" in part:
            value = part["rat"]
            bits.append(str(value.numerator) + "d" + str(value.denominator))
        else:
            bits.append(part.get("column", "key"))
    return "-".join(bits) if bits else "nokey"


def _fit_id(raw):
    cleaned = []
    for character in raw:
        if character.isalnum() or character in "_.-":
            cleaned.append(character)
        else:
            cleaned.append("-")
    text = "".join(cleaned)
    if not text or not text[0].isalnum():
        text = "k" + text
    if _RECORD_ID.fullmatch(text):
        return text
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:8]
    return text[:55] + "-" + digest


def _destination_unit(item, container):
    if item["to_kind"] == "cell":
        table = item.get("to_table", "")
        column = item.get("to_column", "")
        for row in container.index["columns"]:
            if row["table"] == table and row["column"] == column and row["unit"] != DASH:
                return row["unit"]
        return None
    field_name = (item.get("to_field") or "").split(".")[-1]
    for row in container.index["bundles"]:
        if row["field"] == field_name and row.get("scalar_unit", DASH) != DASH:
            return row["scalar_unit"]
    return None


def _destination_key(item, row, context, table, container):
    mode = item["to_key"]
    if mode == "same-key":
        return _declared_key(row.get(table, {}), container, table)
    if mode == "from-columns":
        parts = []
        for name in item.get("key_columns", ()):
            value = _column_value(row, name)
            column = name.split(".")[-1]
            kind = _column_type(container, name.split(".")[0] if "." in name else table, column)
            parts.append(_one_part(column, value, kind))
        return tuple(parts)
    if mode == "fixture-qualified":
        parts = [{"column": "fixture_id", "text": context.fixture_id}]
        parts.extend(_declared_key(row.get(table, {}), container, table))
        return tuple(parts)
    return ()


def _column_type(container, table, column):
    for row in container.index["columns"]:
        if row["table"] == table and row["column"] == column:
            return row["column_type"]
    return "TEXT"


def _collision(records, cell):
    for prior in records:
        if prior["kind"] != cell["kind"] or prior["tag"] != cell["tag"]:
            continue
        if prior.get("key") == cell.get("key"):
            return True
    return False


def _typed_copy(record, bundle, container):
    """Give a mapped record the value slot SORT steps 5 and 6 read."""

    item = dict(record)
    if item.get("kind") == "scalar" and "." not in item.get("tag", ""):
        item["tag"] = bundle + "." + item["tag"]
    if item.get("kind") == "cell" and "unit" not in item and "." in item.get("tag", ""):
        table, column = item["tag"].split(".", 1)
        for row in container.index["columns"]:
            if row["table"] == table and row["column"] == column and row["unit"] != DASH:
                item["unit"] = row["unit"]
    if "_value" in item and not any(
        name in item for name in ("int", "rat", "text", "bool", "list")
    ):
        value = item["_value"]
        if type(value) is bool:
            item["bool"] = value
        elif type(value) is int:
            item["int"] = value
        elif type(value) is str:
            item["text"] = value
        elif type(value) is tuple:
            item["list"] = tuple(value)
        else:
            item["rat"] = value
    return item


def _key_identity(key):
    found = []
    for part in key or ():
        if type(part) is dict:
            found.append(tuple(sorted(
                (name, repr(part[name])) for name in part
            )))
        else:
            found.append(repr(part))
    return tuple(found)


def _contribution_checks(records, container, bundle, context):
    # Checks 3 through 6, and a duplicate cell inside this contribution.
    # Required fields, foreign keys, and cardinality are not checked here.
    # A failed check is routing-error at the caller. ED-18.
    del context
    if not records:
        return []
    from machine_sorter.sort import (
        _State,
        _bundle_fields,
        _columns,
        _step_keys,
        _step_tags,
        _step_units,
        _step_values,
    )
    state = _State(container.index, bundle)
    state.records = [
        freeze(_typed_copy(record, bundle, container)) for record in records
    ]
    state.sources_in = []
    state.columns = _columns(container.index)
    state.fields = _bundle_fields(container.index, bundle)
    _step_tags(state)
    _step_keys(state)
    _step_values(state)
    _step_units(state)
    seen = set()
    rejections = list(state.rejections)
    for record in records:
        if record.get("kind") != "cell":
            continue
        identity = (record.get("tag"), _key_identity(record.get("key")))
        if identity in seen:
            rejections.append(RejectionRow(
                "duplicate", step=7, record=record.get("record_id", ""),
                table=record.get("_table", ""), column=record.get("_column", ""),
            ))
        seen.add(identity)
    return rejections


def assemble(present_sources, required_ids, rule_bytes, architecture_bytes,
             rules_sha256, architecture_sha256, stage_context):
    container = open_container(
        rule_bytes, architecture_bytes, rules_sha256, architecture_sha256,
    )
    if not _container_ok(container):
        return container
    derived = []
    for source in present_sources:
        outcome = _derive(source, rule_bytes, architecture_bytes, rules_sha256,
                          architecture_sha256, stage_context)
        derived.append((source, outcome))
    # Classify every present contribution before waiting. ED-8.
    # Do not read records from an exchange refusal or a failed fixture SORT.
    refusal = _first_refusal(derived)
    if refusal is not None:
        return refusal
    errors = [item for item in derived if getattr(item[1], "outcome", "") == "routing-error"]
    blocked = [item for item in derived if getattr(item[1], "outcome", "") == "blocked"]
    if errors:
        rows = []
        for _source, outcome in errors + blocked:
            rows.extend(getattr(outcome, "rejections", ()) or ())
        ordered = order_rejections(rows)
        return RouteOutcome("routing-error", (), ordered, rejection_csv(ordered))
    if blocked:
        rows = []
        for _source, outcome in blocked:
            rows.extend(getattr(outcome, "rejections", ()) or ())
        return RouteOutcome("blocked", (), tuple(rows), rejection_csv(tuple(rows)))
    present_ids = {source.contributor_id for source, _outcome in derived}
    if any(name not in present_ids for name in required_ids):
        return RouteOutcome("waiting")
    section = container.index["sections"].get(stage_context.bundle)
    unauthorized = []
    for source, outcome in derived:
        del outcome
        if not _context_ok(source.context, section, container):
            unauthorized.append(RejectionRow(
                "unauthorized-writer", step=3, record=source.contributor_id,
                table=stage_context.bundle,
            ))
    if unauthorized:
        ordered = order_rejections(unauthorized)
        return RouteOutcome("unauthorized-writer", (), ordered, rejection_csv(ordered))
    conflict = _conflicts(derived)
    if conflict is not None:
        return conflict
    problems = []
    identity_only = []
    records = []
    sources = []
    for _source, outcome in derived:
        problems.extend(getattr(outcome, "problems", ()) or ())
        identity_only.extend(getattr(outcome, "identity_only", ()) or ())
        records.extend(outcome.records)
        sources.extend(getattr(outcome, "sources", ()) or ())
    if problems or identity_only:
        # N-1. Incomplete source evidence stays incomplete. It is not sorted
        # into a trusted request.
        return RouteOutcome(
            "routed", tuple(records), (), b"",
            tuple(problems), tuple(identity_only), sources=tuple(sources),
        )
    contributors = tuple(source.context for source, _outcome in derived)
    assembled = WriterContext(
        "assembled", rules_sha256, contributors=contributors,
    )
    tagged = _union_document(container, stage_context.bundle, records, sources)
    if type(tagged) is not Document:
        return tagged
    return sort_tagged(freeze(tagged.payload), assembled, container)


def _first_refusal(derived):
    """Exchange refusals and fixture SORT refusals are returned as themselves."""

    exchange = []
    sorts = []
    readers = []
    for _source, outcome in derived:
        name = type(outcome).__name__
        if name in {"Rejection", "CheckReport", "_Stopped"}:
            exchange.append(outcome)
        elif name == "SortOutcome" and not getattr(outcome, "accepted", False):
            sorts.append(outcome)
        elif getattr(outcome, "outcome", "") == "unauthorized-reader":
            readers.append(outcome)
    if exchange:
        return exchange[0]
    if sorts:
        return sorts[0]
    if readers:
        return readers[0]
    return None


def _derive(source, rule_bytes, architecture_bytes, rules_sha, arch_sha, stage):
    # Kind and edge identity are bound before any producer or fixture
    # bytes are decoded. An unknown kind is not read as a fixture.
    if not _contribution_bound(source):
        return _kind_refusal(source)
    if source.kind == "edge":
        container = open_container(
            rule_bytes, architecture_bytes, rules_sha, arch_sha,
        )
        if not _container_ok(container):
            return container
        edge = container.index["edges"].get(source.edge_id)
        # The destination bundle is the stage bundle. A different
        # destination is not routed. The reader check stays inside
        # route, before that function decodes the producer.
        if edge is not None and edge.get("to_bundle") != stage.bundle:
            return _kind_refusal(source)
        return route(
            source.producer_bytes, source.edge_id, source.context,
            rule_bytes, architecture_bytes, rules_sha, arch_sha, stage.caller,
        )
    # The claim is bound to these bytes before waiting. A mismatched
    # tagged wrapper is not read as destination records.
    if not _fixture_claim_ok(source):
        return _binding_refusal(source)
    container = open_container(rule_bytes, architecture_bytes, rules_sha, arch_sha)
    if not _container_ok(container):
        return container
    decoded = decode_document(source.producer_bytes, tagged_schema())
    sources = ()
    if type(decoded) is Document:
        if not _tagged_binding_ok(decoded.payload, container, stage.bundle):
            return _binding_refusal(source)
        records = tuple(
            freeze(item) for item in (maybe(decoded.payload, "records") or ())
        )
        sources = tuple(
            freeze(item) for item in (maybe(decoded.payload, "sources") or ())
        )
    else:
        original = decoded if type(decoded).__name__ == "Rejection" else decoded
        registry = registry_for(container.registry, stage.bundle)
        bundled = decode_document(source.producer_bytes, registry)
        if type(bundled) is not Document:
            return original
        tagged_records, tagged_sources = tag_payload(bundled, container, stage.bundle)
        records = tuple(freeze(item) for item in tagged_records)
        sources = tuple(freeze(item) for item in tagged_sources)
    rejections = _contribution_checks(records, container, stage.bundle, source.context)
    if rejections:
        # Checks 3 through 6. This is not an edge outcome. ED-18.
        ordered = order_rejections(rejections)
        return SortOutcome(False, ordered, rejection_csv(ordered))
    return RouteOutcome("routed", records, sources=sources)


def _context_ok(context, section, container):
    from machine_sorter.sort import _writer_permitted
    return _writer_permitted(context, section, container.index, container)


def _conflicts(derived):
    seen = {}
    empty = {}
    rows = set()
    for _source, outcome in derived:
        for record in outcome.records:
            table = _record_table(record)
            if record["kind"] == "empty-table":
                empty.setdefault(table, record)
            if record["kind"] in {"cell", "row"}:
                rows.add(table)
            identity = (record["kind"], record["tag"], tuple(
                _part_identity(part) for part in record.get("key", ())
            ))
            if record["kind"] in {"cell", "scalar"} and identity in seen:
                row = RejectionRow(
                    "contribution-conflict", step=2, record=record["record_id"],
                    table=table, column=record.get("tag", ""),
                )
                return RouteOutcome(
                    "contribution-conflict", (), (row,), rejection_csv((row,)),
                )
            seen[identity] = record
    for table, record in empty.items():
        if table in rows:
            row = RejectionRow(
                "contribution-conflict", step=2, record=record["record_id"],
                table=table,
            )
            return RouteOutcome(
                "contribution-conflict", (), (row,), rejection_csv((row,)),
            )
    return None


def _record_table(record):
    named = record.get("_table")
    if named:
        return named
    tag = record.get("tag") or ""
    if record.get("kind") == "cell" and "." in tag:
        return tag.split(".", 1)[0]
    return tag


def _part_identity(part):
    rat = part.get("rat")
    if type(rat).__name__ == "Rational":
        rat_id = (rat.numerator, rat.denominator)
    else:
        rat_id = None
    return (part.get("column"), part.get("int"), part.get("text"), rat_id)


def _union_document(container, bundle, records, sources):
    from machine_sorter.sort import encode_tagged
    encoded = encode_tagged(
        container, bundle, _public_records(records), sources,
    )
    if type(encoded) is not bytes:
        return encoded
    return decode_document(encoded, tagged_schema())


def verify_sources(document, loaded_sources, edge_maps, source_bytes, container, records):
    """V-1 through V-3 and X.V1 through X.V4.

    The source key is the table's primary key, in declared order.
    A copied value is compared for an upstream map and for a fixture
    binding. A comparison that cannot be performed because the source
    bytes or the binding were not supplied is identity_only.
    """

    problems = []
    identity_only = []
    if not source_bytes or document is None:
        for source in loaded_sources:
            identity_only.append(source.get("ref_id", ""))
        return tuple(problems), tuple(identity_only), False
    digest = hashlib.sha256(source_bytes).hexdigest()
    for source in loaded_sources:
        ref = source.get("ref_id", "")
        record = _record_for(records, ref)
        origin = source.get("origin")
        if origin == "upstream":
            if not source.get("source_run"):
                problems.append(ref)
                continue
            matched_map = _matching_map(source, record, edge_maps)
            if matched_map is None:
                problems.append(ref)
                continue
        elif origin == "fixture":
            if source.get("source_run"):
                problems.append(ref)
                continue
            matched_map = _matching_map(source, record, edge_maps)
            if matched_map is None:
                if _maps_touching(source, edge_maps):
                    problems.append(ref)
                else:
                    identity_only.append(ref)
                continue
        else:
            problems.append(ref)
            continue
        if source.get("source_document_sha256") != digest:
            problems.append(ref)
            continue
        table = source.get("source_table")
        declared = _primary_names(table, container)
        key = tuple(source.get("source_key") or ())
        names = tuple(part.get("column") for part in key)
        if declared is None or names != declared:
            problems.append(ref)
            continue
        if not _key_types_ok(key, table, container):
            problems.append(ref)
            continue
        matched = [
            row for row in _payload_rows(document, table)
            if _row_matches_key(row, key)
        ]
        if len(matched) != 1:
            problems.append(ref)
            continue
        column = matched_map.get("from_ref", "").split(".")[-1]
        if not column or column not in matched[0] or record is None:
            identity_only.append(ref)
            continue
        copied = _copied_value(record)
        if copied is None:
            identity_only.append(ref)
            continue
        source_value = matched[0].get(column)
        if copied != source_value and not same_value(copied, source_value):
            problems.append(ref)
    complete = not problems and not identity_only
    return tuple(problems), tuple(identity_only), complete


def _contribution_bound(source):
    """Exact fixture or edge kind, aligned with the writer context."""

    context = getattr(source, "context", None)
    if type(context) is not WriterContext:
        return False
    if source.kind not in {"fixture", "edge"} or context.kind != source.kind:
        return False
    if type(getattr(source, "producer_bytes", None)) is not bytes:
        return False
    if source.kind == "edge":
        edge_id = source.edge_id
        if not edge_id or edge_id != context.edge_id:
            return False
    return True


def _kind_refusal(source):
    row = RejectionRow(
        "not-accepted", step=1, record=getattr(source, "contributor_id", ""),
        reason="contribution-kind",
    )
    return SortOutcome(False, (row,), rejection_csv((row,)))


def _fixture_claim_ok(source):
    data = source.producer_bytes
    claimed = getattr(source.context, "fixture_document_sha256", "")
    if type(data) is not bytes or not claimed:
        return False
    return claimed == hashlib.sha256(data).hexdigest()


def _tagged_binding_ok(payload, container, bundle):
    return (
        maybe(payload, "ruleset_id") == container.index["ruleset_id"]
        and maybe(payload, "ruleset_version") == container.index["version"]
        and maybe(payload, "ruleset_sha256") == container.rules_sha256
        and maybe(payload, "bundle") == bundle
    )


def _binding_refusal(source):
    row = RejectionRow(
        "not-accepted", step=1, record=getattr(source, "contributor_id", ""),
        reason="fixture-binding",
    )
    return SortOutcome(False, (row,), rejection_csv((row,)))


def _primary_names(table, container):
    for row in container.index["tables"]:
        if row["table"] == table:
            return tuple(row["key_columns"])
    return None


def _maps_touching(source, maps):
    for item in maps:
        if item.get("role") != source.get("role"):
            continue
        table = item.get("from_ref", "").split(".", 1)[0]
        if table == source.get("source_table"):
            return True
    return False


def _copied_value(record):
    if "_value" in record:
        return record.get("_value")
    for name in ("text", "int", "rat", "bool"):
        if name in record:
            return record[name]
    return None


def _record_for(records, ref):
    for record in records:
        if record.get("record_id") == ref:
            return record
    return None


def _matching_map(source, record, maps):
    if record is None:
        return None
    for item in maps:
        if item.get("role") != source.get("role"):
            continue
        table = item.get("from_ref", "").split(".", 1)[0]
        if table != source.get("source_table"):
            continue
        if record.get("kind") == "scalar":
            field = item.get("to_field", "")
            tag = record.get("tag", "")
            if field and (field == tag or tag.endswith("." + field.split(".")[-1])):
                return item
        else:
            tag = item.get("to_table", "") + "." + item.get("to_column", "")
            if tag == record.get("tag"):
                return item
    return None


def _payload_rows(document, table):
    """Rows of one table. The bundle field name may differ from the table name."""

    wrapped = _rows(document, table)
    found = []
    for item in wrapped:
        body = item.get(table)
        if body is not None:
            found.append(body)
    return found


def _row_matches_key(fields, key):
    if not key:
        return False
    for part in key:
        name = part.get("column")
        if name not in fields:
            return False
        value = fields[name]
        if "text" in part and value != part["text"]:
            return False
        if "int" in part and value != part["int"]:
            return False
        if "rat" in part and not same_value(value, part["rat"]) and value != part["rat"]:
            return False
    return True


def _key_types_ok(key, table, container):
    types = {
        row["column"]: row["column_type"]
        for row in container.index["columns"]
        if row["table"] == table
    }
    if not key:
        return False
    for part in key:
        kind = types.get(part.get("column"))
        if kind is None or not _part_type_ok(part, kind):
            return False
    return True


def _part_type_ok(part, kind):
    present = [name for name in ("int", "rat", "text") if name in part]
    if len(present) != 1:
        return False
    if kind in INTEGER_TYPES:
        return present[0] == "int" and type(part["int"]) is int and type(part["int"]) is not bool
    if kind in RATIONAL_TYPES:
        return present[0] == "rat" and type(part["rat"]).__name__ == "Rational"
    if kind in TEXT_TYPES:
        return present[0] == "text" and type(part["text"]) is str
    return False


def _public_records(records):
    cleaned = []
    for record in records:
        item = {
            "record_id": record["record_id"],
            "kind": record["kind"],
            "tag": record["tag"],
        }
        if "key" in record:
            item["key"] = record["key"]
        if "_value" in record and record["kind"] in {"cell", "scalar"}:
            value = record["_value"]
            if type(value) is bool:
                item["bool"] = value
            elif type(value) is int:
                item["int"] = value
            elif type(value) is str:
                item["text"] = value
            else:
                item["rat"] = value
        for name in ("unit", "int", "rat", "text", "bool", "list"):
            if name in record and name not in item:
                item[name] = record[name]
        cleaned.append(item)
    return cleaned


class PresentSource:
    __slots__ = (
        "contributor_id", "kind", "edge_id", "producer_bytes", "context",
        "records",
    )

    def __init__(self, contributor_id, kind, context, producer_bytes,
                 edge_id="", records=()):
        self.contributor_id = contributor_id
        self.kind = kind
        self.context = context
        self.producer_bytes = producer_bytes
        self.edge_id = edge_id
        self.records = records


class StageContext:
    __slots__ = ("bundle", "caller", "command")

    def __init__(self, bundle, caller, command):
        self.bundle = bundle
        self.caller = caller
        self.command = command
