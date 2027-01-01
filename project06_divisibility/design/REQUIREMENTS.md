# PROJECT-06 requirements — Divisibility and counting identities

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

Source: the original README, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`, quoted in [`reference/PROJECT_06_GOVERNING_PASSAGES.md`](../../reference/PROJECT_06_GOVERNING_PASSAGES.md). Later clarifications govern earlier wording, and §G governs §F.

## 1. What the component answers

What can be said exactly about a column count as an integer? 06 §5; 03 §§1-8; 03a B1, B3, L3-L5; 04a M11.

| ID | Requirement | Source | Label |
|---|---|---|---|
| R1 | Only positive integers. Coprimality depends on the unit, so widths and ratios are not accepted | §F.3; 03 Prop. 7.2; 03a L5 | Definition |
| R2 | Divisors, prime powers, τ, ω, and the class unit, prime, or composite. 1 is a unit | 03 Facts 1.2, 2.2, 3.1 | Fact |
| R3 | The affine structures (J, c) on N columns are the factor pairs of N | 03 Prop. 5.1; 05 Bij. 4.1 | Theorem |
| R4 | The ordered coprime pairs (a, b) with ab = N are 2^ω(N) = B | 03 Prop. 8.3; 05 Bij. 6.2 | Theorem |
| R5 | B ≤ τ, with equality if and only if N is squarefree | 03a B1 | Theorem |
| R6 | The triples (d, u, v), d²uv = N, gcd(u, v) = 1, are in bijection with the factor pairs, so τ(N) = Σ B(N/d²) | 03a B3; 04a M11 | Theorem |
| R7 | A role keeps N₁, ℓ, and the row units apart and changes no number | U2 | Engineering decision |
| R8 | ζ identities are reference text. Nothing is computed about them and nothing is claimed about the Riemann hypothesis | §B; 06 §14 | Scope |

## 2. Derivations

**R4.** If ab = N and gcd(a, b) = 1, each prime power p^e of N divides one side whole. Each of the ω primes chooses a side, so there are 2^ω ordered pairs.

**R5.** τ = Π(eᵢ + 1) and B = Π 2 over the same primes, and eᵢ + 1 ≥ 2 with equality only for eᵢ = 1.

**R6.** Send (a, b) to (d, a/d, b/d) with d = gcd(a, b). Then d²·(a/d)·(b/d) = N and the last two are coprime. The inverse sends (d, u, v) to (du, dv), whose gcd is d. Counting the triples by d gives the sum.

**Check by hand for 12.** Pairs (1,12), (2,6), (3,4), (4,3), (6,2), (12,1) go to (1,1,12), (2,1,3), (1,3,4), (1,4,3), (2,3,1), (1,12,1). So 6 = 4 + 2 = B(12) + B(3).

## 3. Out of scope

Values above 10¹² or with more than 240 divisors, a statement that N₁ equals ℓ (03a, scope of B), and infinite series.

## 4. Tables

The columns are those of §G.5.6. They are declared in [`rules/p06.tables.txt`](../rules/p06.tables.txt), and a test compares each with the quoted section. Additions of this design are listed in [`CONSISTENCY.md`](CONSISTENCY.md).
