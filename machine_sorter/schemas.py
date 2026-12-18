"""Hand-written exchange schemas for the universal sorter.

The bootstrap schema is machine-sorter.rules 1.1.0. It does not call
CHECK, GENERATE, or SORT. The tagged, ledger, and contributor schemas
are the other fixed registries. Engineering decision ED-21 in the
frozen requirements: one root, and the Arch* tables are lists in that
same schema.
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

RULES_ID = "machine-sorter.rules"
RULES_VERSION = "1.1.0"
TAGGED_ID = "machine-sorter.tagged"
TAGGED_VERSION = "1.0.0"
LEDGER_ID = "machine-sorter.ledger"
LEDGER_VERSION = "1.0.0"
CONTRIBUTORS_ID = "machine-sorter.contributors"
CONTRIBUTORS_VERSION = "1.0.0"

DASH = "\u2014"
COLUMN_TYPES = (
    "INT", "NAT", "POS", "RAT", "TIME", "WIDTH", "HEIGHT",
    "BOOL", "TEXT", "ID", "SHA", "RUN", "VER", "ENUM", "LIST", "KEY",
)
INTEGER_TYPES = frozenset({"INT", "NAT", "POS"})
RATIONAL_TYPES = frozenset({"RAT", "TIME", "WIDTH", "HEIGHT"})
TEXT_TYPES = frozenset({"TEXT", "ID", "ENUM", "SHA", "RUN", "VER"})
NUMERIC_CONSTRAINTS = frozenset({
    "S.C.nonneg", "S.C.nonzero", "S.C.unit-interval",
})
LIST_CONSTRAINTS = frozenset({
    "S.C.nonempty-list", "S.C.strictly-increasing", "S.C.unique-elements",
})
CONSTRAINTS = NUMERIC_CONSTRAINTS | LIST_CONSTRAINTS
FIXED_UNITS = frozenset({
    "u", "abs1", "piece", "term", "cols1", "level", "transition", "step", DASH,
})
PRESENCE = frozenset({"required", "optional", "conditional"})
SCOPES = frozenset({"same-bundle", "upstream", "either"})
RELATIONS = frozenset({"lt", "le"})


def _req(name, desc):
    return field(name, "required", desc)


def _opt(name, desc):
    return field(name, "optional", desc)


def _id():
    return scalar("ID")


def _text():
    return scalar("TEXT")


def _ids():
    return list_of(_id())


def _texts():
    return list_of(_text())


def _literals():
    return list_of(object_of("Literal"))


def rules_schema():
    """The bootstrap registry as a one-schema tuple."""

    literal = object_type("Literal", (
        _opt("int", scalar("INT")),
        _opt("rat", scalar("RAT")),
        _opt("text", _text()),
        _opt("bool", scalar("BOOL")),
    ))
    command = object_type("Command", (
        _req("command", _id()),
        _req("component", _id()),
        _req("request_bundle", _id()),
        _req("result_bundle", _id()),
    ))
    table = object_type("TableRule", (
        _req("table", _id()),
        _req("architecture_id", _id()),
        _opt("row_statement", _text()),
        _req("key_columns", _ids()),
        _req("producers", _ids()),
        _req("consumers", _ids()),
    ))
    column = object_type("ColumnRule", (
        _req("table", _id()),
        _req("column", _id()),
        _req("position", scalar("NAT")),
        _req("column_type", _id()),
        _opt("list_item_type", _id()),
        _req("unit", _text()),
        _req("presence", _id()),
        _req("is_key", scalar("BOOL")),
        _opt("enum_values", _texts()),
        _opt("constraints", _ids()),
        _opt("architecture_id", _id()),
    ))
    foreign = object_type("ForeignKeyRule", (
        _req("fk_id", _id()),
        _req("table", _id()),
        _req("columns", _ids()),
        _req("target_table", _id()),
        _req("target_columns", _ids()),
        _req("presence", _id()),
        _req("scope", _id()),
    ))
    condition = object_type("ConditionRule", (
        _req("table", _id()),
        _req("column", _id()),
        _req("when_column", _id()),
        _req("when_values", _texts()),
    ))
    relation = object_type("RelationRule", (
        _req("table", _id()),
        _req("relation_id", _id()),
        _req("left", _id()),
        _req("op", _id()),
        _req("right", _id()),
    ))
    bundle = object_type("BundleRule", (
        _req("bundle", _id()),
        _req("field", _id()),
        _req("field_kind", _id()),
        _opt("table", _id()),
        _opt("scalar_type", _id()),
        _opt("scalar_unit", _text()),
        _req("presence", _id()),
        _opt("min_rows", scalar("NAT")),
        _opt("max_rows", scalar("NAT")),
        _opt("scalar_list_item_type", _id()),
        _opt("scalar_enum_values", _texts()),
    ))
    field_condition = object_type("FieldConditionRule", (
        _req("bundle", _id()),
        _req("field", _id()),
        _req("when_field", _id()),
        _opt("when_column", _id()),
        _req("when_values", _texts()),
    ))
    edge = object_type("Edge", (
        _req("edge_id", _id()),
        _req("from_ruleset", _id()),
        _req("from_bundle", _id()),
        _req("to_ruleset", _id()),
        _req("to_bundle", _id()),
    ))
    step = object_type("EdgeStep", (
        _req("edge_id", _id()),
        _req("pipeline", _id()),
        _req("step", scalar("NAT")),
        _req("op", _id()),
        _opt("table", _id()),
        _opt("on_left", _ids()),
        _opt("on_right", _ids()),
        _opt("column", _text()),
        _opt("values", _literals()),
        _opt("cardinality", _id()),
        _opt("ok_values", _literals()),
        _opt("blocked_values", _literals()),
        _opt("scope", _id()),
    ))
    edge_map = object_type("EdgeMap", (
        _req("edge_id", _id()),
        _req("pipeline", _id()),
        _req("item", _id()),
        _req("from_ref", _text()),
        _req("to_kind", _id()),
        _opt("to_table", _id()),
        _opt("to_column", _id()),
        _opt("to_field", _id()),
        _req("to_key", _id()),
        _opt("key_columns", _ids()),
        _req("role", _id()),
    ))
    section = object_type("SectionRule", (
        _req("bundle", _id()),
        _req("owner", _id()),
        _req("operations", _ids()),
        _req("role", _id()),
        _req("command", _id()),
        _opt("verification_tables", _ids()),
    ))
    # job is a member so a rule document that uses it can be decoded.
    # S.K11 rejects it. It is not an alias of invocation. ED-16.
    writer = object_type("SectionWriter", (
        _req("bundle", _id()),
        _req("writer_id", _id()),
        _req("kind", enumeration(("invocation", "fixture", "edge", "job"))),
        _opt("component", _id()),
        _opt("command", _id()),
        _opt("edge_id", _id()),
    ))
    types = (
        literal, command, table, column, foreign, condition, relation,
        bundle, field_condition, edge, step, edge_map, section, writer,
        object_type("Rules", (
            _req("ruleset_id", _id()),
            _req("version", scalar("VER")),
            _req("schema", _id()),
            _req("schema_version", scalar("VER")),
            _opt("description", _text()),
            _opt("commands", list_of(object_of("Command"))),
            _opt("tables", list_of(object_of("TableRule"))),
            _opt("columns", list_of(object_of("ColumnRule"))),
            _opt("foreign_keys", list_of(object_of("ForeignKeyRule"))),
            _opt("conditions", list_of(object_of("ConditionRule"))),
            _opt("relations", list_of(object_of("RelationRule"))),
            _opt("bundles", list_of(object_of("BundleRule"))),
            _opt("field_conditions", list_of(object_of("FieldConditionRule"))),
            _opt("edges", list_of(object_of("Edge"))),
            _opt("edge_steps", list_of(object_of("EdgeStep"))),
            _opt("edge_maps", list_of(object_of("EdgeMap"))),
            _opt("sections", list_of(object_of("SectionRule"))),
            _opt("writers", list_of(object_of("SectionWriter"))),
            _opt("arch_commands", list_of(object_of("Command"))),
            _opt("arch_tables", list_of(object_of("TableRule"))),
            _opt("arch_columns", list_of(object_of("ColumnRule"))),
            _opt("arch_foreign_keys", list_of(object_of("ForeignKeyRule"))),
            _opt("arch_conditions", list_of(object_of("ConditionRule"))),
            _opt("arch_relations", list_of(object_of("RelationRule"))),
            _opt("arch_bundles", list_of(object_of("BundleRule"))),
            _opt("arch_field_conditions", list_of(object_of("FieldConditionRule"))),
            _opt("arch_sections", list_of(object_of("SectionRule"))),
            _opt("arch_writers", list_of(object_of("SectionWriter"))),
            _opt("arch_edges", list_of(object_of("Edge"))),
            _opt("arch_edge_steps", list_of(object_of("EdgeStep"))),
            _opt("arch_edge_maps", list_of(object_of("EdgeMap"))),
        )),
    )
    return (schema(RULES_ID, RULES_VERSION, "Rules", types),)


def tagged_schema():
    key_part = object_type("KeyPart", (
        _req("column", _id()),
        _opt("int", scalar("INT")),
        _opt("rat", scalar("RAT")),
        _opt("text", _text()),
    ))
    value = object_type("Value", (
        _opt("int", scalar("INT")),
        _opt("rat", scalar("RAT")),
        _opt("text", _text()),
        _opt("bool", scalar("BOOL")),
    ))
    source = object_type("SourceRef", (
        _req("ref_id", _id()),
        _req("derived_table", _id()),
        _req("derived_key", list_of(object_of("KeyPart"))),
        _req("role", _id()),
        _req("origin", enumeration(("fixture", "upstream"))),
        _req("source_document_sha256", scalar("SHA")),
        _opt("source_run", scalar("RUN")),
        _req("source_table", _id()),
        _req("source_key", list_of(object_of("KeyPart"))),
    ))
    record = object_type("TaggedRecord", (
        _req("record_id", _id()),
        _req("kind", enumeration(("cell", "row", "scalar", "empty-table"))),
        _req("tag", _id()),
        _opt("key", list_of(object_of("KeyPart"))),
        _opt("unit", _text()),
        _opt("int", scalar("INT")),
        _opt("rat", scalar("RAT")),
        _opt("text", _text()),
        _opt("bool", scalar("BOOL")),
        _opt("list", list_of(object_of("Value"))),
        _opt("key_value", list_of(object_of("KeyPart"))),
        _opt("source_refs", _ids()),
    ))
    document = object_type("TaggedDocument", (
        _req("ruleset_id", _id()),
        _req("ruleset_version", scalar("VER")),
        _req("ruleset_sha256", scalar("SHA")),
        _req("bundle", _id()),
        _req("records", list_of(object_of("TaggedRecord"))),
        _opt("sources", list_of(object_of("SourceRef"))),
    ))
    return (schema(
        TAGGED_ID, TAGGED_VERSION, "TaggedDocument",
        (key_part, value, source, record, document),
    ),)


def ledger_schema():
    record = object_type("SectionRecord", (
        _req("bundle", _id()),
        _req("command", _id()),
        _req("component", _id()),
        _opt("contributors_sha256", scalar("SHA")),
        _opt("fixture_sha256", scalar("SHA")),
        _req("instance_id", _id()),
        _req("path", _text()),
        _opt("previous_entry_sha256", scalar("SHA")),
        _req("ruleset_id", _id()),
        _req("ruleset_sha256", scalar("SHA")),
        _opt("run_id", scalar("RUN")),
        _req("seq", scalar("NAT")),
        _req("sha256", scalar("SHA")),
        _req("size", scalar("NAT")),
        _opt("stage", _id()),
        _req("writer_kind", enumeration((
            "invocation", "fixture", "edge", "assembled",
        ))),
    ))
    return (schema(LEDGER_ID, LEDGER_VERSION, "SectionRecord", (record,)),)


def contributor_schema():
    row = object_type("Contributor", (
        _req("contributor_index", scalar("NAT")),
        _opt("edge_id", _id()),
        _opt("fixture_id", _id()),
        _opt("from_run", scalar("RUN")),
        _req("kind", enumeration(("edge", "fixture"))),
        _req("seq", scalar("NAT")),
        _opt("to_stage", _id()),
    ))
    root = object_type("ContributorList", (
        _req("contributors", list_of(object_of("Contributor"))),
    ))
    return (schema(
        CONTRIBUTORS_ID, CONTRIBUTORS_VERSION, "ContributorList", (row, root),
    ),)
