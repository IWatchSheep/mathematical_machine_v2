# P01.describe — independent consistency review (ChatGPT), Assignment 61

**Disposition: mathematical design consistent; engineering design requires correction before implementation.** This compares my independently written FLOWCHART.md (SHA-256 cde651c5ffa3d16226924f9281f8c3c219f8a04349571df277625eab6d6f65e4) with the submitted pseudocode, actual accepted source, requirements, tests and data. The flowchart was written before reading the new pseudocode and is not rewritten to make it match.

## Mathematical consistency

| Independent flowchart | Claude design | Result |
|---|---|---|
| M1 cuts to successive differences, inverse partial sums | MATHEMATICS, PSEUDOCODE §5, E61.7 | Consistent |
| n=4, cuts [2], lengths [2,2], starts 0 and 2 | EXPECTED_RESULTS §2 | Exact agreement |
| n=4, composition [3,1], cuts [3], starts 0 and 3 | EXPECTED_RESULTS §2 | Exact agreement |
| Equality is a predicate, not a success gate; block_length absent when unequal | E61.8; properties check | Consistent |
| Canonical exact request and result, source-free, fixed provenance | E61.4, E61.7 | Exact independent bytes and fingerprints verified |
| No mathematical calculation by PROJECT-10 | E61.17; constants only | Consistent in principle; comparator must be made unambiguous (D61-03) |

The independent script enumerates all 255 cut sets and positive ordered compositions for n=1..8, proves the round-trip checks by enumeration and checks the two derived witness byte streams. The general inverse relationship follows from the telescoping sum and proper partial sums, not from the test count. No open mathematical question in this limited scope.

## Engineering consistency

| Flowchart boundary | Design and accepted code | Judgment |
|---|---|---|
| Explicit one integrated operation and explicit case | E61.1–E61.5, §1–3, D02/D03 separate scope pins | Sound architecture; D61-01 makes refusal and evidence details explicit |
| Rule/architecture bytes, ordered index and actual request checked throughout | E61.11, §6; prior D49-01/D49A-01 | Preserve actual-byte checks and initial/final ordering; D61-01 |
| Store admission and complete held ledger | E61.9–10, §4/6 | Correct principle; D61-03/D61-04 specify exact limits |
| TAG/SORT and input STORE, then verify/prepare/execute once | §7 and accepted real_count.py | Sound; D61-02 sealed command and point-specific tests |
| Output provenance, exact table rows and exact witness bytes | §5/7, E61.7/8 | Sound; D61-03 |
| Publication/store/inspection/anchor | §6/7; existing sorter STORE calls runner publication | Consistent. Flowchart's logical publication and STORE nodes are not two separate writes; use existing atomic transaction and readback, not new publication call. |
| Actual run identity and failure reporting | §7/9, E61.15/16 | D02 11 stages, 14 requirements, incomplete; D03 1 stage, no requirements, complete for subset. Never manufacture an identity. D61-01/02 clarify evidence. |
| Whole-store validation before any requested recovery | §8, E61.13 | Correct new entry point. Generic recover remains unchanged; no claim it proves ownership. D61-04 clarifies renamed empty store/held pair limitations. |
| Protect accepted other modes and count cases | AM-61-1 through AM-61-3; E61.18; T10/T11 | Reasonable requested amendments. Any additional changed refusal in existing count behavior must be disclosed and separately approved. |

CHECK/GENERATE actually occurs during configuration opening, before ledger admission; the diagram groups those logical operations with routing. The accepted precise sequencing in REQUIREMENTS §3 governs; do not move checks/transactions just to match diagram grouping.

## Findings

The full requirements and evidence for D61-01 through D61-04 are in INDEPENDENT_REVIEW_61.md. These are gaps in the *proposal*, not evidence that the not-yet-written code has failed. The existing count path remains accepted. The 75 modeled checks cannot prove the new generalized dispatcher, immutable binding, row-key choice or recovery.

## Recommendation

Correct the proposal in Assignment 61A, preserve these independent documents verbatim as review history, and return the revised design for independent review. No implementation, real launch, rebuild, commit, push, tag or backup change is authorized. Recommend AM-61-1–3 in principle, four subsequent native launches (both cases in both scopes, same case store 2 then 4 entries), and retention of the report word not-integrated with explicitly run-local meaning. The Author must decide.
