# PROJECT-02 governing passages

**Component:** Independent uniform column fitting. Quoted for the candidate of Assignment 77.

These quotations are copied from the original Mathematical Machine README.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Line numbers are positions in that file. Text inside a quotation block is the source. Sentences in it that call a component accepted, published, or frozen are history of the original machine and are not a status of Mathematical Machine V2. Later clarifications govern earlier wording, and §G governs §F.

## Active plan, section C, lines 53–63

````
### PROJECT-02 — Independent uniform column fitting

- **Source:** 06 §3; 02 Props. 2–4; 02a.
- **Dependencies:** 01 for finite unit representation only.
- **Inputs:** Finite rational group or sound boundary sets, explicit fitting mode.
- **Outputs:** Exact coarsest width and canonical lattice representative, or a distinct unconstrained/unsupported result.
- **Invariants:** All selected boundaries belong to the lattice; any other fitting width divides the coarsest in integer multiples. G-fit and S-fit remain separate.
- **Counterexamples / edge cases:** Empty/singleton sets have no greatest width; arbitrary incommensurable reals may not fit; declared loop period need not be intrinsic fundamental period.
- **Verification:** Use independent integer scaling and enumeration of common divisors; test translated and rational inputs, distinct group/sound cases.
- **Scope / limitations:** Rational exact fitting only initially; no inference of meaningful rhythm or approximate fit.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.
````

## Section F.3, lines 420–425

````
#### PROJECT-02 — Independent uniform column fitting
- **Role:** Stage A (Statements 16, 28, 29). Each temporary row gets its own coarsest uniform columns. **Source:** 06 §3; 02 Props. 1–4; 02a K1.
- **Inputs:** `RowData(row_id, groups, sounds)`, where groups and sounds are tuples of `Interval(start, end)` with rational endpoints and start < end. There is also a **required** `FitMode` (`G_FIT` or `S_FIT`), with no default. *Engineering decision:* the minimal row representation lives here because 02 is the first component to need it, and 04 reuses it.
- **Outputs:** `boundaries(row, mode)` (sorted tuple). `fit(...)` returns either `Fitted(row_id, mode, lattice=Lattice(φ, g))` or `Unconstrained(row_id, mode, reason)` (for 0 or 1 boundary point). `Lattice` provides `contains(t)` and `index_of(t)` returning `int | OffGrid`. `UnsupportedInput` is also defined here.
- **Invariants:** every boundary lies on the lattice. Any other fitting width is g/n for an integer n. g^G is an integer multiple of g^S, and the two modes are never mixed.
- **Acceptance:** M-A1 to M-A4, N-2, N-3.
````

## Section F.5.1, fixture M, lines 522–548

````
#### F.5.1 Fixture M (main)

| Item | Value |
|---|---|
| Piece span | [0, 13] |
| Row 2, Group A (phase A) | groups [0,2], [2,4]; sounds [0, 3/2], [3/2, 2], [2, 7/2], [7/2, 4] *(corrected, AR-1: each group is the span of its sounds, 02 Prop 1)* |
| Row 3, Group B (phase B) | groups [4, 11/2], [11/2, 7], [7, 17/2], [17/2, 10]; sounds [4, 5], [5, 11/2], [11/2, 13/2], [13/2, 7], [7, 8], [8, 17/2], [17/2, 19/2], [19/2, 10] *(corrected, AR-1)* |
| Finish line | t* = b₃ = 10 |
| Terminal end | t_b = 13 |
| Terminal composition | c = (2, 2, 2) |
| Story graph | states A, A1, M, B1, B2, B3, B; edges A→A1→M→B1→B2→B3→B and B→B3 |
| Main path, goal | γ = (A, A1, M, B1, B2, B3, B); goal {B} |
| Phase assignment and Row 1 index range of every step | phase A: step 1 A→A1 [0, 4], step 2 A1→M [4, 8]; phase B: step 3 M→B1 [8, 11], step 4 B1→B2 [11, 14], step 5 B2→B3 [14, 17], step 6 B3→B [17, 20] |
| Supplied | β = SUCCESS; c* = 2 |

**Catalogue fixture C (for M-G5)**, attribute universe {completed, incomplete, success, disappointment, affine, non-affine}. Each item has exactly one of each complementary pair (05a P5):

| Item | Terminal c | Attributes |
|---|---|---|
| E1 | (2,2,2) | completed, success, affine |
| E2 | (3,2,1) | completed, success, non-affine |
| E3 | (2,2,2) | completed, disappointment, affine |
| E4 | (3,2,1) | completed, disappointment, non-affine |

E5, the incomplete episode, is **not** in C. It is a separate fixture: path (A, A1, M, B1), no terminal, no β.

**Sound-alignment variant M′:** fixture M with Row 2's group 0 sounds changed to [0, 5/4], [5/4, 2] (AR-1 form). G-fit, M1 and Row 1 are unchanged, because sounds are not required under G-fit. Under S-fit the Row 2 width would change.
````

## Section F.5.2, stage A, lines 552–558

````
**Stage A: fitting (02)**
| ID | Check | Expected |
|---|---|---|
| M-A1 | G-boundaries of Row 2 / Row 3 | {0, 2, 4} / {4, 11/2, 7, 17/2, 10} |
| M-A2 | G-fit | Row 2: g₂ = 2, φ₂ = 0. Row 3: g₃ = 3/2, φ₃ = 1 (4 mod 3/2) |
| M-A3 | S-fit | g₂^S = 1/2, g₃^S = 1/2. g^G/g^S = 4 and 3 (integers, as required) |
| M-A4 | Group skeletons in their own units (01) | Row 2: (1, 1) on [2]. Row 3: (1, 1, 1, 1) on [4] |
````

## Section G.5.2, lines 1667–1729

````
#### G.5.2 PROJECT-02 — Independent uniform column fitting (version 1.0.0 accepted and published, 2026-12-02, commit `6ce4845`)

*Synchronized with the accepted production container (ChatGPT, stage-2 approval): the readings R-1 … R-10 of PROJECT-02's COMPLETION_RECORD §7.2 are applied below, marked "(accepted R-n)".*

**Commands**

| Command | Request bundle | Result bundle | Operations |
|---|---|---|---|
| `fit-rows` | `rows`: Row · `sounds`: Sound · `modes` LIST⟨ENUM(G, S)⟩ | `rows`, `sounds` (both copied; consumed by I-04 and I-18), `groups`, `boundaries`, `fits`, `lattices`, `memberships`, `gaps` | OP.BOUNDARIES, OP.FIT |
| `fit-set` | `sets`: BoundarySet (direct boundary sets; **may be empty or a singleton**; each with an explicit `mode`) | `fits`, `boundaries` (accepted R-7), `lattices`, `memberships`, `gaps` (the last four may be empty: R-8) | OP.FIT |
| `skeleton` | `rows`, `sounds` (as `fit-rows`, G-fit; at most one row per phase, C5) | `skeletons`: GroupSkeleton · `chains`: P01 Chain · `blocks`: SkeletonBlock (accepted R-7) | OP.BOUNDARIES, OP.FIT, OP.SKELETON |

**A. Objects**
- `P02.T.Row`: `row_id` ID PK · `phase` ENUM(A, B). For the episode model, exactly one A row and exactly one B row (AR-4).
- `P02.T.Sound`: (`row_id` FK, `group_index` NAT, `sound_index` NAT) PK · `start` TIME (u) · `end` TIME (u) · `attribute` TEXT (O). end > start.
- `P02.T.BoundarySet` (request): `set_id` ID PK · `mode` ENUM(G, S, given) · `points` LIST⟨TIME⟩ (strictly increasing; **may have 0 or 1 points**).
- `P02.T.Group` (derived): (`row_id`, `group_index`) PK, `row_id` FK→Row (accepted R-6) · `span_start` = min start · `span_end` = max end of the group's sounds (02 Prop 1). **No requirement that sounds fill the span** (AR-1 qualification): gaps inside a group are allowed; only the outer endpoints define the span.
- `P02.T.Boundary` (derived): (`set_id`, `boundary_index`) PK, `set_id` FK→Fit (accepted R-6) · `t` TIME. For `fit-rows`, `set_id` = `<row_id>.<mode>`; G = group span endpoints, S = all sound endpoints.

**B. Properties**
- `P02.T.Fit`: `set_id` PK · `row_id` ID (C: from `fit-rows`; FK→Row) · `mode` ENUM(G, S, given) (R) · `status` ENUM(fitted, unconstrained) · `lattice_id` ID (C: fitted) · `reason` TEXT (C: unconstrained, "fewer than 2 boundary points"). `lattice_id` FK→Lattice, optional as it is conditional (accepted R-6).
- `P02.T.Lattice`: `lattice_id` PK · `width` WIDTH (u) = the generator of D(B) · `offset` OFFSET (u) = B₀ mod width.

**C. Relationships**
- `P02.T.Membership`: (`set_id`, `boundary_index`) PK, FK→Boundary · `native_index` INT (`nat(L)`).
- `P02.T.Gap`: (`set_id`, `gap_index`) PK, `set_id` FK→Fit (accepted R-6) · `gap` RAT (u, > 0) · `multiple` POS = gap/width.
- `P02.T.GroupSkeleton`: `row_id` PK · `chain_id` FK→Chain, where n = (last span_end − first span_start)/width_G, with a cut at **every** group start and end inside the span (native index minus that of the first start). **Corrected (R2-3):** with gaps between groups (allowed by AR-2), the gap intervals are blocks too, so the skeleton has group blocks **and gap blocks**.
- `P02.T.SkeletonBlock`: (`row_id`, `block_index`) PK, `row_id` FK→GroupSkeleton (accepted R-6) · `kind` ENUM(group, gap) · `group_index` NAT (C: kind = group) · `length` POS (`cols(L)`).

  M-A4 (no gaps): row2 → (1, 1) on [2]; row3 → (1, 1, 1, 1) on [4], all `group`. Example with a gap: groups [0, 2] and [4, 6], width 2 → chain (1, 1, 1) on [3] with kinds group, gap, group.

**D. Operations**

| Op | Definition | Notes |
|---|---|---|
| OP.BOUNDARIES | groups from sounds; B^G = span endpoints; B^S = all sound endpoints | |
| OP.FIT | width g = gcd of consecutive gaps (exact rational gcd); offset = B₀ mod g; fewer than 2 points → unconstrained | 02 Prop 2, Cor 2.1 |
| OP.INDEX | (lattice, t) → INT, or `off-grid`: q = (t − φ)/w is an integer iff its denominator = 1 | **library function**; the only u → integer conversion (U1) |
| OP.SKELETON | the GroupSkeleton via P01 `SegmentedChain` | BUNDLED 01 (AR-12) |

**E. Verification**

| ID | Condition | Source |
|---|---|---|
| P02.V1 | every sound has end > start | |
| P02.V2 | B^G ⊆ B^S | 02 Prop 1 |
| P02.V3 | every `native_index` is an integer | exact fit |
| P02.V4 | **coarsest:** gcd of all `multiple` = 1 | 02 Cor 2.1 |
| P02.V5 | for a row fitted in both modes: width_G / width_S is a positive integer | 02 Prop 3 |
| P02.V6 | 0 ≤ offset < width | E-3 |
| P02.V7 | groups of a row do not overlap: span_end_k ≤ span_start_{k+1} (AR-2, a modelling restriction) | |
| P02.V8 | skeleton: group blocks have length (span_end − span_start)/width_G; gap blocks have the gap length / width_G; blocks are in **chronological order**; group blocks may be adjacent (no gap block between groups that meet), while two gap blocks are never adjacent; Σ lengths = n | M-A4; AR-18 |

**F. Errors and non-existence**

| ID | Kind | Condition |
|---|---|---|
| P02.E1 | InputError/`schema` | **malformed sound data:** end ≤ start; key gaps (group or sound indices not 0 … k−1); a row with no sounds; overlapping groups; phase not unique when `skeleton` or the episode needs it |
| P02.E2 | InputError/`schema` | `fit-set` points not strictly increasing |
| P02.N1 | non-existence (exit 0) | `unconstrained`: **only** from an empty or singleton boundary set; malformed rows never become `unconstrained` |
| P02.E3 | UnsupportedInput | a float |

**G. Integration:** Lattice and Fit → 03 (I-01, I-02); Row, Sound, Group, Boundary, Fit → 04 (I-04).
````

## Section G.7.2, stage A, lines 2187–2197

````
**A — P02 `fit-rows`, modes G and S**

| set_id | B | width | offset | native (G) | multiples | V4 |
|---|---|---|---|---|---|---|
| row2.G | 0, 2, 4 | 2 | 0 | 0, 1, 2 | 1, 1 | ✓ |
| row2.S | 0, 3/2, 2, 7/2, 4 | 1/2 | 0 | — | 3, 1, 3, 1 | ✓ |
| row3.G | 4, 11/2, 7, 17/2, 10 | 3/2 | 1 | 2, 3, 4, 5, 6 | 1, 1, 1, 1 | ✓ |
| row3.S | 4, 5, 11/2, 13/2, 7, 8, 17/2, 19/2, 10 | 1/2 | 0 | — | 2, 1, 2, 1, 2, 1, 2, 1 | ✓ |

- P02.V5: width_G/width_S = 4 for row2 and 3 for row3.
- `skeleton`: row2 (1, 1) on [2]; row3 (1, 1, 1, 1) on [4].
````

## 02, Definition 7 to Proposition 1, lines 3343–3358

````
## 3. Temporary rows (Statements 1, 2, 7, 11, 21–23, 28–29; JOB-07)

**Definition 7 (Row, boundary sets).** A **temporary row** $R_r$ ($r\ge 2$) is a finite set of groups whose spans overlap only at their endpoints. It has two boundary sets:
- the **group-boundary set** $B^{G}_r$, the endpoints of all group spans;
- the **sound-boundary set** $B^{S}_r$, all $s_e$ and $f_e$ for events in the row.

A row is **non-degenerate** for a boundary set $B$ if $B$ has at least two distinct points. Every row with at least one group is non-degenerate for both sets, because a span has positive length.

**Proposition 1.** $B^G_r \subseteq B^S_r$.
*Proof.* A span's endpoints are $\min s_e$ and $\max f_e$, and both are sound boundaries. ∎

**Definition 8 (Row interval and temporal relations).** Let $I_r = [a_r,b_r]$ be the smallest interval containing all of $R_r$'s spans. Two rows **overlap**, **meet** ($b_2=a_3$ or $b_3=a_2$), are **disjoint**, or one **contains** the other, in the usual sense. No relation is imposed. *(README: no universal ordering is established.)*

*I guess Statement 23, "the Group A sound plays and transitions into the Group B sound", read with Statement 28, "Rows 2 and 3 represent Points A and B", makes **meets** the primary case: Row 2's journey ends where Row 3's begins. The model still allows every relation.*

---
````

## 02 §4, Definitions 9 to 11, Fact F1, Propositions 2 and 3, lines 3360–3402

````
## 4. Independent uniform column fitting — Stage A (Statements 16, 28, 29; JOB-08)

**Definition 9 (Uniform column structure).** For $\varphi\in\mathbb R$ and $w>0$, the structure $\Lambda(\varphi,w)$ has columns $C_k=[\varphi+kw,\varphi+(k+1)w)$ for $k\in\mathbb Z$ and border lattice $\varphi+w\mathbb Z$. All columns have width $w$, so their width variance is $\sigma^2=0$ automatically. *(Statement 29: "uniform columns", "not … vary randomly between large and small".)*

**Definition 10 (Exact fit).** A set $B$ **fits** $\Lambda(\varphi,w)$ if $B\subseteq\varphi+w\mathbb Z$.
- **Group-boundary fit (G-fit):** $B=B^G_r$. Every group starts and ends on a column line, so "columns divide evenly into each row's musical groups" (Statement 28).
- **Sound-boundary fit (S-fit):** $B=B^S_r$. Every sound starts and ends on a column line.

**Definition 11 (Difference group).** $D(B)=\langle b-b' : b,b'\in B\rangle_{\mathbb Z}$, the additive subgroup of $\mathbb R$ generated by the gaps.

**Fact F1 (Subgroups of $\mathbb R$; C1, C2).**
(a) A subgroup generated by finitely many reals is either $\{0\}$, or cyclic $g\mathbb Z$ with a unique $g>0$, or dense.
(b) It is $\{0\}$ or cyclic **if and only if** its generators are pairwise commensurable, meaning every ratio of two non-zero generators is rational. Rational generators are one sufficient case. Generators $\sqrt2$ and $2\sqrt2$ are another, with $g=\sqrt2$.
(c) Every subgroup of $w\mathbb Z$ is $\{0\}$ or cyclic.
(d) $D(B)=\{0\}$ exactly when $B$ has at most one point.

**Proposition 2 (Widths that fit).** Let $B$ be non-degenerate. Then $\exists\varphi: B\subseteq\varphi+w\mathbb Z \iff D(B)\subseteq w\mathbb Z$.
*Proof.* (⇒) Gaps between lattice points are in $w\mathbb Z$, which is closed under integer combinations. (⇐) Take $\varphi=b_0\in B$. Then $b-b_0\in D(B)\subseteq w\mathbb Z$. ∎

**Corollary 2.1 (Coarsest width).** If $B$ is non-degenerate and $D(B)=g\mathbb Z$ with $g>0$, the fitting widths are exactly $g/n$ for $n=1,2,3,\dots$. The **coarsest fit** is $g$. Write $g^G_r$ and $g^S_r$ for the two kinds of boundary set.

**Corollary 2.2 (No exact fit).** If $D(B)$ is dense, no width fits. This happens when two gaps have an irrational ratio.

**Remark 2.3 (Degenerate sets; C1).** If $B$ has at most one point, every $w>0$ fits, so no coarsest fit exists. Non-degeneracy is always assumed below.

**Remark 2.4 (Meaning; C3).** Exact fit is not limited to notated music. Recorded digital audio has rational sample positions, so $D(B)$ is cyclic there too. However, the resulting $g$ may be tiny, as small as one sample period, and then it says nothing musical. **Existence of a coarsest fit is a mathematical fact. Whether it is a musically meaningful width is a separate question.**

**Proposition 3 (G-fit compared with S-fit).** For a row with commensurable sound boundaries:
1. $D(B^G_r)\subseteq D(B^S_r)$, so $g^G_r$ is an integer multiple of $g^S_r$.
2. Every S-fitting structure G-fits as well. The converse is false.

*Proof.* (1) follows from Proposition 1, since a subgroup of $g^S\mathbb Z$ is generated by a multiple of $g^S$ (F1(c)). (2) follows from Proposition 1 and Definition 10. ∎

**Counterexample 3.1.** Row 2 has groups with spans $[0,4]$ and $[4,8]$, and one sound in the first group lasts $[0,1.5]$. Then $g^G_2=4$ and $g^S_2=\tfrac12$. The two notions give different widths.

**Counterexample 3.2.** Replace $1.5$ with $\sqrt2$. G-fit still gives $4$, but $D(B^S_2)\ni 4,\sqrt2$ is dense, so no exact S-fit exists.

**Finding 4.4 (Which candidate matches the README).** Under S-fit, every individual sound boundary lies on the fitted lattice. After merging (§7), it also lies on Row 1's lattice. The README's interpretation of Statement 8 says: *"Individual sound onsets and offsets are not automatically Row 1 boundaries."* G-fit respects this, and S-fit does not. Under G-fit, every sound still lies inside the whole columns its group occupies, so the structure "fits the entire set of sounds in the row" (Statement 29) in a covering sense.
*I guess G-fit is the primary candidate, and S-fit is a stricter alternative kept for comparison.* Unless stated otherwise, $g_r$ below means $g^G_r$.

**Proposition 4.1 (A loop's natural width).** A row that is a single loop of period $P$ (Definition 6) has $g^G=P$.
*Proof.* $B^G=\{a, a+P, \dots, a+KP\}$, so $D=P\mathbb Z$. ∎
*So the 4-and-3 example of Statement 18 is two loops, of periods 4 and 3.*
````

## 02a, K1 and K2, lines 3617–3620

````
| # | Location in 02 | Correction |
|---|---|---|
| K1 | Finding 4.4 | S-fit is **not** inconsistent with the README. Statement 8 says that individual sound boundaries are *not automatically* Row 1 boundaries. S-fit makes them Row 1 boundaries *by construction*, which is **more than the README requires** but not prohibited. G-fit is the primary candidate. S-fit is retained as a legitimate stricter candidate for cases where it is appropriate. Neither is declared invalid. |
| K2 | Definition 7 | That groups in a row do not overlap is a **modeling assumption**, not something the README establishes. The **empty row**, with no groups, has no interval $I_r$ and no boundary set. It is excluded from every statement that needs either. |
````

## 06 §3, lines 2580–2605

````
## 3. Part I — Independent fitting and the uniform merger

**Exact fit (Definition).** A boundary set $B$ fits $\Lambda(\varphi,w)$ if $B\subseteq\varphi+w\mathbb Z$.
- **G-fit** uses group boundaries. It is the primary candidate, consistent with Statement 8: individual sounds are not automatically Row 1 boundaries.
- **S-fit** uses sound boundaries. It is a stricter candidate, retained and not prohibited.

**Proposition (02 Prop. 2, Cor. 2.1).** Let $B$ have at least two points. Then $B$ fits some $\Lambda(\varphi,w)$ iff $D(B)\subseteq w\mathbb Z$. If the gaps are commensurable, $D(B)=g\mathbb Z$ and the fitting widths are exactly $g/n$. **Each row therefore has a unique coarsest uniform width $g_r$.**
- Incommensurable gaps give no exact fit.
- One-point sets fit every width.
- Rational data always fit, but $g$ may be musically meaningless (02 Remark 2.4).

**G-fit vs S-fit (02 Prop. 3).** $g^G_r$ is a multiple of $g^S_r$, and the two can differ (CE 3.1).

**Merger (02 Props. 7–9; 05 Prop. 6.1).**
- **M1, common subdivision:** $w_1=\gcd(g_2,g_3,\varphi_2-\varphi_3)$. With a shared boundary this is $\gcd(g_2,g_3)$. Both native systems survive intact inside it.
  - **Existence (F2):** this greatest positive common subdivision exists **only when $g_2$, $g_3$ and $\varphi_2-\varphi_3$ are commensurable**, so that $D(B_2\cup B_3)$ is cyclic. For incommensurable widths or offset differences, no positive common subdivision exists (02 Prop. 7; Fact F1 in 02 §4).
- **M2, common cycle:** the lattices meet iff $\varphi_2-\varphi_3\in g_2\mathbb Z+g_3\mathbb Z$, and then they meet every $\operatorname{lcm}(g_2,g_3)$.
- **Product identity:** $\gcd\cdot\operatorname{lcm}=g_2g_3$.
- **M1 is the coarsest uniform structure containing both rows' boundaries** (02 Prop. 10.1). This is a consequence of the exact-fit definition, not a decree.
- **Different origins** can share a subdivision ($\tfrac12$) and yet never share a column line: $B_2=\{0,4,8\}$, $B_3=\{\tfrac12,\tfrac72,\tfrac{13}2\}$.

**Row 1 (02 Def. 14; 02a K4–K5).** Row 1 receives $\Lambda_1=\Lambda(\varphi_1,w_1)$ and covers the piece. Coverage is not occupancy (sound in every column). Under M1, the finish line $t^\ast=b_3$ lies on $\Lambda_1$. This is **conditional** on that formalization of Statement 32.

**Approximate fit (02 §4.2).** It is ill-posed without extra conditions. Small widths always fit (CE 4.2a), and a short span lets every width fit (CE 4.2b). This is an open problem.

---
````
