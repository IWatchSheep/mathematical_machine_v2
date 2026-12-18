"""S.V10 meta projection. ED-25, with the four approved clarifications.

The trusted path remains the hand-written bootstrap reader, then CHECK,
then GENERATE. This module does not replace that reader and does not
decode a source with the generated ``machine-sorter.meta`` registry.

REQUIREMENTS section 12 does not generate a list of objects. The three
``EdgeStep`` literal lists stay unrepresentable as columns. They are
child rows. That is a representation, not a change to rule language
1.1.0 or to schema ``machine-sorter.rules`` 1.1.0.
"""

import hashlib

from machine_exchange import (
    Document,
    Rational,
    encode_document,
    incoming,
    tagged,
)
from machine_exchange.core import EnumType, ListType, ObjectRef, Scalar

from machine_sorter.container import open_container, read_rules
from machine_sorter.generate import registry_for
from machine_sorter.schemas import DASH, RULES_ID, RULES_VERSION, rules_schema
from machine_sorter.support import WriterContext, freeze


# Closed catalogue, bootstrap field order. ED-25.
CATALOGUE = (
    "commands", "tables", "columns", "foreign_keys", "conditions",
    "relations", "bundles", "field_conditions", "edges", "edge_steps",
    "edge_maps", "sections", "writers", "arch_commands", "arch_tables",
    "arch_columns", "arch_foreign_keys", "arch_conditions", "arch_relations",
    "arch_bundles", "arch_field_conditions", "arch_sections", "arch_writers",
    "arch_edges", "arch_edge_steps", "arch_edge_maps",
)

# §5.2 primary keys. ruleset_id and version are keys only where §5.2
# puts them in the key. ED-25.
_KEYS = {
    "Command": ("ruleset_id", "version", "command"),
    "TableRule": ("ruleset_id", "version", "table"),
    "ColumnRule": ("ruleset_id", "version", "table", "column"),
    "ForeignKeyRule": ("ruleset_id", "version", "fk_id"),
    "ConditionRule": ("ruleset_id", "version", "table", "column"),
    "RelationRule": ("ruleset_id", "version", "table", "relation_id"),
    "BundleRule": ("ruleset_id", "version", "bundle", "field"),
    "FieldConditionRule": ("ruleset_id", "version", "bundle", "field"),
    "Edge": ("edge_id",),
    "EdgeStep": ("edge_id", "pipeline", "step"),
    "EdgeMap": ("edge_id", "pipeline", "item"),
    "SectionRule": ("ruleset_id", "version", "bundle"),
    "SectionWriter": ("ruleset_id", "version", "bundle", "writer_id"),
    "EdgeStepLiteral": ("edge_id", "pipeline", "step", "slot", "ordinal"),
    "MetaCollection": ("collection_id",),
}

_OBJECTS = {
    "commands": "Command",
    "tables": "TableRule",
    "columns": "ColumnRule",
    "foreign_keys": "ForeignKeyRule",
    "conditions": "ConditionRule",
    "relations": "RelationRule",
    "bundles": "BundleRule",
    "field_conditions": "FieldConditionRule",
    "edges": "Edge",
    "edge_steps": "EdgeStep",
    "edge_maps": "EdgeMap",
    "sections": "SectionRule",
    "writers": "SectionWriter",
}

_ROOT_REQUIRED = ("ruleset_id", "version", "schema", "schema_version")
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

# Deterministic meta-only identifiers. Clarification 1. Not a project id.
META_ID = "machine-sorter.meta"
META_VERSION = "1.0.0"
OWNER = "META"
COMMAND = "cross-check"
REQUEST = "MetaRuleset"
RESULT = "MetaCheckResult"
SLOTS = ("values", "ok_values", "blocked_values")
PRESENCE_VALUES = ("absent", "empty", "nonempty")
_INTEGER = {"INT", "NAT", "POS"}
_RATIONAL = {"RAT", "TIME", "WIDTH", "HEIGHT"}
_TEXT = {"TEXT", "ID", "ENUM", "SHA", "RUN", "VER"}

_SPEC = None


class MetaBlocked(RuntimeError):
    """The bootstrap schema has a shape ED-25 does not define.

    REQUIREMENTS section 12 and the ED-25 amendment do not authorize a
    guessed column. The projection stops instead of inventing one.
    """


class MetaResult:
    """Accepted projection, inverse, or round trip, or a named refusal."""

    __slots__ = ("accepted", "code", "payload")

    def __init__(self, accepted, code="", payload=None):
        self.accepted = accepted
        self.code = code
        self.payload = payload


class _Column:
    __slots__ = (
        "name", "type_name", "item_type", "enum_values",
        "required", "key", "role", "slot",
    )

    def __init__(self, name, type_name, item_type, enum_values,
                 required, key, role, slot=""):
        self.name = name
        self.type_name = type_name
        self.item_type = item_type
        self.enum_values = enum_values
        self.required = required
        self.key = key
        self.role = role
        self.slot = slot


class _Table:
    __slots__ = ("name", "object_name", "columns", "key_names", "literal_table")

    def __init__(self, name, object_name, columns, key_names, literal_table=""):
        self.name = name
        self.object_name = object_name
        self.columns = columns
        self.key_names = key_names
        self.literal_table = literal_table


class _Spec:
    __slots__ = (
        "tables", "order", "collection_table", "kind_names", "by_name",
    )

    def __init__(self, tables, order, collection_table, kind_names):
        self.tables = tables
        self.order = order
        self.collection_table = collection_table
        self.kind_names = kind_names
        self.by_name = {}
        for table in tables.values():
            self.by_name[table.name] = {
                column.name: column for column in table.columns
            }


def _refuse(code):
    return MetaResult(False, code)


def _types():
    return {obj.name: obj for obj in rules_schema()[0].types}


def specification():
    """Column specs taken from the bootstrap registry and the ED-25 keys."""

    global _SPEC
    if _SPEC is None:
        _SPEC = _build_spec(_types())
    return _SPEC


def _build_spec(types):
    rules = types["Rules"]
    found = []
    fields = {}
    for field in rules.fields:
        if field.name in _ROOT_REQUIRED or field.name == "description":
            continue
        found.append(field.name)
        fields[field.name] = field
    if tuple(found) != CATALOGUE:
        raise MetaBlocked(
            "REQUIREMENTS section 12 and ED-25 fix the 26 collection ids. "
            "The bootstrap Rules fields differ, so the projection stops."
        )
    literal = types["Literal"]
    kind_names = tuple(field.name for field in literal.fields)
    if set(kind_names) != {"int", "rat", "text", "bool"}:
        raise MetaBlocked(
            "ED-25 allows one Literal variant, int, rat, text, or bool. "
            "The bootstrap Literal fields differ, so the projection stops."
        )
    column_sets = {}
    tables = {}
    collection_table = {}
    order = ["MetaCollection"]
    tables["MetaCollection"] = _Table(
        "MetaCollection", "", (
            _Column("collection_id", "ID", None, None, True, True, "mark"),
            _Column(
                "presence", "ENUM", None, PRESENCE_VALUES, True, False, "mark",
            ),
        ), _KEYS["MetaCollection"],
    )
    for collection in CATALOGUE:
        base = collection[5:] if collection.startswith("arch_") else collection
        object_name = _OBJECTS[base]
        field = fields[collection]
        item = field.type.item if type(field.type) is ListType else None
        if type(item) is not ObjectRef or item.name != object_name:
            raise MetaBlocked(
                "ED-25 binds collection " + collection + " to " + object_name
                + ". The bootstrap field does not, so the projection stops."
            )
        table_name = object_name if base == collection else "Arch" + object_name
        if object_name not in column_sets:
            column_sets[object_name] = _object_columns(types[object_name])
        literal_table = ""
        if object_name == "EdgeStep":
            literal_table = table_name + "Literal"
        tables[table_name] = _Table(
            table_name, object_name, column_sets[object_name],
            _KEYS[object_name], literal_table,
        )
        collection_table[collection] = table_name
        order.append(table_name)
        if literal_table:
            order.append(literal_table)
            if literal_table not in tables:
                tables[literal_table] = _Table(
                    literal_table, "Literal",
                    _literal_columns(kind_names),
                    _KEYS["EdgeStepLiteral"],
                )
    return _Spec(tables, tuple(order), collection_table, kind_names)


def _object_columns(obj):
    columns = []
    seen = set()
    slots = set()

    def add(column):
        if column.name in seen:
            raise MetaBlocked(
                "ED-25 column " + column.name + " is repeated on " + obj.name
            )
        seen.add(column.name)
        columns.append(column)

    for name in _KEYS[obj.name]:
        if name in {"ruleset_id", "version"}:
            add(_identity(name, True))
            continue
        field = _field(obj, name)
        if field is None:
            raise MetaBlocked(
                "ED-25 key " + name + " is not a field of " + obj.name
            )
        add(_from_field(field, True))
    add(_Column("source_ordinal", "NAT", None, None, True, False, "source-ordinal"))
    for name in ("ruleset_id", "version"):
        if name not in seen:
            add(_identity(name, False))
    for field in obj.fields:
        if field.name in seen:
            continue
        if _literal_slot(obj, field):
            slots.add(field.name)
            continue
        add(_from_field(field, False))
    if obj.name == "EdgeStep":
        if slots != set(SLOTS):
            raise MetaBlocked(
                "ED-25 projects EdgeStep values, ok_values, and "
                "blocked_values. The bootstrap object does not have exactly "
                "those Literal lists, so the projection stops."
            )
        for slot in SLOTS:
            add(_Column(
                slot + "_presence", "ENUM", None, PRESENCE_VALUES,
                True, False, "presence", slot,
            ))
    elif slots:
        raise MetaBlocked(
            "ED-25 does not define a Literal list on " + obj.name
        )
    return tuple(columns)


def _literal_slot(obj, field):
    desc = field.type
    if type(desc) is not ListType or type(desc.item) is not ObjectRef:
        return False
    if desc.item.name == "Literal" and field.name in SLOTS and obj.name == "EdgeStep":
        return True
    raise MetaBlocked(
        "REQUIREMENTS section 12 does not generate a list of objects. "
        + obj.name + "." + field.name + " is not one of the three ED-25 "
        "Literal slots, so the projection stops."
    )


def _field(obj, name):
    for field in obj.fields:
        if field.name == name:
            return field
    return None


def _identity(name, key):
    return _Column(
        name, "ID" if name == "ruleset_id" else "VER",
        None, None, True, key, "identity",
    )


def _from_field(field, key):
    desc = field.type
    required = True if key else field.presence == "required"
    if type(desc) is Scalar:
        return _Column(
            field.name, desc.name, None, None, required, key, "bootstrap",
        )
    if type(desc) is EnumType:
        return _Column(
            field.name, "ENUM", None, tuple(desc.values),
            required, key, "bootstrap",
        )
    if type(desc) is ListType and type(desc.item) is Scalar:
        if desc.item.name in {"LIST", "KEY", "ENUM"}:
            raise MetaBlocked(
                "REQUIREMENTS section 12 does not generate a list of "
                + desc.item.name + " for " + field.name
            )
        return _Column(
            field.name, "LIST", desc.item.name, None, required, key, "bootstrap",
        )
    raise MetaBlocked(
        "ED-25 does not define a column for " + field.name
        + ". The projection stops."
    )


def _literal_columns(kind_names):
    columns = []
    for name in _KEYS["EdgeStepLiteral"]:
        if name in {"edge_id", "pipeline"}:
            columns.append(_Column(name, "ID", None, None, True, True, "parent-key"))
        elif name == "step":
            columns.append(_Column(name, "NAT", None, None, True, True, "parent-key"))
        elif name == "slot":
            columns.append(_Column(
                name, "ENUM", None, SLOTS, True, True, "slot",
            ))
        elif name == "ordinal":
            columns.append(_Column(
                name, "NAT", None, None, True, True, "literal-ordinal",
            ))
    columns.append(_Column(
        "source_ordinal", "NAT", None, None, True, False, "source-ordinal",
    ))
    columns.append(_identity("ruleset_id", False))
    columns.append(_identity("version", False))
    columns.append(_Column(
        "literal_kind", "ENUM", None, kind_names, True, False, "kind",
    ))
    for name, type_name in (
        ("int", "INT"), ("rat", "RAT"), ("text", "TEXT"), ("bool", "BOOL"),
    ):
        columns.append(_Column(
            name, type_name, None, None, False, False, "value",
        ))
    return tuple(columns)


def _column_row(table, position, column):
    body = {
        "table": table,
        "column": column.name,
        "position": position,
        "column_type": column.type_name,
        "unit": DASH,
        "presence": "required" if column.required else "optional",
        "is_key": column.key,
    }
    if column.enum_values is not None:
        body["enum_values"] = column.enum_values
    if column.item_type is not None:
        body["list_item_type"] = column.item_type
    return tagged("ColumnRule", body)


def _rules_body():
    """Ordinary meta rule document. Clarification 1, from the registry."""

    spec = specification()
    tables = []
    columns = []
    bundles = [
        tagged("BundleRule", {
            "bundle": REQUEST, "field": "ruleset_id", "field_kind": "scalar",
            "scalar_type": "ID", "scalar_unit": DASH, "presence": "required",
        }),
        tagged("BundleRule", {
            "bundle": REQUEST, "field": "version", "field_kind": "scalar",
            "scalar_type": "VER", "scalar_unit": DASH, "presence": "required",
        }),
        tagged("BundleRule", {
            "bundle": REQUEST, "field": "schema", "field_kind": "scalar",
            "scalar_type": "ID", "scalar_unit": DASH, "presence": "required",
        }),
        tagged("BundleRule", {
            "bundle": REQUEST, "field": "schema_version", "field_kind": "scalar",
            "scalar_type": "VER", "scalar_unit": DASH, "presence": "required",
        }),
        tagged("BundleRule", {
            "bundle": REQUEST, "field": "description", "field_kind": "scalar",
            "scalar_type": "TEXT", "scalar_unit": DASH, "presence": "optional",
        }),
    ]
    for name in spec.order:
        table = spec.tables[name]
        tables.append(tagged("TableRule", {
            "table": name,
            "architecture_id": "META.T." + name,
            "key_columns": table.key_names,
            "producers": (OWNER,),
            "consumers": (OWNER,),
        }))
        for position, column in enumerate(table.columns, start=1):
            columns.append(_column_row(name, position, column))
        bundles.append(tagged("BundleRule", {
            "bundle": REQUEST, "field": name, "field_kind": "table",
            "table": name, "presence": "required",
        }))
    bundles.append(tagged("BundleRule", {
        "bundle": RESULT, "field": "complete", "field_kind": "scalar",
        "scalar_type": "BOOL", "scalar_unit": DASH, "presence": "required",
    }))
    return {
        "ruleset_id": META_ID,
        "version": META_VERSION,
        "schema": META_ID,
        "schema_version": META_VERSION,
        "description": (
            "S.V10 meta projection. Cross-check schema only. "
            "No mathematical result."
        ),
        "commands": (tagged("Command", {
            "command": COMMAND,
            "component": OWNER,
            "request_bundle": REQUEST,
            "result_bundle": RESULT,
        }),),
        "tables": tuple(tables),
        "columns": tuple(columns),
        "foreign_keys": (
            tagged("ForeignKeyRule", {
                "fk_id": "fk-edge-step-literal",
                "table": "EdgeStepLiteral",
                "columns": ("edge_id", "pipeline", "step"),
                "target_table": "EdgeStep",
                "target_columns": ("edge_id", "pipeline", "step"),
                "presence": "required",
                "scope": "same-bundle",
            }),
            tagged("ForeignKeyRule", {
                "fk_id": "fk-arch-edge-step-literal",
                "table": "ArchEdgeStepLiteral",
                "columns": ("edge_id", "pipeline", "step"),
                "target_table": "ArchEdgeStep",
                "target_columns": ("edge_id", "pipeline", "step"),
                "presence": "required",
                "scope": "same-bundle",
            }),
        ),
        "bundles": tuple(bundles),
        "sections": (
            tagged("SectionRule", {
                "bundle": REQUEST, "owner": OWNER, "operations": ("read",),
                "role": "input", "command": COMMAND,
            }),
            tagged("SectionRule", {
                "bundle": RESULT, "owner": OWNER, "operations": ("read",),
                "role": "output", "command": COMMAND,
            }),
        ),
        "writers": (
            tagged("SectionWriter", {
                "bundle": REQUEST, "writer_id": "fixture", "kind": "fixture",
            }),
            tagged("SectionWriter", {
                "bundle": RESULT, "writer_id": "out", "kind": "invocation",
                "component": OWNER, "command": COMMAND,
            }),
        ),
    }


def _architecture_body(body):
    arch = {
        "ruleset_id": body["ruleset_id"],
        "version": body["version"],
        "schema": body["schema"],
        "schema_version": body["schema_version"],
    }
    for left, right in _ARCH.items():
        if left in body:
            arch[right] = body[left]
    return arch


def _encode_rules(body):
    encoded = encode_document(incoming(
        RULES_ID, RULES_VERSION, tagged("Rules", body),
    ), rules_schema())
    if type(encoded) is not bytes:
        raise MetaBlocked(
            "The meta rule document is not encodable by machine-sorter.rules "
            "1.1.0. " + repr(encoded)
        )
    return encoded


def meta_documents():
    """Bootstrap bytes of the meta rule set and its architecture reference."""

    body = _rules_body()
    rule_bytes = _encode_rules(body)
    arch_bytes = _encode_rules(_architecture_body(body))
    return (
        rule_bytes, arch_bytes,
        hashlib.sha256(rule_bytes).hexdigest(),
        hashlib.sha256(arch_bytes).hexdigest(),
    )


def meta_writer(rules_sha256):
    """Fixture writer for the MetaRuleset input section."""

    return WriterContext("fixture", rules_sha256, command=COMMAND)


def bootstrap_projection():
    """Classify every bootstrap row field the rule language can express."""

    registry = rules_schema()[0]
    representable = []
    blocked = []
    for obj in registry.types:
        if obj.name == "Rules":
            continue
        for item in obj.fields:
            kind = _column_kind(item.type)
            if kind is None:
                blocked.append((obj.name, item.name, _blocked_reason(item.type)))
            else:
                representable.append((obj.name, item.name, kind))
    return {
        "schema_id": registry.schema_id,
        "schema_version": registry.version,
        "representable": tuple(representable),
        "unrepresentable": tuple(blocked),
    }


def sv10_status():
    """Cross-check status. The three literal lists remain non-columns."""

    projection = bootstrap_projection()
    return {
        "complete": True,
        "schema_id": projection["schema_id"],
        "unrepresentable": projection["unrepresentable"],
        "reason": (
            "EdgeStep.values, EdgeStep.ok_values, and EdgeStep.blocked_values "
            "are lists of Literal objects. REQUIREMENTS section 12 does not "
            "generate those lists as columns. ED-25 projects them as child "
            "rows. The trusted reader remains machine-sorter.rules. The "
            "generated registry id is machine-sorter.meta and is not that "
            "reader."
        ),
    }


def _column_kind(desc):
    if type(desc) is Scalar:
        return desc.name
    if type(desc) is EnumType:
        return "ENUM"
    if type(desc) is ListType:
        item = desc.item
        if type(item) is Scalar:
            return "LIST:" + item.name
        if type(item) is EnumType:
            return "LIST:ENUM"
        return None
    return None


def _blocked_reason(desc):
    if type(desc) is ListType and type(desc.item) is ObjectRef:
        return "list-of-" + desc.item.name
    if type(desc) is ObjectRef:
        return "object"
    return "not-a-rule-column"


def project_rules(document_bytes):
    """Project one bootstrap document. The meta registry is not used."""

    decoded = read_rules(document_bytes)
    if type(decoded) is not Document:
        return decoded
    return _project_payload(freeze(decoded.payload))


def _project_payload(root):
    spec = specification()
    for name in _ROOT_REQUIRED:
        if name not in root:
            return _refuse("data-loss")
    projection = {name: root[name] for name in _ROOT_REQUIRED}
    if "description" in root:
        projection["description"] = root["description"]
    buckets = {name: [] for name in spec.order}
    literal_seen = {"EdgeStepLiteral": set(), "ArchEdgeStepLiteral": set()}
    marks = []
    for collection in CATALOGUE:
        if collection not in root:
            presence = "absent"
            source_rows = ()
        else:
            source_rows = root[collection]
            if type(source_rows) is not tuple:
                return _refuse("data-loss")
            presence = "empty" if len(source_rows) == 0 else "nonempty"
        marks.append({"collection_id": collection, "presence": presence})
        table = spec.tables[spec.collection_table[collection]]
        seen = set()
        for ordinal, source in enumerate(source_rows, start=1):
            if type(source) is not dict:
                return _refuse("data-loss")
            projected = _project_parent(spec, table, root, source, ordinal)
            if type(projected) is MetaResult:
                return projected
            row, children = projected
            key = _semantic(table, row)
            if key in seen:
                return _refuse("duplicate-key")
            seen.add(key)
            buckets[table.name].append(row)
            if children:
                literal = spec.tables[table.literal_table]
                for child in children:
                    ident = _semantic(literal, child)
                    if ident in literal_seen[literal.name]:
                        return _refuse("duplicate-key")
                    literal_seen[literal.name].add(ident)
                    child["source_ordinal"] = len(buckets[literal.name]) + 1
                    buckets[literal.name].append(child)
    buckets["MetaCollection"] = marks
    for name in spec.order:
        projection[name] = tuple(buckets[name])
    return MetaResult(True, payload=projection)


def _project_parent(spec, table, root, source, ordinal):
    known = {
        column.name for column in table.columns if column.role == "bootstrap"
    }
    if table.literal_table:
        known.update(SLOTS)
    if any(name not in known for name in source):
        return _refuse("data-loss")
    row = {}
    for column in table.columns:
        if column.role == "identity":
            row[column.name] = root[column.name]
        elif column.role == "source-ordinal":
            row[column.name] = ordinal
        elif column.role == "bootstrap":
            if column.name not in source:
                if column.required:
                    return _refuse("data-loss")
                continue
            copied = _copy(source[column.name], column)
            if copied is None:
                return _refuse("data-loss")
            row[column.name] = copied
        elif column.role == "presence":
            presence = _slot_presence(source, column.slot)
            if presence is None:
                return _refuse("data-loss")
            row[column.name] = presence
    children = []
    if table.literal_table:
        literal = spec.tables[table.literal_table]
        for slot in SLOTS:
            if row[slot + "_presence"] != "nonempty":
                continue
            for index, value in enumerate(source[slot], start=1):
                child = _project_literal(spec, literal, root, row, slot, index, value)
                if type(child) is MetaResult:
                    return child
                children.append(child)
    return row, children


def _slot_presence(source, slot):
    if slot not in source:
        return "absent"
    value = source[slot]
    if type(value) is not tuple:
        return None
    if len(value) == 0:
        return "empty"
    return "nonempty"


def _project_literal(spec, table, root, parent, slot, index, value):
    if type(value) is not dict:
        return _refuse("literal-variant")
    present = [name for name in spec.kind_names if name in value]
    if len(present) != 1 or any(name not in spec.kind_names for name in value):
        return _refuse("literal-variant")
    kind = present[0]
    held = value[kind]
    if not _ok_type(held, _value_type(kind), None, None):
        return _refuse("literal-variant")
    row = {}
    for column in table.columns:
        if column.role == "parent-key":
            row[column.name] = parent[column.name]
        elif column.role == "slot":
            row[column.name] = slot
        elif column.role == "literal-ordinal":
            row[column.name] = index
        elif column.role == "identity":
            row[column.name] = root[column.name]
        elif column.role == "kind":
            row[column.name] = kind
        elif column.role == "value" and column.name == kind:
            row[column.name] = held
    return row


def _value_type(kind):
    return {"int": "INT", "rat": "RAT", "text": "TEXT", "bool": "BOOL"}[kind]


def _copy(value, column):
    if column.type_name == "LIST":
        if type(value) is not tuple:
            return None
        return tuple(value)
    return value


def _semantic(table, row):
    return tuple(row[name] for name in table.key_names)


def _ok_type(value, type_name, item_type, enum_values):
    if type_name in _INTEGER:
        if type(value) is not int:
            return False
        if type_name == "NAT":
            return value >= 0
        if type_name == "POS":
            return value >= 1
        return True
    if type_name in _RATIONAL:
        return type(value) is Rational
    if type_name == "BOOL":
        return type(value) is bool
    if type_name == "LIST":
        if type(value) is not tuple:
            return False
        return all(_ok_type(item, item_type, None, None) for item in value)
    if type_name in _TEXT:
        if type(value) is not str:
            return False
        if type_name == "ENUM":
            return value in enum_values
        return True
    return False


def encode_projection(projection, meta_rules, meta_architecture,
                      rules_sha256, architecture_sha256):
    """Encode a projection as a MetaRuleset document."""

    container = open_container(
        meta_rules, meta_architecture, rules_sha256, architecture_sha256,
    )
    if type(container).__name__ != "Container":
        return container
    return _encode_projection(projection, container)


def _encode_projection(projection, container):
    spec = specification()
    body = {}
    for name in _ROOT_REQUIRED:
        body[name] = projection[name]
    if "description" in projection:
        body["description"] = projection["description"]
    for name in spec.order:
        body[name] = tuple(tagged(name, row) for row in projection[name])
    return encode_document(incoming(
        container.index["schema"], container.index["schema_version"],
        tagged(REQUEST, body),
    ), registry_for(container.registry, REQUEST))


def invert(sorted_payload):
    """Rebuild a Rules payload from a sorted projection. ED-25.

    The source document and the pre-SORT projection are not arguments.
    """

    if type(sorted_payload).__name__ == "Tagged":
        sorted_payload = freeze(sorted_payload)
    if type(sorted_payload) is not dict:
        return _refuse("data-loss")
    spec = specification()
    known = set(_ROOT_REQUIRED) | {"description"} | set(spec.order)
    if any(name not in known for name in sorted_payload):
        return _refuse("data-loss")
    for name in _ROOT_REQUIRED:
        if name not in sorted_payload or type(sorted_payload[name]) is not str:
            return _refuse("data-loss")
    if "description" in sorted_payload and type(sorted_payload["description"]) is not str:
        return _refuse("data-loss")
    rows = {}
    for name in spec.order:
        if name not in sorted_payload or type(sorted_payload[name]) is not tuple:
            return _refuse("data-loss")
        converted = []
        for item in sorted_payload[name]:
            frozen = freeze(item) if type(item).__name__ == "Tagged" else item
            if type(frozen) is not dict:
                return _refuse("data-loss")
            checked = _check_row(spec.tables[name], frozen)
            if type(checked) is MetaResult:
                return checked
            if name != "MetaCollection":
                if (
                    frozen.get("ruleset_id") != sorted_payload["ruleset_id"]
                    or frozen.get("version") != sorted_payload["version"]
                ):
                    return _refuse("data-loss")
            converted.append(frozen)
        rows[name] = tuple(converted)
    marks = rows["MetaCollection"]
    if len(marks) != len(CATALOGUE):
        return _refuse("collection-identity")
    presence = {}
    for mark in marks:
        ident = mark.get("collection_id")
        if ident in presence or ident not in spec.collection_table:
            return _refuse("collection-identity")
        if mark.get("presence") not in PRESENCE_VALUES:
            return _refuse("data-loss")
        presence[ident] = mark["presence"]
    if set(presence) != set(CATALOGUE):
        return _refuse("collection-identity")
    prepared = {}
    for collection in CATALOGUE:
        table = spec.tables[spec.collection_table[collection]]
        group = rows[table.name]
        state = presence[collection]
        if state in {"absent", "empty"}:
            if group:
                return _refuse("data-loss")
            prepared[collection] = ()
            continue
        if not group:
            return _refuse("data-loss")
        ordinals = [row["source_ordinal"] for row in group]
        if sorted(ordinals) != list(range(1, len(group) + 1)):
            return _refuse("ordinal")
        seen = set()
        ordered = []
        for row in sorted(group, key=lambda item: item["source_ordinal"]):
            key = _semantic(table, row)
            if key in seen:
                return _refuse("duplicate-key")
            seen.add(key)
            ordered.append(row)
        prepared[collection] = tuple(ordered)
    literals = {
        "EdgeStepLiteral": rows["EdgeStepLiteral"],
        "ArchEdgeStepLiteral": rows["ArchEdgeStepLiteral"],
    }
    child_groups = {"EdgeStepLiteral": {}, "ArchEdgeStepLiteral": {}}
    for name in child_groups:
        parent_name = "EdgeStep" if name == "EdgeStepLiteral" else "ArchEdgeStep"
        parents = {
            (row["edge_id"], row["pipeline"], row["step"]): row
            for collection, group in prepared.items()
            if spec.collection_table[collection] == parent_name
            for row in group
        }
        for child in literals[name]:
            if child["slot"] not in SLOTS:
                return _refuse("literal-variant")
            kind = child.get("literal_kind")
            present = [item for item in spec.kind_names if item in child]
            if (
                kind not in spec.kind_names or present != [kind]
                or not _ok_type(child[kind], _value_type(kind), None, None)
            ):
                return _refuse("literal-variant")
            parent_key = (child["edge_id"], child["pipeline"], child["step"])
            parent = parents.get(parent_key)
            if parent is None:
                return _refuse("literal-parent")
            if parent[child["slot"] + "_presence"] != "nonempty":
                return _refuse("literal-presence")
            child_groups[name].setdefault(
                parent_key + (child["slot"],), []
            ).append(child)
        for collection, group in prepared.items():
            if spec.collection_table[collection] != parent_name:
                continue
            for parent in group:
                parent_key = (parent["edge_id"], parent["pipeline"], parent["step"])
                for slot in SLOTS:
                    state = parent[slot + "_presence"]
                    found = child_groups[name].get(parent_key + (slot,), [])
                    if state == "nonempty" and not found:
                        return _refuse("literal-presence")
                    if state != "nonempty" and found:
                        return _refuse("literal-presence")
                    if not found:
                        continue
                    ordinals = [item["ordinal"] for item in found]
                    if sorted(ordinals) != list(range(1, len(found) + 1)):
                        return _refuse("literal-ordinal")
        if literals[name]:
            ordinals = [row["source_ordinal"] for row in literals[name]]
            if sorted(ordinals) != list(range(1, len(literals[name]) + 1)):
                return _refuse("ordinal")
    rebuilt = {name: sorted_payload[name] for name in _ROOT_REQUIRED}
    if "description" in sorted_payload:
        rebuilt["description"] = sorted_payload["description"]
    for collection in CATALOGUE:
        state = presence[collection]
        if state == "absent":
            continue
        table = spec.tables[spec.collection_table[collection]]
        if state == "empty":
            rebuilt[collection] = ()
            continue
        rebuilt[collection] = tuple(
            _emit_row(spec, table, row, child_groups) for row in prepared[collection]
        )
    return MetaResult(True, payload=rebuilt)


def _check_row(table, row):
    known = {column.name for column in table.columns}
    if any(name not in known for name in row):
        return _refuse("data-loss")
    for column in table.columns:
        if column.name not in row:
            if column.required:
                return _refuse("data-loss")
            continue
        if _ok_type(
            row[column.name], column.type_name, column.item_type, column.enum_values,
        ):
            continue
        # An unknown slot or kind is the literal-variant refusal, not a
        # dropped column. ED-25 expected results.
        if column.role in {"slot", "kind"} and type(row[column.name]) is str:
            continue
        return _refuse("data-loss")
    return None


def _emit_row(spec, table, row, child_groups):
    body = {}
    for column in table.columns:
        if column.role == "bootstrap" and column.name in row:
            body[column.name] = row[column.name]
    if table.literal_table:
        groups = child_groups[table.literal_table]
        parent_key = (row["edge_id"], row["pipeline"], row["step"])
        for slot in SLOTS:
            state = row[slot + "_presence"]
            if state == "absent":
                continue
            if state == "empty":
                body[slot] = ()
                continue
            found = groups[parent_key + (slot,)]
            ordered = sorted(found, key=lambda item: item["ordinal"])
            body[slot] = tuple(
                tagged("Literal", {item["literal_kind"]: item[item["literal_kind"]]})
                for item in ordered
            )
    return tagged(table.object_name, body)


def canonical_rules_bytes(payload):
    """Canonical bootstrap bytes of one Rules payload, with no provenance."""

    if type(payload) is dict:
        payload = tagged("Rules", payload)
    return encode_document(incoming(
        RULES_ID, RULES_VERSION, payload,
    ), rules_schema())


def sv10_round_trip(document_bytes, meta_rules, meta_architecture,
                    rules_sha256, architecture_sha256):
    """SORT the projection and compare canonical bootstrap payload bytes."""

    container = open_container(
        meta_rules, meta_architecture, rules_sha256, architecture_sha256,
    )
    if type(container).__name__ != "Container":
        return container
    decoded = read_rules(document_bytes)
    if type(decoded) is not Document:
        return decoded
    source_canonical = canonical_rules_bytes(decoded.payload)
    if type(source_canonical) is not bytes:
        return source_canonical
    projected = project_rules(document_bytes)
    if type(projected) is not MetaResult:
        return projected
    if not projected.accepted:
        return projected
    encoded = _encode_projection(projected.payload, container)
    if type(encoded) is not bytes:
        return encoded
    from machine_sorter import sort, tag
    tagged_bytes = tag(
        encoded, meta_rules, meta_architecture, rules_sha256,
        architecture_sha256, REQUEST,
    )
    if type(tagged_bytes) is not bytes:
        return tagged_bytes
    outcome = sort(
        tagged_bytes, meta_writer(rules_sha256), meta_rules, meta_architecture,
        rules_sha256, architecture_sha256,
    )
    if type(outcome).__name__ != "SortOutcome" or not outcome.accepted:
        return outcome
    rebuilt = invert(outcome.payload)
    if type(rebuilt) is not MetaResult or not rebuilt.accepted:
        return rebuilt
    produced = canonical_rules_bytes(rebuilt.payload)
    if type(produced) is not bytes or produced != source_canonical:
        return _refuse("payload-mismatch")
    return MetaResult(True)
