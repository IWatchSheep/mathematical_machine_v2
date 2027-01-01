# PROJECT-07 flowchart

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. **This chart is Claude's.** ChatGPT drew its own flowcharts in its reviews of Assignments 77 to 79; they are in the review archive and are the independent ones.

Drawn from the README passages quoted in [`reference/PROJECT_07_GOVERNING_PASSAGES.md`](../../reference/PROJECT_07_GOVERNING_PASSAGES.md).

```mermaid
flowchart TD
  A[graph, goal, path, step groups, group spans, terminal, curve] --> S{one scale, one piece start, status and knots agree, one document each?}
  S -->|no| X
  S -->|yes| B{states known, goal not empty, every step an edge?}
  B -->|no| X[refused input, exit 2]
  B -->|yes| C{goal reached?}
  C -->|never| D[not arrived: no episode]
  C -->|first at the last state| E[main journey]
  C -->|earlier| F[not first arrival: prefix shown, no episode]
  D --> G{each step has its group, A before B, contiguous?}
  E --> G
  F --> G
  G -->|no| X
  G -->|yes| H{main journey with both phases?}
  H -->|no| R[phases and status only]
  H -->|yes| I{terminal supplied and valid?}
  I -->|no| R
  I -->|yes| J{last step ends at the finish, curve sums to N1?}
  J -->|no| X
  J -->|yes| K[terminal levels at the knots]
  K --> L[skeleton n2, n3, N1]
```
