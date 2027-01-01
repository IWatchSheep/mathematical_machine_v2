# PROJECT-09 governing passages

**Component:** Common mathematical representations. Quoted for the candidate of Assignment 77.

These quotations are copied from the original Mathematical Machine README.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Line numbers are positions in that file. Text inside a quotation block is the source. Sentences in it that call a component accepted, published, or frozen are history of the original machine and are not a status of Mathematical Machine V2. Later clarifications govern earlier wording, and §G governs §F.

## Active plan, section C, lines 137–147

````
### PROJECT-09 — Common mathematical representations

- **Source:** 06 §§8–9; 05, 05a.
- **Dependencies:** 01–08.
- **Inputs:** Finite ordered units tagged with musical, arithmetic or journey interpretation and explicit metadata.
- **Outputs:** Structural projections, reversible cut/composition mappings, correspondence checks and information-loss report.
- **Invariants:** Preserve N, order, lengths and equality; distinguish bijections on skeletons from many-to-one projections of full objects.
- **Counterexamples / edge cases:** Different sounds, heights or story states can project to identical partitions; terminal N need not equal cycle length.
- **Verification:** Round-trip finite skeletons and compare independent project outputs; exhibit noninjective full-object projections.
- **Scope / limitations:** No equivalence of complete music and storytelling; no reconstruction of forgotten meaning.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.
````

## Section F.3, lines 488–493

````
#### PROJECT-09 — Common mathematical representations
- **Role:** Part IV. Every reading is projected onto the unit chain, and the losses are reported. **Source:** 06 §§8–9; 05, 05a.
- **Inputs:** outputs of 01–08 for a fixture.
- **Outputs:** `Projection(reading, chain)` for each reading (Row 1 columns, arithmetic sum, story steps), skeleton round trips, correspondence checks (05 Bijections 2.1, 3.1, 4.1, 6.2, 7.1), and an `InformationLossReport(preserved, forgotten)`.
- **Invariants:** N, order, block lengths and equality are preserved. Skeleton bijections are kept distinct from many-to-one projections of full objects. At least one non-injectivity witness is shown.
- **Acceptance:** M-H1 to M-H4.
````

## Section F.5.2, stage H, lines 617–622

````
| ID | Check | Expected |
|---|---|---|
| M-H1 | Row 1 reading of the episode | (8, 12, 6) on [26]; arithmetic 26 = 8 + 12 + 6 |
| M-H2 | Story-step reading | γ has 6 steps, phases (2, 4) on [6]. **It differs from M-H1**, because the unit is a step, not a column. The 05a P7 skeleton applies only when steps are measured in Row 1 units |
| M-H3 | Non-injectivity | integer twin fixture (Row 2 groups of 4, Row 3 groups of 3, w₁ = 1, span [0, 26]) gives the same skeleton (8, 12, 6). So do E1 and E3, which have different β |
| M-H4 | Information-loss report | forgotten: w₁ = 1/2 and all durations, sound attributes, heights, offsets, G/S mode, states, graph, goal, β. Preserved: N = 26, block order, lengths, equality, cuts |
````

## Section G.5.9, lines 2008–2056

````
#### G.5.9 PROJECT-09 — Common mathematical representations (version 1.0.0 accepted and published, 2026-12-03, commit `8971a7d`)

**Commands**

| Command | Request bundle | Result bundle |
|---|---|---|
| `project` | `fixtures`: FixtureReadings (Episode, skeleton **Chain** and Phase from P07; composition) · `unions` (O): P03 Union with its **Chain** (I-12) | `projections`: Projection · `chains` · `witnesses`: Witness |
| `correspond` | `n` POS · `counts`: P01 CountResult (**I-20**) · `census`: P05 CensusRow (I-13) · `arithmetic`: P06 Class, CoprimePair, FactorPair, SquareFactor (I-14) — all with SourceRef | `correspondences`: Correspondence |
| `losses` | *(every table of this request is keyed by (`fixture_id`, source key…), filled by `fixture-qualified` maps)* · `fixtures`: two FixtureReadings; their full objects arrive as contributions: `sounds` (P02, I-18), `row1` (P04, I-21), `journeys`, `states`, `edges`, `goals` (P07, I-19), `outcomes` (P08, I-17) | `losses`: Loss |

**A. Objects:** `P09.T.FixtureReading`: `fixture_id` PK · the referenced rows above (by SourceRef only; P09 never recomputes them).

**B. Properties**
- `P09.T.Projection`: (`fixture_id`, `reading` ENUM(row1-columns, arithmetic, story-steps, boundary-union)) PK · `chain_id` FK→Chain · `unit` ENUM(`cols1`, `unit(n)`, `step`). `boundary-union` comes from I-12; it is informational, with unit `cols1` on [ℓ], and is never treated as Row 1 (06 §8).
- `P09.T.Correspondence`: (`name` ENUM(cuts-compositions, equal-divisors, affine-divisors, coprime-subsets, factor-square), `n`) PK · `left_count` NAT · `right_count` NAT · `method` TEXT · `holds` BOOL = (left_count = right_count).

| name | left_count from | right_count from |
|---|---|---|
| cuts-compositions | P01 `count.partitions` | 2^(n−1) by P09's own enumeration |
| equal-divisors | P01 `equal_partitions` | P06 `tau` |
| affine-divisors | P05 census `affine` | P06 `tau` |
| coprime-subsets | P06 #CoprimePair | 2^ω from P06 `omega` |
| factor-square | P06 #FactorPair | P06 #SquareFactor |

**C. Relationships**
- `P09.T.Witness`: `witness_id` PK · `fixture_a`, `fixture_b` FK · `same_skeleton` BOOL · `differs_in` LIST⟨ID⟩ (properties whose full values differ).
- `P09.T.Loss`: (`fixture_pair`, `property`) PK · `status` ENUM(preserved, forgotten): **forgotten** iff the full objects differ in the property and the projections are equal.

**D. Operations**

| Op | Definition |
|---|---|
| OP.PROJECT | row1-columns: the Episode skeleton chain; arithmetic: the same n and composition read as a sum (n = n₂ + n₃ + n₁); story-steps: from the Phase rows, the number of steps in A and B, as a chain on [steps] |
| OP.CORRESPOND | as in the table above: counts taken from upstream rows and compared |
| OP.LOSSES | for each property in {n, block order, block lengths, equality, cuts, w₁, durations, sound attributes, heights, offsets, fit mode, states, graph, goal, valence}, compare the full values and the projections of the two fixtures |

**E. Verification**

| ID | Condition |
|---|---|
| P09.V1 | the row1-columns and arithmetic readings have the same n and composition |
| P09.V2 | story-steps uses unit `step`; any difference from row1-columns is reported, not forced (README M-H2) |
| P09.V3 | every Correspondence `holds` (05 Bijections 2.1, 3.1, 4.1, 6.2, 7.1) |
| P09.V4 | at least one Witness has `same_skeleton` and a non-empty `differs_in` (05 Prop 13.1) |
| P09.V5 | Loss: n, order, lengths, equality and cuts are never `forgotten` (06 §9) |

**F. Errors:** P09.E1 InputError: a reading with an unknown reading type; comparing chains of different n as the same fixture; a missing upstream row for `correspond`.

**G. Integration:** from 01, 03, 05, 06, 07 (I-12 … I-15); → 10.
````

## Section G.7.2, stage H, lines 2246–2249

````
**H — P09**
- `project`: row1-columns (26, {8, 20}) unit `cols1`; arithmetic 26 = 8 + 12 + 6; story-steps (6, {2}) = (2, 4) unit `step`.
- `correspond` n = 6: cuts-compositions 32 = 32; equal-divisors 4 = 4; affine-divisors 4 = 4; coprime-subsets 4 = 2²; factor-square 4 = 4.
- `losses` (M against its integer twin): w₁ and durations forgotten; n, order, lengths, equality and cuts preserved.
````

## 05 §1 and §2, lines 4313–4339

````
## 1. The common object: the unit chain

**Definition 1.1.** For $N\ge1$, the **unit chain** $[N]$ is the sequence of units $1,2,\dots,N$ in order. It has $N-1$ **internal cut positions** $\{1,\dots,N-1\}$, where cut $k$ lies between units $k$ and $k+1$. A **segmented chain** is a pair $(N,K)$ with $K\subseteq\{1,\dots,N-1\}$.

**The three readings**

| | Music (Part I) | Arithmetic (Part II) | Story (Part III) |
|---|---|---|---|
| Unit | one Row 1 column of width $w_1$ | the number $1$ | one step of a journey |
| $N$ | terminal count $N_1$, or cycle length $\ell$ | a positive integer | number of steps |
| Cut | a knot between transitions (H2), or a group boundary | a split $N=c_1+c_2+\cdots$ | a milestone or episode boundary |

---

## 2. Consecutive partitions and compositions

**Bijection 2.1.** The following three sets are in bijection:
- segmented chains $(N,K)$;
- **compositions** of $N$, meaning sequences of positive integers summing to $N$;
- subsets of $\{1,\dots,N-1\}$.

There are $2^{N-1}$ of each.
*Proof.* A composition $(c_1,\dots,c_J)$ corresponds to the cut set $K=\{c_1,\ c_1+c_2,\ \dots,\ c_1+\cdots+c_{J-1}\}$. The block lengths are recovered as the differences of consecutive cuts. ∎

**Readings.** In music, a composition is a terminal transition structure $(c_1,\dots,c_J)$ (02 §10 H2), or the group lengths of a row measured in Row 1 columns. In a story, it is a division of a journey into consecutive phases or episodes. Proposition 7.2 of Part III ("the ending is itself a journey") is this bijection.

---
````

## 05 §8, lines 4418–4424

````
## 8. Main journey and terminal journey

**Definition 8.1 (Episode skeleton).** An episode $E=(\gamma,\eta)$ (04a M1) has the skeleton of a segmented chain of $n_2+n_3+N_1$ units with **two distinguished cuts**: at $n_2$, where phase A ends, and at $n_2+n_3$, the **finish line** $t^\ast$. Each of the three blocks can carry its own internal segmentation: the groups of Row 2, the groups of Row 3, and the transitions of the ending.

**Remark 8.2.** In music, the three blocks are Rows 2 and 3 and the Row 1 gesture. In a story, they are phase A, phase B and the terminal journey. In arithmetic, they are the parts of $n_2+n_3+N_1$. The finish line is a lattice point under M1 (02 Prop. 11, conditional). **No relation between $N_1$ and $n_2+n_3$ is forced** (04a M9).

---
````

## 05 §12, lines 4472–4488

````
## 12. The exact correspondences

| Correspondence | Kind | Reference |
|---|---|---|
| Segmented chains ↔ compositions ↔ subsets of $N-1$ cuts | **Bijection** | 2.1 |
| Equal partitions ↔ $D(N)$; refinement ↔ divisibility | **Bijection, order isomorphism** | 3.1, 3.3 |
| Affine polygon endings ↔ $D(N)$ | **Bijection** | 4.1 |
| Prime $N$ ↔ exactly two equal partitions / affine endings / equal-episode divisions | **Equivalence** | 5.1 |
| Coprime row pairs on $[\ell]$ ↔ subsets of primes of $\ell$ | **Bijection** | 6.2 |
| Boundary union = join (all partitions); M1 = join (uniform); M2 = meet | **Theorem** | 6.1 |
| Factor pairs ↔ (square factor, coprime pair) | **Bijection** | 7.1 |
| Episode ↔ chain with two distinguished cuts | **Definition** | 8.1 |
| Success ↔ linear | **Conditional theorem** (two versions) or **Hypothesis** | 10; 04a M6 |
| "1+1=2" ↔ the prime 2 | **Analogy** | 9.1 |
| Row 1 identity, feeling, style | **None established** | — |

---
````

## 05 §13, lines 4490–4507

````
## 13. What the correspondences forget

**Proposition 13.1.** The maps from music and from stories to segmented chains are many-to-one, so information is lost.
*Proof by example.* Two pieces with different $w_1$, different sounds and different heights but the same transition structure $c=(3,2,1)$ map to the same chain $(6,\{3,5\})$. Two stories with different states, goals and valences but phase lengths $(2,2)$ map to the same chain $(4,\{2\})$. ∎

| Forgotten | Music | Story | Arithmetic |
|---|---|---|---|
| Actual durations ($w_1$, $u$, milliseconds) | yes | yes (step durations $\delta_i$) | — |
| Sound identity, attributes, recurrence (02 §1–2) | yes | — | — |
| Height values, as opposed to the transition pattern | yes | — | — |
| Which rows existed, offsets $\varphi_r$, G-fit vs S-fit | yes | — | — |
| States, the graph, the goal set $B$ | — | yes | — |
| Valence $\beta$, emotion, meaning | yes | yes | — |
| Order of factors | — | — | kept (ordered pairs) |

**What is preserved:** the number of units, the order of blocks, block lengths, equality of blocks, refinement and divisibility, and the arithmetic of the counts. *I guess this is the precise sense in which "mathematics is a language": the skeleton says how the parts divide, not what they are.*

---
````

## 06 §9, lines 2753–2769

````
## 9. What the correspondences forget

The maps to the unit chain are many-to-one (05 Prop. 13.1).

**Preserved:** the number of units, the order of blocks, block lengths, equality of blocks, refinement and divisibility, and the counts.

**Forgotten:**
- actual durations ($w_1$, $u$, milliseconds) and step durations;
- sound identity and attributes;
- height values;
- which rows existed, their offsets, and whether fitting was G-fit or S-fit;
- story states, the graph and the goal;
- valence, emotion and meaning.

*The skeleton says how things divide, not what they are.*

---
````

## 05a, P7 to P9, lines 4633–4643

````
| # | Location | Correction |
|---|---|---|
| P1 | 05 §14, row 2 | The sum runs over **$N\ge2$**: $\sum_{N\ge2}(\tau(N)-2)N^{-s}=(\zeta(s)-1)^2$ for $\operatorname{Re}s>1$. The $N=1$ coefficient on the right is $0$, while $\tau(1)-2=-1$. Part II, Identity 11.2, already stated this correctly. |
| P2 | 05 Prop. 3.3, §12 | **Order convention:** cut sets are ordered by inclusion $\subseteq$, so more cuts means finer. Under this order, $d\mapsto K_d$ (by **block length**) is an **order anti-isomorphism** from $(D(N),\mid)$ onto the equal partitions: $K_d\subseteq K_{d'}\iff d'\mid d$. Indexing by the **number of blocks** $b=N/d$ gives an **order isomorphism**: $K_{N/b}\subseteq K_{N/b'}\iff b\mid b'$. In block-length terms, the join of two equal partitions is the gcd of their block lengths; in block-count terms, it is the lcm of their counts. Example: blocks 4 and 3 on $[12]$ are counts 3 and 4, and $\operatorname{lcm}(3,4)=12$ blocks gives width 1. **The conclusions of 05 Prop. 6.1 (gcd = M1, lcm = M2) are unchanged.** The phrase "order isomorphism" in the §12 table is replaced by "order anti-isomorphism (block length) / isomorphism (block count)". |
| P3 | 05 Prop. 9.1 | **Replaced by 04a M4 (Prop. 6.1′).** Arrival is a precondition for valence and for a terminal gesture to be defined. *Among completed episodes*, valence and terminal shape do not force each other. No wider independence claim is made. |
| P4 | 04a M3; 05 §17 | The **free category** of a directed graph consists of **all** finite directed paths, including the identity (length-0) paths, under compatible concatenation. **First-arrival main journeys** are a restricted collection that is **not closed** under concatenation. Example: if $\gamma$ first arrives at $B$, then $\gamma$ followed by any further step ends after $B$ was already reached, so it is no longer a first-arrival journey. |
| P5 | 05 §11 | **Attribute sets.** Armstrong's rules apply to implications $X\Rightarrow Y$ between **sets** $X,Y\subseteq\Phi$. Such an implication is valid in $C$ if every item having all of $X$ has all of $Y$. **Negative properties:** a negated property $\neg\varphi$ is represented as a separate attribute $\bar\varphi$, under the constraint that every item has exactly one of $\varphi$ and $\bar\varphi$. Armstrong's rules remain sound on the extended attribute set, but they do not derive consequences of that complementarity constraint. Example: $\{\varphi,\bar\varphi\}\Rightarrow Y$ is vacuously valid. **Validity in $C$ means consistency with that catalogue only, not universal validity.** |
| P6 | 05 §7 | **Wording:** in $(a,b)=(du,dv)$, **each factor** is scaled by $d$, and their **product** $N$ is scaled by $d^2$. The sentence "a coprime row-pair pattern scaled by a common square factor" is replaced by: "a coprime pair $(u,v)$ with each factor multiplied by $d$, so that $N=d^2uv$". The bijection is unchanged. |
| P7 | 05 Def. 8.1 | The three-block episode skeleton **assumes** (i) the sequential A-then-B ("meets") model and (ii) a **common unit**, Row 1 columns of width $w_1$, for all three blocks. Overlapping rows need not admit this consecutive three-block form. |
| P8 | 05 Thm. 5.2; 03 Prop. 5.3 title | $J$ is the number of **transitions**. $J$ transitions have $J+1$ levels, $0,\dots,J$. Read "the polygon has $J$ levels" (05) and "intermediate levels" (03, title) as "$J$ transitions". |
| P9 | 05 §17–18 | **Formalization vs validation.** "Formalized" means a mathematical interpretation has been supplied and its consequences proved. It does **not** mean the Author's musical or narrative hypothesis has been validated. No empirical claim has been tested in this study. The two lists are reconciled in `06_FINAL_MATHEMATICAL_SUMMARY.md` §12: §18 classifies *formalization*, while §17's "Author hypotheses" lists *untested empirical claims*. A statement can appear in both. Statements 5, 12 and 20, for example, are formalized but contain untested musical claims. **The 23 formalized statements are not 23 proven hypotheses.** |
````
