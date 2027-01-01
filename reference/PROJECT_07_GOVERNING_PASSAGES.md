# PROJECT-07 governing passages

**Component:** Main and terminal journeys. Quoted for the candidate of Assignment 77.

These quotations are copied from the original Mathematical Machine README.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Line numbers are positions in that file. Text inside a quotation block is the source. Sentences in it that call a component accepted, published, or frozen are history of the original machine and are not a status of Mathematical Machine V2. Later clarifications govern earlier wording, and §G governs §F.

## Active plan, section C, lines 113–123

````
### PROJECT-07 — Main and terminal journeys

- **Source:** 06 §7; 04, 04a.
- **Dependencies:** 01, 04, 05.
- **Inputs:** Finite directed graph, supplied state path, goal set, optional separate terminal trajectory.
- **Outputs:** First-arrival status, validated path, separate terminal journey and episode representation.
- **Invariants:** Every edge valid; no earlier goal occurrence in a first-arrival path; terminal starts at designated finish when applicable; incomplete distinct from completed.
- **Counterexamples / edge cases:** Final state in goal does not guarantee first arrival; incompatible paths cannot concatenate; first-arrival paths not generally closed under composition.
- **Verification:** Hand-constructed finite graphs, enumerate small paths and compare first goal index; validate episode boundary conditions independently.
- **Scope / limitations:** No path generation or story meaning required; sequential skeleton only under stated assumptions.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.
````

## Section F.3, lines 469–479

````
#### PROJECT-07 — Main and terminal journeys
- **Role:** Part III. The journey from Point A to Point B, and the terminal gesture (Statements 20–23). **Source:** 06 §7; 04, 04a M1–M3; 05a P4, P7.
- **Inputs:** `StoryGraph(states, edges)` with `str` states, a supplied path, a goal set, and an explicit **phase assignment**: which steps belong to phase A (Row 2) and which to phase B (Row 3), and which Row 1 index range each step occupies (from 04). There is also the terminal composition c (from 05) and the finish index (from 04).
- **Outputs** for a valid supplied path (every edge exists):
  - `MainJourney(path, first_arrival_index)` if the first goal state is the last state;
  - `NotFirstArrival(first_arrival_index, last_index)` if the path reaches the goal earlier and continues. The path is valid but is not a main journey. Its prefix up to the first arrival is reported, and it is never silently truncated;
  - `NotArrived` if no state is in the goal set (an incomplete journey).

  A path through a missing edge is malformed input (an error). `TerminalJourney(levels 0..J, knot_indices)` starting at the finish index. `Episode(γ, η, skeleton)`, where the skeleton is `SegmentedChain(n₂ + n₃ + N₁, {n₂, n₂ + n₃})` built with 01.
- **Invariants:** every edge is valid. No goal state occurs before the last state of γ. η starts exactly at the finish index. An incomplete journey has no η.
- **Acceptance:** M-F1 to M-F4, N-6, N-7.
````

## Section F.5.2, stage F, lines 600–605

````
| ID | Check | Expected |
|---|---|---|
| M-F1 | γ | valid; first arrival at step 6 (state B) |
| M-F2 | Phase durations | phase A [0, 4]: n₂ = 8 Row 1 units; phase B [4, 10]: n₃ = 12; contributions add 4 + 6 = 10 = t* (time), 8 + 12 = 20 (units). The "1 + 1 = 2" of two phases is an analogy only |
| M-F3 | η | levels 0→1→2→3, knots at Row 1 indices 20, 22, 24, 26 |
| M-F4 | Episode skeleton (01) | `SegmentedChain(26, {8, 20})` → (8, 12, 6) |
````

## Section G.5.7, lines 1923–1961

````
#### G.5.7 PROJECT-07 — Main and terminal journeys (version 1.0.0 accepted and published, 2026-12-03, commit `5fc4ce7`)

**Command `journey`**

| Request bundle `JourneyRequest` | Result bundle `JourneyResult` |
|---|---|
| `states`, `edges`, `goals`, `path`: PathStep · `step_groups`: StepGroup (fixture) · `group_spans`: P04 GroupSpan (I-06, collection) · `terminal`: the P04 TerminalSpan (I-06, zero-or-one) · `curve`: the P05 Curve and Knots (I-07, optional) | `journey`, `prefix` (C), **`phases`** (computed by OP.PHASES), `terminal_steps` (C), `episode` (C), `chains` (C: episode produced), `states`, `edges`, `goals` (copied), `SourceRef` |

**A. Objects**
- `P07.T.State`: `state` ID PK.
- `P07.T.Edge`: (`from_state`, `to_state`) PK.
- `P07.T.Goal`: `state` PK.
- `P07.T.PathStep`: `step_index` NAT PK · `state` FK.
- `P07.T.StepGroup` (fixture, supplied): `step` POS PK · `row_id` ID · `group_index` NAT. It says which group each step corresponds to (phase assignment, E-8; never inferred).
- `P07.T.Phase` (**result**, computed by OP.PHASES): `step` POS PK (step i joins PathStep i−1 and i) · `phase` ENUM(A, B) · `start_abs`, `end_abs` INT (`abs1`). For each step, its StepGroup (row_id, group_index) is looked up in the routed GroupSpan rows. A missing or duplicate lookup is an InputError; the lookup is an operation of P07, because routing does not join across documents.

**B. Properties:** `P07.T.Journey`: `journey_id` PK · `status` ENUM(main-journey, not-first-arrival, not-arrived) · `first_arrival_index` NAT (C: not `not-arrived`) · `last_index` NAT · `episode_status` ENUM(produced, journey-not-main, not-arrived, terminal-not-valid, no-terminal-supplied).

**C. Relationships**
- `P07.T.Prefix` (C: `not-first-arrival`): `step_index` NAT PK (0 … first_arrival_index) · `state`. This is the main journey contained in the path; it is reported and **never silently substituted** for the path.
- `P07.T.TerminalStep` (C: episode produced): `level` NAT PK · `knot_term` NAT (`term`) = C_level · `knot_abs` INT (`abs1`) = finish_abs + C_level.
- `P07.T.Episode` (C: episode produced): `episode_id` PK · `journey_id` FK · `n2`, `n3`, `n1` POS (`cols1`) · `skeleton_chain_id` FK→P01 Chain (n₂ + n₃ + n₁; cuts {n₂, n₂ + n₃}).

**D. Operations:** OP.PHASES (StepGroup ⋈ GroupSpan → Phase) · OP.JOURNEY (edges, first arrival, status, prefix) · OP.EPISODE (only if status = main-journey **and** the terminal is supplied with status valid: n₂, n₃ from the phase ranges; terminal steps; skeleton via P01).

**E. Verification**

| ID | Condition |
|---|---|
| P07.V1 | every consecutive PathStep pair is an Edge |
| P07.V2 | main-journey ⇔ first goal index = last_index (04a M1; 05a P4) |
| P07.V3 | all A steps precede all B steps; step ranges are contiguous; the first B step starts where the last A step ends (A3) |
| P07.V4 | the terminal starts at the finish: TerminalSpan status valid and its start_abs = finish_abs, which equals the end of the last B step |
| P07.V5 | the skeleton composition = (n₂, n₃, n₁) (05a P7) |
| P07.V6 | episode rows exist ⇔ `episode_status` = produced |

**F. Errors:** P07.E1 InputError/`schema`: a path through a missing edge (N-7); a step without a phase; an unknown state · non-existence: `not-first-arrival`, `not-arrived` (journey); `journey-not-main`, `terminal-not-valid` (episode).

**G. Integration:** from 04 (I-06), 05 (I-07); → 08 (I-11); → 09 (I-15).
````

## Section G.7.2, stage F, lines 2233–2237

````
**F — P07 `journey`**
- Phases: steps 1–2 A [0, 4], [4, 8]; steps 3–6 B [8, 11], [11, 14], [14, 17], [17, 20] (abs1).
- Journey: main-journey, first 6, last 6, episode produced.
- TerminalSteps: (level, term, abs) = (0, 0, 20), (1, 2, 22), (2, 4, 24), (3, 6, 26).
- Episode: n2 8, n3 12, n1 6; skeleton (26, {8, 20}) = (8, 12, 6).
````

## 04, Definitions 1.1 to 1.4, lines 3989–3998

````
## 1. Journeys as sequences of states (Statements 20, 21, 22)

**Definition 1.1 (Story space).** A **story space** is a directed graph $\mathcal S=(S,\to)$. $S$ is a non-empty set of **states**, and $x\to x'$ means the story may move from $x$ to $x'$ in one step. States are abstract: a position, a stage of a conversation, or a stage of an action.

**Definition 1.2 (Journey).** A **journey** of length $m\ge0$ is a sequence $\gamma=(x_0,x_1,\dots,x_m)$ with $x_{i-1}\to x_i$ for $1\le i\le m$. Here $x_0$ is **Point A** and $x_m$ is the **last state**.

**Definition 1.3 (Point B as a goal).** A **goal** is a subset $B\subseteq S$, given equivalently by its predicate $G(x)=[x\in B]\in\{0,1\}$. The journey **reaches** the goal if $G(x_m)=1$ and $G(x_i)=0$ for all $i<m$, so it stops at the first arrival.
*(Statement 21: the music ends "when the doll has moved to Point B or done what they set out to do, maybe have a conversation". A goal can be a single state, $B=\{b\}$, or a condition that many states satisfy.)*

**Definition 1.4 (Timing; Statements 19, 20).** Each step has a duration $\delta_i>0$. The journey occupies the time interval from $t_0$ to $t_0+\sum_i\delta_i$.
````

## 04 §3, lines 4021–4033

````
## 3. Temporary rows during a journey (Statements 22, 23, 28)

**Definition 3.1 (Phase map).** An **episode** is a journey together with a map $\rho$ that labels each step with a phase in $\{\mathrm A,\mathrm B,\mathrm T\}$, non-decreasing in time:
$$\underbrace{\mathrm A\cdots\mathrm A}_{\text{Row 2}}\ \underbrace{\mathrm B\cdots\mathrm B}_{\text{Row 3}}\ \underbrace{\mathrm T\cdots\mathrm T}_{\text{Row 1 terminal}} .$$
Each phase is non-empty. *(Statement 23: "the Group A sound plays and transitions into the Group B sound, which blends into the completion … marked by that low-to-high sound." Statement 28: "Rows 2 and 3 represent Points A and B.")*

**Remark 3.2 (Connection to Part I).** Under this map, Row 2 occupies phase A's time interval and Row 3 occupies phase B's. They **meet**, which is the primary case of 02 Definition 8. The terminal gesture begins where phase B ends, $t_a=b_3$ (02 Prop. 11, conditional per 02a K5).

**Definition 3.3 (Restart; Statement 23, "you then start over").** A **story** is a finite concatenation of episodes, $E_1E_2\cdots E_K$, in which the last state of $E_i$ is the first state of $E_{i+1}$. Concatenation is associative, so stories form a monoid under concatenation, with the empty story as identity.

*Example (Statement 23, the cat).* Jerk toward the itch is phase A. Nibble is phase B. "Then it is done" is the terminal phase T. Another itch begins a new episode.

---
````

## 04a, M1, M3, M9, lines 4193–4202

````
## M1. Main journey, terminal journey, episode (replaces Definitions 1.3 and 3.1 where they conflict)

The old Definition 1.3 stops a journey at its first arrival at $B$, but Definition 3.1 placed a terminal phase *after* arrival inside the same journey. They are now separated.

- **Two predicates.** The **final-state predicate** is $G(x_m)=1$. The **first-arrival predicate** is $G(x_m)=1$ and $G(x_i)=0$ for all $i<m$. The second implies the first, and the converse is false (the journey may pass through $B$ earlier).
- **Main journey** $\gamma=(x_0,\dots,x_m)$, satisfying first arrival at the goal set $B$. Its steps carry the phases A then B, each non-empty (Statements 23, 28). It occupies the time interval $[t_0,t^\ast]$.
- **Terminal journey** $\eta=(z_0,\dots,z_{n})$, a journey in a second state space, the low-to-high levels of Part I $H_2$. Its first state is the lowest level, its last state is the highest, and it occupies $[t^\ast,\,t^\ast+N_1w_1]$.
- **Episode** $E=(\gamma,\eta)$. Its **boundary condition** is that $\eta$ starts at the time $t^\ast$ when $\gamma$ arrives.

The finish-line alignment $t^\ast=b_3\in\Lambda_1$ remains a **conditional model property** (02 Prop. 11, as qualified by 02a K5).
````

## 04a, M9, lines 4255–4257

````
## M9. Proposition 10.1 (journey length vs $N_1$)

Within the **arithmetic model**, once the fitted structure is fixed, every positive terminal count is permitted. This shows that **no arithmetic relation is forced**. It does not assert that every such episode exists in an arbitrary fixed directed story graph.
````

## 05a, P4 and P7, lines 4633–4642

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
````
