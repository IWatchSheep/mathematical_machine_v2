# PROJECT-01 governing passages

These quotations are copied from the original Mathematical Machine README, the file supplied to ChatGPT.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Line numbers are positions in that file. Text inside a quotation block is the source. A note after a block is not part of the quotation.

Correction 05a P2 and final-summary §8 govern earlier wording where they differ. Sentences in section F.3 that say an old interface was accepted or frozen are history of the original machine. They are not a status of Mathematical Machine V2.

The combined reading of these passages is [`SETUP_DECISIONS.md`](SETUP_DECISIONS.md), Q1 and Q2.

## Active plan, section C, lines 41–51

```
### PROJECT-01 — Ordered units and partitions

- **Source:** 06 §§1,8; 05 §§2–3.
- **Dependencies:** None.
- **Inputs:** Positive integer N; internal cut set K; alternatively a positive composition of N.
- **Outputs:** Ordered consecutive block lengths, inverse cut set, equal-partition classification, refinement relation.
- **Invariants:** Cuts lie in 1..N−1; lengths positive and sum to N; inverse maps round-trip; 2^(N−1) partitions and τ(N) equal partitions.
- **Counterexamples / edge cases:** N=1 has one partition; reject zero/negative N, out-of-range cuts, malformed compositions. Unequal blocks are valid, not uniform.
- **Verification:** Enumerate all cut subsets for N=1..8 and compare against an independent composition enumeration. Verify every equal partition against divisibility.
- **Scope / limitations:** No sounds or story meanings. Provide an independent finite example and reusable interface.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.
```

The verification row asks for an independent composition enumeration. `docs/VERIFICATION.md` requires that enumeration to generate ordered positive compositions directly, not from cut subsets.

## Section F.3, PROJECT-01 paragraph, lines 414–418

```
#### PROJECT-01 — Ordered units and partitions (core accepted, version 1.0.0; CLI and executable 1.1.0, §G.5.1)
- **Role:** the common skeleton that every reading is projected onto. **Source:** 05 §§1–3, 05a P2.
- **In → out:** `int` N and cut sets, or compositions → `SegmentedChain`, block lengths, equal-partition test, refinement, join and meet, counts.
- **Consumers:** 02 (group skeletons), 03 (union on one cycle), 05 (composition c), 06 (equal partitions), 07 (episode skeleton), 09 (all projections).
- **Invariant:** receives only `int`. Its interface is frozen at 1.0.0.
```

**Note, not part of the quotation.** "Core accepted" and "interface is frozen" describe the original machine. Q5 keeps the V2 core free of a command-line program and an executable until a later authorization. The source line is part of the combined list in Q1.

## 06 §1 Notation, lines 2545–2565

```
## 1. Notation

| Symbol | Meaning |
|---|---|
| $[0,T]$ | time span of a piece |
| $e=(s_e,f_e,\alpha_e)$ | sound event: start, finish, abstract attribute |
| $B^G_r,\ B^S_r$ | group-boundary and sound-boundary sets of Row $r$ |
| $D(B)$ | difference group: integer combinations of gaps in $B$ |
| $\Lambda(\varphi,w)=\varphi+w\mathbb Z$ | uniform column lattice: offset $\varphi$, width $w$ |
| $g_r$ | coarsest fitting width of Row $r$ |
| $w_1$ | merged width received by Row 1 (candidate M1) |
| $\ell$ | common cycle in Row 1 columns |
| $u$ | external reference unit |
| $N_1$ | number of Row 1 columns in the terminal gesture |
| $J,\ c_j$ | number of transitions (with $J+1$ levels); columns used by transition $j$ |
| $[N],\ K$ | unit chain of $N$ units; set of internal cuts $K\subseteq\{1,\dots,N-1\}$ |
| $K_d$ | cut set of the equal partition with block length $d$ |
| $\tau(N),\ \omega(N),\ p(N)$ | number of divisors; of distinct prime factors; of partitions of $N$ |
| $\mu$ | Möbius function |
| $\gamma,\ \eta,\ E$ | main journey, terminal journey, episode $E=(\gamma,\eta)$ |
| $\beta$ | valence (success or disappointment), defined only on completed episodes |
```

**Note.** PROJECT-01 uses `[N]`, `K`, `K_d`, and `tau(N)`. The other symbols are the summary's shared notation. They are not operations of this component.

## 06 §8 Part IV, lines 2724–2749

```
## 8. Part IV — The common language

**The unit chain** $[N]$ with a cut set $K$ is read as columns (music), units of $1$ (arithmetic) or steps (story).

**Order convention:** cut sets are ordered by inclusion, so more cuts means finer.

| Correspondence | Kind |
|---|---|
| Cut sets $K$ ↔ compositions of $N$ ↔ subsets of $\{1,\dots,N-1\}$; there are $2^{N-1}$ | **Bijection** |
| Equal partitions ↔ $D(N)$ | **Bijection**: an order *anti*-isomorphism by block length, an isomorphism by block count (05a P2) |
| Affine polygon endings ↔ $D(N)$ | **Bijection** |
| $N$ prime ⟺ exactly two of each of the above | **Equivalence** |
| Coprime pairs with product $\ell$ ↔ subsets of the primes of $\ell$ | **Bijection** |
| Factor pairs ↔ (square factor, coprime pair) | **Bijection** |
| Episode ↔ chain with two distinguished cuts (sequential model) | **Definition** |
| "$1+1=2$" ↔ the prime $2$, $D(2)=\{1,2\}$ | **Analogy** only |

**Theorem (05 Prop. 6.1): the two joins.** On $[\ell]$ with rows of block lengths $m',n'$:

| Operation | Ordered set | Result for $(4,3)$ on $[12]$ |
|---|---|---|
| Historical **boundary union** | join among *all* partitions, $K_{m'}\cup K_{n'}$ | $[3,1,2,2,1,3]$, unequal |
| **M1** | join among *equal* partitions, $K_{\gcd}$ | width $\gcd=1$ |
| **M2** | meet, $K_{m'}\cap K_{n'}=\varnothing$ | one block, $\operatorname{lcm}=12$ |

**This is why the original project's boundary merger never gave uniform columns.** It solved the right problem in the wrong ordered set. Statement 29's demand for uniform columns is exactly the choice of the equal-partition order.
```

**Note.** Q2 keeps Boolean join, Boolean meet, and the equal-partition join inside PROJECT-01, and assigns the names boundary union, M1, and M2 to PROJECT-03. The rows for affine endings, primes, coprime pairs, factor pairs, episodes, and the analogy are quoted because they stand in this governing section. Their implementation belongs to the later projects named in the roadmap.

## 05 §§1–3, lines 4313–4350

```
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

## 3. Equal partitions, divisors, and refinement

**Bijection 3.1.** Equal partitions of $[N]$ correspond to the divisors $d$ of $N$, where $d$ is the block length and the cut set is $K_d=\{d,2d,\dots\}\cap\{1,\dots,N-1\}$. There are $\tau(N)$ of them. *(03 Prop. 4.1; 04a M7.)*

**Definition 3.2 (Refinement).** $(N,K)$ **refines** $(N,K')$ if $K'\subseteq K$, meaning it has all the same cuts and possibly more. Under this order the segmented chains form the Boolean lattice of subsets of $\{1,\dots,N-1\}$. The **join**, the coarsest common refinement, is $K\cup K'$. The **meet**, the finest common coarsening, is $K\cap K'$.

**Proposition 3.3 (Refinement = divisibility).** For divisors $d,d'$ of $N$: $K_d\supseteq K_{d'}$ $\iff$ $d\mid d'$.
*Proof.* (⇐) Every multiple of $d'$ is a multiple of $d$. (⇒) If $d'<N$, then $d'\in K_{d'}\subseteq K_d$, so $d\mid d'$. If $d'=N$, then $d\mid N=d'$ trivially. ∎

So **the equal partitions, ordered by refinement, are exactly the divisor lattice of $N$**. *Music:* subdividing Row 1 by a factor $n$ (02 M4, $w_1\to w_1/n$) is refinement. *Story:* splitting each episode into equal sub-episodes is refinement.
```

**Note (05a X1).** The parenthetical "(02 M4, …)" in the music sentence is read as "02 §7, merger candidate M4".

**Note (05a P2).** The inclusion arithmetic of Proposition 3.3 stands. The label "order isomorphism" does not. P2, quoted next, governs that label, and final-summary §8 already uses P2's wording.

## 05a P2, line 4636

```
| P2 | 05 Prop. 3.3, §12 | **Order convention:** cut sets are ordered by inclusion $\subseteq$, so more cuts means finer. Under this order, $d\mapsto K_d$ (by **block length**) is an **order anti-isomorphism** from $(D(N),\mid)$ onto the equal partitions: $K_d\subseteq K_{d'}\iff d'\mid d$. Indexing by the **number of blocks** $b=N/d$ gives an **order isomorphism**: $K_{N/b}\subseteq K_{N/b'}\iff b\mid b'$. In block-length terms, the join of two equal partitions is the gcd of their block lengths; in block-count terms, it is the lcm of their counts. Example: blocks 4 and 3 on $[12]$ are counts 3 and 4, and $\operatorname{lcm}(3,4)=12$ blocks gives width 1. **The conclusions of 05 Prop. 6.1 (gcd = M1, lcm = M2) are unchanged.** The phrase "order isomorphism" in the §12 table is replaced by "order anti-isomorphism (block length) / isomorphism (block count)". |
```

**Note.** The equal-partition join in Q2 is this gcd statement. The names M1 and M2 in the same sentence remain PROJECT-03's identification, as Q2 decides.
