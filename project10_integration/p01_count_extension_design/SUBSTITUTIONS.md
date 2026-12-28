# P01.count extension: every case-dependent substitution

**Status: approved by the Author on 2026-12-28, with binding clarifications BC-48A-1 and BC-48A-2, and frozen before implementation. Written by Claude. Not implemented.** This list answers D48-04. It was compared with a search of the accepted source for every use of an `n = 6` constant. That search found 39 pairs of procedure and constant, and all are here. No other coordinator file uses these constants.

## 1. The accounting

"Uses" counts the places in the accepted procedure.

| Accepted procedure | `n = 6` value | Uses | Becomes |
|---|---|---|---|
| `real_config._FIELDS` | `p01_n6_rule_bytes` | 1 | `rule_key` of each case |
| `real_config._FIELDS` | `p01_n6_architecture_bytes` | 1 | `architecture_key` of each case |
| `real_config.RealContainerView.__init__` | `RULES_SHA256` | 1 | `case.rules_sha256` |
| `real_config.RealContainerView.__init__` | `ARCHITECTURE_SHA256` | 1 | `case.architecture_sha256` |
| `real_config.RealContainerView.__init__` | `RULESET_ID` | 1 | `case.ruleset_id` |
| `real_config.p01_n6_container_view` | `RULES_SHA256` | 3 | `case.rules_sha256`, in `count_container_view` |
| `real_config.p01_n6_container_view` | `ARCHITECTURE_SHA256` | 3 | `case.architecture_sha256`, the same |
| `real_config.p01_n6_container_view` | `RULESET_ID` | 1 | `case.ruleset_id`, the same |
| `real_config.layout_problem` | `SECTION_ROOT_LIMIT` | 1 | `case.section_root_limit`, in `case_layout_problem` |
| `real_config.open_real_configuration` | `p01_n6_rule_bytes` | 1 | `case.rule_key` |
| `real_config.open_real_configuration` | `p01_n6_architecture_bytes` | 1 | `case.architecture_key` |
| `real_config.open_real_configuration` | `RULES_SHA256` | 1 | `case.rules_sha256` |
| `real_config.open_real_configuration` | `ARCHITECTURE_SHA256` | 1 | `case.architecture_sha256` |
| `real_config.open_real_configuration` | `REQUEST_SHA256` | 1 | `case.request_sha256` |
| `real_config.open_real_configuration` | `N` | 1 | `case.n` |
| `real_count.bind_real_stage_plan` | `REQUEST_SHA256` | 1 | `opened.case.request_sha256` |
| `real_count.route_real_count` | `REQUEST_SHA256` | 2 | `opened.case.request_sha256` |
| `real_count.route_real_count` | `N` | 1 | `opened.case.n` |
| `real_count.route_real_count` | `RULES_SHA256` | 1 | `opened.case.rules_sha256` |
| `real_count._expected` | `RULESET_ID` | 1 | `case.ruleset_id` |
| `real_count._expected` | `RULES_SHA256` | 1 | `case.rules_sha256` |
| `real_count._expected` | `REQUEST_SIZE` | 1 | `case.request_size` |
| `real_count._expected` | `RESULT_SIZE` | 1 | `case.result_size` |
| `real_count._expected` | `REQUEST_SHA256` | 2 | `case.request_sha256` |
| `real_count._expected` | `RESULT_SHA256` | 1 | `case.result_sha256` |
| `real_count.sealed_problem` | `REQUEST_SHA256` | 1 | `opened.case.request_sha256` |
| `real_count.output_problem` | `N` | 1 | `opened.case.n` |
| `real_count.output_problem` | `PARTITIONS` | 1 | `opened.case.partitions` |
| `real_count.output_problem` | `EQUAL_PARTITIONS` | 1 | `opened.case.equal_partitions` |
| `real_count.output_problem` | `RESULT_SIZE` | 1 | `opened.case.result_size` |
| `real_count.output_problem` | `RESULT_SHA256` | 1 | `opened.case.result_sha256` |
| `real_count._provenance_exact` | `REQUEST_SHA256` | 1 | `case.request_sha256` |
| `real_count.finish_bound_run` | `REQUEST_SHA256` | 1 | `opened.case.request_sha256` |
| `real_trust.entry_problem` | `RULESET_ID` | 2 | `case.ruleset_id`, in `case_entry_problem` |
| `real_trust.entry_problem` | `RULES_SHA256` | 1 | `case.rules_sha256`, the same |
| `real_trust.entry_problem` | `REQUEST_SIZE` | 1 | `case.request_size`, the same |
| `real_trust.entry_problem` | `RESULT_SIZE` | 1 | `case.result_size`, the same |
| `real_trust.entry_problem` | `REQUEST_SHA256` | 2 | `case.request_sha256`, the same |
| `real_trust.entry_problem` | `RESULT_SHA256` | 1 | `case.result_sha256`, the same |

## 2. How the case reaches each procedure

| Procedure | Case arrives as |
|---|---|
| `count_container_view`, `case_layout_problem`, `store_owner_problem` | required first argument |
| `admit_case_ledger`, `ledger_problem`, `case_entry_problem` | required first argument |
| `store_transaction`, `candidate_problem` | required first argument |
| `_provenance_exact` | required first argument |
| `_expected` | the verified run binding, required first argument |
| `bind_real_stage_plan`, `route_real_count`, `run_count_stage`, `invoke_real_count`, `sealed_problem`, `output_problem`, `finish_bound_run` | `opened.case` |
| `recover_count` | a name, looked up in the approved cases |

BC-48A-1 adds the run binding beside this. The binding is compared with `opened.case` at every stage of `PSEUDOCODE.md` section 6. `RunState` carries it as a read-only value.

## 3. Procedures with no case-dependent value

These stay as they are: `normalize_real_availability`, `real_availability`, `container_arguments`, `installed_problem`, `plan_problem`, `admit_real_request`, `observed_launch`, `_failed`, `_final_check`, `new_attempt`, `held_state`, `capture_store`, `exception_evidence`, `finding_rows`, and accepted `recover`. The executable, manifest, membership, folder, coordinator, inventory, plan, and work root pins are common to all cases.

## 4. Accepted distinctions that must stay

| Rule | Place in the pseudocode |
|---|---|
| A nested non-text value in `reserved_roots` is `malformed trusted configuration` | `closed_configuration` |
| A registry refusal is returned unchanged, for the request and for the result | `open_real_configuration` |
| `InputRejection` and `ConfigurationRefusal` are returned unchanged, before any ledger read | `run_bound` |
| A changed trusted request is `ConfigurationRefusal` in plan binding and `TrustRefusal` in routing; other routing defects are `routing-error` | `bind_real_stage_plan`, `route_real_count` |
| A STORE claim is recorded apart from the verified identity | `store_transaction` |
| All candidate checks come before the anchor can move | `store_transaction` |
| `allocated_run_id` is not `run_id`; a refused prepare has no `run_id` | `invoke_real_count` |
| `execute_attempted` is set just before the call; `launch_observed` stays `not-proven` after an exception | `invoke_real_count` |
| The first refusal reason and all its evidence stay | `finish_bound_run` |
| Without an established pair, none is invented and the ledger is not loaded | `_final_check` |
| A refused report leaves committed sections in place | `finish_bound_run` |
