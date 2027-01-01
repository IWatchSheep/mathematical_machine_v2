# PROJECT-05 governing passages

**Component:** Polygon and staircase trajectories. Quoted for the candidate of Assignment 77.

These quotations are copied from the original Mathematical Machine README.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Line numbers are positions in that file. Text inside a quotation block is the source. Sentences in it that call a component accepted, published, or frozen are history of the original machine and are not a status of Mathematical Machine V2. Later clarifications govern earlier wording, and §G governs §F.

## Active plan, section C, lines 89–99

````
### PROJECT-05 — Polygon and staircase trajectories

- **Source:** 06 §4; 02 Props. 12–18; 02a; 03a L1.
- **Dependencies:** 01, 04.
- **Inputs:** Positive transition counts c_j, optional explicit height samples and reference grid.
- **Outputs:** Normalized knots, polygon and staircase boundary samples, affine/convex/concave/mixed classifications.
- **Invariants:** Equal c_j iff affine polygon; staircase samples affine iff each c_j=1; distinguish interpolation and sampling.
- **Counterexamples / edge cases:** (3,2,1) convex polygon; (1,2,3) concave; (1,2,1) mixed; refining (1,1) to (2,2) changes staircase sample affinity.
- **Verification:** Independent rational slopes and second differences, exhaustive small compositions; verify normalization and consistent scaling.
- **Scope / limitations:** No pitch/emotion mapping; two samples cannot determine underlying curvature.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.
````

## Section F.3, lines 455–460

````
#### PROJECT-05 — Polygon and staircase trajectories
- **Role:** Stage D, the shape of the terminal low-to-high ending (Statements 4, 5, 13, 30). **Source:** 06 §4; 02 Props. 12–18; 02a K6/K6a; 03a L1.
- **Inputs:** a composition c of N₁ (as a `SegmentedChain` on [N₁] from 01, or a tuple). H₁ explicit height samples are optional.
- **Outputs:** knots (C_j, j/J). Polygon samples and staircase samples are each `Fraction` tuples at k = 0..N₁. A `Shape` class per representation, from {AFFINE, CONVEX, CONCAVE, MIXED}. These classes are exclusive: CONVEX here means convex and not affine.
- **Invariants:** polygon affine ⇔ all c_j equal. Staircase samples affine ⇔ all c_j = 1. Refinement keeps the polygon class but not the staircase class (F1).
- **Acceptance:** M-D1 to M-D7.
````

## Section F.5.2, stage D, lines 580–589

````
**Stage D: terminal shape (05)**
| ID | Composition of 6 | Polygon samples (k = 0..6) | Polygon | Staircase |
|---|---|---|---|---|
| M-D1 | (2,2,2) | 0, 1/6, 1/3, 1/2, 2/3, 5/6, 1 | AFFINE | samples 0, 0, 1/3, 1/3, 2/3, 2/3, 1: MIXED |
| M-D2 | (1,1,1,1,1,1) | — | AFFINE | AFFINE (only all-ones) |
| M-D3 | (3,2,1) | 0, 1/9, 2/9, 1/3, 1/2, 2/3, 1 | CONVEX | MIXED |
| M-D4 | (1,2,3) | 0, 1/3, 1/2, 2/3, 7/9, 8/9, 1 | CONCAVE | MIXED |
| M-D5 | (2,1,3) | 0, 1/6, 1/3, 2/3, 7/9, 8/9, 1 | MIXED | MIXED |
| M-D6 | Refining w₁ → 1/4: (2,2,2) → (4,4,4); (1,…,1) → (2,…,2) | — | stays AFFINE | AFFINE → MIXED (F1) |
| M-D7 | All 32 compositions of 6 | — | 4 affine, 7 convex-only, 7 concave-only, 14 mixed (convex incl. affine = p(6) = 11) | — |
````

## Section G.5.5, lines 1839–1882

````
#### G.5.5 PROJECT-05 — Polygon and staircase trajectories (version 1.0.0 accepted and published, 2026-12-02, commit `9ff243f`)

**Commands**

| Command | Request bundle | Result bundle |
|---|---|---|
| `trajectory` | `curves`: Curve (with SourceRef role `terminal_span` when n1 comes from P04) | **`curves`** (copied; consumed by I-07, I-10), `knots`, `samples`, `second_differences`, `shapes`, `SourceRef` |
| `refine` | `curve`: Curve · `factor` POS | `curves` (original and refined) · `knots`, `samples`, `shapes` for both · `refined`: Refined |
| `census` | `n` POS | `census`: CensusRow |

**A. Objects:** `P05.T.Curve`: `curve_id` PK · `n1` POS (`cols1`) · `composition` LIST⟨POS⟩ (the c_j; sum = n1; J = its length).

**B. Properties**
- `P05.T.Knot`: (`curve_id`, `j` NAT 0 … J) PK · `column` NAT (`term`) = C_j · `height` HEIGHT = j/J.
- `P05.T.Sample`: (`curve_id`, `representation` ENUM(polygon, staircase), `k` NAT 0 … n1) PK · `height` HEIGHT. `k` is a `term` index.
- `P05.T.SecondDifference`: (`curve_id`, `representation`, `k` 1 … n1−1) PK · `value` RAT.
- `P05.T.Shape`: (`curve_id`, `representation`) PK · `class` ENUM(affine, convex, concave, mixed), exclusive.
- `P05.T.CensusRow`: (`n`, `class`) PK · `count` NAT. **Polygon classification only** (the stated counts concern polygons).

**C. Relationships:** `P05.T.Refined`: (`curve_id`, `factor`) PK · `refined_curve_id` FK→Curve (each c_j × factor) · `polygon_class_same` BOOL · `staircase_class_same` BOOL.

**D. Operations**

| Op | Definition |
|---|---|
| OP.POLYGON | for C_j ≤ k ≤ C_{j+1}: y_k = j/J + (k − C_j)/(c_{j+1} J) |
| OP.STAIRCASE | y_k = j/J with j = max{ j : C_j ≤ k } (02a K6a) |
| OP.CLASSIFY | Δ²: all 0 → affine; all ≥ 0 → convex; all ≤ 0 → concave; else mixed |
| OP.REFINE | multiply every c_j by `factor`; classify both representations; compare |
| OP.CENSUS | classify the polygons of all 2^(n−1) compositions of n |

**E. Verification**

| ID | Condition | Source |
|---|---|---|
| P05.V1 | y₀ = 0, y_{n1} = 1, samples non-decreasing | |
| P05.V2 | polygon affine ⇔ all c_j equal | 02 Prop 13 |
| P05.V3 | staircase affine ⇔ all c_j = 1 | 02a K6a |
| P05.V4 | refine: `polygon_class_same` is always true; `staircase_class_same` may be false | 02 Prop 14; F1 |
| P05.V5 | census: Σ counts = 2^(n−1); affine = τ(n); affine + convex = p(n); affine + concave = p(n) | 06 §5 |

**F. Errors:** P05.E1 InputError/`schema`: composition sum ≠ n1, a part ≤ 0, an empty composition, factor ≤ 0.

**G. Integration:** Curve and Knot → 07 (I-07); Curve and Shape → 08 (I-10); census → 09 (I-13); VERIFY with 06.
````

## Section G.7.2, stage D, lines 2213–2218

````
**D — P05 `trajectory` (c = (2, 2, 2))**
- Knots: (j, term, height) = (0, 0, 0), (1, 2, 1/3), (2, 4, 2/3), (3, 6, 1).
- Polygon samples 0, 1/6, 1/3, 1/2, 2/3, 5/6, 1 → affine.
- Staircase samples 0, 0, 1/3, 1/3, 2/3, 2/3, 1 → Δ² = 1/3, −1/3, 1/3, −1/3, 1/3 → mixed.
- `refine` ×2: (4, 4, 4) is polygon affine (same); (1, 1, 1, 1, 1, 1) → (2, …, 2) changes staircase affine → mixed.
- `census` n = 6: affine 4, convex 7, concave 7, mixed 14.
````

## 02 §10, Definition 16, Propositions 13 and 14, lines 3500–3532

````
## 10. Low-to-high trajectories: linear and curved (Statements 4, 5, 7, 9, 12, 13, 26, 27, 30; JOB-15)

**Definition 16 (Low-to-high trajectory; C6).** A trajectory is a sequence $y_0,\dots,y_N$ with $N=N_1$, $y_k\in[0,1]$, $y_0=0$ and $y_N=1$. It is **low-to-high** if, in addition, it is non-decreasing. For $1\le k\le N-1$, define the second difference $\Delta^2y_k=y_{k+1}-2y_k+y_{k-1}$.
- **Affine (linear):** $\Delta^2y_k=0$ for all $1\le k\le N-1$. With $y_0=0$ and $y_N=1$, this forces $y_k=k/N$, which is automatically increasing.
- **Convex:** $\Delta^2 y_k\ge 0$ for all such $k$. **Curved convex:** convex and not affine.
- Convexity alone does not imply increase. Example: $1, 0, 1$ is convex but not low-to-high.

There are two candidate sources for $y_k$:

**$H_1$ (external height).** A function $h:[t_a,t_b]\to[0,1]$ is given from outside the row structure, and $y_k=h(t_a+kw_1)$. Its meaning, whether pitch, register, intensity or something else, is not fixed. The README says pitch is not agreed.

**$H_2$ (row-level height).** *I guess, from Statement 7 "from low row to high row" and Statement 5 "count the temporary rows to find the column count".* The gesture passes through levels $0,1,\dots,J$, with $J\ge 1$. It dwells $c_j\in\mathbb Z_{>0}$ Row 1 columns at level $j-1$ before stepping to level $j$. So $N_1=\sum_j c_j$. Its **knots** are $P_0=(0,0)$ and $P_j=(C_j,\,j/J)$, where $C_j=c_1+\dots+c_j$. The trajectory is the polygon through the knots.

### Results under $H_1$

**Proposition 12 (The grid does not create the shape).** If $h$ is affine, the samples are affine for every $w_1$. If $h$ is strictly convex and $N\ge 2$, the samples are curved convex for every $w_1$.
*Proof.* Equal steps of an affine function are equal. A strictly convex function lies strictly below each chord, so $\Delta^2y_k>0$. ∎

### Results under $H_2$

**Proposition 13 (Shape equals the dwell pattern).** The polygon slopes are $1/(J c_j)$. Therefore:
- the polygon is affine $\iff$ $c_1=c_2=\dots=c_J$;
- it is convex ("stays low, then rises") $\iff$ $c_1\ge c_2\ge\dots\ge c_J$;
- it is curved convex $\iff$ the sequence is non-increasing and not constant.

*Proof.* A polygon is convex exactly when its successive slopes do not decrease, and affine exactly when they are equal. ∎

**Corollary 13.1 (Statement 5, formally).** "Traditional music can move from a low row across a single column" corresponds to $c_j=1$ for all $j$: affine, with $N_1=J$. "A mixture … must traverse several columns" with a long early dwell corresponds to, say, $c=(3,2,1)$: curved convex, with $N_1=6>J=3$.

**Counterexample 13.2 ("more columns" is not enough).** $c=(2,2,2)$ uses more columns than $(1,1,1)$ but is still affine. What makes a curve is the **unequal distribution** of columns, not their number.
*I guess Statement 9's "column difference with less = linear and more = curved" is best read as the differences $c_j-c_{j+1}$: all zero means linear, positive means curved. This differs from a plain count of columns.*

**Proposition 14 (Scale invariance).** Refining Row 1 by a factor $n$ ($w_1\to w_1/n$) replaces every $c_j$ by $n c_j$ and leaves the shape class unchanged. Under $H_2$, too, the column size alone does not create the shape, in agreement with the README's interpretation of Statement 27 that "width ratios alone [do not] establish graph curvature".
````

## 02a, K6 and K6a, lines 3617–3625

````
| # | Location in 02 | Correction |
|---|---|---|
| K1 | Finding 4.4 | S-fit is **not** inconsistent with the README. Statement 8 says that individual sound boundaries are *not automatically* Row 1 boundaries. S-fit makes them Row 1 boundaries *by construction*, which is **more than the README requires** but not prohibited. G-fit is the primary candidate. S-fit is retained as a legitimate stricter candidate for cases where it is appropriate. Neither is declared invalid. |
| K2 | Definition 7 | That groups in a row do not overlap is a **modeling assumption**, not something the README establishes. The **empty row**, with no groups, has no interval $I_r$ and no boundary set. It is excluded from every statement that needs either. |
| K3 | Proposition 4.1 | This gives the **declared period**: the coarsest G-fit width for the given decomposition into groups is $P$. The **fundamental period** $P_0$ is the smallest positive shift that maps the loop's event pattern onto itself, regarded as periodic. The set of such shifts is a discrete subgroup of $\mathbb R$, so it is $P_0\mathbb Z$, and therefore $P\in P_0\mathbb Z$. A group can contain a smaller repeat. Example: $G$ is itself two copies of a block $H$, so $P_0=P/2$. The declared and fundamental periods are distinct notions. |
| K4 | Definition 14 | The lattice $\Lambda_1$ *covers* the piece geometrically. Covering does not mean that each Row 1 column contains sound. "Sound in every column" (Statement 2) is a separate **occupancy** property and is not implied. |
| K5 | Proposition 11 | This is **conditional**. It holds under (i) the proposed formalization of Statement 32, finish line $t^\ast=b_3$, and (ii) a Row 1 that contains the group-boundary lattice (M1 or M4). It is not an independently demonstrated narrative or physical coordinate. The column count $N_1$ additionally requires $t_b>t_a$ and $t_b\in\Lambda_1$. |
| K6 | Proposition 13 | **Terminology:** $c_j$ is the number of columns used by **transition $j$**, the rise from level $j-1$ to level $j$, and not a "dwell". Proposition 13 concerns the **polygon** through the knots, meaning linear interpolation. A literal dwell-then-step gives a different representation, the **staircase**, treated in K6a. Neither representation describes every possible underlying height function. |
| K6a | new | **Proposition 13S (Staircase).** In the staircase representation, $y$ stays at $(j-1)/J$ for the $c_j$ columns of transition $j$ and reaches $j/J$ at knot $C_j$. Sampled at the column lines $k=0,\dots,N_1$, it is affine **if and only if every $c_j=1$**, equivalently $N_1=J$. *Proof.* The samples are non-decreasing from $0$ to $1$. Affine means all $N_1$ increments are equal to $1/N_1>0$. Any $c_j\ge2$ produces a zero increment. If all $c_j=1$, then $y_k=k/J$ with $N_1=J$. ∎ *I guess this is a second exact reading of Statement 5's "traditional music can move from a low row across a single column". Under the staircase, linear means single-column transitions and nothing else.* |
````

## 03, Proposition 5.4, lines 3747–3761

````
**Proposition 5.4 (Counting all shapes).** Fix the total $N$ and let $J$ vary. Let $p(N)$ be the number of partitions of $N$, that is, the number of compositions with non-increasing parts. Then:

| Shape (polygon) | Condition on $c$ | Number of structures |
|---|---|---|
| all | any composition | $2^{N-1}$ |
| convex (includes affine) | non-increasing | $p(N)$ |
| concave (includes affine) | non-decreasing | $p(N)$ |
| affine | constant | $\tau(N)$ |
| mixed (neither) | — | $2^{N-1}-2p(N)+\tau(N)$ |

*Proof.* There are $2^{N-1}$ compositions of $N$ (a standard fact). Non-increasing compositions are partitions, and reversing them gives the non-decreasing ones. A composition is both non-increasing and non-decreasing iff it is constant. The mixed count follows by inclusion–exclusion. ∎
*Check:* $N=3$ gives $4-6+2=0$ mixed. $N=4$ gives $8-10+3=1$ mixed, namely $(1,2,1)$. *(Confirms 02a K9.)*
*Observation:* $\tau(N)$ grows slower than any power of $N$, while $2^{N-1}$ grows exponentially. As $N$ grows, linear endings become a vanishing fraction of all endings. This is pure counting. It is not a musical probability, because no probability model of music is assumed.

---
````

## 03a, L1 and L3, lines 3908–3912

````
| # | Location | Correction |
|---|---|---|
| L1 | 02a K6a (Prop. 13S) | Only the **samples at column lines** are affine when all $c_j=1$. The continuous staircase function is piecewise constant with jumps, and it is never affine. The rest of Parts I–III keep this distinction. |
| L2 | 02a K3 | The fundamental period needs a **non-empty, locally finite** periodic pattern, for example the set of event start times extended periodically, that is invariant under some $P>0$. Then the invariance group is a non-trivial discrete subgroup of $\mathbb R$, which has the form $P_0\mathbb Z$. Without these assumptions it can fail: an empty pattern is invariant under every translation, and there is no smallest positive period. |
| L3 | 03 Props. 5.1–5.2 | $\tau(N)$ counts **affine transition structures**, meaning the ways of dividing the rise. It does not count different geometric lines. With normalized endpoints, every affine polygon is the same line $y=x$. So for a prime $p$, there are "two linear transition structures tracing one geometric line". The divisors $1$ and $p$ distinguish the **internal division**, not the shape. *Under the staircase (L1), the two do differ: $(J,c)=(1,p)$ is flat and then jumps, so its samples are not affine. Only $(p,1)$ has affine samples.* |
````
