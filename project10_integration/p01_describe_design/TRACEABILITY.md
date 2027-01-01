# P01.describe integration: traceability

**Status: Assignment 61A, corrected design, awaiting ChatGPT's independent review and the Author's design approval. Written by Claude, 2026-12-28.** Passages are quoted in [`GOVERNING_PASSAGES.md`](GOVERNING_PASSAGES.md). E-B, E-E, E-F, and G.5.10 are quoted in [`../p01_binding_design/GOVERNING_PASSAGES.md`](../p01_binding_design/GOVERNING_PASSAGES.md).

## 1. Requirements

| Requirement | Source | Procedure | Tests |
|---|---|---|---|
| E61.1 two cases | G.5.1 `describe`; ED-61-1 | `approved_describe_case` | T1.4, T3.5, T3.7 |
| E61.2 operation twice | Assignment 61 §3; ED-61-5, ED-61-7 | `normalize_real_availability`, `run_bound` | T3.1, T3.2, T11 |
| E61.3 case by name | ED-61-6 | `closed_describe_configuration` | T3.3 to T3.6 |
| E61.4 fixed fingerprints | E-E items 1 to 3 | `DescribeCase`, `open_real_configuration` | T1.3, T1.4, T3.3, T3.8 |
| E61.5 new machine requests | Assignment 61 §3; ED-61-8 | `admit_real_request` | T3.9 |
| E61.6 inventory unchanged | Assignment 61 §3; ED-61-9 | none | T10.5 |
| E61.7 exact result | OP.DESCRIBE; P01.V1 to V4; 05 Bijection 2.1 | `output_problem`, `describe_result_problem`, `rows_differ`, `row_differs`, `exact_same` | T1, T4 |
| E61.8 unequal is an answer | Section C, edge cases; F.2.3; ChainProperties | `describe_result_problem` | T2.5, T4.1 |
| E61.9 separate stores | G.4.4.12; ED-61-10; AM-61-2, AM-61-3 | `store_owner_problem` | T6 |
| E61.10 own ledger | G.4.4.12 output and input check; ED-61A-3 | `entry_role`, `case_entry_problem`, `ledger_problem` | T6.6, T6.8, T7 |
| E61.11 one binding | BC-48A-1; D49-01; D49A-01; D61-01 | `binding_problem`, `approved_view`, `request_differs` | T8.1 to T8.3, T8.9 to T8.11 |
| E61.12 sealed command | G.4.4.12 output check; ED-61-13; ED-61A-2 | `sealed_problem`, `bind_run`, `trusted_call`, `invoke_real_count`, `_final_check` | T8.4 to T8.8 |
| E61.13 recovery | D48-02; ED-61-14 | `recover_describe` | T9 |
| E61.14 one launch | E-B item 1 | `invoke_real_count` | T2.1, T5.3 |
| E61.15 completion | G.5.10 | `finish_bound_run`, accepted report | T2.3, T2.4 |
| E61.16 failure handling | E-B item 4; ED-61A-1; R49-1 to R49-3 | `binding_problem`, `run_bound`, `bind_real_stage_plan`, `finish_bound_run` | T4.7, T5, T6.8, T8.9, T8.10 |
| E61.17 no mathematics | G.5.10 item G | `real_describe.py` | T1.7 |
| E61.18 counts unchanged | Assignment 61 §5 | `count_operation`, `operation_of` | T2.9, T10.2 to T10.4 |
| E61.19 regression | Assignment 61 §5 | none | T10.1, T12 |
| E61.20 own evidence | E-F item 1; ED-61-16 | none | T13 |

## 2. Proposed production changes, all in `project10_integration/`

| File | Change | Affected interfaces |
|---|---|---|
| `real_pins.py` | Add `Operation`, `DescribeCase`, two records, `DESCRIBE_CASE_NAMES`, `DESCRIBE_PLAN_SCOPES`, `approved_describe_case`, `count_operation`, `operation_of`, `exact_same`. Change `same_case`, `is_approved` | Two internal predicates also accept describe records |
| `real_config.py` | Change `normalize_real_availability`, `real_availability`, `closed_configuration`, `count_container_view`, `store_owner_problem`, `open_real_configuration`. Add `closed_describe_configuration` | A third decision, `bound-describe`; a second closed key set |
| `real_describe.py` | New: `row_differs`, `rows_differ`, `describe_request_problem`, `describe_result_problem` | Internal only |
| `real_trust.py` | `RunBinding` gets `call` and `call_digest`, and `bind_run` fills them. `_KEYS` is replaced by `_ROLE_KEYS`, and `entry_role` is new. Change `binding_problem`, `case_entry_problem`, `ledger_problem`. Unchanged: `case_refusal`, `binding_refusal`, `admit_case_ledger`, `candidate_problem`, `store_transaction` | Two new fields of an internal record |
| `real_count.py` | Add `request_differs`, `trusted_call`. Change `plan_problem`, `admit_real_request`, `bind_real_stage_plan`, `route_real_count`, `_expected`, `sealed_problem`, `output_problem`, `invoke_real_count`, `run_count_stage`, `_final_check`, `finish_bound_run`, `run_bound` | One new evidence key, in describe runs only. An optional second argument of `plan_problem` |
| `real_recover.py` | Add `recover_describe`. `recover_count` shares its steps | One new internal entry point |
| `coordinator.py` | One condition in `run_machine`: `bound-describe` also goes to `run_bound` | None. Signatures unchanged |
| `tests/` | New files only | No accepted test file is edited |

At present these files read the count command, stage, and bundles in 29 places, plus one use of the plan scopes. The probe record of Assignment 61 lists them by file. Two of them build the table `_KEYS` when the file is loaded, and they go away with it. Each other one becomes a value of `operation_of(case)`, read at the moment of use. The literal count reasons in `binding_problem`, `run_bound`, `bind_real_stage_plan`, `route_real_count`, and `open_real_configuration` become values of the operation too. The one in `case_refusal` stays.

## 3. What must stay unchanged

| Item | Why |
|---|---|
| PROJECT-01, INFRA-01, INFRA-02, INFRA-03, and the installed program | Accepted. Nothing in them is needed |
| Planned inventory, coordinator container, report format, limitations L1 to L6 | Frozen. `P01.describe` is already listed there |
| R02, R03, `PLAN_SCOPES`, `CASE_NAMES`, `CountCase`, all count constants | Accepted identities. Accepted tests check them |
| One-argument `open_real_configuration`; three-argument `output_problem`; the names `route_real_count`, `store`, `tag`, `sort`, `admit_real_ledger`, `_final_check`, and `encode_report` in `real_count` | Accepted tests replace them |
| Constants read at the moment of use | Accepted tests change them for a moment |
| Order of checks, refusal words, evidence fields, and `launch_observed` rules | ED-48-10, BC-48A-2 |
| `recover.py`, `report.py`, `verify.py`, `registry.py`, and fixture mode | Not needed for this integration |
| Frozen designs, native evidence, accepted stores, and backups | Historical evidence |
| I-20 pending, §F.8 later, PROJECT-10 not complete | Later gates |
