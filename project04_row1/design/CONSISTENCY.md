# PROJECT-04 consistency

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. This comparison is Claude's. ChatGPT's own comparisons are in its reviews of Assignments 77 to 79.

| README point | Pseudocode | Flowchart | Code | Finding |
|---|---|---|---|---|
| required against other boundaries, 02a K1 | S3 | nodes D, E | `build_row1` | agree |
| two index units, AR-14 | S4 | node C | `Row1.piece` | agree |
| order of the terminal statuses, §G.5.4 | S5 | nodes H to L | `terminal` | agree |
| M4 refinements of §F.3 | — | — | any lattice that contains the required boundaries is accepted | the component does not ask where the lattice comes from; the machine routes only M1 (A2) |
| the union and M2 are refused, §F.3 | — | — | they are not lattices of this request's table; §G.6 has no such edge | agree |
| `outside-piece`, R2-4 | S5 | node L | `terminal` | agree. §F.3 does not have this status; §G governs |
| Row1 table of §G.5.4 and edge I-21 | S1 | node C | columns `width`, `offset` | **addition**: §G.6 I-21 wants Row1(width, offset), but §G.5.4 lists the table without them |

Places marked **addition**, **interpretation**, or **engineering decision** are this design's own and need the reviewer's attention.
