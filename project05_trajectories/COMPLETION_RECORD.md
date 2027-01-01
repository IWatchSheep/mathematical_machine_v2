# PROJECT-05 completion record — Polygon and staircase trajectories

**Status: candidate of Assignments 77 to 79, not accepted.** This record is not an acceptance. Sections 3 and 7 have no approval yet.

## 1. Identity

- Project id: PROJECT-05
- Interface version: 0.3.0, a candidate version
- Component directory: `project05_trajectories/`
- Date of this record: 2027-01-01

## 2. Mathematics

- Governing sections: 06 §4; 02 §10; 02a K6, K6a; §C; §F.3; §F.5; §G.5.5
- Theorems the checks rely on: 02 Prop. 13, 14; 03 Prop. 5.4; 02a K6a. Derived again in [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md)
- Assumptions of §F.4: A5
- Engineering decisions: labeled in `design/REQUIREMENTS.md` and [`INTERFACE.md`](INTERFACE.md)
- Left open: Whether polygon or staircase is the meaningful curve is open (A5). The optional height samples H₁ of §F.3 are not offered.

## 3. Design

- Five documents in [`design/`](design/). They were written in the same assignment as the code; the code was not started from an approved design. The Author allowed this for Assignments 77 to 79
- The Author's design approval: **none yet**
- Flowchart and consistency comparison: these are Claude's. ChatGPT's own ones are in its reviews of Assignments 77 and 78, in the review archive
- Expected results: from README §F.5, §G.7, §G.8 and by hand. None was taken from the program

## 4. Interface

- [`INTERFACE.md`](INTERFACE.md), generated from the declaration `rules/p05.tables.txt`
- Files: `core.py` the mathematics, `verify.py` the checks P05.V, `component.py` rows in and out, `cli.py` the program, `demo.py` the example

## 5. Checks

- Requirement to test: [`TRACEABILITY.md`](TRACEABILITY.md)
- Command: `python -m unittest project05_trajectories.tests.test_project05`
- Result: 22 tests ran, 0 skipped, all passed. CPython 3.15.2, Windows 11
- Independent oracle: described in [`design/EXPECTED_RESULTS.md`](design/EXPECTED_RESULTS.md)
- Mutation test of `core.py`, `component.py`, `verify.py`: 190 changed programs were noticed, 2 were not. The record judges each of those in `review/MUTATION_JUDGEMENT_78.md` and `review/MUTATION_JUDGEMENT_79.md`, which are in the review archive and not in the repository
- Failures kept in the record: `review/FAULTS_77.txt`, `review/FAULTS_78.txt`, and `review/FAULTS_79.txt` of the review archive
- Not run: Linux, a second Windows computer

## 6. Program

- `project05.exe`, onedir, PyInstaller 6.22.3, CPython 3.15.2, 19 files. Not in Git
- SHA-256 of the program: `138fe7f2314f38faf15610db177e0fab37b7aac56817da778bd23f91c5a84e61`
- SHA-256 of `manifest.json`: `1f5d380d1120ad32d93a6ac513830d95613132ef0bfb4caa4e911af0fadf4111`
- `source_commit` in the manifest is a digest of the source files, because nothing is committed. An accepted release needs a build from a commit
- Native runs: [`../master_example/evidence/`](../master_example/evidence/)

## 7. Limits and review

- A curve of at most 2,000 columns; a census of n up to 16, because it enumerates 2^(n−1) structures.
- Dependencies: PROJECT-01 core; `machine_component` 0.3.0; the accepted exchange, runner, and sorter
- Independent review: **open**
- Author's decision: **open**
- Authorized commit: **none**
