# PROJECT-04 expected results

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. The values come from README §F.5, §G.7, and §G.8 and were derived again by hand. None was taken from the program.

| ID | Change from M | Expected | Found by |
|---|---|---|---|
| M-C1 | — | 26 columns | 13 ÷ 1/2 |
| M-C2 | — | row 2 {0, 4, 8}; row 3 {8, 11, 14, 17, 20}, required | times × 2 |
| M-C2s | — | row 2 {0, 3, 4, 7, 8}; row 3 {8, 10, 11, 13, 14, 16, 17, 19, 20}, aligned, not required | times × 2 |
| M-C3, M-C4 | — | finish 20; terminal [20, 26]; N₁ 6 | 10 × 2; 13 × 2 |
| M-C5 | M′ | 5/4 non-aligned, all else unchanged, 26 columns | 5/4 × 2 = 5/2 |
| N-4 | terminal end 53/4 | off-grid, no N₁ | 53/4 × 2 is not an integer |
| N-5a | terminal end 10 | invalid-span, indices 20 and 20 | |
| N-5b | terminal start 21/2 | not-at-finish | |
| R2-4 | terminal end 14 | outside-piece | 14 > 13 |
| S-1, S-2 | all times + 4, − 3 | absolute indices + 8, − 6; piece indices, 26, and 6 unchanged | 4 ÷ 1/2; −3 ÷ 1/2 |

Independent oracle: for 108 terminal requests the status is derived from its own condition, not from the order of the tests.
