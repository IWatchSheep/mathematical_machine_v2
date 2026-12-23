# PROJECT-01 integration — independent governing flowchart (Assignment 19 review)
Scope: design only. Derived from original README §C P01, F.2.3, F.2.6 E-B–F, F.6, F.8, G.1.1–6, G.4.3, G.4.4.1–2/14, G.5.1, G.6 and accepted core design. Original README SHA-256 7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78. This chart identifies unresolved engineering and specification decisions rather than silently supplying missing contracts. No approval is implied.

## I. Command and exchange
```mermaid
flowchart TD
 A[Approved component command and fresh run directory] --> B{Recognized command and valid invocation}
 B -->|Malformed input reportable| E[Exit 2 with exact error document and problems CSV]
 B -->|Internal failure| F[Exit 1 error if possible]
 B -->|Yes| C[Verify trusted rule and architecture identities; CHECK then GENERATE correct bundle registry]
 C --> D{Trusted configuration valid}
 D -->|No| F
 D -->|Yes| G[Read input; exact exchange decode; TAG and SORT with admitted writer context]
 G --> H{Schema and row contract valid}
 H -->|No| E
 H -->|Yes| I[Validate mathematical input preconditions and wrapper resource bounds]
 I -->|Malformed| E
 I -->|Representability or operational failure| J[Resolve documented boundary policy before implementation]
 I -->|Admitted| K[Dispatch mathematical operation via accepted core]
 K --> L[Build result records and retain correct original SourceRefs]
 L --> M[Sort result per checked rules; verify complete output and provenance]
 M --> N{Encoding and publication-ready normalization valid}
 N -->|No| F
 N -->|Yes| O[Write complete canonical result to runner supplied partial path]
 O --> P[Exit 0; runner verifies and renames]
```
Error writer must target runner-supplied partial output on exit 2 or handled exit 1, not final output; companion CSV required on exit 2. Exact filenames and error creation API must be fixed in design. Crashes/timeouts yield no trusted output. G.4.4 distinguishes TAG/SORT data organization from executable mathematics. Request and result must use the real checked generated registries, not a hand-written witness-only schema.

## II. Mathematical dispatch
```mermaid
flowchart TD
 A[Admitted command] --> B{Which command}
 B -->|describe| C{Exactly one input form}
 C -->|Cuts| D[Validate n and increasing internal cuts; chain_from_cuts]
 C -->|Composition| E[Validate nonempty positive parts; chain_from_composition]
 C -->|Invalid| X[Schema error exit 2]
 D --> F[Core describe: Chain Block ChainProperties]
 E --> F
 B -->|equal-partitions| G{d present}
 G -->|No| H[Core equal_partitions by positive divisors]
 G -->|Yes and POS| I[Core equal_partition]
 I --> J{d divides n}
 J -->|Yes| K[Return corresponding equal chain]
 J -->|No| U[Conflict: G.5.1 F error versus F.2.3 E-C G.1.6 and accepted absence]
 U --> V[Author-approved interface amendment required: explicit absence row exit 0 proposed]
 H --> F
 K --> F
 B -->|refine| L[Resolve unique pair keys against valid chains with same n]
 L --> M[Core refines both directions; false is valid]
 B -->|join-meet| N[Resolve unique pair keys and same n]
 N --> O[Core Boolean union and intersection; check output identifiers]
 O --> P[Input and derived Chain rows plus JoinMeet rows]
 B -->|count| Q[Positive n; preflight output representability]
 Q --> R[Core partition_count and equal_partition_count; no chain enumeration]
 R --> S[Count row in CountResult]
 F --> T[Result bundle]
 V --> T
 M --> T
 P --> T
 S --> T
```
Malformed input never treated as absence. No equal-partition-join substitution. G.5.1 V1-V8 are independent verification obligations, not new mathematical implementation. No new cutoffs in the accepted core; wrapper operational/serialization gates need explicit engineering approval. IDs are limited to 64 characters (G.1.2).

## III. Real integration — later approval gates
```mermaid
flowchart TD
 A[Approved wrapper source] --> B[Separately approved frozen artifact and manifest]
 B --> C[Reviewed real-mode container/config and coordinator extension]
 C --> D{Trusted configuration and StagePlan admitted}
 D -->|No| E[Configuration or input refusal; no launch]
 D -->|Yes| F{P01.count bound to approved artifact}
 F -->|No| G[not-run; not-integrated; no run_id]
 F -->|Yes| H[Admit exactly the real CountRequest contributor; assemble and STORE input]
 H --> I[Runner prepare and execute in fresh directory]
 I --> J{Runner ok and output verified}
 J -->|No| K[Failure report; no result publication]
 J -->|Yes| L[Verify provenance and STORE output through runner.publish]
 L --> M{Ledger and independent anchor intact}
 M -->|No| N[TrustRefusal; no completed report]
 M -->|Yes| O[Record actual completed stage and sealed run_id]
 O --> P[Repeat all earlier checks plus P01 real invocation]
 G --> Q[Other unavailable stages remain not-run; full report incomplete]
 P --> Q
 Q --> R[I-20 pending until P09; no checkpoint A or F.8 claim]
```
Configuration-only activation is impossible in the currently accepted fixture coordinator; the extension requires a separately reviewed design and author authorization. The integration chart is not permission to modify it now.

## Assignment 19A notes

The mermaid diagrams above are ChatGPT's Assignment 19 independent chart. They were not edited. The adopted prefix is 5,171 bytes, SHA-256 `f17e019cbb31ed183dc9e4608cb6a959202b0ad4b15964393a1ab4470eb66114`.

The unresolved nodes named in that chart are closed in this revision as engineering decisions, not as silent chart edits:

- Trusted containers are n-specific checked rule and architecture documents. Symbolic `unit(n)` is not written into a checked container.
- Canonical local results omit empty `sources`. TAG/SORT uses the accepted sorter.
- Real-mode activation is a later coordinator extension, not configuration alone.
- Derived IDs that would exceed 64 characters are refused. Count `n > 333` is exit 1 after preflight.
- `describe` tests presence XOR, then the chosen list is non-empty.
- The Author approved EqualAbsence for a positive nondivisor. That approval is a V2 interface amendment. Precedence of G.1.6 over G.5.1 F is not claimed.
- Error documents go to the runner partial path. Problems CSV is `problems.csv` in the fresh run directory.

## ChatGPT Assignment 19A independent amendment — proposed boundary flow

This supplements the preceding charts; it is not an approved replacement. Implement nothing until revised commented pseudocode, expected results and Author approval. See A19A-01–03 in CONSISTENCY.md.

```mermaid
flowchart TD
 A[Trusted selected container and command] --> B{Both pins and CHECK valid?}
 B -->|No| I[Internal refusal exit 1]
 B -->|Yes| C[Generate distinct request and result registries; decode]
 C --> D{Exact Document?}
 D -->|Document rejection| E[Exchange error and CSV exit 2]
 D -->|Registry fault| I
 D -->|Yes| F[TAG; check bytes; SORT; check accepted outcome]
 F --> G{Structural and mathematical input validation; supported declared n?}
 G -->|No| E
 G -->|Yes| H{Any SourceRefs?}
 H -->|No| J[Preflight ID lengths and bounded materialization]
 H -->|Yes| K{Approved actual source evidence and verified mappings?}
 K -->|No or unsupported| E
 K -->|Yes| J
 J -->|Bound exceeded| I
 J -->|Valid| L[Call only accepted mathematical operations]
 L --> M[Map result rows and verified original sources]
 M --> N[Encode; TAG and SORT with explicit normalization context]
 N --> O{Accepted result and restored original input provenance?}
 O -->|No| I
 O -->|Yes| P[Return canonical bytes. Later CLI writes partial; exit 0]
```

For equal-partitions with d present the preflight distinguishes nondivisor (sparse accepted absence, no materialization) and divisor (check derived ID and safe materialization bound before accepted core call). Unpinned n is unsupported before resource use; future pins and test-only pins must be labeled. No local normalization context claims a real run_id.

## Assignment 19B notes

The mermaid diagrams and the Assignment 19A amendment above are ChatGPT's independent charts. They were not edited. The adopted Assignment 19A review bytes are 7,944 bytes, SHA-256 `1f68e9397a0872b94d78cebbe6c79ae2230f15e35afd0834fd53abfa6e5c3442`. The original Assignment 19 prefix remains 5,171 bytes, SHA-256 `f17e019cbb31ed183dc9e4608cb6a959202b0ad4b15964393a1ab4470eb66114`.

The three remaining adapter-boundary findings are closed in this revision as engineering decisions, not as silent chart edits:

- The four-pin pilot admits no nonempty SourceRef. `joinmeet_n12_src` remains a structural SORT specimen. SORT is not X.V1–X.V4 verification.
- Preflight checks malformed input, then unpinned `n`, then operational bounds, then derived IDs, then the accepted core. A divisor checks `n/d - 1` and the derived ID before `equal_partition`. A nondivisor remains sparse EqualAbsence.
- Unpinned `n`, including 333 and 334 under the four production pins, is exit 2. A resource refusal for a supported `n` is exit 1. Test-only pins are labeled.
- The library wrapper returns result or rejection bytes. The local normalization marker is `ffffffffffffffffffffffffffffffff` and is not a runner `run_id`. A later CLI uses the work-directory basename. argv contains five tokens after the executable.
- P01.E1 uses `fault("type-constraint", ...)` and `rejection_package`.

## ChatGPT Assignment 19B acceptance annotation

The preceding independent diagrams, 19A/19B notes and adopted bytes are preserved. The A19A-01–03 findings are closed for the four-pin no-source pilot. The accepted reading for the next implementation gate is:

```mermaid
flowchart TD
 A[Explicit trusted four-pin identity and command] --> B[Check pins and CHECK; generate separate registries]
 B --> C[Decode exact Document; TAG bytes; SORT accepted request]
 C --> D[Complete malformed input and no-source checks]
 D --> E[Check all n values against trusted pin]
 E --> F[Operational preflight followed by derived ID checks]
 F --> G[Call accepted core only after all checks pass]
 G --> H[Map result; encode TAG and SORT using local marker]
 H --> I[Restore original request hash provenance; enforce final byte cap]
 I --> J[Return canonical result bytes]
 D -->|Input refusal| K[Exchange error and CSV; no file I/O]
 E -->|Unsupported| K
 F -->|Resource refusal| L[Internal refusal; no success bytes]
 H -->|Internal encode or registry failure| L
 I -->|Failure| L
```

Every admission pin/CHECK/infrastructure failure is internal refusal, and a malformed request is input refusal. Distinguish these by phase; the chart does not show every fault arrow. Positive nondivisor remains an accepted sparse EqualAbsence, never a resource failure. Later CLI maps the outcomes to exit codes, and the actual coordinator sealed invocation alone is used for STORE. Nothing in this chart authorizes those later stages.

## Assignment 20 notes

The mermaid diagrams, Assignment 19A amendment, Assignment 19B notes, and ChatGPT Assignment 19B acceptance annotation above are independent chart bytes. They were not edited. The adopted Assignment 19B acceptance flowchart is 10,851 bytes, SHA-256 `7436dacaf2a9b315b594e4fe9535974af4d268514ea6fdf550aea34f87f99aaa`. The original Assignment 19 prefix remains 5,171 bytes, SHA-256 `f17e019cbb31ed183dc9e4608cb6a959202b0ad4b15964393a1ab4470eb66114`. The Assignment 19A chart remains 7,944 bytes, SHA-256 `1f68e9397a0872b94d78cebbe6c79ae2230f15e35afd0834fd53abfa6e5c3442`.

On 2026-12-22 the Author approved the PROJECT-01 integration design, including ChatGPT's implementation reading clarifications, and authorized Assignment 20, the library wrapper only. The expanded commented pseudocode records:

- A complete preflight pass over the whole request before any mathematical core call.
- The composition-sum overflow guard as the exception to the general ordering.
- A typed `WrapperOutcome` that distinguishes success, input refusal, and internal failure.
- Deterministic SORT-row to fault location and message mapping.
- Verification of the supplied pin against the approved four-pin inventory.
- A conservative result-size check, with the exact byte cap enforced by accepted encode.

These notes do not authorize a command-line program, packaging, real coordinator binding, PROJECT-02, a commit, or a push.

## Assignment 20A notes

The mermaid diagrams and every earlier independent prefix above were not edited. ChatGPT withheld Assignment 20 wrapper acceptance for W20-01 through W20-04. On 2026-12-22 the Author authorized Assignment 20A, the library wrapper corrections only.

The corrected wrapper validates exact trusted-pin and normalization field types, exposes a read-only four-pin inventory, classifies trusted-context SORT rows and malformed infrastructure shapes as internal failures, and uses the ED-20A-4 conservative size bound. Canonical order remains the accepted SORT. Deterministic traversal of admitted rows is not a substitute for SORT.

These notes are not wrapper acceptance. ChatGPT's independent review of the corrections is still required.
