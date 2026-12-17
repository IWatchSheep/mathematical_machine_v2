# PROJECT-01 requirements

**Status: design revised after ChatGPT's independent review. Awaiting the Author's design approval.** This file states what the mathematical core must do. It does not authorize Python. No operation below was taken from the original implementation. Historical acceptance of PROJECT-01 1.0.0 or 1.1.0 is not acceptance of this design.

The governing text is the original Mathematical Machine README, 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. Quoted passages are in [`../../reference/PROJECT_01_GOVERNING_PASSAGES.md`](../../reference/PROJECT_01_GOVERNING_PASSAGES.md). Container and domain choices already accepted in the technical setup are cited as Q4 from [`../../reference/SETUP_DECISIONS.md`](../../reference/SETUP_DECISIONS.md).

## 1. Source boundary

**Mathematical requirement (Q1; section C; section F.3; 06 §§1 and 8; 05 §§1–3; 05a P2).** The core implements this combined list, and nothing else from the correspondence table:

- 06 §§1 and 8, for notation and the order convention;
- 05 Definition 1.1;
- 05 Bijection 2.1, Bijection 3.1, Definition 3.2, and Proposition 3.3;
- 05a P2, which governs the order language of Proposition 3.3 and of the 06 §8 row for equal partitions.

P2 and the final summary govern earlier wording. Proposition 3.3's inclusion arithmetic is kept. Its bare label "order isomorphism" is not.

Correspondences in 06 §8 that section C assigns to later projects are out of scope. They are listed in section 8.

## 2. Objects

**Definition (05 Definition 1.1; 06 §1 and §8).** For an integer \(N \ge 1\), the unit chain \([N]\) is the sequence of units \(1, 2, \ldots, N\). It has \(N-1\) internal cut positions \(\{1, \ldots, N-1\}\). Cut \(k\) lies between unit \(k\) and unit \(k+1\). A segmented chain is a pair \((N, K)\) with \(K \subseteq \{1, \ldots, N-1\}\).

**Bijection (05 Bijection 2.1).** For fixed \(N \ge 1\), these three sets are in bijection, and each has \(2^{N-1}\) elements:

- segmented chains \((N, K)\);
- compositions of \(N\), meaning finite sequences of positive integers that sum to \(N\);
- subsets of \(\{1, \ldots, N-1\}\).

The study's map is the one this core uses. The composition \((c_1, \ldots, c_J)\) corresponds to

\[
K = \{c_1,\ c_1+c_2,\ \ldots,\ c_1+\cdots+c_{J-1}\}.
\]

The parts are the successive differences of the endpoints \(0\) and \(N\) with the cuts sorted between them. The proof of Bijection 2.1 is that statement.

**Bijection (05 Bijection 3.1).** The equal partitions of \([N]\) correspond to the positive divisors \(d\) of \(N\). The block length is \(d\), the composition is \((d, d, \ldots, d)\) with \(N/d\) parts, and

\[
K_d = \{d, 2d, \ldots\} \cap \{1, \ldots, N-1\}.
\]

There are \(\tau(N)\) of them. An unequal composition is a valid segmented chain. Equality is a classification, not a condition for being a partition.

**Definition (05 Definition 3.2).** \((N, K)\) refines \((N, K')\) when \(K' \subseteq K\). More cuts means finer. Under inclusion, the segmented chains of one \(N\) are the Boolean lattice of the subsets of \(\{1, \ldots, N-1\}\).

- Boolean join, the coarsest common refinement, is \(K \cup K'\).
- Boolean meet, the finest common coarsening, is \(K \cap K'\).

**Correction (05a P2; 06 §8).** By block length, \(d \mapsto K_d\) is an order anti-isomorphism: \(K_d \subseteq K_{d'}\) if and only if \(d'\) divides \(d\). By block count \(b = N/d\), the map is an order isomorphism: \(K_{N/b} \subseteq K_{N/b'}\) if and only if \(b\) divides \(b'\). These two sentences are the same inclusion arithmetic as Proposition 3.3, which says \(K_d \supseteq K_{d'}\) if and only if \(d\) divides \(d'\). The core checks both wordings. It does not treat them as two different relations.

The join of two equal partitions, taken inside the equal partitions, has block length \(\gcd(d, d')\) and block count \(\operatorname{lcm}(N/d, N/d')\). Those two descriptions are the same partition (05a P2).

Three readings sit on the skeleton: a Row 1 column, the integer 1, and one story step (05 §1). PROJECT-01 does not store a reading. Durations, sound identity, height, story state, valence, and meaning are not fields of \((N, K)\) (06 §9). That omission is PROJECT-09's subject.

## 3. Required operations

Each row is either a mathematical requirement or an engineering grouping of one. The algorithms are in [`PSEUDOCODE.md`](PSEUDOCODE.md). The fixed values are in [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md).

| Operation | What it returns | Governing source |
|---|---|---|
| Construct a chain from \(N\) and a cut collection | \((N, K)\) | Definition 1.1; section C inputs |
| Construct a chain from a composition, with optional explicit \(N\) | \((N, K)\) by proper partial sums | Bijection 2.1 |
| Ordered block lengths | the composition | Bijection 2.1; section C outputs |
| Blocks with left boundary and length | the same composition, with the endpoints used in the proof | Bijection 2.1; active-plan check P01.V1 and P01.V2 in §G.5.1 |
| Cuts of a chain | \(K\), in increasing order | Definition 1.1 |
| Classification | equal or not; block count always; block length only when equal | Bijection 3.1; §G.5.1 P01.V4 |
| Construct \(K_d\) | the chain, or a recorded absence | Bijection 3.1; Q4 |
| Enumerate the equal partitions | one chain for each positive divisor, divisors ascending | Bijection 3.1; Q3 |
| Count of all segmented chains | \(2^{N-1}\) | Bijection 2.1; section C |
| Count of equal partitions | \(\tau(N)\) | Bijection 3.1; section C |
| Enumerate every segmented chain | the set of all subsets of \(\{1,\ldots,N-1\}\) | Bijection 2.1; section C verification. The listing order is an engineering decision |
| Refinement | true or false | Definition 3.2; 05a P2 |
| Boolean join | union of the cut sets | Definition 3.2; Q2 |
| Boolean meet | intersection of the cut sets | Definition 3.2; Q2 |
| Equal-partition join | \(K_{\gcd}\) when both chains are equal; otherwise a recorded "undefined" | 05a P2; Q2; Q4 |

**Engineering decision.** The callable names in the pseudocode are names for these rows. Another spelling that calls the same mathematics is not a second operation. The core does not add a command language, request bundles, or chain identifiers. Those belong to §G.5.1's historical command-line contract, which this slice does not implement (Q5).

**Mathematical consequence, not a separate operation.** If \(d\) and \(d'\) both divide \(N\), then \(\operatorname{lcm}(d, d')\) divides \(N\), and

\[
K_d \cap K_{d'} = K_{\operatorname{lcm}(d,d')}.
\]

A cut \(m\) lies in \(K_d\) exactly when \(d\) divides \(m\) and \(1 \le m \le N-1\), by the formula in Bijection 3.1. It lies in both cut sets exactly when \(\operatorname{lcm}(d, d')\) divides \(m\). Proposition 6.1(c) already identifies the meet in both orders with the intersection for the coprime row case. The same cut-set formula gives the identity for every pair of divisors. Boolean meet is therefore the equal-partition meet on that domain. A second function is not required. Expected results check the identity. The musical names boundary union, M1, and M2 stay in PROJECT-03 (Q2; section C, PROJECT-03).

## 4. Invariants

Every public constructor creates a chain only through the validating constructor in the pseudocode. A record that fails the following is not a chain, and no operation returns one. Immutability of a record is not a substitute for that check (Definition 1.1; flowchart F1).

For every chain a constructor returns:

- \(N \ge 1\), and \(N\) is an integer.
- Every cut is an integer in \(1 \ldots N-1\).
- The stored cuts are strictly increasing, so a set has no duplicate.
- Every block length is a positive integer.
- The block lengths sum to \(N\).
- The first left boundary is \(0\). Each next left boundary is the previous left boundary plus that block's length. The final right boundary is \(N\).
- Units of a block with left boundary \(s\) and length \(c\) are \(s+1, \ldots, s+c\), which lie in \(1 \ldots N\).
- Applying the composition map and the cut map in either order returns the original composition or the original cut set (section C; §G.5.1 P01.V3).
- There are \(2^{N-1}\) distinct chains, and \(\tau(N)\) distinct equal partitions (section C).
- A chain refines itself. The empty cut set is refined by every chain of that \(N\), and it refines only the empty cut set (Definition 3.2).
- Boolean join refines both arguments, and every common refinement refines the join. Both arguments refine the Boolean meet, and the meet refines every common coarsening (§G.5.1 P01.V7; Definition 3.2). These are the lattice properties. They are checked. They are not extra axioms.
- On two equal partitions of the same \(N\), the equal-partition join's block length is the gcd of the block lengths, and its block count is the lcm of the block counts (05a P2).
- \(K_d \subseteq K_{d'}\) if and only if \(d'\) divides \(d\), for positive divisors \(d, d'\) of \(N\) (05a P2). Equivalently, \(K_d \supseteq K_{d'}\) if and only if \(d\) divides \(d'\) (Proposition 3.3).

Constructors do not modify the collection or the sequence they receive (active plan F.2.4: pure functions).

## 5. Domains, malformed input, and mathematical absence

**Mathematical requirement (section C; F.2.3).** Malformed input is rejected. A well-formed input whose mathematical answer is "no" or "undefined" is a result. An unequal partition is an ordinary chain whose classification is false. It is not an error.

**Engineering decision (Q4; F.2.2; F.2.3).** The core reports malformed input with `TypeError` or `ValueError`. It does not use `UnsupportedInput`. That type is defined in PROJECT-02 (F.2.2), and this core has no dependency (Q5, Q6). A Boolean is rejected with `TypeError` even where the implementation language treats Boolean as a subclass of integer, because the mathematical input set is the integers, not the two truth values.

### Permitted containers

| Role | Permitted | Rejected with `TypeError` |
|---|---|---|
| \(N\), a cut, a part, a requested block length | exact integer. For a composition, \(N\) may instead be omitted | Boolean, float, string, null, and every other non-integer. A supplied null is not omission |
| Cut collection | set of integers, or tuple or list of integers | dict, range, frozenset, a bare integer, a set of compositions, and any other container |
| Composition | tuple or list of integers | set and frozenset, because order is part of the composition and a set would collapse equal parts; also a bare integer |

### `ValueError`

- \(N \le 0\).
- A cut outside \(1 \ldots N-1\), including \(0\) and \(N\).
- A repeated cut in a list or a tuple. The duplicate is not dropped. A set cannot present a duplicate.
- An empty composition. `()` and `[]` are not a composition of any positive integer. The composition of 1 is `(1)`.
- A part less than 1.
- A composition supplied with an explicit \(N\) whose parts do not sum to that \(N\). The explicit \(N\) is an exact integer here. A supplied non-integer is the `TypeError` row, including a supplied null. Omission of \(N\) is not a supplied value: the sum of the parts is \(N\).
- Refinement, Boolean join, Boolean meet, or equal-partition join of two valid chains with different \(N\).

"Does not refine" is reserved for two chains of equal \(N\) whose cut sets fail the inclusion test. Different \(N\) is outside Definition 3.2, which states refinement for chains of one \(N\).

A binary operation rejects a non-chain, or a record that fails the chain invariants, with `TypeError` before it considers sizes (flowchart F4). The left operand is checked before the right. `N = 1` with cut `1` is not a chain: the cut parsers raise `ValueError`, and a forged record presented to an operation raises `TypeError`. Neither call returns a chain.

### Results that are not exceptions

| Situation | Result |
|---|---|
| Empty cut set | The valid chain of one block of length \(N\). For \(N = 1\) it is the only chain |
| Unequal parts | Classification false. No block length is reported |
| Positive integer \(d\) that does not divide \(N\) | No equal partition of block length \(d\). The result carries \(N\) and \(d\) |
| Equal-partition join when either chain is not equal | The operation is undefined. The result says whether the left, the right, or both fail. It is not Boolean union, and it is not `TypeError` |
| Equal-partition join of two equal partitions of equal \(N\) | Always defined. The gcd of two positive divisors of \(N\) is a positive divisor of \(N\) |

The empty sequence appears only as the composition of 0 inside the recurrence that lists compositions. It is not an input or an output of the component (Q4).

### Resolution recorded under Section A

§G.5.1 P01.E1, the historical command contract, lists "\(d\) not a divisor" among schema errors, together with \(N \le 0\), a bad cut, a duplicate, a bad composition, a sum mismatch, and a pair of different \(N\).

Bijection 3.1 defines \(K_d\) only when \(d\) divides \(N\). A positive integer that does not divide \(N\) is a well-formed integer whose equal partition does not exist. F.2.3 separates that kind of answer from malformed input and requires a returned result, not `None` and not a silent default. Q4 applies that separation to this case.

This core follows F.2.3 and Q4. The historical schema line belongs to the command-line contract, which Q5 leaves out of the slice. No alternative is left open, so this paragraph is not an "I guess".

## 6. Edge cases named by the plan

- \(N = 1\) has one chain. The cut set is empty. The composition is `(1)`. It is the unique equal partition, both one block and a single unit. \(\tau(1) = 1\) and \(2^{0} = 1\). \(N = 1\) is neither prime nor composite (05 §5). Prime classification is not a PROJECT-01 output.
- Reject non-positive \(N\), out-of-range cuts, and malformed compositions (section C).
- Unequal blocks are valid and are not uniform (section C). The example \((3, 1)\) for \(N = 4\) is valid and not equal.
- On \([12]\), the equal partitions of block lengths 4 and 3 have cut sets \(\{4, 8\}\) and \(\{3, 6, 9\}\). Their Boolean join is \(\{3, 4, 6, 8, 9\}\), with block lengths \((3, 1, 2, 2, 1, 3)\), which is not equal. Their equal-partition join has block length \(\gcd(4, 3) = 1\). The block counts are 3 and 4, and \(\operatorname{lcm}(3, 4) = 12\) gives that same width-1 partition (05a P2; 05 Proposition 6.1's numerical example, without adopting its musical names).

## 7. Acceptance conditions

Acceptance of a future implementation requires the independent checks in [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md) and [`../../docs/VERIFICATION.md`](../../docs/VERIFICATION.md):

- For each \(N\) from 1 through 8, the set of cut subsets and the set of compositions generated without consulting cut subsets agree under Bijection 2.1, both have size \(2^{N-1}\), and both directions round-trip.
- The equal partitions of each such \(N\) agree with the positive divisors found by exact division. The count is \(\tau(N)\).
- Unequal compositions in that range are accepted and classified false.
- Each malformed class in section 5 is rejected with the class named there, separately from a mathematical absence.
- Refinement, including pairs that refine in neither direction and pairs of different \(N\), matches Definition 3.2.
- Boolean union and intersection on cut sets of equal \(N\) match the set operations. The equal-partition join matches the gcd rule on equal partitions and the undefined result on any unequal chain. The two joins are asserted separately.
- The divisor-lattice checks of P2 and Proposition 3.3 hold on the tested range.
- The implementation matches this file and the approved pseudocode and flowchart. A numerical pass does not excuse a deviation.

The finite checks support the implementation. They are not a substitute for the proofs in document 05. The count \(2^{N-1}\) and the count \(\tau(N)\) are statements about every integer \(N \ge 1\). The closed forms in the pseudocode are those statements. The enumeration checks them on \(N = 1 \ldots 8\).

## 8. Outside this core

| Topic | Where it belongs |
|---|---|
| Command-line bundles, chain identifiers, JSON, executables | Later, and only with a separate authorization. §G.5.1 describes the historical commands. Q5 keeps them out of this slice |
| `UnsupportedInput` | PROJECT-02, where F.2.2 defines it |
| Coarsest uniform fit, G-fit, S-fit | PROJECT-02 |
| Boundary union, M1, and M2 as musical names; common cycle | PROJECT-03 |
| Row 1 coverage | PROJECT-04 |
| Polygon and staircase shape, including \(p(N)\) | PROJECT-05 |
| Primes, \(\omega(N)\), factor pairs, coprime pairs, square factors | PROJECT-06 |
| Journeys, episodes, valence | PROJECT-07 and PROJECT-08 |
| Many-to-one projections | PROJECT-09 |
| Zeta identities and the Riemann hypothesis | Reference only |

No open mathematical point in this list was given a behavior. No new "I guess" was added. The sentences the study already marks "I guess" are not requirements of this core.
