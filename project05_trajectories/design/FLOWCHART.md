# PROJECT-05 flowchart

**Status: candidate of Assignments 77 to 79, not accepted.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed Assignments 77 and 78; its review of this version is still to come. **This chart is Claude's.** ChatGPT drew its own flowcharts in its reviews of Assignments 77 and 78; they are in the review archive and are the independent ones.

Drawn from the README passages quoted in [`reference/PROJECT_05_GOVERNING_PASSAGES.md`](../../reference/PROJECT_05_GOVERNING_PASSAGES.md).

```mermaid
flowchart TD
  A[n1 and a composition] --> B{parts positive and sum n1, at most 2000?}
  B -->|no| X[refused input, exit 2]
  B -->|yes| C[knots at the partial sums]
  C --> D[polygon heights]
  C --> E[staircase heights]
  D --> F[second differences]
  E --> F
  F --> G{all zero?}
  G -->|yes| H[affine]
  G -->|no| I{none negative?}
  I -->|yes| J[convex]
  I -->|no| K{none positive?}
  K -->|yes| L[concave]
  K -->|no| M[mixed]
  N[refine by f] --> O[every part times f] --> C
  P[census of n, n at most 16] --> Q[each composition of n] --> D
```
