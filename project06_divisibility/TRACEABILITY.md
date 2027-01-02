# PROJECT-06 traceability

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Each row: a requirement, the code that meets it, and the tests that would notice its absence. The tests are in `tests/test_project06.py`. The process contract is tested in `machine_component/tests/`.

| Requirement | Code | Tests |
|---|---|---|
| supplied rows, Assignment 78: one change at a time | `component.py` | `test_sweep_one_cell_at_a_time` |
| P06.OP.ARITHMETIC | `analyse` | `test_every_value_up_to_600_by_direct_search` |
| M-E1 | `analyse` | `test_m_e1_six` |
| M-E2, R3 | `Arithmetic.factor_pairs` | `test_m_e2_affine_structures` |
| M-E3 | `analyse` | `test_m_e3_twelve` |
| M-E4 | `pair_check` | `test_m_e4_row_pair` |
| §G.7.2 E row units | `component.py` | `test_row_units_are_analysed_in_full` |
| N-1 | `component.py` | `test_n_1_row_units_eight_and_six_without_a_cycle` |
| N-8, R2 | `Arithmetic.kind` | `test_n_8_five_is_prime_and_one_is_a_unit`<br>`test_03_prop_5_3_primes_have_two_linear_endings` |
| R2, R4, R6 | `factorize`, `products`, `coprime_splits` | `test_every_value_up_to_600_by_direct_search` |
| R5, R6 | `analyse` | `test_03a_b1_and_b3` |
| 03 Props. 7.1, 8.2 | `pair_check` | `test_pair_check`<br>`test_a_cycle_count_that_is_not_the_product` |
| R7 | `component.py` | `test_the_role_changes_no_number` |
| P06.E1, R1 | `positive` | `test_e_malformed`<br>`test_limits_and_types` |
| unsupported size | `VALUE_LIMIT`, `DIVISOR_LIMIT` | `test_borders` |
| P06.V6 with PROJECT-05 | `Arithmetic.factor_pairs` | `test_v6_affine_structures_are_the_affine_census_of_project_05` |
| P06.V1 to P06.V6 | `verify.py` | `test_each_check_refuses_damage`<br>`test_checks_refuse_a_false_prime_and_a_false_pair` |
| §G.5.6 columns | `rules/p06.tables.txt` | `test_declared_columns_are_those_of_the_readme` |
