# P01.count extension: revisions by Assignment 48A

**Status: approved by the Author on 2026-12-28, with binding clarifications BC-48A-1 and BC-48A-2, and frozen before implementation. Written by Claude.** The Assignment 48 text is kept unchanged in the Assignment 48 review archive, SHA-256 `dc9061643afdcf9cc3e4f41cb8983d1c48996d293bcf1e8063a4849a828aaf76`, and in `review/original_48_design/`.

## 1. ChatGPT's findings

| Finding | Assignment 48 said | Now |
|---|---|---|
| D48-01, store ownership | The operator lists the other stores | The path names the owner, and the coordinator enforces it. Guarantees and duties are listed apart in `REQUIREMENTS.md` section 5 |
| D48-02, recovery | Another case's view is always refused. **That was wrong** | Accepted `recover` is unchanged. New `recover_count` checks the whole ledger against the case first |
| D48-03, case propagation | An optional case with `n = 6` as default. **The stated reason was too strong** | A required case, compared with the approved record in every field. No default |
| D48-04, refusals and evidence | Shortened pseudocode that merged two kinds of routing failure | Every branch and evidence field written out, and `SUBSTITUTIONS.md` |
| D48-05, path lengths | Confirmed by ChatGPT | Unchanged. One test added, T14.10 |
| D48-06, two corrected refusals | Confirmed by ChatGPT | Unchanged |

## 2. Errors that Claude found in the Assignment 48 text

| Error | Correction |
|---|---|
| The `n = 6` record was to be built once from the accepted constants. An accepted test changes `RESULT_SHA256` during a run and expects a refusal. That test would have failed | The record is built when it is asked for. ED-48-2 |
| `output_problem` was to take a fourth argument. An accepted test replaces it by a procedure with three | The case arrives in the third argument. ED-48A-5 |
| Looking up a case by `ruleset_id` would confuse cases when an accepted test changes that constant | Each case has a fixed `name` |

## 3. Changes by file

| File | Change |
|---|---|
| `FLOWCHART.md`, `CONSISTENCY.md` | Added. ChatGPT's supplied bytes, unchanged |
| `PSEUDOCODE.md` | Rewritten |
| `SUBSTITUTIONS.md`, `REVISIONS.md` | Added |
| `REQUIREMENTS.md` | E48.15 to E48.18 and section 5 added; the document list; later sections renumbered |
| `DECISIONS.md` | ED-48-2, 5, 8, 9, 10, and 12 revised; ED-48A-1 to ED-48A-6 added; one question added |
| `EXPECTED_RESULTS.md` | Ownership refusals and a recovery table added; one wrong recovery statement replaced. No count, request, or result changed |
| `TEST_PLAN.md` | T11 to T14 added; T6.1, T6.5, and T6.6 revised |
| `TRACEABILITY.md` | New requirements and files |
| `MATHEMATICS.md`, `GOVERNING_PASSAGES.md`, `data/` | Byte-identical |

## 4. Clarifications added by the approval, 2026-12-28

| Clarification | Change |
|---|---|
| BC-48A-1 | `RunBinding` and its checks in `PSEUDOCODE.md` sections 5 to 9; explicit case checks in five procedures; E48.19; a table in `EXPECTED_RESULTS.md`; T13.8 to T13.12 |
| BC-48A-2 | The accepted loop over the bundle pins; `PSEUDOCODE.md` section 12; E48.20; T14.11 |
| ED-48A-2 approved | The wording "if approved" removed |

## 5. Remaining uncertainty

- A new store inside an `n = 6` store that is still empty is not detected without `reserved_roots`.
- If a ledger and its anchor are both deleted, the store looks new. This is an accepted limit. A supplied held pair reveals it.
- Concurrent use is not verified.
- The proposed procedures do not exist. The probes observed the accepted code and small models of the rules only.
