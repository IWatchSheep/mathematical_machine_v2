# PROJECT-03 governing passages

**Component:** Common subdivisions and cycles. Quoted for the candidate of Assignment 77.

These quotations are copied from the original Mathematical Machine README.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Line numbers are positions in that file. Text inside a quotation block is the source. Sentences in it that call a component accepted, published, or frozen are history of the original machine and are not a status of Mathematical Machine V2. Later clarifications govern earlier wording, and §G governs §F.

## Active plan, section C, lines 65–75

````
### PROJECT-03 — Common subdivisions and cycles

- **Source:** 06 §§3,8; 02 Props. 7–10; 05 Prop. 6.1.
- **Dependencies:** 01, 02.
- **Inputs:** Two native widths and offsets; bounded interval if displaying partitions.
- **Outputs:** M1 coarsest uniform refinement; M2 shortest shared-boundary cycle when it exists; boundary union as distinct comparison.
- **Invariants:** M1 contains both lattices; M2 requires phase compatibility; common-origin product identity; union need not be uniform.
- **Counterexamples / edge cases:** 4 and 3: union [3,1,2,2,1,3], M1=1, M2=12; offset 1/2: refinement 1/2 but no shared boundary.
- **Verification:** Enumerate small rational lattices and compare membership, common boundaries and maximal fitting width independently.
- **Scope / limitations:** No general acoustic merger; incommensurate input outside rational implementation.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.
````

## Section F.3, lines 427–441

````
#### PROJECT-03 — Common subdivisions and cycles
- **Role:** Stage B, the merger (Statements 18, 28–30). **Source:** 06 §§3, 8; 02 Props. 7–10; 05 Prop. 6.1.
- **Inputs:** two `Fitted` results (or two `Lattice`s), plus an optional interval start `a` for displaying partitions.
- **Outputs:**
  - `M1 = Lattice(φ₁, w₁)` with **w₁ = gcd(g₂, g₃, φ₂ − φ₃)**. For rational inputs M1 always exists; F2 commensurability is automatic.
  - `CommonPeriod(lcm(g₂, g₃))`: the common period of the two *lattices as width systems*. It always exists for rational widths, and it is **not** a claim that they share lines.
  - `M2 = CommonCycle(base, period=lcm, length_units=ℓ)` (the actual *intersection* of the lattices) or `NoCommonCycle(reason)`. It exists **iff** φ₂ − φ₃ ∈ g₂ℤ + g₃ℤ = gcd(g₂, g₃)ℤ (02 Prop. 8).
  - `RowUnitCounts(m′, n′)`: the integers g_r/w₁.
  - `union_on_cycle(a)`: a `SegmentedChain` on [ℓ] through 01. It requires M2 to exist and `a` to be a shared line.
- **Invariants:**
  - always, **even for incompatible phases:** M1 contains both lattices, and the width-only identity gcd(g₂, g₃) · lcm(g₂, g₃) = g₂g₃ holds. Only the **M1-specific** forms below need compatible phases.
  - **only when phases are compatible (M2 exists):** w₁ = gcd(g₂, g₃), so w₁ · lcm = g₂g₃; gcd(m′, n′) = 1; ℓ = lcm/w₁ = m′n′.
  - **when phases are incompatible:** w₁ is a proper divisor of gcd(g₂, g₃), and m′, n′ are generally not coprime. N-1 gives w₁ = 1/4, m′ = 8, n′ = 6. The **M1-specific** product identity (w₁ · lcm = g₂g₃) and the coprimality result (gcd(m′, n′) = 1, ℓ = m′n′) are not reported. The width-only identity gcd(g₂, g₃) · lcm(g₂, g₃) = g₂g₃ remains valid and is reported.
  - The union is reported as **not uniform** in general and is never offered as Row 1.
- **Acceptance:** M-B1 to M-B5, the common-origin component fixture M-0, N-1.
````

## Section F.5.2, stage B, lines 560–568

````
**Stage B: merger (03)**
| ID | Check | Expected |
|---|---|---|
| M-B1 | M1 | w₁ = gcd(2, 3/2, −1) = 1/2; Λ₁ = Λ(0, 1/2) |
| M-B2 | Row-unit counts | m′ = 4, n′ = 3, coprime |
| M-B3 | M2 | lines meet at 4 + 6ℤ; lcm = 6; ℓ = 12 = m′n′; shared lines in the piece: 4 and 10 |
| M-B4 | Product identity (phases compatible, so it applies) | w₁ · lcm = 1/2 · 6 = 3 = g₂g₃ |
| M-B5 | Union over the cycle [4, 10] (01) | (3, 1, 2, 2, 1, 3), **not uniform**; meet = (12) |
| M-0 | Component fixture, common origin | 4Z and 3Z: w₁ = 1, lcm = 12, union (3, 1, 2, 2, 1, 3), identical in Row 1 units |
````

## Section G.5.3, lines 1731–1776

````
#### G.5.3 PROJECT-03 — Common subdivisions and cycles (version 1.0.0 accepted and published, 2026-12-02, commit `7c20667`)

**Command `merge`**

| Request bundle `MergeRequest` | Result bundle `MergeResult` |
|---|---|
| `lattices`: exactly 2 Lattice rows (copied from P02 with SourceRef roles `lattice_a`/`lattice_b`, **or** given directly with origin `fixture`, as for N-1) · scalars `lattice_a`, `lattice_b` ID (FK→Lattice; which row is a and which is b) · `cycle_start` TIME (O) | `m1`, `period`, `m2`, `row_units`, `identities`, `union` (C), `cycle_check` (C), `SourceRef` |

**A. Objects:** the two input lattices (`a`, `b`) are kept with their input `lattice_id`s.

**B. Properties**
- `P03.T.M1`: `lattice_id` PK · `width` WIDTH (u) = gcd(w_a, w_b, φ_a − φ_b) · `offset` OFFSET (u) = φ_a mod width.
- `P03.T.Period`: `lcm` WIDTH (u) = lcm(w_a, w_b); a common period of the widths, **not** a claim of shared lines.
- `P03.T.M2`: `status` ENUM(exists, no-common-cycle) · `base` TIME (C: exists; the canonical shared line in [0, lcm)) · `period` WIDTH (C: exists; = lcm) · `cycle_units` POS (C: exists; `cols1`, ℓ = lcm/w₁) · `reason` (C: no-common-cycle).
- `P03.T.RowUnits`: `lattice` ENUM(a, b) PK · `units` POS (`cols1`) = w/w₁.
- `P03.T.Identity`: `identity` ENUM(width-product, m1-product, coprime-units, cycle-units) PK · `applicable` BOOL · `holds` BOOL (C: applicable). Only width-product applies when M2 does not exist.

**C. Relationships**
- `P03.T.CycleCheck` (C: `cycle_start` given): `cycle_start` TIME · `on_a`, `on_b` BOOL · `status` ENUM(shared, not-shared).
- `P03.T.Union` (C: M2 exists and, if a `cycle_start` was given, it is shared): `start` TIME (= `cycle_start` if given and shared, else `base`) · `chain_id` FK→P01 Chain on [ℓ] · `uniform` BOOL.

**D. Operations**

| Op | Definition |
|---|---|
| OP.M1 | w₁ = gcd(w_a, w_b, φ_a − φ_b); offset φ_a mod w₁ (02 Prop 7, F2) |
| OP.PERIOD | lcm(w_a, w_b) |
| OP.M2 | exists iff (φ_a − φ_b)/gcd(w_a, w_b) is an integer (02 Prop 8); base = the shared line in [0, lcm) |
| OP.CYCLE | cycle_start on both lattices? (via P02.OP.INDEX) |
| OP.UNION | on [ℓ] from the start: K = K_{m′} ∪ K_{n′} (P01 join; 05 Prop 6.1) |

**E. Verification**

| ID | Condition |
|---|---|
| P03.V1 | w_a/w₁, w_b/w₁, (φ_a − φ₁)/w₁ **and (φ_b − φ₁)/w₁** are integers: M1 contains both lattices (corrected, R2-2: revision 2 omitted φ_b; the φ_a term holds by construction) |
| P03.V2 | gcd(w_a/w₁, w_b/w₁, (φ_a − φ_b)/w₁) = 1 (coarsest) |
| P03.V3 | the width-product identity always holds |
| P03.V4 | if M2 exists: base is on both lattices; m1-product, coprime-units and cycle-units hold |
| P03.V5 | if not: those three are `applicable = false`; there is no Union |
| P03.V6 | **(corrected, AR-15)** `uniform` ⇔ one of m′, n′ divides the other; since gcd(m′, n′) = 1 here, ⇔ min(m′, n′) = 1. Checked exhaustively for m′, n′ ≤ 30 (no exception). Master example (4, 3): not uniform; N-12 (1, 3): uniform |
| P03.V7 | a given `cycle_start` is used only if `shared` |

**F. Errors and non-existence:** P03.E1 InputError/`schema` if there are not exactly 2 lattices, or `lattice_a` = `lattice_b` · P03.N1 `no-common-cycle` · P03.N2 `not-shared` (no Union is built from it).

**G. Integration:** M1 → 04 (I-03); RowUnits, M2 → 06 (I-08); Union → 09 (I-12).
````

## Section G.7.2, stage B, lines 2199–2205

````
**B — P03 `merge` (row2.G, row3.G; no cycle_start)**
- M1: w₁ = 1/2, offset 0.
- lcm 6.
- M2: exists, base 4, ℓ = 12.
- RowUnits: a 4, b 3.
- Identities: all 4 applicable and holding.
- Union: start 4; chain (12, {3, 4, 6, 8, 9}) = (3, 1, 2, 2, 1, 3); `uniform` false (min(4, 3) ≠ 1).
````

## Section G.7.3, lines 2253–2265

````
#### G.7.3 Coordinate fixtures (AR-14), verified exactly

| Fixture | Change from M | Λ₁ | Piece start a | i_abs(a) | Row 2 group boundaries (abs / piece) | Finish (abs / piece) | Terminal (abs / term) | M2 base (in [0, 6)) |
|---|---|---|---|---|---|---|---|---|
| **S-1** non-zero start | every time + 4 (span [4, 17]) | w₁ 1/2, φ₁ 0 (row3 offset 1/2) | 4 | 8 | 8, 12, 16 / 0, 4, 8 | 28 / 20 | 28 … 34 / 0 … 6 | 2 |
| **S-2** negative start | every time − 3 (span [−3, 10]) | w₁ 1/2, φ₁ 0 (row2 offset 1, row3 offset 1) | −3 | −6 | −6, −2, 2 / 0, 4, 8 | 14 / 20 | 14 … 20 / 0 … 6 | 1 |

**Expected:**
- `piece` and `term` columns are identical to fixture M;
- `abs1` columns differ by +8 and −6;
- every count (26, 6, 12) is unchanged.

These fixtures catch any code that uses an absolute index as a local one. In S-1 the M2 base (2) lies before the piece; a requested `cycle_start` of 8 is shared and is used for the union (P03.V7).
````

## 02 §6, Propositions 7 to 9, lines 3429–3458

````
## 6. Common subdivisions and common cycles (Statements 17, 18, 28–30; JOB-10)

Fix non-degenerate, commensurable Rows 2 and 3 with lattices $\Lambda_r = \varphi_r+g_r\mathbb Z$ (each from Corollary 2.1, with $\varphi_r\in B_r$).

**Definition 13.**
- The **common subdivision group** is $D_{23}=D(B_2\cup B_3)$.
- The **greatest common subdivision width** $w_1$ is its positive generator, when it is cyclic. *(C4: it is the greatest shared width, not the smallest unit; every $w_1/n$ is also shared.)*
- For commensurable positive reals $a,b$: $\gcd(a,b)$ is the positive generator of $a\mathbb Z+b\mathbb Z$, and $\operatorname{lcm}(a,b)$ is the positive generator of $a\mathbb Z\cap b\mathbb Z$.

**Proposition 7 (Common subdivision).** $D_{23}=g_2\mathbb Z+g_3\mathbb Z+(\varphi_2-\varphi_3)\mathbb Z$. So when $D_{23}$ is cyclic, $w_1=\gcd(g_2,g_3,\varphi_2-\varphi_3)$. If the rows share a boundary, $w_1=\gcd(g_2,g_3)$. In every case, $g_2/w_1$ and $g_3/w_1$ are integers, so both native column systems survive intact inside the common one.
*Proof.* Within-row gaps generate $g_2\mathbb Z$ and $g_3\mathbb Z$. Every cross-row gap is $(\varphi_2-\varphi_3)$ plus an element of $g_2\mathbb Z+g_3\mathbb Z$. A shared boundary lets us take $\varphi_2=\varphi_3$. Divisibility holds because $g_r\in D_{23}=w_1\mathbb Z$. ∎

**Proposition 8 (Common cycle; C5).** $\Lambda_2\cap\Lambda_3\neq\varnothing$ if and only if $\varphi_2-\varphi_3\in g_2\mathbb Z+g_3\mathbb Z$. When non-empty, $\Lambda_2\cap\Lambda_3=x_0+\operatorname{lcm}(g_2,g_3)\mathbb Z$ for any $x_0$ in it.
*Proof.* A point $x=\varphi_2+ag_2=\varphi_3+bg_3$ exists exactly when $\varphi_3-\varphi_2=ag_2-bg_3$. The difference of two common points lies in $g_2\mathbb Z\cap g_3\mathbb Z=\operatorname{lcm}\cdot\mathbb Z$. Conversely, adding any multiple of the lcm to a common point keeps it in both lattices. ∎

**Corollary 8.1.** If the rows **meet** (Definition 8, the primary case from Statement 23), the meeting point is a shared boundary. Then both $w_1=\gcd(g_2,g_3)$ and a common cycle of length $\operatorname{lcm}(g_2,g_3)$ through the meeting point exist.

**Proposition 9 (Product identity; C11).** For commensurable $g_2,g_3>0$: $\gcd(g_2,g_3)\cdot\operatorname{lcm}(g_2,g_3)=g_2g_3$.
*Proof.* Choose $u$ with $g_2=mu$ and $g_3=nu$, where $m$ and $n$ are positive integers. Then $g_2\mathbb Z+g_3\mathbb Z=u(m\mathbb Z+n\mathbb Z)=u\gcd(m,n)\mathbb Z$ and $g_2\mathbb Z\cap g_3\mathbb Z=u\operatorname{lcm}(m,n)\mathbb Z$. Use the integer identity $\gcd(m,n)\operatorname{lcm}(m,n)=mn$. ∎
*Scope:* the identity is about widths and holds without a common origin. Reading $L=\operatorname{lcm}$ as "when the rows realign" needs Proposition 8's condition. Under a shared boundary, $w_1 L=g_2g_3$. The identity has no bearing on the Riemann hypothesis.

**Example 6.1 (Statement 18).** $B_2=\{0,4,8,12\}$ and $B_3=\{0,3,6,9,12\}$. Then $w_1=1$, $L=12$, and $1\cdot 12=4\cdot 3$.

**Example 6.2 (History, README §3.4).** The old boundary union $\{0,3,4,6,8,9,12\}$, with unequal slices $[3,1,2,2,1,3]$, lies on $\mathbb Z=\Lambda(0,w_1)$. By Proposition 5.2, $\Lambda(0,1)$ is the **coarsest uniform** structure containing that union. The union was non-uniform, and the common subdivision is its uniform completion.

**Example 6.3 (Different origins; C5).** $B_2=\{0,4,8\}$ and $B_3=\{\tfrac12,\tfrac72,\tfrac{13}2\}$. Then $g_2=4$, $g_3=3$ and $\varphi_2-\varphi_3=-\tfrac12$, so $w_1=\gcd(4,3,\tfrac12)=\tfrac12$. For a common cycle we would need $-\tfrac12\in 4\mathbb Z+3\mathbb Z=\mathbb Z$, which is false. **The rows never share a column line, although they share a subdivision of width ½.**

**Generalization (more rows, JOB-07).** For Rows $2,\dots,R$: $w_1$ is the generator of $D(\bigcup_r B_r)$, provided it is cyclic. Pairwise lcms generalize to $\bigcap_r\Lambda_r$, and that intersection is non-empty only under the analogous conditions.

---
````

## 02 §7, candidate mergers, lines 3460–3478

````
## 7. Candidate mergers (Statements 28–30; JOB-10, JOB-11)

The README requires: *independent fitting → merger → Row 1*. The merged output must be **uniform** and must **fit both rows' sounds**. The README does not select an operation.

| Candidate | Output | Uniform? | Contains $B_2\cup B_3$? | Keeps native systems intact? | Exists when |
|---|---|---|---|---|---|
| M1 Common subdivision | $\Lambda(\varphi,w_1)$ | yes | **yes** (Prop. 7) | yes: $g_r/w_1\in\mathbb Z$ | $D_{23}$ cyclic |
| M2 Common cycle | $\Lambda(x_0,\operatorname{lcm})$ | yes | **no** in general (e.g. $4\notin 12\mathbb Z$) | as whole multiples only | Prop. 8 condition |
| M3 Boundary union (historical) | $B_2\cup B_3$ | **no** | yes | yes | always |
| M4 Any finer subdivision $w_1/n$ | $\Lambda(\varphi,w_1/n)$ | yes | yes | yes | $D_{23}$ cyclic |

**Proposition 10.1 (M1 is the coarsest candidate meeting the README's requirements).** Among uniform structures that contain $B_2\cup B_3$, which is the exact-fit reading of "fits both rows' sounds" in Statement 30, the coarsest is $\Lambda(\varphi,w_1)$. All others are M4.
*Proof.* Propositions 2 and 7. ∎

**Remark 10.2 (C13).** This does **not** make M1 the Author's merger. It shows that M1 is forced *if* "fit" means G-fit containment. Under a different notion of fit, for example a common cycle in which each column contains whole groups of both rows, M2 would be the natural answer. A third reading of Statements 17–18 may exist that neither captures. Uniformity (JOB-11) is automatic for M1, M2 and M4. Only the fit distinguishes them.

**Finding 10.3** (proved in §10, Proposition 17): if Row 1 must be able to *count* the terminal gesture's dwell in whole columns, the structure Row 1 receives must divide the durations formed from the rows' groups. M1 and M4 always do. M2 in general does not. *I guess M2 keeps its own meaning as the cycle on which loops realign (Statement 1), alongside Row 1 rather than as Row 1.*

---
````

## 05 §6, the two joins, lines 4387–4398

````
## 6. Two rows on one chain: coprime pairs, alignment, and the two joins

Measure in Row 1 columns, with the rows sharing a boundary (02 Cor. 8.1). Row 2 has block length $m'$ and Row 3 has block length $n'$, with $\gcd(m',n')=1$, on the common cycle $[\ell]$ where $\ell=m'n'$ (03 Prop. 8.2).

**Proposition 6.1 (Two different joins).** On $[\ell]$, with $K_{m'}$ and $K_{n'}$ the two rows' cut sets:
- (a) **The join among all segmented chains** is $K_{m'}\cup K_{n'}$. This is the **historical boundary union** (README §3.4). For $(m',n')=(4,3)$ and $\ell=12$, the cuts are $\{3,4,6,8,9\}$ and the blocks are $[3,1,2,2,1,3]$, which are **not equal**.
- (b) **The join among equal partitions** (the divisor lattice, Prop. 3.3) is $K_{\gcd(m',n')}=K_1$, every cut. This is the **merger M1**: the coarsest *uniform* common refinement (02 Prop. 10.1).
- (c) **The meet in both orders** is $K_{m'}\cap K_{n'}=\varnothing$, a single block of length $\ell=\operatorname{lcm}$. This is the common cycle **M2**.

*Proof.* (a) is Definition 3.2. (b): by Proposition 3.3, a common equal refinement of $K_{m'}$ and $K_{n'}$ is a $K_d$ with $d\mid m'$ and $d\mid n'$, and the coarsest such $d$ is $\gcd(m',n')$. (c): a common internal cut would be a common multiple of $m'$ and $n'$ smaller than $\ell=\operatorname{lcm}(m',n')$, and none exists. ∎

*This is a genuinely clarifying result for the Author's original project.* The README records that the historical boundary union "yielded non-uniform slices" and "is **not** the uniform merged column structure specified in Statements 28–30". Proposition 6.1 says exactly why. Both are "the coarsest common refinement" of the two rows, **taken in two different orders**. The union is the join among all partitions. The merger is the join among uniform partitions. Statement 29's insistence on uniform columns is precisely the choice of the second order.
````

## 03 §8, Propositions 8.2 and 8.3, lines 3789–3802

````
## 8. Factorization in Row 1 units: how Rows 2 and 3 enter

**Definition 8.1.** Measure in **Row 1 columns**, with $u=w_1$. Write $m'=g_2/w_1$ and $n'=g_3/w_1$, and let $\ell=\operatorname{lcm}(g_2,g_3)/w_1$ be the common cycle in Row 1 columns. The rows share a boundary, which is the primary case from Statement 23 (02, Corollary 8.1).

**Proposition 8.2.** $\gcd(m',n')=1$ and $\ell=m'n'$.
*Proof.* Coprimality is Proposition 7.2 with $k=1$. Then $\operatorname{lcm}(m',n')=m'n'/\gcd(m',n')=m'n'$, and the lcm scales with the unit. ∎

**Proposition 8.3 (Which pairs of rows give a cycle $\ell$).** The ordered pairs $(m',n')$ of coprime positive integers with $m'n'=\ell$ correspond to the ways of giving each prime power of $\ell$ entirely to one row. There are $2^{\omega(\ell)}$ of them, where $\omega(\ell)$ is the number of distinct primes dividing $\ell$.
*Proof.* Coprimality means no prime divides both. Fact 2.2 then makes each full prime power go to exactly one of $m'$ and $n'$. ∎
*Example:* $\ell=12=2^2\cdot3$ has $\omega=2$, giving 4 pairs: $(1,12),(12,1),(4,3),(3,4)$. The pair $(2,6)$ is excluded, because it is not coprime and would mean a different $w_1$.

*I guess this is the clearest answer the model gives to "how would Rows 2 and 3 fit" (Statement 32). Measured in Row 1's own columns, the two temporary rows split the primes of the common cycle between them, with no prime shared. This is a structural fact of arithmetic. It is not yet related to the Riemann hypothesis.*

---
````
