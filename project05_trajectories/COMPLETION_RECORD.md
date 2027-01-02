# PROJECT-05 completion record — Polygon and staircase trajectories

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). This record describes the accepted version.

## 1. Identity

- Project id: PROJECT-05
- Interface version and artifact version: 1.0.0. Schema `project05.io` 1.0.0
- Component directory: `project05_trajectories/`
- Date of this record: 2027-01-01

## 2. Mathematics

- Governing sections: 06 §4; 02 §10; 02a K6, K6a; §C; §F.3; §F.5; §G.5.5
- Theorems the checks rely on: 02 Prop. 13, 14; 03 Prop. 5.4; 02a K6a. Derived again in [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md)
- Assumptions of §F.4: A5
- Engineering decisions: labeled in `design/REQUIREMENTS.md` and [`INTERFACE.md`](INTERFACE.md)
- Approved amendments that concern it, in `docs/AMENDMENTS_79.md`: AM-78-11, no heights H₁
- Left open: Whether polygon or staircase is the meaningful curve is open (A5). The optional height samples H₁ of §F.3 are not offered.

## 3. Design

- Five documents in [`design/`](design/). They were written in the same assignment as the code; the code was not started from an approved design. The Author allowed this for Assignments 77 to 79
- The Author approved the amendments and accepted ChatGPT's reviews of Assignments 77 to 79, approved Assignment 81, and then accepted the component. The Author gave no separate approval of this design and accepted the reviewed component as a whole
- Flowchart and consistency comparison: these are Claude's. ChatGPT's own ones are in its reviews of Assignments 77 to 80, in the review archive
- Expected results: from README §F.5, §G.7, §G.8 and by hand. None was taken from the program

## 4. Interface

- [`INTERFACE.md`](INTERFACE.md), generated from the declaration `rules/p05.tables.txt`
- Files: `core.py` the mathematics, `verify.py` the checks P05.V, `component.py` rows in and out, `cli.py` the program, `demo.py` the example

## 5. Checks

- Requirement to test: [`TRACEABILITY.md`](TRACEABILITY.md)
- Command: `python -m unittest project05_trajectories.tests.test_project05`
- Result: 22 tests ran twice, 0 skipped, all passed. CPython 3.15.2, Windows 11
- Independent oracle: described in [`design/EXPECTED_RESULTS.md`](design/EXPECTED_RESULTS.md)
- Mutation test of `core.py`, `component.py`, `verify.py`: 190 changed programs were noticed, 2 were not. Each of those is judged in `review/MUTATION_JUDGEMENT_78.md`, `_79.md`, and `_80.md`, which are in the review archive and not in the repository
- Failures kept in the record: `review/FAULTS_77.txt` to `review/FAULTS_80.txt` of the review archive
- ChatGPT ran the 1,511 tests of version 1.0.0, as it stood in Assignment 80, twice on Linux: 1,506 passed, 5 skipped, none failed, with the fingerprints of Windows. After the correction of the evidence checker in Assignment 81 it ran the 1,516 tests twice: 1,511 passed, 5 skipped, none failed, again with the fingerprints of Windows. A second Windows computer: not run

## 6. Program

- `project05.exe`, onedir, PyInstaller 6.22.3, CPython 3.15.2, 19 files. Not in Git
- SHA-256 of the program: `553c74e87ab3da90e69849fc68d7b8c2bbd7be41059aebb5334f31a3bb2926f9`
- SHA-256 of `manifest.json`: `a7b51cb73e35a1e8c6c23a7e2e3b31e1c3b0e632a7442cd51d72a3bfc51424cc`
- Built from a fresh checkout of the local commit `787958b954e2736ca9a9e3817de21c45e539738b`, tree `d8cf8a59fb7832d778fb6220d4d98e7c0ecb66bf`. `source_commit` in the manifest is its OD-23-2 identity, the SHA-256 of the raw commit object: `bc447e245402fcfc1eb187a45cab9070c609286fd3e69ed2407800f8d78a1e97`
- Repeated from a second fresh checkout in another folder: every file and the manifest are byte for byte the same. `PYTHONHASHSEED=1`, `SOURCE_DATE_EPOCH=1798761600`, wheels and interpreter as locked
- Native runs: [`../master_example/evidence/`](../master_example/evidence/)

## 7. Requirements, code, tests, and native evidence

Read from [`../docs/EVIDENCE_LINKS_81.csv`](../docs/EVIDENCE_LINKS_81.csv). "Code ran" was measured: the named code unit was seen to run in the named tests, and these passed. It does not say that the tests notice every fault. *Native* means that the exit and the values or the refusal of this ID were compared with an expectation that does not come from the program. An error ID can have several forms; the evidence names the one that was seen. *Indirect* means that the program answered and the thing itself was not seen alone. None of this is a proof.

| ID | Code | Tests | Code ran in the tests | Native evidence |
|---|---|---|---|---|
| P05.V1 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_look_at_every_curve` | yes | checked inside each answer, **indirect**: 18 completed stages of P05 in 6 sets |
| P05.V2 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_look_at_every_curve` | yes | checked inside each answer, **indirect**: 18 completed stages of P05 in 6 sets |
| P05.V3 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_look_at_every_curve` | yes | checked inside each answer, **indirect**: 18 completed stages of P05 in 6 sets |
| P05.V4 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_look_at_every_curve` | yes | checked inside each answer, **indirect**: 18 completed stages of P05 in 6 sets |
| P05.V5 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_look_at_every_curve` | yes | checked inside each answer, **indirect**: 18 completed stages of P05 in 6 sets |
| P05.E1 | `composition`, `component.py` | `test_e_malformed`, `test_zero_is_not_positive`, `test_rejected_compositions`, `test_refused_numbers` | yes | **native**, this case compared: f1_groups: case "sum is not n1", exit 2 |
| P05.OP.POLYGON | `polygon` | `test_both_agree_at_knots_and_the_staircase_is_never_above` | yes | command answered, **indirect**: P05.trajectory completed 16 times |
| P05.OP.STAIRCASE | `staircase` | `test_the_staircase_classes` | yes | command answered, **indirect**: P05.trajectory completed 16 times |
| P05.OP.CLASSIFY | `classify` | `test_prop_13_for_every_composition_up_to_10` | yes | command answered, **indirect**: P05.trajectory completed 16 times |
| P05.OP.REFINE | `refine` | `test_m_d6_refine` | yes | command answered, **indirect**: f1_groups: case "M-D6 (2, 2, 2)"; f1_groups: case "M-D6 (1, 1, 1, 1, 1, 1)" |
| P05.OP.CENSUS | `census` | `test_prop_5_4_census` | yes | command answered, **indirect**: P05.census completed 2 times |
| M-D1 | `trajectory` | `test_m_d1` | yes | **native**, values compared with the README: f1_m: fixture M, P05.trajectory |
| M-D2 | `trajectory` | `test_m_d2_to_m_d5` | yes | **native**, values compared with the README: f1_groups: case "M-D6 (1, 1, 1, 1, 1, 1)", exit 0 |
| M-D3 | `trajectory` | `test_m_d2_to_m_d5` | yes | **native**, values compared with the README: f1_other: fixture Other, P05.trajectory; f1_story: fixture E2, P05.trajectory; f1_story: fixture E4, P05.trajectory |
| M-D4 | `trajectory` | `test_m_d2_to_m_d5` | yes | **native**, values compared with the README: g1_supplement: case "M-D4 (1, 2, 3)", exit 0 |
| M-D5 | `trajectory` | `test_m_d2_to_m_d5` | yes | **native**, values compared with the README: f1_groups: case "M-D5 (2, 1, 3)", exit 0 |
| M-D6 | `refine` | `test_m_d6_refine`, `test_prop_14_refinement` | yes | **native**, values compared with the README: f1_groups: case "M-D6 (2, 2, 2)", exit 0; f1_groups: case "M-D6 (1, 1, 1, 1, 1, 1)", exit 0 |
| M-D7 | `census` | `test_m_d7_census`, `test_prop_5_4_census` | yes | **native**, values compared with the README: f1_m: fixture M, P05.census |
| N-8 | `trajectory` | `test_n_8_prime_count_is_not_always_linear` | yes | **native**, values compared with the README: f1_groups: case "N-8 (3, 2)", exit 0 |

## 8. Limits and review

- A curve of at most 2,000 columns; a census of n up to 16, because it enumerates 2^(n−1) structures.
- Dependencies: PROJECT-01 core; `machine_component` 1.0.0; the accepted exchange, runner, and sorter
- Independent review: ChatGPT recommended the acceptance of this component in its review of Assignment 81
- Author's decision: **accepted** on 2027-01-01, within the reviewed functional scope and the limits above
- Commits: authorized in Assignments 80 and 82. Publication of the source on GitHub: done in Assignment 82, commit `74563fc44241837c67680a9398f4195b74182698`. The program is not published as a file, and there is no tag
