# P01.describe integration: governing passages

**Status: Assignment 61 citation record, proposed.** The source is the original README, 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. Line numbers are positions in that file. Text inside a block is the source. A note after a block is not part of the quotation.

## Section C, PROJECT-01, inputs to edge cases, lines 45–48

```
- **Inputs:** Positive integer N; internal cut set K; alternatively a positive composition of N.
- **Outputs:** Ordered consecutive block lengths, inverse cut set, equal-partition classification, refinement relation.
- **Invariants:** Cuts lie in 1..N−1; lengths positive and sum to N; inverse maps round-trip; 2^(N−1) partitions and τ(N) equal partitions.
- **Counterexamples / edge cases:** N=1 has one partition; reject zero/negative N, out-of-range cuts, malformed compositions. Unequal blocks are valid, not uniform.
```

**Note.** "Unequal blocks are valid, not uniform" governs `describe_comp_31`. An unequal partition is a correct answer.

## F.2.3, two kinds of "no", lines 304–309

```
#### F.2.3 Two kinds of "no": errors versus mathematical results

| Kind | Examples | Representation |
|---|---|---|
| **Malformed or unsupported input** (a programming or data error) | wrong type, float, N ≤ 0, cut out of range, duplicate cut, path through a missing edge | exception: `TypeError` / `UnsupportedInput` / `ValueError`, as PROJECT-01 already does |
| **Well-formed input whose mathematical answer is "does not exist"** | unconstrained fit (0 or 1 point), no common cycle (phase incompatible), off-grid terminal endpoint, terminal span ≤ 0, no first arrival, valence undefined for an incomplete episode | **returned result value**: a frozen dataclass with a `reason`, such as `Unconstrained`, `NoCommonCycle`, `OffGrid`, `InvalidSpan`, `NotArrived`. Never `None`, never a silent default |
```

**Note.** A malformed cut set or composition is an error. An unequal partition is neither an error nor a missing answer. It is an ordinary result with `is_equal` false.

## F.3, PROJECT-01, lines 414–418

```
#### PROJECT-01 — Ordered units and partitions (core accepted, version 1.0.0; CLI and executable 1.1.0, §G.5.1)
- **Role:** the common skeleton that every reading is projected onto. **Source:** 05 §§1–3, 05a P2.
- **In → out:** `int` N and cut sets, or compositions → `SegmentedChain`, block lengths, equal-partition test, refinement, join and meet, counts.
- **Consumers:** 02 (group skeletons), 03 (union on one cycle), 05 (composition c), 06 (equal partitions), 07 (episode skeleton), 09 (all projections).
- **Invariant:** receives only `int`. Its interface is frozen at 1.0.0.
```

## G.4.4.9, acceptance example E-S2, line 1297

```
| E-S2 | `project01.io` / DescribeRequest | Chain.n {c1} = 6; Chain.cuts {c1} = [2, 4] | sorted (the range of the cuts is checked by P01, not the sorter) |
```

**Note.** The sorter checks the shape and order of a request. The range of the cuts belongs to PROJECT-01.

## G.4.4.12, writer, output check and input check, lines 1393–1394

```
**Output check:** kind = invocation; component = owner; **command = the section's command** (so two jobs of one executable cannot write each other's outputs); the bundle = that command's result bundle; `ruleset_sha256` = the approved rule set; and the instance ID will be the invocation's `run_id`.
**Input check:** a `fixture` context needs a fixture writer; an `edge` context needs that `edge_id` among the writers, with the edge's `to_bundle` = this bundle and `to_stage`'s command = the section's command.
```

**Note.** One executable, two jobs. This is why a `describe` run and a `count` run may never share a section, although both use container `p01.n4`.

## G.5.1, command `describe`, line 1620

```
| `describe` | `chains`: Chain (cuts given) **or** `compositions`: Composition | `chains`: Chain · `blocks`: Block · `properties`: ChainProperties | OP.DESCRIBE |
```

## G.5.1, objects, lines 1626–1629

```
**A. Objects**
- `P01.T.Chain`: `chain_id` ID PK · `n` POS (`unit(n)`) · `cuts` LIST⟨NAT⟩ (strictly increasing, in 1 … n−1).
- `P01.T.Composition` (request only): `chain_id` ID PK · `parts` LIST⟨POS⟩ (non-empty).
- `P01.T.Block`: (`chain_id` FK→Chain, `block_index` NAT) PK · `start` NAT · `length` POS (`unit(n)`).
```

## G.5.1, table ChainProperties, line 1632

```
- `P01.T.ChainProperties`: `chain_id` PK · `block_count` POS · `is_equal` BOOL · `block_length` POS (C: iff `is_equal`) · `composition` LIST⟨POS⟩.
```

**Note.** `block_length` is present exactly when `is_equal` is true.

## G.5.1, operation OP.DESCRIBE, line 1644

```
| OP.DESCRIBE | blocks are the differences of 0, K, n; cuts are the partial sums | `SegmentedChain`, `cuts_to_composition`, `composition_to_cuts` |
```

## G.5.1, checks P01.V1 to P01.V4, lines 1654–1657

```
| P01.V1 | Σ `length` = n; every length ≥ 1 |
| P01.V2 | `start₀` = 0; `start_{k+1}` = `start_k` + `length_k` |
| P01.V3 | cuts → composition → cuts and composition → cuts → composition are identities |
| P01.V4 | `is_equal` ⇔ all lengths equal; then `block_length` ∣ n |
```

## G.5.1, errors, line 1663

```
**F. Errors:** P01.E1 InputError/`schema` (n ≤ 0, cut out of range, duplicate cut, malformed composition, sum mismatch, d not a divisor, pair with different n) · P01.E2 any INFRA-01 error.
```

## G.6, edge I-20, line 2146

```
| **I-20** | P01 CountResult(partitions, equal_partitions) | P09 `CorrespondRequest.counts` | `counts` | n equal (AR-20) |
```

**Note.** The edge carries `CountResult`. No edge carries `DescribeResult`. I-20 stays pending.

## 06 section 8, order convention and first correspondence, lines 2726–2732

```
**The unit chain** $[N]$ with a cut set $K$ is read as columns (music), units of $1$ (arithmetic) or steps (story).

**Order convention:** cut sets are ordered by inclusion, so more cuts means finer.

| Correspondence | Kind |
|---|---|
| Cut sets $K$ ↔ compositions of $N$ ↔ subsets of $\{1,\dots,N-1\}$; there are $2^{N-1}$ | **Bijection** |
```

**Note.** The final summary governs. It says the same as Bijection 2.1.

## 05 Definition 1.1, unit chain, line 4315

```
**Definition 1.1.** For $N\ge1$, the **unit chain** $[N]$ is the sequence of units $1,2,\dots,N$ in order. It has $N-1$ **internal cut positions** $\{1,\dots,N-1\}$, where cut $k$ lies between units $k$ and $k+1$. A **segmented chain** is a pair $(N,K)$ with $K\subseteq\{1,\dots,N-1\}$.
```

## 05 Bijection 2.1, lines 4329–4335

```
**Bijection 2.1.** The following three sets are in bijection:
- segmented chains $(N,K)$;
- **compositions** of $N$, meaning sequences of positive integers summing to $N$;
- subsets of $\{1,\dots,N-1\}$.

There are $2^{N-1}$ of each.
*Proof.* A composition $(c_1,\dots,c_J)$ corresponds to the cut set $K=\{c_1,\ c_1+c_2,\ \dots,\ c_1+\cdots+c_{J-1}\}$. The block lengths are recovered as the differences of consecutive cuts. ∎
```

**Note.** The correction file 05a changes the order wording of Proposition 3.3 only. Bijection 2.1 stands unchanged.

## 05 Bijection 3.1, line 4343

```
**Bijection 3.1.** Equal partitions of $[N]$ correspond to the divisors $d$ of $N$, where $d$ is the block length and the cut set is $K_d=\{d,2d,\dots\}\cap\{1,\dots,N-1\}$. There are $\tau(N)$ of them. *(03 Prop. 4.1; 04a M7.)*
```

## 05a correction P2, line 4636

```
| P2 | 05 Prop. 3.3, §12 | **Order convention:** cut sets are ordered by inclusion $\subseteq$, so more cuts means finer. Under this order, $d\mapsto K_d$ (by **block length**) is an **order anti-isomorphism** from $(D(N),\mid)$ onto the equal partitions: $K_d\subseteq K_{d'}\iff d'\mid d$. Indexing by the **number of blocks** $b=N/d$ gives an **order isomorphism**: $K_{N/b}\subseteq K_{N/b'}\iff b\mid b'$. In block-length terms, the join of two equal partitions is the gcd of their block lengths; in block-count terms, it is the lcm of their counts. Example: blocks 4 and 3 on $[12]$ are counts 3 and 4, and $\operatorname{lcm}(3,4)=12$ blocks gives width 1. **The conclusions of 05 Prop. 6.1 (gcd = M1, lcm = M2) are unchanged.** The phrase "order isomorphism" in the §12 table is replaced by "order anti-isomorphism (block length) / isomorphism (block count)". |
```

**Note.** It governs how refinement is worded. `describe` makes no refinement statement, so it changes nothing here.

The execution, manifest, store, and report passages are quoted in [`../p01_binding_design/GOVERNING_PASSAGES.md`](../p01_binding_design/GOVERNING_PASSAGES.md). They apply here unchanged.
