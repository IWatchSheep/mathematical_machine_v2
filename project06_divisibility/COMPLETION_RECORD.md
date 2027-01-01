# PROJECT-06 completion record — Divisibility and counting identities

**Status: candidate of Assignments 77 to 79, not accepted.** This record is not an acceptance. Sections 3 and 7 have no approval yet.

## 1. Identity

- Project id: PROJECT-06
- Interface version: 0.3.0, a candidate version
- Component directory: `project06_divisibility/`
- Date of this record: 2027-01-01

## 2. Mathematics

- Governing sections: 06 §5; 03 §§1-8; 03a; §C; §F.3; §F.5; §G.5.6
- Theorems the checks rely on: 03 Prop. 5.1, 8.3; 03a B1, B3; 04a M11. Derived again in [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md)
- Assumptions of §F.4: none
- Engineering decisions: labeled in `design/REQUIREMENTS.md` and [`INTERFACE.md`](INTERFACE.md)
- Left open: None.

## 3. Design

- Five documents in [`design/`](design/). They were written in the same assignment as the code; the code was not started from an approved design. The Author allowed this for Assignments 77 to 79
- The Author's design approval: **none yet**
- Flowchart and consistency comparison: these are Claude's. ChatGPT's own ones are in its reviews of Assignments 77 and 78, in the review archive
- Expected results: from README §F.5, §G.7, §G.8 and by hand. None was taken from the program

## 4. Interface

- [`INTERFACE.md`](INTERFACE.md), generated from the declaration `rules/p06.tables.txt`
- Files: `core.py` the mathematics, `verify.py` the checks P06.V, `component.py` rows in and out, `cli.py` the program, `demo.py` the example

## 5. Checks

- Requirement to test: [`TRACEABILITY.md`](TRACEABILITY.md)
- Command: `python -m unittest project06_divisibility.tests.test_project06`
- Result: 21 tests ran, 0 skipped, all passed. CPython 3.15.2, Windows 11
- Independent oracle: described in [`design/EXPECTED_RESULTS.md`](design/EXPECTED_RESULTS.md)
- Mutation test of `core.py`, `component.py`, `verify.py`: 157 changed programs were noticed, 10 were not. The record judges each of those in `review/MUTATION_JUDGEMENT_78.md` and `review/MUTATION_JUDGEMENT_79.md`, which are in the review archive and not in the repository
- Failures kept in the record: `review/FAULTS_77.txt`, `review/FAULTS_78.txt`, and `review/FAULTS_79.txt` of the review archive
- Not run: Linux, a second Windows computer

## 6. Program

- `project06.exe`, onedir, PyInstaller 6.22.3, CPython 3.15.2, 19 files. Not in Git
- SHA-256 of the program: `4cfa82d048bd44dc4960edb45435219b74e4f8fc57fc14580c3a148ec09ccfcd`
- SHA-256 of `manifest.json`: `4e659bec7bd36b4257814930b992d9d917a9e9ec1a5a9ac5eadee2907243d332`
- `source_commit` in the manifest is a digest of the source files, because nothing is committed. An accepted release needs a build from a commit
- Native runs: [`../master_example/evidence/`](../master_example/evidence/)

## 7. Limits and review

- Values up to 10¹² with at most 240 divisors. Trial division of a prime near 10¹² takes about a third of a second.
- Dependencies: none; `machine_component` 0.3.0; the accepted exchange, runner, and sorter
- Independent review: **open**
- Author's decision: **open**
- Authorized commit: **none**
