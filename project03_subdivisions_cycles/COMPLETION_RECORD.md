# PROJECT-03 completion record — Common subdivisions and cycles

**Status: candidate of Assignments 77 to 79, not accepted.** This record is not an acceptance. Sections 3 and 7 have no approval yet.

## 1. Identity

- Project id: PROJECT-03
- Interface version: 0.3.0, a candidate version
- Component directory: `project03_subdivisions_cycles/`
- Date of this record: 2027-01-01

## 2. Mathematics

- Governing sections: 06 §3, §8; 02 §§6-7; 05 §6; §C; §F.3; §F.5; §G.5.3
- Theorems the checks rely on: 02 Prop. 7, 8, 9, 10.1; 03 Prop. 8.2; 05 Prop. 6.1. Derived again in [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md)
- Assumptions of §F.4: A2
- Engineering decisions: labeled in `design/REQUIREMENTS.md` and [`INTERFACE.md`](INTERFACE.md)
- Left open: A2, which lattice Row 1 takes, is an assumption of §F.4.

## 3. Design

- Five documents in [`design/`](design/). They were written in the same assignment as the code; the code was not started from an approved design. The Author allowed this for Assignments 77 to 79
- The Author's design approval: **none yet**
- Flowchart and consistency comparison: these are Claude's. ChatGPT's own ones are in its reviews of Assignments 77 and 78, in the review archive
- Expected results: from README §F.5, §G.7, §G.8 and by hand. None was taken from the program

## 4. Interface

- [`INTERFACE.md`](INTERFACE.md), generated from the declaration `rules/p03.tables.txt`
- Files: `core.py` the mathematics, `verify.py` the checks P03.V, `component.py` rows in and out, `cli.py` the program, `demo.py` the example

## 5. Checks

- Requirement to test: [`TRACEABILITY.md`](TRACEABILITY.md)
- Command: `python -m unittest project03_subdivisions_cycles.tests.test_project03`
- Result: 23 tests ran, 0 skipped, all passed. CPython 3.15.2, Windows 11
- Independent oracle: described in [`design/EXPECTED_RESULTS.md`](design/EXPECTED_RESULTS.md)
- Mutation test of `core.py`, `component.py`, `verify.py`: 159 changed programs were noticed, 9 were not. The record judges each of those in `review/MUTATION_JUDGEMENT_78.md` and `review/MUTATION_JUDGEMENT_79.md`, which are in the review archive and not in the repository
- Failures kept in the record: `review/FAULTS_77.txt`, `review/FAULTS_78.txt`, and `review/FAULTS_79.txt` of the review archive
- Not run: Linux, a second Windows computer

## 6. Program

- `project03.exe`, onedir, PyInstaller 6.22.3, CPython 3.15.2, 19 files. Not in Git
- SHA-256 of the program: `9b8a59d5f7ade57521ea3b289b6b8f04048e5a575a020afa109ef4a42ac3d1f7`
- SHA-256 of `manifest.json`: `9c1015c8eb72a7d35138f03aa2bbda2ddbbbf95e20d29c0a9f3d2ce86fffa6f3`
- `source_commit` in the manifest is a digest of the source files, because nothing is committed. An accepted release needs a build from a commit
- Native runs: [`../master_example/evidence/`](../master_example/evidence/)

## 7. Limits and review

- A union with m′ + n′ above 10,000 is an unsupported size (exit 2), not a mathematical absence.
- Dependencies: PROJECT-01 core, PROJECT-02 core 0.3.0; `machine_component` 0.3.0; the accepted exchange, runner, and sorter
- Independent review: **open**
- Author's decision: **open**
- Authorized commit: **none**
