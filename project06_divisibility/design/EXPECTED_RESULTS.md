# PROJECT-06 expected results

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. The values come from README §F.5, §G.7, and §G.8 and were derived again by hand. None was taken from the program.

| ID | Value | Expected |
|---|---|---|
| M-E1 | 6 | divisors 1, 2, 3, 6; composite; τ 4, ω 2, B 4; squarefree |
| M-E2 | 6 | (1, 6), (2, 3), (3, 2), (6, 1) |
| M-E3 | 12 | τ 6, ω 2, B 4; not squarefree; the six triples derived above |
| M-E4 | (4, 3) | coprime, product 12, one of the coprime pairs of 12 |
| §G.7.2 E | 4; 3 | composite τ 3 B 2; prime τ 2 B 2 |
| N-1 | (8, 6) | not coprime, product 48, no cycle row |
| N-8 | 5; 1 | prime τ 2; unit τ 1 ω 0 B 1 |

Independent oracle: for every value up to 600 all tables are searched directly with gcd and divisibility over all numbers, without prime powers.
