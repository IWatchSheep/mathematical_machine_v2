"""Test-only rule documents. They copy named README columns. F-16."""

import hashlib

from machine_exchange import encode_document, incoming, rational, tagged

from machine_sorter.schemas import DASH, RULES_ID, RULES_VERSION, rules_schema
from machine_sorter.support import WriterContext

_LISTS = (
    "commands", "tables", "columns", "foreign_keys", "conditions",
    "relations", "bundles", "field_conditions", "edges", "edge_steps",
    "edge_maps", "sections", "writers",
)
_ARCH = {
    "commands": "arch_commands",
    "tables": "arch_tables",
    "columns": "arch_columns",
    "foreign_keys": "arch_foreign_keys",
    "conditions": "arch_conditions",
    "relations": "arch_relations",
    "bundles": "arch_bundles",
    "field_conditions": "arch_field_conditions",
    "edges": "arch_edges",
    "edge_steps": "arch_edge_steps",
    "edge_maps": "arch_edge_maps",
    "sections": "arch_sections",
    "writers": "arch_writers",
}


def command(name, component, request_bundle, result_bundle):
    return tagged("Command", {
        "command": name,
        "component": component,
        "request_bundle": request_bundle,
        "result_bundle": result_bundle,
    })


def table(name, architecture_id, key_columns, producers, consumers, statement=""):
    body = {
        "table": name,
        "architecture_id": architecture_id,
        "key_columns": tuple(key_columns),
        "producers": tuple(producers),
        "consumers": tuple(consumers),
    }
    if statement:
        body["row_statement"] = statement
    return tagged("TableRule", body)


def column(table_name, name, position, column_type, unit, presence, is_key,
           enum_values=(), constraints=(), list_item_type="", architecture_id=""):
    body = {
        "table": table_name,
        "column": name,
        "position": position,
        "column_type": column_type,
        "unit": unit,
        "presence": presence,
        "is_key": is_key,
    }
    if enum_values:
        body["enum_values"] = tuple(enum_values)
    if constraints:
        body["constraints"] = tuple(constraints)
    if list_item_type:
        body["list_item_type"] = list_item_type
    if architecture_id:
        body["architecture_id"] = architecture_id
    return tagged("ColumnRule", body)


def foreign(fk_id, table_name, columns, target, target_columns, presence, scope):
    return tagged("ForeignKeyRule", {
        "fk_id": fk_id,
        "table": table_name,
        "columns": tuple(columns),
        "target_table": target,
        "target_columns": tuple(target_columns),
        "presence": presence,
        "scope": scope,
    })


def relation(table_name, relation_id, left, op, right):
    return tagged("RelationRule", {
        "table": table_name,
        "relation_id": relation_id,
        "left": left,
        "op": op,
        "right": right,
    })


def condition(table_name, column_name, when_column, when_values):
    return tagged("ConditionRule", {
        "table": table_name,
        "column": column_name,
        "when_column": when_column,
        "when_values": tuple(when_values),
    })


def bundle_table(bundle, field, table_name, presence, minimum=None, maximum=None):
    body = {
        "bundle": bundle,
        "field": field,
        "field_kind": "table",
        "table": table_name,
        "presence": presence,
    }
    if minimum is not None:
        body["min_rows"] = minimum
    if maximum is not None:
        body["max_rows"] = maximum
    return tagged("BundleRule", body)


def bundle_scalar(bundle, field, scalar_type, presence, unit=DASH,
                  enum_values=(), list_item_type=""):
    body = {
        "bundle": bundle,
        "field": field,
        "field_kind": "scalar",
        "scalar_type": scalar_type,
        "scalar_unit": unit,
        "presence": presence,
    }
    if enum_values:
        body["scalar_enum_values"] = tuple(enum_values)
    if list_item_type:
        body["scalar_list_item_type"] = list_item_type
    return tagged("BundleRule", body)


def section(bundle, owner, operations, role, command_name):
    return tagged("SectionRule", {
        "bundle": bundle,
        "owner": owner,
        "operations": tuple(operations),
        "role": role,
        "command": command_name,
    })


def writer(bundle, writer_id, kind, component="", command_name="", edge_id=""):
    body = {"bundle": bundle, "writer_id": writer_id, "kind": kind}
    if component:
        body["component"] = component
    if command_name:
        body["command"] = command_name
    if edge_id:
        body["edge_id"] = edge_id
    return tagged("SectionWriter", body)


def edge(edge_id, from_ruleset, from_bundle, to_ruleset, to_bundle):
    return tagged("Edge", {
        "edge_id": edge_id,
        "from_ruleset": from_ruleset,
        "from_bundle": from_bundle,
        "to_ruleset": to_ruleset,
        "to_bundle": to_bundle,
    })


def step(edge_id, pipeline, number, op, **extra):
    body = {
        "edge_id": edge_id,
        "pipeline": pipeline,
        "step": number,
        "op": op,
    }
    for key, value in extra.items():
        if value is not None:
            body[key] = value
    return tagged("EdgeStep", body)


def edge_map(edge_id, pipeline, item, from_ref, to_kind, to_key, role,
             to_table="", to_column="", to_field="", key_columns=()):
    body = {
        "edge_id": edge_id,
        "pipeline": pipeline,
        "item": item,
        "from_ref": from_ref,
        "to_kind": to_kind,
        "to_key": to_key,
        "role": role,
    }
    if to_table:
        body["to_table"] = to_table
    if to_column:
        body["to_column"] = to_column
    if to_field:
        body["to_field"] = to_field
    if key_columns:
        body["key_columns"] = tuple(key_columns)
    return tagged("EdgeMap", body)


def literal(text):
    return tagged("Literal", {"text": text})


def rules(ruleset_id, version, schema_id, schema_version, **lists):
    body = {
        "ruleset_id": ruleset_id,
        "version": version,
        "schema": schema_id,
        "schema_version": schema_version,
    }
    for name, value in lists.items():
        if value:
            body[name] = tuple(value)
    return body


def encode_pair(body):
    rule_bytes = _encode(body)
    arch = {
        "ruleset_id": body["ruleset_id"],
        "version": body["version"],
        "schema": body["schema"],
        "schema_version": body["schema_version"],
    }
    for left, right in _ARCH.items():
        if left in body:
            arch[right] = body[left]
    return rule_bytes, _encode(arch)


def _encode(body):
    encoded = encode_document(incoming(
        RULES_ID, RULES_VERSION, tagged("Rules", body),
    ), rules_schema())
    if type(encoded) is not bytes:
        raise AssertionError(encoded)
    return encoded


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def approved(body):
    rule_bytes, architecture_bytes = encode_pair(body)
    return (
        rule_bytes, architecture_bytes,
        sha256(rule_bytes), sha256(architecture_bytes),
    )


def invocation(rules_sha, component, command_name, run_id):
    return WriterContext(
        "invocation", rules_sha, component=component,
        command=command_name, run_id=run_id,
    )


def fixture_context(rules_sha, command_name, fixture_sha, stage):
    return WriterContext(
        "fixture", rules_sha, command=command_name,
        fixture_document_sha256=fixture_sha, to_stage=stage,
    )


def key_part(column, value):
    part = {"column": column}
    if type(value) is bool:
        raise TypeError("a boolean is not a key")
    if type(value) is int:
        part["int"] = value
    elif type(value).__name__ == "Rational":
        part["rat"] = value
    else:
        part["text"] = value
    return part


def cell(record_id, tag, key, value, unit=""):
    body = {
        "record_id": record_id,
        "kind": "cell",
        "tag": tag,
        "key": tuple(key),
    }
    _put(body, value)
    if unit:
        body["unit"] = unit
    return body


def row_record(record_id, tag, key):
    return {
        "record_id": record_id,
        "kind": "row",
        "tag": tag,
        "key": tuple(key),
    }


def scalar_record(record_id, tag, value, unit=""):
    body = {"record_id": record_id, "kind": "scalar", "tag": tag}
    _put(body, value)
    if unit:
        body["unit"] = unit
    return body


def _put(body, value):
    if type(value) is bool:
        body["bool"] = value
    elif type(value) is int:
        body["int"] = value
    elif type(value).__name__ == "Rational":
        body["rat"] = value
    elif type(value) is tuple:
        body["list"] = tuple(_value(item) for item in value)
    else:
        body["text"] = value


def _value(item):
    if type(item) is bool:
        return {"bool": item}
    if type(item) is int:
        return {"int": item}
    if type(item).__name__ == "Rational":
        return {"rat": item}
    return {"text": item}


def rat(numerator, denominator=1):
    return rational(numerator, denominator)
