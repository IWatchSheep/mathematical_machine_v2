# P01.count extension: proposed tests

**Status: approved by the Author on 2026-12-28, with binding clarifications BC-48A-1 and BC-48A-2, and frozen before implementation. Written by Claude. The tests are written after the freeze.** Tests T1 to T9 and T11 to T14 use controlled stand-ins and never start `project01.exe`. "Each new case" means `n` = 1, 4, and 12. A passing test is not a proof.

## T1. Mathematics and fingerprints

| Id | Test | Expected |
|---|---|---|
| T1.1 | Enumerate ordered sums and cut sets for `n` = 1 to 12, without the core | The table in `MATHEMATICS.md`, one to one |
| T1.2 | Divisors by division and by prime powers | Equal for every `n` |
| T1.3 | Build the request and result bytes of the four cases | The fingerprints in `EXPECTED_RESULTS.md` |
| T1.4 | Compare every field of every case record with this design and the design data | Equal |
| T1.5 | Compare the container digests with the published PROJECT-01 inventory | Equal |
| T1.6 | Search the binding for an import of the core or a computed count | None |

## T2. Success, for each new case and both plans

| Id | Test | Expected |
|---|---|---|
| T2.1 | Bound run with the correct output | Completed; R02 `incomplete`, R03 `complete` |
| T2.2 | Report bytes against the pinned stand-in, with the live run identity put in | Equal |
| T2.3 | Evidence keys and values | The accepted keys; `count_request_sha256` of the case |
| T2.4 | Second run in the same store | Four entries; earlier bytes unchanged; new identities |
| T2.5 | Recovery with the case's own view | Stored bytes returned |

## T3. Case selection

| Id | Test | Expected |
|---|---|---|
| T3.1 | No container key; each single key alone | `incomplete trusted configuration` |
| T3.2 | Every two complete pairs; every pair with one foreign key; halves of two pairs | `unexpected trusted configuration field` |
| T3.3 | Each pair of keys holding each other case's bytes | `ruleset-not-approved` |
| T3.4 | Each case with each other case's request, all twelve combinations | `count request pin mismatch` |
| T3.5 | A caller-supplied digest, `n`, case name, or expected result | `unexpected trusted configuration field` |
| T3.6 | Wrong type for each container key | `malformed trusted configuration` |

After each refusal, no file is written and no process is requested.

## T4. Input boundaries

| Id | Test | Expected |
|---|---|---|
| T4.1 | `n` = 2, 3, 5, 7, 8, 13, 333, and 334, with each case | `count request pin mismatch` |
| T4.2 | `n` = 0, −1, text, fraction, Boolean, null, or absent | The same |
| T4.3 | Sources present, empty or not; changed spacing; duplicate key | The same |
| T4.4 | A section root of 108 and 109 characters for `n = 12`; 109 and 110 for the others | The first is admitted, the second is `unsafe path` |
| T4.5 | Longest generated path in input and output STORE for `n = 12` | At most 200 characters |

## T5. Wrong results, for each new case

| Id | Test | Expected |
|---|---|---|
| T5.1 | The genuine result of each other case | `invalid-output`, `publication not attempted` |
| T5.2 | Each count wrong by one; the two counts exchanged; another `n` in the row | `count row mismatch`. A count of 0 is `invalid-output` |
| T5.3 | No row; two rows | `count row mismatch` |
| T5.4 | Valid but not identical bytes, such as an added empty `sources` | `output witness mismatch` |
| T5.5 | Truncated, missing, or oversized output; wrong sealed digest | N04 to N07 of the accepted design |
| T5.6 | Every accepted failure N01 to N11, in both plans | The 38 pinned reports |

For `n = 1` both counts are 1, so exchanging them changes nothing. That sub-case is run for 4 and 12 only.

## T6. Ledger, anchor, and recovery

| Id | Test | Expected |
|---|---|---|
| T6.1 | Each case with a ledger of each other case placed in its own folder, all twelve combinations | `cross-mode or foreign ledger`; nothing written; no launch |
| T6.2 | One valid entry of another case added to a coherent chain and anchor | The same refusal |
| T6.3 | Entry with one field changed, for each field | `TrustRefusal` naming the field |
| T6.4 | Rolled-back, deleted, or malformed anchor; leftover file; changed section byte | The accepted refusals |
| T6.5 | Accepted `recover` with each other case's view and a requested section | `TrustRefusal` |
| T6.6 | Replaced by T13.1 | |
| T6.7 | Failure after the input STORE, then a new run | The old request entry is kept; the new run is appended |

## T7. Protected paths and launch limits

| Id | Test | Expected |
|---|---|---|
| T7.1 | The accepted layout tests with each new case | The same refusals |
| T7.2 | Another case's store listed in `reserved_roots` and used as section root or anchor | `unsafe path` |
| T7.3 | Changed executable, manifest, or member, before opening and before launch | Refusal, no launch |
| T7.4 | Process requests in one completed run | Exactly one |
| T7.5 | Process requests in every refusal before `execute` | None |

## T8. Unsupported operations and modes

| Id | Test | Expected |
|---|---|---|
| T8.1 | `integrated` for another P01 command or another project | `foreign integrated command` |
| T8.2 | Any `MachineRequest` other than R02 and R03 | `InputRejection` |
| T8.3 | Unbound real mode | The accepted T01 result |
| T8.4 | Fixture mode | Unchanged |

## T9. Regression

| Id | Test | Expected |
|---|---|---|
| T9.1 | The complete accepted suite, with no accepted test edited | 474 tests: Windows 460 passed, 14 skipped; Linux 469 passed, 5 skipped; 0 failed |
| T9.2 | An `n = 6` run before and after the change | Equal reports, evidence keys, reasons, and store bytes, except for live identities |
| T9.3 | Accepted source, designs, containers, and installed files | Byte-identical, except the coordinator files that an approved implementation names |

If an accepted test cannot pass unedited, the implementation stops and reports it.

## T11. Store ownership, D48-01

Every refusal here writes nothing and requests no process.

| Id | Test | Expected |
|---|---|---|
| T11.1 | Each new case in its own folder, new and then used | Completed |
| T11.2 | Each new case with the empty store of each other new case, `reserved_roots` empty | `unsafe path` |
| T11.3 | Each new case with an empty and a used `n = 6` store, `reserved_roots` empty | `unsafe path` |
| T11.4 | Own section root with the anchor of another case, of the same case in another base, or with another file name | `unsafe path` |
| T11.5 | A case folder inside another case folder, and inside a used `n = 6` store | `unsafe path` |
| T11.6 | A case folder inside an empty `n = 6` store: not listed, and then listed in `reserved_roots` | Admitted, the recorded limit; `unsafe path` when listed |
| T11.7 | Folder name in capital letters, with a suffix, or reached by a link or substituted drive | `unsafe path` |
| T11.8 | Another case's anchor with a sequence above 0, copied into an empty correct folder | `TrustRefusal`, no launch |
| T11.9 | `n = 6` with accepted free names, new and used | Same results as before |
| T11.10 | `n = 6` in the folder of each new case | `unsafe path` |

## T12. Recovery, D48-02

| Id | Test | Expected |
|---|---|---|
| T12.1 | **The counterexample:** a valid `n = 6` store, `n = 1` bytes, nothing requested, with accepted `recover` | An empty list. This fixes the accepted behavior |
| T12.2 | The same with `recover_count` for `n1` | Refused |
| T12.3 | All twelve wrong pairs of case and store with `recover_count`, with and without requested sections. Each foreign ledger is placed in the folder of the requested case | `cross-mode or foreign ledger` |
| T12.4 | Each case and its own store, with and without requested sections | Stored bytes; an empty list |
| T12.5 | Unknown name; swapped container bytes; an item with another `ruleset_id`; an item with a missing, extra, or non-text field; `needed` not a list | `ConfigurationRefusal` |
| T12.6 | No head, an old head, a changed entry, a leftover file | The accepted `TrustRefusal` reasons |
| T12.7 | Files before and after every recovery | Equal |
| T12.8 | A valid `n = 6` store with a free name, both functions | Equal bytes |

## T13. Case propagation, D48-03

| Id | Test | Expected |
|---|---|---|
| T13.1 | The signature of every general procedure in `SUBSTITUTIONS.md` section 2 | The case is required and has no default; a call without it raises `TypeError` before any effect |
| T13.2 | Records with one field changed, for every field and case; fields of two cases mixed; Boolean for `n = 1`; a plain tuple; `none` | `is_approved` is false; every general procedure that returns a decision refuses, and none calls STORE or `execute` |
| T13.3 | An equal copy of an approved record | Accepted. It has the same content |
| T13.4 | `opened.case` replaced by another approved case after opening | `count request pin mismatch`; no launch |
| T13.5 | `opened.case` replaced by a made-up record before routing, before the output check, and before the report | A refusal each time; no completed result |
| T13.6 | Legacy names replaced by a failing procedure while each new case runs | The run completes, so the bound path does not use them |
| T13.8 | For each case, replace `opened.case` by each other approved case, and by a made-up record: before plan binding, routing, input STORE, prepare, execute; after execute; before output STORE; after output STORE; during the final check; during report encoding | The refusals of `EXPECTED_RESULTS.md` section 4. No process before execute; no STORE of that side before that STORE; verified entries and launch evidence stay; no report |
| T13.9 | The same points with the view of another case | The view refusals |
| T13.10 | An equal copy of the approved record at every point | Completed. The report evidence names the original request |
| T13.11 | A fabricated case with an empty ledger in `ledger_problem`, `admit_case_ledger`, and `case_layout_problem`; `_provenance_exact`; `candidate_problem` | Refused, or false, before a field is used |
| T13.12 | A case fault together with a changed artifact, a broken anchor, or an earlier refusal | The earlier or accepted reason stays first |
| T13.7 | The four legacy entry points with accepted arguments | Accepted `n = 6` results |

## T14. Refusals and evidence, D48-04

| Id | Test | Expected |
|---|---|---|
| T14.1 | Trusted request bytes changed after opening: in plan binding, and in routing | `ConfigurationRefusal`; `TrustRefusal`, both `count request pin mismatch` |
| T14.2 | TAG refusal, SORT refusal, and changed SORT bytes | `routing-error`, `routing defect`; no STORE |
| T14.3 | A number inside `reserved_roots`; a refused registry for the request, and for the result | The accepted refusals |
| T14.4 | STORE claims that differ from the verified identity, for input and output | `TrustRefusal`; the claim is recorded; no verified identity |
| T14.5 | Raised, refused, and sealed prepare; raised `execute`; `start-failed` | The accepted `run_id`, `execute_attempted`, and `launch_observed` values |
| T14.6 | An early refusal followed by a failed final check | The first reason and all its evidence |
| T14.7 | No established pair | Pair absent; ledger not loaded |
| T14.8 | A refused report after two STOREs | `report admission failed`; both entries stay |
| T14.11 | `RESULT_BUNDLE` changed for a moment, for each case | `wrong container`, as in the accepted test |
| T14.9 | A search of the finished source for `n = 6` constants | Only in `approved_case`; every row of `SUBSTITUTIONS.md` replaced |
| T14.10 | The longest temporary path in input and output STORE for each case at its limit | 200 and 196 characters |

T14.1 to T14.8 are run for each new case.

## T10. Native verification, a later stage that needs its own authorization

| Launch | Case | Plan | Expected |
|---|---|---|---|
| 1, 2 | `n = 1` | R02, R03 | 1 and 1; the exact 416 bytes |
| 3, 4 | `n = 4` | R02, R03 | 8 and 3; the exact 416 bytes |
| 5, 6 | `n = 12` | R02, R03 | 2,048 and 6; the exact 420 bytes |

Before the first launch, an unbound control run must make no launch. Each case uses new, separate stores. The stores of the accepted `n = 6` runs are reserved. The installed files are verified before and after every launch. A failed launch is not repeated without a new authorization.
