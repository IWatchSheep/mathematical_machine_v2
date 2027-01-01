# P01.describe — independent flowchart (ChatGPT), Assignment 61

Constructed from the original README (SHA-256 7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78), especially §G.5.1 OP.DESCRIBE, P01.V1–V4, §G.1, §G.4, §G.5.10 OP.SCHEDULE/OP.RUN and P10.V1–V5, §F.6–F.8, the existing accepted PROJECT-01 contract and the Author-approved limited Assignment 61 scope. Written before opening Assignment 61's pseudocode. Prior accepted witness examples were known from the preceding conversation; the mathematical derivation here does not use their result bytes or project functions.

## 1. Mathematical operation, executed by PROJECT-01, not by the coordinator

```mermaid
flowchart TD
 A[Admitted DescribeRequest] --> B{Exactly one of chains or compositions?}
 B -- No --> E[Malformed input: error, not mathematical nonexistence]
 B -- Chains --> C[Validate chain IDs, positive integer n, strictly increasing internal cuts]
 B -- Compositions --> D[Validate chain IDs and nonempty positive integer parts]
 C --> F{Valid?}
 D --> G{Valid?}
 F -- No --> E
 G -- No --> E
 F -- Yes --> H[Append endpoints 0 and n to cuts; successive differences are lengths]
 G -- Yes --> I[Sum parts gives n; proper partial sums give cuts]
 H --> J[For each chain construct block rows: index 0 onward, start cumulative previous lengths]
 I --> J
 J --> K{All lengths equal?}
 K -- Yes --> L[is_equal true; block_length is common positive length]
 K -- No --> M[is_equal false; omit block_length]
 L --> N[Emit Chain, Block, ChainProperties; keep chain ID and order]
 M --> N
 N --> O[Check sum, adjacency, round trips, and equal predicate; canonical output]
```

M1 (§G.5.1 A/B/D, V1–V4): let boundaries b0=0, b1...bk be strictly increasing internal cuts, b(k+1)=n. Block i has start b_i and length b_(i+1)-b_i for i=0..k. All lengths positive. Telescoping sum gives n. Conversely positive parts c1...cm give n=sum(c), cuts s_j=sum(c1..cj) for j=1..m-1. The two maps invert one another, including the empty cut set. Equal means every part equals the first; common length divides n. An unequal well-formed partition succeeds with conditional block_length absent.

Independent cases:
- Cut witness c.4.2: n=4, cuts [2]. Endpoints 0,2,4 yield block rows (index,start,length)=(0,0,2),(1,2,2). Properties block_count=2, composition=[2,2], is_equal=true, block_length=2. Reverse partial sum is 2.
- Composition witness c.4.31: parts [3,1]. Sum 4, proper partial sum 3; endpoints 0,3,4 yield (0,0,3),(1,3,1). Properties block_count=2, composition=[3,1], is_equal=false, block_length absent (not null, zero or 3). Reverse differences give [3,1].

## 2. Coordinator operation, engineering boundary

```mermaid
flowchart TD
 A[Receive MachineRequest, trusted operation selection and explicitly selected case] --> B{Exactly approved operation/case/plan and source-free request?}
 B -- No --> R[Refuse at correct admission/configuration boundary; no launch]
 B -- Yes --> C[Pin actual artifact, manifest, rule and architecture bytes/index, request bytes and plan identities]
 C --> D{All pins and selected operation agree?}
 D -- No --> R
 D -- Yes --> E[Check case-owned section root/anchor and path isolation; validate whole prior ledger and trusted held anchor]
 E --> F{Trust, store and bindings valid?}
 F -- No --> T[Trust or configuration refusal; no invented run ID]
 F -- Yes --> G[CHECK and GENERATE registries; TAG/SORT actual canonical request]
 G --> H{Routing/admission successful?}
 H -- No --> S[Refusal or routing-error; no run ID]
 H -- Yes --> I[STORE exact input with approved identity; recheck boundary pins]
 I --> J[Runner prepare: sealed actual run ID; execute describe once]
 J --> K{Execution and integrity OK?}
 K -- No --> U[Report failed with actual run identity as applicable; no forged success]
 K -- Yes --> L[Verify complete output against exact independent expected rows and pinned bytes; schema, sources, status and provenance]
 L --> M{All output and trust checks pass?}
 M -- No --> U
 M -- Yes --> N[Publish sealed result; verify snapshot; STORE exact output; revalidate ledger and anchor]
 N --> O{Final trust, stage and record checks pass?}
 O -- No --> T
 O -- Yes --> P[Mark only actual stage completed; other stages unavailable/not-run as appropriate]
 P --> Q[Report complete only for all requested stages; otherwise incomplete]
```

C1 (G.5.10 and approved pilot): no mathematical computation in PROJECT-10, no fake SourceRefs, run IDs, stages, arithmetic or unavailable producers. Both real requests are restricted to the named two n=4 source-free witnesses. Refusal ordering, specific reasons and store transitions are engineering decisions that must retain accepted behavior outside the separately proposed change. Failure after a sealed invocation never becomes completed, and a policy/trust refusal cannot invent a run ID. The exact acceptance boundary for publication must be checked against the existing runner API; a failed output must not be stored as an accepted mathematical result.

C2: The existing count configuration, its request/plan identities and stores remain distinct and unchanged except for expressly approved safety extensions. Fixture semantics and unbound T01 must remain unchanged. Any plan/inventory extension must be isolated and explicitly reviewed, not silently treated as a previously approved real plan. P10.V5 assumptions and limitations retained.

## 3. Recovery boundary for the two describe witnesses

```mermaid
flowchart TD
 A[Explicit operation and case, exact section root, anchor, held pair, requested section IDs] --> B[Validate case and actual pinned documents and identities]
 B --> C{Case and store owner agree even if empty?}
 C -- No --> R[Refuse without writes]
 C -- Yes --> D[Validate whole ledger, anchor, chain and every entry's case/operation identity]
 D --> E{All legitimate even if requested list empty?}
 E -- No --> R
 E -- Yes --> F[Read requested stored bytes; validate hashes, identities and origin]
 F --> G{All requested sections match?}
 G -- No --> R
 G -- Yes --> H[Return exact stored bytes; no repair or substitution]
```

C3: Whole-store validation is required even when no sections are requested. Case identity must distinguish both requests despite identical n and shared rule/architecture pair. Ownership must not depend solely on n or a caller-supplied field. Hold all accepted store and anchor guarantees and document operating limitations for concurrent writers and path substitution.

The mathematical diagrams state necessary behavior; engineering sequencing details are compared separately in CONSISTENCY.md. No implementation or launch is authorized by this flowchart.
