# The full machine — completion checklist

**Status: candidate of Assignments 77 to 79, not accepted.** It continues [`../project10_integration/COMPLETION_CHECKLIST.md`](../project10_integration/COMPLETION_CHECKLIST.md), which describes the accepted coordinator with PROJECT-01 and is not changed.

| State | Meaning |
|---|---|
| **native** | seen with the built candidate programs, and tested |
| **stand-in** | tested with the components in one process. Not native evidence |
| **done** | exists and is tested; no program is involved |
| **open** | needs acceptance, another computer, or a decision |

## 1. README §C, PROJECT-10

| Requirement | State |
|---|---|
| Dependencies 01–09 accepted | **open**: only PROJECT-01 is |
| Inspectable result with assumptions and limitations | **native** |
| Component contracts still hold | **native**: each component checks its own P0x.V before it answers, and the machine checks X.V1 to X.V4 |
| Input provenance retained | **native**: every row that came over an edge names its run, document, and key |
| No empirical inference | **done**: limitations L1 to L11 of every report |
| 4/3 merger · offset failure · prime total with a non-affine ending · staircase refinement · outcome and shape independence | **native**: fixture `Other` · N-1 · N-8 · group `shape` of the direct runs · E2, E3 |
| Expected results derived by hand | **done**: `master_example/expected.py`, the `EXPECTED_RESULTS.md` files |
| Interface, limits, regression | **done** |
| Source and evidence reviewed; the Author accepts | **open** |

## 2. §F.2.6, separate programs

| Item | State |
|---|---|
| E-A.1, E-A.4 one program and manifest per project | **native**, as candidates. PROJECT-01 is the accepted release, unchanged |
| E-A.3 an accepted version is never overwritten | **done**: candidates are in a folder of their own |
| E-A.5 two backups of every accepted program | **open**: nothing is accepted, and no backup was allowed |
| E-B.1 to E-B.3 own process, fresh folder, output checked | **native** |
| E-B.4 failures are recorded as failures | **stand-in** for each execution status; **native** for a refused and for a missing or changed program |
| E-C exit 0, 1, 2 | **native**, components and machine |
| E-D.1 to E-D.6, with the producer header | **native**. Version 0.3.0 is a candidate version, not an accepted release |
| E-E call manifest and pins | **native**: changed byte, changed manifest, added file, missing file, and missing program were refused |
| E-F.2 fault tests | **done** |

## 3. §G.5.10

| Item | State |
|---|---|
| `MachineRequest`, `MachineReport`, command `machine` | **native** |
| StagePlan, StageRequirement, Stage, EdgeCheck, EdgeCheckItem, MachineStatus | **native** |
| Optional-dependency table | proceed and blocked **native**; not-run after a failure **native** with N-7; routing-error **stand-in** |
| A required input whose stage is blocked | **done**, built by hand: no plan of the fixtures has this case |
| P10.V1 to P10.V5 | **native**, and each is shown to fail on a damaged report |
| Contains no mathematics | **done** |

## 4. §G.6, the edges

I-01 to I-15 and I-17 to I-21 are **native**, each with the seven checks. I-16, every stage into the report, is **native**.

## 5. §F.6, the checkpoints

The values of A to F pass natively, and every earlier suite was run again. These are **not formal checkpoints**: rule 1 wants accepted and published components first, and rule 2 an independent review.

| Checkpoint | Values | Negative examples |
|---|---|---|
| A, after 02 | M-A1 to M-A4 | N-2, N-3 |
| B, after 04 | M-B1 to M-C5 | N-1, N-4, N-5a, N-5b, N-12 |
| C, after 06 | M-D1 to M-E4 | N-8 |
| D, after 08 | M-F1 to M-G5 | N-6, N-7, N-9, N-10, N-11 |
| E, after 09 | M-H1 to M-H4 | |
| F, after 10 | the whole report of M, E1 to E5, the twin, and `Other` | all |

## 6. §F.8

See [`../docs/CANDIDATE_79.md`](../docs/CANDIDATE_79.md). Criteria 1, 1a, 3, 4, and 5 are **open**.

## 7. Earlier observations

| ID | State |
|---|---|
| E-D.5, the producer header | solved here with a candidate version. The published coordinator has none and is not changed |
| O73-01, line endings of ten files | **open**. The full machine has its own files, all with LF |
| Windows refuses for a moment to delete or move a program | **open**, cause not proven. The accepted runner is not changed |
| P72-01 | closed by the Author as an exception |
| Designation 02 of the backups | **open**, not touched |
