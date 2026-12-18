# INFRA-03 universal sorter and section store — expected results

**Status: amended in Assignment 14 and frozen before the program.** These results are a second construction from the governing README and from `REQUIREMENTS.md`. The S-01, S-02, and S-03 rows below were fixed before the Assignment 14 program. They are not to be revised to match that program.

These rows were fixed before the Assignment 14 program. The implementation suite is an obligation of that program. This file does not record the run. A missing run is not a pass.

ChatGPT's Assignment 13 flowchart and consistency findings are preserved at the start of `FLOWCHART.md` and `CONSISTENCY.md`. The results below do not depend on editing those diagrams.

A test-only rule set copies the README columns named in that example (F-16). It does not copy historical Python. Where a cell is not stated in the README, this file does not invent it.

## 1. Typed order

S.V3, with the extension ED-7. These comparisons are the predicate. They do not need a bundle.

| Left | Right | Kind | Order |
|---|---|---|---|
| 2 | 10 | INT | 2 before 10 |
| 10 | 2 | INT | the same pair, 2 before 10 |
| 0 | 2 | NAT | 0 before 2 |
| 1/2 | 3/2 | RAT | 1/2 before 3/2 |
| 2/2 | 1 | RAT | equal |
| `a` | `b` | TEXT | `a` before `b` |
| `A` | `a` | TEXT | `A` before `a`, because code point 65 is before 97 |
| `row2` | `row10` | ID | `row10` before `row2`, because `1` is before `2` |
| false | true | BOOL | false before true |

A rule set that declares a BOOL, LIST, or KEY key column fails S.K3 under F-9. The BOOL row above is the comparison predicate. It is not a passing key column.

Two cell records for one INT key, submitted in the order key 10 then key 2, produce the same payload as key 2 then key 10. List contents are not sorted. The list `[10, 2]` stays `[10, 2]`.

## 2. Constraints and relations

| Value | Constraint | Result |
|---|---|---|
| 0 | `S.C.nonneg` | passes |
| -1 | `S.C.nonneg` | `constraint` |
| 0 | `S.C.nonzero` | `constraint` |
| 1 | `S.C.unit-interval` | passes |
| 2 | `S.C.unit-interval` | `constraint` |
| `[]` | `S.C.nonempty-list` | `constraint` |
| `[1, 1]` | `S.C.strictly-increasing` | `constraint` |
| `[1, 2]` | `S.C.strictly-increasing` | passes |
| `[1, 1]` | `S.C.unique-elements` | `constraint` |

Offset 0 and width 2, relation `lt`: the relation passes. Offset 2 and width 2, relation `lt`: `relation`, because 2 < 2 is false (E-S3). Offset -1 with `S.C.nonneg`: `constraint`, and the relation is not a second spelling of that fact when the value has already failed step 5. Step 8 still counts the cell as present.

**Engineering decision ED-17.** A relation runs only when both operands are present and valid. A relation whose one side is an allowed absence produces no `relation` row. A required absence is `missing-required` only. A cell rejected in steps 5 through 7 counts as present and is not a valid operand.

Column type OFFSET fails S.K2. The offset range is the relation plus `S.C.nonneg`, not a column type.

## 3. Acceptance examples

### E-S1

Rule set copying the FitRowsRequest columns used here: `Row.phase` key `row_id`; `Sound.start` and `Sound.end` key (`row_id`, `group_index`, `sound_index`); scalar `modes`.

Records: phase of `row2` is A; sounds `{row2, 0, 0}` start 0 end 3/2; `{row2, 0, 1}` start 3/2 end 2; unit `u`; `modes` = `[G, S]`.

Expected: a payload. The two sounds stay distinct. Canonical sound order is `{row2, 0, 0}` then `{row2, 0, 1}`, because the third key part compares 0 before 1 numerically. The modes list stays `[G, S]`.

### E-S2

`Chain.n` of `{c1}` is 6. `Chain.cuts` of `{c1}` is `[2, 4]`.

Expected: a payload. The sorter does not apply the PROJECT-01 range `1 .. n-1`. That check belongs to PROJECT-01. `[2, 4]` satisfies `S.C.strictly-increasing`.

### E-S3

Lattice width and offset for `{row2.G}` and `{row3.G}`, each with a SourceRef to the P02 run. Scalars `lattice_a` and `lattice_b`.

Expected: a payload for those two lattices.

A third lattice when the field's maximum is 2: `cardinality`. No payload.

Offset 2 with width 2 on a lattice row: `relation`. No payload.

### E-S4

Row records for an all-key Edge table, and PathStep state cells for a table that has a non-key column.

Expected: a payload. Each Edge row exists and has no cell records. That is not `cardinality`.

### E-S5

`P04.T.TerminalSpan`: `n1` is present when `status` is `valid` (§G.5.4). A row with `status` `off-grid` and an `n1` cell.

Expected: `condition`. No payload. The sorter does not decide the status. PROJECT-04 decides the status. The sorter checks the presence rule.

### E-S6

The README requires eight faults on eight different sounds and does not list the keys. This fixture names them. The test-only rule set copies `P02.T.Row` and `P02.T.Sound`. It does not add a required `modes` field, because this example does not use that field. Row's key is `row_id` and its required column is `phase` ENUM(A, B). Sound's key is (`row_id`, `group_index`, `sound_index`). `start` and `end` are required TIME values in unit `u`. `attribute` is optional. The relation is `start` `lt` `end`. Sound.`row_id` refers to Row.`row_id`, required, same bundle.

One companion row produces no rejection: record `row-a`, tag `Row.phase`, key `{row_id=row2}`, value `A`.

| `record_id` | Records | The one rejection |
|---|---|---|
| `sound-1` | cell tag `Sound.missing`, key `{row2, 0, 0}` | step 3 `unknown-tag`. No row is formed |
| `sound-2` | cell tag `Sound.sound_index`, key `{row2, 0, 1}`, value 1 | step 3 `key-tagged`. Later checks are skipped |
| `sound-3` | cell tag `Sound.start`, key names only `row_id`, value 0 TIME `u` | step 4 `bad-key`. Later checks are skipped |
| `sound-4`, `sound-4e` | `Sound.start` at `{row2, 0, 2}` is text `0` with unit `u`. `Sound.end` at that key is rational 1 with unit `u` | step 5 `wrong-type` on start. The rejected cell counts as present, so end does not add `missing-required`. The unit matches, so there is no `wrong-unit`. The relation does not run. The foreign key matches `row2` |
| `sound-5`, `sound-5e` | start at `{row2, 0, 3}` is rational 0 with unit `s`. End is rational 1 with unit `u` | step 6 `wrong-unit` on start only. The relation does not run |
| `sound-6`, `sound-6b`, `sound-6e` | two start cells at `{row2, 0, 4}`, rationals 0 and 1, both unit `u`. One end is rational 2 with unit `u` | step 7 one `conflict` on start, reported at `sound-6`. The values are not overwritten. The relation does not run |
| `sound-7`, `sound-7r` | start at `{row2, 0, 5}` is rational 0 with unit `u`. A row record of that key is present. No end cell | step 8 `missing-required` for `end`. The relation does not run |
| `sound-8`, `sound-8e` | start 0 and end 1, both TIME `u`, key `{row9, 0, 0}` | the relation 0 < 1 passes. No Row `row9`. Step 9 `missing-reference` |

§17.4 orders those eight rows as `unknown-tag`, `key-tagged`, `bad-key`, `wrong-type`, `wrong-unit`, `conflict`, `missing-required`, `missing-reference`. Expected: exactly those eight rejections, and no payload. S.V5 claims this example. It does not claim a fault count for every other input.

### E-S7a

I-01 on the published P02 `fit-rows` result of fixture M. Fixture M has row2 phase A and row3 phase B (§G.7.1). The result has four Fit rows: row2 G, row2 S, row3 G, row3 S.

The pipeline selects the phase-A row before it requires exactly one G Fit (§G.4.4.4). The G Fit of row2 is that one. Row3's G Fit is not in the tuple set.

Expected outcome: `routed`.

| Destination | Value |
|---|---|
| scalar `lattice_a` | the lattice id of row2.G |
| `Lattice.width` at the source key | 2 |
| `Lattice.offset` at the source key | 0 |

The width and offset are the §G.7.2 row for `row2.G`. The SourceRef role is `lattice_a`. Origin is `upstream`. The source is that P02 run, table Lattice, key row2.G. The document SHA is the published output's SHA-256.

This file does not copy the Stage B result rows (M1, cycle length, identities). Those rows are PROJECT-03's output. I-01 routes the request.

### E-S7b

The same edge over a P02 run whose modes were `[S]` only.

Expected: `routing-error` at I-01 step 5. No G Fit is a plan or data defect. It is not a mathematical non-existence row.

### E-S7c

The test edge in §G.4.4.9 over a `fit-set` result whose set `s0` has no points. Fit status is `unconstrained`.

Expected: `blocked` at the status step. The pipeline starts at Fit, so it reaches that step.

I-01's blocked branch does not occur on a `fit-rows` G Fit. The note in E-S7c says a G Fit from `fit-rows` is never unconstrained.

### E-S7d

I-04 on fixture M.

Expected: `routed`, with 2 Row rows, 12 Sound rows, and 6 Group rows. Twelve sounds are the §G.7.1 table. Two rows are row2 and row3. Six groups are the groups those sounds determine: row2 indexes 0 and 1, row3 indexes 0 through 3.

The same pipelines over a P02 result with no Group rows.

Expected: `routing-error`, cardinality `one-or-more` on the groups pipeline.

### E-S7e

P09 `correspond` contributions from I-20, I-13, and I-14.

| Situation | Result |
|---|---|
| I-14 absent, I-20 and I-13 present and valid at contribution level | waiting. No request SORT |
| I-14 absent, and I-13 is `routing-error` | `routing-error`. The missing contributor does not hide it. No request SORT |
| all three present and no shared cell | request SORT succeeds |
| I-13 and I-14 both supply a `Class` cell | `contribution-conflict`, even if the values are equal. No payload |
| one contribution has an empty-table record and another has a row of that table | `contribution-conflict`. No payload |

### E-S8

One scalar record, `CountRequest.n` = 6.

Expected: a payload whose scalar `n` is 6 and which has no table fields.

### E-S9

Group keys `(R2, 0)` and `(R3, 1)`. Sound foreign key `(row_id, group_index)` refers to `(R2, 1)`.

Expected: `missing-reference`. The parts R2 and 1 each appear in some target. The whole tuple does not. No payload.

The same Sound referring to `(R2, 0)` matches one target. That reference is not `missing-reference`.

An optional foreign key with every referencing column absent produces no reference rejection. A tuple with only `row_id` present is `bad-reference`.

### E-S10

`BoundarySet.mode` of `{s0}` is `given`. `BoundarySet.points` of `{s0}` is `[]`.

Expected: a payload. The empty list is a value. It is not an empty table and not `cardinality`. PROJECT-02 may later report `unconstrained`. The sorter does not.

### E-S11

An optional table field.

| Case | Records | Result |
|---|---|---|
| (a) | none for that field | field absent |
| (b) | one empty-table record | field present, zero rows |
| (c) | an empty-table record and a row | `cardinality`, no payload |

SORT(TAG(payload)) keeps (a) and (b) distinct (S.V2).

## 4. Ownership and the store

The caller in these cases is trusted. Existing accepted sections and committed ledger entries stay byte for byte unchanged after every refusal.

| ID | Act | Expected |
|---|---|---|
| E-S12 | A P02 `fit-rows` invocation stores FitRowsResult | state `accepted`. One new ledger entry. Writer columns are P02, `fit-rows`, and that run id. The file bytes are the verified output bytes |
| E-S13 | A P03 invocation context stores into `project02.io` / FitRowsResult | `unauthorized-writer`. No new file. No new entry |
| E-S14 | A P02 `fit-set` invocation stores into FitRowsResult | `unauthorized-writer`. The program matches. The command does not |
| E-S15 | A P03 context stores a document whose SourceRefs claim origin `fixture` and component P02 | `unauthorized-writer`. The SourceRefs do not grant the write |
| E-S16 | P02 FitRowsResult contains SourceRefs to fixture M and the context is that P02 run | stored. The SourceRefs are in the stored bytes. The writer is the invocation |
| E-S17 | Two P02 `fit-rows` runs | two instance ids, two paths, two entries. The first file's bytes stay as they were |
| E-S18 | STORE at an existing instance path | `section-exists`. The existing bytes stay |
| E-S19 | One byte of a stored section is changed, then LOAD | `section-modified`. The bytes are not decoded for use |
| E-S20 | LOAD of P02's section and ROUTE I-01 | after the route, P02's file, its ledger entry, and its SHA-256 are the same bytes as before the route |
| E-S21 | A new process, with a new HMAC key, LOADs with the trusted head digest | the section verifies by SHA-256, the chain, and the anchor. The HMAC key is not an input. A chain whose stored previous digest is wrong yields `ledger-mismatch`, and the section is not decoded |

Normalization of an output: TAG then SORT of a published output whose canonical payload differs from the offered payload yields `normalization-mismatch`. The final path is absent. No ledger entry is appended. The stored file, when storage proceeds, is the original verified document (ED-12).

Input STORE, when offered bytes are supplied, compares canonical payload bytes first (S.V2, ED-22). A payload difference is `normalization-mismatch` with scope `payload`. When the payloads match and the offered document bytes differ from the derived canonical request, including a difference of envelope or provenance, the result is `normalization-mismatch` with scope `document`. Nothing is stored. Identical mathematical payloads with different envelope or provenance information are that document-scope refusal. When offered bytes are absent, the stored bytes are the derived canonical request.

A publication the runner refuses is returned as that publication record. The final path is absent. No ledger entry is appended. No sorter check spelling is added for that refusal.

`os.link` onto an existing name yields `section-exists`. Any other `os.link` failure yields `store-unsupported` (ED-11).

## 5. Ledger and restart

| Situation | Expected |
|---|---|
| First entry | `seq` 1. `previous_entry_sha256` absent. Chain intact |
| Second entry | `seq` 2. `previous_entry_sha256` equals the SHA-256 of entry 1's canonical bytes |
| Lock already present | `ledger-busy`. The lock file is not removed by the refused call |
| Process stops after creating the lock | a later call receives `ledger-busy` |
| Final file linked, ledger not appended | LOAD returns `section-unrecorded`. A second STORE at that path returns `section-exists`. The file is not deleted |
| Entry temporary not linked | it is not a committed entry. It may be listed as untrusted |
| A caller finds `ledger/.lock`, including two STORE calls whose link has not been decided | `ledger-busy`. That caller creates no final file. ED-23 |
| LOAD with no trusted head, chain intact, file matches | `chain-intact-unanchored`, the truncation limit stated, and the decoded document |
| LOAD with a trusted head that matches | decoded document, without the unanchored status |
| LOAD with a trusted head that differs | `ledger-mismatch`. Not decoded |
| Entries 1, 2, and 3 exist. `ledger/3.json` is deleted. No trusted head is supplied. LOAD asks for a section that entry 1 or 2 still records | the surviving names are the contiguous prefix 1, 2. The result is `chain-intact-unanchored`, the truncation limit is stated, and the document is decoded |
| The same deletion. LOAD asks for the instance that entry 3 recorded | `section-unrecorded`. The prefix is intact. The status is not `chain-intact-unanchored` |
| The same deletion. The supplied trusted head is the SHA-256 of the deleted entry 3, and LOAD asks for a surviving section | `ledger-mismatch`. Not decoded |
| `ledger/2.json` is deleted while `ledger/3.json` remains | the sequences are not 1, 2, 3. `ledger-mismatch` before the instance is looked up |
| The ledger has no committed entry | the chain check passes. The next sequence is 1. LOAD of any instance is `section-unrecorded`. A supplied trusted head is `ledger-mismatch`. A missing section is not reported as `chain-intact-unanchored` |
| `ledger/.lock` is present | LOAD returns `ledger-busy`, does not decode, and does not remove the lock |
| The final file is linked and the lock is still held because the entry was not appended | a later call is `ledger-busy` until a person removes the lock. After that removal, LOAD is `section-unrecorded`. The file is not deleted |
| The lock is held and the final destination already exists, or `os.link` raises file-exists | `section-exists`. The existing bytes stay. This is not an overwrite. After the accepted STORE releases the lock, a later STORE of that path is the same result |
| A second STORE of a different new path while the lock is held | `ledger-busy`. That call creates no final file |
| The name `ledger/01.json` | not sequence 1. It is not a committed entry |
| Two ledger snapshots differ in names, bytes, or file identity | `ledger-mismatch`. Nothing is appended and no section is decoded |
| A committed file does not decode as `machine-sorter.ledger` 1.0.0, or its canonical bytes differ from the file, or the name is not the canonical decimal of `seq`, or `previous_entry_sha256` disagrees, or an instance triple repeats, or `path` is not `sections/<ruleset_id>/<bundle>/<instance_id>.json` | `ledger-mismatch` |
| A committed file is not an ordinary single-link file | the runner finding for that fact |
| Unanchored LOAD of a contiguous prefix | the truncation limit is stated. The missing tail is not claimed to have been detected |

Without an anchor, a contiguous prefix cannot show that its final entries were removed. That limit stays. It is not the middle-gap rule.

### 5.1 Canonical ledger document

**Engineering decision ED-20.** The digest below was produced by the accepted exchange `encode_document`, schema `machine-sorter.ledger` 1.0.0, root `SectionRecord`. Optional columns are absent from the object. The stated section bytes are `assignment-13a-section-bytes` (28 bytes). Their SHA-256 is `570335c61ac92c21fc724ab50ab2ca7b597efe96c37271892b034a09d35eef97`. The stated rule bytes are `assignment-13a-ruleset-bytes`. Their SHA-256 is `ba65931fa77cdcc8dafc0205ca1d70ce3bb9e9d5365ebf683e6f744da3e052e7`. These byte strings are the fixture's inputs. They are not a Count result and not an approved rule set.

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"bundle":"CountResult","command":"count","component":"P01","instance_id":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","path":"sections/project01.io/CountResult/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.json","ruleset_id":"project01.io","ruleset_sha256":"ba65931fa77cdcc8dafc0205ca1d70ce3bb9e9d5365ebf683e6f744da3e052e7","run_id":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","seq":1,"sha256":"570335c61ac92c21fc724ab50ab2ca7b597efe96c37271892b034a09d35eef97","size":28,"type":"SectionRecord","writer_kind":"invocation"},"schema":"machine-sorter.ledger","schema_version":"1.0.0"}
```

SHA-256 of those canonical bytes: `689c06d5ec2ba772a6502a2b60e90ba3cb5988fd17477b0c9264543bda62504f`. The byte length is 613. Sequence 1 omits `previous_entry_sha256`. A second entry's `previous_entry_sha256` equals this digest.

A contributor document uses schema `machine-sorter.contributors` 1.0.0, root `ContributorList`. One edge row, sequence 1, index 1, edge `I-01`, from-run thirty-two `b` characters, stage `stage-b`, encodes as:

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"contributors":[{"contributor_index":1,"edge_id":"I-01","from_run":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb","kind":"edge","seq":1,"to_stage":"stage-b","type":"Contributor"}],"type":"ContributorList"},"schema":"machine-sorter.contributors","schema_version":"1.0.0"}
```

SHA-256 of those canonical bytes: `34ad216f7952193f4c1a5732e6edcc7fb79d1ac92e598d17ead0ef62fb81af4d`. The byte length is 323. An assembled entry's `contributors_sha256` is the SHA-256 of that document's shape for its own rows. The invocation entry above omits the column.

Input instance ids of two stores are different, including when the fixture SHA, the stage, and the rule-set SHA are the same. Those three digests are columns of the entries.

## 6. Precedence fixtures

Each row is one document or one call. Only the first class is returned.

| Input | Expected class | What does not also appear |
|---|---|---|
| Bytes the exchange rejects | the exchange rejection, unchanged | no `unknown-tag` row |
| Approved digest differs, and a record has an unknown tag | `ruleset-not-approved` only | no `unknown-tag` row |
| WriterContext is P03, and a SourceRef names P02, and a tag is unknown | `unauthorized-writer` only | no `unknown-tag` row |
| One sound fails `bad-key`, another fails `wrong-unit` | both rejections | the first sound has no further row |
| ASSEMBLE with one unauthorized contribution and two claims on one cell | `unauthorized-writer` | no `contribution-conflict` (ED-8) |
| ASSEMBLE with every contribution authorized and two claims | `contribution-conflict` | no request payload |
| STORE whose publication is refused | the publication record | no final file and no ledger entry |
| LOAD of a broken chain whose section file was also edited | `ledger-mismatch` | not `section-modified` |
| One status step has an unknown value and a blocked value | `routing-error` | not `blocked`. Tuple order does not change this |
| An edge contribution fails `wrong-type` | `routing-error` and that structured row | no routed records and no `blocked` outcome |
| A fixture document fails `wrong-type` | the structured `wrong-type` row | no edge outcome |
| Output SectionWriter kind is `job` | S.K11 fails | kind `job` is not accepted as `invocation` |
| Output SectionWriter kind is `invocation`, with the owner and command equalities | S.K11 passes that check | |
| STORE while `ledger/.lock` exists | `ledger-busy` | no new final file |

## 7. Route structure

A collection field whose pipeline yields zero tuples under `zero-or-more` contributes an empty-table record. That contribution is `routed`, not an absent field.

A scalar map whose pipeline's last `expect` is `one-or-more` fails S.K8. The checker refuses the rule set. ROUTE is not asked to run it.

`fixture-qualified` uses the producing stage's fixture id. Two producers of one consumer stage, fixture M and fixture Twin, yield keys prefixed by M and by Twin. Both survive assembly with their own SourceRefs.

## 8. Generator and the meta rule set

S.V8 obligations for a later implementation:

- A document whose fields and value kinds match the rules is accepted by the generated schema.
- A document whose value kind disagrees is rejected by the exchange.
- A duplicate primary key, a broken foreign key, a wrong condition, a failed relation, and a bad cardinality are not schema results. SORT steps 7 through 10 report them.

S.V1: one sorter build sorts the acceptance examples of the P01, P02, and P07 test rule sets. Those rule sets are transcribed from the README columns of E-S2, E-S8, E-S1, E-S10, and E-S4. They are not historical files.

S.V9: removing any of SORT steps 3 through 10, any S.K check, or a ROUTE cardinality check changes one of the results in this file. The mutation run is an implementation obligation. It was not run.

S.V10: the meta rule set round-trips through SORT and is not the trusted reader. The meta document's bytes are not in this design. The check was not run.

S.V4, for E-S8: one scalar record, no cell, no row, no empty-table. For E-S10: one row, cells `mode` and `points`, and the points value is the empty list. For E-S11 (b): one empty-table record and no row.

## 9. Resolved in Assignment 13A

| ID | Resolution | What the result is |
|---|---|---|
| A-1 | ED-16. F-10 adopts the later S.K11 paragraph | Output SectionWriter kind is `invocation`. The token `job` fails S.K11 |
| A-2 | ED-18 | An edge contribution that fails checks 3 through 6, or that repeats a cell, is `routing-error` and keeps the structured rows. `blocked` comes only from a status rule. A fixture returns the structured rows and is not given an edge outcome |
| Relation | ED-17 | A relation runs only when both operands are present and valid |

WriterContext kind `invocation` for an output SORT or STORE remains the output check. E-S13, E-S14, and E-S15 assert that check.

## 10. What this document does not record

These rows were fixed before the Assignment 14 program. A later program does not revise them. The implementation suite, SS-1 through SS-7, S.V1, S.V9, and S.V10 are obligations of that program. This file does not record their execution. A missing run is not a pass.

- The 108 registered tests of PROJECT-01, the exchange, and the runner are a protected regression. They are not sorter acceptance.
- Whole-document byte equality of SORT(TAG(p)) with p is not an expected result (S.V2).
- The independent design predicates in the Assignment 13 review are not the sorter suite. Their expected stdout is three lines: the typed-order line, the tail-prefix and middle-gap line, and the hard-link primitive line. That primitive is not STORE.
