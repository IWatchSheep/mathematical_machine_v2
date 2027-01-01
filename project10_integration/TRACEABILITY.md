# PROJECT-10 traceability

**Status: accepted fixture-verified coordinator trace, published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`.** Each flowchart node maps to an implemented function and a test. Fixture completion is not real integration and is not §F.8.

| Chart | Node | Function | Test |
|---|---|---|---|
| C1 | Read trusted configuration and artifact pins | `open_configuration` | `test_t01_real_mode_no_launch`, `test_t27_broken_inventory_is_configuration_refusal` |
| C1 | Trusted configuration valid? | `open_configuration`, `generated_registry` | `test_registry_handoff_uses_registry_for`, `test_changed_inventory_and_forged_edges` |
| C1 | Strict exchange admission | `admit_request`, `decode_exact` | `test_empty_request_is_input_rejection`, `test_t28_missing_o_fixture_rejected_before_launch` |
| C1 | Bind planned stage to approved command | `bind_stage_plan` | `test_t11_binding_refusals` |
| C1 | Topological schedule | `schedule_order` | `test_t22_two_fixtures`, `test_t23_deterministic_repeat` |
| C2 | Own unavailability before prerequisites | `_availability` | `test_t01_real_mode_no_launch`, `test_t02_supported_subset` |
| C2 | Defect wins over absence | `apply_producer_defects` | `test_t07_defect_wins_over_absence`, `test_t06_optional_upstream_failure` |
| C2 | Required mathematical absence | `route_contributions` | `test_t04_required_block`, `test_t24_restricted_n4_shape` |
| C2 | Optional blocked absence | `route_contributions` | `test_t05_optional_absence_with_seed`, `test_t26_optional_absence_with_seed` |
| C3 | ROUTE approved edge | `route_contributions` | `test_t03_required_route`, `test_t20_fixture_provenance` |
| C3 | Incomplete routed outcome | `route_contributions` | `test_t09_incomplete_routed_outcome` |
| C3 | False mathematical block | `route_contributions` | `test_t10_false_mathematical_block` |
| C3 | Mixed block and mismatch | `route_contributions` | `test_t08_mixed_block_and_mismatch` |
| C3 | ASSEMBLE conflict | `assemble` direct case | `test_t12_assemble_conflict` |
| C3 | Store input and verify | `build_input`, `inspect_store_outcome` | `test_t16_substituted_destination_request`, `test_input_orphan_during_run_is_trust_refusal` |
| C4 | Unsealed prepare | `invoke_stage` | `test_t13_unsealed_prepare` |
| C4 | Artifact refusal after seal | `invoke_stage` | `test_t14_artifact_tamper_after_prepare` |
| C4 | Publication refused after ok | `invoke_stage` | `test_t15_publication_refused_after_ok`, `test_ordinary_rejection_with_intact_prior_state` |
| C4 | Output STORE and last-stage check | `invoke_stage`, `verify_append_and_readback` | `test_t17_head_advance`, `test_output_orphan_including_last_stage_is_trust_refusal` |
| C4 | Exclusive-root trust | `admit_section_paths`, `load_trusted_snapshot` | `test_stale_lock_is_trust_refusal`, `test_unexpected_sibling_is_trust_refusal`, `test_modified_committed_file_is_trust_refusal`, `test_missing_committed_file_is_trust_refusal` |
| C4 | Anchor persistence | `persist_anchor` | `test_failed_anchor_write_is_trust_refusal`, `test_anchor_persist_round_trip` |
| C5 | Aggregate report | `encode_report` | `test_t01_real_mode_no_launch`, `test_t28_six_stage_fixture_run` |
| C5 | Restart | `recover`, `load_trusted_snapshot` | `test_t18_restart_mismatch`, `test_t01_does_not_adopt_unanchored_head` |
| C5 | Restricted N-11 payload | `machine_status` | `test_t25_restricted_n11_shape`, `test_t26b_payload_incomplete_separate` |
| Clarification 1 | Registry handoff | `generated_registry` | `test_registry_handoff_uses_registry_for` |
| Clarification 2 | Orphan after append failure | `enumerate_root` | `test_orphan_section_after_append_failure_is_trust_refusal` |
| 17A-1 | Fixture-scoped `to_run` | `invoke_stage` | `test_p17_01_fixture_scoped_to_run` |
| 17A-1 | Duplicate contributor before launch | `bind_stage_plan` | `test_p17_02_duplicate_fixture_contributor_rejected_before_launch`, `test_t28_distinct_fixture_bundles_still_accepted` |
| 17A-1 | Substituted call metadata | `bind_stage_plan`, `invoke_stage` | `test_substituted_call_metadata_rejected_before_launch` |
| 17A-2 | STORE exception is TrustRefusal | `build_input`, `invoke_stage` | `test_p17_03_store_exception_is_trust_refusal`, `test_output_store_exception_including_last_stage_is_trust_refusal` |
| 17A-2 | Anchor path and canonical parse | `persist_anchor` | `test_p17_06_preexisting_temp_link_does_not_overwrite`, `test_anchor_hard_link_destination_refused`, `test_malformed_anchor_is_not_overwritten`, `test_p17_05_stale_config_after_success_is_control` |
| 17A-2 | Expected STORE identity | `verify_append_and_readback` | `test_p17_08_wrong_expected_writer_and_digest_refused`, `test_wrong_expected_run_identity_refused` |
| 17A-2 | Final snapshot before report | `run_machine` | `test_final_mutation_after_blocked_last_stage_is_trust_refusal` |
| 17A-3 | Unperformed blocked checks | `edge_items_for` | `test_p17_04_blocked_edge_unperformed_checks` |
| 17A-3 | Copied versus local output provenance | `verify_output_provenance` | `test_copied_output_value_mismatch_refuses_publication` |
| 17A-4 | Canonical MachineReport SORT | `encode_report` | `test_p17_07_t28_report_matches_independent_sort`, `test_t01_real_mode_no_launch` |
| 17A-4 | T28 ORequest witness | `run_machine` | `test_t28_orequest_matches_assembled_witness_after_dynamic_fields` |
| 17B | Malformed oversized anchor | `admit_anchor_evidence`, `read_anchor` | `test_p17a_01_oversized_malformed_anchor_is_trust_refusal`, `test_p17a_01_fixture_oversized_anchor_no_launch` |
| 17B | Leftover anchor temp before use and at the final boundary | `admit_anchor_evidence` | `test_p17a_02_t01_leftover_temp_is_trust_refusal`, `test_p17a_02_fixture_leftover_temp_no_launch`, `test_p17a_02_final_leftover_after_t01_is_trust_refusal` |
| 17B | Conflicting independently held records | `run_machine` | `test_p17a_03_conflicting_genesis_refuses_before_writes`, `test_matching_restart_and_recover_control` |
| 17B | Accepted path identity for the independently held anchor | `admit_anchor_location` | `test_p17a_04_simulated_windows_lexical_containment`, `test_live_windows_case_alias_refused`, `test_linux_case_distinction_is_outside`, `test_sibling_prefix_is_outside`, `test_equal_root_anchor_is_refused` |
| 17B | Canonical genesis and persist | `persist_anchor`, `run_machine` | `test_valid_genesis_t01_and_canonical_persist`, `test_persist_refuses_differing_existing_anchor` |
| 17C | Nested malformed anchor bounded parse | `admit_anchor_evidence`, `read_anchor` | `test_p17b_01_nested_malformed_anchor_is_trust_refusal`, `test_p17b_01_fixture_nested_anchor_no_launch` |
| 17C | Missing persisted non-genesis anchor before STORE | `run_machine` | `test_p17b_02_missing_non_genesis_anchor_refuses_before_writes` |
| 17C | Matching restart, recover, genesis, and canonical controls | `run_machine`, `recover`, `persist_anchor` | `test_matching_restart_control`, `test_empty_genesis_and_canonical_control` |

T07 and T07b are injected scheduler-state unit tests. T12 is a direct ASSEMBLE case. T24, T25, and T26b are restricted scheduling shapes. T28 is six-stage fixture-process execution through the accepted runner and sorter. Assignment 17A, 17B, and 17C tests are permanent. A Windows symlink skip is not a pass. A simulated Windows path-identity check is not a live Windows filesystem test. Fixture complete is not real complete.

## Assignments 65 to 69

| Requirement | Design | Function | Test |
|---|---|---|---|
| E64A.1 to E64A.9, ED-64B-1 to ED-64B-4, call record of a count | `p01_count_call_binding_design` | `call_problem`, `installed_problem`, `binding_problem`, `run_refusal`, `_final_check` | `test_assignment_65`: `Opening`, `DuringTheRun_*`, `InsideTheInstalledCheck_*` |
| E66.1 the same for every operation | `p01_call_protection_design` | the same, with the operation as an argument | the same classes, all ten cases |
| E66.2, E66.3 time limit | the same | `bind_run`, `binding_problem`, `RunState.timeout_ms` | `TimeLimit` |
| E66.4, E66.5 the runner's own record | the same | `private_call`, `RunState.new_call` | `RunnerRecords` |
| E67.1 to E67.3 three more commands | `p01_operations_design` | `TableCase`, `closed_table_configuration`, `commands_by_decision` | `test_assignment_67`: `Records`, `SuccessfulRuns`, `Selection` |
| E67.4 every value of every table | the same | `table_request_problem`, `table_result_problem` | `Mathematics`, `Comparison` |
| E67.5, E67.6 absence and failure | the same | `output_problem`, `invoke_real_count` | `SuccessfulRuns`, `Failures` |
| E67.7 store and recovery | the same | `case_folders`, `store_owner_problem`, `recover_operation` | `Stores`, `ChangedCase_*` |
| E68.1 to E68.4 command | `coordinator_completion_design` | `command.machine`, `read_configuration` | `test_assignment_68`: `Command` |
| E68.5 demonstration | the same | `demo.main` | `Demonstration` |
| E68.6, E68.7 entry points and gates | the same | `verification` | `Verification` |

Native evidence: `review/native_69`. Planned mistakes: `review/MUTATION_69B.txt`.

## Assignment 70, corrections

The full table is in [`p10_correction_design/CONSISTENCY.md`](p10_correction_design/CONSISTENCY.md).

| Finding | Code | Tests |
|---|---|---|
| D66-01 | `real_trust`, `real_count` | `test_assignment_70.Identity_*` |
| D66-02 | `real_trust`, `real_count` | `LateChanges_*`, `HeldValues` |
| D66-03 | `real_config`, `real_trust` | `OpeningRecords_*`, `KeptRecord` |
| D68-01 | `command` | `Folders` |
| D68-02, O68-01 | `verification` | `Outcomes`, `Gates` |
| D68-03 | none, a proposal | `review/check_report_producer_70.py` |

Planned mistakes: `review/MUTATION_70D.txt`. No native run was made with this code.

## Assignment 71, last boundary corrections

The full table is in [`p10_boundary_design/CONSISTENCY.md`](p10_boundary_design/CONSISTENCY.md).

| Finding | Code | Tests |
|---|---|---|
| D70-01 | `real_trust.opened_problem`, `tools_problem`, `bind_run`, `binding_problem`; `real_count.run_bound` | `test_assignment_71`: `Malformed_*`, `Priorities`, `LaterChecks` |
| D70-02 | `verification.class_outcomes`, `TestRecord.fixtures` | `FixtureEvents`, `Nested`, `Answers` |
| D70-03 | `verification._system` | `NoProcess` |
| E-D.5, option A | none | pending |

Planned mistakes: `review/MUTATION_71B.txt`. The native runs with this code are those of Assignment 72, `review/native_72`.

## Assignment 73, registration of the native evidence

| Item | Code | Tests |
|---|---|---|
| `native_72`, and the acceptance of `native_69` as historical evidence | `verification.EVIDENCE` | `test_assignment_70.Gates.test_the_record`, `test_recorded_evidence` |

ChatGPT reviewed Assignments 65 to 72. Files named as `review/...` are in the review archives, not in Git.
