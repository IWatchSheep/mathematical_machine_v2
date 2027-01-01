# The full machine — expected results

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

The values are those of README §F.5, §F.6, §G.7, and §G.8. Each is asserted in `tests/test_machine.py`, and again on the results of the native programs by [`master_example/expected.py`](../../master_example/expected.py).

## Checkpoints of §F.6, fixture M

| Checkpoint | Stages | Expected |
|---|---|---|
| A | P02 | four fits M-A1 to M-A4 |
| B | P03, P04 | w₁ 1/2, 26 columns, finish 20, N₁ 6 |
| C | P05, P06 | polygon affine, staircase mixed; 6, 12, 4, 3 analysed; 4 and 3 coprime |
| D | P07, P08 | main journey, skeleton (8, 12, 6), success, affine, match; M-G5 |
| E | P01, P09 | four readings, five correspondences for n = 6 |
| F | all | every stage completed, status `complete` |

## Statuses

| Fixture | Machine status | Not completed |
|---|---|---|
| M, Twin, Other, E2, E3, E4, S1, S2, S1c, M′, Gap | complete | — |
| pair M-Twin | complete | forgotten: w1, durations |
| pair M-Other | complete | forgotten: all ten; preserved: the five of the skeleton |
| E5 | complete-with-nonexistence | P09.project blocked; outcome incomplete |
| N-4, N-5a, N-5b | complete-with-nonexistence | P05 and P09 blocked; journey completed without episode |
| N-6 | complete-with-nonexistence | P09 blocked; prefix shown; not-evaluated |
| N-7 | incomplete | P07 failed; P08 and P09 not-run |
| N-10 | incomplete | P08.outcome failed: the valence is missing |

N-1, N-2, N-3, N-8, N-9, N-11, and N-12 are statements about one component and are tested there. N-1, N-2, N-3, N-9, and N-12 also run as direct native requests.
