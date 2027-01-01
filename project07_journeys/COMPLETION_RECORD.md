# PROJECT-07 completion record — Main and terminal journeys

**Status: candidate of Assignments 77 to 79, not accepted.** This record is not an acceptance. Sections 3 and 7 have no approval yet.

## 1. Identity

- Project id: PROJECT-07
- Interface version: 0.3.0, a candidate version
- Component directory: `project07_journeys/`
- Date of this record: 2027-01-01

## 2. Mathematics

- Governing sections: 06 §7; 04 §§1-3; 04a; 05a P4, P7; §C; §F.3; §F.5; §G.5.7
- Theorems the checks rely on: 04a M1, M9; 05a P7. Derived again in [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md)
- Assumptions of §F.4: A3, A4
- Engineering decisions: labeled in `design/REQUIREMENTS.md` and [`INTERFACE.md`](INTERFACE.md)
- Left open: A step after the first arrival gets no phase: approved amendment AM-78-01 in `docs/AMENDMENTS_79.md`.

## 3. Design

- Five documents in [`design/`](design/). They were written in the same assignment as the code; the code was not started from an approved design. The Author allowed this for Assignments 77 to 79
- The Author's design approval: **none yet**
- Flowchart and consistency comparison: these are Claude's. ChatGPT's own ones are in its reviews of Assignments 77 and 78, in the review archive
- Expected results: from README §F.5, §G.7, §G.8 and by hand. None was taken from the program

## 4. Interface

- [`INTERFACE.md`](INTERFACE.md), generated from the declaration `rules/p07.tables.txt`
- Files: `core.py` the mathematics, `verify.py` the checks P07.V, `component.py` rows in and out, `cli.py` the program, `demo.py` the example

## 5. Checks

- Requirement to test: [`TRACEABILITY.md`](TRACEABILITY.md)
- Command: `python -m unittest project07_journeys.tests.test_project07`
- Result: 30 tests ran, 0 skipped, all passed. CPython 3.15.2, Windows 11
- Independent oracle: described in [`design/EXPECTED_RESULTS.md`](design/EXPECTED_RESULTS.md)
- Mutation test of `core.py`, `component.py`, `verify.py`: 262 changed programs were noticed, 5 were not. The record judges each of those in `review/MUTATION_JUDGEMENT_78.md` and `review/MUTATION_JUDGEMENT_79.md`, which are in the review archive and not in the repository
- Failures kept in the record: `review/FAULTS_77.txt`, `review/FAULTS_78.txt`, and `review/FAULTS_79.txt` of the review archive
- Not run: Linux, a second Windows computer

## 6. Program

- `project07.exe`, onedir, PyInstaller 6.22.3, CPython 3.15.2, 19 files. Not in Git
- SHA-256 of the program: `af7ec0e3ce8373d665d95ed58241f55d569470f1f8333afe906c4ff0fa9ba0f9`
- SHA-256 of `manifest.json`: `b34b8e56af3c135522da53cc8976f6dd599ae42a18307d75d43a00b831af1512`
- `source_commit` in the manifest is a digest of the source files, because nothing is committed. An accepted release needs a build from a commit
- Native runs: [`../master_example/evidence/`](../master_example/evidence/)

## 7. Limits and review

- None beyond the 1 MiB document.
- Dependencies: PROJECT-01 core; `machine_component` 0.3.0; the accepted exchange, runner, and sorter
- Independent review: **open**
- Author's decision: **open**
- Authorized commit: **none**
