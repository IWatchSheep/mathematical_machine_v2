# Assignment 37 independent consistency review

## Decision
Direction and first n=6 witness sound. Withhold design approval pending Assignment 37A. No implementation authorization. Recommend ED-37-4 and ED-37-5 together, subject to Author approval and the evidence/mode safeguards below. Preserve schemas, sorter writer enum, artifact and mathematical core.

## Independently confirmed
Archive 4182 entries, 9059779 bytes, SHA-256 1b48ee8f65cf7f1f332fa28058db6a1bed78887ee2f504790d26fca1d1b214fe. All 4181 manifest rows match, unique membership and CRC confirmed. 633 protected checkpoint paths byte-identical to A36. Accepted manifest and selected prior runner/Sandbox evidence unchanged. All 11 pinned design JSON identities match. R01 T01 exact, R02 request same as T01, CountRequest/CountResult match approved witnesses. Independent math: five cut positions each selected or not gives 32 partitions; positive divisors 1,2,3,6 gives 4 equal partitions. Existing report encoder reproduces exact R02 and R03 stand-in sorted reports. Existing fixture writer TAG/SORT produces exact CountRequest. Disposable input STORE and recover with p01.n6 succeeds; recovery using coordinator container returns TrustRefusal. No executable launch or coordinator binding. Independent CPython 3.13.5 witness and listing results in INDEPENDENT_CHECK.txt. Full regression not repeated here on unchanged 633 source paths; host Windows 398/386/12 skips and WSL 398/395/3 skips, zero failures reported. Historical non-passes remain. Archived physical installation/backups not directly verified here.

## ED-37-4 and ED-37-5
Recommend approval in principle: locally supplied source-free request pinned in trusted config, not a coordinator fixture and not a simulated result. Keep MachineRequest.fixtures and Contribution empty; literal INFRA-03 fixture writer solely for approved input authorization. G.1.4 permits locally produced rows without SourceRefs; no invented edge or source reference. SourceRef absence is not source authentication. Check independent request hash, bytes, ledger fixture_sha256; ED-6 captures input identity, scope, real mode and actual invocation. CountResult retains producer/input provenance. No new enum/schema. Explicit Author decision still required.

## Blocking findings

### D37-01 — fail-closed trusted admission and scope
Registry_for actually indexes the generated mapping and raises KeyError for an absent bundle (probe), not a RegistryFault. Use exact Document, exact dict, required keys, valid registry shape, exact CheckReport and passed flag, as accepted generated_registry does. CallerFault is an exception; correct pseudocode and failure mapping. Construct/own real Runner with genuine generated CountResult registry and independently held roots; prepare checking schema id/version does not prove correct bundle. No caller-substituted runner/call/config or digest supplied by same untrusted input. Specify exact trusted record shape and real availability key resolution, resolve/conflicting legacy fallback keys, reject foreign integrated commands before write/launch. Preserve frozen fixture and unbound paths. MachineRequest has no N or container field; N and SourceRefs checks belong to pinned CountRequest config (broken pin = ConfigurationRefusal). Limit bound requests to explicit approved plan scope; recommend exact R02/R03 canonical request identities initially. Address foreign fixture_id, duplicate logical P01 positions via distinct fixture_id (original duplicate key permits these), fixture rows, other commands and alternate scopes. Do not infer broader binding. Distinguish invalid input from trusted faults; choose precise outcome and tests.

### D37-02 — roots, mode separation and final integrity
ED-37-6 needs explicit trusted root layout. Runner._verify needs artifact AND manifest strictly inside approved root, prepare approved_root exactly a Runner root. A36 demonstrated dist/ as approved work root; fresh child run directory outside version. Use separate exclusive real section root and separate anchor, distinct fixture roots/anchors. Explicit same_identity and strict inside_root checks, equal/nested/alias refusals for protected and exclusive roots (both directions where relevant), accepted lexical/physical path policy, ordinary files, link/reparse/hard-link guards and composed path lengths. Work root dist containing installed version is intentional; disallow generated work paths inside reserved version, section or anchor. Identify mode purpose before ledger reads; an anchored fixture ledger is not a real ledger because config says real. Verify admitted ledger ruleset/bundle/writer identities; no cross-mode reuse. Check exact 25 files plus manifest and directory membership including all ancestor directories (A36 first verifier error). Recheck before successful report, including refused/failed bound runs; changed installed bytes or uncertain trust after admission prevent completed report (TrustRefusal); distinguish initial configuration fault. Never repair.

### D37-03 — STORE/LOAD identity and trust transaction
Use actual p01.n6 container/view with index and four pin args in inspect_store_outcome. Carry forward accepted anchor admission: persisted vs independently held conflicts, missing non-genesis anchor, stale lock/temps. Input expected independently: bundle CountRequest, ruleset_id/digest, 143 bytes and exact sha, writer fixture, component P01/count, fixture_sha256 equal request digest, stage P01.count, new in- instance ID allocated by STORE, run_id absent, no contributor sibling. Verify read-back and advance held state only after trust transaction; pin actual loaded input before execute. Output STORE builds invocation WriterContext without to_stage (ledger stage absent); verify absence, not that stage equals P01.count; current inspector purposely does not compare stage for invocation. Bind stage via ED-6, output instance_id and run_id both sealed ID. Exact expected size/sha, writer, ruleset, component, command and ID; no unexpected fixture hash or contributor sibling. Verify exactly one append and previous prefix, exact record and LOAD under candidate head, persist anchor with independent prior identity. Reverify prior state after refused STORE. Accepted inspect_store_outcome treats non-StoreOutcome, exception or uncertain append as TrustRefusal; ordinary refusal only with intact prior state. Specify typed return branches (cannot treat every nonaccepted input result as routing-error). Preserve final checks; probe wrong writer/hash/metadata, stale anchors and orphan/leftover path cases. No fabricated records.

### D37-04 — full native output and failure evidence
CountResult SORT digest independently reproduced e93f6d71e02ceaefa5861d72f40ee2cc7b643fa0b37a36e780d1b78ba1c313ac, different from full native witness 36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590. SORT normalizes payload, drops envelope provenance. Accepted store_output compares normalized payload and publishes original full bytes using actual Runner result/expected invocation. Require exact full canonical witness bytes, output fingerprint, exact producer, input.json digest and no SourceRefs; not Document object identity. Do not publish SORT bytes. Validate prepare/result actual fields and sealed call/input/output identities, publication evidence. ED-6 real attempt evidence binds mode, scope, stage, artifact and call digests, request digest, input instance/entry, real sealed run_id, actual statuses, publication checks, output instance/entry/head. Clarify nonempty second verify_artifact after input STORE before prepare/execute: stop, distinguish initial broken config from changed trusted artifact; no further launch. Prepare refusal consumes allocation ID only in diagnostics; not-run stage has no ID. Sealed execution non-ok or refused publication = failed with actual run_id, execution, publication, reason. Input may already be committed, retain it and the anchored state, do not promise no writes or rollback. Clarify failure matrix, post-check every bound exit, no completed report on changed identity. Local marker, report SORT sentinel and design stand-in never fabricated allocations. No Runner API additions.

### D37-05 — Report vs ledger and recovery
Pseudocode restart refers to report sections and REQUIREMENTS §8 applies trust transaction to MachineReport. Accepted encode_report returns canonical sorted report and run_machine returns it with ED-6; not stored through Runner.publish. No dummy report STORE or third ledger entry. Two p01.n6 component commits only on genesis success, T01 none. Accepted recover takes one container and needed list; appropriate p01.n6 succeeds; coordinator container refuses (probe). Specify appropriate container, trusted head, needed record validation and mode; no mix of fixture/coordinator/report records in real component ledger. Keep public API unchanged for this pilot; future multi-container recovery separate gate. Define exact report failure precedence; include plan scope/request digest/mode/availability + evidence so R03 complete cannot imply full-machine complete. R02/R03 success bytes validated; no need to change. Define deterministic negative report expectations or dynamic identity substitution rules with fixed state fields. Correct contradictory run_id text: completed after publication/trust, failed executed stage requires actual ID even when publication fails; no ID for no-launch stage.

All five findings require design closure. Preserve independent flowchart and consistency bytes at start, append revision notes. Do not patch production, accepted infrastructure, native executable or core to satisfy a test.

## Assignment 37A revision notes

The independent consistency bytes above are unchanged. SHA-256 of the adopted Assignment 37 consistency bytes is `bae5266c735123bae27d5e4f77c20ef206bbb8c4d9c3e32d88269b1791e53766`. The Assignment 37 originals are preserved in `previous/assignment-37/`.

On 2026-12-24 the Author authorized Assignment 37A. This revision proposes closures for D37-01 through D37-05. The design remains unapproved. ED-37-4 and ED-37-5 remain recommended together and still require Author approval. ED-37-8 limits bound requests to the exact R02 and R03 canonical identities and also requires Author approval.

| Finding | Proposed closure |
|---|---|
| D37-01 | Fail-closed trusted admission: exact types, owned Runner, mode-qualified availability, exact R02/R03 scope, distinct input-versus-configuration faults |
| D37-02 | Explicit `dist/` work root, exclusive real section root and anchor, complete version-root membership, mode-before-ledger, post-admission identity TrustRefusal |
| D37-03 | `p01.n6` container view, independent input and output expected identities, typed STORE branches, invocation stage absent |
| D37-04 | Exact 417-byte native witness, second artifact verify, retained input after later failure, ED-6 real attempt evidence |
| D37-05 | Report encoded and not STOREd, `p01.n6` recover, failure precedence, run_id rules, R03 scope in ED-6 |

Production coordinator bytes, accepted infrastructure, the native executable, and the mathematical core are not patched. These notes do not authorize implementation, a commit, or a push.


## Assignment 37B revision notes

Every earlier byte of this file is unchanged. The Assignment 37A file is 11,263 bytes, SHA-256 `3720c0270ea6a0a8a6550d29fc2a9ff92179065e7ec06e5eb8c6bb2a996177e2`, and is preserved in `previous/assignment-37a/`.

ChatGPT withheld approval of Assignment 37A pending D37A-01 through D37A-04. The Author authorized Assignment 37B, design corrections only. The received review is `review/received/PROJECT10_CHATGPT_ASSIGNMENT37A_DESIGN_REVIEW/`, unchanged. The design remains unapproved.

| Finding | Reproduced | Proposed closure |
|---|---|---|
| D37A-01 | Yes. A raw `Container` raises `AttributeError` in the inspector and in `recover` | ED-37B-1. A byte-bearing view, built once from pinned bytes and a ready `Container`, is used for inspection and recovery |
| D37A-02 | Yes. `contributors` `None` refuses a valid input | ED-37B-4. The key is omitted. An exact-entry rule, a prior-prefix comparison, and an anchor check run before the inspector. Prior entries are admitted under the same rule |
| D37A-03 | Yes. Both frozen lookup results were reproduced | ED-37B-2 and ED-37B-3. One availability decision before the bound or unbound choice, and a closed configuration with no caller runner, call, or digest |
| D37A-04 | By reading the accepted encoder and runner | ED-37B-5, ED-37B-6, and ED-37B-7. Eleven negative cases with fixed fields and 38 pinned reports, evidence by phase, attempt separate from observed launch, and one final integrity check |

Points found while making these corrections:

- Three kinds of faulty entry are accepted by the inspector alone, and it advances the anchor: a malformed input instance id (three forms tried), a recorded contributor sibling, and an output entry that carries a stage. They are the reason the coordinator checks must run first.
- Accepted admission refuses a section root that does not exist. The section root and the anchor's parent must exist beforehand.
- On Windows the runner can return `start-failed` after a process was created and resumed, if waiting for it fails. The record is therefore `not-proven`, not `no`.
- A repeated run in the same section root is admitted: four entries, with new instance and run ids.

ED-37-4, ED-37-5, ED-37-8, and ED-37B-1 through ED-37B-7 require the Author's approval. Production coordinator bytes, accepted infrastructure, the native executable, and the mathematical core are not changed. These notes do not authorize implementation, a commit, or a push.

## Assignment 37C revision notes

Every earlier byte of this file is unchanged. The Assignment 37B file is 13,748 bytes, SHA-256 `1c0def079f960d571f8a2875cc0d669001ef7dad214bcb29f19d43dc45cfbb51`, and is preserved in `previous/assignment-37b/`.

ChatGPT reviewed Assignment 37B, found the mathematical design and engineering direction sound, and required D37B-01 through D37B-03. The received text is `review/received/PROJECT10_CHATGPT_ASSIGNMENT37B_DESIGN_REVIEW/REVIEW_AND_ASSIGNMENT_37C.md`. The design remains unapproved.

| Finding | Confirmed in the 37B text | Proposed closure |
|---|---|---|
| D37B-01 | Yes. `admit_real_request` unpacked the result of `admit_request` before checking it, `run_real_machine` called plan binding before checking admission, and the availability lookup indexed a key that may be absent | ED-37C-1. Type check first, immediate return, and a lookup that answers `unbound` for an absent key |
| D37B-02 | Yes. `None` from `read_anchor` was not handled, the anchor was read before its evidence was admitted, and the final check needed a pair that might not exist | ED-37C-2. Fixed admission order, `malformed anchor` for `None`, an explicit not-established state, and a read-only final path for it |
| D37B-03 | Yes. Every attempt field started as `None`, status and publication were recorded after the transaction, and an exception from `execute` left the launch unset in the pseudocode | ED-37C-3. Initial values, capture from the original `StoreOutcome`, `not-proven` set before the call, and separate claim and verified fields |

Points found while making these corrections:

- Accepted `load_trusted_snapshot` reads a `None` sequence with no head as a new, empty store. A final check that passed a missing pair to it could report an empty root as intact. The design therefore never calls it without a pair.
- `StoreOutcome` has no instance id. The verified instance id can come only from the ledger row.
- Accepted `TrustRefusal` evidence already uses the keys `held`, `seq`, `head`, and `path`. The added evidence is under one new key so that it cannot overwrite them.
- Only `CallerFault` was caught from `prepare` and `execute` in Assignment 37B. Any other exception would have left the coordinator without a typed result. Both now catch every ordinary exception.
- `None` as a STORE status could mean either that STORE was not called or that it raised. Two STORE-called fields separate the two.

No mathematical requirement, pinned byte, negative report, or fixed report field changed. ED-37-4, ED-37-5, ED-37-8, ED-37B-1 through ED-37B-7, and ED-37C-1 through ED-37C-3 require the Author's approval. These notes do not authorize implementation, a commit, or a push.
