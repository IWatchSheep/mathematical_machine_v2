# PROJECT-04 flowchart

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. **This chart is Claude's.** ChatGPT drew its own flowcharts in its reviews of Assignments 77 to 79; they are in the review archive and are the independent ones.

Drawn from the README passages quoted in [`reference/PROJECT_04_GOVERNING_PASSAGES.md`](../../reference/PROJECT_04_GOVERNING_PASSAGES.md).

```mermaid
flowchart TD
  A[lattice M1, fit mode, rows with sounds and groups, piece] --> B{piece ends on column lines, at most 5000 columns?}
  B -->|no| X[refused input, exit 2]
  B -->|yes| C[columns with absolute and piece index]
  C --> D{every boundary of the fit mode on a line and in the piece?}
  D -->|no| X
  D -->|yes| E[other boundaries: aligned with index, or non-aligned with their own time]
  E --> F{finish given, or exactly one phase B row?}
  F -->|no| X
  F -->|yes| G{finish on a line?}
  G -->|no| X
  G -->|yes| H{terminal end given?}
  H -->|no| T1[absent]
  H -->|yes| I{starts at the finish?}
  I -->|no| T2[not-at-finish]
  I -->|yes| J{both ends on lines?}
  J -->|no| T3[off-grid]
  J -->|yes| K{end after start?}
  K -->|no| T4[invalid-span]
  K -->|yes| L{inside the piece?}
  L -->|no| T5[outside-piece]
  L -->|yes| T6[valid: N1 columns]
```
