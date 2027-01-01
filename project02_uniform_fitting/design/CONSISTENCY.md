# PROJECT-02 consistency

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. This comparison is Claude's. ChatGPT's own comparisons are in its reviews of Assignments 77 to 79.

| README point | Pseudocode | Flowchart | Code | Finding |
|---|---|---|---|---|
| coarsest width, 02 Cor. 2.1 | S3 | node I | `rational_gcd`, `fit` | agree |
| no default mode, E-5 | S1 | node D | `boundaries` | agree |
| 0 or 1 point is an answer, Remark 2.3 | S2 | node H to U | `Unconstrained` | agree |
| gaps are blocks too, R2-3 | S4 | node M | `skeleton` | agree. §F.3 says only `skeleton`; §G governs |
| `Group` and `Boundary` rows are results, R-6, R-7 | tables | node R | `component.py` | agree |
| `RowData(row_id, groups, sounds)` of §F.3 | — | — | `RowData(row_id, groups)` | §G.5.2 derives the groups from the sounds, so the second argument is gone. §G governs |

Places marked **addition**, **interpretation**, or **engineering decision** are this design's own and need the reviewer's attention.
