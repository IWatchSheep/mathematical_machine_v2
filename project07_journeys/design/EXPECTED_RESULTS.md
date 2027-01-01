# PROJECT-07 expected results

**Status: candidate of Assignments 77 to 79, not accepted.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed Assignments 77 and 78; its review of this version is still to come. The values come from README §F.5, §G.7, and §G.8 and were derived again by hand. None was taken from the program.

| ID | Change from M | Expected |
|---|---|---|
| M-F1 | — | main-journey, first arrival 6, last 6 |
| M-F2 | — | A 0-4, 4-8; B 8-11, 11-14, 14-17, 17-20; n₂ 8, n₃ 12 |
| M-F3 | — | levels 0 to 3 at 20, 22, 24, 26 |
| M-F4 | — | chain 26 with cuts {8, 20} |
| N-6 | path … B, B3, B | not-first-arrival, 6 and 8, prefix A … B, journey-not-main |
| N-7 | path A, M, … | refused: no edge A → M |
| N-11 | path A, A1, M, B1 | not-arrived, no episode |
| N-4 | terminal off-grid | main-journey, terminal-not-valid |

Independent oracle: for all 363 paths of up to five states over three letters, the status is read from the position of the goal letter in the word.
