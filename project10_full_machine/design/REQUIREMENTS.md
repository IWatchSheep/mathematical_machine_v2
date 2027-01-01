# The full machine — requirements

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

The full machine joins PROJECT-01 to PROJECT-09. The published coordinator of PROJECT-10 with PROJECT-01 in `project10_integration/` is not changed and not imported, except for its effect table of §G.5.10 (`schedule.requirement_effect`) and the text of the assumptions A1 to A6.

Source: the original README, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`, §F.2, §F.3 PROJECT-10, §F.4, §F.6, §F.8, §G.1.4, §G.4.4.4, §G.5.10, §G.6, §G.7, §G.8. §G governs §F.

| ID | Requirement | Source | Label |
|---|---|---|---|
| R1 | The machine computes no mathematics. It copies rows and counts stages | §F.3; §G.5.10 | Engineering decision |
| R2 | Every copied value goes along a declared edge I-01 to I-21, or comes from the fixture document | §G.6 | Engineering decision |
| R3 | An edge result is routed, blocked, or routing-error. A mathematical absence blocks; a defect never looks like an absence | §G.4.4.4; §G.1.3 | Engineering decision |
| R4 | Two sources for one cell are refused, also when they agree | §G.4.4.4 | Engineering decision |
| R5 | For every routed edge, and for every fixture contribution, seven checks are made on the two documents themselves: X.V1 to X.V4, version, units, assumptions. X.V3 covers every cell of the contribution: copied, joined, literal, key, and scalar | §G.1.4; P10.V2 | Engineering decision (D77-04) |
| R5a | The whole request is the union of its contributions: no cell, row, scalar, or reference is missing or left over. It is worked out a second time by `recheck.py`, without the router | §G.1.4; P10.V2 | Engineering decision (D77-04) |
| R6 | A stage runs when all its required producers completed. Required and blocked: blocked. Failed: not-run. Optional and blocked: it runs, with a note | §G.5.10 | Engineering decision |
| R7 | The stages and their edges are recomputed from the fixtures. A request that says something else is refused | §G.5.10 A | Engineering decision |
| R8 | Programs are identified by pinned digests. They are started by the accepted runner from a private copy, and kept by the accepted store | §F.2.6; §G.4.3 | Engineering decision |
| R9 | Every result, also one from which nothing is routed, names its pinned producer and version, has a run of its own, and names the request it answers. Every source in it has a complete typed key, is exactly one row of a known document, and is one that the request had | X.V1, X.V2; P10.V2 | Engineering decision (D77-04) |
| R14 | Folders are ordinary folders under their one exact name. No link or junction, no second spelling, no overlap between the run folder, the work root, the programs, and this program. All is judged before the first write | D68-01; ED-70-6 | Engineering decision (D77-05) |
| R15 | The edge rules, the program list, and every rule document are pinned, and are checked before the first write | §G.4.3; O77-06 | Engineering decision |
| R10 | The report has stages, contributions, edges, items, notes, status, assumptions, limitations, and is verified by P10.V1 to P10.V5 | §G.5.10 | Engineering decision |
| R11 | The report names its producer with the version 1.0.0. The version is not yet accepted | E-D.5 | Engineering decision |
| R12 | Exit 0 a report, 2 a refused request, 1 a broken configuration or program | §F.2.6 E-C | Engineering decision |
| R13 | No claim about music, emotion, stories, or the Riemann hypothesis | §F.8.7 to §F.8.9 | Scope |

## Why a block is not a failure

A component that answers "there is no common cycle" has succeeded. What needs the cycle cannot be computed, and it is not broken either. So N-4 gives: PROJECT-04 completed, PROJECT-05 blocked, PROJECT-07 and PROJECT-08 completed without an episode. N-7, a path through a missing edge, is a malformed input: PROJECT-07 fails, and what needs it is `not-run`.

## Coordinates, steps, and units

One number may cross an edge only between two columns of the same unit, or between a dimensionless column and one whose unit is recorded by the row's role (U1, U2). Times in u, absolute Row 1 columns, piece columns, and story steps are four different things. The unit check of every edge compares the two declarations.
