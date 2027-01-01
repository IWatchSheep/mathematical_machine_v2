# PROJECT-06 flowchart

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. **This chart is Claude's.** ChatGPT drew its own flowcharts in its reviews of Assignments 77 to 79; they are in the review archive and are the independent ones.

Drawn from the README passages quoted in [`reference/PROJECT_06_GOVERNING_PASSAGES.md`](../../reference/PROJECT_06_GOVERNING_PASSAGES.md).

```mermaid
flowchart TD
  A[integers with roles, requested pairs] --> B{positive, at most 10^12, identifiers known?}
  B -->|no| X[refused input, exit 2]
  B -->|yes| C[prime powers by trial division]
  C --> D[all divisors]
  D --> E{at most 240?}
  E -->|no| X
  E -->|yes| F[factor pairs = affine structures]
  C --> G[coprime pairs: every prime power whole on one side]
  C --> H[square factors d, and coprime pairs of n over d squared]
  C --> I[class, tau, omega, B, squarefree]
  F --> J[result]
  G --> J
  H --> J
  I --> J
  A --> K[pair m, n: gcd and product]
  K --> L{a cycle count equals the product?}
  L -->|yes| M[is the pair one of its coprime pairs]
  L -->|no| N[only coprime and product]
  M --> J
  N --> J
```
