# PROJECT-02 completion record — Independent uniform column fitting

**Status: candidate of Assignments 77 to 79, not accepted.** This record is not an acceptance. Sections 3 and 7 have no approval yet.

## 1. Identity

- Project id: PROJECT-02
- Interface version: 0.3.0, a candidate version
- Component directory: `project02_uniform_fitting/`
- Date of this record: 2027-01-01

## 2. Mathematics

- Governing sections: 06 §3; 02 §4; 02a K1, K2, K4; §C; §F.3; §F.5; §G.5.2
- Theorems the checks rely on: 02 Prop. 2, 3, Cor. 2.1, Remark 2.3. Derived again in [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md)
- Assumptions of §F.4: A3 and the non-overlap rule AR-2
- Engineering decisions: labeled in `design/REQUIREMENTS.md` and [`INTERFACE.md`](INTERFACE.md)
- Left open: Approximate fitting (O1) is open mathematics and not attempted.

## 3. Design

- Five documents in [`design/`](design/). They were written in the same assignment as the code; the code was not started from an approved design. The Author allowed this for Assignments 77 to 79
- The Author's design approval: **none yet**
- Flowchart and consistency comparison: these are Claude's. ChatGPT's own ones are in its reviews of Assignments 77 and 78, in the review archive
- Expected results: from README §F.5, §G.7, §G.8 and by hand. None was taken from the program

## 4. Interface

- [`INTERFACE.md`](INTERFACE.md), generated from the declaration `rules/p02.tables.txt`
- Files: `core.py` the mathematics, `verify.py` the checks P02.V, `component.py` rows in and out, `cli.py` the program, `demo.py` the example

## 5. Checks

- Requirement to test: [`TRACEABILITY.md`](TRACEABILITY.md)
- Command: `python -m unittest project02_uniform_fitting.tests.test_project02`
- Result: 34 tests ran, 0 skipped, all passed. CPython 3.15.2, Windows 11
- Independent oracle: described in [`design/EXPECTED_RESULTS.md`](design/EXPECTED_RESULTS.md)
- Mutation test of `core.py`, `component.py`, `verify.py`: 137 changed programs were noticed, 1 were not. The record judges each of those in `review/MUTATION_JUDGEMENT_78.md` and `review/MUTATION_JUDGEMENT_79.md`, which are in the review archive and not in the repository
- Failures kept in the record: `review/FAULTS_77.txt`, `review/FAULTS_78.txt`, and `review/FAULTS_79.txt` of the review archive
- Not run: Linux, a second Windows computer

## 6. Program

- `project02.exe`, onedir, PyInstaller 6.22.3, CPython 3.15.2, 19 files. Not in Git
- SHA-256 of the program: `8e29db64d3daf55c1c3afd27a2f94c5a34eafc47e0f0cc1ddf34304e6ea51b25`
- SHA-256 of `manifest.json`: `372f11299e964b35f435aeb48d91bd06a3469a44f4b19b904f4f7bb62059e8fb`
- `source_commit` in the manifest is a digest of the source files, because nothing is committed. An accepted release needs a build from a commit
- Native runs: [`../master_example/evidence/`](../master_example/evidence/)

## 7. Limits and review

- Identifiers of at most 64 characters, because `<row_id>.<mode>` is one. A document has at most 1 MiB.
- Dependencies: PROJECT-01 core; `machine_component` 0.3.0; the accepted exchange, runner, and sorter
- Independent review: **open**
- Author's decision: **open**
- Authorized commit: **none**
