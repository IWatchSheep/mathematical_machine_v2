# Native P01.describe for two n = 4 witnesses: implementation map

**Present state.** The Author accepted Assignment 62 on 2026-12-28 and the four native runs of Assignment 63 on 2026-12-29. Both cases ran again in Assignment 72: [`../docs/PROJECT_10_WITH_PROJECT_01.md`](../docs/PROJECT_10_WITH_PROJECT_01.md).

**Later changes, Assignments 63 to 67.** The native runs were made in Assignment 63. Observation O61A-1 is closed: every operation now compares its call record. `trusted_call` and `BOUND_DESCRIBE` no longer exist. The runner gets a new record from `private_call`, and `commands_by_decision` holds the decision words. See [`p01_call_protection_design/`](p01_call_protection_design/) and [`p01_operations_design/`](p01_operations_design/). The text below is that of Assignment 62.

**Status: Assignment 62, offline implementation, awaiting independent review and the Author's acceptance.** Written by Claude, 2026-12-28. The design is [`p01_describe_design/`](p01_describe_design/), frozen before this code. No native describe run was made, and none is authorized. `P01.count` remains the only accepted native operation. PROJECT-10 is not complete. A passing test is not a proof.

The two cases are `describe_n4_cut2` (cut set {2} of 4) and `describe_comp_31` (composition (3, 1) of 4). The coordinator does not calculate them. It compares the program's answer with approved constants.

## Files

| File | Change |
|---|---|
| `real_pins.py` | The operation record, the two describe records, their approval rule. Every accepted constant stays |
| `real_config.py` | Availability decision, second closed key set, container view, store ownership |
| `real_describe.py` | New. Comparison of describe tables with constants |
| `real_trust.py` | Call record in the run binding, and ledger rules by role |
| `real_count.py` | The bound path takes the operation from the case |
| `real_recover.py` | Recovery of a describe store |
| `coordinator.py` | One condition: the describe decision also goes to the bound path |
| `tests/describe_helpers.py`, `tests/test_assignment_62.py`, `tests/test_assignment_62_trust.py` | New. No accepted test file changed |

`recover.py`, `verify.py`, `report.py`, `registry.py`, the planned inventory, the containers, and every other package are unchanged.

## Procedures

Every procedure of [`PSEUDOCODE.md`](p01_describe_design/PSEUDOCODE.md) has the same name in the code. Test classes with a case name at the end exist once for each case, `Cut2` and `Comp31`. The table gives the name without it.

| Design procedure | Code | Tests |
|---|---|---|
| `approved_describe_case`, `exact_same`, `same_case`, `is_approved` | `real_pins` | `Mathematics`, `Records`, `ChangedCase` |
| `count_operation`, `operation_of` | `real_pins` | `Records`, `SuccessfulRuns` |
| `normalize_real_availability`, `real_availability` | `real_config` | `Selection` |
| `run_machine` | `coordinator` | `SuccessfulRuns`, `Selection` |
| `closed_configuration`, `closed_describe_configuration`, `open_real_configuration` | `real_config` | `Selection` |
| `count_container_view` | `real_config` | `Selection`, `Recovery`, `AfterTheLastCheck` |
| `store_owner_problem` | `real_config` | `Stores`, `Recovery` |
| `row_differs`, `rows_differ`, `describe_request_problem`, `describe_result_problem` | `real_describe` | `Comparison`, `WrongResults` |
| `bind_run`, `binding_problem` | `real_trust` | `ChangedCase`, `ChangedRequest`, `ChangedView`, `ChangedCall`, `EqualCopies`, `DirectQuestions` |
| `entry_role`, `case_entry_problem`, `ledger_problem` | `real_trust` | `Ledger`, `Stores` |
| `request_differs` | `real_count` | `DirectQuestions`, `ChangedRequest` |
| `trusted_call` | `real_count` | `ChangedCall`, `AfterTheLastCheck` |
| `run_bound` | `real_count` | `SuccessfulRuns`, `Selection`, `DirectQuestions` |
| `plan_problem`, `admit_real_request` | `real_count` | `Selection` |
| `bind_real_stage_plan`, `route_real_count` | `real_count` | `DirectQuestions`, `PinnedFailures` |
| `_expected`, `run_count_stage` | `real_count` | `SuccessfulRuns`, `AfterTheLastCheck` |
| `sealed_problem` | `real_count` | `SealedRecords` |
| `output_problem` | `real_count` | `WrongResults`, `PinnedFailures` |
| `invoke_real_count` | `real_count` | `SuccessfulRuns`, `NativeFailure`, `PinnedFailures`, `SealedRecords` |
| `_final_check`, `finish_bound_run` | `real_count` | `ChangedCall`, `AfterTheLastCheck` |
| `recover_describe` | `real_recover` | `Recovery` |

## Data and helpers that are not procedures of the pseudocode

| Name | Code | Why it exists | Tests |
|---|---|---|---|
| `Operation`, `DescribeCase`, `DESCRIBE_CASE_NAMES`, `DESCRIBE_PLAN_SCOPES`, `_DESCRIBE_CASES` | `real_pins` | Records and tables of the design | `Mathematics`, `Records` |
| `BOUND_DESCRIBE`, `_DESCRIBE_FIELDS` | `real_config` | The decision word and the closed key set of the design | `Selection` |
| `RunBinding` with `call` and `call_digest` | `real_trust` | ED-61A-2 | `ChangedCall`, `DirectQuestions` |
| `_ROLE_KEYS`, in place of `_KEYS` | `real_trust` | The exact key table by role, ED-61A-3. The bundle names come from the case | `Ledger` |
| `_recover_case` | `real_recover` | The one helper that the pseudocode does not name. It holds the accepted steps of `recover_count` in their accepted order, so that `recover_describe` uses the same steps, as the design's traceability says. It adds no check and removes none | `Recovery`, and the accepted `Recovery` of Assignment 49 |
| `_needed_problem`, changed | `real_recover` | Takes the two bundle names from the operation of the case | `Recovery` |

## Tests by group

| Group | Classes |
|---|---|
| T1 | `Mathematics`, `Records` |
| T2 | `SuccessfulRuns` |
| T3, T11 | `Selection` |
| T4 | `WrongResults`, `Comparison`, `PinnedFailures` |
| T5 | `PinnedFailures`, `NativeFailure`, `CompiledStandIn` |
| T6 | `Stores` |
| T7 | `Ledger` |
| T8 | `ChangedCase`, `ChangedRequest`, `ChangedView`, `ChangedCall`, `EqualCopies`, `AfterTheLastCheck`, `SealedRecords`, `DirectQuestions` |
| T9 | `Recovery` |
| T10, T12 | The accepted test files, and the review records of Assignment 62 |
| T13 | Not done. It needs its own authorization |

## Changed count behavior

Only the three approved amendments change an answer of a count run. AM-61-1: describe alone as `integrated` is no longer a foreign command. AM-61-2 and AM-61-3: the two describe folder names are refused for every count store, also for `n = 6`.

Observation O61A-1 is open and not repaired: a count run does not compare its call record with the bound one. A describe run does.

## Using it

One bound run describes one case. The configuration names it in `describe_case`, with `describe_request_bytes`, `p01_n4_rule_bytes`, and `p01_n4_architecture_bytes`. The availability table has `("P01", "describe", "real")` as `integrated`. The section root is `<base>/p01-describe-n4-cut2/section` or `<base>/p01-describe-comp-31/section`, of at most 106 characters, and the anchor is `anchor.json` beside `section`. The machine request is D02 or D03.
