# PROJECT-06 completion record — Divisibility and counting identities

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). This record describes the accepted version.

## 1. Identity

- Project id: PROJECT-06
- Interface version and artifact version: 1.0.0. Schema `project06.io` 1.0.0
- Component directory: `project06_divisibility/`
- Date of this record: 2027-01-01

## 2. Mathematics

- Governing sections: 06 §5; 03 §§1-8; 03a; §C; §F.3; §F.5; §G.5.6
- Theorems the checks rely on: 03 Prop. 5.1, 8.3; 03a B1, B3; 04a M11. Derived again in [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md)
- Assumptions of §F.4: none
- Engineering decisions: labeled in `design/REQUIREMENTS.md` and [`INTERFACE.md`](INTERFACE.md)
- Approved amendments that concern it, in `docs/AMENDMENTS_79.md`: AM-78-04, the roles of an integer and the table `RowPair`
- Left open: None.

## 3. Design

- Five documents in [`design/`](design/). They were written in the same assignment as the code; the code was not started from an approved design. The Author allowed this for Assignments 77 to 79
- The Author approved the amendments and accepted ChatGPT's reviews of Assignments 77 to 79, approved Assignment 81, and then accepted the component. The Author gave no separate approval of this design and accepted the reviewed component as a whole
- Flowchart and consistency comparison: these are Claude's. ChatGPT's own ones are in its reviews of Assignments 77 to 80, in the review archive
- Expected results: from README §F.5, §G.7, §G.8 and by hand. None was taken from the program

## 4. Interface

- [`INTERFACE.md`](INTERFACE.md), generated from the declaration `rules/p06.tables.txt`
- Files: `core.py` the mathematics, `verify.py` the checks P06.V, `component.py` rows in and out, `cli.py` the program, `demo.py` the example

## 5. Checks

- Requirement to test: [`TRACEABILITY.md`](TRACEABILITY.md)
- Command: `python -m unittest project06_divisibility.tests.test_project06`
- Result: 21 tests ran twice, 0 skipped, all passed. CPython 3.15.2, Windows 11
- Independent oracle: described in [`design/EXPECTED_RESULTS.md`](design/EXPECTED_RESULTS.md)
- Mutation test of `core.py`, `component.py`, `verify.py`: 157 changed programs were noticed, 10 were not. Each of those is judged in `review/MUTATION_JUDGEMENT_78.md`, `_79.md`, and `_80.md`, which are in the review archive and not in the repository
- Failures kept in the record: `review/FAULTS_77.txt` to `review/FAULTS_80.txt` of the review archive
- ChatGPT ran the 1,511 tests of version 1.0.0, as it stood in Assignment 80, twice on Linux: 1,506 passed, 5 skipped, none failed, with the fingerprints of Windows. After the correction of the evidence checker in Assignment 81 it ran the 1,516 tests twice: 1,511 passed, 5 skipped, none failed, again with the fingerprints of Windows. A second Windows computer: not run

## 6. Program

- `project06.exe`, onedir, PyInstaller 6.22.3, CPython 3.15.2, 19 files. Not in Git
- SHA-256 of the program: `e44a8158d79d2c7b4806c1de4b02cd9b574ad642f852c1ff60f923181c915e47`
- SHA-256 of `manifest.json`: `37299869ec89984342c5163b433ff99e142942d6c1851c21cc90ac5bd13057d9`
- Built from a fresh checkout of the local commit `787958b954e2736ca9a9e3817de21c45e539738b`, tree `d8cf8a59fb7832d778fb6220d4d98e7c0ecb66bf`. `source_commit` in the manifest is its OD-23-2 identity, the SHA-256 of the raw commit object: `bc447e245402fcfc1eb187a45cab9070c609286fd3e69ed2407800f8d78a1e97`
- Repeated from a second fresh checkout in another folder: every file and the manifest are byte for byte the same. `PYTHONHASHSEED=1`, `SOURCE_DATE_EPOCH=1798761600`, wheels and interpreter as locked
- Native runs: [`../master_example/evidence/`](../master_example/evidence/)

## 7. Requirements, code, tests, and native evidence

Read from [`../docs/EVIDENCE_LINKS_81.csv`](../docs/EVIDENCE_LINKS_81.csv). "Code ran" was measured: the named code unit was seen to run in the named tests, and these passed. It does not say that the tests notice every fault. *Native* means that the exit and the values or the refusal of this ID were compared with an expectation that does not come from the program. An error ID can have several forms; the evidence names the one that was seen. *Indirect* means that the program answered and the thing itself was not seen alone. None of this is a proof.

| ID | Code | Tests | Code ran in the tests | Native evidence |
|---|---|---|---|---|
| P06.V1 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_refuse_a_false_prime_and_a_false_pair` | yes | checked inside each answer, **indirect**: 19 completed stages of P06 in 7 sets |
| P06.V2 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_refuse_a_false_prime_and_a_false_pair` | yes | checked inside each answer, **indirect**: 19 completed stages of P06 in 7 sets |
| P06.V3 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_refuse_a_false_prime_and_a_false_pair` | yes | checked inside each answer, **indirect**: 19 completed stages of P06 in 7 sets |
| P06.V4 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_refuse_a_false_prime_and_a_false_pair` | yes | checked inside each answer, **indirect**: 19 completed stages of P06 in 7 sets |
| P06.V5 | `verify.py` | `test_each_check_refuses_damage`, `test_checks_refuse_a_false_prime_and_a_false_pair` | yes | checked inside each answer, **indirect**: 19 completed stages of P06 in 7 sets |
| P06.V6 | `Arithmetic.factor_pairs`, `verify.py` | `test_v6_affine_structures_are_the_affine_census_of_project_05`, `test_each_check_refuses_damage`, `test_checks_refuse_a_false_prime_and_a_false_pair` | yes | checked inside each answer, **indirect**: 19 completed stages of P06 in 7 sets |
| P06.E1 | `positive` | `test_e_malformed`, `test_limits_and_types` | yes | **native**, this case compared: f1_groups: case "a value over the limit", exit 2 |
| P06.OP.ARITHMETIC | `analyse` | `test_every_value_up_to_600_by_direct_search` | yes | command answered, **indirect**: P06.arithmetic completed 19 times |
| M-E1 | `analyse` | `test_m_e1_six` | yes | **native**, values compared with the README: f1_m: fixture M, P06.arithmetic |
| M-E2 | `Arithmetic.factor_pairs` | `test_m_e2_affine_structures` | yes | **native**, values compared with the README: f1_m: fixture M, P06.arithmetic |
| M-E3 | `analyse` | `test_m_e3_twelve` | yes | **native**, values compared with the README: f1_m: fixture M, P06.arithmetic |
| M-E4 | `pair_check` | `test_m_e4_row_pair` | yes | **native**, values compared with the README: f1_m: fixture M, P06.arithmetic |

## 8. Limits and review

- Values up to 10¹² with at most 240 divisors. Trial division of a prime near 10¹² takes about a third of a second.
- Dependencies: none; `machine_component` 1.0.0; the accepted exchange, runner, and sorter
- Independent review: ChatGPT recommended the acceptance of this component in its review of Assignment 81
- Author's decision: **accepted** on 2027-01-01, within the reviewed functional scope and the limits above
- Commits: authorized in Assignments 80 and 82. Publication of the source on GitHub: done in Assignment 82, commit `74563fc44241837c67680a9398f4195b74182698`. The program is not published as a file, and there is no tag
