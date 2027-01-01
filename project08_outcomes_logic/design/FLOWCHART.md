# PROJECT-08 flowchart

**Status: candidate of Assignments 77 to 79, not accepted.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed Assignments 77 and 78; its review of this version is still to come. **This chart is Claude's.** ChatGPT drew its own flowcharts in its reviews of Assignments 77 and 78; they are in the review archive and are the independent ones.

Drawn from the README passages quoted in [`reference/PROJECT_08_GOVERNING_PASSAGES.md`](../../reference/PROJECT_08_GOVERNING_PASSAGES.md).

```mermaid
flowchart TD
  A[journey, episode, curve, shape, valuation] --> B{rows agree with each other?}
  B -->|no| X[refused input, exit 2]
  B -->|yes| C{journey status}
  C -->|not arrived| D{valence given?}
  C -->|not first arrival| E{valence given?}
  C -->|main journey| F{valence given?}
  D -->|yes| X
  D -->|no| G[incomplete]
  E -->|yes| X
  E -->|no| H[not evaluated]
  F -->|no| X
  F -->|yes| I[success or disappointment as supplied]
  I --> J{terminal curve and reference given?}
  J -->|both| K[match if every transition equals the reference]
  J -->|no reference| L[shape only, if there is a curve]
  J -->|reference without curve| X
  M[catalogue] --> N{one of each complementary pair per item?}
  N -->|no| X
  N -->|yes| O[common attributes]
  O --> P[each implication: valid, vacuous, first counterexample]
```
