# PROJECT-03 completion record — Common subdivisions and cycles

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). This record describes the accepted version.

## 1. Identity

- Project id: PROJECT-03
- Interface version and artifact version: 1.0.0. Schema `project03.io` 1.0.0
- Component directory: `project03_subdivisions_cycles/`
- Date of this record: 2027-01-01

## 2. Mathematics

- Governing sections: 06 §3, §8; 02 §§6-7; 05 §6; §C; §F.3; §F.5; §G.5.3
- Theorems the checks rely on: 02 Prop. 7, 8, 9, 10.1; 03 Prop. 8.2; 05 Prop. 6.1. Derived again in [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md)
- Assumptions of §F.4: A2
- Engineering decisions: labeled in `design/REQUIREMENTS.md` and [`INTERFACE.md`](INTERFACE.md)
- Approved amendments that concern it, in `docs/AMENDMENTS_79.md`: none for this component
- Left open: A2, which lattice Row 1 takes, is an assumption of §F.4.

## 3. Design

- Five documents in [`design/`](design/). They were written in the same assignment as the code; the code was not started from an approved design. The Author allowed this for Assignments 77 to 79
- The Author approved the amendments and accepted ChatGPT's reviews of Assignments 77 to 79, approved Assignment 81, and then accepted the component. The Author gave no separate approval of this design and accepted the reviewed component as a whole
- Flowchart and consistency comparison: these are Claude's. ChatGPT's own ones are in its reviews of Assignments 77 to 80, in the review archive
- Expected results: from README §F.5, §G.7, §G.8 and by hand. None was taken from the program

## 4. Interface

- [`INTERFACE.md`](INTERFACE.md), generated from the declaration `rules/p03.tables.txt`
- Files: `core.py` the mathematics, `verify.py` the checks P03.V, `component.py` rows in and out, `cli.py` the program, `demo.py` the example

## 5. Checks

- Requirement to test: [`TRACEABILITY.md`](TRACEABILITY.md)
- Command: `python -m unittest project03_subdivisions_cycles.tests.test_project03`
- Result: 23 tests ran twice, 0 skipped, all passed. CPython 3.15.2, Windows 11
- Independent oracle: described in [`design/EXPECTED_RESULTS.md`](design/EXPECTED_RESULTS.md)
- Mutation test of `core.py`, `component.py`, `verify.py`: 159 changed programs were noticed, 9 were not. Each of those is judged in `review/MUTATION_JUDGEMENT_78.md`, `_79.md`, and `_80.md`, which are in the review archive and not in the repository
- Failures kept in the record: `review/FAULTS_77.txt` to `review/FAULTS_80.txt` of the review archive
- ChatGPT ran the 1,511 tests of version 1.0.0, as it stood in Assignment 80, twice on Linux: 1,506 passed, 5 skipped, none failed, with the fingerprints of Windows. After the correction of the evidence checker in Assignment 81 it ran the 1,516 tests twice: 1,511 passed, 5 skipped, none failed, again with the fingerprints of Windows. A second Windows computer: not run

## 6. Program

- `project03.exe`, onedir, PyInstaller 6.22.3, CPython 3.15.2, 19 files. Not in Git
- SHA-256 of the program: `dcfd2ab88d4bd5c1b99f4be76d53c50690bad83d079202f5dd2494f789c5de51`
- SHA-256 of `manifest.json`: `fa1ca312419949a9a7ed29b0f72a093eb75efd975bbe97bae5d9a30c1aa8cb38`
- Built from a fresh checkout of the local commit `787958b954e2736ca9a9e3817de21c45e539738b`, tree `d8cf8a59fb7832d778fb6220d4d98e7c0ecb66bf`. `source_commit` in the manifest is its OD-23-2 identity, the SHA-256 of the raw commit object: `bc447e245402fcfc1eb187a45cab9070c609286fd3e69ed2407800f8d78a1e97`
- Repeated from a second fresh checkout in another folder: every file and the manifest are byte for byte the same. `PYTHONHASHSEED=1`, `SOURCE_DATE_EPOCH=1798761600`, wheels and interpreter as locked
- Native runs: [`../master_example/evidence/`](../master_example/evidence/)

## 7. Requirements, code, tests, and native evidence

Read from [`../docs/EVIDENCE_LINKS_81.csv`](../docs/EVIDENCE_LINKS_81.csv). "Code ran" was measured: the named code unit was seen to run in the named tests, and these passed. It does not say that the tests notice every fault. *Native* means that the exit and the values or the refusal of this ID were compared with an expectation that does not come from the program. An error ID can have several forms; the evidence names the one that was seen. *Indirect* means that the program answered and the thing itself was not seen alone. None of this is a proof.

| ID | Code | Tests | Code ran in the tests | Native evidence |
|---|---|---|---|---|
| P03.V1 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_refuse_a_wrong_cycle`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 19 completed stages of P03 in 7 sets |
| P03.V2 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_refuse_a_wrong_cycle`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 19 completed stages of P03 in 7 sets |
| P03.V3 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_refuse_a_wrong_cycle`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 19 completed stages of P03 in 7 sets |
| P03.V4 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_refuse_a_wrong_cycle`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 19 completed stages of P03 in 7 sets |
| P03.V5 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_refuse_a_wrong_cycle`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 19 completed stages of P03 in 7 sets |
| P03.V6 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_refuse_a_wrong_cycle`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 19 completed stages of P03 in 7 sets |
| P03.V7 | `CycleCheck`, `verify.py` | `test_v7_cycle_start`, `test_cycle_start_when_no_cycle_exists`, `test_each_check_refuses_damage`, `test_checks_refuse_a_wrong_cycle`, `test_checks_accept_every_right_answer` | yes | checked inside each answer, **indirect**: 19 completed stages of P03 in 7 sets |
| P03.E1 | `component.py` | `test_e_malformed` | yes | **native**, this case compared: f1_groups: case "the same lattice twice", exit 2 |
| P03.N1 | `NoCommonCycle` | `test_n_1_no_common_cycle` | yes | **native**, this case compared: f1_groups: case "N-1 no common cycle", exit 0 |
| P03.N2 | `CycleCheck` | `test_v7_cycle_start` | yes | **native**, this case compared: f1_groups: case "a start that is not shared", exit 0 |
| P03.OP.M1 | `common_subdivision` | `test_prop_7_m1_is_the_coarsest` | yes | command answered, **indirect**: P03.merge completed 19 times |
| P03.OP.PERIOD | `common_period` | `test_lcm_is_the_least_common_multiple` | yes | command answered, **indirect**: P03.merge completed 19 times |
| P03.OP.M2 | `common_cycle` | `test_prop_7_8_9_against_a_scan` | yes | command answered, **indirect**: P03.merge completed 19 times |
| P03.OP.CYCLE | `CycleCheck` | `test_v7_cycle_start` | yes | command answered, **indirect**: P03.merge completed 19 times |
| P03.OP.UNION | `union_on_cycle` | `test_05_prop_6_1_union_and_when_it_is_uniform` | yes | command answered, **indirect**: P03.merge completed 19 times |
| M-B1 | `common_subdivision` | `test_m_b1_m1` | yes | **native**, values compared with the README: f1_m: fixture M, P03.merge |
| M-B2 | `merge` | `test_m_b2_row_units` | yes | **native**, values compared with the README: f1_m: fixture M, P03.merge |
| M-B3 | `common_cycle` | `test_m_b3_m2` | yes | **native**, values compared with the README: f1_m: fixture M, P03.merge |
| M-B4 | `merge` | `test_m_b4_identities` | yes | **native**, values compared with the README: f1_m: fixture M, P03.merge |
| M-B5 | `union_on_cycle` | `test_m_b5_union_is_not_row_1` | yes | **native**, values compared with the README: f1_m: fixture M, P03.merge |
| N-1 | `merge` | `test_n_1_no_common_cycle` | yes | **native**, values compared with the README: f1_groups: case "N-1 no common cycle", exit 0 |
| N-12 | `union_on_cycle` | `test_n_12_uniform_union`, `test_05_prop_6_1_union_and_when_it_is_uniform` | yes | **native**, values compared with the README: f1_groups: case "N-12 uniform union", exit 0 |
| M-0 | `merge` | `test_m_0_common_origin` | yes | **native**, values compared with the README: f1_groups: case "M-0", exit 0 |

## 8. Limits and review

- A union with m′ + n′ above 10,000 is an unsupported size (exit 2), not a mathematical absence.
- Dependencies: PROJECT-01 core, PROJECT-02 core 1.0.0; `machine_component` 1.0.0; the accepted exchange, runner, and sorter
- Independent review: ChatGPT recommended the acceptance of this component in its review of Assignment 81
- Author's decision: **accepted** on 2027-01-01, within the reviewed functional scope and the limits above
- Commits: authorized in Assignments 80 and 82. Publication of the source on GitHub: done in Assignment 82, commit `74563fc44241837c67680a9398f4195b74182698`. The program is not published as a file, and there is no tag
