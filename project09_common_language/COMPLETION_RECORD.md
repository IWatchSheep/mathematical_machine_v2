# PROJECT-09 completion record — Common mathematical representations

**Status: candidate of Assignments 77 to 79, not accepted.** This record is not an acceptance. Sections 3 and 7 have no approval yet.

## 1. Identity

- Project id: PROJECT-09
- Interface version: 0.3.0, a candidate version
- Component directory: `project09_common_language/`
- Date of this record: 2027-01-01

## 2. Mathematics

- Governing sections: 06 §8, §9; 05; 05a P6-P9; §C; §F.3; §F.5; §G.5.9
- Theorems the checks rely on: 05 Bij. 2.1, 3.1, 4.1, 6.2, 7.1, Prop. 13.1. Derived again in [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md)
- Assumptions of §F.4: the ones of its inputs
- Engineering decisions: labeled in `design/REQUIREMENTS.md` and [`INTERFACE.md`](INTERFACE.md)
- Left open: P09.V4 is tested for M and its twin, and not demanded of every request: approved amendment AM-78-02 in `docs/AMENDMENTS_79.md`.

## 3. Design

- Five documents in [`design/`](design/). They were written in the same assignment as the code; the code was not started from an approved design. The Author allowed this for Assignments 77 to 79
- The Author's design approval: **none yet**
- Flowchart and consistency comparison: these are Claude's. ChatGPT's own ones are in its reviews of Assignments 77 and 78, in the review archive
- Expected results: from README §F.5, §G.7, §G.8 and by hand. None was taken from the program

## 4. Interface

- [`INTERFACE.md`](INTERFACE.md), generated from the declaration `rules/p09.tables.txt`
- Files: `core.py` the mathematics, `verify.py` the checks P09.V, `component.py` rows in and out, `cli.py` the program, `demo.py` the example

## 5. Checks

- Requirement to test: [`TRACEABILITY.md`](TRACEABILITY.md)
- Command: `python -m unittest project09_common_language.tests.test_project09`
- Result: 35 tests ran, 0 skipped, all passed. CPython 3.15.2, Windows 11
- Independent oracle: described in [`design/EXPECTED_RESULTS.md`](design/EXPECTED_RESULTS.md)
- Mutation test of `core.py`, `component.py`, `verify.py`: 294 changed programs were noticed, 9 were not. The record judges each of those in `review/MUTATION_JUDGEMENT_78.md` and `review/MUTATION_JUDGEMENT_79.md`, which are in the review archive and not in the repository
- Failures kept in the record: `review/FAULTS_77.txt`, `review/FAULTS_78.txt`, and `review/FAULTS_79.txt` of the review archive
- Not run: Linux, a second Windows computer

## 6. Program

- `project09.exe`, onedir, PyInstaller 6.22.3, CPython 3.15.2, 19 files. Not in Git
- SHA-256 of the program: `9210a6bd65433edae4115a1668f01a8d6b52d5495baaba9c7ad654c307fb1f7a`
- SHA-256 of `manifest.json`: `f6fbdc54891eb4d844f53ef92dee03751ddf4b4e52c2d11c3a6b51fc1ad18476`
- `source_commit` in the manifest is a digest of the source files, because nothing is committed. An accepted release needs a build from a commit
- Native runs: [`../master_example/evidence/`](../master_example/evidence/)

## 7. Limits and review

- `correspond` for n up to 16. `losses` for exactly two fixtures with a completed and evaluated episode. A fixture identifier has at most 49 characters with a union and 51 without. Two identifiers together have at most 63 for `losses`.
- Dependencies: PROJECT-01 core; `machine_component` 0.3.0; the accepted exchange, runner, and sorter
- Independent review: **open**
- Author's decision: **open**
- Authorized commit: **none**
