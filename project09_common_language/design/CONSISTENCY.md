# PROJECT-09 consistency

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. This comparison is Claude's. ChatGPT's own comparisons are in its reviews of Assignments 77 to 79.

| README point | Pseudocode | Flowchart | Code | Finding |
|---|---|---|---|---|
| story unit is a step, M-H2 | S3 | node E | `project` | agree |
| P09.V3: every correspondence holds | S6 | node S | `correspondences` | a false one can only come from wrong rows, so it is a refused input and not a result with `holds` false |
| P09.V4: at least one witness | S5 | node H | checked in the tests for M and its twin; at run time each witness is checked to be true | **approved amendment** AM-78-02: P09.V4 is a statement about the test fixtures. A request with unrelated fixtures is valid and need not contain a witness |
| `Witness.not_compared` | S5 | node H | `not_compared` | **addition** of Assignment 78: absence of evidence is not equality |
| rows behind a correspondence, D77-03 | S6 | node Q | `component.py` | **corrected** in Assignment 78: incomplete or contradicting rows passed when two false counts were equal. **Corrected** in Assignment 79 (D78-01): the answer claimed published rows when the references only said so |
| forgotten iff, §G.5.9 C | S7 | node W | `losses` | agree |
| `Loss.differs`, `Projection.equals_row1` | S4, S7 | nodes C, V | `component.py` | **addition**: without them `preserved` hides whether the values differed, and P09.V2 wants the difference reported |
| tables keyed by fixture | — | — | tables `Fixture…` | **engineering decision**: same rows, with the fixture in front of the key, as §G.5.9 asks for `losses` |

Places marked **addition**, **interpretation**, or **engineering decision** are this design's own and need the reviewer's attention.
