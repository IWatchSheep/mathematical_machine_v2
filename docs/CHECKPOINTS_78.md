# Candidate records of checkpoints A to F

**Status: candidate records of Assignments 77 and 78. They are not the formal records of README §F.6.** Rule 1 of §F.6 wants accepted and published components first, and rule 2 an independent review. Written by `review/make_checkpoints_78.py` from the raw files of the native runs.

All values of M are from the run `d1_m`, program `project10.exe` with SHA-256 `fa73702b660db44a5daefeb4d42a397e421a02a9594be3f7838a7edf7dcdf9cb`.

## A — after PROJECT-02

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P02.fit-rows` | completed | `3ce86c861ae852aa1180f8b3966a4b1a13d447ceefa6f7446420e29f8925a3b4` |
| `P02.skeleton` | completed | `de23f1130ead99013b84f810beee6671e9ecce8d3be60a3f2a771a75587f9194` |

Values of M compared: 14, equal: 14. M-A1 row2.G, M-A1 row2.S, M-A1 row3.G, M-A1 row3.S, M-A2 M-A3, native row2.G, native row3.G, native row2.S, native row3.S, multiples row2.G, multiples row2.S, multiples row3.G, multiples row3.S, M-A4.

Negative examples: N-2: d1_groups, case "N-2 empty and singleton"; N-3: d1_groups, case "N-3 a float".

## B — after PROJECT-03, 04

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P03.merge` | completed | `9d6a8becea408685ef23493d0e58491e9866577a67dc5862a24d427f97cac1f3` |
| `P04.row1` | completed | `14d1f61e127426f1b74c4858cd8ee5a751c0e0e2c4fdf00302c60e9f7f890781` |

Values of M compared: 13, equal: 13. M-B1, M-B2, M-B3 lcm, M-B3, M-B4, M-B5, M-C1, M-C1 columns, M-C2 row2, M-C2 row3, M-C2s row2, M-C2s row3, M-C3 M-C4.

Negative examples: N-1: d1_groups, case "N-1 no common cycle"; N-4: d1_noterm; N-5a: `component tests`; N-5b: `component tests`; N-12: d1_groups, case "N-12 uniform union".

## C — after PROJECT-05, 06

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P05.trajectory` | completed | `98613c551a4ae5a8d7e01afef814704a3741d6c411bc1dea065b369b1b45ac9a` |
| `P05.census` | completed | `be2a3d784bd633552b61e57f7a550fff033b4dfb9065fd06b125e1d53a31e5a4` |
| `P06.arithmetic` | completed | `292e67d157dca5ace2413c8c356a82ffacee1001fb10dfaaf3410e1eea2577d7` |

Values of M compared: 24, equal: 24. M-D1 knots, M-D1 polygon, M-D1 staircase, M-D1 turns, M-D1 classes, M-D7, E roles, M-E1, M-E2, M-E3, M-E3 pairs, M-E3 squares, E 4 and 3, E divisors of 4 and 3, E coprime_pairs terminal, E square_factors terminal, E affine_structures cycle, E affine_structures a, E coprime_pairs a, E square_factors a, E affine_structures b, E coprime_pairs b, E square_factors b, M-E4.

Negative examples: N-8: d1_groups, case "N-8 (3, 2)".

## D — after PROJECT-07, 08

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P07.journey` | completed | `db086928741d3bc6f6c00588dd1b51f4199eefbaf0d4da5016398428bad88800` |
| `P08.outcome` | completed | `1122a396bdc1d5b28c6bd422fbe3806de3072be003bfa9769d944b6bbb1ead66` |
| `P08.catalogue` | completed | `07083d71cf5f0a6ebe1beb22fc44e7cfc5f09d6541dbebb15c1d640ddc716409` |

Values of M compared: 6, equal: 6. M-F1, M-F2, M-F3, M-F4, M-G1, M-G5.

Negative examples: N-6: `component tests`; N-7: `component tests`; N-9: d1_groups, case "N-9 affine without a match"; N-10: d1_groups, case "N-10 no valence"; N-11: `test_n_11_not_arrived and fixture E5`.

## E — after PROJECT-01, 09

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P01.count` | completed | `36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590` |
| `P09.project` | completed | `aa9a74b0161d4a60923a73a922b26b53da75787005a7578abf70332ae8b3ee2e` |
| `P09.correspond` | completed | `78144c90355213cff2dbaa2a7c3b8b653a494f5d754c557e008f66d6eea1ddec` |

Values of M compared: 3, equal: 3. M-H1 M-H2, H correspond, P01 n = 6.

## F — after PROJECT-10

| Run | Fixtures and pairs | Machine status | Values compared |
|---|---|---|---|
| `d1_bound` | Mprime, Gap, E5 | complete-with-nonexistence | 4, 0 different |
| `d1_m` | M, Twin, M-Twin | complete | 63, 0 different |
| `d1_noterm` | N4, N5a, N5b | complete-with-nonexistence | 12, 0 different |
| `d1_other` | M, Other, M-Other | complete | 64, 0 different |
| `d1_path` | N6, N7, N10 | incomplete | 2, 0 different |
| `d1_shift` | S1, S2, S1c | complete | 24, 0 different |
| `d1_story` | E2, E3, E4 | complete | 6, 0 different |

## What is missing for a formal record

- Accepted and published components before each checkpoint
- An accepted program of each component, built from a commit
- ChatGPT's check of the same evidence
- The Author's decision for each checkpoint
