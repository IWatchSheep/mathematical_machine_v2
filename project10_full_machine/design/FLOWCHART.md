# The full machine — flowchart

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. **This chart is Claude's.** ChatGPT drew its own flowcharts in its reviews of Assignments 77 to 79; they are in the review archive and are the independent ones.

```mermaid
flowchart TD
  Z[paths, configuration, pins, programs] --> Y{ordinary, separate, as pinned?}
  Y -->|no| X1
  Y -->|yes| A
  A[fixture documents and pairs] --> B{admitted, and every required producer planned?}
  B -->|no| X2[exit 2: error report and problems.csv]
  B -->|yes| C[MachineRequest: plan, requirements, digests]
  C --> D{rules, pins and requirements the same when recomputed?}
  D -->|pins or rules broken| X1[exit 1]
  D -->|request differs| X2
  D -->|yes| E[next stage in order]
  E --> F{state of its producers}
  F -->|one failed| N[not-run]
  F -->|required one blocked| K[blocked]
  F -->|completed, or optional absent with a note| G[route each edge and the fixture]
  G --> H{any defect?}
  H -->|yes| R[routing-error]
  H -->|no| I{required absence?}
  I -->|yes| K
  I -->|no| J[assemble, sort, seven checks of each source, then the whole request]
  J --> L{all hold?}
  L -->|no| R
  L -->|yes| M[run the pinned program, store the result]
  M --> O{exit 0, stored, pinned producer, own run, this request, sources found?}
  O -->|no| P[failed]
  O -->|yes| Q[completed]
  N --> S{more stages?}
  K --> S
  R --> S
  P --> S
  Q --> S
  S -->|yes| E
  S -->|no| T[audit all references, report, P10.V1 to V5]
  T --> U{all hold?}
  U -->|no| X1
  U -->|yes| V[exit 0: MachineReport]
```

## The mathematics that flows

```mermaid
flowchart LR
  F[fixture] --> P2[P02 fits each row]
  P2 -->|I-01, I-02 two lattices| P3[P03 common columns]
  P3 -->|I-03 M1| P4[P04 Row 1]
  P2 -->|I-04 rows, sounds, groups| P4
  P4 -->|I-05 count N1| P5[P05 curve]
  P4 -->|I-06 groups, finish, terminal| P7[P07 journey, episode]
  P5 -->|I-07 curve, knots| P7
  P3 -->|I-08 row units, cycle units| P6[P06 integers]
  P4 -->|I-09 count N1| P6
  P5 -->|I-10 curve, shape| P8[P08 outcome]
  P7 -->|I-11 journey, episode| P8
  P3 -->|I-12 union, for information| P9[P09 readings]
  P5 -->|I-13 census| P9
  P6 -->|I-14 arithmetic| P9
  P7 -->|I-15 episode, phases; I-19 graph| P9
  P8 -->|I-17 outcome| P9
  P2 -->|I-18 sounds| P9
  P1[P01 counts] -->|I-20| P9
  P4 -->|I-21 Row 1| P9
```

The first chart is the machine's order of work, the second the meaning. The exact edges with their columns are in [`../rules/edges.txt`](../rules/edges.txt).
