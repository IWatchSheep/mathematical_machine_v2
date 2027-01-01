# P01.describe integration: expected results

**Status: Assignment 61A, corrected design, awaiting ChatGPT's independent review and the Author's design approval. Written by Claude, 2026-12-28.** The files are in [`data/`](data/). The derivation is in [`MATHEMATICS.md`](MATHEMATICS.md). Nothing here was produced by a native run.

## 1. Trusted identities, unchanged

| Item | Bytes | SHA-256 |
|---|---|---|
| Executable `project01.exe` | 2,451,416 | `97111f0350e86a87c14ba92860c073c260db49d7341be5b9c640cbec8330a9ee` |
| Manifest | 7,802 | `d54a4ec3c7194a44894a948c9fc1e88ac00073ba5d9f99c0b4e780d3f405fc14` |
| Artifact folder, 25 files | – | `6be4e7c3dd10a5d62a0a1c92c4208d79a0a9bdae301487a1f2c1b43b2f83ac82` |
| `p01.n4` rules | 13,929 | `2b7ee82c12ffc1289688604322a89a351a590a1f0d282ee4a17fd5838d4e88f4` |
| `p01.n4` architecture | 13,969 | `178e905e1bc63ca574950f48d5a4ad62d483d98ffc3a83969c227896b66e163b` |
| Planned inventory | – | `ae399fa8b2f519e935ffa15b94680ee02afa582311b0c4a6db19a851572bb133` |

## 2. The two cases

| File | Bytes | SHA-256 |
|---|---|---|
| `describe_n4_cut2.request.json` | 204 | `ff559ce8a147956712c21d3a9e711712eac970446f2a1fa918b76ec973bffaa5` |
| `describe_n4_cut2.result.json` | 700 | `ec14ee9bcf3081030839c23a3c079387a4822a08c94f250a35f8af5ca879089b` |
| `describe_comp_31.request.json` | 214 | `6396c17b16cb87884b75050d4068d15d2ed7cc8a49a2d149fb352b2392708840` |
| `describe_comp_31.result.json` | 688 | `a8a63a23a9194dbf0f9f6661c7032a7add055293975edfd68a816e8c33f35ac4` |

| Table | `describe_n4_cut2` | `describe_comp_31` |
|---|---|---|
| Chain | `c.4.2`, n 4, cuts [2] | `c.4.31`, n 4, cuts [3] |
| Block 0 | start 0, length 2 | start 0, length 3 |
| Block 1 | start 2, length 2 | start 3, length 1 |
| `block_count` | 2 | 2 |
| `composition` | [2, 2] | [3, 1] |
| `is_equal` | true | false |
| `block_length` | 2 | absent |

Both results name producer P01, artifact 1.0.0, interface 1.0.0, and one input, `input.json`, with the SHA-256 of the request.

## 3. Machine requests

| Scope | File | Bytes | SHA-256 | Plan |
|---|---|---|---|---|
| D02 | `D02.MachineRequest.json` | 3,364 | `844c53e4af9ad526fc812d93768a7930bdd819c54d2a74a5fb77d6b65e5cba8c` | The ten planned positions with all 14 requirements, and `P01.describe` |
| D03 | `D03.subset.MachineRequest.json` | 371 | `291c618ec8713d2bb2cfe1392cc7bb655f1cf919e8f6c051ed020dd09ac16d72` | `P01.describe` only |

Accepted code admits both plans against the unchanged inventory. A `MachineRequest` does not say which case runs. The trusted describe request says it.

## 4. Reports

The run identity in these stand-ins is 32 times the letter `a`. A test puts the live identity in.

| File | Bytes | SHA-256 | Status |
|---|---|---|---|
| `D02.MachineReport.standin.json` | 2,693 | `64c0875c1c24227b8cb66341310426b8325f4a7664346b9d8a6ad5b5f8ed71ab` | `incomplete`: 1 completed, 10 not run |
| `D03.subset.MachineReport.standin.json` | 1,625 | `4f71a71094a41176a90f20966c2317c79b6564685bdfcae9c82b2eebdd2e8e8b` | `complete`: 1 completed, for this subset only |

Both cases give the same report, apart from the run identity. In D02, `P01.count` is `not-run` with reason `not-integrated`. This word speaks about **this run only**: the count is not integrated in this run's configuration. It says nothing against the accepted and published `P01.count`. The Author retained it on 2026-12-28. The other nine say `unavailable`.

`NEGATIVE_REPORTS.txt`, 5,942 bytes, SHA-256 `6395ce59ab8cdd654286a4d48126ee497e4f9d72832de5d3c4215a2a47eb2b94`, lists the digest and size of 42 failure reports, 21 for each scope. They are the accepted failures N01 to N11 with the stage `P01.describe`. N09 has three reasons here.

## 5. Evidence of a run

The accepted 15 keys, with one change: `describe_request_sha256` stands in place of `count_request_sha256`. Its value comes from the binding. `plan_scope` is `D02` or `D03`. `availability` is `bound`, the accepted general state for both operations. The selection word `bound-describe` does not appear. The attempt has `stage_id` `P01.describe` and `fixture_id` `real`. The evidence of a count run is unchanged.

## 6. Ledger entries

| Field | Input | Output |
|---|---|---|
| `bundle` | `DescribeRequest` | `DescribeResult` |
| `component`, `command` | P01, `describe` | P01, `describe` |
| `writer_kind` | `fixture` | `invocation` |
| `stage` | `P01.describe` | absent |
| `fixture_sha256` | the request digest | absent |
| `run_id` | absent | equal to `instance_id` |
| `size`, `sha256` | of the request | of the result |

The exact field names follow from the role. Both roles have `bundle`, `command`, `component`, `instance_id`, `path`, `ruleset_id`, `ruleset_sha256`, `seq`, `sha256`, `size`, and `writer_kind`. The input role adds `fixture_sha256` and `stage`, the output role adds `run_id`, and every entry after the first adds `previous_entry_sha256`. No entry has `contributors`.

First different field when an entry stands under a foreign case:

| Entry of | Under | Field |
|---|---|---|
| a count | another count | `ruleset_id`, as today |
| a count | a describe case | `bundle` |
| a describe case | a count | `bundle` |
| a describe case | the other describe case | `size` |

## 7. Selection and configuration refusals

No file is written and no process is requested. `CR` is `ConfigurationRefusal`, `IR` is `InputRejection`, `TR` is `TrustRefusal`.

| Situation | Answer |
|---|---|
| `count` and `describe` both integrated; any other command integrated | CR `foreign integrated command` |
| `describe` integrated without the `real` qualifier | CR `legacy availability cannot bind` |
| Availability says one operation, configuration the other | CR `operation selection mismatch` (new) |
| `describe_case` or `describe_request_bytes` absent, or half of the container pair | CR `incomplete trusted configuration` |
| Any count key, any other container pair, or a supplied digest in a describe configuration | CR `unexpected trusted configuration field` |
| Wrong exact type | CR `malformed trusted configuration` |
| Unknown case name, or a count case name | CR `unknown describe case` (new) |
| The other case's request; any other cuts or parts; changed spacing; sources | CR `describe request pin mismatch` (new) |
| Other rule or architecture bytes | CR `ruleset-not-approved` |
| R02, R03, or any other bytes as the machine request | IR `bound request identity not approved` |
| D02 or D03 in a count run | IR `bound request identity not approved` |
| Named folder of another case; `section` or anchor not in the folder of the case; anchor in another base; reserved root; section root of 107 or more characters | CR `unsafe path` |
| Another ordinary base with the right folder and anchor | Admitted |
| Changed program, manifest, or installed file | CR `artifact not approved` |

## 8. Data changed during a run

These are faults of a program and not of a configuration. The accepted eleven points and their numbers are those of `tests/count_helpers.py`.

### 8.1 What has happened at each point

| Point of the change | Process requests | Verified entries | Answer |
|---|---|---|---|
| before plan binding | 0 | 0 | CR. No file, no process, no evidence |
| before routing; before input STORE | 0 | 0 | TR |
| before prepare; after prepare; before execute | 0 | 1 | TR |
| after execute; before output STORE | 1 | 1 | TR |
| after output STORE; during the final check; during report encoding | 1 | 2 | TR, and `replaced_result` says `completed` |

The refusal comes at the next binding check. A requested process stays counted. Nothing is repaired, removed, or repeated. Each TR has `bound_run` with the attempt (`P01.describe`, `real`), the held pair, and the final check. No refusal has an evidence key of a request digest.

### 8.2 Describe run: what was changed, at any of the eleven points

| Changed object in `opened` | CR before plan binding | TR afterwards | Field |
|---|---|---|---|
| Case: the other describe case, or count n = 4 | `describe request pin mismatch` | the same | `case` |
| Case: made-up, equal but inexact, or absent | `wrong container` | `describe case not approved` | `case` |
| Request bytes: other, changeable copy, or absent | `describe request pin mismatch` | the same | none |
| View: bytes, recorded digest, name, or index | `wrong container` | `describe case not approved` | `view` |
| Call record: for `count` with or without its digest, or absent | `wrong container` | `describe case not approved` | `call` |
| Call digest only: other or absent | `wrong container` | `describe case not approved` | `digest` |
| An equal copy of the case, or an equal new call record | none | none; the run completes | – |

### 8.3 Describe run: sealed records

TR `sealed identity mismatch`. The field is the first difference in the accepted order: `component`, `command`, `artifact_version`, `interface_version`, `schema`, `schema_version`, `artifact_path`, `manifest_path`, `executable_path`, `manifest_sha256`, `run_id`, `call_manifest_sha256`, `input_sha256`, `timeout_ms`, `work_directory`.

| Fault | Field | Process requests | Entries | Attempt |
|---|---|---|---|---|
| `prepare` sealed an invocation for `count` | `command` | 0 | 1 | `prepare` sealed, `allocated_run_id` present, `run_id` absent, launch `no` |
| The call was for `count` from the opening on | `command` | 0 | 1 | the same |
| `prepare` sealed another time limit | `timeout_ms` | 0 | 1 | the same |
| The execution record names `count` | `command` | 1 | 1 | launch `yes`, output STORE not called |
| The execution record names another component and `count` | `component` | 1 | 1 | the same |
| Only its call digest differs | `call_manifest_sha256` | 1 | 1 | the same |
| Only its input digest differs | `input_sha256` | 1 | 1 | the same |
| After `prepare`, `opened.call` alone is exchanged | not this reason; section 8.2, field `call` | 0 or 1 | 1 or 2 | The runner starts what it sealed. The program never gets `count` |

### 8.4 Direct questions

| Question | Answer |
|---|---|
| Binding of another type, without a case, with a text as case, or with a made-up case of either kind | Before admission CR `wrong container`; afterwards TR `count case not approved`, field `binding` |
| Good binding with another request digest | `describe request pin mismatch`, no evidence |
| Good binding with another rule digest or container name | `describe case not approved`, field `view` |
| Good binding whose own call or call digest is changed or absent | `describe case not approved`, field `binding` |
| Routing with other, changeable, or absent request bytes | TR `describe request pin mismatch`, no evidence |
| Plan binding with the same | CR `describe request pin mismatch` |
| Routing with a made-up case | TR `count case not approved`, field `case` |
| Plan binding with a made-up case | CR `wrong container` |

### 8.5 Ledger and anchor

| Situation | Answer |
|---|---|
| An entry of a count, of the other describe case, or of fixture mode | TR `cross-mode or foreign ledger` with entry and field |
| A copied, old, absent, or malformed anchor | The accepted TR reasons |
| Any native failure | Stage `failed` with the accepted execution word and `publication not attempted`, or the accepted TR |

## 9. Wrong outputs

Each is stage `failed`, nothing is published, and the input section stays. All rows were observed with the **model** of this design, for each case to which they apply. The model is not an implementation. "Asked directly" is the answer of the proposed `output_problem` without the runner.

| Output | Reason in a whole run | Asked directly |
|---|---|---|
| The other describe result; no provenance | `publication not attempted`, execution `invalid-output`, from the runner | `output provenance mismatch` |
| The count result for `n = 4`; one byte absent; empty; a Boolean in place of 2 | the same | `output decode failure` |
| No file | `publication not attempted`, execution `missing-output` | `output unreadable` |
| Only another `chain_id` or `n`; only cuts [1], none, or [1, 3] | `describe chain mismatch` | the same |
| Only another start or length; the second block absent; the two blocks in the other order | `describe block mismatch` | the same |
| Only `block_count` 3; only the composition [1, 3]; only equality exchanged; only `block_length` absent, added, or 4 | `describe properties mismatch` | the same |
| Cuts **and** composition both of [1, 3]; the complete correct answer for cuts [1] | `describe chain mismatch` | the same |
| Block and composition both wrong | `describe block mismatch` | the same |
| An added empty `sources` | `output witness mismatch` | the same |
| Spaces, or a final line | `publication not attempted`, execution `invalid-output`, from the runner | `output witness mismatch` |

An output with several defects gets the first reason in the order: readable, digest, decode, provenance, chain, block, properties, bytes.

A table that reaches the comparison absent, as a list, too short, or with a row that is not a dict gives the reason of its own table. An accepted decoding prevents this in a whole run.

## 10. Recovery

| Situation, with an empty request list if not said otherwise | Answer |
|---|---|
| Own used store, four sections requested | Their exact stored bytes, in the requested order |
| Own used store | Empty list, after the whole ledger was proved |
| Own empty store, or an empty store renamed to the own folder | TR `trusted head absent`. The two cannot be told apart |
| The named store of another case, empty or used | TR `unsafe-path` |
| A used foreign store under the own name | TR `cross-mode or foreign ledger` |
| Empty or absent head | TR `trusted head absent` |
| Another sequence or head | TR `stale truncated or unanchored store` |
| `recover_describe` with a count case name or an unknown name | CR `unknown describe case` |
| `recover_count` with a describe case name | CR `wrong container`, as today |
| Another bundle or container requested | CR `wrong container` |
| Another shape of the request list | CR `malformed trusted configuration` |
| Rule or architecture bytes of another case; not bytes | CR `ruleset-not-approved`; CR `rule document rejected` |

The order is: name, container, request list, path, owner, head, snapshot, whole ledger, sections.
