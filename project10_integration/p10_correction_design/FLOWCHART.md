# Corrections of Assignments 65 to 69: flowchart

**ChatGPT's independent flowcharts govern**, as Assignment 70 asks. They are in the review package of Assignments 65 to 69: `FLOWCHART_66.md`, `FLOWCHART_67.md`, `FLOWCHART_68.md`. The drawing below is Claude's reading of the corrected parts only.

```mermaid
flowchart TD
  A[Configuration] --> B[Keep immutable identity]
  B --> C[Open: kept record, and another one for the runner]
  C --> D[Bind, admit request, accepted checks]
  D --> E{Bound values are those of the identity?}
  E -- no --> R[Refusal, nothing written]
  E -- yes --> F[Store, verify, prepare, execute, store, final check]
  F --> G[Encode report; complete the evidence]
  G --> H{Last check passes?}
  H -- no --> T[TrustRefusal, no report]
  H -- yes --> I[Return the finished result]
```
```mermaid
flowchart TD
  A[Folder and configuration text] --> B{Configuration known, folder proved safe?}
  B -- no --> X[Message, exit 1, no file]
  B -- yes --> C[Read request, run coordinator]
  C --> D{Folder still the same?}
  D -- no --> X
  D -- yes --> E[Write; publish without replacing; exit 0, 2, or 1]
```
