# Native P01.count for n = 1, 4, and 12: implementation map

**Status: Assignment 49, corrected by Assignment 49A, offline implementation, awaiting independent review and the Author's acceptance.** Written by Claude, 2026-12-28. The design is [`p01_count_extension_design/`](p01_count_extension_design/), frozen before this code. The approved amendment and corrections are in [`P01_COUNT_EXTENSION_49A.md`](P01_COUNT_EXTENSION_49A.md). No native run was made for these inputs. Only native `P01.count` for `n = 6` is accepted. PROJECT-10 is not complete. A passing test is not a proof.

## Files

| File | Change |
|---|---|
| `real_pins.py` | The four case records and their approval rule. Every accepted constant stays |
| `real_config.py` | Case selection, container view, store ownership, path limits |
| `real_trust.py` | The run binding, and an explicit case in every ledger and STORE check |
| `real_count.py` | The bound path uses the selected case and checks the binding |
| `real_recover.py` | New. Recovery that proves the case first |
| `tests/count_helpers.py`, `tests/test_assignment_49.py`, `tests/test_assignment_49a.py` | New. No accepted test file changed |

`coordinator.py`, `recover.py`, the other coordinator files, and every other package are unchanged.

## Procedures

| Design procedure | Code | Tests |
|---|---|---|
| `approved_case`, `is_approved` | `real_pins`: the same names, and `same_case` | `Mathematics`, `CaseRecords` |
| `closed_configuration`, `open_real_configuration`, `count_container_view` | `real_config`: the same names | `Selection`, `RefusalsAndEvidence` |
| `store_owner_problem`, `case_layout_problem` | `real_config`: the same names | `StoreOwnership`, `Selection` |
| `case_refusal`, `bind_run`, `binding_problem`, `binding_refusal` | `real_trust`: the same names | `CaseRecords`, `CaseChangesN1`, `CaseChangesN4`, `CaseChangesN6`, `CaseChangesN12` |
| `admit_case_ledger`, `ledger_problem`, `case_entry_problem` | `real_trust`: the same names | `LedgerAndAnchor`, `CaseRecords` |
| `store_transaction`, `candidate_problem` | `real_trust`: the same names | `RefusalsAndEvidence`, `CaseRecords` |
| `run_bound`, `bind_real_stage_plan`, `admit_real_request`, `run_count_stage`, `route_real_count` | `real_count`: the same names | `SuccessfulRuns`, `Unsupported`, `RefusalsAndEvidence` |
| `invoke_real_count`, `sealed_problem`, `output_problem`, `_provenance_exact`, `_expected` | `real_count`: the same names | `WrongResults`, `PinnedFailuresN1`, `PinnedFailuresN4`, `PinnedFailuresN12` |
| `_final_check`, `finish_bound_run` | `real_count`: the same names | `CaseChangesN4`, `RefusalsAndEvidence` |
| `recover_count` | `real_recover`: the same name | `Recovery` |

## Legacy names for n = 6

`real_config.p01_n6_container_view`, `real_config.layout_problem`, `real_trust.admit_real_ledger`, and `real_trust.entry_problem` keep their accepted arguments and mean `n = 6`. The bound path calls none of them. Inside `real_count`, the name `admit_real_ledger` is the general procedure, because accepted tests replace it there.

## Using it

One bound run counts one case. The configuration holds one pair of container documents, such as `p01_n4_rule_bytes` and `p01_n4_architecture_bytes`, and the matching request. The section root is `<base>/p01-n4/section`, and the anchor is `<base>/p01-n4/anchor.json`. The duties of the operator are in [`REQUIREMENTS.md`](p01_count_extension_design/REQUIREMENTS.md) section 5.

## Corrections of Assignment 49A

| Item | Code | Tests |
|---|---|---|
| D49-01, the actual bytes and index of the view | `real_config.approved_view`, used by `real_trust.binding_problem` and by both STORE calls in `real_count` | `ChangedBindingN1`, `ChangedBindingN4`, `ChangedBindingN6`, `ChangedBindingN12`, `PrivateCopy` |
| D49A-01, the exact type of the request bytes | `real_trust.binding_problem` | The same `ChangedBinding` classes |
| T14.10, amended from 196 to 187 | No code change | `Selection.test_section_root_limits`, for each case at its limit |
