# PROJECT-07 traceability

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Each row: a requirement, the code that meets it, and the tests that would notice its absence. The tests are in `tests/test_project07.py`. The process contract is tested in `machine_component/tests/`.

| Requirement | Code | Tests |
|---|---|---|
| P07.OP.PHASES | `phases` | `test_m_f2_phases` |
| P07.OP.JOURNEY | `journey` | `test_04a_m1_status_for_every_short_path` |
| P07.OP.EPISODE | `episode` | `test_m_f3_terminal_journey`<br>`test_m_f4_skeleton` |
| M-F1, R2 | `journey` | `test_m_f1_journey`<br>`test_04a_m1_status_for_every_short_path` |
| M-F2, R5 | `phases` | `test_m_f2_phases` |
| M-F3, R6 | `episode` | `test_m_f3_terminal_journey` |
| M-F4, R7 | `episode` | `test_m_f4_skeleton` |
| N-6, R3 | `journey` | `test_n_6_not_first_arrival` |
| N-7, R1 | `journey` | `test_n_7_missing_edge` |
| N-11, R4 | `journey` | `test_n_11_not_arrived` |
| N-4 blocked | `component.py` | `test_terminal_absent_or_not_valid` |
| P07.E1 | `StoryGraph`, `journey`, `phases`, `component.py` | `test_e_malformed`<br>`test_04_def_1_1_bad_graphs`<br>`test_journey_arguments`<br>`test_episode_arguments` |
| A3, both phases | `phases` | `test_main_journey_needs_both_phases` |
| P07.V4 | `episode` | `test_last_step_must_end_at_the_finish` |
| R9, D77-01 | `check_spans`, `check_terminal`, `check_curve` | `test_the_reviewers_three_probes`<br>`test_group_spans`<br>`test_one_wrong_field_of_a_valid_terminal`<br>`test_the_other_statuses`<br>`test_a_status_requires_its_columns`<br>`test_a_start_off_the_finish_says_nothing_about_the_end`<br>`test_a_scale_whose_first_line_is_not_time_0`<br>`test_the_checks_themselves`<br>`test_curve_and_knots`<br>`test_sweep_one_cell_at_a_time` |
| R10, I-06, I-07 | `component.py` | `test_rows_of_two_documents` |
| P07.V1 to P07.V6 | `verify.py` | `test_each_check_refuses_damage`<br>`test_v1_looks_at_the_last_step`<br>`test_checks_accept_every_right_answer` |
| §G.5.7 columns | `rules/p07.tables.txt` | `test_declared_columns_are_those_of_the_readme` |
