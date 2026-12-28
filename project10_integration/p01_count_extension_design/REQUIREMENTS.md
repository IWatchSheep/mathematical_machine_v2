# P01.count extension: requirements

**Status: approved by the Author on 2026-12-28, with binding clarifications BC-48A-1 and BC-48A-2, and frozen before implementation. Written by Claude. The implementation is a separate stage.** It specifies native `P01.count` through the PROJECT-10 coordinator for `n = 1`, `n = 4`, and `n = 12`, beside the accepted `n = 6`. It authorizes no launch, rebuild, commit, or push. PROJECT-10 is not complete. A passing test is not a proof.

The governing text is the original README, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`, quoted in [`GOVERNING_PASSAGES.md`](GOVERNING_PASSAGES.md). The accepted design for `n = 6` is [`../p01_binding_design/`](../p01_binding_design/). It stays frozen. Every rule in it that this package does not change still applies.

| Document | Content |
|---|---|
| [`MATHEMATICS.md`](MATHEMATICS.md) | Domain, counts, prime and composite cases, limits |
| [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md) | Exact expected bytes and refusals |
| [`PSEUDOCODE.md`](PSEUDOCODE.md) | Commented coordinator changes |
| [`TEST_PLAN.md`](TEST_PLAN.md) | Proposed positive and negative tests |
| [`DECISIONS.md`](DECISIONS.md) | Each engineering decision, and the questions for the Author |
| [`TRACEABILITY.md`](TRACEABILITY.md) | Source passage to procedure to test |
| [`SUBSTITUTIONS.md`](SUBSTITUTIONS.md) | Every place where a case value replaces an `n = 6` constant |
| [`REVISIONS.md`](REVISIONS.md) | Every change made by Assignment 48A |
| [`FLOWCHART.md`](FLOWCHART.md) | ChatGPT's independent flowchart, unchanged |
| [`CONSISTENCY.md`](CONSISTENCY.md) | ChatGPT's independent comparison of the Assignment 48 text, unchanged |

`FLOWCHART.md` and `CONSISTENCY.md` are ChatGPT's work. They describe the Assignment 48 text. Its comparison of the corrected design is [`CONSISTENCY_48A_ADDENDUM.md`](CONSISTENCY_48A_ADDENDUM.md), and its review is [`INDEPENDENT_REVIEW_48A.md`](INDEPENDENT_REVIEW_48A.md). The approval is recorded in [`APPROVAL.md`](APPROVAL.md). Where a shorter text here differs from the addendum, the addendum governs.

## 1. What the accepted executable supports

This was read from the accepted source, manifest, and design. The executable was not started.

**It supports exactly n = 1, 4, 6, and 12.** It carries four approved pairs of rule and architecture documents. For a count, it reads `n` from the request and uses the pair declared for that `n`. For any other `n`, no pair matches, and it refuses the request with exit 2.

| Question | Answer |
|---|---|
| Does it already support other inputs? | Yes: 1, 4, and 12 |
| Do those three need a rebuild? | No. The executable, manifest, and installed files stay byte-identical |
| Does it support a prime? | No. 1 is neither prime nor composite, and 4, 6, and 12 are composite |
| What would another `n` need? | A new pair of documents, a changed inventory in `wrapper.py` and `cli.py`, a new package version, a rebuild, and a new qualification |
| Has it counted these before? | `n = 1` returned the expected bytes in the Assignment 28 and 30 records, outside the coordinator. No native record of a count for 4 or 12 was found |

## 2. Mathematical requirements and engineering restrictions

| Limit | Kind | Source |
|---|---|---|
| `n` is an integer, `n ≥ 1` | Mathematical | 05 Definition 1.1; G.1 `POS` |
| No upper limit on `n` | Mathematical | The same |
| At most 100 digits in an integer, so `n ≤ 333` for a count | Engineering | Exchange format; `2^332` has 100 digits and `2^333` has 101 |
| One rule container for each `n` | Engineering | The sorter admits a concrete `unit(6)`, not a symbolic `unit(n)` |
| `n` in {1, 4, 6, 12} | Engineering | The approved four-pin inventory in the executable |
| `n = 6` only | Engineering | The accepted coordinator binding. This design changes only this row |
| Exhaustive tests for `n ≤ 8` | Test scope | P01.V8. It is not an input limit |

## 3. Requirements

| Id | Requirement |
|---|---|
| E48.1 | A bound run admits exactly one of the four approved count cases: `n` = 1, 4, 6, or 12 |
| E48.2 | Every fingerprint of a case is a constant of the coordinator. None is taken from the caller, the request, the executable, or a result |
| E48.3 | One case is selected once, before any write. Every later step uses that case only |
| E48.4 | A request, container, ledger entry, or result of another case is refused. Nothing is substituted |
| E48.5 | The executable, manifest, and installed identity checks are unchanged |
| E48.6 | A result is accepted only when its count row and its complete bytes equal the independently derived result |
| E48.7 | Each case has its own section root and anchor. A store with another case's entries is refused |
| E48.8 | The coordinator performs no mathematics and does not import the PROJECT-01 core |
| E48.9 | An `n = 6` configuration gives the same results, reasons, reports, and evidence as before, except for approved amendment ED-48A-2 |
| E48.10 | Fixture mode, unbound real mode, and the public `run_machine` and `recover` signatures are unchanged |
| E48.11 | One bound run plans one `P01.count` and makes at most one launch |
| E48.12 | The full plan stays `incomplete`. A subset `complete` is only about the subset |
| E48.13 | Failure handling is unchanged: no repair, rollback, overwrite, or invented identity |
| E48.15 | A new case uses only a section root and an anchor whose path names that case. This holds for an empty store, and when `reserved_roots` is empty |
| E48.16 | Recovery of a new case checks the whole ledger against the case, also when no section is requested. Accepted `recover` is unchanged |
| E48.17 | A case record is used only if it equals an approved record in every field. A general procedure requires the case and has no default |
| E48.18 | Every accepted refusal kind, reason, order, evidence field, and final check stays as it is |
| E48.19 | BC-48A-1. The case selected at the start is bound to the run. Every later stage proves that the current case, request, and view are still those, and the report names only that case |
| E48.20 | BC-48A-2. Every common pin is read through the accepted constant and check. Every accepted expression, order, and evidence field stays |
| E48.14 | A case is accepted only after its own native verification. Success for one case is not evidence for another |

## 4. How the fingerprints are established

| Fingerprint | Established by |
|---|---|
| Rules and architecture | The published inventory of [`../../project01_ordered_units/integration_design/CONTAINER.md`](../../project01_ordered_units/integration_design/CONTAINER.md), and the approved files, which were hashed again |
| Request | Canonical bytes built from `n` and the accepted request form |
| Result | Canonical bytes built from the counts in `MATHEMATICS.md` and the request fingerprint |
| Executable, manifest, folder | The accepted pins, unchanged |

The construction imported no project module. It reproduced both accepted `n = 6` fingerprints. The accepted Python wrapper was then run on the four requests as a separate comparison, and all four results matched byte for byte. That comparison did not define the expected values.

## 5. Store ownership: guarantee and duty

| Situation | Who prevents it |
|---|---|
| A new case with a store or anchor whose path does not name that case, empty or not | The coordinator: `unsafe path` |
| A new case with an anchor from another folder, or of the same case in another base folder | The coordinator: `unsafe path` |
| A new store inside another case's folder, or inside a store that already has entries | The coordinator: `unsafe path` |
| Links, substituted drives, and overlapping section root, anchor, and work root | The coordinator, by the accepted rules |
| Entries of another case in the ledger | The coordinator: `cross-mode or foreign ledger` |
| A copied anchor that does not match the ledger | The coordinator: `TrustRefusal` |
| `n = 6` in a folder of a new case | The coordinator: `unsafe path`. Amendment ED-48A-2, approved |
| A new store inside an `n = 6` store that is still empty | The operator, who lists every `n = 6` store in `reserved_roots` |
| Choice and record of the base folder | The operator. The Author's authorization of a run names the base, the section root, and the anchor |
| Renaming a folder, or deleting a ledger together with its anchor | The operator. The files alone cannot show it. After the first run, the operator supplies the held pair, and then a lost store is refused |
| Two coordinators at the same time | The operator. Concurrent use is not verified |

The accepted `n = 6` stores stay where they are and keep their names.

## 6. What does not change

The accepted core, wrapper, command line, packaging, executable, and manifest. The exchange, runner, and sorter. The frozen designs. The coordinator container, planned inventory, two approved `MachineRequest` documents, and report format. The availability rules. I-20 and §F.8 stay later gates.

## 7. Unsupported operations

Through the coordinator in real mode, these stay unsupported: a count for any other `n`; `describe`, `equal-partitions`, `refine`, and `join-meet`; several counts in one run; a request with sources; and every PROJECT-02 to PROJECT-09 stage. None is reported as completed.
