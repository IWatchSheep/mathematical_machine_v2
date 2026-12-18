# INFRA-03 universal sorter and section store — requirements

**Status: amended in Assignment 14 and frozen for implementation.** The Author authorized the S-01, S-02, and S-03 amendment on 2026-12-17. ChatGPT had substantially accepted the Assignment 13A design. This document does not accept an implementation. Where an Assignment 13 engineering paragraph and §17 differ, §17 governs. Where §17 and §18 differ, §18 governs. The Assignment 13A bytes are in `previous/assignment-13a/`.

ChatGPT's independent flowchart and consistency findings are preserved byte for byte at the start of `FLOWCHART.md` and `CONSISTENCY.md`. Assignment 13A notes are appended after them.

The governing text is original README §G.4.4, read with §G.1, §G.2, §G.4.1, §G.4.2, and §G.4.3. §G.4.4.14 governs earlier wording in §G.4.4 where they differ. Quoted passages are in [`../../reference/INFRA_03_GOVERNING_PASSAGES.md`](../../reference/INFRA_03_GOVERNING_PASSAGES.md). The README identity used here is 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`.

## 1. Where this component sits

§F.0 step 3b and §G.2 name one library, `machine_sorter`, after the exact exchange and the process runner, and before a PROJECT-01 command-line program. §G.0 states the method: describe the mathematics, the rows, the columns, and their relationships; then one sorter organizes every executable's data into independently owned job sections, kept as separate sealed files.

**Engineering decision ED-1.** The design files live in `machine_sorter/design/`. The directory name is the name in §G.2. This proposal creates no Python package. The interface version of this component in this repository is the string `1`. That string is not the historical package version `0.7.0`, not the historical fingerprint `e24a99c17a65e58476238869ec17d2314a2377044de21f616882cb5c40a15dd7`, and not the wire `format_version`. The rule language remains `machine-sorter.rules` **1.1.0**, which §G.4.4.2 and §G.4.4.14 require.

**Engineering decision ED-2.** §G.4.4.11 lists stages S-1 through S-7, each independently reviewable on the original machine, and records that those stages were accepted there. This repository specifies the whole component in one design package. The stage table remains the list of capabilities and acceptance conditions. It is not seven packages and not seven commits. The historical review commits named in that table are history.

## 2. Responsibility

| Mechanism | Responsibility | Boundary stated by §G.4.4 |
|---|---|---|
| Bootstrap reader | Decode a rule document with one fixed, hand-written schema | The reader does not call the checker, the generator, or the sorter |
| Rule checker, S.OP.CHECK | Verify the rule tables. Emit a CSV of checks. A rule-set SHA may be approved only after this check passes | The checker does not sort payload data |
| Schema generator, S.OP.GENERATE | Build one `machine_exchange` registry for each checked rule set | The generator does not change `machine_exchange` |
| Sorter, S.OP.SORT, S.OP.TAG, S.OP.ROUTE | Organize tagged data into bundles and route published results | Selection, joins, copying, and key mapping only. Computation stays in an executable. Scheduling stays in PROJECT-10 |
| Section store, S.OP.STORE, S.OP.LOAD | No-overwrite section files and an append-only hash-chained ledger | INFRA-02 `publish` is unchanged |
| Executables | Mathematical operations | Data organization stays in this component |
| Runner | Runs and publication | This component calls the accepted runner. It does not replace it |

The public operations named in §G.2 are `check`, `sort`, `tag`, `route`, `assemble`, `store`, and `load`. §G.4.4.5 also defines S.OP.READ and S.OP.GENERATE. **Engineering decision ED-3.** The library exposes those nine operations. READ and GENERATE are the two operations the section defines beyond the §G.2 list.

There is no command-line program in this design. §G.4.4.8 says front ends report rejections with exit code 2. **Engineering decision ED-4.** The library returns the rejection rows and the neutralized CSV. It does not exit the process.

## 3. What stays outside this design

- PROJECT-01, the exact exchange, and the process runner stay as accepted. Their interfaces are used and not changed.
- No PROJECT-02 container is transcribed here. F-16 says the early acceptance examples run on test-only rule sets that copy the README columns.
- PROJECT-10 StagePlan binding, the preserved home of the trusted ledger head, and structures §G.5 does not foresee stay deferred, as §G.4.4.14 lists them (CR-16, CR-17, CR-18, CR-19, F-7, F-18).
- A strict tagged-CSV reader for people stays deferred (S-AR-3, §G.4.4.10).
- Operating-system access control is out of scope (§G.4.4.12). Separate files are not a security boundary. Alteration is detected. It is not prevented against a person who can rewrite both the file and the ledger.
- Durability against power loss is not claimed (§G.4.4.14).
- The historical eleven-module package, its tests, and its fingerprint are not a requirement to copy code.

## 4. Documents this component uses

INFRA-01 provides every document, exact number, canonical form, and error (§G.4.4). The accepted exchange in this repository is that provider. Its constructors are `schema`, `object_type`, `field`, `scalar`, `enumeration`, `list_of`, and `object_of`. Its operations are `decode_document`, `encode_document`, `canonical_bytes`, and `take_registry`. Format name `machine_exchange`, format version `1.0.0`. JSON `null` is never used (§G.1.6). Rationals are canonical fraction strings. No floats.

INFRA-02 provides every run and publication. The accepted runner operations used here are `prepare`, `execute`, and `publish`, plus the sealed `Invocation` and `Result` records those operations return. `publish(result, offered, destination, expected_invocation)` is the accepted signature. The README's three-argument illustration is the historical call shape. **Engineering decision ED-5.** STORE passes the verified output bytes as `offered` and the unique temporary path as `destination`. The signature is not wrapped into a three-argument call and is not changed.

A publishable runner result is status `ok` with an intact sealed row (§G.4.2). The runner's ten statuses and twenty-three publication comparisons stay the runner's. This component does not add a status to that set.

`run_id` is 32 lowercase hexadecimal characters, 128 random bits (§G.1.2, §G.4.4.13). SHA-256 digests are 64 lowercase hexadecimal characters.

## 5. Rule language

### 5.1 Bootstrap schema

The bootstrap schema is a fixed exchange registry, schema id `machine-sorter.rules`, version **1.1.0**. It is written by hand and reviewed on its own. It defines exactly the rule tables below, including the additions §G.4.4.14 records. A rule document is decoded with this schema (S.OP.READ), then checked (S.OP.CHECK), then approved by SHA-256 in trusted configuration. Uniqueness of rule-table keys is S.K1.

The trusted path is bootstrap reader, then checker, then generator, then sorter. Sorting a rule document through the meta rule set is cross-check S.V10 only.

### 5.2 Rule tables

Primary keys and columns are those in §G.4.4.2, §G.4.4.4, and §G.4.4.12, plus the corrections in §G.4.4.14 that change a column:

| Table | One row | Primary key |
|---|---|---|
| `S.T.RuleSet` | one rule set | `ruleset_id`, `version` |
| `S.T.Command` | one command (F-4) | `ruleset_id`, `version`, `command` |
| `S.T.TableRule` | one table | `ruleset_id`, `version`, `table` |
| `S.T.ColumnRule` | one column | `ruleset_id`, `version`, `table`, `column` |
| `S.T.ForeignKeyRule` | one whole relationship | `ruleset_id`, `version`, `fk_id` |
| `S.T.ConditionRule` | one column condition | `ruleset_id`, `version`, `table`, `column` |
| `S.T.RelationRule` | one comparison | `ruleset_id`, `version`, `table`, `relation_id` |
| `S.T.BundleRule` | one bundle field | `ruleset_id`, `version`, `bundle`, `field` |
| `S.T.FieldConditionRule` | one field condition, language 1.1.0 | `ruleset_id`, `version`, `bundle`, `field` |
| `S.T.Literal` | one typed literal used by a rule | as carried by the literal's owner row |
| `S.T.Edge` | one edge, one producer bundle | `edge_id` |
| `S.T.EdgeStep` | one pipeline step | `edge_id`, `pipeline`, `step` |
| `S.T.EdgeMap` | one copied column | `edge_id`, `pipeline`, `item` |
| `S.T.SectionRule` | one section | `ruleset_id`, `version`, `bundle` |
| `S.T.SectionWriter` | one permitted writer | `ruleset_id`, `version`, `bundle`, `writer_id` |

F-3: the ColumnRule type column is written `column_type`, because the exchange reserves the field name `type`.

F-1: BundleRule gains optional `scalar_list_item_type` and `scalar_enum_values` for LIST and ENUM scalar fields.

F-4: `Command` carries `component`, `request_bundle`, and `result_bundle`.

Typed literals inside rule tables use `S.T.Literal`: exactly one of `int`, `rat`, `text`, `bool` (revision 5).

`key_columns` is a non-empty list of identifiers. Its order is the key order. Column `position` is unique within the table. `is_key` is true exactly when the column is in `key_columns`. Key columns are required. Key columns are not LIST (S.K3). F-9: BOOL, LIST, and KEY key columns are refused.

Column types are the §G.1.2 types. **OFFSET is not a ColumnRule type.** The offset range is a relation, because it depends on another column (§G.4.4.2). Lists hold scalars only. The only structured column type is KEY, a list of KeyPart rows (§G.1.4).

F-9 also refuses the reserved names `KeyPart`, `SourceRef`, and `sources` as table or colliding names. F-12: every bundle has an optional `sources` field. F-2: S.K1 `name-collision` refuses a table name that clashes with a bundle name. The §G.5.1 table `P01.T.CountResult` is named `Count` in a rule set, because the bundle `CountResult` has that name.

### 5.3 Constraints and relations

The closed catalogue S.C has no parameters: `S.C.nonneg`, `S.C.nonzero`, `S.C.unit-interval`, `S.C.nonempty-list`, `S.C.strictly-increasing`, `S.C.unique-elements`. The checker accepts a numeric constraint on a numeric type and a list constraint on LIST. Mathematical invariants of an executable stay in that executable's category E.

A relation compares two columns of the same row. `op` is `lt` or `le`. F-6 governs S.K7: both columns have one of RAT, TIME, WIDTH, HEIGHT, and both have the same unit. The comparison is structural. Unit conversion is not performed. `P02.OP.INDEX` is the only absolute-time conversion, and it belongs to PROJECT-02.

The Lattice example is offset `lt` width, with offset ≥ 0 by `S.C.nonneg`. That is the explicit form of the §G.1.2 OFFSET range. E-S3: offset 2 with width 2 fails `relation`.

**Engineering decision ED-17, adopted in Assignment 13A from the independent review.** A relation runs only when both operands are present and valid. A cell rejected in steps 5 through 7 counts as present for step 8 and is not a valid operand. An absence allowed by the presence rules is not a `relation` failure. A missing required value keeps its own `missing-required` rejection and does not also become `relation`. The same split applies to a rejected controller and to an invalid foreign-key operand.

### 5.4 Conditions

A conditional column is present exactly when `when_column`'s value is in `when_values`, and absent otherwise. `when_column` is in the same table and is ENUM or BOOL. BOOL values are the text `true` and `false` (F-23). The dependency graph is acyclic (S.K5).

A conditional bundle field is present exactly when its controller's value is in `when_values` (CR-07). The controller is a scalar field of the same bundle, or the named column of a table field whose `max_rows` is 1. Its type is ENUM or BOOL. True means present, and a present empty table counts as present. False means absent, with no records. When present, `min_rows` and `max_rows` apply. A missing or ambiguous controller is `condition`. A controller that is itself conditional and correctly absent makes the dependent field absent. A rejected controller value is not judged again.

Field conditions are enforced on the complete request only, at SORT step 10, never on one contribution. Generated schemas allow conditional fields to be absent.

Combined conditions are one status value computed by the executable. The sorter then checks that status. No combined predicate is computed here.

### 5.5 Checker

S.OP.CHECK produces one CSV row per check. The rule-set SHA may be approved only when every check passes, together with the trusted digest of the canonical rule document and of the architecture reference (F-17).

| ID | What passes |
|---|---|
| S.K1 | Every rule-table primary key is unique. Tags and `rule_id` values are unique. F-9 widens this to orphans, name collisions, and formats |
| S.K2 | Types, list item types, units, and constraint identifiers are in the closed lists, and each constraint suits its type. Column type OFFSET fails this check |
| S.K3 | Key columns exist, are required, are not LIST, and agree with `is_key`. F-9 refuses BOOL, LIST, and KEY keys |
| S.K4 | Composite foreign keys: columns exist in order; `target_columns` equal the target's key columns in order; types and units are equal; presence and scope are valid |
| S.K5 | Column conditions: same-table ENUM or BOOL controller, typed members, presence `conditional`, acyclic graph |
| S.K6 | Each bundle field is a table or a scalar. Each table appears in at most one field of a bundle. Scalar types and units are valid. `min_rows` ≤ `max_rows` when both are present. Field-condition codes named in §G.4.4.2: `not-conditional-field`, `missing-field-condition`, `unknown-controller`, `controller-not-singleton`, `bad-controller-type`, `bad-controller-value`, `field-condition-cycle` |
| S.K7 | Both relation columns exist, with the same F-6 rational type and the same unit |
| S.K8 | One producer bundle per edge. Steps reference tables of that bundle and columns already in the pipeline tuples. Join columns match pairwise in type and unit. No table occurs twice in one pipeline. `ok_values` and `blocked_values` are disjoint. Each map's source is reached through an `expect` of a suitable cardinality: any cardinality for a table field, `exactly-one` or `zero-or-one` for a scalar. Map source and destination types and units are equal. F-8: the graph's nodes are (rule set, command), and the edge graph is acyclic. F-11: a map's cardinality is the pipeline's last `expect` |
| S.K9 | Every `architecture_id` exists in the trusted architecture reference, and its columns match the §G.5 dictionary as that reference records them |
| S.K10 | Every executable command in the reference has exactly one request bundle and one result bundle. Field-condition mismatch against `ArchFieldCondition` uses code `field-condition-mismatch` |
| S.K11 | Sections, as §G.4.4.12 states them, with the output writer kind resolved in §5.6 |

F-5: the checker compares the rules with a trusted ArchitectureReference document, the Arch* tables in the same bootstrap schema. Internal consistency is not a substitute for that comparison.

S.K8's sentence that every required consumer field has at least one contributor, across all edges and the fixture feeding a planned stage, is the rule-level coverage check. F-7 and F-18 bind the planned-stage level to PROJECT-10's StagePlan and leave that binding open. This design checks the rule-level statement. It does not invent the StagePlan object.

### 5.6 Output writer kind — A-1 resolved

**Engineering decision ED-16.** F-10 adopts the later S.K11 paragraph in §G.4.4.12, which names writer kind `invocation`. The SectionWriter ENUM in this design is `invocation`, `fixture`, `edge`. The token `job` is rejected by S.K11. It is not a second spelling of `invocation`. This is a V2 resolution of the two tokens. It is not a claim about historical source code.

The equalities shared by both passages stay in force. An output section has exactly one SectionWriter. Its kind is `invocation`. Its component equals the owner. Its command equals the section command. The owner is the executable of the rule set. Input writers are `fixture` or an edge whose `to_bundle` is this bundle.

WriterContext remains a different record. Its kind ENUM is `invocation`, `fixture`, `edge`, `assembled`, as §G.4.4.12 states it. An output check still requires kind `invocation`, the owner, the section command, the result bundle, the approved rule-set digest, and the invocation's `run_id`.

## 6. Tagged records

Destination identity is (`table`, `key`) for a row and (`table`, `key`, `column`) for a cell. The bundle field follows from BundleRule because each table appears in at most one field. Records carry no `bundle_field` column.

`S.T.TaggedDocument`, schema `machine-sorter.tagged` 1.0.0, carries `ruleset_id`, `ruleset_version`, `ruleset_sha256`, `bundle`, `records`, and `sources`.

`S.T.TaggedRecord` kinds are `cell`, `row`, `scalar`, and `empty-table`.

| Kind | Meaning |
|---|---|
| cell | One non-key value. The key is the record's `key`. A key column sent as a cell is `key-tagged` |
| row | The row exists. Required for a table whose columns are all key columns. Allowed for any table. A row is also created by any of its cells |
| scalar | One bundle scalar field. The tag is `<bundle>.<field>` |
| empty-table | A table field present with zero rows. Combined with rows of the same table, this is `cardinality` |
| no record | An absent optional field. An absent required field is `cardinality`, including when `min_rows` is 0. Zero rows of a required field are stated with an empty-table record |

An empty list is a value, not an empty table (E-S10). Nesting stops at bundle, field, row, cell. A cell value is a scalar, a list of scalars, or a KEY. Relationships are foreign keys.

A cell or scalar carries exactly one of `int`, `rat`, `text`, `bool`, `list`, matching the rule. F-12: list values are `Value` rows. L-1 through L-5: a repeated row record is `duplicate`; KEY cells use `key_value`; `record_id` is an ID; typed keys are compared. A `unit` is present exactly when the rule's unit is not `—`, and it equals that unit.

`source_refs` lists `ref_id` values of SourceRef rows to attach to the destination row. SourceRef is §G.1.4 as corrected in §G.4.4.3: primary key `ref_id`; the full tuple (`derived_table`, `derived_key`, `role`, `source_document_sha256`, `source_table`, `source_key`) is unique. `source_run` is present exactly when `origin` is `upstream`.

## 7. SORT

Rejections are collected. No partial bundle is produced (S.V6). A record that fails steps 3 or 4 forms no row, and its later checks are skipped. A cell rejected in steps 5, 6, or 7 still counts as present for the row checks in step 8 (no second cascade).

| Step | Condition | Rejection |
|---|---|---|
| 1 | The rule set's SHA equals the trusted approved digest and the document's `ruleset_sha256` | `ruleset-not-approved`, and stop |
| 2 | INFRA-01 strict decoding | The exchange's own errors, unchanged, on the exit-2 path. Sorter checks do not run |
| 3a | The caller's WriterContext, never a SourceRef, is a permitted writer of this section | `unauthorized-writer` for the whole document, and stop |
| 3 | The tag resolves to a rule of that kind. A key column tagged as a cell | `unknown-tag` or `key-tagged` |
| 4 | Key names, order, and value kinds equal the key columns | `bad-key` |
| 5 | Exactly one value of the right type. ENUM membership. S.C constraints | `wrong-type`, `bad-enum`, `constraint` |
| 6 | The unit equals the rule | `wrong-unit`. No conversion |
| 7 | Group by (`table`, key). The same cell or scalar twice | equal values `duplicate`; different values `conflict`. Never overwritten |
| 8 | Required columns present. Conditional presence. Relations | `missing-required`, `condition`, `relation` |
| 9 | Every whole foreign-key tuple matches one target row in scope. A partly present tuple | `missing-reference`, `bad-reference` |
| 10 | Present table fields lie in `[min_rows, max_rows]`. Required fields are present. An empty-table record together with rows is refused. Field conditions of §5.4 apply here | `cardinality`, `condition` |
| 11 | No rejections | Attach SourceRefs, encode the payload canonically through the generated registry, and record placements |

F-19 and F-20: producers and consumers are checked, with code `unauthorized-reader`. For an `upstream` foreign key, SORT checks that a SourceRef **claims** the target's table and typed key. Comparison with the actual source bytes is source verification, not this step.

**Engineering decision ED-6.** Placements are returned beside the payload. They are not fields of the bundle. Putting them inside the bundle would change the payload S.V2 compares. One placement records `record_id`, kind, and the table, key, column, or scalar field it produced.

S.V2: SORT(TAG(p)) equals normalize(p). normalize sorts every table's rows by S.V3 and leaves scalars, empty tables, absent optional fields, SourceRef rows, and list contents unchanged. Payloads that are already in that order compare byte for byte. Whole-document equality is not claimed, because the envelope is regenerated.

S.V3: key parts compare in key order. INT and NAT compare numerically. RAT compares numerically. TEXT, ID, and ENUM compare by Unicode code point. BOOL compares false before true. Row position is not meaning. Shuffling records yields the same payload.

**Engineering decision ED-7.** The same order is used wherever this component compares values in a list (`S.C.strictly-increasing`) or orders rows. POS compares as an integer. TIME, WIDTH, and HEIGHT compare as rationals. SHA, RUN, and VER compare by Unicode code point, as the other string types do. OFFSET has no column order here because it is not a column type. Equality for `duplicate`, `conflict`, and `S.C.unique-elements` is exact equality of the exchange values.

S.V4: cell records and non-key cells are a bijection; key values come from the row keys; every row arises from at least one cell or row record; scalars correspond to scalar fields; empty-table records correspond to empty fields.

S.V5: E-S6 reports exactly eight rejections. There is no general claim that every malformed input has a well-defined fault count. The skip rules of steps 4 and 8 define which later checks are omitted.

## 8. TAG, ROUTE, and ASSEMBLE

S.OP.TAG reads a bundle payload and emits records: one cell per present non-key cell; one row record for every row of an all-key table and for any row with no present non-key cell; one scalar per present scalar; one empty-table record per present field with zero rows.

An edge is an ordered pipeline over one producer's published result bundle (revision 6). It yields one contribution for one planned consumer stage. Several producers arrive as several edges. A join across documents is not an edge operation.

| Op | Effect | Failure |
|---|---|---|
| `start` | The tuple set is the rows of `table` | — |
| `join` | Keep pairs whose `on_right` values equal the tuple's `on_left` values | A later `expect` checks the count |
| `filter` | Keep tuples whose column value is in `values` | — |
| `expect` | Match the cardinality `exactly-one`, `zero-or-one`, `one-or-more`, or `zero-or-more` | `routing-error` |
| `status` | Inspect the status column of each current tuple | A `blocked_values` member yields `blocked`. A value in neither list yields `routing-error` |

`blocked` comes only from `status`. A missing row is not mathematical non-existence (E-S7b).

Mapping:

- Each EdgeMap applies to every tuple of the pipeline's final set.
- `same-key` copies the source key. `from-columns` builds the key from the named columns.
- `fixture-qualified` prepends the **producing** stage's fixture id, taken from the trusted source context of the contribution, and that qualifier agrees with the SourceRef chain back to that fixture document (X.V1). Otherwise `routing-error`.
- Two tuples mapping to the same destination cell yield `routing-error` (`map-collision`), even when the values are equal.
- Zero tuples under `zero-or-more` or `zero-or-one` contribute an explicit empty-table record.

I-01's evaluation order is the nine-step table in §G.4.4.4. Fit is joined to the phase-A row before the cardinality check. I-04 is three collection pipelines. On fixture M those pipelines route 2 Row, 12 Sound, and 6 Group rows.

Contribution-level validation, after one edge or for one fixture document: the source document (X.V1); the pipeline outcome; SORT checks 3 through 6 against the consumer rules; no duplicate cell within the contribution. Required fields, foreign keys, and cardinality wait, because another contribution may supply them.

**Engineering decision ED-18.** A failed edge contribution's checks 3 through 6, or a duplicate cell inside that contribution, has outcome `routing-error`. The original structured rejections are kept. `blocked` comes only from a status rule. `routed` requires the contribution's records to have passed those checks. A fixture that fails the same checks returns the structured rejections and is not given an edge outcome. No partial contribution is emitted. Inside one status step, an unknown status is judged before `blocked`, so a mix of the two is `routing-error` regardless of tuple order. Steps stay in pipeline order.

Request-level validation, S.OP.ASSEMBLE, when every required contribution of the planned stage is present:

1. Each WriterContext is authorized on its own for the target input section and stage. One authorized edge does not authorize another source. Failure is `unauthorized-writer` for that contribution.
2. The same cell from two contributions is `contribution-conflict`, always.
3. The SourceRefs of all contributions are kept, and the full SORT runs on the union.

The consumer is prepared and executed only after that request-level SORT succeeds.

**Engineering decision ED-8, completed in Assignment 13A.** Each present contribution is classified before the stage is allowed to wait. A present `blocked` or `routing-error` contribution is returned as that outcome. A missing required contributor does not hide it. When both of those outcomes are present, the result is `routing-error` and the blocked contribution's rows are kept. When every present contribution is `routed` and a required contributor is still absent, the result is waiting, and no request SORT runs. When the required contributors are present, the classes then run in order: `unauthorized-writer`, then `contribution-conflict` for a cell, a scalar, or an empty-table marker together with a row from another contribution, then SORT. A failure in an earlier class stops the later classes. No request document is produced when any class fails.

E-S7e: while a required contribution is missing, each present contribution may be valid at contribution level, and the request is not sorted. The stage waits. That wait is not a rejection.

## 9. Ownership

A section is a type: one executable, one job, and the role input or output. A section instance is one sealed immutable document filled by one invocation. "Job" means a §G.5 command, not a historical JOB number.

The full address of a value is (rule set, bundle, run or document, table, key, column). The tag carries `table.column` because the rest is fixed for the document.

WriterContext is an argument of SORT and STORE. It is not part of the tagged document. `kind` is `invocation`, `fixture`, `edge`, or `assembled`. `assembled` carries `contributors`, each a fixture or edge context already authorized. The output check is: kind `invocation`; component equals owner; command equals the section command; the bundle is that command's result bundle; `ruleset_sha256` is the approved rule set; the instance id will be the invocation's `run_id`. The input check is: a fixture context needs a fixture writer; an edge context needs that `edge_id` among the writers, with `to_bundle` equal to this bundle and the planned stage's command equal to the section command.

SourceRef rows record where values came from. They never grant permission to write.

Three guarantees stay distinct:

| Guarantee | What it is |
|---|---|
| Logical write protection | Only the permitted job or route creates a section's content. An existing path is refused |
| Alteration detection | SHA-256 in the hash-chained ledger, including after a restart. INFRA-02 HMAC seals are per process and are not the restart proof |
| Operating-system access protection | Out of scope |

## 10. Section store

Layout: `sections/<ruleset_id>/<bundle>/<instance_id>.json`, under one approved section root.

- Output `instance_id` is the invocation's `run_id`.
- Input `instance_id` is a fresh `in-` token of 128 random bits for every stored input. The fixture document SHA-256, the stage, the machine run, and the approved rule-set SHA-256 are ledger columns, not parts of the file name (revision 9).

**Engineering decision ED-9.** The 128 bits are 32 lowercase hexadecimal characters, the same encoding as `run_id`, so the file name is `in-` plus those characters. The bits come from the standard-library cryptographic generator. Ledger entry files are `ledger/<seq>.json` with `seq` in canonical decimal and no leading zeros. The lock path is `ledger/.lock`, as SS-1 states it.

The path check is the one §G.4.4.13 assigns to the INFRA-02 safe-path and no-links rules. Those rules are not written out in the README. They are the accepted path policy of this repository's runner.

**Engineering decision ED-10.** Section paths use that accepted policy: lexical segments, no backslash rewrite, segment containment inside the approved section root, ordinary single-link files, no symbolic link, junction, or reparse point, and filesystem identity or fail closed. A path that fails one of those rules is refused with the runner's existing finding kind for that fact (`unsafe-path`, `link-entry`, `hard-link`, `special-file`). This design adds no second name for the same fact. `os.link` remains the no-overwrite creation the README names. It is not replaced by `os.replace`.

After a successful `os.link`, the temporary name is removed before the read-back, which is the order in §G.4.4.13. The read-back then sees the final name. A hard link that still has another directory entry is `hard-link` under the accepted ordinary-file rule and is not read.

**Engineering decision ED-11.** `os.link` raising a file-exists error is `section-exists`. The existing bytes stay. Any other `os.link` failure, including a filesystem that cannot make links and a permission failure, is `store-unsupported`. The README gives that spelling for filesystems without links and gives no other spelling. The operation fails closed. The temporary file this call created is removed. No ledger entry is appended.

### 10.1 STORE

Output STORE, in this order:

1. WriterContext check from the expected Invocation. Failure is `unauthorized-writer`. Nothing is written.
2. TAG then SORT of the published output is a validation only. **Engineering decision ED-12.** The bytes compared are the canonical payload bytes of S.V2. The envelope is not required to match, because S.V2 says whole-document equality is not claimed. A payload difference is `normalization-mismatch`, and nothing is stored. The file that is stored, when the check passes, is the original verified output document, not a re-encoded document. This check is placed before the first section byte is written, because the sentence says nothing is stored. The ledger lock is acquired after this step and before the final name is created. §17.6 is that order.
3. If the final path exists, `section-exists`.
4. `publish` to a unique new temporary name in the section folder, with the expected invocation. The runner performs its seal, ledger membership, identity, completion flags, output digest, and twenty-three comparisons.
5. The temporary file's SHA-256 equals the sealed row's `output_sha256`.
6. `os.link(temporary, final)`, then remove the temporary.
7. Read the final file back and compare it with the bytes that were published.
8. Append the ledger entry.

**Engineering decision ED-13.** A publication that the runner does not accept is returned as that publication record. No sorter rejection spelling is added. The final name is not linked. No ledger entry is appended. A digest mismatch at step 5 or a read-back mismatch at step 7 likewise appends nothing. A final name that step 6 already created, without a committed entry, is the SS-3 state `section-unrecorded` on a later LOAD. It is not deleted automatically, and that instance id is not stored again.

Input STORE uses a fixture, edge, or assembled WriterContext, then the same temporary, link, read-back, and ledger steps on the canonical request document. There is no runner publication inside an input STORE. The bytes stored are the canonical request document produced by the successful request-level SORT.

An assembled entry stores `contributors_sha256`, the SHA-256 of the canonical list of contributor contexts, and `S.T.SectionContributor` rows beside the entry.

### 10.2 Ledger

`S.T.SectionRecord` is one file `ledger/<seq>.json`. `seq` is 1, 2, 3, … with no gaps. The instance identity (`ruleset_id`, `bundle`, `instance_id`) is unique. `previous_entry_sha256` is the SHA-256 of the previous entry's canonical bytes, and it is absent when `seq` is 1.

SS-1: an append creates `ledger/.lock` exclusively (`O_EXCL`) and removes it afterwards. An existing lock is `ledger-busy`. The lock is never broken automatically.

SS-2: the entry is written to a unique temporary file, fsynced, and read back, then committed by `os.link` onto `ledger/<seq>.json`. The sequence number is the next after the verified head. A partial temporary file is not a committed entry.

**Engineering decision ED-14.** The lock covers the append, which is the operation SS-1 names. The sequence number is chosen only while the lock is held, after the chain from entry 1 through the current head has been verified. A chain that does not verify has no next sequence. The refusal is `ledger-mismatch`, the spelling E-S21 uses for a broken chain. No entry is appended.

SS-4 states: `file-created` (the final link exists), then `ledger-recorded` (its committed entry exists), then `accepted` (recorded, read back, and verified; for an output, the publication check passed). Only an `accepted` section may be loaded for use.

### 10.3 LOAD

LOAD never writes.

1. The ledger chain is intact from entry 1 through the head. A broken chain is `ledger-mismatch` (E-S21). The section bytes are not decoded.
2. A ledger entry exists for the section. Otherwise `section-unrecorded`.
3. The file's SHA-256 and size equal the entry. Otherwise `section-modified`.
4. If the caller supplies a trusted head digest and it differs from the head, `ledger-mismatch`. The bytes are not decoded.

**Engineering decision ED-15.** If the caller supplies no trusted head and the chain through step 3 is intact, LOAD reports `chain-intact-unanchored`, states the truncation limit, and then decodes the bytes. SS-6 and the trust-model paragraph say that status is the ordinary-error result when no anchor is supplied. It is not a fourth section state. A supplied head that matches is the anchored success, with no unanchored status.

Without an anchor, a hash chain does not show that final entries were removed. Only the anchor shows that. An unanchored rewrite of both the files and the ledger is outside what the chain detects.

### 10.4 Interruption

SS-3 names the boundaries: before the temporary file; temporary written; final linked and temporary left; temporary removed and ledger not written; entry temporary written and not linked; entry linked and lock left.

| Restart observation | Result |
|---|---|
| Leftover temporary files | Untrusted. They may be listed. They are not committed entries and not accepted sections |
| Final file without a ledger entry | `section-unrecorded`. The instance is not stored again at that path |
| Lock still present | `ledger-busy` |

Existing accepted sections and committed ledger entries stay byte for byte as they were after every refusal (the ownership tests).

Concurrent STORE follows ED-23 in §18. A caller that finds the lock receives `ledger-busy` and creates no final file. `os.link` raising file-exists remains `section-exists`. That link error is not the outcome of the caller that found the lock.

## 11. Source verification

V-1, V-2, and V-3: source verification reports `problems` and `identity_only` separately. It is `complete` only when both are empty. An upstream SourceRef matches an approved edge map from that producer bundle. Fixture rows are checked against the fixture bytes after that fixture has passed the contribution-level SORT. The comparisons are X.V1 through X.V4: document digest, existence and uniqueness of the source row, copied-value equality, and KeyPart kinds.

N-1 through N-5: each routing, assembly, request-storage, ledger-metadata, and section-direction step re-derives from verified bytes. A substituted intermediate is not accepted in place of that derivation.

## 12. Generator

S.OP.GENERATE builds one exchange registry for a rule set that has passed S.OP.CHECK:

| Rule | Registry |
|---|---|
| Table | One object type. Columns are fields in `position` order, including key columns |
| Required column or field | Registry presence `required` |
| Optional or conditional column or field | Registry presence `optional`. SORT steps 7 through 10 enforce the condition and the cardinality. S.V8 excludes those from the schema |
| ENUM | `enumeration` of the rule's values |
| LIST of scalars | `list_of` of that scalar. Lists of lists and lists of objects are not generated |
| KEY | `list_of` the KeyPart object type |
| Bundle | One object type. A table field is `list_of` the row type. A scalar field is the scalar, the enumeration, or the list. `sources` is an optional list of SourceRef |
| Schema id and version | The rule set's schema id and schema version. The root is the bundle name |

S.V8: the generated schema accepts documents whose per-field structure and value kinds match the rules. Primary-key uniqueness, foreign keys, conditional presence, relations, cardinality, and routing invariants are not schema properties.

The meta rule set `machine-sorter.meta` is generated from the bootstrap schema (S-7). Every rule document used by the tests, including the meta rule set, round-trips through SORT. That round trip is S.V10, a cross-check, never the trusted path. This design states the obligation. It does not yet contain the meta document's bytes, because those bytes are an artifact of the hand-written bootstrap registry, and this assignment writes no registry code.

## 13. Failure precedence

The first matching class is the result. Later classes do not run. Inside a collecting class, every rejection of that class is kept, subject to the skip rules.

| Order | Operation | First class, then the next |
|---|---|---|
| 1 | SORT | Exchange decode error, unchanged. The digest is not read from undecoded bytes. Then `ruleset-not-approved` for the trusted identity. Then `unauthorized-writer` for the whole document. Then collected record rejections of steps 3 through 10, ordered by §17.4, with the skip rules. A success sorts rows and then encodes |
| 2 | ROUTE | Bind the producer, the edge, and the reader first. An unknown status in a status step is `routing-error` before `blocked`. `expect`, map collision, and a failed contribution check yield `routing-error` with the structured rows kept |
| 3 | ASSEMBLE | Classify every present contribution. A bad present contribution is not hidden by a missing one. Then ED-8 |
| 4 | STORE | Rederive from verified inputs. Authorize from the expected invocation, not from a substituted context. Acquire the ledger lock before creating the final name. Then publication to a staging path, link, read-back, ledger append, entry read-back, then release the lock |
| 5 | LOAD | A lock present is `ledger-busy` and nothing is decoded. Then a broken chain or a supplied head that differs is `ledger-mismatch`. Then a missing entry is `section-unrecorded`. Then a hash or size difference is `section-modified`. An intact match with no supplied head is `chain-intact-unanchored` |

A forged SourceRef does not move a document from class 3 of SORT into a success. A second run is a new instance id. It is not an overwrite of the first.

## 14. Engineering decisions

| ID | Decision |
|---|---|
| ED-1 | Directory `machine_sorter/design/`. Interface version `1`. Rule language 1.1.0 stays as specified |
| ED-2 | One design package. S-1 through S-7 remain the capability list |
| ED-3 | Nine library operations, adding READ and GENERATE to the §G.2 list |
| ED-4 | The library returns rejections and does not exit the process |
| ED-5 | STORE calls the accepted four-argument `publish` |
| ED-6 | Placements are returned beside the payload |
| ED-7 | Typed order extended to POS, TIME, WIDTH, HEIGHT, SHA, RUN, and VER by the same numeric or code-point rule |
| ED-8 | Present contributions are classified before a missing contributor can hide one. Later classes then stop at the first failure |
| ED-9 | Input instance ids use 32 lowercase hex digits. Ledger names use canonical decimal |
| ED-10 | Section paths use the accepted INFRA-02 path policy and its finding names |
| ED-11 | File-exists on `os.link` is `section-exists`. Every other link failure is `store-unsupported` |
| ED-12 | Normalization compares canonical payload bytes and stores the original document |
| ED-13 | A refused publication is the runner's publication record, with no new rejection spelling |
| ED-14 | The lock is held from before the final link through the committed-entry read-back. A broken chain has no next sequence and is `ledger-mismatch` |
| ED-15 | LOAD without a trusted head reports `chain-intact-unanchored` only for a matching accepted entry. A lock present is `ledger-busy` |
| ED-16 | SectionWriter output kind is `invocation`. The token `job` is rejected |
| ED-17 | A relation, a controller judgment, and a foreign-key comparison use only present valid operands |
| ED-18 | An edge contribution that fails checks 3 through 6 is `routing-error` and keeps the structured rows |
| ED-19 | An approved container is the canonical rule bytes, the canonical architecture bytes, both trusted digests, and a passing CHECK. Each use rederives the rules and the registry |
| ED-20 | Ledger entries are exchange documents, schema `machine-sorter.ledger` 1.0.0. Their digest is the SHA-256 of those canonical bytes |
| ED-21 | The architecture reference is a second bootstrap document. Its Arch* tables mirror the comparison columns in §17.2 and do not reconstruct H-1 through H-9 |
| ED-22 | Input STORE compares canonical payload bytes, then requires complete equality of offered document bytes with the derived canonical request. Output STORE stays ED-12 |
| ED-23 | Concurrent STORE: an existing lock is `ledger-busy`; under the lock an existing destination is `section-exists`; an absent destination continues. No overwrite, no automatic lock removal, no rollback |
| ED-24 | Ledger reads are one stable snapshot, or `ledger-mismatch`. Each entry is checked for schema, canonical bytes, sequence, previous digest, path, uniqueness, and an ordinary file. An unanchored tail is not claimed to be detected |

A-1 and A-2 are resolved by ED-16 and ED-18. ED-17 replaces the earlier guess.

## 15. Acceptance conditions this design owes

S.V1 through S.V10, E-S1 through E-S21, and SS-1 through SS-7 are the conditions. `EXPECTED_RESULTS.md` fixes them before the program. The implementation is reviewed against those rows. This requirements document does not record that run and does not accept the program.

## 16. Limits recorded from the source

- The sorter checks structure. Meaning stays with the executable that owns the operation.
- Lists hold scalars only.
- A column condition depends on one same-row column. A field condition depends on one controller value.
- Support is claimed for rule language 1.1.0.
- An unanchored ledger does not detect truncation of its final entries.
- INFRA-02 `publish` can replace a person-named destination. Section creation does not use that replacement.
- H-1 through H-9 are named in §G.4.4.14 and their column notes are not in the README. §17.2 does not reconstruct those notes.

## 17. Assignment 13A completions

The independent review accepted the architecture in principle and required the following repairs. They are engineering decisions or consistency repairs. They do not add mathematics, unit conversion, guessed values, or overwrites.

### 17.1 Trusted container

**Engineering decision ED-19.** An approved container is the pair of canonical rule-document bytes and canonical architecture-reference bytes, each equal to its trusted SHA-256, plus a passing S.OP.CHECK. F-17 requires both digests and the check.

Every later operation receives those bytes and the two trusted digests. It decodes them with the hand-written bootstrap registry, checks the digests, runs CHECK, and runs GENERATE. A caller-supplied registry, a caller-supplied "already checked" flag, or a substituted rule object is not an input. N-1 through N-5: routing, assembly, request storage, ledger metadata, and section direction are rederived from those verified bytes.

Plan-level coverage that F-7 and F-18 bind to PROJECT-10's StagePlan stays with PROJECT-10. This component checks the rule-level statement. It does not implement the coordinator.

### 17.2 Bootstrap and architecture-reference fields

The bootstrap schema id is `machine-sorter.rules`, version `1.1.0`. It is hand-written. It does not call CHECK, GENERATE, or SORT.

Rule tables and columns are those named in §5, plus:

| Table | Columns beyond the primary key |
|---|---|
| `Command` | `component` ID, `request_bundle` ID, `result_bundle` ID (F-4) |
| `BundleRule` | optional `scalar_list_item_type`, optional `scalar_enum_values` (F-1) |
| `ColumnRule` | the type column is `column_type` (F-3) |
| `Literal` | exactly one of `int`, `rat`, `text`, `bool` |

`S.T.Edge`, `S.T.EdgeStep`, `S.T.EdgeMap`, `S.T.SectionRule`, and `S.T.SectionWriter` keep the columns in §G.4.4.4 and §G.4.4.12, with the kind token of §5.6.

**Engineering decision ED-21.** The architecture reference is a second document in the same bootstrap schema. Its Arch* tables mirror the comparison columns of the rule tables. The README names `ArchFieldCondition` and does not list the other Arch column sets. This design uses these tables and no others:

| Arch table | Comparison columns |
|---|---|
| `ArchCommand` | `component`, `command`, `request_bundle`, `result_bundle` |
| `ArchTable` | `architecture_id`, `row_statement`, `key_columns`, `producers`, `consumers` |
| `ArchColumn` | `architecture_id`, `column`, `position`, `column_type`, `list_item_type`, `unit`, `presence`, `is_key`, `enum_values`, `constraints` |
| `ArchForeignKey` | `fk_id`, `table`, `columns`, `target_table`, `target_columns`, `presence`, `scope` |
| `ArchCondition` | `table`, `column`, `when_column`, `when_values` |
| `ArchRelation` | `table`, `relation_id`, `left`, `op`, `right` |
| `ArchBundle` | `bundle`, `field`, `field_kind`, `table`, scalar type columns, `presence`, `min_rows`, `max_rows` |
| `ArchFieldCondition` | `bundle`, `field`, `when_field`, `when_column`, `when_values` |
| `ArchSection` | `bundle`, `owner`, `operations`, `role`, `command` |
| `ArchSectionWriter` | `bundle`, `writer_id`, `kind`, `component`, `command`, `edge_id` |
| `ArchEdge` | `edge_id`, `from_ruleset`, `from_bundle`, `to_ruleset`, `to_bundle` |
| `ArchEdgeStep` | the EdgeStep columns |
| `ArchEdgeMap` | the EdgeMap columns |

S.K9 and S.K10 fail when a rule row has no equal Arch row, or an Arch row has no rule row, on those columns. `field-condition-mismatch` is the S.K10 code for `ArchFieldCondition`. H-1 through H-9 are not given extra columns by this table.

Public records, and the checks that accept them:

| Record | Required identity | Rejected shape |
|---|---|---|
| Rule document | bootstrap decode, both trusted digests, CHECK | exchange error, or `ruleset-not-approved` |
| Tagged document | `machine-sorter.tagged` 1.0.0 | exchange error before any sorter field is read |
| Tagged record | one kind, one tag, ID `record_id` | `unknown-tag`, `key-tagged`, `bad-key`, `wrong-type` |
| SourceRef | `ref_id` unique, full tuple unique, `source_run` present exactly for `upstream` | `duplicate` or `condition` |
| WriterContext | the output or input check in §9 | `unauthorized-writer` |
| Contribution | one outcome, records only when `routed` | `routing-error` or `blocked`, with the structured rows |
| Section file | ordinary single-link file after the temporary name is gone | runner path finding, `section-exists`, `section-modified` |
| Ledger entry | `machine-sorter.ledger` 1.0.0, chained digest | `ledger-mismatch`, `ledger-busy` |

### 17.3 SORT repairs

Strict decode of the tagged document is first. An exchange rejection is returned unchanged. Only a decoded document is allowed to supply `ruleset_sha256`, the rule-set id, or the version. Those are then compared with the trusted container. A mismatch is `ruleset-not-approved` and stops. The writer check is next. Record checks follow.

Step 8 treats key columns as supplied by the record's key. It does not ask for key cells.

Step 9: a required foreign key whose referencing columns are all absent is `missing-reference` only when `missing-required` has not already accounted for those columns. An optional foreign key with all referencing columns absent is not a rejection. A partial tuple of invalid or absent columns follows ED-17: an invalid operand is not compared; a partial present tuple of valid columns is `bad-reference`.

Step 10 distinguishes a scalar from a table. A required scalar with no scalar record is `cardinality`. A required table with neither rows nor an empty-table record is `cardinality`. Row counts apply to table fields. An optional scalar that is absent has no record.

A repeated `record_id` is `duplicate`. The second record is not admitted. A repeated empty-table record for one table is `duplicate`. An empty-table record together with a row of that table is `cardinality`. Both rejections are kept when both facts hold.

SourceRef rows that pass their shape checks are retained, including a valid row that no record cites. S.V2 leaves those rows unchanged. A `source_refs` entry that names a missing `ref_id` is `bad-reference`.

Conditions run in dependency order. The graph is acyclic because CHECK refused a cycle. A cell is present, valid, or rejected. A rejected controller is not judged again. An ambiguous controller is `condition`.

Step 11 sorts each table by the typed key order and then encodes the payload. Placements stay beside the payload.

### 17.4 Rejection order

Inside one precedence class, rejection rows are ordered by step number, then `record_id` by code point with an empty id last, then the check spelling, then the table, then the canonical key spelling, then the column. That order is the CSV order. E-S6 in the expected results is written in this order.

### 17.5 Route and assemble

ROUTE receives the producer document bytes, the edge id, the trusted source context, and the container bytes. Before the first pipeline step it rederives the rules, requires the edge, requires `from_bundle` to be the producer bundle, and requires the caller to be an approved reader of the destination. Failure is `unauthorized-reader`. Pipelines run in code-point order of `pipeline`. Steps run by `step` number.

Copied values are compared with the source bytes and the approved edge map. A comparison that cannot be performed because the source bytes were not supplied is `identity_only`. The contribution is `complete` only when `problems` and `identity_only` are both empty.

ASSEMBLE rederives each present contribution from its verified source bytes and context. A supplied record list that differs from that derivation is not used. The destination rule set, bundle, and stage are taken from the container and the trusted stage context.

### 17.6 STORE and the runner

Output STORE does not take a substituted WriterContext. It builds the context from the expected Invocation. The result's component, command, and `run_id` must equal that invocation. The offered bytes must be the bytes the result identifies as the output. A difference is `unauthorized-writer` when the identity differs, and it is the runner's publication refusal when identity matches but `publish` does not accept the bytes.

`publish(result, offered_bytes, staging_path, expected_invocation)` uses the accepted signature. `staging_path` is a new ordinary name inside the section folder. The section root is an approved runner root, so the staging path satisfies the runner's containment rule. The final section path is not the publish destination. `os.replace` is not used to create the final name.

Input STORE rederives the request by SORT or ASSEMBLE from the verified fixture or edge bytes. The stored bytes are that derived canonical request. When the caller also offers bytes, they must equal the derived bytes. A difference is `normalization-mismatch`, and nothing is stored.

The ledger lock is acquired after authorization and normalization and before the final name is created. A caller that finds the lock returns `ledger-busy` and creates no final file. Under the lock, an existing final name is `section-exists`. After `os.link` and removal of the temporary name, the final file is read back. The entry is then linked and read back before the lock is released. A linked entry that fails its read-back is not accepted. There is no rollback of a final name that already exists. A later LOAD of that name, once the lock is gone and no entry exists, is `section-unrecorded`.

Between `os.link` and removal of the temporary name, the link count is two. That interval is not an accepted file. Read-back requires link count one. A file that still has another name is the runner finding `hard-link` and is not appended.

LOAD, when `ledger/.lock` exists, returns `ledger-busy`, does not decode, and does not remove the lock. Restart acceptance is this re-verification. No separate acceptance bit is trusted after a restart. HMAC is not an input.

**Engineering decision ED-20.** A ledger entry is an exchange document, schema `machine-sorter.ledger`, version `1.0.0`, root `SectionRecord`. Optional columns are omitted when absent. `previous_entry_sha256` is the SHA-256 of the previous entry's canonical document bytes. `contributors_sha256` is the SHA-256 of the canonical contributor document, schema `machine-sorter.contributors` 1.0.0, root `ContributorList`, one required field `contributors` listing `Contributor` rows. The filename is `ledger/` plus the canonical decimal of `seq` plus `.json`. `ledger/01.json` is not seq 1.

An empty ledger has no head. Its chain has no links to break, so the chain check passes. STORE's next sequence is 1. LOAD of any instance finds no entry and returns `section-unrecorded`. A supplied trusted head against an empty ledger is `ledger-mismatch`.

Deleting the last entry leaves a contiguous prefix. Deleting a middle entry while a later entry remains is a gap and is `ledger-mismatch`. The expected-results fixture states both cases. The unanchored chain still cannot show that its final entries were removed when no anchor is supplied and the prefix is contiguous.

## 18. Assignment 14 storage and ledger amendment

ChatGPT's review of Assignment 13A substantially accepted the design, including the ambiguity resolutions, the permanent sorter, rule language 1.1.0, and the ledger truncation correction. This section is the remaining narrow amendment. It does not reopen ED-1 through ED-21 or any approved mathematics. S-01, S-02, and S-03 here are this amendment. They are not the stage names S-1, S-2, and S-3 in §G.4.4.11.

### 18.1 S-01 — Input document equality

**Engineering decision ED-22.** Input STORE keeps two comparisons, in this order.

1. The S.V2 payload comparison. The canonical payload bytes of an offered document are compared with the canonical payload bytes of the request derived by SORT or ASSEMBLE. A difference is `normalization-mismatch` with scope `payload`. Nothing is stored.
2. Complete document equality. When offered input document bytes are supplied, those bytes must equal the derived canonical request bytes, including the envelope and the provenance. A difference after the payloads match is `normalization-mismatch` with scope `document`. Nothing is stored.

When offered bytes are absent, the stored bytes are the derived canonical request. Output STORE is unchanged: ED-12 compares canonical payload bytes and stores the original verified output document. Identical mathematical payloads with different envelope or provenance information fail the second comparison.

This is the alignment of the input procedure with §17.6. §17.6 already required the offered input bytes to equal the derived bytes. The procedure that compared only payloads did not.

### 18.2 S-02 — Concurrent STORE outcomes

**Engineering decision ED-23.** The precedence is deterministic.

1. An existing ledger lock is `ledger-busy`. That caller creates no final file.
2. The lock has been acquired and the final destination exists: `section-exists`. The existing bytes stay.
3. The lock has been acquired and the destination is absent: verification continues.

`os.link` raising file-exists remains `section-exists` and is not an overwrite. There is no automatic removal of a stale lock and no rollback of a final section that already exists. A second STORE of a different new path, while the lock is held, is `ledger-busy` and creates no final file. After the accepted STORE releases the lock, a later STORE of the accepted path is `section-exists` and the accepted bytes stay.

The expected-result rows that said the other of two calls to one new path is `section-exists` while the link is still being decided are corrected to this precedence. §17.6 already acquired the lock before the final name. ED-23 is that rule, stated as the only concurrent outcome.

### 18.3 S-03 — Ledger verification

**Engineering decision ED-24.** While the lock is held, and on LOAD after observing that no lock exists, the ledger is read as one snapshot.

1. List the canonical entry names, read each file's bytes, and record each file's identity.
2. List and read again.
3. If the names, the bytes, or the identities differ, return `ledger-mismatch`. Do not append. Do not decode a section.

Each entry in the stable snapshot is verified.

- The file is an ordinary single-link file. Any other kind is the runner finding for that fact.
- The bytes decode as schema `machine-sorter.ledger` 1.0.0, root `SectionRecord`.
- The canonical bytes of that document equal the file bytes.
- The filename is `ledger/` plus the canonical decimal of `seq` plus `.json`.
- `previous_entry_sha256` is absent exactly when `seq` is 1. Otherwise it equals the SHA-256 of the previous entry's canonical bytes.
- The instance triple (`ruleset_id`, `bundle`, `instance_id`) is unique.
- `path` equals `sections/<ruleset_id>/<bundle>/<instance_id>.json`.

Sequence contiguity remains the §17.6 rule. This verification does not claim to detect truncation of an unanchored tail. A contiguous prefix with no trusted head still cannot show that its final entries were removed.

Interruption and restart stay the documented re-verification trust model. A lock left behind is `ledger-busy` until a person removes it. After that removal, a final file with no entry is `section-unrecorded`. No stored accepted bit is trusted. HMAC is not an input. No durability against power loss is claimed.

