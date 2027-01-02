# PROJECT-03 traceability

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Each row: a requirement, the code that meets it, and the tests that would notice its absence. The tests are in `tests/test_project03.py`. The process contract is tested in `machine_component/tests/`.

| Requirement | Code | Tests |
|---|---|---|
| supplied rows, Assignment 78: one change at a time | `component.py` | `test_sweep_one_cell_at_a_time` |
| P03.OP.M1 | `common_subdivision` | `test_prop_7_m1_is_the_coarsest` |
| P03.OP.PERIOD | `common_period` | `test_lcm_is_the_least_common_multiple` |
| P03.OP.M2 | `common_cycle` | `test_prop_7_8_9_against_a_scan` |
| P03.OP.CYCLE | `CycleCheck` | `test_v7_cycle_start` |
| P03.OP.UNION | `union_on_cycle` | `test_05_prop_6_1_union_and_when_it_is_uniform` |
| P03.N1 no common cycle | `NoCommonCycle` | `test_n_1_no_common_cycle` |
| P03.N2 start not shared | `CycleCheck` | `test_v7_cycle_start` |
| M-B1 | `common_subdivision` | `test_m_b1_m1` |
| M-B2 | `merge` | `test_m_b2_row_units` |
| M-B3 | `common_cycle` | `test_m_b3_m2` |
| M-B4 | `merge` | `test_m_b4_identities` |
| M-B5 | `union_on_cycle` | `test_m_b5_union_is_not_row_1` |
| M-0 | `merge` | `test_m_0_common_origin` |
| N-1, R5 | `merge` | `test_n_1_no_common_cycle` |
| N-12, R7, AR-15 | `union_on_cycle` | `test_n_12_uniform_union`<br>`test_05_prop_6_1_union_and_when_it_is_uniform` |
| R1, 02 Prop. 7, 10.1 | `common_subdivision` | `test_prop_7_m1_is_the_coarsest` |
| R2 | `common_period` | `test_lcm_is_the_least_common_multiple` |
| R3, R4, 02 Props. 8, 9 | `common_cycle` | `test_prop_7_8_9_against_a_scan` |
| R8, P03.V7 | `CycleCheck` | `test_v7_cycle_start`<br>`test_cycle_start_when_no_cycle_exists` |
| S-1, S-2 | `common_cycle` | `test_s1_s2_bases` |
| P03.E1 | `component.py` | `test_e_malformed` |
| unsupported size | `UNION_LIMIT` | `test_unsupported_size`<br>`test_the_border_of_the_union_size` |
| P03.V1 to P03.V7 | `verify.py` | `test_each_check_refuses_damage`<br>`test_checks_refuse_a_wrong_cycle`<br>`test_checks_accept_every_right_answer` |
| §G.5.3 columns | `rules/p03.tables.txt` | `test_declared_columns_are_those_of_the_readme` |
