# PROJECT-08 traceability

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Each row: a requirement, the code that meets it, and the tests that would notice its absence. The tests are in `tests/test_project08.py`. The process contract is tested in `machine_component/tests/`.

| Requirement | Code | Tests |
|---|---|---|
| P08.OP.OUTCOME | `outcome` | `test_m_g2_all_four_combinations` |
| P08.OP.CATALOGUE | `shared`, `implication` | `test_m_g5` |
| M-G1 | `outcome` | `test_m_g1` |
| M-G2, R4 | `outcome` | `test_m_g2_all_four_combinations` |
| M-G3, N-11 | `outcome` | `test_m_g3_n_11_incomplete` |
| M-G4, N-9, R5 | `outcome` | `test_m_g4_n_9_affine_without_training_match` |
| M-G5 | `shared`, `implication` | `test_m_g5` |
| N-6, R3 | `outcome` | `test_n_6_not_evaluated` |
| N-10, R2 | `outcome` | `test_n_10_valence_is_supplied_never_inferred` |
| N-4 blocked | `component.py` | `test_completed_without_terminal_still_has_its_supplied_outcome` |
| P08.E1 | `component.py` | `test_e_malformed`<br>`test_unknown_status`<br>`test_an_episode_needs_its_own_curve` |
| lineage, X.V2 | `component.py` | `test_lineage_of_the_outcome` |
| R9, D77-02 | `check_journey`, `polygon_class`, `component.py` | `test_the_status_matrix`<br>`test_arrival_indices`<br>`test_every_class_of_every_composition_to_eight`<br>`test_the_valuation_names_the_episode`<br>`test_a_curve_without_an_episode_is_checked_and_not_used`<br>`test_sweep_one_cell_at_a_time` |
| R10, P08.V5 | `component.py` | `test_sources_of_two_documents_with_one_count` |
| R6, 05 Prop. 11.2, Fact 11.3 | `implication` | `test_05_prop_11_2_and_fact_11_3`<br>`test_sets_with_an_empty_side` |
| P08.V1 to P08.V5 | `verify.py` | `test_each_check_refuses_damage`<br>`test_v4_v5_are_about_the_request`<br>`test_checks_accept_every_right_answer`<br>`test_v2_refuses_a_shape_without_an_episode` |
| §G.5.8 columns | `rules/p08.tables.txt` | `test_declared_columns_are_those_of_the_readme` |
