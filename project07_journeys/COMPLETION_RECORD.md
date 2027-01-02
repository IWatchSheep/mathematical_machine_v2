# PROJECT-07 completion record — Main and terminal journeys

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). This record describes the accepted version.

## 1. Identity

- Project id: PROJECT-07
- Interface version and artifact version: 1.0.0. Schema `project07.io` 1.0.0
- Component directory: `project07_journeys/`
- Date of this record: 2027-01-01

## 2. Mathematics

- Governing sections: 06 §7; 04 §§1-3; 04a; 05a P4, P7; §C; §F.3; §F.5; §G.5.7
- Theorems the checks rely on: 04a M1, M9; 05a P7. Derived again in [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md)
- Assumptions of §F.4: A3, A4
- Engineering decisions: labeled in `design/REQUIREMENTS.md` and [`INTERFACE.md`](INTERFACE.md)
- Approved amendments that concern it, in `docs/AMENDMENTS_79.md`: AM-78-01, phases only to the first arrival
- Left open: A step after the first arrival gets no phase: approved amendment AM-78-01 in `docs/AMENDMENTS_79.md`.

## 3. Design

- Five documents in [`design/`](design/). They were written in the same assignment as the code; the code was not started from an approved design. The Author allowed this for Assignments 77 to 79
- The Author approved the amendments and accepted ChatGPT's reviews of Assignments 77 to 79, approved Assignment 81, and then accepted the component. The Author gave no separate approval of this design and accepted the reviewed component as a whole
- Flowchart and consistency comparison: these are Claude's. ChatGPT's own ones are in its reviews of Assignments 77 to 80, in the review archive
- Expected results: from README §F.5, §G.7, §G.8 and by hand. None was taken from the program

## 4. Interface

- [`INTERFACE.md`](INTERFACE.md), generated from the declaration `rules/p07.tables.txt`
- Files: `core.py` the mathematics, `verify.py` the checks P07.V, `component.py` rows in and out, `cli.py` the program, `demo.py` the example

## 5. Checks

- Requirement to test: [`TRACEABILITY.md`](TRACEABILITY.md)
- Command: `python -m unittest project07_journeys.tests.test_project07`
- Result: 30 tests ran twice, 0 skipped, all passed. CPython 3.15.2, Windows 11
- Independent oracle: described in [`design/EXPECTED_RESULTS.md`](design/EXPECTED_RESULTS.md)
- Mutation test of `core.py`, `component.py`, `verify.py`: 262 changed programs were noticed, 5 were not. Each of those is judged in `review/MUTATION_JUDGEMENT_78.md`, `_79.md`, and `_80.md`, which are in the review archive and not in the repository
- Failures kept in the record: `review/FAULTS_77.txt` to `review/FAULTS_80.txt` of the review archive
- ChatGPT ran the 1,511 tests of version 1.0.0, as it stood in Assignment 80, twice on Linux: 1,506 passed, 5 skipped, none failed, with the fingerprints of Windows. After the correction of the evidence checker in Assignment 81 it ran the 1,516 tests twice: 1,511 passed, 5 skipped, none failed, again with the fingerprints of Windows. A second Windows computer: not run

## 6. Program

- `project07.exe`, onedir, PyInstaller 6.22.3, CPython 3.15.2, 19 files. Not in Git
- SHA-256 of the program: `5c814a30a3ffd4f01ad08397951fdbce3bf65ca05e0c36b9a933e6502ae7619a`
- SHA-256 of `manifest.json`: `50453d6731d08e2f0029325283833f13dd81fc745322c79f5f9c60ca5fa76b09`
- Built from a fresh checkout of the local commit `787958b954e2736ca9a9e3817de21c45e539738b`, tree `d8cf8a59fb7832d778fb6220d4d98e7c0ecb66bf`. `source_commit` in the manifest is its OD-23-2 identity, the SHA-256 of the raw commit object: `bc447e245402fcfc1eb187a45cab9070c609286fd3e69ed2407800f8d78a1e97`
- Repeated from a second fresh checkout in another folder: every file and the manifest are byte for byte the same. `PYTHONHASHSEED=1`, `SOURCE_DATE_EPOCH=1798761600`, wheels and interpreter as locked
- Native runs: [`../master_example/evidence/`](../master_example/evidence/)

## 7. Requirements, code, tests, and native evidence

Read from [`../docs/EVIDENCE_LINKS_81.csv`](../docs/EVIDENCE_LINKS_81.csv). "Code ran" was measured: the named code unit was seen to run in the named tests, and these passed. It does not say that the tests notice every fault. *Native* means that the exit and the values or the refusal of this ID were compared with an expectation that does not come from the program. An error ID can have several forms; the evidence names the one that was seen. *Indirect* means that the program answered and the thing itself was not seen alone. None of this is a proof.

| ID | Code | Tests | Code ran in the tests | Native evidence |
|---|---|---|---|---|
| P07.V1 | `verify.py` | `test_each_check_refuses_damage`, `test_v1_looks_at_the_last_step`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 18 completed stages of P07 in 7 sets |
| P07.V2 | `verify.py` | `test_each_check_refuses_damage`, `test_v1_looks_at_the_last_step`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 18 completed stages of P07 in 7 sets |
| P07.V3 | `verify.py` | `test_each_check_refuses_damage`, `test_v1_looks_at_the_last_step`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 18 completed stages of P07 in 7 sets |
| P07.V4 | `episode`, `verify.py` | `test_last_step_must_end_at_the_finish`, `test_each_check_refuses_damage`, `test_v1_looks_at_the_last_step`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 18 completed stages of P07 in 7 sets |
| P07.V5 | `verify.py` | `test_each_check_refuses_damage`, `test_v1_looks_at_the_last_step`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 18 completed stages of P07 in 7 sets |
| P07.V6 | `verify.py` | `test_each_check_refuses_damage`, `test_v1_looks_at_the_last_step`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 18 completed stages of P07 in 7 sets |
| P07.E1 | `StoryGraph`, `journey`, `phases`, `component.py` | `test_e_malformed`, `test_04_def_1_1_bad_graphs`, `test_journey_arguments`, `test_episode_arguments` | yes | **native**, this case compared: f1_groups: case "a knot at another height", exit 2; f1_path: fixture N7 |
| P07.OP.PHASES | `phases` | `test_m_f2_phases` | yes | command answered, **indirect**: P07.journey completed 18 times |
| P07.OP.JOURNEY | `journey` | `test_04a_m1_status_for_every_short_path` | yes | command answered, **indirect**: P07.journey completed 18 times |
| P07.OP.EPISODE | `episode` | `test_m_f3_terminal_journey`, `test_m_f4_skeleton` | yes | command answered, **indirect**: P07.journey completed 18 times |
| M-F1 | `journey` | `test_m_f1_journey`, `test_04a_m1_status_for_every_short_path` | yes | **native**, values compared with the README: f1_m: fixture M, P07.journey |
| M-F2 | `phases` | `test_m_f2_phases` | yes | **native**, values compared with the README: f1_m: fixture M, P07.journey |
| M-F3 | `episode` | `test_m_f3_terminal_journey` | yes | **native**, values compared with the README: f1_m: fixture M, P07.journey |
| M-F4 | `episode` | `test_m_f4_skeleton` | yes | **native**, values compared with the README: f1_m: fixture M, P07.journey |
| N-6 | `journey` | `test_n_6_not_first_arrival` | yes | **native**, values compared with the README: f1_path: fixture N6, P07.journey |
| N-7 | `journey` | `test_n_7_missing_edge` | yes | **native**, values compared with the README: f1_path: fixture N7, P07.journey |
| N-11 | `journey` | `test_n_11_not_arrived` | yes | **native**, values compared with the README: f1_bound: fixture E5, P07.journey; f1_bound: fixture E5, P08.outcome |

## 8. Limits and review

- None beyond the 1 MiB document.
- Dependencies: PROJECT-01 core; `machine_component` 1.0.0; the accepted exchange, runner, and sorter
- Independent review: ChatGPT recommended the acceptance of this component in its review of Assignment 81
- Author's decision: **accepted** on 2027-01-01, within the reviewed functional scope and the limits above
- Commits: authorized in Assignments 80 and 82. Publication of the source on GitHub: done in Assignment 82, commit `74563fc44241837c67680a9398f4195b74182698`. The program is not published as a file, and there is no tag
