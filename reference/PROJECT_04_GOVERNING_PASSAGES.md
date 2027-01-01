# PROJECT-04 governing passages

**Component:** Row 1 and boundary preservation. Quoted for the candidate of Assignment 77.

These quotations are copied from the original Mathematical Machine README.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Line numbers are positions in that file. Text inside a quotation block is the source. Sentences in it that call a component accepted, published, or frozen are history of the original machine and are not a status of Mathematical Machine V2. Later clarifications govern earlier wording, and §G governs §F.

## Active plan, section C, lines 77–87

````
### PROJECT-04 — Row 1 and boundary preservation

- **Source:** 06 §3; 02 Def. 14, Prop. 11; 02a K4–K5.
- **Dependencies:** 02, 03.
- **Inputs:** Native row structures, finite coverage interval, designated finish and optional terminal span.
- **Outputs:** Constant Row 1 lattice, coverage, preserved native boundaries and conditional terminal count.
- **Invariants:** Uniform width; no alteration of source coordinates; coverage distinct from occupancy; terminal count only for compatible positive span.
- **Counterexamples / edge cases:** Gaps may contain no sound; off-grid terminal endpoint must not be rounded or silently accepted.
- **Verification:** Check every source boundary against exact lattice membership; independently calculate span/width and test invalid spans.
- **Scope / limitations:** Finish-line alignment follows only under the chosen model; no musical identity inferred.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.
````

## Section F.3, lines 443–453

````
#### PROJECT-04 — Row 1 and boundary preservation
- **Role:** Stage C. Row 1 receives the merged columns and covers the piece; the terminal count is measured here. **Source:** 06 §3; 02 Def. 14, Prop. 11; 02a K4–K5.
- **Inputs:** the M1 lattice (an M4 refinement is also allowed; the union and M2 are refused), the `RowData` of rows 2 and 3, piece span [0, T], finish line t* (default under the model: b₃, the end of Row 3's last group), and an optional terminal end t_b.
- **Outputs:** `Row1(lattice, span, column_count, fit_mode, required_indices{row_id: …}, sound_alignment{row_id: …}, finish_index)`, with the source coordinates kept. `TerminalSpan(start_index, end_index, n1)`, or `OffGrid` / `InvalidSpan(reason)` / `NotAtFinish`.
- **Boundary preservation (Statement 8; 02a K1):**
  - **Required boundaries** are those of the fit mode used: group boundaries under G-fit, sound boundaries under S-fit. Each must have an exact integer Row 1 index; otherwise the input is inconsistent with the lattice it was fitted to, which is a reported error.
  - **Under G-fit, sound boundaries are not required.** Each one keeps its exact coordinate and is reported as either `Aligned(index)` or `NonAligned(t)`. It is never rounded, dropped, or treated as a Row 1 cut.
  - G-fit and S-fit are separate models and are never mixed in one `Row1`.
- **Invariants:** source coordinates are never altered. Coverage is not occupancy. N₁ = (t_b − t*)/w₁ is a positive integer, or no N₁ is produced.
- **Engineering decision (to agree):** piece endpoints 0 and T must lie on Λ₁. Otherwise a partial edge column would need its own definition.
- **Acceptance:** M-C1 to M-C4, N-4, N-5.
````

## Section F.5.2, stage C, lines 570–578

````
**Stage C: Row 1 (04)**
| ID | Check | Expected |
|---|---|---|
| M-C1 | Row 1 columns covering [0, 13] | 26 |
| M-C2 | Required (group) boundary indices | Row 2 {0, 4, 8}; Row 3 {8, 11, 14, 17, 20}; source coordinates unchanged |
| M-C2s | Sound boundaries under G-fit | all `Aligned`: Row 2 {0, 3, 4, 7, 8}; Row 3 {8, 10, 11, 13, 14, 16, 17, 19, 20} (corrected with the AR-1 fixture). In this fixture alignment happens because g^S = w₁; it is not required |
| M-C5 | Variant M′ | Row 2 sound end 5/4 → `NonAligned(5/4)`, since 5/4 ÷ 1/2 = 5/2. Not rounded, not a cut; Row 1 still has 26 columns |
| M-C3 | Finish index | t* = 10 → 20 (a shared M2 line, which is a property of this constructed fixture and *not* evidence for Statement 21) |
| M-C4 | Terminal span | [20, 26], N₁ = 6 |
````

## Section G.5.4, lines 1778–1837

````
#### G.5.4 PROJECT-04 — Row 1 and boundary preservation (version 1.0.0 accepted and published, 2026-12-02, commit `47bdb9f`)

**Command `row1`**

| Request bundle `Row1Request` | Result bundle `Row1Result` |
|---|---|
| `lattice`: the M1 Lattice (SourceRef role `row1_lattice`) · `fit_mode` ENUM(G, S) · `rows`, `sounds`, `groups` (copied from P02) · `piece`: Piece | `row1`, `columns`, `alignments`, **`group_spans`** (consumed by I-06), `terminal`, `SourceRef` |

**A. Objects:** `P04.T.Piece`:

| Column | Type | Unit | Req | Meaning |
|---|---|---|---|---|
| `piece_id` | ID | — | R PK | |
| `span_start` (a) | TIME | u | R | on Λ₁; any coordinate, including negative ones (AR-3) |
| `span_end` | TIME | u | R | on Λ₁; > a |
| `finish` (t*) | TIME | u | O | default: span_end of the last group of the unique phase-B row (A4, AR-4) |
| `terminal_start` (t_s) | TIME | u | O | default: = finish. A different value is allowed and is reported as `not-at-finish` (N-5) |
| `terminal_end` (t_b) | TIME | u | O | absent → terminal status `absent` |

**B. Properties**
- `P04.T.Row1`: `row1_id` PK · `fit_mode` · `start_abs` INT (`abs1`) = i_abs(a) · `column_count` POS (`cols1`) = i_abs(span_end) − i_abs(a).
- `P04.T.Column`: `piece_index` NAT PK (`piece`) · `abs_index` INT (`abs1`) · `start`, `end` TIME (u); end = start + w₁.

**C. Relationships**
- `P04.T.Alignment`: (`row_id`, `kind` ENUM(group, sound), `boundary_index`) PK · `t` TIME (u; the **source coordinate, unaltered**) · `required` BOOL (true for the fit mode's set) · `status` ENUM(aligned, non-aligned) · `abs_index` INT (`abs1`, C: aligned) · `piece_index` INT (`piece`, C: aligned).
- `P04.T.TerminalSpan`, one row (conditional columns):

| Column | Type | Unit | Present when |
|---|---|---|---|
| `status` | ENUM(valid, absent, not-at-finish, off-grid, invalid-span, outside-piece) | — | always |
| `finish` | TIME | u | always (the designated t*) |
| `finish_abs` | INT | `abs1` | always (t* is on Λ₁, P04.V4) |
| `terminal_start` | TIME | u | all except `absent` |
| `terminal_end` | TIME | u | all except `absent` |
| `start_abs`, `end_abs` | INT | `abs1` | `valid`, `invalid-span` |
| `start_piece`, `end_piece` | INT | `piece` | `valid` |
| `n1` | POS | `cols1` | `valid` (= end_abs − start_abs) |
| `reason` | TEXT | — | all except `valid` |

The status is decided **in this order**: no terminal_end → `absent`; t_s ≠ t* → `not-at-finish`; t_s or t_b off Λ₁ → `off-grid`; t_b ≤ t_s → `invalid-span`; **t_s < a or t_b > span_end → `outside-piece`** (R2-4: Row 1 covers only the piece, so a terminal must lie inside it); otherwise `valid`.

- `P04.T.GroupSpan`: one row = one group seen on Row 1: (`row_id`, `group_index`) PK · `phase` ENUM(A, B) (copied from the Row) · `span_start`, `span_end` TIME (u, copied) · `start_abs`, `end_abs` INT (`abs1`) · `start_piece`, `end_piece` INT (`piece`). Present for every group, because group span endpoints are required boundaries under G-fit.

**D. Operations:** OP.ROW1 (Λ₁ over the piece; Columns; Alignments via P02.OP.INDEX) · OP.TERMINAL (the status order above; N₁).

**E. Verification**

| ID | Condition | Source |
|---|---|---|
| P04.V1 | a and span_end are on Λ₁ | E-6 |
| P04.V2 | every `required` alignment is `aligned` | F.3 |
| P04.V3 | `t` equals the copied source coordinate (X.V3) | Statement 8 |
| P04.V4 | t* is on Λ₁ (conditional on A4; 02 Prop 11, 02a K5) | |
| P04.V5 | `piece_index` = `abs_index` − `start_abs` for every row; never interchanged (U1) | AR-14 |
| P04.V6 | valid: n1 = end_abs − start_abs > 0, and a ≤ t_s < t_b ≤ span_end | 02a K5; R2-4 |
| P04.V7 | coverage ≠ occupancy (no claim of sound in every column) | 02a K4 |

**F. Errors and non-existence:** P04.E1 InputError/`schema`: a required boundary off Λ₁; span endpoints off Λ₁; t* off Λ₁; no unique phase-B row when finish is defaulted · P04.N1–N5 terminal statuses `absent`, `not-at-finish`, `off-grid`, `invalid-span`, `outside-piece`.

**G. Integration:** TerminalSpan → 05 (I-05), 06 (I-09), 07 (I-06); GroupSpan → 07 (I-06); Row1 → 09 (I-21).
````

## Section G.7.2, stage C, lines 2207–2211

````
**C — P04 `row1` (G)**
- Row1: start_abs 0; column_count 26.
- Group alignments (required, aligned; abs = piece here because a = 0): row2 0, 4, 8; row3 8, 11, 14, 17, 20.
- Sound alignments (not required; all aligned here because g^S = w₁): row2 0, 3, 4, 7, 8; row3 8, 10, 11, 13, 14, 16, 17, 19, 20.
- TerminalSpan: valid; finish 10; finish_abs 20; terminal 10 → 13; start_abs 20, end_abs 26; start_piece 20, end_piece 26; n1 6.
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

## 02 §8 and §9, Row 1 and the terminal, lines 3480–3498

````
## 8. Transfer into Row 1 — Stage C (Statements 2, 11, 12, 29, 30; JOB-12)

**Definition 14 (Row 1).** Row 1 is the structure $\Lambda_1=\Lambda(\varphi_1,w_1)$ received from the merger. Under M1, $w_1$ is from Proposition 7 and $\varphi_1\in B_2\cup B_3$. It spans the whole piece, consistent with "the row with sound in every column" (Statement 2). Row 1 does not set its width before the merger (Statement 29).

**Proposition 11 (The finish line lies on a Row 1 column line).** Let the journey's finish line be the end of the last temporary row, $t^\ast=b_3$. Statement 32 places the start of the terminal gesture "at the same spot". Then $t^\ast\in\Lambda_1$.
*Proof.* $b_3\in B^G_3\subseteq\Lambda_1$ by Propositions 7 and 10.1. ∎
*I guess this is the formal content of Statement 32's "the 1 and the low to high share the same spot": the arrival point of the journey is always a Row 1 column line.*

**Remark 11.1 (Different pieces).** Each piece gets its own $w_1$, and no common cross-song width is imposed (Statements 11, 30).

---

## 9. The terminal interval (Statements 5, 22, 23, 30; JOB-13, JOB-14)

**Definition 15 (Terminal gesture).** The terminal gesture occupies $[t_a,t_b]$ with $t_a=t^\ast$, so it is located at the tail end (Statement 23). If $t_b\in\Lambda_1$, its **column count** is $N_1=(t_b-t_a)/w_1\in\mathbb Z_{>0}$. Otherwise, $N_1$ is not defined under exact fit.

**Definition 15a (Journey and outcome).** The journey is the pair of rows in the order of Statement 23. The Author's analogy $1+1=2$ (or $a+b$) labels the two journey stages and the result. The README interprets this as "not a numerical equation for column width" (Statement 24 interpretation), and it is not used as one here. The **outcome** is $\beta\in\{0,1\}$, success or sad ending (Statement 25).

---
````

## 02a, K1, K4, and K5, lines 3617–3623

````
| # | Location in 02 | Correction |
|---|---|---|
| K1 | Finding 4.4 | S-fit is **not** inconsistent with the README. Statement 8 says that individual sound boundaries are *not automatically* Row 1 boundaries. S-fit makes them Row 1 boundaries *by construction*, which is **more than the README requires** but not prohibited. G-fit is the primary candidate. S-fit is retained as a legitimate stricter candidate for cases where it is appropriate. Neither is declared invalid. |
| K2 | Definition 7 | That groups in a row do not overlap is a **modeling assumption**, not something the README establishes. The **empty row**, with no groups, has no interval $I_r$ and no boundary set. It is excluded from every statement that needs either. |
| K3 | Proposition 4.1 | This gives the **declared period**: the coarsest G-fit width for the given decomposition into groups is $P$. The **fundamental period** $P_0$ is the smallest positive shift that maps the loop's event pattern onto itself, regarded as periodic. The set of such shifts is a discrete subgroup of $\mathbb R$, so it is $P_0\mathbb Z$, and therefore $P\in P_0\mathbb Z$. A group can contain a smaller repeat. Example: $G$ is itself two copies of a block $H$, so $P_0=P/2$. The declared and fundamental periods are distinct notions. |
| K4 | Definition 14 | The lattice $\Lambda_1$ *covers* the piece geometrically. Covering does not mean that each Row 1 column contains sound. "Sound in every column" (Statement 2) is a separate **occupancy** property and is not implied. |
| K5 | Proposition 11 | This is **conditional**. It holds under (i) the proposed formalization of Statement 32, finish line $t^\ast=b_3$, and (ii) a Row 1 that contains the group-boundary lattice (M1 or M4). It is not an independently demonstrated narrative or physical coordinate. The column count $N_1$ additionally requires $t_b>t_a$ and $t_b\in\Lambda_1$. |
````
