# PROJECT-09 requirements — Common mathematical representations

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

Source: the original README, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`, quoted in [`reference/PROJECT_09_GOVERNING_PASSAGES.md`](../../reference/PROJECT_09_GOVERNING_PASSAGES.md). Later clarifications govern earlier wording, and §G governs §F.

## 1. What the component answers

One episode can be read as Row 1 columns, as a sum, and as story steps. Which chain is each reading, which correspondences hold, and what does a chain forget? Part IV: 06 §8, §9; 05; 05a P6-P9.

| ID | Requirement | Source | Label |
|---|---|---|---|
| R1 | Row 1 reading: the episode's chain in columns. Arithmetic reading: the same blocks as the sum n₂ + n₃ + N₁ | 05 §12; M-H1 | Definition |
| R2 | Story reading: numbers of steps in A and B. Its unit is a step; a difference from Row 1 is reported, not repaired | 05a P7; M-H2 | Definition |
| R3 | The boundary union is a fourth, informational reading when M2 exists, and is not Row 1 | 05 Prop. 6.1; I-12 | Definition |
| R4 | Five correspondences compare counts of earlier components with each other, and one with an enumeration of this component | 05 Bijs. 2.1, 3.1, 4.1, 6.2, 7.1 | Theorem |
| R5 | Two different full objects can have the same chain; a witness names what differs | 05 Prop. 13.1; M-H3 | Proposition |
| R6 | A property is forgotten when two full objects with equal chains differ in it. n, order, lengths, equality, and cuts are never forgotten | 06 §9; M-H4; P09.V5 | Theorem |
| R9 | The rows that a correspondence counts are complete and agree with each other, and come from one document for each producer. The answer compares supplied rows and says so; it never claims that a named source was read | §G.5.9; P09.V3; §G.1.4; approved amendment AM-78-12 | Engineering decision (D77-03, D78-01) |
| R10 | A witness names the properties that its rows cannot compare. A missing row is no evidence of equality | 05 Prop. 13.1; P09.V4 | Engineering decision (O77-02) |
| R7 | Nothing of earlier components is recomputed except for a check | §G.5.9 A | Engineering decision |
| R8 | Equal chains do not make music a story or either of them a number | 05 §0; 05a P9 | Scope |

## 2. Derivations

**R4.** Cut sets of [n] are the subsets of n − 1 places, so 2^(n−1), and give the compositions by block lengths. Equal partitions give divisors by block length. Affine polygon structures are the equal partitions. Ordered coprime pairs choose a side for each prime. Factor pairs are square-factor triples by their gcd (PROJECT-06, R6).

**R6.** The five skeleton properties are functions of the chain. If two chains are equal, these five are equal, so none can differ while the projections agree. Each of the ten others can differ while the chain is the same: the test changes one at a time.

**What a pair shows.** `preserved` for a property means that this pair gives no evidence that it is forgotten. `differs` tells whether the full values differ. For M and its integer twin only w₁ and the durations differ, so only those two are shown as forgotten. The fixture `Other` differs from M in all ten.

## 3. Out of scope

Any claim of an isomorphism between music, stories, and numbers; similarity of pieces.

## 4. Tables

The columns are those of §G.5.9. They are declared in [`rules/p09.tables.txt`](../rules/p09.tables.txt), and a test compares each with the quoted section. Additions of this design are listed in [`CONSISTENCY.md`](CONSISTENCY.md).
