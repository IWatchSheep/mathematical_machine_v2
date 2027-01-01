# PROJECT-09 flowchart

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. **This chart is Claude's.** ChatGPT drew its own flowcharts in its reviews of Assignments 77 to 79; they are in the review archive and are the independent ones.

Drawn from the README passages quoted in [`reference/PROJECT_09_GOVERNING_PASSAGES.md`](../../reference/PROJECT_09_GOVERNING_PASSAGES.md).

```mermaid
flowchart TD
  A[fixtures with episode, chain, phases, composition] --> B{blocks equal the chain, composition sums to N1, both phases?}
  B -->|no| X[refused input, exit 2]
  B -->|yes| C[Row 1 reading]
  B --> D[arithmetic reading]
  B --> E[story-step reading]
  B --> F{union supplied?}
  F -->|yes| G[boundary-union reading, informational]
  C --> H[each pair of fixtures: same chain, and what differs]
  E --> H
  G --> H
  P[n with counts, census, arithmetic] --> Q{all for the same n, n at most 16?}
  Q -->|no| X
  Q -->|yes| R[five pairs of counts]
  R --> S{each pair equal?}
  S -->|no| X
  S -->|yes| T[five correspondences hold]
  U[two full objects] --> V[15 properties compared]
  V --> W{chains equal and the property differs?}
  W -->|yes| Y[forgotten]
  W -->|no| Z[preserved]
```
