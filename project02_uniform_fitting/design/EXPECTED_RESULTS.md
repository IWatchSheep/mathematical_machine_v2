# PROJECT-02 expected results

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. The values come from README §F.5, §G.7, and §G.8 and were derived again by hand. None was taken from the program.

| ID | Input | Expected | Found by |
|---|---|---|---|
| M-A1 | M | row2.G {0, 2, 4}; row3.G {4, 11/2, 7, 17/2, 10} | spans read off §F.5.1 |
| M-A2 | M, G | row 2 (width 2, offset 0); row 3 (3/2, 1) | gaps 2, 2; gaps 3/2 four times; 4 mod 3/2 = 1 |
| M-A3 | M, S | both (1/2, 0) | gaps 3/2, 1/2, …: gcd 1/2; gaps 1, 1/2, …: gcd 1/2 |
| M-A4 | M | chains (1, 1) on [2] and (1, 1, 1, 1) on [4] | one column per group |
| §G.7.2 A | M | multiples row2.S 3, 1, 3, 1; row3.S 2, 1 four times | gap over width |
| N-2 | points [] and [0] | both `unconstrained` | definition |
| N-3 | start 0.5 | refused with the place of the value | §F.2.2 |
| M′ | row 2 first group [0, 5/4], [5/4, 2] | row2.S width 1/4, row2.G width 2 | gcd(5/4, 3/4, 3/2, 1/2) |
| gap in a group | [0, 1/2], [3/2, 2] | span [0, 2], same G fit | AR-1 |
| gaps between groups | groups [0, 2], [3, 4], [4, 6] | blocks group 2, gap 1, group 1, group 2; cuts {2, 3, 4} | walk by hand |
| S-1, S-2 | M moved by 4, −3 | offsets (0, 1/2) and (1, 1) | 4 mod 2, 8 mod 3/2; −3 mod 2, 1 mod 3/2 |

Independent oracle: a fitting width divides the first gap, so the widest one is found by trying gap/1, gap/2, … until every gap is a multiple. It is compared with the gcd on every increasing triple of 26 rational times.
