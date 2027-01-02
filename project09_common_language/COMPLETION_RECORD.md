# PROJECT-09 completion record — Common mathematical representations

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). This record describes the accepted version.

## 1. Identity

- Project id: PROJECT-09
- Interface version and artifact version: 1.0.0. Schema `project09.io` 1.0.0
- Component directory: `project09_common_language/`
- Date of this record: 2027-01-01

## 2. Mathematics

- Governing sections: 06 §8, §9; 05; 05a P6-P9; §C; §F.3; §F.5; §G.5.9
- Theorems the checks rely on: 05 Bij. 2.1, 3.1, 4.1, 6.2, 7.1, Prop. 13.1. Derived again in [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md)
- Assumptions of §F.4: the ones of its inputs
- Engineering decisions: labeled in `design/REQUIREMENTS.md` and [`INTERFACE.md`](INTERFACE.md)
- Approved amendments that concern it, in `docs/AMENDMENTS_79.md`: AM-78-02, AM-78-05, AM-78-06, AM-78-07, and AM-78-12 with ChatGPT's correction
- Left open: P09.V4 is tested for M and its twin, and not demanded of every request: approved amendment AM-78-02 in `docs/AMENDMENTS_79.md`.

## 3. Design

- Five documents in [`design/`](design/). They were written in the same assignment as the code; the code was not started from an approved design. The Author allowed this for Assignments 77 to 79
- The Author approved the amendments and accepted ChatGPT's reviews of Assignments 77 to 79, approved Assignment 81, and then accepted the component. The Author gave no separate approval of this design and accepted the reviewed component as a whole
- Flowchart and consistency comparison: these are Claude's. ChatGPT's own ones are in its reviews of Assignments 77 to 80, in the review archive
- Expected results: from README §F.5, §G.7, §G.8 and by hand. None was taken from the program

## 4. Interface

- [`INTERFACE.md`](INTERFACE.md), generated from the declaration `rules/p09.tables.txt`
- Files: `core.py` the mathematics, `verify.py` the checks P09.V, `component.py` rows in and out, `cli.py` the program, `demo.py` the example

## 5. Checks

- Requirement to test: [`TRACEABILITY.md`](TRACEABILITY.md)
- Command: `python -m unittest project09_common_language.tests.test_project09`
- Result: 36 tests ran twice, 0 skipped, all passed. CPython 3.15.2, Windows 11
- Independent oracle: described in [`design/EXPECTED_RESULTS.md`](design/EXPECTED_RESULTS.md)
- Mutation test of `core.py`, `component.py`, `verify.py`: 295 changed programs were noticed, 8 were not. Each of those is judged in `review/MUTATION_JUDGEMENT_78.md`, `_79.md`, and `_80.md`, which are in the review archive and not in the repository
- Failures kept in the record: `review/FAULTS_77.txt` to `review/FAULTS_80.txt` of the review archive
- ChatGPT ran the 1,511 tests of version 1.0.0, as it stood in Assignment 80, twice on Linux: 1,506 passed, 5 skipped, none failed, with the fingerprints of Windows. After the correction of the evidence checker in Assignment 81 it ran the 1,516 tests twice: 1,511 passed, 5 skipped, none failed, again with the fingerprints of Windows. A second Windows computer: not run

## 6. Program

- `project09.exe`, onedir, PyInstaller 6.22.3, CPython 3.15.2, 19 files. Not in Git
- SHA-256 of the program: `648b28b156f75ee3e716408531dfdf2174f129b31c2dfcc19358de6a149ebf2e`
- SHA-256 of `manifest.json`: `d95ded9fbf3d3c17c787b8e8efd2130ece0d0ac9fbd7f98fee3eade19e650c9d`
- Built from a fresh checkout of the local commit `787958b954e2736ca9a9e3817de21c45e539738b`, tree `d8cf8a59fb7832d778fb6220d4d98e7c0ecb66bf`. `source_commit` in the manifest is its OD-23-2 identity, the SHA-256 of the raw commit object: `bc447e245402fcfc1eb187a45cab9070c609286fd3e69ed2407800f8d78a1e97`
- Repeated from a second fresh checkout in another folder: every file and the manifest are byte for byte the same. `PYTHONHASHSEED=1`, `SOURCE_DATE_EPOCH=1798761600`, wheels and interpreter as locked
- Native runs: [`../master_example/evidence/`](../master_example/evidence/)

## 7. Requirements, code, tests, and native evidence

Read from [`../docs/EVIDENCE_LINKS_81.csv`](../docs/EVIDENCE_LINKS_81.csv). "Code ran" was measured: the named code unit was seen to run in the named tests, and these passed. It does not say that the tests notice every fault. *Native* means that the exit and the values or the refusal of this ID were compared with an expectation that does not come from the program. An error ID can have several forms; the evidence names the one that was seen. *Indirect* means that the program answered and the thing itself was not seen alone. None of this is a proof.

| ID | Code | Tests | Code ran in the tests | Native evidence |
|---|---|---|---|---|
| P09.V1 | `verify.py` | `test_each_check_refuses_damage` | yes | checked inside each answer, **indirect**: 19 completed stages of P09 in 6 sets |
| P09.V2 | `verify.py` | `test_each_check_refuses_damage` | yes | checked inside each answer, **indirect**: 19 completed stages of P09 in 6 sets |
| P09.V3 | `component.py`, `verify.py` | `test_v3_for_every_n_to_16`, `test_contradicting_rows_are_refused`, `test_each_check_refuses_damage` | yes | checked inside each answer, **indirect**: 19 completed stages of P09 in 6 sets |
| P09.V4 | `verify.py` | `test_each_check_refuses_damage` | yes | checked inside each answer, **indirect**: 19 completed stages of P09 in 6 sets |
| P09.V5 | `verify.py` | `test_each_check_refuses_damage` | yes | checked inside each answer, **indirect**: 19 completed stages of P09 in 6 sets |
| P09.E1 | `Reading`, `component.py` | `test_e_malformed`, `test_an_incomplete_fixture_has_no_losses`, `test_names_and_missing_rows` | yes | **native**, this case compared: f1_groups: case "factor pairs are missing", exit 2 |
| P09.OP.PROJECT | `project` | `test_m_h1_row1_and_arithmetic` | yes | command answered, **indirect**: P09.project completed 15 times |
| P09.OP.CORRESPOND | `enumerated_compositions`, `component.py` | `test_v3_for_every_n_to_16` | yes | command answered, **indirect**: P09.correspond completed 2 times |
| P09.OP.LOSSES | `losses` | `test_m_h4_each_property_alone` | yes | command answered, **indirect**: P09.losses completed 2 times |
| M-H1 | `project` | `test_m_h1_row1_and_arithmetic` | yes | **native**, values compared with the README: f1_m: fixture M, P09.project |
| M-H2 | `project` | `test_m_h2_story_steps_differ` | yes | **native**, values compared with the README: f1_m: fixture M, P09.project |
| M-H3 | `differences` | `test_m_h3_witnesses`, `test_three_fixtures_have_three_witnesses` | yes | **native**, values compared with the README: f1_m: fixture M-Twin, P09.project; f1_m: fixture Twin, P07.journey; f1_m: fixture Twin, P03.merge; f1_story: fixture E3, P07.journey; f1_story: fixture E3, P08.outcome |
| M-H4 | `losses` | `test_m_h4_each_property_alone`, `test_equal_objects_forget_nothing`, `test_different_skeletons_forget_nothing`, `test_the_two_episodes_may_have_different_names`, `test_equality_of_blocks_is_one_of_the_properties`, `test_durations_do_not_depend_on_the_start` | yes | **native**, values compared with the README: f1_other: fixture M-Other, P09.losses |

## 8. Limits and review

- `correspond` for n up to 16. `losses` for exactly two fixtures with a completed and evaluated episode. A fixture identifier has at most 49 characters with a union and 51 without. Two identifiers together have at most 63 for `losses`.
- Dependencies: PROJECT-01 core; `machine_component` 1.0.0; the accepted exchange, runner, and sorter
- Independent review: ChatGPT recommended the acceptance of this component in its review of Assignment 81
- Author's decision: **accepted** on 2027-01-01, within the reviewed functional scope and the limits above
- Commits: authorized in Assignments 80 and 82. Publication of the source on GitHub: done in Assignment 82, commit `74563fc44241837c67680a9398f4195b74182698`. The program is not published as a file, and there is no tag
