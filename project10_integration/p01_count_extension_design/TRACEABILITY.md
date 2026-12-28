# P01.count extension: traceability

**Status: approved by the Author on 2026-12-28, with binding clarifications BC-48A-1 and BC-48A-2, and frozen before implementation. Written by Claude. **

| Requirement | Source | Procedure | Tests |
|---|---|---|---|
| E48.1 four cases | 05 Definition 1.1; G.5.1; ED-48-1 | `CASES`, `closed_configuration` | T3, T4 |
| E48.2 fixed fingerprints | E-E items 1 to 3; ED-48-2 | `CASES`, `open_real_configuration` | T1.3 to T1.5, T3.5 |
| E48.3 one selection | ED-48-3 | `closed_configuration`, `opened.case` | T3 |
| E48.4 no substitution | E-B item 3; ED-48-3 | `open_real_configuration`, `case_entry_problem`, `output_problem` | T3.3, T3.4, T5.1, T6.1 |
| E48.5 installed identity | E-E item 2 | `installed_problem` | T7.3 |
| E48.6 exact result | G.5.1; P01.V8; 05 Bijections 2.1 and 3.1 | `output_problem` | T1, T5 |
| E48.7 separate stores | ED-48-5 | `admit_case_ledger`, `case_entry_problem` | T6.1, T6.2 |
| E48.8 no mathematics | G.5.10 item G | all | T1.6 |
| E48.9 `n = 6` unchanged | Assignment 48 §5 | legacy entry points, kept constants | T9, T11.9, T12.8, T13.7 |
| E48.10 modes and interface | Assignment 48 §5 | `run_machine`, `recover` | T8.3, T8.4 |
| E48.11 one launch | E-B item 1 | `invoke_real_count` | T7.4, T7.5 |
| E48.12 completion status | G.5.10 | `finish_bound_run` | T2.1 |
| E48.13 failure handling | E-B item 4; ED-37B-4 | `store_transaction`, `finish_bound_run` | T5.6, T6 |
| E48.15 store ownership | D48-01; ED-48A-1, ED-48A-2 | `store_owner_problem`, `case_layout_problem` | T11 |
| E48.16 recovery | D48-02; ED-48A-6 | `recover_count`, `ledger_problem` | T12 |
| E48.17 approved case only | D48-03; ED-48-8, ED-48A-3 to ED-48A-5 | `approved_case`, `is_approved`, `case_refusal` | T13 |
| E48.18 refusals and evidence | D48-04; ED-48-10 | all of `SUBSTITUTIONS.md` | T14, T5.6, T9 |
| E48.19 one case for the whole run | BC-48A-1 | `bind_run`, `binding_problem`, `binding_refusal`, `finish_bound_run` | T13.8 to T13.12 |
| E48.20 accepted pins and evidence | BC-48A-2 | `count_container_view`, sections 7 to 9 and 12 | T14, T9 |
| E48.14 separate acceptance | E-F item 1; ED-48-11 | none | T10 |

## Accepted code that an implementation would change

| File in `project10_integration/` | Change |
|---|---|
| `real_pins.py` | Add `CountCase`, `approved_case`, and `is_approved`. Keep every existing constant |
| `real_config.py` | `closed_configuration`, `RealContainerView`, `open_real_configuration`, and one field of `RealOpened`. Add `count_container_view`, `store_owner_problem`, `case_layout_problem`. Keep two legacy entry points |
| `real_trust.py` | `store_transaction`, `candidate_problem`. Add `case_refusal`, `admit_case_ledger`, `ledger_problem`, `case_entry_problem`. Add `RunBinding`, `bind_run`, `binding_problem`, `binding_refusal`. `RunState` gets a read-only `binding`. Keep two legacy entry points |
| `real_count.py` | The procedures listed in `SUBSTITUTIONS.md` |
| `real_recover.py` | New: `recover_count` |
| `tests/` | New test file. Accepted test files stay unchanged |

`coordinator.py`, `recover.py`, `report.py`, `verify.py`, and every other package stay unchanged. The passages E-B, E-E, E-F, and G.5.10 are quoted in [`../p01_binding_design/GOVERNING_PASSAGES.md`](../p01_binding_design/GOVERNING_PASSAGES.md).
