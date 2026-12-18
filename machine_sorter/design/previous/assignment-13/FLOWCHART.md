# INFRA-03 independent flowcharts — Assignment 13
Constructed from governing README §G.4.4.1–14 before opening submitted pseudocode. Later §14 readings govern. These are design sketches, not historical code.

## Trusted container (§2, §7, §14)
```mermaid
flowchart TD
 A[Fixed bootstrap registry] --> B[Strict exchange decode rules and architecture]
 B --> C[CHECK S.K1–11 including trusted architecture comparison]
 C --> D{Checks pass and both trusted hashes match?}
 D -->|No| X[Refuse]
 D -->|Yes| E[Retain trusted canonical bytes]
 E --> F[Re-derive checked rules at each use]
 F --> G[GENERATE registry]
 G --> H[SORT TAG ROUTE ASSEMBLE STORE LOAD]
 G --> I[Meta round trip cross-check only]
```
## SORT (§5, §14)
```mermaid
flowchart TD
 A[Approved rule identity and strict decode] --> B{Trusted writer authorized?}
 B -->|No| X[Refuse whole document]
 B -->|Yes| C[Resolve record tags and keys]
 C --> D[Invalid tag or key: record fault; no row]
 C --> E[Valid tag and key: check value constraint and unit]
 E --> F[Group by typed complete key; duplicates and conflicts never overwrite]
 F --> G[Required columns conditions relations; rejected cell counts present]
 G --> H[Whole tuple foreign keys; upstream claim distinct from verified source]
 H --> I[Field conditions cardinality and empty-table consistency]
 D --> J{Any faults?}
 I --> J
 J -->|Yes| K[Rejections and neutralized CSV; no bundle]
 J -->|No| L[Canonical typed row order; attach sources; encode; placements]
```
Contribution-level checks stop after record checks and internal collision checks; do not apply complete-request obligations.
## TAG and normalize (§3, §5–6)
```mermaid
flowchart TD
 A[Verified payload] --> B[Present scalar -> scalar record]
 A --> C[Present empty table -> empty-table record]
 A --> D[Each row -> cell per present nonkey value]
 D --> E[No present nonkey cells -> row record]
 A --> F[Absent field -> no record]
 B --> G[Preserve list order typed keys and sources]
 C --> G
 E --> G
 D --> G
 F --> G
 G --> H[SORT TAG equals normalized payload; envelope excluded]
```
## ROUTE and ASSEMBLE (§4–5, §14)
```mermaid
flowchart TD
 A[Verified single producer and trusted context] --> B[Start tuples; ordered join filter expect status]
 B -->|Cardinality or unknown status| X[routing-error]
 B -->|Blocked status| Y[blocked]
 B --> C[Map every tuple; copy only; qualify from producer fixture]
 C -->|Collision| X
 C --> D[Explicit empty table for empty collection; preserve sources]
 D --> E[Validate contribution records and context]
 E --> F{All required contributions present?}
 F -->|No| G[Wait; no complete request]
 F -->|Yes| H[Authorize each contributor separately]
 H --> I{Overlapping claims?}
 I -->|Yes| J[contribution-conflict]
 I -->|No| K[Full SORT union]
 K -->|Success| L[Store assembled request; coordinator may prepare run]
```
## STORE / LOAD (§12–14)
```mermaid
flowchart TD
 A[Re-derive trusted document and writer metadata] --> B[Authorize exact component command bundle and context]
 B --> C[Verify sources and canonical normalization]
 C --> D[Output: verify runner publication using staging destination not final section]
 D --> E[Exclusive ledger lock and verify chain]
 E --> F[Validate safe paths; exclusive temp write and readback]
 F --> G[Link temp to final without replacement; remove temp]
 G --> H[Append exclusive chained entry and contributors]
 H --> I[Read back entry and file; accepted only if checks pass]
 I --> J[Release own lock]
 K[LOAD read only] --> L[Verify chain from seq 1; check section entry]
 L --> M[Compare size and SHA; trusted head if supplied]
 M --> N[Decode and verify source identity as required]
 N --> O[Accepted anchored or chain-intact-unanchored]
```
Failures before creation preserve prior sections. Interrupted final-without-entry is section-unrecorded; stale lock ledger-busy; no automatic deletion or overwrite. A failed post-creation operation is not a rollback claim. HMAC is not restart trust. Source verification distinguishes problems and identity_only; complete only with neither. No math or scheduling in sorter.
