# INFRA-02 — independent flowcharts
Basis: original README §F.2.6 E-A–G, §G.4.4.12–13, P10 Stage and scheduling rules. Constructed before reading the submitted pseudocode. Diamonds denote decisions; rejection paths never publish.

```mermaid
flowchart TD
 A[Trusted call manifest and requested component/job] --> B{Exact approved path, version and manifest digest?}
 B -- no --> F[Refuse and record failure]
 B -- yes --> C[Verify entire artifact inventory and every SHA-256]
 C --> D{Missing, changed, extra file or unsafe path?}
 D -- yes --> F
 D -- no --> E[Bind invocation identity and input hashes]
 E --> G[Allocate fresh working directory]
 G --> H{Output absent before launch?}
 H -- no --> F
 H -- yes --> I[Launch exact artifact as separate process]
 I --> J{Timeout, killed or abnormal exit?}
 J -- yes --> K[Record reliability failure; trust no output]
 J -- no --> L{Exit code}
 L -- 1 or 2 --> M[Record handled failure; validate error evidence if present; never publish success]
 L -- 0 --> N{Fresh completed output exists?}
 N -- no --> K
 N -- yes --> O[Validate schema, exactness and provenance with exchange]
 O --> P{Valid and bound to invocation?}
 P -- no --> K
 P -- yes --> Q[Record verified output bytes and digest; seal result in process]
```

```mermaid
flowchart TD
 A[Publish result with expected invocation and destination] --> B{Seal, ledger and invocation match?}
 B -- no --> F[Refuse without changing destination]
 B -- yes --> C{Successful verification and recording complete?}
 C -- no --> F
 C -- yes --> D{Output SHA and all 23 comparison columns match?}
 D -- no --> F
 D -- yes --> E{Safe destination and no links?}
 E -- no --> F
 E -- yes --> G[Write verified bytes to unique same-directory temporary file]
 G --> H[Replace destination atomically where supported]
 H --> I[Return publication evidence]
```

The README fixes the cardinalities of status and comparison fields but does not enumerate them here. These diagrams preserve those gates without inventing historical names. The sorter section store is a different policy (no-overwrite link and restart ledger), not part of this runner. Separate processes are not a security sandbox. The historical onefile survivor is evidence that timeout cleanup must be explicitly bounded and disclosed, not assumed.
