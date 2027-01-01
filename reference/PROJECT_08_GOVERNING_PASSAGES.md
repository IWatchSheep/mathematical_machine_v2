# PROJECT-08 governing passages

**Component:** Goals, outcomes and catalogue logic. Quoted for the candidate of Assignment 77.

These quotations are copied from the original Mathematical Machine README.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Line numbers are positions in that file. Text inside a quotation block is the source. Sentences in it that call a component accepted, published, or frozen are history of the original machine and are not a status of Mathematical Machine V2. Later clarifications govern earlier wording, and §G governs §F.

## Active plan, section C, lines 125–135

````
### PROJECT-08 — Goals, outcomes and catalogue logic

- **Source:** 06 §7; 04a M4–M6; 05 §11, 05a P5.
- **Dependencies:** 05, 07.
- **Inputs:** Validated episode, explicitly supplied outcome or reference schedule; finite catalogue of attribute sets.
- **Outputs:** Separate arrival, valence, shape and training match; shared properties and tested implications.
- **Invariants:** Outcome defined on completed episodes; all four completed outcome/shape combinations admissible; training match implies affine, converse only with fixed duration; catalogue validity is not universal truth.
- **Counterexamples / edge cases:** (3,3,3) affine but not training match for c*=2; vacuous implications; missing versus explicitly negative attributes.
- **Verification:** Truth tables, independent set operations, all four completed combinations and incomplete case; compare implications against each catalogue item.
- **Scope / limitations:** No automatic emotion inference, generated stories or learning system.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.
````

## Section F.3, lines 481–486

````
#### PROJECT-08 — Goals, outcomes and catalogue logic
- **Role:** Part III outcomes and Statement 31 logic. **Source:** 06 §7; 04a M4–M6; 05 §11; 05a P5.
- **Inputs:** an `Episode` (from 07) or `NotArrived`; a **supplied** valence β; an optional reference transition length c*; a catalogue of items with attribute sets.
- **Outputs:** `Outcome` ∈ {INCOMPLETE, SUCCESS, DISAPPOINTMENT}; the terminal shape (from 05); training match (all c_j = c*); shared properties I(C); validity of the implication X ⇒ Y.
- **Invariants:** β is **never inferred from shape**, and a missing β is an error, not a default. Supplying β for an incomplete episode is an error. All four combinations of completed outcome and shape are admissible. Training match ⇒ affine, but not conversely. A valid catalogue implication is not a universal truth.
- **Acceptance:** M-G1 to M-G5, N-9, N-10.
````

## Section F.5.2, stage G, lines 608–614

````
| ID | Check | Expected |
|---|---|---|
| M-G1 | Fixture M | outcome SUCCESS (supplied); polygon AFFINE; training match with c* = 2: **yes** (N₁ = 6 = 3 · 2) |
| M-G2 | Four completed variants: E1 (2,2,2)+SUCCESS, E2 (3,2,1)+SUCCESS, E3 (2,2,2)+DISAPPOINTMENT, E4 (3,2,1)+DISAPPOINTMENT | all admissible (04a M4) |
| M-G3 | E5: path stops at B1 | outcome INCOMPLETE; no η; β undefined |
| M-G4 | (1,1,1,1,1,1), c* = 2 | affine, **not** a training match |
| M-G5 | Catalogue fixture C (§F.5.1) | I(C) = {completed}. "success ⇒ affine" invalid (E2). "affine ⇒ success" invalid (E3). "incomplete ⇒ success" **vacuously** valid. Validity holds in C only |
````

## Section G.5.8, lines 1963–2006

````
#### G.5.8 PROJECT-08 — Goals, outcomes and catalogue logic (version 1.0.0 accepted and published, 2026-12-03, commit `d48ddb3`)

**Commands**

| Command | Request bundle | Result bundle |
|---|---|---|
| `outcome` | `journey` (P07 Journey; required) · `episode` (**conditional:** present iff the journey's episode_status = produced) · `curve`: the **terminal Curve** (P05, role `terminal_curve`; **optional field, required when `episode` is present**) · `shape`: its polygon Shape (P05; same rule as `curve`) · `valuation`: Valuation (required) | `outcome`: Outcome, `SourceRef` |
| `catalogue` | `items`: CatalogueItem · `complements`: Complement · `implications`: ImplicationRequest | `shared`: Shared · `implications`: Implication |

**A. Objects**
- `P08.T.Valuation`: `episode_ref` ID PK · `valence` ENUM(success, disappointment) (O; **supplied, never inferred**) · `reference_c` POS (O; c*).
- `P08.T.CatalogueItem`: (`item_id`, `attribute`) PK.
- `P08.T.Complement`: (`attribute`, `complement`) PK.
- `P08.T.ImplicationRequest`: `implication_id` PK · `premise`, `conclusion` LIST⟨ID⟩.

**B. Properties:** `P08.T.Outcome`:

| Column | Type | Req | Meaning |
|---|---|---|---|
| `evaluation` | ENUM(evaluated, not-evaluated) | R | `not-evaluated` iff the journey is `not-first-arrival` (it is not a main journey; reason given) |
| `outcome` | ENUM(incomplete, success, disappointment) | C: evaluated | incomplete ⇔ journey `not-arrived` |
| `shape` | ENUM | C: completed | the terminal curve's polygon class |
| `training_match` | BOOL | C: completed and c* given | all c_j of the **terminal composition** = c* |
| `reason` | TEXT | C: not-evaluated | |

**C. Relationships**
- `P08.T.Shared`: `attribute` PK (I(C)).
- `P08.T.Implication`: `implication_id` PK · `valid` · `vacuous` BOOL · `counterexample` ID (C: not valid).

**D. Operations:** OP.OUTCOME · OP.CATALOGUE.

**E. Verification**

| ID | Condition |
|---|---|
| P08.V1 | not-arrived ⇔ incomplete; valence then absent |
| P08.V2 | training_match ⇒ shape affine; with n1 = J·c* fixed, affine ⇔ match (04a M6) |
| P08.V3 | `valid` ⇔ every item having the premise has the conclusion; `vacuous` ⇔ no item has the premise |
| P08.V4 | every item has exactly one attribute of each complement pair (05a P5) |
| P08.V5 | the curve's SourceRef is the same curve as the episode's terminal (X.V2 via I-10/I-11) |

**F. Errors:** P08.E1 InputError: a valence on an incomplete or not-evaluated journey; an outcome requested on a completed episode without a valence (N-10); a training match requested without a terminal curve.

**G. Integration:** from 05 (I-10), 07 (I-11); → 09.
````

## Section G.7.2, stage G, lines 2239–2244

````
**G — P08**
- `outcome`: evaluated; success; affine; training_match yes.
- `catalogue` (E1–E4): Shared {completed}.
  - {success} ⇒ {affine}: invalid (E2).
  - {affine} ⇒ {success}: invalid (E3).
  - {incomplete} ⇒ {success}: valid, vacuous.
````

## 04 §6, lines 4063–4080

````
## 6. Successful, disappointing and incomplete journeys (Statements 21, 25, 26)

**Definition 6.0 (Outcome).** For a journey $\gamma$ with a goal:
- **incomplete** if $r(\gamma)=0$, meaning it has not arrived;
- if $r(\gamma)=1$, a **valence** $\beta(\gamma)\in\{1,0\}$: **success** (the harvest, the win) or **disappointment** (the "aww").

So the outcome takes three values, $\{\text{success},\ \text{disappointment},\ \text{incomplete}\}$. $\beta$ is a **partial** Boolean, defined only on completed journeys. *(Statement 25: both true and false outcomes arrive at Point B. Statement 26, the race: you finish, but "way behind".)*

**Proposition 6.1 (Independence).** Within the model, the following three are **logically independent**:
- reaching, $r$;
- valence, $\beta$ (given $r=1$);
- the shape of the terminal gesture, affine or non-affine.

Every combination with $r=1$ occurs, and $r=0$ occurs with or without a gesture.
*Proof by construction.* Take $S=\{0,1,2,3\}$ with $0\to1\to2\to3$ and $B=\{3\}$, and the journey $(0,1,2,3)$, so $r=1$. Let $\beta$ be any function on completed journeys, so both values are possible. Attach a T-phase with $J=2$ transitions and $c=(1,1)$, which is affine, or $c=(2,1)$, which is non-affine. All four (β, shape) pairs are realized. The journey $(0,1)$ has $r=0$. ∎
**Consequence:** any link between outcome and shape must be **added as an assumption** or **derived from a further definition**. It does not follow from the structure.

---
````

## 04a, M4 to M6, lines 4217–4245

````
## M4. Proposition 6.1 (independence), restated

Valence is defined only for completed journeys, and the terminal gesture belongs to completed episodes (M1). The over-broad claim is withdrawn.

**Proposition 6.1′.** Among completed episodes, with valence not otherwise constrained, all four combinations of $\beta\in\{\text{success},\text{disappointment}\}$ and terminal shape $\in\{\text{affine},\text{non-affine}\}$ are admissible.
*Proof.* Take the main journey $\gamma=(0,1,2,3)$ with $B=\{3\}$, phases A = the first step and B = the remaining steps, and $\beta$ arbitrary. Take the terminal journey $\eta$ with $J=2$ and $c=(1,1)$, which is affine, or $c=(2,1)$, which is non-affine. ∎

No claim is made that incomplete journeys have terminal gestures.

## M5. The race counterexamples, made explicit

Take a track of length 1, so progress is $p(t)=\text{distance}/1$.
- **CE 8.2′ (disappointment, linear progress).** Runner R1 runs at constant speed 1 and finishes at $\tau_1=1$. Runner R2 runs at constant speed $\tfrac12$ and finishes at $\tau_2=2$, so R2 loses. R2's own-normalized progress is $\hat p(x)=x$, which is affine.
- **CE 8.3′ (success, curved progress).** Runner R3 has $p(t)=(t/0.9)^2$ and finishes at $\tau_3=0.9<\tau_1$, so R3 wins. R3's normalized progress is $\hat p(x)=x^2$, which is convex.

**Scope.** These are curves of **main-journey progress**. They refute a universal rule that ties the outcome to that progress curve. They do **not** by themselves refute a rule about the separately defined **terminal gesture** $\eta$. For $\eta$, Proposition 6.1′ shows only that no such rule is forced.

## M6. Proposition 8.4: uniform progression vs matching the training pace

Separate the two notions:
- **Uniform progression:** $c_1=\dots=c_J$. Under the polygon model, this is equivalent to an affine terminal polygon.
- **Training match:** $c_1=\dots=c_J=c^\ast$, for an independently prescribed training transition length $c^\ast$.

A training match implies uniform progression, but not conversely. **Counterexample:** $c^\ast=2$ with actual $(3,3,3)$, or $(1,1,1)$. Both are affine and neither matches training.

**Proposition 8.4′.** If $J$ and the total $N_1=Jc^\ast$ are fixed independently, then under the polygon model, affine $\iff$ training match.
*Proof.* Affine means $c_j=c$ for all $j$, so $Jc=N_1=Jc^\ast$ and $c=c^\ast$. ∎

Statement 26 is therefore recovered conditionally in **two** distinct ways, depending on whether success means uniform progression or training match. Both remain formalizations, not the established meaning.
````

## 05 §11, lines 4452–4470

````
## 11. Catalogue properties and logical implications (Statement 31, logic only)

Let $C$ be a finite catalogue of items, each either having or lacking each property in $\Phi$ (04 Def. 11.1).

**Definition 11.1.** An implication $P\Rightarrow Q$ is **valid in $C$** if every item in $C$ with $P$ also has $Q$. Write $\mathrm{Imp}(C)$ for the set of valid implications.

**Proposition 11.2.**
- (a) $\mathrm{Imp}$ is antitone: if $C\subseteq C'$, then $\mathrm{Imp}(C')\subseteq\mathrm{Imp}(C)$.
- (b) If $Q\in I(C)$, a universal property, then $P\Rightarrow Q$ is valid for every $P$.
- (c) The converse of (b) fails. An implication can be valid with neither side universal.
- (d) **Vacuous validity:** if no item has $P$, then $P\Rightarrow Q$ is valid for every $Q$.

*Proof.* (a) and (b) follow from the definitions. (c): take the catalogue from ChatGPT's review, $A=(\text{journey},\text{success},\text{dialogue})$, $B=(\text{journey},\text{success},\neg\text{dialogue})$, $C=(\text{journey},\neg\text{success},\text{dialogue})$. Then "no dialogue $\Rightarrow$ success" is valid, but neither "no dialogue" nor "success" is universal. (d) is the logic of the empty case. ∎

**Fact 11.3 (Armstrong's rules).** The implications valid in any catalogue are closed under reflexivity ($P\wedge Q\Rightarrow P$), augmentation (from $P\Rightarrow Q$, infer $P\wedge R\Rightarrow Q\wedge R$) and transitivity. Every implication that follows from a given set of valid implications can be derived by these rules. This is a standard result in database theory and formal concept analysis.

**Remark 11.4.** By (d), validity in a finite catalogue is **not evidence** of a general rule. An implication can hold only because no counterexample has been catalogued yet. *I guess this matters for Statement 31's "logical like previous books": consistency defined by implications is finer than consistency defined by shared properties (Part III), but it is no more reliable without enough cases of each premise.*

---
````

## 05a, P5, lines 4633–4640

````
| # | Location | Correction |
|---|---|---|
| P1 | 05 §14, row 2 | The sum runs over **$N\ge2$**: $\sum_{N\ge2}(\tau(N)-2)N^{-s}=(\zeta(s)-1)^2$ for $\operatorname{Re}s>1$. The $N=1$ coefficient on the right is $0$, while $\tau(1)-2=-1$. Part II, Identity 11.2, already stated this correctly. |
| P2 | 05 Prop. 3.3, §12 | **Order convention:** cut sets are ordered by inclusion $\subseteq$, so more cuts means finer. Under this order, $d\mapsto K_d$ (by **block length**) is an **order anti-isomorphism** from $(D(N),\mid)$ onto the equal partitions: $K_d\subseteq K_{d'}\iff d'\mid d$. Indexing by the **number of blocks** $b=N/d$ gives an **order isomorphism**: $K_{N/b}\subseteq K_{N/b'}\iff b\mid b'$. In block-length terms, the join of two equal partitions is the gcd of their block lengths; in block-count terms, it is the lcm of their counts. Example: blocks 4 and 3 on $[12]$ are counts 3 and 4, and $\operatorname{lcm}(3,4)=12$ blocks gives width 1. **The conclusions of 05 Prop. 6.1 (gcd = M1, lcm = M2) are unchanged.** The phrase "order isomorphism" in the §12 table is replaced by "order anti-isomorphism (block length) / isomorphism (block count)". |
| P3 | 05 Prop. 9.1 | **Replaced by 04a M4 (Prop. 6.1′).** Arrival is a precondition for valence and for a terminal gesture to be defined. *Among completed episodes*, valence and terminal shape do not force each other. No wider independence claim is made. |
| P4 | 04a M3; 05 §17 | The **free category** of a directed graph consists of **all** finite directed paths, including the identity (length-0) paths, under compatible concatenation. **First-arrival main journeys** are a restricted collection that is **not closed** under concatenation. Example: if $\gamma$ first arrives at $B$, then $\gamma$ followed by any further step ends after $B$ was already reached, so it is no longer a first-arrival journey. |
| P5 | 05 §11 | **Attribute sets.** Armstrong's rules apply to implications $X\Rightarrow Y$ between **sets** $X,Y\subseteq\Phi$. Such an implication is valid in $C$ if every item having all of $X$ has all of $Y$. **Negative properties:** a negated property $\neg\varphi$ is represented as a separate attribute $\bar\varphi$, under the constraint that every item has exactly one of $\varphi$ and $\bar\varphi$. Armstrong's rules remain sound on the extended attribute set, but they do not derive consequences of that complementarity constraint. Example: $\{\varphi,\bar\varphi\}\Rightarrow Y$ is vacuously valid. **Validity in $C$ means consistency with that catalogue only, not universal validity.** |
| P6 | 05 §7 | **Wording:** in $(a,b)=(du,dv)$, **each factor** is scaled by $d$, and their **product** $N$ is scaled by $d^2$. The sentence "a coprime row-pair pattern scaled by a common square factor" is replaced by: "a coprime pair $(u,v)$ with each factor multiplied by $d$, so that $N=d^2uv$". The bijection is unchanged. |
````
