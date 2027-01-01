# Candidate records of checkpoints A to F

**Status: candidate records for the provisional version 1.0.0. They are not the formal records of README §F.6.** Rule 1 of §F.6 wants accepted and published components first, and rule 2 an independent review. Written by `review/make_checkpoints_80.py` from the raw files of the native runs.

All values of M are from the run `f1_m`, program `project10.exe` with SHA-256 `4241be2553f31b77db95efb71ae93a7f1d7da62b562661f8e47e8b9a311a08eb`.

## A — after PROJECT-02

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P02.fit-rows` | completed | `a8d60d29861dff6066d77e42024963dca59d0779e18a6bfc7eb327c81a65822a` |
| `P02.skeleton` | completed | `9fd4203a0120d9e349251cafab9777bc741c27a0ed9ff74761f962023f268408` |

Values of M compared: 14, equal: 14. M-A1 row2.G, M-A1 row2.S, M-A1 row3.G, M-A1 row3.S, M-A2 M-A3, native row2.G, native row3.G, native row2.S, native row3.S, multiples row2.G, multiples row2.S, multiples row3.G, multiples row3.S, M-A4.

Suites run again up to here: 73 classes, 380 tests, 10 skipped, none failed.

Negative examples: N-2: f1_groups, case "N-2 empty and singleton"; N-3: f1_groups, case "N-3 a float".

## B — after PROJECT-03, 04

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P03.merge` | completed | `6b49e89f194df6db7629c21ebb20c36d61c898b4571c32aaff8caa9b8d01433d` |
| `P04.row1` | completed | `c2db0d48bc1652cfd65fa66e5bf217db1393c3379b356700bb7ed70ea3eb09b0` |

Values of M compared: 13, equal: 13. M-B1, M-B2, M-B3 lcm, M-B3, M-B4, M-B5, M-C1, M-C1 columns, M-C2 row2, M-C2 row3, M-C2s row2, M-C2s row3, M-C3 M-C4.

Suites run again up to here: 85 classes, 433 tests, 10 skipped, none failed.

Negative examples: N-1: f1_groups, case "N-1 no common cycle"; N-4: f1_noterm, fixture N4; N-5a: f1_noterm, fixture N5a; N-5b: f1_noterm, fixture N5b; N-12: f1_groups, case "N-12 uniform union".

## C — after PROJECT-05, 06

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P05.trajectory` | completed | `abf8f21e0ed224298e0543c67b3bd53ed92e3dd61c98e4df7d93bfebe05aff05` |
| `P05.census` | completed | `6a21fc2af6f2485ef48d0cff3c69e5500fc0222c67d6001109839554af69436c` |
| `P06.arithmetic` | completed | `1abdb1914528711f9047fed66cbf91d1716c4389b5c16880122a909700af8067` |

Values of M compared: 24, equal: 24. M-D1 knots, M-D1 polygon, M-D1 staircase, M-D1 turns, M-D1 classes, M-D7, E roles, M-E1, M-E2, M-E3, M-E3 pairs, M-E3 squares, E 4 and 3, E divisors of 4 and 3, E coprime_pairs terminal, E square_factors terminal, E affine_structures cycle, E affine_structures a, E coprime_pairs a, E square_factors a, E affine_structures b, E coprime_pairs b, E square_factors b, M-E4.

Suites run again up to here: 97 classes, 476 tests, 10 skipped, none failed.

Negative examples: N-8: f1_groups, case "N-8 (3, 2)".

## D — after PROJECT-07, 08

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P07.journey` | completed | `7d6dc57245e35e3a32c55dd8db95e661bc37cff2956e1afa5d4ee497898ec319` |
| `P08.outcome` | completed | `febeff2c244239f349738318b0f3ec75bfe740e4a76cb2088ca922b232615ecc` |
| `P08.catalogue` | completed | `e806fdc029120645705ec6fc8fee33669a1a49f9ba2fdd6226487cc1c5072e1b` |

Values of M compared: 6, equal: 6. M-F1, M-F2, M-F3, M-F4, M-G1, M-G5.

Suites run again up to here: 108 classes, 532 tests, 10 skipped, none failed.

Negative examples: N-6: f1_path, fixture N6; N-7: f1_path, fixture N7; N-9: f1_groups, case "N-9 affine without a match"; N-10: f1_groups, case "N-10 no valence"; N-11: f1_bound, fixture E5.

## E — after PROJECT-01, 09

| Stage | State | SHA-256 of the result |
|---|---|---|
| `P01.count` | completed | `36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590` |
| `P09.project` | completed | `a6539215a3ef79df18c0f948315124125da8f48d4fbe7c7f04a63581aef379a8` |
| `P09.correspond` | completed | `f3c456781718dd5c3bdd060520f00d87f08cbe9c8b6723acca6edff299a5de21` |

Values of M compared: 3, equal: 3. M-H1 M-H2, H correspond, P01 n = 6.

M-H3 and M-H4, the witnesses and what is forgotten, are values of the pairs M-Twin and M-Other. They were compared in `f1_m` and `f1_other`, section F.

Suites run again up to here: 113 classes, 568 tests, 10 skipped, none failed.

## Environment of every record below and above

Windows-11-10.0.26300-SP0, CPython 3.15.2. Native runs: `review/native_80.py`, seven calls of `python -m master_example.run_native` and two of `run_direct`. Tests: `python -B run_all_checks.py --jobs 14 --repeat 2`, in a tree exported from the commit *pins*.

## F — after PROJECT-10

| Run | Fixtures and pairs | Machine status | Values compared |
|---|---|---|---|
| `f1_bound` | Mprime, Gap, E5 | complete-with-nonexistence | 4, 0 different |
| `f1_m` | M, Twin, M-Twin | complete | 63, 0 different |
| `f1_noterm` | N4, N5a, N5b | complete-with-nonexistence | 12, 0 different |
| `f1_other` | M, Other, M-Other | complete | 64, 0 different |
| `f1_path` | N6, N7, N10 | incomplete | 2, 0 different |
| `f1_shift` | S1, S2, S1c | complete | 24, 0 different |
| `f1_story` | E2, E3, E4 | complete | 6, 0 different |

Suites run again up to here: 313 classes, 1511 tests, 13 skipped, none failed.

Negative examples: all of the above.

## What is missing for a formal record

- Accepted and published components before each checkpoint
- An accepted program of each component. The provisional ones are built from commits
- ChatGPT's check of the same evidence
- The Author's decision for each checkpoint
