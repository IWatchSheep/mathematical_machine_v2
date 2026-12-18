# ED-25 — S.V10 meta projection

**Status: proposed amendment. Not implemented. Not a replacement of the frozen design.**

The Author approved this direction in Assignment 14C. The five frozen documents stay as fingerprinted in `machine_sorter/design/FINGERPRINTS.md`. This directory is the versioned amendment linked to them. Implementation of the projection waits for approval of these details.

## What this amendment is

**Engineering decision ED-25.** S.V10 remains the cross-check in REQUIREMENTS §12: `machine-sorter.meta` is generated from the bootstrap schema, and every rule document used by the tests, including that meta document, round-trips through SORT. The trusted path stays the hand-written bootstrap reader, then CHECK, then GENERATE. Meta is not a validator and not a replacement reader.

The conflict this amendment resolves is representational. Bootstrap `EdgeStep.values`, `EdgeStep.ok_values`, and `EdgeStep.blocked_values` are `list_of(object_of("Literal"))`. REQUIREMENTS §12 and README §G.4.4.2 generate lists of scalars only. KEY is the only structured column, and a KeyPart cannot carry `Literal`'s `bool`. Dropping the three fields would not reproduce the decoded tables. ED-25 does not change rule language 1.1.0, the bootstrap schema id `machine-sorter.rules` 1.1.0, or any wire schema id.

## Projection binding

1. Decode the source with `rules_schema()`. Do not decode it with the generated meta registry.
2. Project every root scalar, every collection in the closed catalogue below, every representable field, and every Literal list. Preserve absent versus present-empty versus present-nonempty. Preserve list order and collection order.
3. Give normal collections and Arch* collections separate tables, so equal semantic keys do not collide. `source_ordinal` is projection metadata. It is not the SORT key.
4. CHECK and GENERATE the meta rule set with the trusted bootstrap path. TAG and SORT the projection with the universal sorter. Invert the projection. Compare canonical payload bytes, not the production projection with itself.

The meta rule set is a bootstrap document:

| Field | Value |
|---|---|
| `ruleset_id` | `machine-sorter.meta` |
| `version` | `1.0.0` |
| `schema` | `machine-sorter.meta` |
| `schema_version` | `1.0.0` |

GENERATE therefore emits exchange registries whose schema id is `machine-sorter.meta`. Decoding a bootstrap rule document with that registry is a rejection. Decoding the meta rule document with `machine-sorter.rules` remains the trusted read.

Its architecture reference is a second bootstrap document whose Arch* rows mirror the meta rows on the ED-21 comparison columns. S.K9 and S.K10 apply to that pair. H-1 through H-9 are not reconstructed.

## Root bundle

One bundle, `MetaRuleset`. Its scalar fields are the bootstrap root, with the same presence:

| Field | Type | Presence |
|---|---|---|
| `ruleset_id` | ID | required |
| `version` | VER | required |
| `schema` | ID | required |
| `schema_version` | VER | required |
| `description` | TEXT | optional |

`MetaCollection` is one row per catalogue id. It is projection metadata, not a bootstrap collection, and the inverse does not emit it as a `Rules` field.

| Column | Type | Presence | Key |
|---|---|---|---|
| `collection_id` | ID | required | yes |
| `presence` | ENUM `absent`, `empty`, `nonempty` | required | no |

The catalogue, in bootstrap field order, is exactly these 26 ids: `commands`, `tables`, `columns`, `foreign_keys`, `conditions`, `relations`, `bundles`, `field_conditions`, `edges`, `edge_steps`, `edge_maps`, `sections`, `writers`, `arch_commands`, `arch_tables`, `arch_columns`, `arch_foreign_keys`, `arch_conditions`, `arch_relations`, `arch_bundles`, `arch_field_conditions`, `arch_sections`, `arch_writers`, `arch_edges`, `arch_edge_steps`, `arch_edge_maps`.

A missing id, an unknown id, or a duplicate id is a refusal.

## Row tables

Each table below exists twice: the normal name, and the same name prefixed by `Arch`. The Arch table holds only the matching `arch_*` collection. Columns and keys are the same. `source_ordinal` is a required NAT on every row and is not part of the key. It is the 1-based position in that collection.

`ruleset_id` and `version` are copied from the root. Where §5.2 includes them in the primary key, they are key columns. On `Edge`, `EdgeStep`, `EdgeMap`, and the Literal tables, §5.2 does not include them, so they are required non-key columns and the inverse checks that they equal the root.

| Table | Primary key | Other bootstrap fields |
|---|---|---|
| `Command` | `ruleset_id`, `version`, `command` | `component`, `request_bundle`, `result_bundle` |
| `TableRule` | `ruleset_id`, `version`, `table` | `architecture_id`, optional `row_statement`, `key_columns`, `producers`, `consumers` |
| `ColumnRule` | `ruleset_id`, `version`, `table`, `column` | `position`, `column_type`, optional `list_item_type`, `unit`, `presence`, `is_key`, optional `enum_values`, optional `constraints`, optional `architecture_id` |
| `ForeignKeyRule` | `ruleset_id`, `version`, `fk_id` | `table`, `columns`, `target_table`, `target_columns`, `presence`, `scope` |
| `ConditionRule` | `ruleset_id`, `version`, `table`, `column` | `when_column`, `when_values` |
| `RelationRule` | `ruleset_id`, `version`, `table`, `relation_id` | `left`, `op`, `right` |
| `BundleRule` | `ruleset_id`, `version`, `bundle`, `field` | `field_kind`, optional `table`, optional `scalar_type`, optional `scalar_unit`, `presence`, optional `min_rows`, optional `max_rows`, optional `scalar_list_item_type`, optional `scalar_enum_values` |
| `FieldConditionRule` | `ruleset_id`, `version`, `bundle`, `field` | `when_field`, optional `when_column`, `when_values` |
| `Edge` | `edge_id` | `ruleset_id`, `version`, `from_ruleset`, `from_bundle`, `to_ruleset`, `to_bundle` |
| `EdgeStep` | `edge_id`, `pipeline`, `step` | `ruleset_id`, `version`, `op`, optional `table`, optional `on_left`, optional `on_right`, optional `column`, optional `cardinality`, optional `scope`, and the three presence columns below |
| `EdgeMap` | `edge_id`, `pipeline`, `item` | `ruleset_id`, `version`, `from_ref`, `to_kind`, optional `to_table`, optional `to_column`, optional `to_field`, `to_key`, optional `key_columns`, `role` |
| `SectionRule` | `ruleset_id`, `version`, `bundle` | `owner`, `operations`, `role`, `command`, optional `verification_tables` |
| `SectionWriter` | `ruleset_id`, `version`, `bundle`, `writer_id` | `kind`, optional `component`, optional `command`, optional `edge_id` |

Types follow the bootstrap field: ID, VER, TEXT, NAT, INT, RAT, BOOL, or LIST of ID or LIST of TEXT. An optional bootstrap field is an optional column. A required bootstrap field is a required column. BOOL `false` and INT `0` are present values.

An optional list of scalars uses the LIST column itself:

| Source | Projection |
|---|---|
| field absent | column absent |
| field present and `()` | present empty list |
| field present and non-empty | present list, same order, same typed elements |

No list of objects is a column.

## Literal children

`EdgeStep` gains three required ENUM columns, each `absent`, `empty`, or `nonempty`: `values_presence`, `ok_values_presence`, `blocked_values_presence`. They record the bootstrap field. They are not Literal rows.

`EdgeStepLiteral` and `ArchEdgeStepLiteral` hold the elements. No sentinel row is written for an absent or empty slot.

| Column | Type | Presence | Key |
|---|---|---|---|
| `ruleset_id` | ID | required | no |
| `version` | VER | required | no |
| `edge_id` | ID | required | yes |
| `pipeline` | ID | required | yes |
| `step` | NAT | required | yes |
| `slot` | ENUM `values`, `ok_values`, `blocked_values` | required | yes |
| `ordinal` | NAT | required | yes |
| `literal_kind` | ENUM `int`, `rat`, `text`, `bool` | required | no |
| `int` | INT | optional | no |
| `rat` | RAT | optional | no |
| `text` | TEXT | optional | no |
| `bool` | BOOL | optional | no |

`ordinal` is 1-based and contiguous inside one parent slot. Exactly one value column is present, and `literal_kind` names it. The other three are absent. A rational stays a rational. Text stays Unicode text. `false` and `0` are values.

The foreign key is (`edge_id`, `pipeline`, `step`) to the parent table's complete key. `EdgeStepLiteral` references `EdgeStep`. `ArchEdgeStepLiteral` references `ArchEdgeStep`. A child whose parent is absent, or whose slot is not `nonempty`, is a refusal.

## Inverse and comparison

The inverse reads the root scalars first. It then requires the 26 collection rows. For each nonempty collection it orders rows by `source_ordinal`, requires that sequence to be 1 through n with no duplicate semantic key, and rebuilds each object from its columns. Empty means a present empty list. Absent means the field is omitted. For each EdgeStep it rebuilds `values`, `ok_values`, and `blocked_values` from the child rows in ordinal order, or omits the field, or writes an empty list, according to the presence column.

The rebuilt `Rules` payload is encoded with the bootstrap registry. The comparison is the canonical payload bytes of that encoding against the canonical payload bytes of the independently decoded source. S.V2 does not require whole-envelope equality. The production projection is not the oracle for that comparison: the witness bytes in EXPECTED_RESULTS.md are fixed before implementation.

A shuffle of projection rows or tagged records that preserves keys and ordinals does not change the canonical projection. A changed literal, a dropped `false` or `0`, a stringified rational, a gap, a duplicate, an extra field, or a normal row placed in an Arch table changes the payload or is a refusal.
