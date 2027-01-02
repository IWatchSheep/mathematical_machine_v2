# PROJECT-02 completion record — Independent uniform column fitting

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). This record describes the accepted version.

## 1. Identity

- Project id: PROJECT-02
- Interface version and artifact version: 1.0.0. Schema `project02.io` 1.0.0
- Component directory: `project02_uniform_fitting/`
- Date of this record: 2027-01-01

## 2. Mathematics

- Governing sections: 06 §3; 02 §4; 02a K1, K2, K4; §C; §F.3; §F.5; §G.5.2
- Theorems the checks rely on: 02 Prop. 2, 3, Cor. 2.1, Remark 2.3. Derived again in [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md)
- Assumptions of §F.4: A3 and the non-overlap rule AR-2
- Engineering decisions: labeled in `design/REQUIREMENTS.md` and [`INTERFACE.md`](INTERFACE.md)
- Approved amendments that concern it, in `docs/AMENDMENTS_79.md`: none for this component
- Left open: Approximate fitting (O1) is open mathematics and not attempted.

## 3. Design

- Five documents in [`design/`](design/). They were written in the same assignment as the code; the code was not started from an approved design. The Author allowed this for Assignments 77 to 79
- The Author approved the amendments and accepted ChatGPT's reviews of Assignments 77 to 79, approved Assignment 81, and then accepted the component. The Author gave no separate approval of this design and accepted the reviewed component as a whole
- Flowchart and consistency comparison: these are Claude's. ChatGPT's own ones are in its reviews of Assignments 77 to 80, in the review archive
- Expected results: from README §F.5, §G.7, §G.8 and by hand. None was taken from the program

## 4. Interface

- [`INTERFACE.md`](INTERFACE.md), generated from the declaration `rules/p02.tables.txt`
- Files: `core.py` the mathematics, `verify.py` the checks P02.V, `component.py` rows in and out, `cli.py` the program, `demo.py` the example

## 5. Checks

- Requirement to test: [`TRACEABILITY.md`](TRACEABILITY.md)
- Command: `python -m unittest project02_uniform_fitting.tests.test_project02`
- Result: 34 tests ran twice, 0 skipped, all passed. CPython 3.15.2, Windows 11
- Independent oracle: described in [`design/EXPECTED_RESULTS.md`](design/EXPECTED_RESULTS.md)
- Mutation test of `core.py`, `component.py`, `verify.py`: 137 changed programs were noticed, 1 were not. Each of those is judged in `review/MUTATION_JUDGEMENT_78.md`, `_79.md`, and `_80.md`, which are in the review archive and not in the repository
- Failures kept in the record: `review/FAULTS_77.txt` to `review/FAULTS_80.txt` of the review archive
- ChatGPT ran the 1,511 tests of version 1.0.0, as it stood in Assignment 80, twice on Linux: 1,506 passed, 5 skipped, none failed, with the fingerprints of Windows. After the correction of the evidence checker in Assignment 81 it ran the 1,516 tests twice: 1,511 passed, 5 skipped, none failed, again with the fingerprints of Windows. A second Windows computer: not run

## 6. Program

- `project02.exe`, onedir, PyInstaller 6.22.3, CPython 3.15.2, 19 files. Not in Git
- SHA-256 of the program: `2c053efa679873d0ed10a919abd96de1448131647c5f793d356bb0d2de62c082`
- SHA-256 of `manifest.json`: `674a84883c13f2970a891a583e598df18645ac94e5d8a768cce450287c749cfd`
- Built from a fresh checkout of the local commit `787958b954e2736ca9a9e3817de21c45e539738b`, tree `d8cf8a59fb7832d778fb6220d4d98e7c0ecb66bf`. `source_commit` in the manifest is its OD-23-2 identity, the SHA-256 of the raw commit object: `bc447e245402fcfc1eb187a45cab9070c609286fd3e69ed2407800f8d78a1e97`
- Repeated from a second fresh checkout in another folder: every file and the manifest are byte for byte the same. `PYTHONHASHSEED=1`, `SOURCE_DATE_EPOCH=1798761600`, wheels and interpreter as locked
- Native runs: [`../master_example/evidence/`](../master_example/evidence/)

## 7. Requirements, code, tests, and native evidence

Read from [`../docs/EVIDENCE_LINKS_81.csv`](../docs/EVIDENCE_LINKS_81.csv). "Code ran" was measured: the named code unit was seen to run in the named tests, and these passed. It does not say that the tests notice every fault. *Native* means that the exit and the values or the refusal of this ID were compared with an expectation that does not come from the program. An error ID can have several forms; the evidence names the one that was seen. *Indirect* means that the program answered and the thing itself was not seen alone. None of this is a proof.

| ID | Code | Tests | Code ran in the tests | Native evidence |
|---|---|---|---|---|
| P02.V1 | `verify.v1` | `test_v1_is_about_the_request` | yes | checked inside each answer, **indirect**: 38 completed stages of P02 in 7 sets |
| P02.V2 | `verify.v2`, `verify.v3`, `verify.v4`, `verify.v5`, `verify.v6`, `verify.v7`, `verify.v8` | `test_each_check_accepts_the_answer_and_refuses_damage`, `test_v4_notices_a_width_that_is_not_the_coarsest`, `test_checks_accept_every_right_answer`, `test_v8_refuses_two_neighbouring_gap_blocks` | yes | checked inside each answer, **indirect**: 38 completed stages of P02 in 7 sets |
| P02.V3 | `verify.v2`, `verify.v3`, `verify.v4`, `verify.v5`, `verify.v6`, `verify.v7`, `verify.v8` | `test_each_check_accepts_the_answer_and_refuses_damage`, `test_v4_notices_a_width_that_is_not_the_coarsest`, `test_checks_accept_every_right_answer`, `test_v8_refuses_two_neighbouring_gap_blocks` | yes | checked inside each answer, **indirect**: 38 completed stages of P02 in 7 sets |
| P02.V4 | `verify.v2`, `verify.v3`, `verify.v4`, `verify.v5`, `verify.v6`, `verify.v7`, `verify.v8` | `test_each_check_accepts_the_answer_and_refuses_damage`, `test_v4_notices_a_width_that_is_not_the_coarsest`, `test_checks_accept_every_right_answer`, `test_v8_refuses_two_neighbouring_gap_blocks` | yes | checked inside each answer, **indirect**: 38 completed stages of P02 in 7 sets |
| P02.V5 | `verify.v2`, `verify.v3`, `verify.v4`, `verify.v5`, `verify.v6`, `verify.v7`, `verify.v8` | `test_each_check_accepts_the_answer_and_refuses_damage`, `test_v4_notices_a_width_that_is_not_the_coarsest`, `test_checks_accept_every_right_answer`, `test_v8_refuses_two_neighbouring_gap_blocks` | yes | checked inside each answer, **indirect**: 38 completed stages of P02 in 7 sets |
| P02.V6 | `verify.v2`, `verify.v3`, `verify.v4`, `verify.v5`, `verify.v6`, `verify.v7`, `verify.v8` | `test_each_check_accepts_the_answer_and_refuses_damage`, `test_v4_notices_a_width_that_is_not_the_coarsest`, `test_checks_accept_every_right_answer`, `test_v8_refuses_two_neighbouring_gap_blocks` | yes | checked inside each answer, **indirect**: 38 completed stages of P02 in 7 sets |
| P02.V7 | `verify.v2`, `verify.v3`, `verify.v4`, `verify.v5`, `verify.v6`, `verify.v7`, `verify.v8` | `test_each_check_accepts_the_answer_and_refuses_damage`, `test_v4_notices_a_width_that_is_not_the_coarsest`, `test_checks_accept_every_right_answer`, `test_v8_refuses_two_neighbouring_gap_blocks` | yes | checked inside each answer, **indirect**: 38 completed stages of P02 in 7 sets |
| P02.V8 | `verify.v2`, `verify.v3`, `verify.v4`, `verify.v5`, `verify.v6`, `verify.v7`, `verify.v8` | `test_each_check_accepts_the_answer_and_refuses_damage`, `test_v4_notices_a_width_that_is_not_the_coarsest`, `test_checks_accept_every_right_answer`, `test_v8_refuses_two_neighbouring_gap_blocks` | yes | checked inside each answer, **indirect**: 38 completed stages of P02 in 7 sets |
| P02.E1 | `RowData`, `component.py` | `test_e_malformed_requests`, `test_rejected_structures`, `test_refusals_name_their_reason` | yes | **native**, this case compared: g1_supplement: case "P02.E1 sound indices with a gap" |
| P02.E2 | `RowData`, `component.py` | `test_e_malformed_requests`, `test_rejected_structures`, `test_refusals_name_their_reason` | yes | **native**, this case compared: f1_groups: case "points not increasing", exit 2 |
| P02.N1 | `Unconstrained` | `test_n_2_unconstrained_is_an_answer` | yes | **native**, this case compared: f1_groups: case "N-2 empty and singleton", exit 0 |
| P02.E3 | `exact` | `test_n_3_float_is_refused_with_its_place`, `test_unsupported_numbers`, `test_integers_become_fractions` | yes | **native**, this case compared: f1_groups: case "N-3 a float", exit 2 |
| P02.OP.BOUNDARIES | `boundaries` | `test_m_a1_boundaries` | yes | command answered, **indirect**: P02.fit-rows completed 19 times |
| P02.OP.FIT | `fit` | `test_oracle_width_is_the_coarsest_over_many_sets` | yes | command answered, **indirect**: P02.fit-rows completed 19 times |
| P02.OP.INDEX | `Lattice.index_of` | `test_index_of_never_rounds` | yes | command answered, **indirect**: P02.fit-rows completed 19 times |
| P02.OP.SKELETON | `skeleton` | `test_m_a4_skeletons` | yes | command answered, **indirect**: P02.skeleton completed 19 times |
| M-A1 | `boundaries` | `test_m_a1_boundaries` | yes | **native**, values compared with the README: f1_m: fixture M, P02.fit-rows |
| M-A2 | `fit` | `test_m_a2_m_a3_lattices` | yes | **native**, values compared with the README: f1_m: fixture M, P02.fit-rows |
| M-A3 | `fit` | `test_m_a2_m_a3_lattices` | yes | **native**, values compared with the README: f1_m: fixture M, P02.fit-rows |
| M-A4 | `skeleton` | `test_m_a4_skeletons` | yes | **native**, values compared with the README: f1_m: fixture M, P02.skeleton |
| N-2 | `Unconstrained` | `test_n_2_unconstrained_is_an_answer`, `test_02_remark_2_3_degenerate_sets` | yes | **native**, values compared with the README: f1_groups: case "N-2 empty and singleton", exit 0 |
| N-3 | `exact` | `test_n_3_float_is_refused_with_its_place`, `test_unsupported_numbers`, `test_integers_become_fractions` | yes | **native**, values compared with the README: f1_groups: case "N-3 a float", exit 2 |

## 8. Limits and review

- Identifiers of at most 64 characters, because `<row_id>.<mode>` is one. A document has at most 1 MiB.
- Dependencies: PROJECT-01 core; `machine_component` 1.0.0; the accepted exchange, runner, and sorter
- Independent review: ChatGPT recommended the acceptance of this component in its review of Assignment 81
- Author's decision: **accepted** on 2027-01-01, within the reviewed functional scope and the limits above
- Commits: authorized in Assignments 80 and 82. Publication of the source on GitHub: done in Assignment 82, commit `74563fc44241837c67680a9398f4195b74182698`. The program is not published as a file, and there is no tag
