# Call protection: flowchart

**Drawn by Claude. It is not ChatGPT's independent reading.** ChatGPT draws its own from the governing text during its review, and that one decides.

```mermaid
flowchart TD
  A[Open configuration; limit checked once] --> B[Make record from constants]
  B --> C{Record exact?}
  C -- no --> R1[Refuse: substituted call metadata. Nothing written]
  C -- yes --> D{Installed program whole?}
  D -- no --> R2[Refuse: artifact not approved]
  D -- record changed --> R1
  D -- yes --> E[Bind case, request, view, record, digest, limit]
  E --> F{Bound values approved?}
  F -- no --> R3[Refuse: wrong container]
  F -- yes --> G[Route, input STORE, a binding check before each step]
  G --> H[New private record: verify program]
  H --> I{Damage?}
  I -- yes --> R4[Refuse: changed trusted artifact]
  I -- no --> J[Another private record: prepare]
  J --> K{Binding, held values, private record, sealed fields exact?}
  K -- no --> R5[Refuse. No process]
  K -- yes --> L[Execute once]
  L --> M{The same questions again}
  M -- no --> R6[Refuse. The process stays in the evidence]
  M -- yes --> N[Output checks and STORE as accepted]
  N --> O[Final check, report, last binding check]
```
