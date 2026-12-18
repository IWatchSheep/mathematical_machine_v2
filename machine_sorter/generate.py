"""S.OP.GENERATE. One exchange schema per bundle. The schema id is the rule set's.

The exchange registry admits one root for one schema identity. Each
decode is given the schema whose root is that document's bundle.
Conditional and optional fields are registry presence optional. S.V8.
"""

from machine_exchange import (
    enumeration,
    field,
    list_of,
    object_of,
    object_type,
    scalar,
    schema,
)

from machine_sorter.schemas import DASH, INTEGER_TYPES, RATIONAL_TYPES, TEXT_TYPES
from machine_sorter.support import rows_of


def _presence(value):
    return "required" if value == "required" else "optional"


def _scalar_desc(kind, enum_values, item_type, item_enum):
    if kind == "ENUM":
        return enumeration(list(enum_values))
    if kind == "LIST":
        if item_type == "ENUM":
            return list_of(enumeration(list(item_enum or ())))
        return list_of(scalar(item_type))
    if kind == "KEY":
        return list_of(object_of("KeyPart"))
    if kind in INTEGER_TYPES or kind in RATIONAL_TYPES or kind in TEXT_TYPES or kind == "BOOL":
        return scalar(kind)
    raise TypeError("a column type has no generated descriptor")


def generate(rule_document):
    payload = rule_document.payload
    schema_id = payload.get("schema")
    schema_version = payload.get("schema_version")
    columns = {}
    for row in rows_of(payload, "columns"):
        columns.setdefault(row["table"], []).append(row)
    for group in columns.values():
        group.sort(key=lambda row: row["position"])
    key_part = object_type("KeyPart", (
        field("column", "required", scalar("ID")),
        field("int", "optional", scalar("INT")),
        field("rat", "optional", scalar("RAT")),
        field("text", "optional", scalar("TEXT")),
    ))
    source = object_type("SourceRef", (
        field("ref_id", "required", scalar("ID")),
        field("derived_table", "required", scalar("ID")),
        field("derived_key", "required", list_of(object_of("KeyPart"))),
        field("role", "required", scalar("ID")),
        field("origin", "required", enumeration(("fixture", "upstream"))),
        field("source_document_sha256", "required", scalar("SHA")),
        field("source_run", "optional", scalar("RUN")),
        field("source_table", "required", scalar("ID")),
        field("source_key", "required", list_of(object_of("KeyPart"))),
    ))
    table_types = [key_part, source]
    for table, group in columns.items():
        fields = []
        for row in group:
            fields.append(field(
                row["column"],
                _presence(row["presence"]),
                _scalar_desc(
                    row["column_type"],
                    row.get("enum_values", ()),
                    row.get("list_item_type"),
                    row.get("enum_values"),
                ),
            ))
        table_types.append(object_type(table, tuple(fields)))
    bundles = {}
    for row in rows_of(payload, "bundles"):
        bundles.setdefault(row["bundle"], []).append(row)
    bundle_types = {}
    for bundle, group in bundles.items():
        fields = []
        for row in group:
            if row["field_kind"] == "table":
                desc = list_of(object_of(row["table"]))
            else:
                desc = _scalar_desc(
                    row["scalar_type"],
                    row.get("scalar_enum_values", ()),
                    row.get("scalar_list_item_type"),
                    row.get("scalar_enum_values"),
                )
            fields.append(field(row["field"], _presence(row["presence"]), desc))
        fields.append(field(
            "sources", "optional", list_of(object_of("SourceRef")),
        ))
        bundle_types[bundle] = object_type(bundle, tuple(fields))
    registries = {}
    for bundle, root in bundle_types.items():
        registries[bundle] = schema(
            schema_id, schema_version, bundle,
            tuple(table_types) + tuple(bundle_types.values()),
        )
    return registries


def registry_for(registries, bundle):
    return (registries[bundle],)
