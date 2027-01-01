# PROJECT-08 completion record — Goals, outcomes and catalogue logic

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** This record is not an acceptance. The design approval in section 3 and the review in section 8 are open.

## 1. Identity

- Project id: PROJECT-08
- Interface version and artifact version: 1.0.0, provisional. Schema `project08.io` 1.0.0
- Component directory: `project08_outcomes_logic/`
- Date of this record: 2027-01-01

## 2. Mathematics

- Governing sections: 06 §7; 04 §6; 04a M4-M6; 05 §11; 05a P5; §C; §F.3; §F.5; §G.5.8
- Theorems the checks rely on: 04a M6, Prop. 6.1′, 8.4′; 05 Prop. 11.2. Derived again in [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md)
- Assumptions of §F.4: A6
- Engineering decisions: labeled in `design/REQUIREMENTS.md` and [`INTERFACE.md`](INTERFACE.md)
- Approved amendments that concern it, in `docs/AMENDMENTS_79.md`: none for this component
- Left open: None in the mathematics. Statement 26 is not claimed.

## 3. Design

- Five documents in [`design/`](design/). They were written in the same assignment as the code; the code was not started from an approved design. The Author allowed this for Assignments 77 to 79
- The Author approved the amendments and accepted ChatGPT's reviews of Assignments 77 to 79. A separate approval of this design: **none yet**
- Flowchart and consistency comparison: these are Claude's. ChatGPT's own ones are in its reviews of Assignments 77 to 79, in the review archive
- Expected results: from README §F.5, §G.7, §G.8 and by hand. None was taken from the program

## 4. Interface

- [`INTERFACE.md`](INTERFACE.md), generated from the declaration `rules/p08.tables.txt`
- Files: `core.py` the mathematics, `verify.py` the checks P08.V, `component.py` rows in and out, `cli.py` the program, `demo.py` the example

## 5. Checks

- Requirement to test: [`TRACEABILITY.md`](TRACEABILITY.md)
- Command: `python -m unittest project08_outcomes_logic.tests.test_project08`
- Result: 26 tests ran twice, 0 skipped, all passed. CPython 3.15.2, Windows 11
- Independent oracle: described in [`design/EXPECTED_RESULTS.md`](design/EXPECTED_RESULTS.md)
- Mutation test of `core.py`, `component.py`, `verify.py`: 180 changed programs were noticed, 0 were not. Each of those is judged in `review/MUTATION_JUDGEMENT_78.md`, `_79.md`, and `_80.md`, which are in the review archive and not in the repository
- Failures kept in the record: `review/FAULTS_77.txt` to `review/FAULTS_80.txt` of the review archive
- ChatGPT ran the 1,480 tests of version 0.3.0 twice on Linux: none failed, 5 skipped. For version 1.0.0 Linux is **open**. A second Windows computer: not run

## 6. Program

- `project08.exe`, onedir, PyInstaller 6.22.3, CPython 3.15.2, 19 files. Not in Git
- SHA-256 of the program: `837c570787d07aab8c7d9c271669e9520b814693a1248f0aa62d96d7b1bc50d4`
- SHA-256 of `manifest.json`: `a51e9866523f5691342a4aa125ae730f0f6e7b92f6c612a31347129f9934dc51`
- Built from a fresh checkout of the local commit `787958b954e2736ca9a9e3817de21c45e539738b`, tree `d8cf8a59fb7832d778fb6220d4d98e7c0ecb66bf`. `source_commit` in the manifest is its OD-23-2 identity, the SHA-256 of the raw commit object: `bc447e245402fcfc1eb187a45cab9070c609286fd3e69ed2407800f8d78a1e97`
- Repeated from a second fresh checkout in another folder: every file and the manifest are byte for byte the same. `PYTHONHASHSEED=1`, `SOURCE_DATE_EPOCH=1798761600`, wheels and interpreter as locked
- Native runs: [`../master_example/evidence/`](../master_example/evidence/)

## 7. Requirements, code, tests, and native evidence

Read from [`../docs/EVIDENCE_LINKS_80.csv`](../docs/EVIDENCE_LINKS_80.csv). "Code ran" was measured: the named code unit was seen to run in the named tests, and these passed. It does not say that the tests notice every fault. *Indirect* means that the program answered and the thing itself was not seen alone. None of this is a proof.

| ID | Code | Tests | Code ran in the tests | Native evidence |
|---|---|---|---|---|
| P08.V1 | `verify.py` | `test_each_check_refuses_damage`, `test_v4_v5_are_about_the_request`, `test_checks_accept_every_right_answer`, `test_v2_refuses_a_shape_without_an_episode` | yes | checked inside each answer, **indirect**: 19 completed stages of P08 in 7 sets |
| P08.V2 | `verify.py` | `test_each_check_refuses_damage`, `test_v4_v5_are_about_the_request`, `test_checks_accept_every_right_answer`, `test_v2_refuses_a_shape_without_an_episode` | yes | checked inside each answer, **indirect**: 19 completed stages of P08 in 7 sets |
| P08.V3 | `verify.py` | `test_each_check_refuses_damage`, `test_v4_v5_are_about_the_request`, `test_checks_accept_every_right_answer`, `test_v2_refuses_a_shape_without_an_episode` | yes | checked inside each answer, **indirect**: 19 completed stages of P08 in 7 sets |
| P08.V4 | `verify.py` | `test_each_check_refuses_damage`, `test_v4_v5_are_about_the_request`, `test_checks_accept_every_right_answer`, `test_v2_refuses_a_shape_without_an_episode` | yes | checked inside each answer, **indirect**: 19 completed stages of P08 in 7 sets |
| P08.V5 | `component.py`, `verify.py` | `test_sources_of_two_documents_with_one_count`, `test_each_check_refuses_damage`, `test_v4_v5_are_about_the_request`, `test_checks_accept_every_right_answer`, `test_v2_refuses_a_shape_without_an_episode` | yes | checked inside each answer, **indirect**: 19 completed stages of P08 in 7 sets |
| P08.E1 | `component.py` | `test_e_malformed`, `test_unknown_status`, `test_an_episode_needs_its_own_curve` | yes | case: f1_groups: case "N-10 no valence", exit 2 |
| M-G1 | `outcome` | `test_m_g1` | yes | value compared: f1_m: M-G1 |
| M-G2 | `outcome` | `test_m_g2_all_four_combinations` | yes | value compared: f1_story: E2, E3, E4 |
| M-G3 | `outcome` | `test_m_g3_n_11_incomplete` | yes | value compared: f1_bound: E5 |
| M-G4 | `outcome` | `test_m_g4_n_9_affine_without_training_match` | yes | case: f1_groups: case "N-9 affine without a match", exit 0 |
| M-G5 | `shared`, `implication` | `test_m_g5` | yes | value compared: f1_m: M-G5 |
| N-9 | `outcome` | `test_m_g4_n_9_affine_without_training_match` | yes | case: f1_groups: case "N-9 affine without a match", exit 0 |
| N-10 | `outcome` | `test_n_10_valence_is_supplied_never_inferred` | yes | case: f1_groups: case "N-10 no valence", exit 2; f1_path: fixture N10 |

## 8. Limits and review

- None beyond the 1 MiB document.
- Dependencies: none; `machine_component` 1.0.0; the accepted exchange, runner, and sorter
- Independent review: **open**
- Author's decision: **open**
- Commits: local only, authorized in Assignment 80. Publication: **not authorized**
