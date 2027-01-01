# Corrections of Assignments 65 to 69: requirements

**Status: Assignment 70. Design by Claude, 2026-12-31. The Author accepted ChatGPT's review of Assignments 65 to 69 and authorized this correction. Not reviewed, not accepted.** It contains no mathematics. It replaces the named parts of `../p01_call_protection_design/` and `../coordinator_completion_design/`, which stay as they were.

| ID | Requirement | Finding | Source |
|---|---|---|---|
| E70.1 | The identity of a run is taken from the operator's configuration **before** the run is opened: case, time limit, work root, section root, anchor, held pair. It is immutable. Everything opened or bound later is compared with it before any write | D66-01 | README §F.2.6 E-B.4, E-E.1 |
| E70.2 | The digest of the approved call is made from constants and the admitted work root, not taken from the opened run | D66-01 | E-E.1, E-E.7 |
| E70.3 | Every field of the evidence comes from the admitted identity or is complete before the last binding check. A change after that check reaches nothing that is returned, and causes no crash | D66-02 | E-B.4; P10.V1 |
| E70.4 | A change of the held case, request digest, or whole binding before the last check is refused | D66-02 | the same |
| E70.5 | The opening check of the program gets its own call record. The record that is kept is never given to the runner. Each record is compared before and after each use | D66-03 | E-E.1, E-E.7 |
| E70.6 | The command writes only into a folder that is proved safe first. Otherwise it gives a message, exit 1, and writes nothing, also when the input or the configuration is wrong | D68-01 | E-B.2, E-A.3, E-C |
| E70.7 | Publishing a file never replaces one, on any system | D68-01 | E-B.2 |
| E70.8 | A verification result is accepted only from a process that ended with 0, gave a well-formed answer, and named every expected test exactly once | D68-02 | §F.6 rule 3; §F.7 |
| E70.9 | Passed, skipped, expected failure, unexpected success, failed, and not run are six different outcomes. Only passed counts as passed. A skipped test or an expected failure leaves the gate pending | D68-02 | `../design/PROGRESSIVE_VERIFICATION.md` 6 |
| E70.10 | The gate record has the identity of the source, every test with its outcome, the recorded native evidence, pending edges, and known gaps. Evidence is checked, never produced | O68-01 | the same |
| E70.11 | A producer header of PROJECT-10's report is designed. Nothing is invented | D68-03 | E-D.5; see `REPORT_PRODUCER_PROPOSAL.md` |

PROJECT-01, `machine_exchange`, `machine_runner`, and `machine_sorter` do not change. No expected mathematical answer changes. The approved program is not started.
