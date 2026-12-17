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


## Revision recorded in Assignment 10A

The two diagrams above are ChatGPT's original construction. Their bytes are also kept in `previous/chatgpt-assignment-10/FLOWCHART.md`, SHA-256 `c08e3614f5a94a05c29565ccf01aa1cd62f7a8f9fac701fc9417fd3f7cce96ab`. This section does not replace those diagrams. It records the gates the completed design adds.

The original publication diagram already refuses before any write, checks the seal and the 23 columns, then checks the destination, then writes. The completed contract writes a same-directory temporary file and then replaces the destination. A failure before the replacement leaves the destination unchanged. A mismatch after the replacement is a separate evidence failure.

The original execution diagram branches on exit 1 or 2 before treating the run as success. The completed contract keeps that order and states it against the pseudocode: the exit class is judged before a success schema is applied. An accepted error document is evidence. A success-schema document is not accepted as that evidence.

```mermaid
flowchart TD
  A[Sealed invocation, first execute] --> B[Mark attempted]
  B --> C{Artifact still verified?}
  C -- no --> S1[artifact-refused]
  C -- yes --> D{Directory, input hash, and output names still clean?}
  D -- no --> S2[stale-output]
  D -- yes --> E{Process group or job object available?}
  E -- no --> S3[start-failed]
  E -- yes --> F[Launch without a shell]
  F --> G{Timeout?}
  G -- yes --> S4[timeout; kill the tree; trust no output; omit exit code]
  G -- no --> H{Integer exit code?}
  H -- no --> S5[abnormal-termination; omit exit code]
  H -- other --> S5
  H -- 2 --> I{Accepted error document?}
  I -- yes --> S6[input-error; evidence only]
  I -- no --> S7[invalid-output]
  H -- 1 --> J{File absent or accepted error document?}
  J -- yes --> S8[internal-error]
  J -- no --> S7
  H -- 0 --> K{Fresh ordinary partial file?}
  K -- absent --> S9[missing-output]
  K -- link or unexpected final --> S7
  K -- present --> L{Schema, canonical bytes, exact provenance?}
  L -- no --> S7
  L -- yes --> S0[ok; rename; seal snapshot]
```

A second execute of an attempted invocation does not enter this diagram. Prepare that never seals an invocation does not enter it either. Those are caller faults or prepare findings, not an eleventh status.

## Revision recorded in Assignment 10B

The diagrams above, including the Assignment 10A diagram, stay in place. This section records the operational gates Assignment 10B adds. It does not rename the ten outcomes and it does not add a comparison.

The execution path, after the child is contained and before any file is accepted:

```mermaid
flowchart TD
  A[Child contained before it can run] --> B[Drain both streams while waiting]
  B --> C{Deadline?}
  C -- yes --> T[timeout; kill the tree; omit exit code; trust no output]
  C -- no --> D[Reap the primary, then clean descendants]
  D --> E{Cleanup finished within 5000 ms?}
  E -- no --> U[abnormal-termination; cleanup-incomplete; trust no output]
  E -- yes --> F{Linux signal on the primary?}
  F -- yes --> V[abnormal-termination; omit exit code]
  F -- no --> G{Exit 0, 1, or 2?}
  G -- no --> W[abnormal-termination; record the integer]
  G -- yes --> H{Input still an ordinary file with the sealed digest?}
  H -- no --> X[invalid-output; do not read the output]
  H -- yes --> I[Open the output only if it is an ordinary single-link file]
```

Publication, before the twenty-three rows can authorize a write:

```mermaid
flowchart TD
  A[Presented invocation and result] --> B{Both are the ledger rows, canonical bytes and seals equal?}
  B -- no --> F[ledger-mismatch; 23 evidence rows; destination unchanged]
  B -- yes --> C{All 23 comparisons match?}
  C -- no --> F2[Refuse; destination unchanged]
  C -- yes --> D{Inside the root by segments, not the manifest, not artifact or work, ordinary file?}
  D -- no --> F2
  D -- yes --> E[Write the snapshot and replace]
```

A string prefix is not the containment test. `/approved` does not contain `/approved-evil`.

## Revision recorded in Assignment 11

The diagrams above stay in place. The Author approved one path-policy amendment before implementation. It does not add a status or a comparison.

The manifest file and a publication destination remain strictly inside an approved root. The manifest's parent may be that root or a directory inside it. A destination equal to the root is refused. Segment containment is unchanged, so `/approved` does not contain `/approved-evil`.

A relative segment and an absolute segment use the same rejection rules, including reserved device names, a trailing dot or space, and a segment that contains `~` or `\`. A short name is not resolved. When an existing path is compared with a protected file, the operating-system file identity is required. If that identity cannot be read, the path is refused.
