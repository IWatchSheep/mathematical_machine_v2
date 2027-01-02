# PROJECT-09 traceability

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Each row: a requirement, the code that meets it, and the tests that would notice its absence. The tests are in `tests/test_project09.py`. The process contract is tested in `machine_component/tests/`.

| Requirement | Code | Tests |
|---|---|---|
| P09.OP.PROJECT | `project` | `test_m_h1_row1_and_arithmetic` |
| P09.OP.CORRESPOND | `enumerated_compositions`, `component.py` | `test_v3_for_every_n_to_16` |
| P09.OP.LOSSES | `losses` | `test_m_h4_each_property_alone` |
| M-H1, R1 | `project` | `test_m_h1_row1_and_arithmetic` |
| M-H2, R2 | `project` | `test_m_h2_story_steps_differ` |
| I-12, R3 | `project` | `test_boundary_union_is_informational` |
| M-H3, R5 | `differences` | `test_m_h3_witnesses`<br>`test_three_fixtures_have_three_witnesses` |
| M-H4, R6 | `losses` | `test_m_h4_each_property_alone`<br>`test_equal_objects_forget_nothing`<br>`test_different_skeletons_forget_nothing`<br>`test_the_two_episodes_may_have_different_names`<br>`test_equality_of_blocks_is_one_of_the_properties`<br>`test_durations_do_not_depend_on_the_start` |
| §G.7.2 H correspond | `component.py` | `test_g_7_2_h_for_six` |
| R4, P09.V3 | `component.py` | `test_v3_for_every_n_to_16`<br>`test_contradicting_rows_are_refused` |
| own enumeration | `enumerated_compositions` | `test_the_enumeration_is_its_own` |
| P09.E1 | `Reading`, `component.py` | `test_e_malformed`<br>`test_an_incomplete_fixture_has_no_losses`<br>`test_names_and_missing_rows` |
| lineage | `component.py` | `test_lineage_of_every_command`<br>`test_lineage_of_two_unlike_fixtures` |
| R9, D77-03 | `component.py` | `test_the_reviewers_two_probes`<br>`test_each_table_is_complete`<br>`test_journey_and_episode_of_a_full_object_are_one_document`<br>`test_products_that_are_not_n`<br>`test_the_class_of_every_composition_to_eight`<br>`test_holds_is_about_the_supplied_rows`<br>`test_no_answer_claims_a_published_source`<br>`test_sizes_are_judged_before_any_power_is_made`<br>`test_one_document_for_each_part_of_a_reading`<br>`test_sweep_one_cell_at_a_time` |
| rows of a reading and of the full objects | `component.py` | `test_phases_union_and_chains_of_a_reading`<br>`test_the_objects_of_losses` |
| R10, O77-02 | `not_compared` | `test_a_witness_says_what_it_cannot_compare` |
| R9, squarefree and square factors, R79-03 | `component.py` | `test_r79_03_squarefree_against_the_square_factors` |
| P09.V1 to P09.V5 | `verify.py` | `test_each_check_refuses_damage` |
| §G.5.9 columns | `rules/p09.tables.txt` | `test_declared_columns_are_those_of_the_readme` |
