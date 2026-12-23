# PROJECT-01 CLI — independent flowchart (Assignment 21)
Review proposal, not an approved executable design. Derived from original README E-B, E-C, E-D, G.4.3, G.5.1 and accepted V2 contracts. The accepted wrapper remains a single mathematical adapter. Nodes marked D21-x require reconciliation before implementation.

## Process entry, path and bounded read
```mermaid
flowchart TD
 A[Process receives argv and OS cwd] --> B{Exactly five tokens after executable and exact flag order?}
 B -- No --> X[Exit 1; no write]
 B -- Yes --> C{Valid runner basename; not local marker?}
 C -- No --> X
 C -- Yes --> D[Validate untouched absolute argv spellings and exact basenames]
 D --> E[Bind cwd and both parents; verify ordinary directory and no links D21-01]
 E --> F{Safe ordinary input; partial final CSV all absent?}
 F -- No --> X
 F -- Yes --> G{Known command?}
 G -- No --> H[Call wrapper once for unknown command; no pin needed]
 H --> W[Outcome writer]
 G -- Yes --> I[Bounded binary read from ordinary input D21-01]
 I --> J{Read succeeded?}
 J -- No --> Z[Best-effort internal error if safe; exit 1]
 J -- Yes --> K[Load and verify four trusted file pairs]
 K --> L{All pin checks pass?}
 L -- No --> Z
 L -- Yes --> M[Bootstrap registry admission]
 M --> N{Pin selection success?}
 N -- No --> Z
 N -- Yes --> O[One wrap call with original bytes and selected pin]
 O --> W
```

## Bootstrap admission and pin selection
```mermaid
flowchart TD
 A[Verified immutable pin inventory] --> B[CHECK and read_rules p01.n1; GENERATE; registry_for request bundle]
 B --> C{Exact valid trusted API results?}
 C -- No --> X[Internal failure D21-02; no wrap]
 C -- Yes --> D[decode_document bounded original bytes]
 D --> E{Exact result class?}
 E -- RegistryFault or unexpected --> X
 E -- Rejection --> F[Select bootstrap pin; wrapper repeats input admission]
 E -- Document --> G[Validate exact expected Tagged payload]
 G --> H{Usable payload?}
 H -- No --> X
 H -- Yes --> I[Collect distinct integer N from scalar chain rows or composition sums]
 I --> J{Exactly one distinct supported N after omission of too-large sums?}
 J -- Yes --> K[Use approved pin for N]
 J -- No --> F
 F --> L[Return selected trusted pin]
 K --> L
```
The bootstrap is not authority for any other N. No math dispatch in CLI; composition sum is only the pin-selection discriminator. No fallback retry across four pins. Original bytes preserved; wrapper validates all rows and sources.

## Outcome writing (D21-03)
```mermaid
flowchart TD
 A[WrapperOutcome or internal failure] --> B{Exact valid outcome shape?}
 B -- No --> E[Internal error if possible; exit 1]
 B -- Yes --> C{Status}
 C -- success --> D[Safe exclusive create partial with result bytes]
 D --> F{Full write and close succeeded?}
 F -- Yes --> G[Exit 0]
 F -- No --> E
 C -- input-refusal --> H[Safe exclusive create partial with canonical error bytes]
 H --> I{Full write and close succeeded?}
 I -- No --> E
 I -- Yes --> J[Safe exclusive create problems.csv]
 J --> K{Full write and close succeeded?}
 K -- Yes --> L[Exit 2]
 K -- No --> E
 C -- internal-failure --> E
```
On write failure, preserve existing evidence; do not overwrite any existing entry to try to report the failure. Recheck safe bound directory and absent names at the actual write boundary. Failure to construct or write internal report does not change exit 1. No child creates or renames to output.json.

## Separate runner operations (not part of CLI)
```mermaid
flowchart TD
 A[Runner.prepare verifies artifact and creates fresh run input] --> B[Runner.execute launches child]
 B --> C{Process exit and cleanup accepted?}
 C -- No --> X[Record reliability failure; no trusted result]
 C -- Exit 1 or 2 --> D[Judge canonical error evidence; no output.json]
 C -- Exit 0 --> E[Verify sealed input and fresh canonical result schema provenance]
 E --> F{Verified?}
 F -- No --> X
 F -- Yes --> G[Runner.execute promotes partial to run output.json; records OK]
 G --> H[Later authorized Runner.publish to separate permitted destination]
 H --> I[Later coordinator SORT and section store]
```
Runner.publish is not the operation that promotes the partial file within the run directory. The last two steps are future integration, not design approval of their implementation.


## Assignment 21A notes

The chart above is ChatGPT's Assignment 21 independent flowchart. It was adopted and not rewritten. The adopted bytes are 4,288 bytes, SHA-256 `92312363f9c512b1badd5e3ea0fab61f30fb7be4085df3db5ff0032ab1504ab1`.

On 2026-12-23 the Author authorized Assignment 21A. The revised requirements and pseudocode reconcile the D21 nodes as follows:

- D21-01: CLI-local length-limited read up to 1,048,577 bytes; OS cwd spelling for physical identity; `parent_path` and `file_identity`; generated `problems.csv` from the verified parent; dangling and hard-link entries are not absent; rechecks at read and write boundaries.
- D21-02: all four CHECK results are exactly `CheckReport` with `passed is True`; `RegistryFault` and unexpected decode or payload shapes stop before wrap; `Rejection` selects the bootstrap pin for one wrapper refusal.
- D21-03: one guarded writer; `create_exclusive` returns `None` on success; `Runner.execute` promotes the run-directory partial; `Runner.publish` is a later separate destination write.
- D21-04: ED-21-2 remains a fail-closed pilot restriction. All-`ff` is a valid `RUN` and may be allocated by the accepted runner.

These notes are not design approval. ChatGPT's independent review of the corrections is still required.


## Assignment 22 notes

The chart above remains ChatGPT's Assignment 21 independent flowchart, with the Assignment 21A notes appended and not rewritten. The Assignment 21A working flowchart bytes were 5,569 bytes, SHA-256 `66bff03fddd6871aaf684a6a9cef33781d3f4fbfdc8a13acd621782601e9497c`. Those bytes are preserved in [`previous/assignment-21a/FLOWCHART.md`](previous/assignment-21a/FLOWCHART.md).

On 2026-12-23 the Author accepted the amended PROJECT-01 CLI design, including ED-21A-5, and authorized Assignment 22, the command-line adapter implementation. The overflow composition-sum row is an internal-failure exit 1 after one wrap. The internal-failure branch of the outcome writer applies unchanged. Source implementation follows the approved pseudocode, ED-21A-5, and the implementation-reading clarifications recorded in [`DESIGN_ACCEPTANCE.md`](DESIGN_ACCEPTANCE.md). These notes are not implementation acceptance.

## Assignment 22A notes

The chart above remains ChatGPT's Assignment 21 independent flowchart, with the Assignment 21A notes and the Assignment 22 notes appended and not rewritten. The Assignment 22 working flowchart bytes were 6,497 bytes, SHA-256 56e799316cca02aabc8551eb334031dc8e196214e4794c8190450dd1ed5dec7c. Those bytes are preserved in [previous/assignment-22/FLOWCHART.md](previous/assignment-22/FLOWCHART.md).

On 2026-12-23 the Author authorized Assignment 22A. The existing fail-closed branches apply: a POSIX cwd spelling with a literal backslash is refused rather than reinterpreted; incomplete trusted CHECK or decode records stop before wrap; a malformed outcome status exits 1 through the common writer. No new flowchart branch is added. These notes are not implementation acceptance.

## Assignment 22B notes

The chart above remains ChatGPT's Assignment 21 independent flowchart, with the Assignment 21A notes, the Assignment 22 notes, and the Assignment 22A notes appended and not rewritten. The Assignment 22A working flowchart bytes were 7,301 bytes, SHA-256 `30b5b7b49ca121cd4b8f1fa8cc5a7d2a460e17accd5aa6a404f4623b5c2a947d`. Those bytes are preserved in [`previous/assignment-22a/FLOWCHART.md`](previous/assignment-22a/FLOWCHART.md).

On 2026-12-23 the Author authorized Assignment 22B. The existing fail-closed branches apply: a malformed factory Rejection is factory failure and exits 1 without a second factory call; a trusted pin whose declared N does not match the independent four-pin identity is an inventory failure with wrap 0; a malformed internal-failure outcome is refused before writing. No new flowchart branch is added. These notes are not implementation acceptance.
