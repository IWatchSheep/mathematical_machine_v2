# The candidate of Assignment 77: PROJECT-02 to PROJECT-09, and the full machine

**Replaced on 2027-01-01 by [`CANDIDATE_78.md`](CANDIDATE_78.md).** ChatGPT returned this version with six blocking findings. The text below describes version 0.1.0 as it was handed over.

**Status, 2027-01-01: local candidates, version 0.1.0. Not reviewed by ChatGPT, not accepted by the Author, not published.** Nothing here changes the accepted parts: PROJECT-01, the exchange, the runner, the sorter, and PROJECT-10 with PROJECT-01.

## What exists

| Part | Folder | Commands |
|---|---|---|
| PROJECT-02, uniform columns of one row | [`project02_uniform_fitting/`](../project02_uniform_fitting/) | `fit-rows`, `fit-set`, `skeleton` |
| PROJECT-03, common columns and cycles | [`project03_subdivisions_cycles/`](../project03_subdivisions_cycles/) | `merge` |
| PROJECT-04, Row 1 | [`project04_row1/`](../project04_row1/) | `row1` |
| PROJECT-05, polygon and staircase | [`project05_trajectories/`](../project05_trajectories/) | `trajectory`, `refine`, `census` |
| PROJECT-06, divisibility | [`project06_divisibility/`](../project06_divisibility/) | `arithmetic` |
| PROJECT-07, journeys | [`project07_journeys/`](../project07_journeys/) | `journey` |
| PROJECT-08, outcomes and catalogue logic | [`project08_outcomes_logic/`](../project08_outcomes_logic/) | `outcome`, `catalogue` |
| PROJECT-09, common representations | [`project09_common_language/`](../project09_common_language/) | `project`, `correspond`, `losses` |
| PROJECT-10, the full machine | [`project10_full_machine/`](../project10_full_machine/) | `plan`, `machine` |
| Shared request handling | [`machine_component/`](../machine_component/) | — |
| The master example and the native records | [`master_example/`](../master_example/) | — |
| The build recipe | [`packaging_candidates/build.py`](../packaging_candidates/build.py) | — |
| Every test in fresh processes | [`run_all_checks.py`](../run_all_checks.py) | — |

Each project has its own design documents, interface, traceability, completion record, and checklist. [`TRACEABILITY_77.csv`](TRACEABILITY_77.csv) has one line for each ID of the architecture.

## How it was checked

1. By hand-derived values of README §F.5, §G.7, and §G.8, and by a second construction in each project.
2. By damaging results and programs. Each check P0x.V must refuse wrong rows, and changed copies of the code must fail a test.
3. By the built programs. All fixtures ran through `project10.exe`, which started the candidate programs and the accepted `project01.exe`. Records: [`master_example/evidence/`](../master_example/evidence/).

A passing test is not a proof. The proofs used are written in each `design/REQUIREMENTS.md` and need independent review.

## README §F.8, final acceptance

| Criterion | State |
|---|---|
| 1 ten components accepted and published | **Not met.** Eight are candidates |
| 1a an accepted, frozen program of every component; the master example through PROJECT-10's program | Candidates are built, and the master example runs end to end through `project10.exe`. **Not accepted, not frozen** |
| 2 every interface of §F.3 | Implemented as §G.5 states them. One optional input of §F.3, height samples H₁, has no field in §G.5.5 and is not offered |
| 3 checkpoints A to F passed, with records | The values pass natively. Rule 1 of §F.6 wants accepted components first, so they are **not formal checkpoint records** |
| 4 every expected value reproduced, and verified by ChatGPT | Reproduced. **ChatGPT's verification is open** |
| 5 `run_all_checks.py` in repeated processes on two environments | One environment, Windows 11. **The second is open** |
| 6 every report names A1 to A6 and the limitations | Met |
| 7 no empirical conclusion | Met |
| 8 no claim about the Riemann hypothesis | Met |
| 9 the statement of scope | The next paragraph |

**Completing the abstract machine is not completing an audio, visual, or storytelling system.** No conclusion about music, emotion, or stories is drawn, and no new result about the Riemann hypothesis is claimed. Outcome and valence are supplied data.

## Decisions for the Author

1. Acceptance of the designs, which were written together with the code.
2. PROJECT-01's accepted program takes n = 1, 4, 6, and 12 only. So the comparison of PROJECT-09 with PROJECT-01 is limited to these n in the full machine. Extending it needs a new reviewed PROJECT-01 release.
3. The columns and tables added to §G.5. They are marked in the `CONSISTENCY.md` files.
4. The two readings of the README marked **interpretation**: steps after the first arrival have no phase, and P09.V4 is a test and not a demand on every request.
5. Whether the optional heights H₁ are wanted.
6. Commit, release version, accepted build, and backup.

## Known limits

- The dates, versions, and digests in the manifests are those of an uncommitted working tree.
- The assembled requests of the full machine are sorted under the writer kind `fixture` (L6 in every report).
- O73-01, the line endings of ten files of the published coordinator, is unchanged and open. New files have LF line endings.
- Windows sometimes refuses for a moment to move or delete a program that was just written or run. The cause is not proven. The build tries again; the accepted runner is unchanged.
- The programs are not a security sandbox.
