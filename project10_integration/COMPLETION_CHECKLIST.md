# PROJECT-10 master completion checklist

**Status: updated by Claude in Assignment 73, 2026-12-31. PROJECT-10 is not complete.** A passing test is not a proof.

The Author accepted ChatGPT's reviews of Assignments 65 to 72, the ten native results of Assignment 72, and the exception P72-01. See [`../docs/PROJECT_10_WITH_PROJECT_01.md`](../docs/PROJECT_10_WITH_PROJECT_01.md). Files named as `review/...` are in the review archives, not in Git.

**Four different questions.** "Present code" is the run code of Assignment 71, which Assignment 72 ran unchanged. Assignment 73 changed only the register of the evidence and documents.

| Operation | Recorded native evidence | That evidence accepted by the Author | Tests of the present code | Native with the present code |
|---|---|---|---|---|
| `count`, n = 1, 4, 6, 12 | yes: 39, 50, 69, and 72 | 39, 50, and 72 yes; 69 as historical evidence only | stand-ins | **yes**, 72, once each (n = 12 through the command) |
| `describe`, two cases | yes: 63, 69, and 72 | 63 and 72 yes; 69 as above | stand-ins | **yes**, 72, once each |
| `equal-partitions`, `refine`, `join-meet`, four cases | yes: 69 and 72 | 72 yes; 69 as above | stand-ins | **yes**, 72, once each |
| the command `machine` | yes: 72, launch 10, as a program of its own. Launches 9 to 14 of 69 called `command.main` inside the review script | 72 yes; 69 as above | stand-ins | **yes**, 72, one call |

One plan of each case ran with the present code, the complete or the restricted one. The other plan of each case has older native evidence and stand-in tests only.

**Why it is not complete.** §C lists "01–09 accepted" as PROJECT-10's dependencies. In this repository only PROJECT-01 exists. Every requirement that needs PROJECT-02 to PROJECT-09 is blocked. No stand-in was used to fill one of them.

| State | Meaning |
|---|---|
| **native** | seen with the accepted PROJECT-01 executable, and tested |
| **fixture** | tested with labeled test processes only. Not real integration |
| **done** | exists and is tested; no component is involved |
| **blocked** | cannot be done before the named projects are accepted |
| **reviewed** | implemented and tested with stand-ins. ChatGPT recommended technical acceptance, and the Author accepted that review |
| **pending** | a gate that is known and not yet met |

## 1. §C, the contract of PROJECT-10

| Requirement | State | Where |
|---|---|---|
| Dependencies 01–09 accepted | **blocked**, 02 to 09 | PROJECT-01 only |
| Inspectable result with assumptions and limitations | **native** for PROJECT-01's five commands; else **fixture** | `report`, `real_count` |
| Component contracts still hold | **native** for PROJECT-01 | nothing outside `project10_integration` changed |
| Input provenance retained | **native** for PROJECT-01; routed provenance **fixture** | store entries; `route_stage` |
| No empirical inference | **done** | the report states it in its limitations |
| The five edge cases: 4/3 merger, offset failure, prime total, staircase refinement, outcome and shape independence | **blocked**, 02 to 08 | the 4/3 example exists only as PROJECT-01's join and meet on 12 |
| Independent expected results derived by hand | **native** for ten cases; the rest **blocked** | `EXPECTED_RESULTS.md` of each design |
| Complete regression suite | exists and runs without a failure; a skipped test or a skipped ending keeps it **pending** | `verify_complete` |
| Documented interface | **done** | `INTERFACE.md` |
| Standalone demonstration | **fixture** | `demo.py` |
| Limitations recorded | **done** | section 9 |
| Source and evidence reviewed; Author accepts | open | ChatGPT; the Author |

## 2. §F.2.6, process isolation

| Item | State | Where |
|---|---|---|
| E-A.1, E-A.4 frozen artifact and manifest per project | **native** for PROJECT-01, **blocked** for 02 to 09; none for PROJECT-10, see section 8 | `real_pins` |
| E-A.3 an accepted version is never overwritten | **native** | the whole version folder is checked before and after every run |
| E-A.5 two backups of every accepted artifact | PROJECT-01: earlier assignments. Not touched here | |
| E-B.1 separate process, fresh folder | **native** | INFRA-02 |
| E-B.2 temporary name; no older output | **native** in INFRA-02. For PROJECT-10's own output **native**, one run, and **reviewed**, D68-01 | `command` |
| E-B.3 output checked before use | **native** | `output_problem`, STORE |
| E-B.4 failures recorded as reliability failures | **fixture** and recorder; no native crash was provoked | `Failures` tests |
| E-C exit codes | **native** for PROJECT-01's 0; 0, 1, and 2 of PROJECT-10's command **reviewed**; only 0 was seen natively, in Assignment 72 as the exit code of the process | `command` |
| E-D.1 to E-D.4, E-D.6 exact exchange | **native** | INFRA-01 |
| E-D.5 every output names component, versions, and input digests | **native** for component results. PROJECT-10's own report has no such header: **pending**. The Author chose option A: it waits for an accepted PROJECT-10 artifact. Deferred, not waived | |
| E-E.1 to E-E.3, E-E.5, E-E.7 call manifest | **native** | Assignments 65 and 66 |
| E-F.2 fault tests | **fixture** and recorder | the test groups; `MUTATION_71B` |

## 3. §G.5.10, the command and its rows

| Item | State | Where |
|---|---|---|
| `MachineRequest`, `MachineReport` | **native** for PROJECT-01, else **fixture** | `coordinator` |
| Command `machine` | **reviewed**, and **native** for one input: one run as a program of its own in Assignment 72. Six native calls of `command.main` in Assignment 69 | `command` |
| StagePlan, StageRequirement, Stage, MachineStatus | **native** for plans without edges; with edges **fixture** | `schedule`, `report` |
| Optional-dependency table, all five rows | **fixture** | T04 to T09, T24 to T26 |
| EdgeCheck, EdgeCheckItem, seven checks | **fixture** | T03, T08 to T10, 17A |
| OP.SCHEDULE, OP.RUN | **native** | |
| OP.BUILD-INPUT from published rows, OP.CHECK-EDGE | **fixture**; with real rows **blocked** | `route_stage` |
| F. a failed stage; exit 0 with the report; exit 1 for a broken configuration | **reviewed**. Only exit 0 was seen natively | `Command` tests |
| G. runs 01–09; contains no mathematics | 01 **native**, 02 to 09 **blocked**; no mathematics **done** | |

## 4. Acceptance conditions of the accepted design

| ID | State |
|---|---|
| P10.V1, V6, V7, V8, V13, V14, V15, V16 | **native** |
| P10.V2, V3, V4 for edges, V11, V12 | **fixture**. V4 for stages without a run: **native** |
| P10.V5, V9, V10 | **done** |
| P10.C1 | met except review and acceptance |
| P10.C2 (§F.8) | **blocked** |

ED-1 to ED-27 are implemented as accepted, with two changes: ED-3 "no CLI" is replaced by the command (approved by the Author's acceptance of ChatGPT's review; the code is **reviewed**), and ED-16 is no longer "design only".

## 5. PROJECT-01 through PROJECT-10

| Command | Cases | State |
|---|---|---|
| `count` | n = 1, 4, 6, 12 | **native**, accepted; run again in Assignments 69 and 72 |
| `describe` | `n4_cut2`, `comp_31` | **native**, Assignment 63; run again in Assignments 69 and 72 |
| `equal-partitions` | `equal_n6`, `equal_n4_d3` | **native**, Assignments 69 and 72 |
| `refine` | `refine_n4` | **native**, Assignments 69 and 72 |
| `join-meet` | `joinmeet_n12` | **native**, Assignments 69 and 72 |

Only these ten inputs are approved. They show nothing about others.

## 6. §G.6, the DATA edges

| Edges | State |
|---|---|
| I-01 to I-15, I-17 to I-21 | **blocked**. Each needs at least one of PROJECT-02 to PROJECT-09. I-20 needs PROJECT-09 |
| I-16, every stage into the report | **native** for PROJECT-01, else **fixture** |

## 7. §G.4.4.14 deferred obligations, §F.6, §F.7

| Item | State |
|---|---|
| CR-16, F-7, F-18 StagePlan binding and coverage | **done** |
| CR-17 a home for the trusted ledger head | **done**: anchor, and the pair the operator holds |
| CR-18 container of PROJECT-10 | **done**; containers of 02 to 09 **blocked** |
| CR-19 a new kind of rule | none was needed |
| Real later-project routing, S.V1, complete master fixture | **blocked** |
| Checkpoints A to F | **blocked**: A needs 02, B 04, C 06, D 08, E 09, F all |
| §F.7 failures kept and explained | **done**: `review/FAULTS_65.txt`, `FAULTS_70.txt`, `FAULTS_71.txt`, `FAULTS_72.txt`, and the failed records |

## 8. §F.8 final acceptance

| Item | State |
|---|---|
| 1 ten components accepted and published | **blocked** |
| 1a an executable of every component; the master example through PROJECT-10's | **blocked**. No PROJECT-10 executable was built: it could not meet this item before the others exist |
| 2 every interface of §F.3 | PROJECT-01 only |
| 3 checkpoints; 4 values of §F.5.2 and §F.5.3 | **blocked** |
| 5 the suite in repeated processes on two environments | for Assignment 69: Windows 11, CPython 3.15.2, and ChatGPT's Linux, CPython 3.12.16. Assignment 70: Windows complete; on Linux ChatGPT found all 952 tests and stopped the run at D70-03. Assignment 71: Windows, and ChatGPT's Linux, 1,039 tests, 1,034 passed, 5 skipped. Assignment 72: the same code, the same results on both. Assignment 73: Windows only until ChatGPT's review |
| 6 assumptions and limitations in every report | **done** |
| 7, 8, 9 the statements of scope | **done**, next line |

No empirical conclusion about music, emotion, or stories is drawn. No new result about the Riemann hypothesis is claimed. Completing the abstract machine is not completing an audio, visual, or storytelling system.

## 9. Observations and limits

| ID | State |
|---|---|
| O61A-1, O64-1, O64-2, O64A-1, L1, L4 | closed by Assignments 65, 66, 70, and 71. ChatGPT recommended technical acceptance of the corrections of 65 to 71, and the Author accepted that review |
| D66-01 to D66-03, D68-01, D68-02, O68-01 | ChatGPT found the reported faults corrected. The rest of the same boundaries is D70-01 and D70-02 |
| D70-01 a malformed opening crashed | corrected in Assignment 71, confirmed by ChatGPT |
| D70-02 a skipped ending of a class counted as a pass | corrected in Assignment 71, confirmed by ChatGPT |
| D70-03 the system identity started a process on Linux | corrected in Assignment 71, confirmed by ChatGPT on Linux |
| Windows now and then refuses to delete a test program after `machine_runner`'s class `Process` | **open**. Seen in Assignments 61, 64, 70, and in 2 of 172 runs of a probe. A moment later the file can be deleted, and no test process is left. The cause is not established. `machine_runner` is accepted and unchanged. `review/CLEANUP_PROBE_71_1.txt` |
| L2 a change after the last check | cannot reach the report or the evidence, because both are complete before it. ChatGPT had shown that this was not true before Assignment 70. That it is not noticed is a trust assumption |
| L3 whoever can change the code, the constants, or private objects | a trust assumption (§F.2.6 E-E.6) |
| One coordinator for each store, one thread | a trust assumption (ED-27) |
| Power loss | not claimed (§G.4.4.14) |
| P72-01 part of a rehearsal was done after the launches | accepted by the Author as an exception. [`../docs/NONCONFORMANCE_P72_01.md`](../docs/NONCONFORMANCE_P72_01.md) |
| O73-01 in a clean checkout the digest of the run code is another one, because ten files have other line endings there than in the working copy that ran | **open**. The program text is the same. The verification then reports a gap and stays pending. See [`../docs/PROJECT_10_WITH_PROJECT_01.md`](../docs/PROJECT_10_WITH_PROJECT_01.md) |
| PROJECT-10's report has no producer header (E-D.5) | **pending**, D68-03, option A of the Author |
| Another Windows computer | not tested |
| Linux | ChatGPT ran the complete suite there for Assignments 65 to 69, 71, and 72. Claude has no Linux |
| Thirteen tests skipped on this computer | they need links or POSIX. Not passes |
