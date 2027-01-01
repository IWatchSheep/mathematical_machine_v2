# PROJECT-03 expected results

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. The values come from README §F.5, §G.7, and §G.8 and were derived again by hand. None was taken from the program.

| ID | Input (width, offset) | Expected | Found by |
|---|---|---|---|
| M-B1 | (2, 0), (3/2, 1) | w₁ 1/2, offset 0 | gcd(4, 3, 2)/2 |
| M-B2 | the same | units 4 and 3 | 2 ÷ 1/2, 3/2 ÷ 1/2 |
| M-B3 | the same | base 4, period 6, ℓ 12; 4 and 10 in the piece | 4 = 1 + 2·3/2 |
| M-B4 | the same | four identities hold | 1/2 · 6 = 3 = 2 · 3/2 |
| M-B5 | the same | cuts {3, 4, 6, 8, 9}, not uniform | multiples of 4 and 3 below 12 |
| M-0 | (4, 0), (3, 0) | w₁ 1, lcm 12, the same cuts | README |
| N-1 | (2, 0), (3/2, 5/4) | w₁ 1/4, units 8 and 6, no common cycle | 5/4 ÷ 1/2 is not an integer |
| N-12 | (1/2, 0), (3/2, 0) | units 1 and 3, ℓ 3, uniform | min = 1 |
| P03.V7 | M with start 10; 2; 1/3 | shared; on a only; neither | substitution |
| S-1, S-2 | (2, 0), (3/2, 1/2); (2, 1), (3/2, 1) | base 2; base 1 | 2 = 1/2 + 3/2; both offsets 1 |

Independent oracle: all pairs of 36 lattices. The lines of one row over two full periods are tested one by one on the other row; their distance gives the period and the first gives the base.
