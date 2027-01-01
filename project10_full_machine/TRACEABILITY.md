# The full machine — traceability

**Status: candidate of Assignments 77 to 79, not accepted.** 

| Requirement | Code | Tests |
|---|---|---|
| R1 | `machine.py`, `routing.py` | `test_the_coordinator_loads_no_component_code`, `test_no_arithmetic_on_fixture_values` |
| R2, §G.6 | `rules/edges.txt`, `edges.py` | `test_each_edge_carries_what_g_6_names`, `test_optional_edges_are_those_of_g_5_10`, `test_no_edge_runs_against_the_dependency_order`, `test_s_k8_faults`, `test_a_missing_edge_leaves_a_field_unfilled`, `test_an_edge_declared_twice`, `test_unreadable_lines_name_their_number` |
| R3 | `routing.evaluate` | `test_i_01_selects_by_phase_and_fit_mode`, `test_status_blocks_and_an_unknown_status_is_a_defect`, `test_a_defect_in_one_pipeline_wins_over_a_block_in_another`, `test_missing_fit_mode_is_a_routing_error_not_a_no`, `test_cardinality_and_collision` |
| R4 | `routing.assemble` | `test_conflicts_are_never_an_overwrite`, `test_two_edges_fill_one_request`, `test_a_missing_contribution_is_a_routing_error` |
| R5, R5a, D77-04 | `recheck.expected`, `recheck.held`, `recheck.whole` | `test_i_01_lattice_of_the_asked_mode`, `test_i_05_curve`, `test_i_08_integers`, `test_a_rule_that_does_not_hold`, `test_a_status_that_blocks`, `test_two_rows_for_one_key`, `test_a_field_without_a_row_is_empty_and_not_absent`, `test_two_sources_for_one_cell`, `test_the_number_of_cells`, `test_a_route_that_the_rules_do_not_give`, `test_the_asked_fit_mode_goes_first`, `test_typed_keys`, `test_a_complete_key_that_names_no_row`, `test_the_unchanged_requests_pass`, `test_each_cell_changed_alone`, `test_rows_and_fields`, `test_each_part_of_each_reference`, `test_two_sources_for_one_scalar`, `test_literal_role_and_joined_phase`, `test_an_added_row_that_belongs_to_nobody` |
| R9, D77-04 | `Machine._unbound`, `machine.source_problems` | `test_another_producer_is_refused_also_at_a_leaf`, `test_a_result_needs_a_run_of_its_own`, `test_a_forged_partial_key`, `test_a_source_that_the_request_did_not_have`, `test_known_documents_start_with_the_fixtures` |
| R14, D77-05 | `places.py`, `command.py`, `launch.py` | `test_folders`, `test_another_spelling`, `test_a_folder_that_was_exchanged`, `test_a_folder_is_known_with_every_folder_above_it`, `test_nothing_is_replaced`, `test_new_folders`, `test_the_time_limits_themselves`, `test_a_request_without_its_fixtures_is_refused`, `test_separate`, `test_reading`, `test_places_that_belong_to_something`, `test_plan_through_an_alias`, `test_plan_into_a_program_or_an_earlier_run`, `test_machine_through_an_alias`, `test_places_inside_each_other`, `test_stale_and_foreign_files`, `test_configurations`, `test_programs_are_judged_before_the_work_root`, `test_a_native_launcher_writes_nothing_when_it_is_made` |
| R8, supplied programs | `places.Supplied` | `test_installed_as_it_is`, `test_each_difference`, `test_names_and_pins`, `test_a_file_exchanged_after_the_check` |
| R15, O77-06 | `pins.py`, `registry.py` | `test_the_rule_texts`, `test_the_rule_documents_of_every_component` |
| O77-02 | PROJECT-09 | `test_correspond_and_witness_say_what_they_compared` |
| R5 | `routing.check_routed` | `test_the_real_request_passes`, `test_x_v1_wrong_run_document_or_number_of_references`, `test_x_v1_changed_producer_bytes`, `test_x_v2_key_names_no_row`, `test_x_v3_changed_value_or_wrong_row`, `test_x_v4_wrong_kind_of_key`, `test_version`, `test_units`, `test_unknown_assumption` |
| same run, same curve of §G.6 | `routing.check_lineage` | `test_rows_of_another_fixture_run_are_refused` |
| R6 | `Machine._stage` | `test_each_execution_failure_stops_its_dependants`, `test_n_4_n_5_no_terminal_count`, `test_e5_incomplete`, `test_n_7_a_refused_input_is_a_failure_not_a_no` |
| R7 | `plan.py`, `run_machine` | `test_plan`, `test_requirements`, `test_pairs`, `test_malformed_request`, `test_edge_rule_set`, `test_documents`, `test_fixture_documents` |
| R8 | `launch.py`, `registry.py` | `test_pins_are_the_components_own_identities`, `test_project_01_is_the_accepted_release`, `test_a_wrong_pin_stops_the_machine`, `test_no_pin_no_start`, `test_another_program_under_the_right_name_is_refused`, `test_exit_1_when_a_program_is_missing` |
| R9 | `Machine._unbound`, `audit` | `test_a_result_of_another_request_is_refused`, `test_an_invented_source_is_refused`, `test_a_wrong_stored_copy_stops_the_report`, `test_refused_publication_is_a_failure`, `test_unreadable_output_is_a_failure`, `test_a_routed_document_of_another_version_is_a_routing_error` |
| P10.OP.SCHEDULE | `plan.order`, `Machine._stage` | `test_plan`, `test_each_execution_failure_stops_its_dependants` |
| P10.OP.RUN | `launch.Native` | `test_exit_0_with_a_report`, and the native records |
| P10.OP.BUILD-INPUT | `routing.assemble` | `test_the_real_request_passes`, `test_two_edges_fill_one_request` |
| P10.OP.CHECK-EDGE | `routing.check_routed` | the tests of R5 |
| R10, P10.V1 to P10.V5 | `verify_report` | `test_each_rule_finds_its_damage`, `test_f_whole_report` |
| R11 | `document` | `test_f_whole_report` |
| R12 | `command.py` | `test_exit_0`, `test_exit_0_with_a_report`, `test_exit_2_for_a_refused_fixture`, `test_exit_2_for_a_pair_that_names_nobody`, `test_exit_2_for_a_refused_request`, `test_exit_1_for_a_wrong_call`, `test_exit_1_for_a_broken_configuration`, `test_paths`, `test_the_flags_of_plan`, `test_the_flags_of_machine`, `test_unknown_and_missing_flags`, `test_the_order_of_the_flags_does_not_matter` |
| R8, launcher refusals | `launch.py` | `test_an_accepted_result`, `test_a_failed_run_is_never_stored`, `test_a_failed_run_without_a_report`, `test_an_output_that_is_no_ordinary_file`, `test_an_output_that_cannot_be_read`, `test_a_result_that_the_store_refuses` |
| R12, calls and files | `command.py` | `test_size_limit`, `test_the_reason_is_told`, `test_input_and_output_stand_in_one_folder`, `test_a_pair_has_two_names`, `test_a_word_too_many_is_a_wrong_call`, `test_a_file_that_cannot_be_written_is_exit_1`, `test_a_report_that_cannot_be_written_is_exit_1` |
| R2, rule text and U2 | `edges.py`, `registry.py`, `routing.unit_check` | `test_cardinalities`, `test_units`, `test_bad_lines`, `test_the_checker_says_what_is_wrong`, `test_countable_and_commands` |
| R7, stages and order | `plan.py` | `test_the_stages_follow_from_the_supplied_data`, `test_a_count_needs_a_piece`, `test_a_missing_producer`, `test_a_cycle_has_no_order` |
| R3 to R5, details | `routing.py` | `test_an_empty_collection_is_an_explicit_field`, `test_two_sources_of_one_scalar`, `test_the_whole_request_is_sorted`, `test_what_the_checks_report`, `test_key_columns`, `test_lineage` |
| R6, R9, P10.V2, the report | `machine.py` | `test_a_failed_check_starts_no_program`, `test_a_broken_lineage_starts_no_program`, `test_checks_that_were_not_made_are_not_passed`, `test_a_required_input_of_a_blocked_stage_blocks`, `test_counts_inputs_and_followed_references`, `test_a_document_under_another_name`, `test_a_name_of_24_characters` |
| packaging | `packaging_candidates/build.py` | `test_every_rule_document_of_the_machine_is_packaged` |
| §F.6 A to F | all | `test_a_fitting`, `test_b_merger_and_row_1`, `test_c_shape_and_arithmetic`, `test_d_journey_outcome_catalogue`, `test_e_common_language`, `test_m_h4_everything_that_can_be_forgotten`, `test_f_whole_report`, and the native records in `master_example/evidence/` |
| S-1, S-2 | all | `test_s_1_s_2_coordinates` |
| §F.5, §G.8 variants | all | `test_completed_variants`, `test_e1_to_e4_outcome_and_shape`, `test_e5_incomplete`, `test_n_4_n_5_no_terminal_count`, `test_n_6_not_first_arrival`, `test_n_7_a_refused_input_is_a_failure_not_a_no`, `test_n_10_missing_valence`, `test_m_prime_and_gap`, `test_music_without_story`, `test_no_composition`, `test_s_fit_when_not_requested_is_a_routing_error` |

The class `Checkpoints` and the classes after it use a **stand-in launcher** that calls the components in one process. Their passes are not native evidence. The native evidence is in `master_example/evidence/`.
