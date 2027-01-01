# PROJECT-05 requirements — Polygon and staircase trajectories

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

Source: the original README, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`, quoted in [`reference/PROJECT_05_GOVERNING_PASSAGES.md`](../../reference/PROJECT_05_GOVERNING_PASSAGES.md). Later clarifications govern earlier wording, and §G governs §F.

## 1. What the component answers

The terminal interval has N₁ columns and rises from 0 to 1 in J transitions. What shape has the rise? Statements 4, 5, 13, 30; 06 §4; 02 §10; 02a K6, K6a; 03 Prop. 5.4; 03a L1, L3.

| ID | Requirement | Source | Label |
|---|---|---|---|
| R1 | The transitions are a composition c = (c₁, …, c_J) of N₁; the knots are (C_j, j/J) with C_j the partial sums | 02 Def. 16, H₂ | Definition |
| R2 | The polygon is linear between knots; the staircase holds (j−1)/J until knot C_j. Both are kept, and neither is called the right one | 02a K6, K6a; A5 | Definition, open question |
| R3 | The class comes from the second differences: affine, convex, concave, mixed; the four exclude each other | E-7 | Definition |
| R4 | The polygon is affine if and only if all c_j are equal; convex if c falls; concave if c rises | 02 Prop. 13; 03 Prop. 5.4 | Theorem |
| R5 | The staircase samples are affine if and only if all c_j = 1. The staircase as a function is never affine | 02a K6a; 03a L1 | Theorem |
| R6 | Refinement of Row 1 keeps the polygon class and may change the staircase class | 02 Prop. 14; F1 | Theorem |
| R7 | The census of n: 2^(n−1) structures; affine τ(n); affine + convex = affine + concave = p(n) | 03 Prop. 5.4; 06 §5 | Theorem |

## 2. Derivations

**R4.** The slope on transition j is 1/(J c_j). The polygon is convex exactly when the slopes do not fall, so when c₁ ≥ c₂ ≥ … ≥ c_J; concave when they do not rise; affine when they are equal. At the integer points the second difference is 0 inside a transition and is the difference of the two slopes at a knot, so the samples have the same class as the polygon. A knot between two transitions is an interior integer point, because every c_j ≥ 1.

**R5.** The samples rise by 1/J at each knot and by 0 elsewhere. They are affine only if every step rises, so every c_j = 1. They are convex but not affine exactly when all level steps come before all rises, so when c₁ > 1 and every later c_j = 1. Concave but not affine is impossible, because the last step is always a rise.

**R6.** Multiplying every c_j by f keeps the order of the parts, hence the polygon class. For f > 1 no part is 1, so (1, …, 1) loses its affine staircase.

**R7.** Weakly falling compositions are the partitions of n, and weakly rising ones are the same partitions reversed. The constant ones are both, one for each divisor.

## 3. Out of scope

Heights H₁ given as free samples (the README makes them optional; §G.5.5 has no table for them), smooth curves, and any claim that a shape means success.

## 4. Tables

The columns are those of §G.5.5. They are declared in [`rules/p05.tables.txt`](../rules/p05.tables.txt), and a test compares each with the quoted section. Additions of this design are listed in [`CONSISTENCY.md`](CONSISTENCY.md).
