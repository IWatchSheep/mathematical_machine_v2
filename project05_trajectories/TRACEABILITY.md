# PROJECT-05 traceability

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Each row: a requirement, the code that meets it, and the tests that would notice its absence. The tests are in `tests/test_project05.py`. The process contract is tested in `machine_component/tests/`.

| Requirement | Code | Tests |
|---|---|---|
| supplied rows, Assignment 78: one change at a time | `component.py` | `test_sweep_one_cell_at_a_time` |
| P05.OP.POLYGON | `polygon` | `test_both_agree_at_knots_and_the_staircase_is_never_above` |
| P05.OP.STAIRCASE | `staircase` | `test_the_staircase_classes` |
| P05.OP.CLASSIFY | `classify` | `test_prop_13_for_every_composition_up_to_10` |
| P05.OP.REFINE | `refine` | `test_m_d6_refine` |
| P05.OP.CENSUS | `census` | `test_prop_5_4_census` |
| M-D1 | `trajectory` | `test_m_d1` |
| M-D2 to M-D5 | `trajectory` | `test_m_d2_to_m_d5` |
| M-D6, R6 | `refine` | `test_m_d6_refine`<br>`test_prop_14_refinement` |
| M-D7, R7 | `census` | `test_m_d7_census`<br>`test_prop_5_4_census` |
| N-8 | `trajectory` | `test_n_8_prime_count_is_not_always_linear` |
| R4, R5 | `classify` | `test_prop_13_for_every_composition_up_to_10`<br>`test_the_staircase_classes` |
| R2 | `polygon`, `staircase` | `test_both_agree_at_knots_and_the_staircase_is_never_above` |
| J = 1 | `trajectory` | `test_one_column` |
| P05.E1 | `composition`, `component.py` | `test_e_malformed`<br>`test_zero_is_not_positive`<br>`test_rejected_compositions`<br>`test_refused_numbers` |
| unsupported size | `SAMPLE_LIMIT`, `CENSUS_LIMIT` | `test_borders` |
| several curves | `component.py` | `test_several_curves_in_one_request` |
| identifier length | `component.py` | `test_length_of_an_identifier` |
| P05.V1 to P05.V5 | `verify.py` | `test_each_check_refuses_damage`<br>`test_checks_look_at_every_curve` |
| §G.5.5 columns | `rules/p05.tables.txt` | `test_declared_columns_are_those_of_the_readme` |
