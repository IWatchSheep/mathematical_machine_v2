# ED-25 independent flowchart (ChatGPT)

Derived from the governing requirements: S.V2 payload equality, S.V3 typed key order, §G.4.4.2 scalar-only column lists, S.V10 cross-check, ED-19 trusted container, and ED-21 separate architecture reference. The two branches never replace the fixed bootstrap reader. For the specific representation conflict the owner's Literal list is a child relation, not a new wire type.

```mermaid
flowchart TD
 subgraph Trusted["Existing trusted path"]
  A[Bootstrap schema plus known semantic keys] --> B[Generate ordinary meta rule and architecture pair]
  B --> C[Decode pair using fixed bootstrap reader]
  C --> D{CHECK all and approved digests?}
  D -->|no| X[Refuse]
  D -->|yes| E[GENERATE meta projection registry]
 end
 subgraph Cross["Independent payload cross-check"]
  F[Original rule or architecture bytes] --> G{Fixed bootstrap decode succeeds?}
  G -->|no| X
  G -->|yes| H[Retain independent canonical source payload]
  H --> I[Project root and catalogue presence]
  I --> J[Project semantic keys and typed fields with source ordinals]
  J --> K[Project Literal owner slot presence and child ordinals]
  K --> L[TAG and universal SORT]
  E --> L
  L --> M{Accepted projection?}
  M -->|no| X
  M -->|yes| N[Validate all projection bindings and invert]
  N --> O{Complete coherent reconstruction?}
  O -->|no| X
  O -->|yes| P[Canonical encode reconstructed payload with fixed bootstrap]
  P --> Q{Canonical payload equals independent source?}
  H --> Q
  Q -->|no| X
  Q -->|yes| R[Record this document round-trip pass]
 end
 R --> S{All distinct accepted rule and architecture documents including meta and its architecture tested?}
 S -->|no| F
 S -->|yes| T[Check negative cases and external evidence]
```

For rejected rule documents the required outcome is the specified refusal, not a successful round trip. The inverse may reorder rows by preserved source_ordinal to restore list order; universal SORT itself orders by actual typed semantic keys. No meta acceptance is inferred from a projection or a classification alone.

Comparison with Grok's proposal: the operation order and lossless child-table representation agree. The chart makes explicit the independent source comparison, trusted approval before GENERATE, rejection gates and finite corpus requirement. The clarifications in REVIEW_AND_ASSIGNMENT_14D.md apply.
