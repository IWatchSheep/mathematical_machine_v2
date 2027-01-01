# PROJECT-07 requirements — Main and terminal journeys

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

Source: the original README, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`, quoted in [`reference/PROJECT_07_GOVERNING_PASSAGES.md`](../../reference/PROJECT_07_GOVERNING_PASSAGES.md). Later clarifications govern earlier wording, and §G governs §F.

## 1. What the component answers

Given a story graph, a path, a goal, and the group that each step corresponds to: is the path a main journey, and what episode does it form with the terminal? Statements 20-23; 06 §7; 04 §§1-3; 04a M1, M3, M9; 05a P4, P7.

| ID | Requirement | Source | Label |
|---|---|---|---|
| R1 | States are names, and every step of the path is an edge. A missing edge is malformed input | 04 Defs. 1.1, 1.2; N-7 | Definition |
| R2 | A main journey reaches the goal for the first time at its last state | 04a M1 | Definition |
| R3 | A path that goes on after its first arrival is reported as such, with its prefix. It is never cut down silently | 05a P4; N-6 | Definition |
| R4 | A path that never reaches the goal is `not-arrived`, an answer | §F.3; N-11 | Definition |
| R5 | The phases are supplied through the groups, A before B, contiguous on Row 1. A step after the first arrival has no phase | E-8; A3; 04a M1 | Engineering decision |
| R6 | The terminal journey has the levels 0..J at the knots of c, and starts at the finish | 04a M1; 04 Prop. 7.2 | Definition |
| R7 | The episode skeleton is (n₂, n₃, N₁), all in Row 1 columns | 05a P7 | Conditional: one common unit, sequential A then B |
| R8 | No relation between the number of steps and N₁ is assumed | 04a M9; 04 Prop. 10.1 | Proposition |
| R9 | The supplied rows of PROJECT-04 and PROJECT-05 agree with each other before anything is built on them: one column scale, one piece start, the terminal's status, and knots at heights j/J | 06 §3, §4; §G.5.4; §G.5.5; §G.6 I-06, I-07 | Engineering decision (D77-01) |
| R10 | The group spans and the terminal come from one document, and so do the curve and its knots | §G.6 I-06, I-07; §G.1.4 | Engineering decision (D77-01) |

## 2. Derivations

**R2, R3.** Let f be the first index with a goal state. A main journey is a path with f = last. Otherwise, if f exists, the prefix 0..f is a main journey and the rest is not part of it.

**R7.** The A steps are contiguous and end where the B steps start; the last B step ends at the finish, where the terminal starts. So the three lengths add up to the distance from the first step's start to the terminal's end, and the cuts are n₂ and n₂ + n₃. For M: 8 + 12 + 6 = 26, cuts 8 and 20.

## 3. Out of scope

Meaning of states, feeling, and the story as prose; overlapping rows, for which 05a P7 does not assume this construction.

## 4. Tables

The columns are those of §G.5.7. They are declared in [`rules/p07.tables.txt`](../rules/p07.tables.txt), and a test compares each with the quoted section. Additions of this design are listed in [`CONSISTENCY.md`](CONSISTENCY.md).
