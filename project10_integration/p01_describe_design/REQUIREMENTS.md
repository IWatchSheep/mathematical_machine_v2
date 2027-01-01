# P01.describe integration: requirements

**Status: Assignment 61A, corrected design, awaiting ChatGPT's independent review and the Author's design approval. Written by Claude, 2026-12-28. Not implemented.** It specifies native `P01.describe` through the PROJECT-10 coordinator for two approved `n = 4` witnesses. It authorizes no code, launch, rebuild, commit, or push. PROJECT-10 is not complete. A passing test is not a proof.

The governing text is the original README, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`, quoted in [`GOVERNING_PASSAGES.md`](GOVERNING_PASSAGES.md). The accepted designs [`../p01_binding_design/`](../p01_binding_design/) and [`../p01_count_extension_design/`](../p01_count_extension_design/), and the corrections in [`../P01_COUNT_EXTENSION_49A.md`](../P01_COUNT_EXTENSION_49A.md), stay as they are. Every rule in them that this package does not change also applies to `describe`.

| Document | Content |
|---|---|
| [`MATHEMATICS.md`](MATHEMATICS.md) | Cuts, compositions, equality, and the two results, derived from the README |
| [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md) | Exact bytes, machine requests, reports, and refusals |
| [`PSEUDOCODE.md`](PSEUDOCODE.md) | Commented coordinator changes |
| [`TEST_PLAN.md`](TEST_PLAN.md) | Offline tests, and the later native verification |
| [`DECISIONS.md`](DECISIONS.md) | Engineering decisions, amendments, and questions |
| [`TRACEABILITY.md`](TRACEABILITY.md) | Passage to procedure to test, changed files, and unchanged rules |
| [`REVISIONS.md`](REVISIONS.md) | What Assignment 61A corrected, and the Author's decisions |
| [`FLOWCHART.md`](FLOWCHART.md), [`CONSISTENCY.md`](CONSISTENCY.md) | ChatGPT's independent work on the design of **Assignment 61**, copied word for word. It does not approve this corrected version |

`MATHEMATICS.md`, `GOVERNING_PASSAGES.md`, and the data files are unchanged since Assignment 61. The Author accepted the mathematical results on 2026-12-28.

## 1. The two cases

| Case | Request | Mathematical answer |
|---|---|---|
| `describe_n4_cut2` | A chain: `n = 4`, cuts `{2}` | Composition (2, 2), equal, block length 2 |
| `describe_comp_31` | A composition: (3, 1) | `n = 4`, cuts `{3}`, unequal, no block length |

Both use the accepted container `p01.n4` and the accepted executable, version 1.0.0, unchanged. **Unequal is a correct and complete answer.** Its run is `completed`, and its result is published.

## 2. Requirements

| Id | Requirement |
|---|---|
| E61.1 | A describe run admits exactly one of the two approved cases |
| E61.2 | The operation is selected explicitly, twice: by the one integrated key of the availability table, and by the closed configuration. Both must agree |
| E61.3 | The case is selected explicitly by name. The container cannot select it, because `p01.n4` also serves the accepted count for `n = 4` |
| E61.4 | Every fingerprint of a case is a constant of the coordinator. None is taken from the caller, the request, the executable, or a result |
| E61.5 | Two new `MachineRequest` identities are used. The accepted identities R02 and R03 stay count requests. Neither kind is admitted by the other operation |
| E61.6 | The frozen planned inventory, coordinator container, and report format are unchanged. `P01.describe` is already in the inventory under `later_commands` |
| E61.7 | A result is accepted only if its chain, blocks, properties, provenance, and complete bytes equal the independently derived result |
| E61.8 | An unequal partition is reported as completed. `block_length` is present exactly when `is_equal` is true |
| E61.9 | Each case has its own store, and its path names the owner, also while it is empty. No count run may use a describe store, and no describe run may use a count store |
| E61.10 | Every ledger entry must belong to the bound operation and case. Its exact field names follow from its role, input or output, and not from a list of bundle names fixed when the program is loaded. A foreign entry, exchanged request, wrong anchor, or wrong recovery identity is refused |
| E61.11 | One operation and one case are bound for the whole run. Every stage checks the actual request bytes, rule bytes, architecture bytes, and index, as in Assignments 48A and 49A |
| E61.12 | The command sealed by the runner must be the constant command of the bound case, before a process is requested. In a describe run, the call record and its digest are compared with those of the opening at every binding check |
| E61.13 | Recovery of a used describe store proves the case of the whole ledger, also when no section is requested. An empty store has no ledger to prove, and nothing is recovered from it |
| E61.14 | One run plans one `P01.describe` and makes at most one launch. There is no retry |
| E61.15 | A full plan is `incomplete`. A subset `complete` speaks about that subset only |
| E61.16 | The approved bound case gives the words of a refusal. Without one, the fixed word `count case not approved` is used, and no text of the object is read. Failure handling is unchanged: no repair, rollback, overwrite, or invented identity. The first reason and all its evidence stay |
| E61.17 | The coordinator does no mathematics and does not import the PROJECT-01 core |
| E61.18 | The four accepted count cases, fixture mode, unbound real mode, and the public signatures keep their results, reasons, reports, and evidence, except for the amendments in section 4 |
| E61.19 | All 609 registered tests stay, unedited, and pass |
| E61.20 | Each case is accepted only after its own native verification. Success for one is not evidence for the other |

## 3. Path of one run

1. The availability table gives the operation. An unknown or double integration is refused.
2. The closed configuration gives the case. Pins of the executable, manifest, request, rules, and architecture are checked. CHECK and GENERATE run on the approved rule bytes.
3. The exact `MachineRequest` bytes are admitted, and the plan is bound.
4. The held anchor and the whole ledger are admitted for the case.
5. TAG and SORT must return the approved request bytes. The input section is stored.
6. The runner verifies the program, prepares, and executes once.
7. The output is checked in this order: readable, sealed digest, decode, provenance, chain, blocks, properties, exact bytes.
8. The runner's publication stores the output section. Ledger, read-back, and anchor are verified.
9. The final integrity check runs, and the report is encoded.

## 4. Amendments of accepted behavior

Three small changes affect an accepted answer. **The Author approved all three on 2026-12-28.** They are not implemented. No further change of an accepted count answer is proposed.

| Id | Today | Proposed | Why |
|---|---|---|---|
| AM-61-1 | `P01.describe` alone as `integrated` is refused with `foreign integrated command` | It selects a describe run. Both operations together stay refused with that reason | It is the integration itself. No accepted test asks for the first answer |
| AM-61-2 | An `n = 6` count may use any store folder except those of the other count cases | It also refuses the two describe folders | Observed: today it takes an empty store in such a folder |
| AM-61-3 | A count store for `n` = 1, 4, or 12 may lie below any folder that is not a count folder | The two describe folders are also excluded | The same rule in the other direction |

## 5. What the operator must still do

As in the count design: name the base folder, section root, and anchor in the authorization of a run; list other stores in `reserved_roots`; supply the held pair after the first run; and never run two coordinators at the same time. 

Three limits remain, and no test claims more:

- **An empty store that was renamed** has no trace of its former owner. The same holds when a ledger and its anchor were deleted together.
- **The base folder is the operator's choice.** The rules check the folder of the case, `section`, and the anchor below it. Another ordinary base is not an error.
- **An `n = 6` count may use an unmarked name,** also below a folder that holds another store. This accepted limit is unchanged. The operator prevents it with `reserved_roots`.

## 6. Unsupported

Any other describe request, including other cuts or compositions of 4; several chains in one request; a request with sources; `equal-partitions`, `refine`, and `join-meet`; a count and a describe in one run; every PROJECT-02 to PROJECT-09 stage. None is reported as completed. Edge I-20 and §F.8 stay later gates.
