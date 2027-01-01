# Native equal-partitions, refine, and join-meet: requirements

**Status: Assignment 67. Designed and implemented by Claude on 2026-12-31 under the Author's master authorization of that day. Not yet reviewed by ChatGPT.** With `count` and `describe`, these three complete the five commands that §G.2 lists for PROJECT-01.

PROJECT-10 calculates none of the mathematics below. It starts the accepted program and compares its answer with approved constants.

## The mathematics, from the governing passages

| Statement | Source |
|---|---|
| Equal partitions of [N] correspond to the divisors d of N. The cut set is K_d = {d, 2d, …} ∩ {1, …, N−1}. There are τ(N) of them | 05 Bijection 3.1 |
| (N,K) refines (N,K′) if K′ ⊆ K | 05 Definition 3.2 |
| The join, the coarsest common refinement, is K ∪ K′. The meet, the finest common coarsening, is K ∩ K′ | 05 Definition 3.2 |
| More cuts means finer. In block lengths the order by divisibility is reversed | 05a P2 |
| The join inside the equal partitions is another operation (gcd of block lengths). It is not the command `join-meet`, and is not integrated or claimed here | 05a P2; Q2 |
| "No such equal partition" is a defined mathematical answer with exit 0, not an error | README §F.2.6 E-C; PROJECT-01 Q4 |

## The four approved cases

| Case | Question | Answer |
|---|---|---|
| `equal_n6` | all equal partitions of 6 | d = 1, 2, 3, 6, with cut sets {1,2,3,4,5}, {2,4}, {3}, ∅ |
| `equal_n4_d3` | the equal partition of 4 with blocks of 3 | none. One row of `absences`, `no-equal-partition`, and three empty tables |
| `refine_n4` | {1,2,3} and {2} on 4 | the first refines the second, and not the reverse |
| `joinmeet_n12` | {4,8} and {3,6,9} on 12 | join {3,4,6,8,9}, meet ∅ |

`equal_n4_d3` is there because an absence is where a coordinator could most easily go wrong.

## Requirements

| ID | Requirement | Source |
|---|---|---|
| E67.1 | Each operation runs natively through PROJECT-10 with the accepted artifact, manifest, runner, sorter, and store rules | §F.2.6 E-B, E-E; §G.5.10 D |
| E67.2 | One run has one operation, one case, and one store | AM-61-1 to AM-61-3 |
| E67.3 | The case is named. It is never guessed from the request | ED-61-6 |
| E67.4 | Every value of every result table is compared with its constant, including tables that must be empty | P10.V1; ED-61-12 |
| E67.5 | An absence row is an accepted answer. The stage is `completed` | E-C; P10.V3 |
| E67.6 | A crash, timeout, or wrong output is `failed`, never an absence | §G.5.10 F |
| E67.7 | The record, limit, ledger, and recovery protections of Assignments 47 to 66 hold for these operations | E64A.1 to E64A.9; E66.1 to E66.5 |
| E67.8 | No accepted count or describe answer changes, except AM-67-1 | §F.8 item 2 |

## Outside

Any other input of these commands is refused. The four cases show nothing about other inputs. PROJECT-02 to PROJECT-09, their edges, and §F.8 are not touched.
