# PROJECT-04 traceability

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Each row: a requirement, the code that meets it, and the tests that would notice its absence. The tests are in `tests/test_project04.py`. The process contract is tested in `machine_component/tests/`.

| Requirement | Code | Tests |
|---|---|---|
| supplied rows, Assignment 78: one change at a time | `component.py` | `test_sweep_one_cell_at_a_time` |
| P04.OP.ROW1 | `build_row1` | `test_m_c1_columns` |
| P04.OP.TERMINAL | `terminal` | `test_terminal_status_against_its_definitions` |
| P04.N2 not at finish | `terminal` | `test_n_5b_not_at_finish` |
| P04.N3 off grid | `terminal` | `test_n_4_off_grid` |
| P04.N4 invalid span | `terminal` | `test_n_5a_invalid_span` |
| M-C1 | `build_row1` | `test_m_c1_columns`<br>`test_columns_cover_the_piece_without_gap` |
| M-C2, R2 | `build_row1` | `test_m_c2_required_boundaries` |
| M-C2s, R3 | `build_row1` | `test_m_c2s_sound_boundaries` |
| M-C3, M-C4 | `finish_line`, `terminal` | `test_m_c3_m_c4_terminal`<br>`test_a_given_finish_replaces_the_default` |
| M-C5, M′ | `build_row1` | `test_m_c5_m_prime`<br>`test_an_off_grid_line_is_never_an_index` |
| gap in a group | `component.py` | `test_gap_in_group_is_valid` |
| N-4 | `terminal` | `test_n_4_off_grid` |
| N-5a | `terminal` | `test_n_5a_invalid_span` |
| N-5b | `terminal` | `test_n_5b_not_at_finish` |
| P04.N1, P04.N5 | `terminal` | `test_absent_and_outside_piece`<br>`test_a_terminal_before_the_piece_is_outside` |
| R6 | `terminal` | `test_terminal_status_against_its_definitions` |
| S-1, S-2, R4 | `Row1.piece` | `test_g_7_3_s1_s2_absolute_and_piece_indices` |
| S-fit | `build_row1` | `test_s_fit_makes_sound_boundaries_required` |
| P04.E1 | `component.py`, `build_row1` | `test_e_malformed`<br>`test_types`<br>`test_exact_piece`<br>`test_a_sound_may_touch_both_ends_of_the_piece`<br>`test_gaps_in_the_numbering` |
| unsupported size | `COLUMN_LIMIT` | `test_unsupported_size`<br>`test_the_border_of_the_column_count` |
| P04.V1 to P04.V7 | `verify.py` | `test_each_check_refuses_damage`<br>`test_v6_refuses_every_wrong_status`<br>`test_v5_v6_on_the_terminal`<br>`test_checks_accept_every_right_answer` |
| §G.5.4 columns | `rules/p04.tables.txt` | `test_declared_columns_are_those_of_the_readme` |
