# Candidate records of checkpoints A to F

**Status: candidate records of Assignments 77 to 79. They are not the formal records of README §F.6.** Rule 1 of §F.6 wants accepted and published components first, and rule 2 an independent review. Written by `review/make_checkpoints_79.py` from the raw files of the native runs.

All values of M are from the run `e1_m`, program `project10.exe` with SHA-256 `d2dbd0ad2b867d0bb73f43fa3e7f8b745d2698f5b2a2b3a3ef1d3bca0089b566`.

## A — after PROJECT-02

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P02.fit-rows` | completed | `133c3895c76c9df89b4d9ec132e5416765be9393976b3a1da3125eea76e610aa` |
| `P02.skeleton` | completed | `9ec8ad17a07533af5b3de44cf5c9ea31b708346d0a43f7796dcd5b8b5e0f571b` |

Values of M compared: 14, equal: 14. M-A1 row2.G, M-A1 row2.S, M-A1 row3.G, M-A1 row3.S, M-A2 M-A3, native row2.G, native row3.G, native row2.S, native row3.S, multiples row2.G, multiples row2.S, multiples row3.G, multiples row3.S, M-A4.

Negative examples: N-2: e1_groups, case "N-2 empty and singleton"; N-3: e1_groups, case "N-3 a float".

## B — after PROJECT-03, 04

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P03.merge` | completed | `df87e6e0e802f94e371501ba0ca75e1e2274048f8e3e4c5f038382d59e7b13c2` |
| `P04.row1` | completed | `610776fbe3cb9fe99cb74de2649819bc136b9ea9f1ffc1ba8e8a6f86703bfefa` |

Values of M compared: 13, equal: 13. M-B1, M-B2, M-B3 lcm, M-B3, M-B4, M-B5, M-C1, M-C1 columns, M-C2 row2, M-C2 row3, M-C2s row2, M-C2s row3, M-C3 M-C4.

Negative examples: N-1: e1_groups, case "N-1 no common cycle"; N-4: e1_noterm; N-5a: `component tests`; N-5b: `component tests`; N-12: e1_groups, case "N-12 uniform union".

## C — after PROJECT-05, 06

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P05.trajectory` | completed | `a3eb0e1a61da3aec943b2072a5a2a4d4b61daf7a9420b28ea2f116b06a813579` |
| `P05.census` | completed | `daa1a66c64f6e71d96380e81a43bae9b3981e24ae3d3f0908c89090163c9c765` |
| `P06.arithmetic` | completed | `2238bcbdee84b4c791ee58ecc64d27c47477d5300cae3389885a9200d088e01e` |

Values of M compared: 24, equal: 24. M-D1 knots, M-D1 polygon, M-D1 staircase, M-D1 turns, M-D1 classes, M-D7, E roles, M-E1, M-E2, M-E3, M-E3 pairs, M-E3 squares, E 4 and 3, E divisors of 4 and 3, E coprime_pairs terminal, E square_factors terminal, E affine_structures cycle, E affine_structures a, E coprime_pairs a, E square_factors a, E affine_structures b, E coprime_pairs b, E square_factors b, M-E4.

Negative examples: N-8: e1_groups, case "N-8 (3, 2)".

## D — after PROJECT-07, 08

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P07.journey` | completed | `5aa69897554750181cd78af1713e91ca9f3af534f3058253def488ccf6a7355e` |
| `P08.outcome` | completed | `a295cf6b341462f675de098f067442eb2cae555538ebad528877ece986d8521a` |
| `P08.catalogue` | completed | `a98513828bba332b5205491a864e30924d6d9917afbb58ad3e6329346cf83f48` |

Values of M compared: 6, equal: 6. M-F1, M-F2, M-F3, M-F4, M-G1, M-G5.

Negative examples: N-6: `component tests`; N-7: `component tests`; N-9: e1_groups, case "N-9 affine without a match"; N-10: e1_groups, case "N-10 no valence"; N-11: `test_n_11_not_arrived and fixture E5`.

## E — after PROJECT-01, 09

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P01.count` | completed | `36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590` |
| `P09.project` | completed | `972d85a661edd7fb8aa6243ca31fc577031a0c5a6dedc82c8d91e60d8fcdfe16` |
| `P09.correspond` | completed | `d0f246d19d1e3a12d368e3da525ec227dd3009aaa26d07c75ae500c5d758b182` |

Values of M compared: 3, equal: 3. M-H1 M-H2, H correspond, P01 n = 6.

## F — after PROJECT-10

| Run | Fixtures and pairs | Machine status | Values compared |
|---|---|---|---|
| `e1_bound` | Mprime, Gap, E5 | complete-with-nonexistence | 4, 0 different |
| `e1_m` | M, Twin, M-Twin | complete | 63, 0 different |
| `e1_noterm` | N4, N5a, N5b | complete-with-nonexistence | 12, 0 different |
| `e1_other` | M, Other, M-Other | complete | 64, 0 different |
| `e1_path` | N6, N7, N10 | incomplete | 2, 0 different |
| `e1_shift` | S1, S2, S1c | complete | 24, 0 different |
| `e1_story` | E2, E3, E4 | complete | 6, 0 different |

## What is missing for a formal record

- Accepted and published components before each checkpoint
- An accepted program of each component, built from a commit
- ChatGPT's check of the same evidence
- The Author's decision for each checkpoint
