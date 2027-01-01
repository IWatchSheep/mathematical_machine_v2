# PROJECT-07 consistency

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. This comparison is Claude's. ChatGPT's own comparisons are in its reviews of Assignments 77 to 79.

| README point | Pseudocode | Flowchart | Code | Finding |
|---|---|---|---|---|
| first arrival, 04a M1 | S2 | node C | `journey` | agree |
| no silent truncation, 05a P4 | S2 | node F | `journey` | agree |
| steps after the arrival | S3 | node G | `JourneyStatus.phased_steps` | the README does not say what phase they have. 04a M1 ends the main journey at the arrival, so they have none |
| phases looked up, not guessed, E-8 | S3 | node G | `phases` | agree |
| η starts at the finish, 04a M1 | S4 | node J | `episode` | agree |
| rows of PROJECT-04 and 05 agree, D77-01 | S0 | node S | `check_spans`, `check_terminal`, `check_curve` | **addition** of Assignment 78: the relations are those of §G.5.4 and §G.5.5. They are judged again here, because a request can be written by hand |
| phases of an arrived path | S3 | node G | `JourneyStatus.phased_steps` | **approved amendment** AM-78-01: steps up to the first arrival, and no claim about a later step |
| story durations δ | — | — | Row 1 indices of the group | §G.5.7 gives steps their Row 1 range; durations are not a second input |

Places marked **addition**, **interpretation**, or **engineering decision** are this design's own and need the reviewer's attention.
