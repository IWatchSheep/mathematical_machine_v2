"""S.OP.SORT, S.OP.TAG, and normalize. No partial bundle is returned."""

from machine_exchange import (
    Document,
    Rational,
    Rejection,
    encode_document,
    incoming,
    rational,
    tagged,
)

from machine_sorter.generate import registry_for
from machine_sorter.schemas import (
    DASH,
    INTEGER_TYPES,
    RATIONAL_TYPES,
    TAGGED_ID,
    TAGGED_VERSION,
    TEXT_TYPES,
    tagged_schema,
)
from machine_sorter.support import (
    RejectionRow,
    compare,
    freeze,
    key_spelling,
    maybe,
    order_rejections,
    rejection_csv,
    rows_of,
    same_value,
)

# Replacing a name with a no-op is the mutation seam. S.V9.
STEPS = {}


class SortOutcome:
    __slots__ = (
        "accepted", "rejections", "csv_bytes", "document_bytes",
        "placements", "payload",
    )

    def __init__(self, accepted, rejections=(), csv_bytes=b"",
                 document_bytes=None, placements=(), payload=None):
        self.accepted = accepted
        self.rejections = rejections
        self.csv_bytes = csv_bytes
        self.document_bytes = document_bytes
        self.placements = placements
        self.payload = payload


class _State:
    def __init__(self, index, bundle):
        self.index = index
        self.bundle = bundle
        self.rejections = []
        self.admitted = []
        self.rejected_ids = set()
        self.sources = []


def _run(name, function, state):
    current = STEPS.get(name, function)
    current(state)


def _reject(state, check, step, record, table="", key="", column=""):
    state.rejections.append(RejectionRow(
        check, step=step, record=record or "", table=table, key=key,
        column=column,
    ))


def _columns(index):
    found = {}
    for row in index["columns"]:
        found.setdefault(row["table"], []).append(row)
    for group in found.values():
        group.sort(key=lambda row: row["position"])
    return found


def _bundle_fields(index, bundle):
    return [row for row in index["bundles"] if row["bundle"] == bundle]


def sort_tagged(decoded, context, container):
    """SORT after the tagged document has already been decoded."""

    index = container.index
    if (
        decoded.get("ruleset_sha256") != container.rules_sha256
        or decoded.get("ruleset_id") != index["ruleset_id"]
        or decoded.get("ruleset_version") != index["version"]
    ):
        row = RejectionRow("ruleset-not-approved", step=1)
        return SortOutcome(False, (row,), rejection_csv((row,)))
    bundle = decoded.get("bundle")
    section = index["sections"].get(bundle)
    if section is None or not _writer_permitted(context, section, index, container):
        row = RejectionRow("unauthorized-writer", step=3, table=bundle or "")
        return SortOutcome(False, (row,), rejection_csv((row,)))
    state = _State(index, bundle)
    state.records = [freeze(item) for item in decoded.get("records")]
    state.sources_in = [
        freeze(item) for item in (decoded.get("sources") or ())
    ]
    state.columns = _columns(index)
    state.fields = _bundle_fields(index, bundle)
    _run("step3", _step_tags, state)
    _run("step4", _step_keys, state)
    _run("sources", _step_sources, state)
    _run("step5", _step_values, state)
    _run("step6", _step_units, state)
    _run("step7", _step_group, state)
    _run("step8", _step_rows, state)
    _run("step9", _step_references, state)
    _run("step10", _step_cardinality, state)
    if state.rejections:
        ordered = order_rejections(state.rejections)
        return SortOutcome(False, ordered, rejection_csv(ordered))
    payload, placements = _encode_payload(state, container)
    if state.rejections or payload[0] is None:
        ordered = order_rejections(state.rejections)
        return SortOutcome(False, ordered, rejection_csv(ordered))
    return SortOutcome(
        True, (), b"", payload[0], placements, payload[1],
    )


def _writer_permitted(context, section, index, container):
    if context is None or context.ruleset_sha256 != container.rules_sha256:
        return False
    if section["role"] == "output":
        command = index["commands"].get(section["command"])
        return (
            context.kind == "invocation"
            and context.component == section["owner"]
            and context.command == section["command"]
            and command is not None
            and command["result_bundle"] == section["bundle"]
            and bool(context.run_id)
        )
    if context.kind == "fixture":
        return context.command == section["command"] and any(
            row["kind"] == "fixture" and row["bundle"] == section["bundle"]
            for row in index["writer_rows"]
        )
    if context.kind == "edge":
        edge = index["edges"].get(context.edge_id)
        return (
            edge is not None
            and edge["to_bundle"] == section["bundle"]
            and context.command == section["command"]
            and any(
                row["kind"] == "edge"
                and row["bundle"] == section["bundle"]
                and row.get("edge_id") == context.edge_id
                for row in index["writer_rows"]
            )
        )
    if context.kind == "assembled":
        # Each contributor is authorized for this same section. An assembled
        # contributor is not recursed into; the kind check stops that.
        return bool(context.contributors) and all(
            item.kind in {"fixture", "edge"}
            and _writer_permitted(item, section, index, container)
            for item in context.contributors
        )
    return False


def _step_tags(state):
    seen = set()
    for record in state.records:
        record_id = record.get("record_id", "")
        if record_id in seen:
            _reject(state, "duplicate", 7, record_id)
            continue
        seen.add(record_id)
        kind = record.get("kind")
        tag = record.get("tag", "")
        if kind in {"cell", "row", "empty-table"}:
            table, column = _split_tag(tag, kind)
            column_row = None
            if kind == "cell":
                column_row = _find_column(state, table, column)
                if column_row is None:
                    _reject(state, "unknown-tag", 3, record_id, table or "", column=column or "")
                    continue
                if column_row["is_key"]:
                    _reject(state, "key-tagged", 3, record_id, table, column=column)
                    continue
            elif table not in state.columns:
                _reject(state, "unknown-tag", 3, record_id, table or "")
                continue
            record["_table"] = table
            record["_column"] = column
            record["_column_row"] = column_row
        elif kind == "scalar":
            field_row = _find_scalar(state, tag)
            if field_row is None:
                _reject(state, "unknown-tag", 3, record_id, state.bundle, column=tag)
                continue
            record["_field"] = field_row
        else:
            _reject(state, "unknown-tag", 3, record_id)
            continue
        state.admitted.append(record)


def _split_tag(tag, kind):
    if kind == "cell" and "." in tag:
        table, column = tag.split(".", 1)
        return table, column
    return tag, ""


def _find_column(state, table, column):
    for row in state.columns.get(table, ()):
        if row["column"] == column:
            return row
    return None


def _find_scalar(state, tag):
    prefix = state.bundle + "."
    if not tag.startswith(prefix):
        return None
    name = tag[len(prefix):]
    for row in state.fields:
        if row["field"] == name and row["field_kind"] == "scalar":
            return row
    return None


def _step_keys(state):
    kept = []
    for record in state.admitted:
        if record["kind"] not in {"cell", "row"}:
            kept.append(record)
            continue
        table = record["_table"]
        keys = next(
            row["key_columns"] for row in state.index["tables"] if row["table"] == table
        )
        parts = record.get("key", ())
        if not _key_matches(parts, keys, state.columns.get(table, ())):
            _reject(state, "bad-key", 4, record["record_id"], table)
            continue
        record["_key"] = _key_tuple(parts, state.columns.get(table, ()))
        kept.append(record)
    state.admitted = kept


def _key_matches(parts, keys, columns):
    if len(parts) != len(keys):
        return False
    by_name = {row["column"]: row for row in columns}
    for part, name in zip(parts, keys):
        if part.get("column") != name:
            return False
        kind = by_name[name]["column_type"]
        if not _part_kind(part, kind):
            return False
    return True


def _part_kind(part, kind):
    present = [name for name in ("int", "rat", "text") if name in part]
    if len(present) != 1:
        return False
    if kind in INTEGER_TYPES:
        return present[0] == "int" and type(part["int"]) is int and type(part["int"]) is not bool
    if kind in RATIONAL_TYPES:
        return present[0] == "rat" and type(part["rat"]) is Rational
    if kind in TEXT_TYPES:
        return present[0] == "text" and type(part["text"]) is str
    return False


def _key_tuple(parts, columns):
    by_name = {row["column"]: row for row in columns}
    found = []
    for part in parts:
        kind = by_name[part["column"]]["column_type"]
        if kind in INTEGER_TYPES:
            value = part["int"]
        elif kind in RATIONAL_TYPES:
            value = part["rat"]
        else:
            value = part["text"]
        found.append((part["column"], kind, value))
    return tuple(found)


def _step_sources(state):
    seen_id = set()
    seen_tuple = set()
    kept = []
    for source in state.sources_in:
        ref_id = source.get("ref_id", "")
        identity = (
            source.get("derived_table"),
            _frozen_key(source.get("derived_key", ())),
            source.get("role"),
            source.get("source_document_sha256"),
            source.get("source_table"),
            _frozen_key(source.get("source_key", ())),
        )
        if ref_id in seen_id or identity in seen_tuple:
            _reject(state, "duplicate", 7, ref_id, source.get("derived_table", ""))
            continue
        origin = source.get("origin")
        has_run = "source_run" in source
        if (origin == "upstream") != has_run:
            _reject(state, "condition", 8, ref_id, source.get("derived_table", ""))
            continue
        seen_id.add(ref_id)
        seen_tuple.add(identity)
        kept.append(source)
    state.sources = kept


def _frozen_key(parts):
    found = []
    for part in parts:
        if "int" in part:
            found.append((part.get("column"), "int", part["int"]))
        elif "rat" in part:
            ratio = part["rat"]
            found.append((part.get("column"), "rat", ratio.numerator, ratio.denominator))
        else:
            found.append((part.get("column"), "text", part.get("text")))
    return tuple(found)


def _step_values(state):
    for record in state.admitted:
        if record["kind"] not in {"cell", "scalar"}:
            continue
        rule = record.get("_column_row") or record.get("_field")
        kind = rule["column_type"] if "_column_row" in record else rule["scalar_type"]
        value, value_kind = _cell_value(record)
        table = record.get("_table", state.bundle)
        column = rule.get("column") or rule.get("field")
        if value_kind != _family(kind):
            _reject(state, "wrong-type", 5, record["record_id"], table, column=column)
            record["_invalid"] = True
            continue
        if kind == "ENUM":
            allowed = rule.get("enum_values") or rule.get("scalar_enum_values") or ()
            if value not in allowed:
                _reject(state, "bad-enum", 5, record["record_id"], table, column=column)
                record["_invalid"] = True
                continue
        if not _constraints_ok(rule, kind, value):
            _reject(state, "constraint", 5, record["record_id"], table, column=column)
            record["_invalid"] = True
            continue
        record["_value"] = value
        record["_value_kind"] = kind


def _family(kind):
    if kind in INTEGER_TYPES:
        return "int"
    if kind in RATIONAL_TYPES:
        return "rat"
    if kind == "BOOL":
        return "bool"
    if kind == "LIST":
        return "list"
    if kind == "KEY":
        return "key"
    if kind in TEXT_TYPES:
        return "text"
    return ""


def _cell_value(record):
    present = [
        name for name in ("int", "rat", "text", "bool", "list", "key_value")
        if name in record
    ]
    if len(present) != 1:
        return None, ""
    name = present[0]
    value = record[name]
    if name == "list":
        return tuple(_value_row(item) for item in value), "list"
    if name == "key_value":
        return value, "key"
    if name == "int" and (type(value) is bool or type(value) is not int):
        return None, ""
    if name == "bool" and type(value) is not bool:
        return None, ""
    if name == "rat" and type(value) is not Rational:
        return None, ""
    return value, name if name != "key_value" else "key"


def _value_row(item):
    present = [name for name in ("int", "rat", "text", "bool") if name in item]
    if len(present) != 1:
        return None
    return item[present[0]]


def _constraints_ok(rule, kind, value):
    for constraint in rule.get("constraints", ()):
        if not _one_constraint(constraint, kind, value):
            return False
    return True


def _one_constraint(constraint, kind, value):
    if constraint == "S.C.nonneg":
        return _number(value) >= 0
    if constraint == "S.C.nonzero":
        return _number(value) != 0
    if constraint == "S.C.unit-interval":
        number = _number(value)
        return number >= 0 and number <= 1
    if constraint == "S.C.nonempty-list":
        return type(value) is tuple and len(value) > 0
    if constraint == "S.C.strictly-increasing":
        return _increasing(value, kind)
    if constraint == "S.C.unique-elements":
        return _unique(value)
    return False


def _number(value):
    if type(value) is Rational:
        return value.numerator / value.denominator
    return value


def _increasing(value, kind):
    if type(value) is not tuple:
        return False
    item_kind = kind if kind in INTEGER_TYPES or kind in RATIONAL_TYPES else "INT"
    # List item type is carried on the rule. Integer lists compare as integers.
    for left, right in zip(value, value[1:]):
        if type(left) is str:
            if not (left < right):
                return False
        elif type(left) is Rational:
            if compare(left, right, "RAT") >= 0:
                return False
        else:
            if type(left) is bool or not (type(left) is int and left < right):
                return False
    del item_kind
    return True


def _unique(value):
    if type(value) is not tuple:
        return False
    seen = []
    for item in value:
        if any(same_value(item, prior) for prior in seen):
            return False
        seen.append(item)
    return True


def _step_units(state):
    for record in state.admitted:
        if record["kind"] not in {"cell", "scalar"}:
            continue
        rule = record.get("_column_row") or record.get("_field")
        expected = rule.get("unit", rule.get("scalar_unit", DASH))
        present = record.get("unit", None)
        table = record.get("_table", state.bundle)
        column = rule.get("column") or rule.get("field")
        if expected == DASH:
            bad = present is not None
        else:
            bad = present != expected
        if bad:
            _reject(state, "wrong-unit", 6, record["record_id"], table, column=column)
            record["_invalid"] = True


def _step_group(state):
    groups = {}
    scalars = {}
    empty = {}
    for record in list(state.admitted):
        if record["kind"] == "empty-table":
            table = record["_table"]
            if table in empty:
                _reject(state, "duplicate", 7, record["record_id"], table)
                state.admitted.remove(record)
            else:
                empty[table] = record
            continue
        if record["kind"] == "scalar":
            name = record["_field"]["field"]
            prior = scalars.get(name)
            if prior is None:
                scalars[name] = record
            elif _same_cell(prior, record):
                _reject(state, "duplicate", 7, prior["record_id"], state.bundle, column=name)
                prior["_invalid"] = True
                record["_invalid"] = True
            else:
                _reject(state, "conflict", 7, prior["record_id"], state.bundle, column=name)
                prior["_invalid"] = True
                record["_invalid"] = True
            continue
        if record["kind"] not in {"cell", "row"}:
            continue
        identity = (record["_table"], record["_key"])
        groups.setdefault(identity, []).append(record)
    cells = {}
    for identity, group in groups.items():
        for record in group:
            if record["kind"] != "cell":
                continue
            column = record["_column"]
            prior = cells.get((identity, column))
            if prior is None:
                cells[(identity, column)] = record
                continue
            table, key = identity
            spelling = key_spelling(key)
            if _same_cell(prior, record):
                _reject(state, "duplicate", 7, prior["record_id"], table, spelling, column)
            else:
                _reject(state, "conflict", 7, prior["record_id"], table, spelling, column)
            prior["_invalid"] = True
            record["_invalid"] = True
    state.groups = groups
    state.empty = empty


def _same_cell(left, right):
    if left.get("_invalid") or right.get("_invalid"):
        return left.get("_value", None) == right.get("_value", None) and "_value" in left and "_value" in right
    return "_value" in left and "_value" in right and same_value(left["_value"], right["_value"])


def _step_rows(state):
    relations = [
        row for row in state.index["relations"]
    ]
    conditions = list(state.index["conditions"])
    for (table, key), group in state.groups.items():
        columns = {row["column"]: row for row in state.columns.get(table, ())}
        present = {}
        valid = {}
        for record in group:
            if record["kind"] != "cell":
                continue
            present[record["_column"]] = record
            if not record.get("_invalid"):
                valid[record["_column"]] = record
        spelling = key_spelling(key)
        record_id = group[0]["record_id"]
        for column, rule in columns.items():
            if rule["is_key"] or rule["presence"] != "required":
                continue
            if column not in present:
                _reject(state, "missing-required", 8, record_id, table, spelling, column)
        _conditions(state, table, key, present, valid, conditions, spelling, record_id)
        for relation in relations:
            if relation["table"] != table:
                continue
            left = valid.get(relation["left"])
            right = valid.get(relation["right"])
            if left is None or right is None:
                continue
            if not _relation_holds(left["_value"], right["_value"], relation["op"]):
                _reject(state, "relation", 8, record_id, table, spelling, relation["left"])


def _conditions(state, table, key, present, valid, conditions, spelling, record_id):
    relevant = [row for row in conditions if row["table"] == table]
    pending = list(relevant)
    resolved = set()
    while pending:
        progress = False
        rest = []
        for row in pending:
            if row["when_column"] not in resolved and any(
                other["column"] == row["when_column"] for other in relevant
            ):
                rest.append(row)
                continue
            progress = True
            resolved.add(row["column"])
            controller = valid.get(row["when_column"])
            if row["when_column"] in present and controller is None:
                continue
            if controller is None:
                if row["when_column"] not in present:
                    # An absent controller is not judged when it is optional.
                    continue
                _reject(state, "condition", 8, record_id, table, spelling, row["column"])
                continue
            value = _controller_text(controller)
            should = value in row["when_values"]
            is_present = row["column"] in present
            if should != is_present:
                _reject(state, "condition", 8, record_id, table, spelling, row["column"])
        if not progress:
            for row in rest:
                _reject(state, "condition", 8, record_id, table, spelling, row["column"])
            break
        pending = rest
    del key


def _controller_text(record):
    value = record["_value"]
    if type(value) is bool:
        return "true" if value else "false"
    return value


def _relation_holds(left, right, op):
    order = compare(left, right, "RAT")
    if op == "lt":
        return order < 0
    if op == "le":
        return order <= 0
    return False


def _step_references(state):
    retained = {source["ref_id"] for source in state.sources}
    for (table, key), group in state.groups.items():
        spelling = key_spelling(key)
        record_id = group[0]["record_id"]
        valid = {}
        present = set()
        rejected = set()
        for record in group:
            if record["kind"] != "cell":
                continue
            present.add(record["_column"])
            if record.get("_invalid"):
                rejected.add(record["_column"])
            else:
                valid[record["_column"]] = record["_value"]
        for name, kind, value in key:
            valid.setdefault(name, value)
            present.add(name)
        for foreign in state.index["foreign_keys"]:
            if foreign["table"] != table:
                continue
            columns = list(foreign["columns"])
            if any(name in rejected for name in columns):
                continue
            absent = [name for name in columns if name not in present]
            if len(absent) == len(columns):
                if foreign["presence"] == "optional":
                    continue
                if _missing_required_named(state, record_id, table, columns):
                    continue
                _reject(state, "missing-reference", 9, record_id, table, spelling,
                        columns[0])
                continue
            if absent:
                _reject(state, "bad-reference", 9, record_id, table, spelling, absent[0])
                continue
            tuple_key = []
            for name in columns:
                if name in valid:
                    tuple_key.append(valid[name])
                else:
                    tuple_key = None
                    break
            if tuple_key is None:
                continue
            if not _target_found(state, foreign, tuple_key):
                _reject(state, "missing-reference", 9, record_id, table, spelling,
                        columns[0])
        for record in group:
            for ref_id in record.get("source_refs", ()):
                if ref_id not in retained:
                    _reject(state, "bad-reference", 9, record["record_id"], table,
                            spelling, ref_id)


def _missing_required_named(state, record_id, table, columns):
    return any(
        row.check == "missing-required"
        and row.record == record_id
        and row.table == table
        and row.column in columns
        for row in state.rejections
    )


def _target_found(state, foreign, values):
    target = foreign["target_table"]
    keys = []
    for (table, key), _group in state.groups.items():
        if table == target:
            keys.append(tuple(value for _name, _kind, value in key))
    found_here = tuple(values) in keys
    if foreign["scope"] == "same-bundle":
        return found_here
    claimed = _source_claims(state, target, values)
    if foreign["scope"] == "upstream":
        return claimed
    return found_here or claimed


def _source_claims(state, table, values):
    for source in state.sources:
        if source.get("source_table") != table and source.get("derived_table") != table:
            continue
        claimed = _key_values(source.get("source_key", ()))
        if claimed == tuple(values):
            return True
    return False


def _key_values(parts):
    found = []
    for part in parts:
        if "int" in part:
            found.append(part["int"])
        elif "rat" in part:
            found.append(part["rat"])
        else:
            found.append(part.get("text"))
    return tuple(found)


def _step_cardinality(state):
    tables_present = {}
    for (table, _key), group in state.groups.items():
        tables_present[table] = tables_present.get(table, 0) + 1
    for field in state.fields:
        if field["presence"] == "conditional":
            if not _field_should_be_present(state, field):
                continue
        if field["field_kind"] == "scalar":
            scalars = [
                record for record in state.admitted
                if record["kind"] == "scalar" and record.get("_field", {}).get("field") == field["field"]
            ]
            if field["presence"] == "required" and not scalars:
                _reject(state, "cardinality", 10, "", state.bundle, column=field["field"])
            continue
        table = field["table"]
        count = tables_present.get(table, 0)
        has_empty = table in state.empty
        if has_empty and count:
            _reject(state, "cardinality", 10, state.empty[table]["record_id"], table)
        if field["presence"] == "required" and count == 0 and not has_empty:
            _reject(state, "cardinality", 10, "", table)
        if count and field.get("min_rows") is not None and count < field["min_rows"]:
            _reject(state, "cardinality", 10, "", table)
        if count and field.get("max_rows") is not None and count > field["max_rows"]:
            _reject(state, "cardinality", 10, "", table)
        if has_empty and field.get("min_rows") not in (None, 0) and count == 0:
            _reject(state, "cardinality", 10, state.empty[table]["record_id"], table)


def _field_should_be_present(state, field):
    rule = None
    for row in state.index["field_conditions"]:
        if row["bundle"] == field["bundle"] and row["field"] == field["field"]:
            rule = row
    if rule is None:
        return False
    controller = _field_controller_value(state, rule)
    if controller is None:
        return False
    return controller in rule["when_values"]


def _field_controller_value(state, rule):
    for record in state.admitted:
        if record["kind"] == "scalar" and record.get("_field", {}).get("field") == rule["when_field"]:
            if record.get("_invalid"):
                return None
            return _controller_text(record)
    return None


def _encode_payload(state, container):
    fields = {}
    placements = []
    tables = {}
    for (table, key), group in state.groups.items():
        row = {}
        for name, kind, value in key:
            row[name] = value
        for record in group:
            placements.append((
                record["record_id"], record["kind"], table,
                key_spelling(key), record.get("_column", ""),
            ))
            if record["kind"] == "cell" and not record.get("_invalid"):
                row[record["_column"]] = record["_value"]
        tables.setdefault(table, []).append((key, row))
    for table, rows in tables.items():
        rows.sort(key=lambda item: _key_order(item[0]))
    for field in state.fields:
        if field["field_kind"] == "table":
            table = field["table"]
            if table in state.empty and table not in tables:
                fields[field["field"]] = ()
            elif table in tables:
                fields[field["field"]] = tuple(
                    tagged(table, row) for _key, row in tables[table]
                )
        else:
            for record in state.admitted:
                if (
                    record["kind"] == "scalar"
                    and record.get("_field", {}).get("field") == field["field"]
                    and not record.get("_invalid")
                ):
                    fields[field["field"]] = record["_value"]
                    placements.append((
                        record["record_id"], "scalar", state.bundle, "", field["field"],
                    ))
    if state.sources:
        fields["sources"] = tuple(_source_tagged(source) for source in state.sources)
    for record in state.admitted:
        if record["kind"] in {"row", "empty-table"}:
            placements.append((
                record["record_id"], record["kind"], record.get("_table", ""),
                key_spelling(record["_key"]) if record["kind"] == "row" else "",
                "",
            ))
    payload = tagged(state.bundle, fields)
    registry = registry_for(container.registry, state.bundle)
    document = encode_document(incoming(
        container.index["schema"], container.index["schema_version"], payload,
    ), registry)
    if type(document) is not bytes:
        row = RejectionRow("wrong-type", step=11, table=state.bundle)
        state.rejections.append(row)
        return (None, None), ()
    return (document, payload), tuple(placements)


def _key_order(key):
    ranking = []
    for _name, kind, value in key:
        if kind in INTEGER_TYPES:
            ranking.append((0, value, 1, ""))
        elif kind in RATIONAL_TYPES:
            ranking.append((1, value.numerator, value.denominator, ""))
        elif kind == "BOOL":
            ranking.append((2, 1 if value else 0, 1, ""))
        else:
            ranking.append((3, 0, 1, value))
    return tuple(ranking)


def _source_tagged(source):
    body = {
        "ref_id": source["ref_id"],
        "derived_table": source["derived_table"],
        "derived_key": _parts_tagged(source.get("derived_key", ())),
        "role": source["role"],
        "origin": source["origin"],
        "source_document_sha256": source["source_document_sha256"],
        "source_table": source["source_table"],
        "source_key": _parts_tagged(source.get("source_key", ())),
    }
    if "source_run" in source:
        body["source_run"] = source["source_run"]
    return tagged("SourceRef", body)


def _parts_tagged(parts):
    rows = []
    for part in parts:
        body = {"column": part["column"]}
        if "int" in part:
            body["int"] = part["int"]
        elif "rat" in part:
            body["rat"] = part["rat"]
        elif "text" in part:
            body["text"] = part["text"]
        rows.append(tagged("KeyPart", body))
    return tuple(rows)


def tag_payload(document, container, bundle):
    """S.OP.TAG. One record per present cell, row, scalar, or empty table."""

    payload = document.payload
    index = container.index
    columns = _columns(index)
    fields = _bundle_fields(index, bundle)
    records = []
    counter = 0

    def ident():
        nonlocal counter
        counter += 1
        return "t" + str(counter)

    for field in fields:
        if field["field_kind"] == "scalar":
            value = maybe(payload, field["field"])
            if value is None:
                continue
            records.append(_scalar_record(ident(), bundle, field, value))
            continue
        rows = maybe(payload, field["field"])
        if rows is None:
            continue
        table = field["table"]
        if len(rows) == 0:
            records.append({
                "record_id": ident(), "kind": "empty-table", "tag": table,
            })
            continue
        table_columns = columns.get(table, [])
        keys = [row["column"] for row in table_columns if row["is_key"]]
        non_keys = [row for row in table_columns if not row["is_key"]]
        for row in rows:
            present_cells = []
            for column in non_keys:
                value = maybe(row, column["column"])
                if value is None:
                    continue
                present_cells.append((column, value))
            key = _key_from_row(row, keys, table_columns)
            if not non_keys or not present_cells:
                records.append({
                    "record_id": ident(), "kind": "row", "tag": table, "key": key,
                })
            for column, value in present_cells:
                cell = {
                    "record_id": ident(),
                    "kind": "cell",
                    "tag": table + "." + column["column"],
                    "key": key,
                }
                _put_value(cell, column["column_type"], value)
                if column["unit"] != DASH:
                    cell["unit"] = column["unit"]
                records.append(cell)
    sources = maybe(payload, "sources") or ()
    return records, sources


def _key_from_row(row, keys, columns):
    by_name = {item["column"]: item for item in columns}
    parts = []
    for name in keys:
        part = {"column": name}
        _put_part(part, by_name[name]["column_type"], row.get(name))
        parts.append(part)
    return tuple(parts)


def _put_part(part, kind, value):
    if kind in INTEGER_TYPES:
        part["int"] = value
    elif kind in RATIONAL_TYPES:
        part["rat"] = value
    else:
        part["text"] = value


def _put_value(cell, kind, value):
    if kind in INTEGER_TYPES:
        cell["int"] = value
    elif kind in RATIONAL_TYPES:
        cell["rat"] = value
    elif kind == "BOOL":
        cell["bool"] = value
    elif kind == "LIST":
        cell["list"] = tuple(_value_tagged(item) for item in value)
    elif kind == "KEY":
        cell["key_value"] = value
    else:
        cell["text"] = value


def _value_tagged(item):
    if type(item) is bool:
        return {"bool": item}
    if type(item) is int:
        return {"int": item}
    if type(item) is Rational:
        return {"rat": item}
    return {"text": item}


def _scalar_record(record_id, bundle, field, value):
    cell = {
        "record_id": record_id,
        "kind": "scalar",
        "tag": bundle + "." + field["field"],
    }
    _put_value(cell, field["scalar_type"], value)
    unit = field.get("scalar_unit", DASH)
    if unit != DASH:
        cell["unit"] = unit
    return cell


def encode_tagged(container, bundle, records, sources=()):
    body = {
        "ruleset_id": container.index["ruleset_id"],
        "ruleset_version": container.index["version"],
        "ruleset_sha256": container.rules_sha256,
        "bundle": bundle,
        "records": tuple(_record_tagged(record) for record in records),
    }
    if sources:
        body["sources"] = tuple(
            item if type(item).__name__ == "Tagged" else _source_tagged(item)
            for item in sources
        )
    return encode_document(incoming(
        TAGGED_ID, TAGGED_VERSION, tagged("TaggedDocument", body),
    ), tagged_schema())


def _record_tagged(record):
    body = {
        "record_id": record["record_id"],
        "kind": record["kind"],
        "tag": record["tag"],
    }
    if "key" in record:
        body["key"] = _parts_tagged(record["key"])
    for name in ("unit", "int", "rat", "text", "bool", "source_refs"):
        if name in record:
            body[name] = record[name]
    if "list" in record:
        body["list"] = tuple(tagged("Value", item) for item in record["list"])
    if "key_value" in record:
        body["key_value"] = record["key_value"]
    return tagged("TaggedRecord", body)


def payload_bytes(document_bytes, registry):
    """Canonical bytes of the payload alone, inside a fixed envelope."""

    document = document_bytes if type(document_bytes) is Document else None
    if document is None:
        from machine_exchange import decode_document
        document = decode_document(document_bytes, registry)
    if type(document) is not Document:
        return None
    spelled = encode_document(incoming(
        document.schema, document.schema_version, document.payload,
    ), registry)
    if type(spelled) is not bytes:
        return None
    return spelled


def normalize(document_bytes, container, bundle):
    """S.V2. Sort table rows and leave every other value in place."""

    registry = registry_for(container.registry, bundle)
    from machine_exchange import decode_document
    document = decode_document(document_bytes, registry)
    if type(document) is not Document:
        return document
    records, sources = tag_payload(document, container, bundle)
    encoded = encode_tagged(container, bundle, records, _sources_as_dicts(sources))
    if type(encoded) is not bytes:
        return encoded
    from machine_exchange import decode_document as decode
    tagged_document = decode(encoded, tagged_schema())
    if type(tagged_document) is not Document:
        return tagged_document
    outcome = sort_tagged(field_map_document(tagged_document), _self_context(container), container)
    return outcome


def _sources_as_dicts(sources):
    found = []
    for source in sources:
        if type(source).__name__ == "Tagged":
            found.append(freeze(source))
        else:
            found.append(source)
    return tuple(found)


def field_map_document(document):
    return freeze(document.payload)


def _self_context(container):
    # normalize is a payload comparison helper. Callers that need a
    # writer check use sort(). This context is not a store writer.
    from machine_sorter.support import WriterContext
    section = next(iter(container.index["sections"].values()))
    return WriterContext(
        "invocation", container.rules_sha256,
        component=section["owner"], command=section["command"],
        run_id="0" * 32,
    )
