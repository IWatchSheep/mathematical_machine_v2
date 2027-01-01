# Command: flowchart

**Drawn by Claude. It is not ChatGPT's independent reading.**

```mermaid
flowchart TD
  A[machine --config --input --output] --> B{Places ordinary, names exact, nothing old there?}
  B -- no --> X1[Exit 1. Nothing written]
  B -- yes --> C{Operator's configuration readable, closed, approved?}
  C -- no --> X2[Error document. Exit 1]
  C -- yes --> D[run_machine]
  D --> E{Record}
  E -- MachineRun --> F[evidence.json, output.json. Exit 0, also with failed stages]
  E -- InputRejection --> G[problems.csv, error document. Exit 2]
  E -- ConfigurationRefusal --> X2
  E -- TrustRefusal --> H[Evidence, error document. Exit 1]
  D -- exception --> I[Shown on stderr. Exit 1. No output.json]
```
