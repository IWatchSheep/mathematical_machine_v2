# PROJECT-05 expected results

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. The values come from README §F.5, §G.7, and §G.8 and were derived again by hand. None was taken from the program.

| ID | Composition | Expected |
|---|---|---|
| M-D1 | (2, 2, 2) | polygon 0, 1/6, …, 1 affine; staircase 0, 0, 1/3, 1/3, 2/3, 2/3, 1 mixed with Δ² 1/3, −1/3, 1/3, −1/3, 1/3 |
| M-D2 | (1⁶) | both affine |
| M-D3 | (3, 2, 1) | 0, 1/9, 2/9, 1/3, 1/2, 2/3, 1 convex; staircase mixed |
| M-D4 | (1, 2, 3) | 0, 1/3, 1/2, 2/3, 7/9, 8/9, 1 concave; staircase mixed |
| M-D5 | (2, 1, 3) | 0, 1/6, 1/3, 2/3, 7/9, 8/9, 1 mixed; staircase mixed |
| M-D6 | (2, 2, 2) × 2; (1⁶) × 2 | affine stays affine; staircase affine becomes mixed |
| M-D7 | census of 6 | 4, 7, 7, 14 |
| N-8 | (3, 2) | convex |
| one column | (1) | both affine, no second difference |

Independent oracle: compositions are listed by a recursion without cuts, and the class is read from the order of the parts. For n = 1 to 12 the counts are compared with a partition count of its own. Example: p(6) = 11 = 4 + 7.
