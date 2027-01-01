# PROJECT-03 flowchart

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. **This chart is Claude's.** ChatGPT drew its own flowcharts in its reviews of Assignments 77 to 79; they are in the review archive and are the independent ones.

Drawn from the README passages quoted in [`reference/PROJECT_03_GOVERNING_PASSAGES.md`](../../reference/PROJECT_03_GOVERNING_PASSAGES.md).

```mermaid
flowchart TD
  A[two different lattices] --> B{two rows, different identifiers, width positive, offset canonical?}
  B -->|no| X[refused input, exit 2]
  B -->|yes| C[M1: gcd of both widths and the offset difference]
  C --> D[lcm of the widths; units m and n of M1]
  D --> E{offset difference is a multiple of the gcd of the widths?}
  E -->|no| F[no common cycle; only width-product applies]
  E -->|yes| G[base in the first period, period = lcm, l = m n]
  G --> H{cycle start given?}
  H -->|no| I[start = base]
  H -->|yes| J{on both lattices?}
  J -->|no| K[not shared: no union]
  J -->|yes| L[start = the given line]
  I --> M[join of both cut sets on l]
  L --> M
  M --> N[union with uniform yes or no; never Row 1]
  F --> O{cycle start given?}
  O -->|yes| K
```
