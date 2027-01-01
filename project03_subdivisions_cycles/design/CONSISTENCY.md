# PROJECT-03 consistency

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. This comparison is Claude's. ChatGPT's own comparisons are in its reviews of Assignments 77 to 79.

| README point | Pseudocode | Flowchart | Code | Finding |
|---|---|---|---|---|
| w₁ includes the offset difference, 03a L6 | S1 | node C | `common_subdivision` | agree |
| M2 exists iff, 02 Prop. 8 | S3 | node E | `common_cycle` | agree |
| identities only with M2, P03.V5 | S4 | node F | `merge` | agree |
| union is not Row 1 | S5 | node N | `Union` docstring; §G.6 has no edge from Union to P04 | agree |
| uniform iff min = 1, AR-15 | S5 | node N | `classify` | agree. §F.3 says `not uniform in general`; N-12 is the uniform case |
| `union_on_cycle(a)` of §F.3 | S5 | node H | `cycle_start` | the interval start is optional with the base as default (§G.5.3) |

Places marked **addition**, **interpretation**, or **engineering decision** are this design's own and need the reviewer's attention.
