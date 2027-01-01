# PROJECT-03 requirements — Common subdivisions and cycles

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

Source: the original README, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`, quoted in [`reference/PROJECT_03_GOVERNING_PASSAGES.md`](../../reference/PROJECT_03_GOVERNING_PASSAGES.md). Later clarifications govern earlier wording, and §G governs §F.

## 1. What the component answers

Two rows were fitted independently. Which columns can carry both, and do the two rows ever meet on a common line? Statements 17, 18, 28-30; 06 §3 and §8; 02 §§6-7; 05 Prop. 6.1.

| ID | Requirement | Source | Label |
|---|---|---|---|
| R1 | M1 is the coarsest lattice that contains both: w₁ = gcd(w_a, w_b, φ_a − φ_b) | 02 Prop. 7, Prop. 10.1; F2 | Theorem |
| R2 | The common period of the widths is lcm(w_a, w_b). It always exists and is not a claim of shared lines | §F.3 | Definition |
| R3 | M2, the shared lines, exists if and only if φ_a − φ_b is a multiple of gcd(w_a, w_b) | 02 Prop. 8 | Theorem |
| R4 | gcd · lcm = w_a w_b holds for every pair; w₁ · lcm = w_a w_b, gcd(m′, n′) = 1, and ℓ = m′n′ only when M2 exists | 02 Prop. 9; 03 Prop. 8.2; 03a L6 | Theorem |
| R5 | Without M2 those three are reported as not applicable. They are not reported as false | §F.3; P03.V5; N-1 | Engineering decision |
| R6 | The union of both rows' cuts on [ℓ] is shown with `uniform`, and is never Row 1 | 05 Prop. 6.1(a); 02 §7 | Definition |
| R7 | The union is uniform if and only if min(m′, n′) = 1 | AR-15; N-12 | Theorem |
| R8 | A given cycle start is used only if it is a shared line; otherwise it is reported as `not-shared` and no union is built | P03.V7 | Engineering decision |

## 2. Derivations

**M1 (R1).** A lattice φ + wℤ contains both rows' lattices if and only if w divides w_a, w_b and φ_a − φ_b (take two neighbouring lines of each, and one line of each). The set of those w is {w₁/n}, with w₁ the generator of w_aℤ + w_bℤ + (φ_a − φ_b)ℤ. For rationals w₁ always exists.

**M2 (R3).** A line φ_a + i·w_a is a line of b if and only if i·w_a − j·w_b = φ_b − φ_a for some integers. The left side takes exactly the values of gℤ, g = gcd(w_a, w_b) (Bézout). So shared lines exist if and only if (φ_b − φ_a)/g is an integer d. Then, with A = w_a/g and B = w_b/g coprime, i·A ≡ d (mod B), and i is unique modulo B. Two shared lines therefore differ by a multiple of B·w_a = lcm(w_a, w_b), which is the period. The base is the one in [0, period).

**The counts (R4).** If M2 exists, g divides φ_a − φ_b, so w₁ = g. Then m′ = A, n′ = B, gcd(A, B) = 1, and ℓ = lcm/g = A·B. If M2 does not exist, w₁ is a proper divisor of g, and m′ and n′ have the common factor g/w₁ > 1.

**Uniform union (R7).** On [m′n′], with coprime m′, n′ the cuts are the multiples of m′ and of n′. If min = 1, every unit has a cut: uniform. If 2 ≤ n′ < m′, the first block has length n′. Uniform blocks would put a cut at every multiple of n′ only, so m′ would be one of them, against gcd(m′, n′) = 1.

## 3. Out of scope

A musical meaning of the union; more than two lattices; a choice among M1, M2, M4. §F.3 takes M1 as Row 1 (assumption A2).

## 4. Tables

The columns are those of §G.5.3. They are declared in [`rules/p03.tables.txt`](../rules/p03.tables.txt), and a test compares each with the quoted section. Additions of this design are listed in [`CONSISTENCY.md`](CONSISTENCY.md).
