# P01.count call binding: traceability

**Status: Assignment 64B, corrected proposed design, awaiting review and approval. Written by Claude, 2026-12-29. Not implemented.**

## 1. Requirements

| Requirement | Source | Procedure | Tests |
|---|---|---|---|
| E64A.1 | README lines 386 to 388; D64-01 | `expected_count_call`, `count_call_problem`, `open_real_configuration` | C2.1, C2.2, C2.9 |
| E64A.2 | D64-01; Assignment 64A, correction 1 | `open_real_configuration` | C2.1, C2.7, C2.8 |
| E64A.3 | D64-03; the accepted `call_record` | `exact_call_fields` | C1.4, C2.3, C2.9 |
| E64A.4 | README line 388; describe pseudocode section 6, step 8 | `bind_run`, `binding_problem`, `run_refusal` | C1.1, C1.3, C1.5, C1.6, C1.7, C1.8, C1.11, C1.12, C1.13 |
| E64A.5 | D64-03; Assignment 64, required design 1 | `bind_run`, `count_call_identity`, `intact_count_call`, `open_real_configuration` | C1.2, C1.4, C2.3, C2.5, C2.6 |
| E64A.6 | Describe design T8.5 | `binding_problem` | C1.9 |
| E64A.7 | README line 386; ED-61A-2; Assignment 64A, correction 3 | `RunState`, `run_call`, `run_digest`, `_final_check` | C1.7, C1.8, C3.1, C3.4 |
| E64A.8 | Binding design, "Before execute, the sealed invocation is compared"; ED-61-13 | `sealed_problem` | C3.2, C3.3 |
| E64A.9 | BC-48A-1, R49-1 to R49-3, D49-01, D49A-01 | `binding_problem`, `run_bound`, `finish_bound_run` | C1.10, C2.8, C4.1, C4.2 |
| E64A.10 | ED-37B-6, ED-37C-3; no repair or rollback | `invoke_real_count`, `run_count_stage` | C1.1, C3.3, C3.5 |
| E64A.11 | D64-02; the frozen describe design | `run_call`, `run_digest`, and the describe branches, word for word | C5.4 |
| E64A.12 | Assignment 64A, correction 3 | `count_call_identity`, `open_real_configuration` | C2.4 |
| E64B.1 | D64A-01; README line 387 | `installed_count_problem`, `open_real_configuration`, `_final_check` | C2.5, C3a.1, C3a.2, C3a.3, C3a.4, C3a.11 |
| E64B.2 | D64A-01; README line 386, "its exact path" | `installed_count_problem`, `version_folder_problem`, `RunState` | C3a.1, C3a.6, C3a.8, C3a.11 |
| E64B.3 | README line 387, "Before every execution"; ED-37B-7 | `_final_check`, `finish_bound_run` | C3a.6, C3a.7 |
| E64B.4 | Assignment 64B, "Preserve accepted first reasons" | `installed_count_problem`, `installed_problem` | C3a.5, C3a.7, C3a.9, C3a.10 |
| E64A.13 | Assignments 64, 64A, and 64B, no other changes | none changed | C3.6, C5.1, C5.2, C5.3, C5.5, C6, C7 |

## 2. Files of a later implementation

| File | Procedures |
|---|---|
| `real_config.py` | new: `expected_count_call`, `exact_call_fields`, `count_call_problem`, `installed_count_problem`, `version_folder_problem`; changed: `installed_problem`, `open_real_configuration` |
| `real_trust.py` | new: `count_call_identity`, `intact_count_call`; changed: `bind_run`, `binding_problem`, `RunState` |
| `real_count.py` | new: `run_call`, `run_digest`, `run_refusal`; changed: `run_bound`, `run_count_stage`, `sealed_problem`, `invoke_real_count`, `_final_check`, `finish_bound_run` |
| One new test module, and a short note beside `P01_COUNT_EXTENSION_49A.md` | C1 to C6 |

Every other file, every accepted test, and every frozen design stays as it is.

## 3. Findings and corrections

| Finding | Requirements | Tests |
|---|---|---|
| D64-01 | E64A.1, E64A.2 | C2.1, C2.2, C2.7, C2.8 |
| D64-02 | E64A.11 | C5.4 |
| D64-03 | E64A.3, E64A.5, E64A.12 | C2.3, C2.4, C2.5, C2.6 |
| D64A-01 | E64B.1, E64B.2, E64B.3, E64B.4 | C2.5, C3a.1 to C3a.11 |
