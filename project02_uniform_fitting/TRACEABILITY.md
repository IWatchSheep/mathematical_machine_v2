# PROJECT-02 traceability

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Each row: a requirement, the code that meets it, and the tests that would notice its absence. The tests are in `tests/test_project02.py`. The process contract is tested in `machine_component/tests/`.

| Requirement | Code | Tests |
|---|---|---|
| supplied rows, Assignment 78: one change at a time | `component.py` | `test_sweep_one_cell_at_a_time` |
| P02.OP.BOUNDARIES | `boundaries` | `test_m_a1_boundaries` |
| P02.OP.FIT | `fit` | `test_oracle_width_is_the_coarsest_over_many_sets` |
| P02.OP.SKELETON | `skeleton` | `test_m_a4_skeletons` |
| P02.N1 | `Unconstrained` | `test_n_2_unconstrained_is_an_answer` |
| M-A1 | `boundaries` | `test_m_a1_boundaries` |
| M-A2, M-A3 | `fit` | `test_m_a2_m_a3_lattices` |
| M-A4 | `skeleton` | `test_m_a4_skeletons` |
| §G.7.2 A | `fit` | `test_g_7_2_a_native_indices_and_multiples` |
| N-2, R7 | `Unconstrained` | `test_n_2_unconstrained_is_an_answer`<br>`test_02_remark_2_3_degenerate_sets` |
| N-3, R1, P02.E3 | `exact`, exchange | `test_n_3_float_is_refused_with_its_place`<br>`test_unsupported_numbers`<br>`test_integers_become_fractions` |
| M′ | `fit` | `test_m_prime_sound_end_5_4` |
| gap in a group, AR-1 | `RowData.spans` | `test_gap_in_group_leaves_the_span`<br>`test_sounds_may_overlap_inside_a_group` |
| S-1, S-2 | `lattice_through` | `test_g_7_3_s1_s2_offsets` |
| R4, 02a K1 | `FitMode` | `test_02a_k1_modes_are_separate_and_required` |
| R5, 02 Prop. 2, Cor. 2.1 | `rational_gcd`, `fit` | `test_oracle_width_is_the_coarsest_over_many_sets`<br>`test_cor_2_1_every_other_fitting_width_is_a_fraction_of_it`<br>`test_gcd_is_symmetric_and_ignores_signs_and_zero` |
| R8, R2-3 | `skeleton` | `test_r2_3_skeleton_keeps_gaps_between_groups`<br>`test_a_row_with_one_group` |
| R9, P02.OP.INDEX | `Lattice.index_of` | `test_index_of_never_rounds` |
| P02.E1, P02.E2 | `RowData`, `component.py` | `test_e_malformed_requests`<br>`test_rejected_structures`<br>`test_refusals_name_their_reason` |
| P02.V1 | `verify.v1` | `test_v1_is_about_the_request` |
| P02.V2 to P02.V8 | `verify.v2` to `v8` | `test_each_check_accepts_the_answer_and_refuses_damage`<br>`test_v4_notices_a_width_that_is_not_the_coarsest`<br>`test_checks_accept_every_right_answer`<br>`test_v8_refuses_two_neighbouring_gap_blocks` |
| identifier length | `component.py` | `test_length_of_an_identifier` |
| order of rows, S.S1 | `component.py` | `test_request_rows_are_sorted_before_the_mathematics` |
| unknown command | `component.py` | `test_unknown_command` |
| I-04, I-18 copies | `component.py` | `test_groups_rows_and_sounds_are_repeated_for_row1` |
| §G.5.2 columns | `rules/p02.tables.txt` | `test_declared_columns_are_those_of_the_readme` |
