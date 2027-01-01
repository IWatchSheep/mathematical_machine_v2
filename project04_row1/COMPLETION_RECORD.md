# PROJECT-04 completion record — Row 1 and boundary preservation

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** This record is not an acceptance. The design approval in section 3 and the review in section 8 are open.

## 1. Identity

- Project id: PROJECT-04
- Interface version and artifact version: 1.0.0, provisional. Schema `project04.io` 1.0.0
- Component directory: `project04_row1/`
- Date of this record: 2027-01-01

## 2. Mathematics

- Governing sections: 06 §3; 02 §§8-9; 02a K1, K4, K5; §C; §F.3; §F.5; §G.5.4
- Theorems the checks rely on: 02 Prop. 11. Derived again in [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md)
- Assumptions of §F.4: A3, A4
- Engineering decisions: labeled in `design/REQUIREMENTS.md` and [`INTERFACE.md`](INTERFACE.md)
- Approved amendments that concern it, in `docs/AMENDMENTS_79.md`: AM-78-03, two added columns
- Left open: The two added columns `Row1.width` and `Row1.offset`: approved amendment AM-78-03 in `docs/AMENDMENTS_79.md`.

## 3. Design

- Five documents in [`design/`](design/). They were written in the same assignment as the code; the code was not started from an approved design. The Author allowed this for Assignments 77 to 79
- The Author approved the amendments and accepted ChatGPT's reviews of Assignments 77 to 79. A separate approval of this design: **none yet**
- Flowchart and consistency comparison: these are Claude's. ChatGPT's own ones are in its reviews of Assignments 77 to 79, in the review archive
- Expected results: from README §F.5, §G.7, §G.8 and by hand. None was taken from the program

## 4. Interface

- [`INTERFACE.md`](INTERFACE.md), generated from the declaration `rules/p04.tables.txt`
- Files: `core.py` the mathematics, `verify.py` the checks P04.V, `component.py` rows in and out, `cli.py` the program, `demo.py` the example

## 5. Checks

- Requirement to test: [`TRACEABILITY.md`](TRACEABILITY.md)
- Command: `python -m unittest project04_row1.tests.test_project04`
- Result: 30 tests ran twice, 0 skipped, all passed. CPython 3.15.2, Windows 11
- Independent oracle: described in [`design/EXPECTED_RESULTS.md`](design/EXPECTED_RESULTS.md)
- Mutation test of `core.py`, `component.py`, `verify.py`: 153 changed programs were noticed, 4 were not. Each of those is judged in `review/MUTATION_JUDGEMENT_78.md`, `_79.md`, and `_80.md`, which are in the review archive and not in the repository
- Failures kept in the record: `review/FAULTS_77.txt` to `review/FAULTS_80.txt` of the review archive
- ChatGPT ran the 1,480 tests of version 0.3.0 twice on Linux: none failed, 5 skipped. For version 1.0.0 Linux is **open**. A second Windows computer: not run

## 6. Program

- `project04.exe`, onedir, PyInstaller 6.22.3, CPython 3.15.2, 19 files. Not in Git
- SHA-256 of the program: `51963b968a5a846ca6ab89338a7b90f8f729d21e024ec0b82e0ef0144adf958e`
- SHA-256 of `manifest.json`: `39a7e6977ef71c012adb31fafed85b7ef4141f26f0f2ba2bdf2e0d644a298d19`
- Built from a fresh checkout of the local commit `787958b954e2736ca9a9e3817de21c45e539738b`, tree `d8cf8a59fb7832d778fb6220d4d98e7c0ecb66bf`. `source_commit` in the manifest is its OD-23-2 identity, the SHA-256 of the raw commit object: `bc447e245402fcfc1eb187a45cab9070c609286fd3e69ed2407800f8d78a1e97`
- Repeated from a second fresh checkout in another folder: every file and the manifest are byte for byte the same. `PYTHONHASHSEED=1`, `SOURCE_DATE_EPOCH=1798761600`, wheels and interpreter as locked
- Native runs: [`../master_example/evidence/`](../master_example/evidence/)

## 7. Requirements, code, tests, and native evidence

Read from [`../docs/EVIDENCE_LINKS_80.csv`](../docs/EVIDENCE_LINKS_80.csv). "Code ran" was measured: the named code unit was seen to run in the named tests, and these passed. It does not say that the tests notice every fault. *Indirect* means that the program answered and the thing itself was not seen alone. None of this is a proof.

| ID | Code | Tests | Code ran in the tests | Native evidence |
|---|---|---|---|---|
| P04.V4 | `verify.py` | `test_each_check_refuses_damage`, `test_v6_refuses_every_wrong_status`, `test_v5_v6_on_the_terminal`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 19 completed stages of P04 in 7 sets |
| P04.V1 | `verify.py` | `test_each_check_refuses_damage`, `test_v6_refuses_every_wrong_status`, `test_v5_v6_on_the_terminal`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 19 completed stages of P04 in 7 sets |
| P04.V2 | `verify.py` | `test_each_check_refuses_damage`, `test_v6_refuses_every_wrong_status`, `test_v5_v6_on_the_terminal`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 19 completed stages of P04 in 7 sets |
| P04.V3 | `verify.py` | `test_each_check_refuses_damage`, `test_v6_refuses_every_wrong_status`, `test_v5_v6_on_the_terminal`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 19 completed stages of P04 in 7 sets |
| P04.V5 | `verify.py` | `test_each_check_refuses_damage`, `test_v6_refuses_every_wrong_status`, `test_v5_v6_on_the_terminal`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 19 completed stages of P04 in 7 sets |
| P04.V6 | `verify.py` | `test_each_check_refuses_damage`, `test_v6_refuses_every_wrong_status`, `test_v5_v6_on_the_terminal`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 19 completed stages of P04 in 7 sets |
| P04.V7 | `verify.py` | `test_each_check_refuses_damage`, `test_v6_refuses_every_wrong_status`, `test_v5_v6_on_the_terminal`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 19 completed stages of P04 in 7 sets |
| P04.E1 | `component.py`, `build_row1` | `test_e_malformed`, `test_types`, `test_exact_piece`, `test_a_sound_may_touch_both_ends_of_the_piece`, `test_gaps_in_the_numbering` | yes | **none: tests only** |
| P04.N1 | `terminal` | `test_absent_and_outside_piece`, `test_a_terminal_before_the_piece_is_outside` | yes | **none: tests only** |
| P04.N2 | `terminal` | `test_n_5b_not_at_finish` | yes | case: f1_noterm: fixture N5b |
| P04.N3 | `terminal` | `test_n_4_off_grid` | yes | case: f1_noterm: fixture N4 |
| P04.N4 | `terminal` | `test_n_5a_invalid_span` | yes | case: f1_noterm: fixture N5a |
| P04.N5 | `terminal` | `test_absent_and_outside_piece`, `test_a_terminal_before_the_piece_is_outside` | yes | **none: tests only** |
| P04.OP.ROW1 | `build_row1` | `test_m_c1_columns` | yes | command answered, **indirect**: P04.row1 completed 19 times |
| P04.OP.TERMINAL | `terminal` | `test_terminal_status_against_its_definitions` | yes | command answered, **indirect**: P04.row1 completed 19 times |
| M-C1 | `build_row1` | `test_m_c1_columns`, `test_columns_cover_the_piece_without_gap` | yes | value compared: f1_m: M-C1, M-C1 columns |
| M-C2 | `build_row1` | `test_m_c2_required_boundaries` | yes | value compared: f1_m: M-C2 row2, M-C2 row3 |
| M-C3 | `finish_line`, `terminal` | `test_m_c3_m_c4_terminal`, `test_a_given_finish_replaces_the_default` | yes | value compared: f1_m: M-C3 M-C4 |
| M-C4 | `finish_line`, `terminal` | `test_m_c3_m_c4_terminal`, `test_a_given_finish_replaces_the_default` | yes | value compared: f1_m: M-C3 M-C4 |
| M-C5 | `build_row1` | `test_m_c5_m_prime`, `test_an_off_grid_line_is_never_an_index` | yes | case: f1_bound: fixture Mprime |
| N-4 | `terminal` | `test_n_4_off_grid` | yes | case: f1_noterm: fixture N4 |
| N-5a | `terminal` | `test_n_5a_invalid_span` | yes | case: f1_noterm: fixture N5a |
| N-5b | `terminal` | `test_n_5b_not_at_finish` | yes | case: f1_noterm: fixture N5b |
| M-C2s | `build_row1` | `test_m_c2s_sound_boundaries` | yes | value compared: f1_m: M-C2s row2, M-C2s row3 |

## 8. Limits and review

- At most 5,000 columns.
- Dependencies: PROJECT-02 core 1.0.0; `machine_component` 1.0.0; the accepted exchange, runner, and sorter
- Independent review: **open**
- Author's decision: **open**
- Commits: local only, authorized in Assignment 80. Publication: **not authorized**
