# PROJECT-04 requirements — Row 1 and boundary preservation

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

Source: the original README, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`, quoted in [`reference/PROJECT_04_GOVERNING_PASSAGES.md`](../../reference/PROJECT_04_GOVERNING_PASSAGES.md). Later clarifications govern earlier wording, and §G governs §F.

## 1. What the component answers

Row 1 receives the merged columns and covers the piece. Where does each source boundary lie on it, and how many columns does the terminal interval have? Statements 2, 8, 11, 14, 30; 06 §3; 02 §§8-9; 02a K1, K4, K5.

| ID | Requirement | Source | Label |
|---|---|---|---|
| R1 | Both ends of the piece lie on a Row 1 line | E-6 | Engineering decision |
| R2 | The boundaries of the fit mode in use are required: each has an exact index, or the input is refused | §F.3; P04.V2 | Definition |
| R3 | The other boundaries are reported `aligned` or `non-aligned` with their own time. They are not rounded, dropped, or made into cuts | Statement 8; 02a K1 | Definition |
| R4 | The absolute index and the index inside the piece are two numbers and two units, and their difference is constant | U1; AR-14; P04.V5 | Engineering decision |
| R5 | The finish t* is the given one, or the end of the only phase-B row. It must lie on Λ₁ | 02 Prop. 11; 02a K5; A4; AR-4 | Conditional |
| R6 | The terminal has one status: absent, not-at-finish, off-grid, invalid-span, outside-piece, valid. Only `valid` has a count N₁ > 0 | §G.5.4; R2-4; N-4, N-5 | Definition |
| R7 | Coverage is not occupancy. No result says which column holds sound | 02a K4; P04.V7 | Definition |

## 2. Derivations

**The required boundaries are on Λ₁.** Λ₁ contains both fitted lattices (P03), and a fitted lattice contains its own boundary set (P02). So a refusal under R2 means the input was not made from these sounds in this mode.

**Columns.** With a = φ₁ + i·w₁ and span_end = φ₁ + j·w₁ the piece is the disjoint union of j − i columns [φ₁ + k w₁, φ₁ + (k+1) w₁]. j − i > 0 because the span has positive length.

**Terminal count.** For t_s = t* and t_b on Λ₁, N₁ = (t_b − t_s)/w₁ is the difference of two indices. It is a positive integer exactly when t_b > t_s.

**Order of the statuses.** The conditions are tested in the order of §G.5.4, so exactly one status results. P04.V6 does not repeat that order: it states for each status its full condition, and the conditions exclude each other.

## 3. Out of scope

A finish that is not on Λ₁ has no model here (refused). A terminal before the finish, and any statement that Row 1 contains sound.

## 4. Tables

The columns are those of §G.5.4. They are declared in [`rules/p04.tables.txt`](../rules/p04.tables.txt), and a test compares each with the quoted section. Additions of this design are listed in [`CONSISTENCY.md`](CONSISTENCY.md).
