# PROJECT-01 packaging — independent design flowcharts (Assignment 23)

Derived from original README F.2.5, F.2.6 E-A–E-G, G.5.1, accepted INFRA-02 and source CLI. The following is a design, not an executed build. This review proposes the specific resolutions in CONSISTENCY.md for Author approval. No prior flowchart or accepted code is changed.

## P1 — Authorization and source checkpoint
```mermaid
flowchart TD
 A[Accepted source CLI and protected components] --> B{Author approves packaging design and decisions?}
 B -- No --> STOP[Stop without build]
 B -- Yes --> C[Register acceptance and approved design]
 C --> D[Prepare exact source checkpoint proposal and recipe]
 D --> E{Author authorizes commit separately?}
 E -- No --> STOP
 E -- Yes --> F[Verify exact staged tree and LF identities]
 F --> G{Clean candidate regression and fingerprints match?}
 G -- No --> STOP
 G -- Yes --> H[Create authorized immutable source checkpoint]
 H --> I[Record Git SHA-1 and native object SHA-256]
 I --> J{Build and tool installation separately authorized?}
 J -- No --> STOP
 J -- Yes --> P2[Proceed to P2]
```

## P2 — Build candidate
```mermaid
flowchart TD
 A[Accepted commit snapshot only] --> B[Verify interpreter architecture and pinned build dependencies]
 B --> C{Exact verified lock and official compatibility?}
 C -- No --> X[Stop and report; no silent upgrade]
 C -- Yes --> D[Fresh disposable staging directory; separate environment]
 D --> E[Build folder candidate using accepted cli.py and eight explicit data file inputs]
 E --> F{Build and layout valid?}
 F -- No --> X
 F -- Yes --> G[Observe actual frozen pin file accesses; no source checkout at runtime]
 G --> H{All eight pins independently hashed and loaded at correct layout?}
 H -- No --> X
 H -- Yes --> I[Inventory complete ordinary folder; canonical sibling candidate manifest]
 I --> J{Runner verify_artifact accepts exact complete folder?}
 J -- No --> X
 J -- Yes --> P3[Proceed to P3]
```

## P3 — Actual executable and final manifest qualification
```mermaid
flowchart TD
 A[Candidate folder and candidate manifest digest] --> B[Native Windows direct executable witnesses plus negative cases]
 B --> C[Separate destructive test copies; manifest tamper refusals]
 C --> D{Required tests and preserved initial folder identities match?}
 D -- No --> X[Reject candidate; rebuild is new candidate]
 D -- Yes --> E[Later authorized actual runner prepare execute promotion and timeout tests]
 E --> F{Required runner tests pass?}
 F -- No --> X
 F -- Yes --> G[Finalize manifest verification results and evidence index]
 G --> H[Record final sibling digest; verify whole unchanged folder]
 H --> I[Repeat required manifest-dependent positive checks on final digest]
 I --> J{Exact final digest and output identities confirmed?}
 J -- No --> X
 J -- Yes --> K[Freeze candidate; no rewrite]
 K --> P4[Proceed to P4]
```
The intermediate test manifest is a candidate, never a trusted accepted identity. A change of manifest digest creates a different call identity even if folder bytes are unchanged. Do not reuse an old sealed result or ledger for the new digest.

## P4 — Preservation and independent acceptance
```mermaid
flowchart TD
 A[Frozen candidate and final evidence] --> B{Author chooses separate local and off-computer backup locations?}
 B -- No --> X[Stop; no full artifact acceptance]
 B -- Yes --> C[Create two copies; verify each manifest, folder and evidence]
 C --> D[Restore from verified copy and verify restored bytes and tests]
 D --> E{Independent artifact review and all required checks pass?}
 E -- No --> X
 E -- Yes --> F{Author accepts artifact and authorizes new dist placement?}
 F -- No --> X
 F -- Yes --> G[Place only at new unused version path; verify again]
 G --> H[Later separately authorized coordinator design and real P01.count integration]
 H --> I[Progressive cumulative integration tests; no fixture substituted for real result]
```
No upload of binary, no overwrite of accepted versions, no writes to permanent historical backups. No PROJECT-02 until PROJECT-01 integration is separately accepted.


## Assignment 24 notes

The chart above remains ChatGPT's Assignment 23 independent flowchart. Those bytes are 4,128 bytes, SHA-256 `5c99b2fce8e321b1cfba34c5d61cf7ea92e21b7f25b9d3f0ae9d7da4618a14f5`. They are adopted unchanged.

On 2026-12-23 the Author accepted the amended packaging design, including ChatGPT's five decision resolutions and ED-23R-1 through ED-23R-4, and authorized Assignment 24, the packaging design registration and source-checkpoint proposal. The original Assignment 23 design is preserved in [`previous/assignment-23/`](previous/assignment-23/).

P1 is the current authorized work: register acceptance, prepare the exact source-checkpoint proposal and recipe, and stop before a commit. A later separately authorized commit, clean-candidate verification, and build remain later gates. P2, P3, and P4 are not executed in this assignment. These notes are not artifact acceptance.
