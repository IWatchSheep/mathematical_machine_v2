# PROJECT-02 flowchart

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. **This chart is Claude's.** ChatGPT drew its own flowcharts in its reviews of Assignments 77 to 79; they are in the review archive and are the independent ones.

Drawn from the README passages quoted in [`reference/PROJECT_02_GOVERNING_PASSAGES.md`](../../reference/PROJECT_02_GOVERNING_PASSAGES.md).

```mermaid
flowchart TD
  A[sounds of a row and a named mode] --> B{exact rationals, end after start, groups in order?}
  B -->|no| X[refused input, exit 2]
  B -->|yes| C[span of each group: least start, greatest end]
  C --> D{mode}
  D -->|G| E[span ends]
  D -->|S| F[all sound ends]
  E --> G[distinct times, increasing]
  F --> G
  P[a given boundary set] --> Q{strictly increasing?}
  Q -->|no| X
  Q -->|yes| G
  G --> H{two or more times?}
  H -->|no| U[unconstrained: every width fits]
  H -->|yes| I[width = generator of all differences]
  I --> J[offset = first time modulo width]
  J --> K[index of each time, gap multiples]
  K --> L{skeleton asked, mode G?}
  L -->|no| R[fits, lattices, memberships, gaps]
  L -->|yes| M[walk the groups: a later start adds a gap block, then the group block]
  M --> N[PROJECT-01 chain with a cut at each block end]
```
