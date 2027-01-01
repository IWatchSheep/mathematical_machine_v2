# PROJECT-06 governing passages

**Component:** Divisibility and counting identities. Quoted for the candidate of Assignment 77.

These quotations are copied from the original Mathematical Machine README.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Line numbers are positions in that file. Text inside a quotation block is the source. Sentences in it that call a component accepted, published, or frozen are history of the original machine and are not a status of Mathematical Machine V2. Later clarifications govern earlier wording, and §G governs §F.

## Active plan, section C, lines 101–111

````
### PROJECT-06 — Divisibility and counting identities

- **Source:** 06 §§5–6; 03, 03a; 04a M11.
- **Dependencies:** 01, 05.
- **Inputs:** Positive integer N, optional pair of positive integer widths.
- **Outputs:** Divisors, prime classification, factor pairs, coprime pairs, square-factor decomposition and counts.
- **Invariants:** A=τ(N), B=2^ω(N), B≤A, equality iff squarefree; A(N)=sum over d²|N of B(N/d²).
- **Counterexamples / edge cases:** 1 neither prime nor composite; 12: A=6, B=4; prime total does not force affinity.
- **Verification:** Independent trial divisors and direct ordered-pair enumeration for bounded N; check decomposition and shape counts.
- **Scope / limitations:** No numerical zeta-zero solver or RH claim. Infinite identities are mathematical reference, not established by finite tests.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.
````

## Section F.3, lines 462–467

````
#### PROJECT-06 — Divisibility and counting identities
- **Role:** Part II arithmetic of N₁ and of the row pair. **Source:** 06 §§5–6; 03, 03a; 04a M11.
- **Inputs:** **positive integers only**: N₁ from 04, and m′, n′, ℓ from 03. *Correction to ChatGPT's table:* 06 never receives rational widths or "width ratios". Coprimality depends on the unit (03 Prop. 7.2; 03a L5), so it is evaluated only on integer counts in Row 1 units.
- **Outputs:** divisors, τ, ω, unit/prime/composite class, factor pairs, coprime ordered pairs, B = 2^ω, the square-factor decomposition, squarefree test, and the cross-check with 05 (affine structures ↔ divisors).
- **Invariants:** B ≤ A, with equality ⇔ squarefree. A(N) = Σ_{d²|N} B(N/d²). N = 1 is neither prime nor composite. Infinite ζ identities are reference material, not runtime claims.
- **Acceptance:** M-E1 to M-E4, N-8.
````

## Section F.5.2, stage E, lines 592–597

````
| ID | Check | Expected |
|---|---|---|
| M-E1 | N₁ = 6 | divisors 1, 2, 3, 6; τ = 4; composite; ω = 2; B = 4 = A, squarefree |
| M-E2 | Affine structures on 6 ↔ divisors (with 05) | (J, c) = (1,6), (2,3), (3,2), (6,1) |
| M-E3 | ℓ = 12 (kept separate from N₁) | τ = 6; B = 4: (1,12), (3,4), (4,3), (12,1); not squarefree; A = B(12) + B(3) = 4 + 2 = 6 |
| M-E4 | Row pair | (m′, n′) = (4, 3) is one of the four coprime pairs of 12 |
````

## Section G.5.6, lines 1884–1921

````
#### G.5.6 PROJECT-06 — Divisibility and counting identities (version 1.0.0 accepted and published, 2026-12-02, commit `1e9965d`)

**Command `arithmetic`**

| Request bundle | Result bundle |
|---|---|
| `integers`: Integer rows (any number, each with a role) · `pairs`: RowPair requests (O) | for **every** Integer: Divisor, PrimePower, Class, FactorPair, CoprimePair, SquareFactor, AffineStructure; for every pair: PairCheck; `SourceRef` |

**A. Objects:** `P06.T.Integer`: `integer_id` PK · `value` POS · `role` ENUM(terminal-count, cycle-count, row-units, other). The role keeps N₁, ℓ and m′/n′ apart (U2). **Every integer is analysed in full whatever its role**: the row-unit counts 4 and 3 are analysed even if no common cycle exists.

**B. Properties**
- `P06.T.Divisor`: (`integer_id`, `d`) PK.
- `P06.T.PrimePower`: (`integer_id`, `p`) PK · `exponent` POS.
- `P06.T.Class`: `integer_id` PK · `class` ENUM(unit, prime, composite) · `tau` POS · `omega` NAT · `B` POS = 2^ω · `squarefree` BOOL.

**C. Relationships**
- `P06.T.FactorPair`: (`integer_id`, `a`) PK · `b` (a·b = value).
- `P06.T.CoprimePair`: (`integer_id`, `a`) PK · `b`.
- `P06.T.SquareFactor`: (`integer_id`, `d`, `u`) PK · `v` (d²uv = value, gcd(u, v) = 1).
- `P06.T.AffineStructure`: (`integer_id`, `J`) PK · `c` (J·c = value).
- `P06.T.PairCheck`: `pair_id` PK · `m_id`, `n_id` FK→Integer · `coprime` BOOL · `product` POS · `product_integer_id` FK→Integer (C: an Integer with that value and role cycle-count is supplied) · `is_coprime_pair_of_product` BOOL (C: same).

**D. Operations:** OP.ARITHMETIC (trial division; exact).

**E. Verification**

| ID | Condition | Source |
|---|---|---|
| P06.V1 | tau = #Divisor = #FactorPair = #AffineStructure | 03 §4–5 |
| P06.V2 | B = #CoprimePair ≤ tau, with equality ⇔ squarefree | 03a B1 |
| P06.V3 | #SquareFactor = tau | 03a B3; 04a M11 |
| P06.V4 | prime ⇔ exactly 2 divisors (value ≥ 2); 1 is a unit | 06 §5 |
| P06.V5 | PairCheck: if coprime and product = ℓ, then (m, n) is a CoprimePair of ℓ | 03 Prop 8.2 |
| P06.V6 | VERIFY with 05: the AffineStructure rows = the affine census count τ | 05 → 06 |

**F. Errors:** P06.E1 InputError/`schema` for value ≤ 0, or duplicate `integer_id`. ζ identities are reference material only.

**G. Integration:** from 03 (I-08) and 04 (I-09); → 09 (I-14).
````

## Section G.7.2, stage E, lines 2220–2231

````
**E — P06 `arithmetic`** (integers: 6 terminal-count, 12 cycle-count, 4 and 3 row-units; pair (4, 3))

| value | role | divisors | class | τ | ω | B | squarefree |
|---|---|---|---|---|---|---|---|
| 6 | terminal-count | 1, 2, 3, 6 | composite | 4 | 2 | 4 | yes |
| 12 | cycle-count | 1, 2, 3, 4, 6, 12 | composite | 6 | 2 | 4 | no |
| 4 | row-units | 1, 2, 4 | composite | 3 | 1 | 2 | no |
| 3 | row-units | 1, 3 | prime | 2 | 1 | 2 | yes |

- 6: affine structures (1, 6), (2, 3), (3, 2), (6, 1).
- 12: coprime pairs (1, 12), (3, 4), (4, 3), (12, 1); square factors 4 (d = 1) + 2 (d = 2: (2, 1, 3), (2, 3, 1)) = 6 = τ.
- PairCheck (4, 3): coprime; product 12; is a coprime pair of 12.
````

## 03 §§1-3, lines 3669–3705

````
## 1. Positive integers and divisibility

**Definition 1.1.** For positive integers $a$ and $n$, **$a$ divides $n$** ($a\mid n$) if $n=ab$ for some positive integer $b$. The **divisor set** is $D(n)=\{a: a\mid n\}$, and the **divisor count** is $\tau(n)=|D(n)|$.

**Fact 1.2.** $\tau$ is **multiplicative**: $\tau(mn)=\tau(m)\tau(n)$ when $\gcd(m,n)=1$. If $n=\prod p^{a_p}$, then $\tau(n)=\prod(a_p+1)$.

**Fact 1.3 (Divisibility as an order).** Under divisibility, the positive integers form a lattice. The meet of $m$ and $n$ is $\gcd(m,n)$ and the join is $\operatorname{lcm}(m,n)$. Writing $m=\prod p^{a_p}$ and $n=\prod p^{b_p}$:
$$\gcd(m,n)=\prod p^{\min(a_p,b_p)},\qquad \operatorname{lcm}(m,n)=\prod p^{\max(a_p,b_p)}.$$

---

## 2. Prime and composite column counts

**Definition 2.1.** An integer $N\ge2$ is **prime** if $\tau(N)=2$, so $D(N)=\{1,N\}$. It is **composite** if $\tau(N)\ge3$.

**Fact 2.2 (Fundamental theorem of arithmetic).** Every $N\ge2$ is a product of primes, uniquely up to order.

In Part I, $N_1=(t_b-t_a)/w_1$ is the number of Row 1 columns in the terminal gesture (02, Definition 15; 02a, K5). **$N_1$ is a positive integer. It is never assumed to be prime** (README Section 11.2.4).

---

## 3. The special role of the number 1

**Fact 3.1.** $1$ is neither prime nor composite. $D(1)=\{1\}$, $\tau(1)=1$, and $1$ divides every integer. Excluding $1$ from the primes is what makes the factorization in Fact 2.2 unique.

The number $1$ appears in Part I in several distinct roles, which must not be confused:

| Role | Where | Meaning |
|---|---|---|
| Finish line | Statement 32; 02 Prop. 11 | The README's reading: the endpoint at Point B, "the 1" |
| $N_1=1$ | 02 Prop. 16 | A one-column ending, which cannot show curvature |
| $J=1$ | §5 | A single transition from low to high |
| $c_j=1$ | 02a K6a | A transition that takes one column |
| $w_1$ in its own unit | §8 | Measured in Row 1 columns, a Row 1 column has length $1$ |
| $\gcd=1$ | §7 | Coprimality of the reduced native widths |

*I guess the README's reading, finish line = 1, is the primary one for Statement 32. The other roles are mathematical places where 1 also appears. They are recorded, not substituted for the Author's meaning.*
````

## 03 §§4-5, lines 3709–3745

````
## 4. Equal-block factorization of the terminal columns

**Proposition 4.1.** The ways to divide $N$ consecutive columns into equal blocks of whole columns correspond one-to-one with $D(N)$: block size $d$ gives $N/d$ blocks. The number of ways is $\tau(N)$.
*Proof.* Equal blocks of $d$ columns tile $N$ columns exactly when $d\mid N$. ∎

**Corollary 4.2.** For $N\ge2$, the only equal regroupings are "one block" and "$N$ single columns" $\iff$ $N$ is prime. For $N=1$, there is only one regrouping, and the two cases coincide.

**Remark 4.3 (Relative to the structure).** $N_1$ depends on the width Row 1 receives. Under M1, the coarsest common subdivision, $N_1$ is canonical within the model. Refining by a factor $n\ge2$ multiplies $N_1$ by $n$ and destroys primality. Primality of $N_1$ is therefore a property of *(piece, model, M1)*, and it is not shown to be musically significant.

---

## 5. Linear endings and divisors: $N_1=Jc$

This section uses the row-level height $H_2$ from 02 §10, as corrected in 02a K6/K6a. Transition $j$ uses $c_j\in\mathbb Z_{>0}$ columns, there are $J$ equal-height transitions, and $N_1=c_1+\dots+c_J$. A finite sequence $(c_1,\dots,c_J)$ of positive integers with sum $N$ is a **composition** of $N$ into $J$ parts.

**Proposition 5.1 (ChatGPT; polygon model).** The polygon is affine $\iff$ all $c_j$ equal a common $c$, and then $N_1=Jc$. Consequently:
1. **Affine polygon structures with total $N$ correspond one-to-one with $D(N)$,** via $J\mapsto c=N/J$. There are $\tau(N)$ of them.
2. **If $N_1=p$ is prime**, the only affine structures are $(J,c)=(1,p)$ and $(p,1)$.
3. **If, in addition, $J\ge2$**, the only affine structure is $J=p$ with $c=1$.

*Proof.* The first sentence is 02, Proposition 13. Then (1) holds because $J$ determines $c=N/J$, which must be an integer. (2) and (3) follow from $D(p)=\{1,p\}$. ∎

**Proposition 5.2 (The divisors of $p$ are the two linear endings).** For prime $N_1=p$, the map $J\mapsto(J,\,p/J)$ is a bijection
$$D(p)=\{1,p\}\ \longleftrightarrow\ \{\text{one transition across all } p \text{ columns},\ \ p \text{ single-column transitions}\}.$$
*I guess this is an exact form of Statement 32's "can't be divided by anything but itself". The divisor $1$ is the single undivided rise, and the divisor $p$ is the fully stepwise rise. The README's own reading of the "1" as the finish line (Fact 3.1 table) is a separate, co-located role.*

**Proposition 5.3 (A prime count with intermediate levels forces curvature).** A linear polygon exists only if $J\mid N_1$. In particular, if $N_1=p$ is prime and $1<J<p$, then **every** structure is curved: convex, concave or mixed.
*Proof.* This is Proposition 5.1 with $J\notin D(p)$. ∎
*Example:* with $p=5$ and $J=2$, the compositions $(4,1),(3,2),(2,3),(1,4)$ are all curved.

**Counterexamples (ChatGPT; limits of 5.1–5.3).**
- A prime count does not force linearity: $(3,2)$ has $N=5$ and is convex.
- A composite count does not force curvature: $(2,2,2)$ has $N=6$ and is affine.

**Primality and curvature are different properties.** They are related exactly through the divisibility condition $J\mid N_1$.

**Staircase version (02a, K6a).** Under the staircase representation, "affine" holds iff all $c_j=1$, so $N_1=J$. That is possible for every $N_1$, prime or not. **The prime–linearity link of Propositions 5.1–5.3 holds for the polygon model, not the staircase model.** This is one concrete way the two representations differ.
````

## 03 §§6-8, lines 3763–3802

````
## 6. Greatest common divisors and least common multiples

The rows are as in 02 §6, with native widths $g_2$ and $g_3$, commensurable.

**Fact 6.1 (Bézout).** For positive integers $m$ and $n$, there are integers $a$ and $b$ with $am+bn=\gcd(m,n)$. For commensurable reals, the same holds with $\gcd(g_2,g_3)=ag_2+bg_3$. This is the definition used in 02, Definition 13.

*Example:* $1=1\cdot4+(-1)\cdot3$.
*I guess this gives a precise sense to Statement 12's "Row 1 … goes into different rows through row addition". The Row 1 width is an integer combination, sums and differences, of the native widths. This is an analogy for the Author's phrase, not its established meaning.*

**Fact 6.2.** $\gcd(m,n)\operatorname{lcm}(m,n)=mn$. With Fact 1.3, this follows from $\min(a,b)+\max(a,b)=a+b$, which gives a second proof of 02, Proposition 9.

**Example 6.3 (Exponents).** Take $g_2=12$ and $g_3=18$ in some unit $u$. Then $12=2^2 3$ and $18=2\cdot3^2$, so $\gcd=2\cdot3=6$ and $\operatorname{lcm}=2^2 3^2=36$, and $6\cdot36=12\cdot18$. **The merger M1 takes the minimum exponent of each prime, and the cycle M2 takes the maximum** (Fact 1.3).

---

## 7. Reduced ratios and coprimality

**Proposition 7.1 (Reduction artifact; README Section 11.2.2).** For any positive integers $m$ and $n$, the reduced pair $m'=m/\gcd(m,n)$ and $n'=n/\gcd(m,n)$ is coprime. Finding that a reduced ratio is coprime therefore carries **no information**.

**Proposition 7.2 (Coprimality depends on the unit).** Let $g_2$ and $g_3$ be commensurable with a shared boundary, and let $w_1=\gcd(g_2,g_3)$. In the unit $u=w_1/k$, for $k\in\mathbb Z_{>0}$, we have $\gcd(g_2/u,\ g_3/u)=k$. So the rows are coprime in the unit $w_1$, and have gcd $k$ in the unit $w_1/k$.
*Proof.* $g_r/u=k\,g_r/w_1$, and $\gcd(k m',k n')=k\gcd(m',n')=k$. ∎

**Consequence.** "Rows 2 and 3 are coprime" is meaningful only relative to a unit fixed *outside* the merger, such as a MIDI tick, a beat or a 100 ms reference cell (02 §5). Every number-theoretic statement about $g_2$ and $g_3$ in §10–§11 must name its unit.

---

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

## 03a, B, lines 3920–3943

````
## B. Extension: comparing the two counting functions (ChatGPT's proposition)

Define:
- $A(N)=\tau(N)$, the number of affine polygon transition structures with $N$ columns (03 Prop. 5.1);
- $B(N)=2^{\omega(N)}$, the number of ordered coprime row-width pairs whose common cycle is $N$ Row 1 columns (03 Prop. 8.3).

**Proposition B1.** $B(N)\le A(N)$ for all $N\ge1$, with equality **if and only if $N$ is squarefree** (no prime divides it twice). This includes $N=1$.

*Proof 1 (exponents).* Write $N=\prod_{i=1}^r p_i^{a_i}$ with each $a_i\ge1$. Then $A(N)=\prod(a_i+1)$ and $B(N)=\prod 2$. Each factor satisfies $2\le a_i+1$, with equality iff $a_i=1$. For $N=1$, both products are empty and equal $1$.
*Proof 2 (subsets).* $A(N)$ counts the ordered pairs $(J,c)$ with $Jc=N$. $B(N)$ counts those with $\gcd(J,c)=1$, which is a subset. If $p^2\mid N$, the pair $(p,N/p)$ is not coprime, so the subset is proper. If $N$ is squarefree, every factor pair is coprime, because a shared prime would divide $N$ twice. ∎

**Identity B2 (the squarefree series).** For $\operatorname{Re}(s)>1$, with $\mu$ the Möbius function:
$$\sum_{N:\,A(N)=B(N)}N^{-s}=\sum_{N\ge1}\mu(N)^2N^{-s}=\frac{\zeta(s)}{\zeta(2s)}.$$
The squarefree integers have natural density $1/\zeta(2)=6/\pi^2$. This is the same constant as the coprimality density in 03 §10.

**Proposition B3 (exact decomposition; new).** For every $N\ge1$:
$$A(N)=\sum_{d^2\mid N}B\!\left(N/d^2\right),\qquad\text{equivalently}\qquad \zeta(s)^2=\zeta(2s)\cdot\frac{\zeta(s)^2}{\zeta(2s)} .$$
So the **excess** $A(N)-B(N)=\sum_{d\ge2,\ d^2\mid N}B(N/d^2)$ is contributed entirely by the square factors of $N$.

*Proof.* Both sides are multiplicative, so it is enough to check $N=p^a$. The left side is $a+1$. On the right, the terms are $d=p^k$ for $0\le 2k\le a$. Each term with $a-2k\ge1$ contributes $2$, and the term with $a=2k$ (only when $a$ is even) contributes $1$. For odd $a$, this gives $\tfrac{a+1}{2}\cdot2=a+1$. For even $a$, it gives $\tfrac a2\cdot2+1=a+1$. ∎

*Checks:* $A(8)=4=B(8)+B(2)=2+2$. $A(12)=6=B(12)+B(3)=4+2$.

**Scope.** B1–B3 compare two counting functions **at the same integer argument**. That a particular piece's terminal length $N_1$ equals its common cycle length $\ell$ is **not established**, and nothing here assumes it. These are consequences of established arithmetic, and they are not evidence about the Riemann hypothesis.
````

## 04a, M11, lines 4263–4272

````
## M11. Part II addendum: bijective proof of the square-factor identity (03a B3)

For each ordered factor pair $(a,b)$ with $ab=N$, put $d=\gcd(a,b)$, $a=du$ and $b=dv$. Then $\gcd(u,v)=1$ and $N=d^2uv$. Conversely, each square divisor $d^2\mid N$ together with an ordered coprime pair $uv=N/d^2$ gives the factor pair $(du,dv)$, and $\gcd(du,dv)=d$. The two maps are inverse to each other, so
$$\tau(N)=\sum_{d^2\mid N}2^{\omega(N/d^2)} .$$
The terminal count and the common-cycle length of an actual piece remain distinct quantities (03a, Scope).

*End of note.*


---
````
