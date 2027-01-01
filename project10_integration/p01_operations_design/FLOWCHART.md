# Native equal-partitions, refine, and join-meet: flowchart

**Drawn by Claude. It is not ChatGPT's independent reading.** ChatGPT draws its own from the governing text during its review, and that one decides.

```mermaid
flowchart TD
  A[Trusted configuration] --> B{One P01 command integrated?}
  B -- none --> N[Unbound run. The stage is not-run]
  B -- two --> R0[Refuse]
  B -- one --> C{Named case approved, keys and containers exact?}
  C -- no --> R1[ConfigurationRefusal. Nothing written]
  C -- yes --> D{Machine request is one of the two plans?}
  D -- no --> R2[InputRejection. Nothing written]
  D -- yes --> E[Route the pinned request. Input STORE]
  E --> F[Prepare, execute once, read output]
  F --> G{Exit 0 and output there?}
  G -- no --> H[failed. A reliability failure, never an absence]
  G -- yes --> I{Each table equal to its constant, then the bytes?}
  I -- no --> H
  I -- yes --> J{A row of absences?}
  J -- yes --> K[completed: the answer is that none exists]
  J -- no --> L[completed: the tables are the answer]
  K --> M[Output STORE, final check, report]
  L --> M
```

The question about absences changes nothing in the program. It is drawn because both answers go the same way.
