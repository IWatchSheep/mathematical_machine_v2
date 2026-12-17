# PROJECT-01 mathematics

**Status: reading guide.** This file restates the first project's contract from the governing passages. It does not replace the study, and it does not add a theorem. Proofs remain in document 05 and the passages it cites. The design specification is `project01_ordered_units/design/`. The Author approved that design on 2026-12-17. The implementation is `project01_ordered_units/core.py`. ChatGPT and the Author accepted that mathematical core on 2026-12-17.

## Objects

**Definition (05 Definition 1.1; restated in 06 §8).** For an integer `N ≥ 1`, the unit chain `[N]` is the sequence of units `1, 2, ..., N` in that order. It has `N − 1` internal cut positions, the integers `{1, ..., N − 1}`. Cut `k` lies between unit `k` and unit `k + 1`. A segmented chain is a pair `(N, K)` with `K` a subset of `{1, ..., N − 1}`.

Three readings sit on this skeleton. They are labels, not extra data, and PROJECT-01 does not store them.

| Reading | Unit | What `N` counts | What a cut is |
|---|---|---|---|
| Music | one Row 1 column | a terminal count, or a cycle length | a knot or a group boundary |
| Arithmetic | the integer 1 | a positive integer | a place where `N` is split into a sum |
| Story | one step | a number of steps | a milestone or an episode boundary |

Actual durations, sound identity, height, story state, valence, and meaning are not part of `(N, K)`. That loss is the subject of 06 §9 and of PROJECT-09. It is recorded here so the first component does not invent fields for them.

## Compositions and cut sets

**Bijection (05 Bijection 2.1).** For a fixed `N ≥ 1`, these three sets are in bijection:

- segmented chains `(N, K)`;
- compositions of `N`, meaning finite sequences of positive integers that sum to `N`;
- subsets of `{1, ..., N − 1}`.

Each set has `2^(N − 1)` elements.

The study's map, which this reading keeps, is: a composition `(c1, ..., cJ)` corresponds to the cut set of its proper partial sums

`K = {c1, c1 + c2, ..., c1 + ... + c(J − 1)}`.

The parts are the differences of the sorted cuts after adding the endpoints `0` and `N`. The empty composition is not a composition of any positive `N`. The composition of `1` is `(1)`, and its cut set is empty.

**Inverse.** Applying the two directions in either order returns the original composition or the original cut set. Section C names this inverse among the outputs.

## Equal partitions

**Bijection (05 Bijection 3.1).** The equal partitions of `[N]` correspond to the positive divisors of `N`. If `d` is the block length, then `d` divides `N`, the composition is `(d, d, ..., d)` with `N / d` parts, and

`K_d = {d, 2d, ...} ∩ {1, ..., N − 1}`.

There are `tau(N)` equal partitions, one for each positive divisor. `tau(N)` is the number of positive divisors of `N`.

An unequal composition is a valid segmented chain. Equality is a classification, not a precondition for being a partition.

## Refinement

**Definition (05 Definition 3.2).** `(N, K)` refines `(N, K')` when `K'` is a subset of `K`. The chain with more cuts is the finer one. Under inclusion, the segmented chains of a fixed `N` are the Boolean lattice of subsets of `{1, ..., N − 1}`.

- The join of two segmented chains, the coarsest common refinement, is the union of their cut sets.
- The meet, the finest common coarsening, is the intersection of their cut sets.

These two operations apply to every pair of cut sets, equal or not.

## Order on the equal partitions

**Correction (05a P2, incorporated by 06 §8).** Cut sets are ordered by inclusion, so more cuts means finer. Proposition 3.3's inclusion arithmetic stands. The correction replaces the bare label "order isomorphism" with two precise statements:

- By block length, `d ↦ K_d` is an order anti-isomorphism from the positive divisors ordered by divisibility onto the equal partitions ordered by inclusion: `K_d ⊆ K_d'` if and only if `d'` divides `d`.
- By block count `b = N / d`, the map is an order isomorphism: `K_(N/b) ⊆ K_(N/b')` if and only if `b` divides `b'`.

In block-length terms, the join of two equal partitions, taken inside the equal partitions, is the equal partition whose block length is the greatest common divisor of the two block lengths. In block-count terms, that same join has block count equal to the least common multiple of the two block counts.

The Boolean join and this equal-partition join are different operations. On `[12]`, the equal partitions of block lengths 4 and 3 have cut sets `{4, 8}` and `{3, 6, 9}`.

- Boolean join: `{3, 4, 6, 8, 9}`, with block lengths `[3, 1, 2, 2, 1, 3]`, which is not equal.
- Equal-partition join: block length `gcd(4, 3) = 1`, every internal cut. The block counts are 3 and 4, and `lcm(3, 4) = 12` gives the same width-1 partition.

The study identifies these two joins, and the meet, with the historical boundary union, merger M1, and common cycle M2 (05 Proposition 6.1; 06 §8). Section C assigns that identification to PROJECT-03. Q2 keeps both skeleton operations in PROJECT-01 and does not give them musical names there.

## Invariants named for PROJECT-01

From the active plan's PROJECT-01 row, read together with the statements above:

- every cut is an integer in `1 .. N − 1`;
- every block length is a positive integer, and the lengths sum to `N`;
- the composition map and the cut map are inverses;
- there are `2^(N − 1)` segmented chains;
- there are `tau(N)` equal partitions;
- refinement is inclusion of cut sets, with the finer chain the one that contains the other's cuts.

## Edge cases named for PROJECT-01

- `N = 1` has one segmented chain. The cut set is empty. The composition is `(1)`. It is the unique equal partition. `tau(1) = 1`, and `2^0 = 1`. The single partition is both one block and a single unit. `N = 1` is neither prime nor composite; prime classification is not a PROJECT-01 output.
- Reject `N ≤ 0`.
- Reject a cut outside `1 .. N − 1`.
- Reject a malformed composition.
- An unequal composition, such as `(3, 1)` for `N = 4`, is valid.

## A complete case: `N = 4`

There are `2^3 = 8` segmented chains and `tau(4) = 3` equal partitions.

| Cuts | Composition | Equal |
|---|---|---|
| none | `(4)` | yes, block length 4 |
| `{1}` | `(1, 3)` | no |
| `{2}` | `(2, 2)` | yes, block length 2 |
| `{3}` | `(3, 1)` | no |
| `{1, 2}` | `(1, 1, 2)` | no |
| `{1, 3}` | `(1, 2, 1)` | no |
| `{2, 3}` | `(2, 1, 1)` | no |
| `{1, 2, 3}` | `(1, 1, 1, 1)` | yes, block length 1 |

`(1, 1, 1, 1)` refines `(2, 2)`, because `{2} ⊆ {1, 2, 3}`. `(2, 2)` does not refine `(1, 1, 1, 1)`. Neither of `(1, 3)` and `(3, 1)` refines the other.

The equal-partition join of block lengths 4 and 2 is block length `gcd(4, 2) = 2`. Their block counts are 1 and 2, and `lcm(1, 2) = 2`, which is the same partition `(2, 2)`.

## Counts checked while reading

The independent composition count is the direct recurrence in [`../docs/VERIFICATION.md`](../docs/VERIFICATION.md): the first part is a positive integer, and the rest is a composition of what remains. An earlier throwaway session had built compositions from cut subsets. That session is not the independent oracle. A later session, still with no project module, used the direct recurrence for `N` from 1 through 8. The counts were:

| `N` | Partitions | Equal block lengths |
|---|---|---|
| 1 | 1 | 1 |
| 2 | 2 | 1, 2 |
| 3 | 4 | 1, 3 |
| 4 | 8 | 1, 2, 4 |
| 5 | 16 | 1, 5 |
| 6 | 32 | 1, 2, 3, 6 |
| 7 | 64 | 1, 7 |
| 8 | 128 | 1, 2, 4, 8 |

Round-trips on that range matched. This is a reading check. The procedure and its limits are in [`../docs/VERIFICATION.md`](../docs/VERIFICATION.md).

## Outside this slice

The following appear in 06 §8 or elsewhere in the study. Section C assigns them to later projects. They are listed so the first module does not absorb them.

| Topic | Where it is assigned |
|---|---|
| Coarsest uniform fit, G-fit and S-fit | PROJECT-02 |
| Common subdivision, common cycle, and the two joins read as M1 and M2 | PROJECT-03 |
| Row 1 coverage and preserved boundaries | PROJECT-04 |
| Polygon and staircase shape | PROJECT-05 |
| Primes, factor pairs, coprime pairs, `omega(N)`, square factors | PROJECT-06 |
| Journeys, episodes, valence | PROJECT-07 and PROJECT-08 |
| Many-to-one projections and the full correspondence table | PROJECT-09 |
| Zeta identities and the Riemann hypothesis | Reference only. No claim, and no numerical zeta work |

`omega(N)` and the partition function `p(N)` are named in the notation table of 06 §1. The PROJECT-01 invariants use `2^(N − 1)` and `tau(N)` only.

## Engineering choices recorded with this reading

The record of those choices is [`SETUP_DECISIONS.md`](SETUP_DECISIONS.md). ChatGPT accepted it as the technical setup. The Author approved the design on 2026-12-17 and authorized the mathematical core in `project01_ordered_units/`. Container types, empty compositions, duplicate cuts, incompatible chain sizes, and the domain of the equal-partition operations are specified under Q4. Boolean join, Boolean meet, and the distinct equal-partition join are in the slice. Their musical names belong to PROJECT-03. The core has no command-line program, no executable, and no shared infrastructure.
