# PROJECT-01 traceability

**Status: reading aid for the implementation.** The approved specification is [`design/FLOWCHART.md`](design/FLOWCHART.md), [`design/PSEUDOCODE.md`](design/PSEUDOCODE.md), and [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md). Those files were not rewritten. The tables below are the map used to write `core.py`, so a later change can be checked against the same nodes.

`FLOWCHART.md` is ChatGPT's text. Its Mermaid charts are the flowchart specification. This file does not replace them.

## F1 — Construction and inverse maps

Source: 05 Definition 1.1 and Bijection 2.1.

| Node | Chart | Python |
|---|---|---|
| A | Input | `chain_from_cuts` or `chain_from_composition` |
| B | Cuts or composition | the two functions |
| C | Exact positive integer `N` and a permitted cut container | `require_positive_integer`, then `read_cuts` |
| D | Each cut is an exact integer in `1 .. N-1`, with no repeated supplied cut | `read_cuts` |
| E | Sort cuts without mutating the input | `tuple(sorted(seen))` on a copy |
| F | Ordered nonempty sequence of positive exact integers | `chain_from_composition` |
| G | Sum the parts | the total loop |
| H | Explicit `N` is absent, or valid and equal to the sum | `n is OMITTED`, otherwise `require_positive_integer` and the sum test. A supplied `None` is not absence |
| I | Proper prefix sums, excluding the final total | the running-sum loop stops before the last part |
| J | Immutable valid chain | `validated_chain` |
| K | Boundaries `0`, the cuts, and `N` | `blocks` |
| L | Left boundary and positive difference of each adjacent pair | `Block.left_boundary` and `Block.length` |
| M | Ordered parts and zero-based block indices | `block_lengths` and `Block.index` |

`cuts` returns the stored increasing tuple. `describe` returns the chain, the blocks, and the classification. Empty cuts are valid. Empty parts are not.

Assignment 04A. The shared checks reject a value whose type is not `int`, stored cuts whose type is not `tuple`, and a record whose type is not `Chain`. Caller collections are still read by `read_cuts` and `chain_from_composition`, which copy them before validation. `FLOWCHART.md` was not changed.

## F2 — Classification and equal partitions

Source: 05 Bijection 3.1.

| Node | Chart | Python |
|---|---|---|
| A–B | Valid chain, ordered positive parts | `classify` calls `block_lengths` |
| C | All parts equal the first | the comparison loop |
| D | Equal: length, count, composition | `Classification` with `block_length` set |
| E | Unequal: count and composition, length absent | `block_length is None` |
| F–G | Requested `N` and `d` are positive exact integers | `equal_partition` |
| H | Reject malformed `N` or `d` | `TypeError` or `ValueError` from the shared checks |
| I | `N` divisible by `d` | `number % width` |
| J | Absence | `NoEqualPartition(N, d)` |
| K–L | Positive multiples of `d` strictly below `N`, as a chain | the `while` loop and `validated_chain` |

## F3 — Enumeration and counting

Source: 05 Bijection 2.1 and Bijection 3.1.

| Node | Chart | Python |
|---|---|---|
| A–B | Validate positive exact integer `N` | each enumeration function starts with `require_positive_integer` |
| C–D | All-count returns exact `2^(N-1)` | `partition_count`, by doubling |
| E–F | One valid chain per subset of the internal positions | `all_segmented_chains`. Bit 0 is cut 1 |
| G–J | Visit `d` from 1 through `N` and retain the divisors | `positive_divisors` |
| K–L | Count is the number retained | `equal_partition_count` |
| M | One equal partition per retained divisor | `equal_partitions` |

`N = 1` produces one chain, the empty cut set. The count does not build the chains.

## F4 — Binary operations

Source: 05 Definition 3.2, Proposition 3.3, and 05a P2.

| Node | Chart | Python |
|---|---|---|
| A–B | Both arguments are valid chain records | `require_chain`, left then right |
| C | Same `N`, otherwise `ValueError` | `require_same_n` |
| D–F | Refinement: every right cut is in the left | `refines` |
| G, R | Boolean join is the union | `boolean_join` |
| H, R | Boolean meet is the intersection | `boolean_meet` |
| I–K | Equal join classifies both; otherwise undefined, naming left, right, or both | `equal_partition_join` |
| L–M | Greatest common divisor of the block lengths, then that equal partition | `euclid`, then `equal_partition` |

The equal join is not the union. Boolean meet stays the intersection. On equal partitions that intersection is the equal meet. There is no second meet function.

## Pseudocode

| Pseudocode section | Python |
|---|---|
| 1. Records | `Chain`, `Block`, `Classification`, `NoEqualPartition`, `UndefinedEqualJoin` |
| 2. Shared checks | `exact_integer`, `require_exact_integer`, `require_positive_integer`, `chain_invariants_hold`, `validated_chain`, `require_chain`, `require_same_n` |
| 3. Cut collection | `read_cuts` |
| 4. Construct from cuts | `chain_from_cuts` |
| 5. Construct from a composition | `chain_from_composition` |
| 6. Blocks and the composition | `blocks`, `block_lengths` |
| 7. Classification | `classify` |
| 8. One equal partition | `equal_partition` |
| 9. Divisors, enumeration, and counts | `positive_divisors`, `equal_partitions`, `partition_count`, `equal_partition_count`, `all_segmented_chains` |
| 10. Refinement | `refines` |
| 11. Boolean join and meet | `merge_increasing`, `boolean_join`, `boolean_meet` |
| 12. Equal-partition join | `euclid`, `equal_partition_join` |
| 13. Reading a chain back | `describe`, and `cuts` for the stored tuple |
| 14. Exclusions | no file IO, no `UnsupportedInput`, no musical join names, no prime or shape classification |

## Governing passages

The quoted passages are in [`../reference/PROJECT_01_GOVERNING_PASSAGES.md`](../reference/PROJECT_01_GOVERNING_PASSAGES.md). The original README fingerprint is SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`, 541,060 bytes.

| Behavior | Passage |
|---|---|
| Segmented chain `(N, K)` | 05 Definition 1.1 |
| Cut and composition bijection, `2^(N-1)` | 05 Bijection 2.1 |
| Equal partitions, `τ(N)`, `K_d` | 05 Bijection 3.1 |
| Refinement, Boolean union, Boolean intersection | 05 Definition 3.2 |
| Divisor inclusion | 05 Proposition 3.3 and 05a P2 |
| Equal-partition join by gcd and by lcm of the block counts | 05a P2 |
| Malformed input separate from a mathematical absence | section C, F.2.3, Q4 |
| Containers, exceptions, and the omitted `N` | Q4. The Python names and `None` for an absent block length are engineering decisions |
