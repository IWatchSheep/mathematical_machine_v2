# PROJECT-10 real-mode P01.count binding requirements

**Status: Assignment 37C design correction. Not approved. Not implemented.** On 2026-12-27 ChatGPT reviewed Assignment 37B, found the mathematical design and engineering direction sound, and required limited corrections D37B-01 through D37B-03. The Author gave that assignment the same day. The earlier originals are preserved in [`previous/assignment-37/`](previous/assignment-37/), [`previous/assignment-37a/`](previous/assignment-37a/), and [`previous/assignment-37b/`](previous/assignment-37b/). ChatGPT's independent flowchart is [`FLOWCHART.md`](FLOWCHART.md). ChatGPT's consistency review is [`CONSISTENCY.md`](CONSISTENCY.md). Those original review bytes are unchanged at the start of those files, and revision notes are appended. This package does not authorize implementation, a rebuild, accepted-code modification, a backup change, a commit, a push, PROJECT-02, I-20, §F.6 checkpoint A, or §F.8. Frozen coordinator design bytes and production coordinator bytes stay unchanged. A passing test is not a proof. Fixture complete is not real complete.

The governing text is the original Mathematical Machine README, 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. Quoted passages are in [`GOVERNING_PASSAGES.md`](GOVERNING_PASSAGES.md). Where §G and §F differ, §G governs. The accepted PROJECT-10 design remains [`../design/`](../design/). The accepted PROJECT-01 integration design remains [`../../project01_ordered_units/integration_design/`](../../project01_ordered_units/integration_design/). The later-gate note [`../../project01_ordered_units/integration_design/COORDINATOR_EXTENSION.md`](../../project01_ordered_units/integration_design/COORDINATOR_EXTENSION.md) names the production boundaries this package designs. It is not itself an implementation authorization.

Where an Assignment 37, 37A, or 37B sentence and this revision differ, this revision governs.

## 1. Where this design sits

**Governing requirement (V2 development order; §F.2.6; §G.5.10; §G.6).** After the fixture-verified coordinator exists and the accepted PROJECT-01 v1.0.0 artifact is placed, PROJECT-01 is fitted to that architecture without changing its accepted mathematical core. PROJECT-10 schedules, invokes through INFRA-02, stores through INFRA-03, and reports. It performs no mathematics. The coordinator never imports `project01_ordered_units.core`.

**Engineering decision ED-37-1.** The design files live in `project10_integration/p01_binding_design/`. That directory is separate from the frozen coordinator design in `project10_integration/design/` and from production `project10_integration/*.py`. This proposal creates no Python package.

**Engineering decision ED-37-2.** Distinct later gates, each requiring its own Author authorization:

1. ChatGPT independent review of this corrected package.
2. Author design approval, including every engineering decision that this package labels as requiring that approval.
3. Coordinator extension implementation of the approved design.
4. Independent implementation review and Author acceptance of the real-mode binding.
5. Publication of the accepted integrated stage.

This assignment opens none of gates 2 through 5.

## 2. Scope of the first real invocation

**Governing requirement (§G.5.1; PROJECT-01 integration REQUIREMENTS §4 and §8).** The first real coordinator invocation is `P01.count`, request `CountRequest`, result `CountResult`. The approved first witness is n = 6. The expected Count row is `partitions = 32`, `equal_partitions = 4`.

**Engineering decision ED-37-3.** The first real binding admits only:

- component `P01`, command `count`, stage identity `P01.count`;
- container `p01.n6`;
- the independently pinned source-free CountRequest whose canonical bytes are 143 bytes, SHA-256 `a57f3138a8b629f232350520482e23a793c7a1350c7801d9568e9c32160b3216`;
- the installed v1.0.0 artifact and the final immutable manifest digest `d54a4ec3c7194a44894a948c9fc1e88ac00073ba5d9f99c0b4e780d3f405fc14`.

The four-N executable domain `{1, 4, 6, 12}` is not expanded. A later pin, another count input, or another P01 command is a separately scoped and reviewed act. It is not implied by this binding.

The source-free pilot refuses a nonempty SourceRef list. SORT is not source authentication. No fake SourceRef is invented.

**Engineering decision ED-37-8, requiring Author approval.** Bound real mode admits only two canonical `MachineRequest` identities:

| Scope | Bytes | SHA-256 | Plan |
|---|---|---|---|
| R02 full ten-position request | 3,258 | `db81af5f5e6d72daff0848eec54070cc0dc51ea0d6e8d6c14b2a739c2ec88bc2` | ten planned positions, `fixture_id` `real`, empty fixtures |
| R03 declared P01.count subset | 365 | `72b6de14fcf915bb4de038f6b54aaba0ea2cb5188e9392dc3e96d7e13c5b6fed` | one planned position, `fixture_id` `real`, empty fixtures |

Unbound real mode keeps the accepted T01 request and report. A wider bound request, another `fixture_id`, a duplicate logical `P01.count` under a second `fixture_id`, a fixture row, another command marked `integrated`, or an alternate plan is not admitted. Wider scope requires a separately reviewed design and tests. `MachineRequest` has no `n` field and no container field. The CountRequest pin, including `n = 6` and empty SourceRefs, is trusted configuration. A broken CountRequest pin is `ConfigurationRefusal`, not an input rejection.

## 3. What stays unchanged

- Accepted PROJECT-01 core, wrapper, CLI, packaging contract, placed artifact bytes, and final manifest.
- INFRA-01, INFRA-02, and INFRA-03 public APIs and accepted bytes.
- Frozen PROJECT-10 design, planned inventory, T01 request and report, coordinator rules and architecture, and current production coordinator bytes.
- Fixture-mode semantics, schedule enum, arithmetic, canonical exchange, and rules language.
- T01 remains the ten-position unbound real-mode baseline: `P01.count` `not-run` / `not-integrated`, P02–P09 `unavailable`, status `incomplete`, contributions empty.
- I-20 remains pending until PROJECT-09 exists.
- PROJECT-02 through PROJECT-09 remain unstarted.
- Public `run_machine` and `recover` signatures stay unchanged for this pilot. Future multi-container recovery is a separate gate.

A later necessary change to a protected contract is a separate proposal with independent review.

## 4. Current production boundaries that a later implementation must change

Configuration alone cannot activate real mode. The accepted production code currently:

| Location | Current behavior |
|---|---|
| `coordinator.admit_request` | Decodes fixture bundles only in fixture mode |
| `coordinator.bind_stage_plan` lines 242–243 | Always rejects a real available stage as a missing contributor |
| `coordinator._availability` | Treats real P01 as `not-integrated` unless availability is `integrated`; also falls back from a mode-qualified key to a two-tuple key |
| `route_stage.build_input` / `route_contributions` | Uses `TEST_COMMANDS`, `test_registries`, and the `p10-test` container |
| `invoke.verify_input_sources` / `verify_output_provenance` / `invoke_stage` | Requires fixture mode, `p10-test.schema`, and fixture-only availability |
| `config.open_configuration` | Real mode opens the coordinator container and planned inventory only |
| `RuntimeContainer` | Always `p10-test` |
| STORE | Uses the test-only container arguments |
| `recover` | Takes one container. A real `p01.n6` ledger recovered with the coordinator container is `TrustRefusal` |

The exact proposed deltas are in [`PSEUDOCODE.md`](PSEUDOCODE.md). They are not written as Python in this assignment. Production is not patched to satisfy a test.

## 5. Contributor representation, identities, and mode separation

**Governing requirement (§G.5.10; §G.1.4; PROJECT-10 REQUIREMENTS §5.1 item 8 and §6).** `MachineRequest.fixtures` names fixture input documents by SHA. `P10.T.Contribution.source` is ENUM(`edge`, `fixture`). PROJECT-01 has no incoming DATA edge. The source-free CountRequest is a locally produced request. A row with no SourceRef is locally produced. SourceRef absence is not source authentication.

The real source-free CountRequest is not a synthetic coordinator fixture, and it is not an upstream published run. Treating it as either would mislabel provenance. Putting it in `MachineRequest.fixtures` would make a real mathematical input a fixture document. Recording `Contribution.source` `fixture` would change the report's meaning of that enum. Adding a third Contribution source value would change rules language, which this assignment is forbidden to do.

**Engineering decision ED-37-4, requiring Author approval.** Keep `MachineRequest` and `Contribution.source` unchanged. For this first real invocation:

- `MachineRequest.fixtures` stays empty;
- the CountRequest bytes and digest are independently pinned trusted configuration, not a request-supplied fixture document;
- report `contributions` stay empty, because there is no incoming edge and the request is not a coordinator fixture;
- request identity is recorded in trusted configuration, section writer records, ledger `fixture_sha256`, and ED-6 evidence.

**Engineering decision ED-37-5, requiring Author approval.** The accepted `p01.n6` architecture declares CountRequest writer `in-count` of kind `fixture`, and CountResult writer `out-count` of kind `invocation` of `P01` `count`. Accepted STORE input admits writer kinds `fixture`, `edge`, and `assembled` only. Changing those writer rows would change approved container bytes. This design therefore uses the approved container writer kind `fixture` for CountRequest TAG, SORT, and STORE, with `fixture_document_sha256` equal to the independently pinned CountRequest digest and `command` `count`. That INFRA-03 writer classification is the approved writer of a source-free request with no incoming DATA edge. It is not a claim that the CountRequest is a coordinator fixture document, a fixture process, or a `MachineRequest.fixtures` row. CountResult STORE uses the sealed invocation writer built from `expected_invocation`. That invocation writer has no `to_stage`. The library local normalization marker `ffffffffffffffffffffffffffffffff` is never a runner `run_id`.

ChatGPT recommended ED-37-4 and ED-37-5 together, subject to Author approval and the evidence and mode safeguards in this revision. They remain unapproved until the Author decides. The alternative of changing rules language or INFRA-03 is not proposed.

Mode separation remains: fixture mode and real mode do not mix registries, section roots, anchors, or availability. Mode purpose is identified before any ledger read. An anchored fixture ledger is not a real ledger because configuration says `real`. Every admitted ledger entry is verified in full under ED-37B-4, not only its `ruleset_id`, bundle, and writer kind. Cross-mode reuse is refused. A fixture section is not real upstream evidence.

## 6. Trusted independently pinned configuration

**Engineering decision ED-37B-3, requiring Author approval.** When real `P01.count` is bound, the trusted configuration is an exact `dict` with a closed key set. It is not taken from the request. The caller supplies bytes and locations. The caller does not supply digests, a runner, or a call.

| Key | Exact type | Meaning |
|---|---|---|
| `mode` | `str` | `real` |
| `availability` | `dict` | normalized by ED-37B-2 |
| `timeout_ms` | `int`, not `bool` | 1 through 86,400,000; the trusted timeout passed to `prepare` and sealed in the invocation |
| `work_root` | `str` | absolute path of ignored `dist/`; the version root is derived as `work_root + "/project01/v1.0.0"` |
| `section_root` | `str` | absolute path of the exclusive real section root |
| `anchor_path` | `str` | absolute path of the independently held real anchor |
| `reserved_roots` | `tuple` of `str` | absolute fixture section roots, fixture anchors, staging, and backup roots known to the host; may be empty |
| `coordinator_rule_bytes`, `coordinator_architecture_bytes`, `inventory_bytes` | `bytes` | accepted coordinator documents |
| `p01_n6_rule_bytes`, `p01_n6_architecture_bytes` | `bytes` | approved `p01.n6` documents |
| `count_request_bytes` | `bytes` | the 143-byte CountRequest |
| `trusted_seq`, `trusted_head` | `int`, `str` | optional held pair; both present or both absent; must equal the anchor, as in the frozen coordinator |

Any other key is refused, even when its value is `None`. That includes `runner`, `runners`, `calls`, `fixture_documents`, every `test_` key, and every digest key. A missing key, a half pair, or a value of another type is refused.

The pins in the table below are constants of the coordinator binding, transcribed from [`CONTAINER.md`](CONTAINER.md). A digest supplied beside the bytes it describes is not independent of them, so the caller cannot supply one. Changing a pin is a reviewed change of the binding.

Accepted `open_configuration` requires the keys `runner`, `calls`, and the coordinator digests. It tests only that `runner` and `calls` are present. The bound path therefore passes it a new mapping made by the coordinator: the caller's `mode`, `availability`, `timeout_ms`, `section_root`, `anchor_path`, coordinator bytes, and inventory bytes; the three digest constants; `calls` as an empty dict; and `runner` as `None`. Nothing reads those two placeholders on the bound path. The coordinator then constructs its own `Runner` and `Call`. The unbound path passes the caller's configuration to accepted `open_configuration` unchanged, so T01 configurations keep their existing keys.

Coordinator-held pins:

| Pin | Value |
|---|---|
| `mode` | `real` |
| Installed version root, relative | `dist/project01/v1.0.0/` |
| Artifact folder, relative | `project01_v1.0.0` |
| Executable relative path | `project01.exe` |
| Manifest sibling | `manifest.json` |
| Final manifest bytes and digest | 7,802; `d54a4ec3c7194a44894a948c9fc1e88ac00073ba5d9f99c0b4e780d3f405fc14` |
| Original candidate digest | `44e8a2c913b90ea1f8af8421efbab7cf5ec05f6f7f92c26e0b0303bd8091e89e` is not the runtime pin |
| Folder digest | `6be4e7c3dd10a5d62a0a1c92c4208d79a0a9bdae301487a1f2c1b43b2f83ac82` |
| `project01.exe` | 2,451,416 bytes; `97111f0350e86a87c14ba92860c073c260db49d7341be5b9c640cbec8330a9ee` |
| Artifact files / version files / version directories | 25 / 26 / 4, including `_internal/integration_design/` |
| Component / command | `P01` / `count` |
| Artifact version / interface version | `1.0.0` / `1.0.0` |
| Schema | `project01.io` `1.0.0` |
| Result bundle | `CountResult` |
| Request bundle | `CountRequest` |
| `p01.n6` rules | 13,929 bytes; `6421f9f09db02abd8263fbbbea59bb6f154723a800bf65a2d80c72af75b081ee` |
| `p01.n6` architecture | 13,969 bytes; `8106058f0463d4ee508afd5445529140019f4e4388bf6dbfe0a07679efefb1bb` |
| Coordinator rules | 15,029 bytes; `097581baef26b9c2f3bf2ecaf6a2116f4ee60bda77c56652ca56f1997676f0ee` |
| Coordinator architecture | 14,980 bytes; `5bec183fee5864f41f6fc808ed8e8ccb26090647687e736db2964bcf802cfc79` |
| Planned inventory digest | `ae399fa8b2f519e935ffa15b94680ee02afa582311b0c4a6db19a851572bb133` |
| CountRequest digest | `a57f3138a8b629f232350520482e23a793c7a1350c7801d9568e9c32160b3216` |
| Expected full CountResult digest | `36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590` |
| CountResult SORT document digest | `e93f6d71e02ceaefa5861d72f40ee2cc7b643fa0b37a36e780d1b78ba1c313ac` is not the published result |
| Bound request identities | ED-37-8 R02 and R03 only |
| Availability key | `("P01", "count", "real")` = `integrated`, under ED-37B-2 |
| Work root | ignored `dist/`, which contains the installed version |
| Exclusive real section root | a distinct directory, outside the version root |
| Real anchor | a distinct path, outside the section root and the version root |

No private absolute path is written in this tracked design. Approved absolute paths are derived from a trusted root. They are never taken from a user request.

**Engineering decision ED-37-6.** Path admission uses the accepted lexical and physical policy: forward-slash absolute paths, `MAX_PATH` 200, composed path lengths including the fresh run directory, links, reparse points, and hard links refused, `inside_root` strict segment containment, `same_identity` for equal paths. The trusted root layout is:

1. Work root is ignored `dist/`. Assignment 36 demonstrated that layout. The installed version root lies strictly inside that work root. Artifact path and manifest path must lie strictly inside an approved Runner root.
2. The call `approved_root` is exactly a Runner root. `prepare` requires `same_identity(call.approved_root, root)`.
3. The Runner lists the work root and the exclusive real section root. STORE output publishes under the section root.
4. The exclusive real section root is distinct from the work root, the version root, and any fixture section root.
5. The real anchor is distinct from any fixture anchor and stays outside the section root.
6. Equal, nested, or alias paths among protected and exclusive roots are refused in both directions where relevant.
7. Generated work paths stay outside the reserved version root, the section root, and the anchor. A fresh child run directory is `approved_root + "/" + run_id`.
8. Work, output, section, and anchor stay outside staging and backups. The version root remains immutable.
9. The section root and the parent directory of the anchor already exist as ordinary directories. Accepted admission refuses a section root that does not exist. The coordinator does not create either one. If either is absent, the result is `ConfigurationRefusal`.
10. The longest generated path under the section root adds 91 characters, and the longest path under the work root adds 94. With `MAX_PATH` 200, `section_root` is at most 109 characters and `work_root` at most 106.
11. `work_root`, `section_root`, and `anchor_path` are compared with every entry of `reserved_roots`. An equal or nested pair in either direction is refused.

No path-policy broadening is proposed.

**Engineering decision ED-37-7.** Unbound availability and a bound but broken configuration stay distinct:

- availability not `integrated`: T01 behavior, `not-run` / `not-integrated`, no launch, no `run_id`;
- availability `integrated` with a missing, wrong, old, or mismatched pin, registry, artifact, rule, architecture, version, bundle, membership, or path: `ConfigurationRefusal` before any launch or write;
- after admission, a changed installed identity or uncertain trust is `TrustRefusal`, with no completed report;
- no substitution, no current-directory fallback, and no fixture fallback.

The original candidate digest against the final manifest is a wrong pin. It refuses before launch.

**Engineering decision ED-37B-2, requiring Author approval. It replaces ED-37A-1.** One function normalizes availability. In real mode it runs first, before any pin is opened and before the bound or unbound path is chosen. Configuration opening, stage-plan binding, and scheduling all use its one result. It returns `bound`, `unbound`, or `ConfigurationRefusal`. Its checks run in this order:

1. The table is an exact `dict`. Every key is an exact `tuple` of two or three exact `str` values. A third value is `real` or `fixture`. Otherwise: `malformed availability`.
2. Every value is an exact `str` allowed for its key. A `real` key allows `integrated`, `not-integrated`, and `unavailable`. A `fixture` key allows `fixture-only` and `unavailable`. A two-tuple key allows all four. Otherwise: `malformed availability`.
3. If a command has both a `real` key and a two-tuple key, the values are equal. Otherwise: `conflicting availability keys`. This covers both directions, every command, and the case where P01 is not integrated.
4. A two-tuple `integrated` without a `real` key does not bind anything. It is refused: `legacy availability cannot bind`.
5. A `real` key marked `integrated` for any command other than `P01.count` is refused: `foreign integrated command`. This applies when P01 is absent or not integrated.
6. The result is `bound` if the key `("P01", "count", "real")` is present and `integrated`. If the key is absent, or has another allowed value, the result is `unbound`. The lookup handles an absent key itself and raises nothing.

A `fixture` key is allowed in real mode and ignored after its shape is checked. After an `unbound` result, no value that the accepted lookup can reach is `integrated`, so accepted `_availability` and `bind_stage_plan` give the T01 answer for all ten positions. Fixture mode does not call this function and keeps the accepted lookup unchanged. A refusal happens before any pin is read, anything is written, or anything is launched.

## 7. Admission, registries, and typed failures

Real request and result registries are generated from the exact CHECK-valid `p01.n6` rule document. Admission uses accepted `read_rules`, `check`, `generate`, and `generated_registry`. Exact `Document` is required before any field read. `generate` must return an exact `dict`. `check` must return the exact `CheckReport` type with `passed` true. `registry_for` indexes that mapping and raises `KeyError` for an absent bundle. It does not return `RegistryFault`. A missing bundle, a non-dict generate result, or a `RegistryFault` is `ConfigurationRefusal`. `CallerFault` is an exception. Trusted call construction that raises `CallerFault` is `ConfigurationRefusal` before launch. A later exception from `prepare` after admission, including `CallerFault`, is `TrustRefusal`.

The coordinator constructs `Runner` with the genuine generated `CountResult` registry and the independently held roots. `prepare` checking schema id and version does not prove the correct bundle. The generated registry is the bundle proof.

| Step | Failure class |
|---|---|
| Malformed, conflicting, legacy-only, or foreign availability | `ConfigurationRefusal`, before the bound or unbound path is chosen |
| Missing, extra, or broken trusted field, wrong pin, failed CHECK, wrong container, registry fault, absent bundle, `CallerFault` during trusted call construction, substituted runner, call, or digest | `ConfigurationRefusal` |
| Malformed `MachineRequest`, unknown command, request identity outside ED-37-8, foreign `fixture_id`, duplicate logical `P01.count`, nonempty fixtures, unauthorized command, fixture substituted for the real request | `InputRejection` |
| Ledger, anchor, path, candidate-entry, sealed-record, or STORE trust failure, or changed installed identity after admission | `TrustRefusal`; no report |
| Unsealed prepare | stage `not-run`, reason `prepare-refused`; no `Stage.run_id`; allocation id diagnostic only |
| Sealed non-ok execution, or ok execution with refused publication | stage `failed` with the actual `run_id` |

Invalid input and trusted faults stay distinct. No new infrastructure API is proposed.

**Engineering decision ED-37C-1, requiring Author approval.** Accepted `admit_request` returns either a pair or one refusal object. The coordinator checks the exact type first and unpacks only the pair. An `InputRejection` or a `ConfigurationRefusal` is returned immediately and unchanged. Stage-plan binding is not called, and nothing is read from the ledger, written, or launched. The result of stage-plan binding is checked in the same way before it is used.

## 8. Input STORE, invocation, output STORE, and report

The later real path is: CHECK the pinned container; GENERATE CountRequest and CountResult registries; TAG and SORT the pinned request; STORE the input through the `p01.n6` container view; re-verify the artifact; `Runner.prepare` / `execute`; read exact `work_directory/output.json`; require the exact 417-byte canonical CountResult witness; STORE the output through accepted `store("output", ...)`; record a completed `Stage.run_id` only after publication and the trust transaction.

The existing ledger and anchor trust transaction of the frozen coordinator design applies, with the component-specific `p01.n6` container for Count sections. Verify before STORE and after append. Never overwrite a conflict. Emit no report on trust refusal.

**Engineering decision ED-37B-1, requiring Author approval.** The container argument of `inspect_store_outcome` and `recover` is a coordinator-owned view, not the sorter's `Container`. The accepted `Container` has no `rule_bytes` and no `architecture_bytes`, and both accepted functions read them. The view has exactly six attributes: `rule_bytes`, `architecture_bytes`, `rules_sha256`, `architecture_sha256`, `index`, and `ruleset_id`. It is the real counterpart of accepted `route_stage.RuntimeContainer`. It is built once, while configuration opens, from bytes that match the pins and from a ready `Container` whose `index` has `ruleset_id` `p01.n6`, an input section CountRequest, and an output section CountResult, both owned by `P01` for `count`. A failure there is `ConfigurationRefusal`. The same view object is used for input inspection, output inspection, and recovery. The sorter and the public `recover` signature are not changed.

**Engineering decision ED-37B-4, requiring Author approval.** The accepted inspector persists the anchor when it succeeds. Every check it does not make therefore runs before it is called. It does not check the shape of an instance id. It ignores `stage` for an invocation writer. It accepts a recorded contributor sibling when `contributors` is omitted, and it refuses a valid entry when `contributors` is present with any value. For one STORE the order is:

1. Recheck the held state: anchor location and leftovers, ledger and exclusive root, and an anchor equal to the held `(seq, head)`. Keep the verified snapshot.
2. Call STORE once.
3. If STORE reports `accepted`, verify the candidate: `seq` is the held `seq` plus one; the ledger verifies at the reported head; every earlier entry is byte-identical to the kept snapshot; exactly one entry was added; the new entry passes the exact-entry rule below; no contributor sibling file exists for it; the anchor still equals the held pair.
4. Call the accepted inspector with the view and the expected mapping. The key `contributors` is omitted. `run_id` is `None` for an input, and `fixture_sha256` is `None` for an output, because the inspector compares those keys when they are present.
5. The inspector loads the section with the trusted head and persists the anchor over the held pair. Then the returned bytes equal the pinned bytes, and the anchor reads back as the new pair.
6. If STORE refused, or anything above refused, recheck the held state. An ordinary STORE refusal with an intact held state becomes a stage result. Everything else is `TrustRefusal`.

The exact-entry rule compares the complete key set, so an extra field is refused and an absent field is proved absent:

| Field | CountRequest entry | CountResult entry |
|---|---|---|
| `ruleset_id`, `ruleset_sha256` | `p01.n6` and its rules digest | the same |
| `component`, `command` | `P01`, `count` | the same |
| `writer_kind` | `fixture` | `invocation` |
| `size`, `sha256` | 143 and the CountRequest digest | 417 and the native CountResult digest |
| `instance_id` | `in-` and 32 lowercase hex, allocated by STORE | 32 lowercase hex, equal to `run_id` and to the sealed id |
| `path` | `sections/p01.n6/CountRequest/<instance_id>.json` | `sections/p01.n6/CountResult/<instance_id>.json` |
| `stage` | `P01.count` | key absent |
| `fixture_sha256` | the CountRequest digest | key absent |
| `run_id` | key absent | the sealed id |
| `contributors_sha256` | key absent | key absent |
| `previous_entry_sha256` | absent at `seq` 1, otherwise the held head | the held head |

A refused candidate leaves the anchor at the held pair. The new section, entry, and any sibling or temporary file stay where they are as evidence. Nothing is repaired or removed. A later run with that root then finds a ledger ahead of its anchor and returns `TrustRefusal`. Continuing requires a separately authorized recovery, or a new empty section root with a new anchor.

Admission of an existing real ledger applies the same rule to every earlier entry, except that the sealed id of an old run is not known and is checked only for shape and for equality with `instance_id`. A CountResult entry immediately follows a CountRequest entry. A CountRequest without a result is the normal trace of an earlier failed run.

**Engineering decision ED-37C-2, requiring Author approval.** Admission of the anchor has a fixed order. Location, leftovers, and canonical form are admitted first. Only then is the anchor read for use. `read_anchor` returns `None` for a malformed or unreadable anchor. `None` is `TrustRefusal` `malformed anchor` at every place where the anchor is read. It is never unpacked and never treated as `(0, "")`. That value means only that the file is absent or that it canonically records the empty store.

The pair read from the anchor is a candidate. It becomes the established pair only when the optional held pair agrees, the ledger verifies at it, the anchor still equals it, and every earlier entry passes the exact-entry rule. Until then the pair is `not established`. This is a separate value and not `(0, "")`. Accepted `load_trusted_snapshot` reads a `None` sequence with no head as a new, empty store, so it is never called without an established or candidate pair.

If ledger admission fails first, the final integrity step still runs, but only its read-only parts: the installed identity and the anchor evidence. It records the held state as `not-established`. It does not take a pair from the anchor, the ledger, or the configuration, does not repair or write the anchor, and does not produce a `MachineReport`. The original `TrustRefusal` is returned with its first reason and evidence.

An anchor file has no mode field, so an empty root cannot be told apart by content. Its separation rests on the distinct paths of ED-37-6 and `reserved_roots`. No entry is imported from another mode.

The input `instance_id` that STORE allocated is recorded. The loaded input bytes are pinned before execute. Output stage identity is recorded in ED-6, because the ledger entry has no stage.

Accepted `store_output` compares the normalized payload and publishes the original full bytes. SORT of CountResult produces digest `e93f6d71e02ceaefa5861d72f40ee2cc7b643fa0b37a36e780d1b78ba1c313ac` and drops envelope provenance. Those SORT bytes are not published. Success requires the exact full canonical witness bytes, the output fingerprint, producer `P01` / `1.0.0` / `1.0.0`, input name `input.json` with the CountRequest digest, and no SourceRefs. Document object identity is not the check. The coordinator does not recompute 2^(n−1) or τ(n).

`inspect_store_outcome` treats a non-`StoreOutcome`, an exception, or an uncertain append as `TrustRefusal`. An ordinary refusal is returned only when prior state is intact. Not every non-accepted input result is `routing-error`.

A nonempty second `verify_artifact` after input STORE and before `prepare` / `execute` stops. Initial broken configuration is `ConfigurationRefusal`. A changed trusted artifact after admission is `TrustRefusal`. No further launch.

Before execute, the sealed invocation is compared with the trusted call, call digest, manifest digest, CountRequest digest, timeout, and work directory. After execute, the result record is compared with the same values. A difference is `TrustRefusal`, because a sealed record of the coordinator's own runner did not match its own call.

Invocation failure, `TrustRefusal`, and stage `failed` stay distinct. An unavailable stage or a no-launch refusal fabricates neither a completed record nor a `run_id`. After input STORE, a later prepare, execute, or publication failure retains the committed input and the anchored state. The design does not promise no writes and does not roll back.

`encode_report` returns the canonical sorted report. `run_machine` returns that report with ED-6 evidence. The report is not stored through `Runner.publish`. There is no dummy report STORE and no third ledger entry. On genesis success there are exactly two `p01.n6` component commits: CountRequest and CountResult. T01 writes none.

Math stays in the accepted executable. The sorter performs no mathematical computation. The runner executes. The coordinator schedules.

## 9. Report subset, recovery, and machine status

**Governing requirement (§G.5.10; PROJECT-10 REQUIREMENTS §12).** `incomplete` if any stage is `routing-error` or `failed`, or any stage is `not-run` because of a defect or unavailability. A supported subset report names the planned commands. Subset `complete` is not full-machine `complete`. P05 has two positions in the full plan: `trajectory` and `census`.

**Engineering decision ED-37B-7, requiring Author approval.** Result precedence:

1. `ConfigurationRefusal` — no report. An initial wrong or missing pin is always this class.
2. `InputRejection` — no report.
3. `TrustRefusal` — no report; evidence retained.
4. Otherwise `MachineRun` with the admitted report and ED-6 evidence.

After a bound request is admitted and its plan is bound, every path passes one final integrity check before it returns, including a refused, not-run, routing-error, or failed stage. The check reads the installed version root, then the anchor location, the ledger and exclusive root, and the exact held anchor. If any part fails, the result is `TrustRefusal`, not `MachineRun`, whatever the stage result was. If the path was already a `TrustRefusal`, its first reason and every original evidence key are kept, and the final findings are added under one new key, `bound_run`. If no trusted pair was established, the check follows ED-37C-2. The installed-artifact check does not replace the ledger and anchor check. The report is encoded only after this check passes. If the accepted encoder refuses the report, the accepted `ConfigurationRefusal("report admission failed")` is returned and the committed sections are retained.

| Case | Plan | Expected status |
|---|---|---|
| R01 / T01 unbound | ten positions | `incomplete`; ten `not-run`; no `run_id` |
| R02 bound full plan | ten positions; `P01.count` completed only if actually invoked | `incomplete`; nine remaining positions `not-run`; P02–P09 `unavailable` |
| R03 declared P01.count subset | one position | subset `complete` only if that stage completed; not a full-machine claim |

A completed P01.count subset cannot imply full machine complete. ED-6 records plan scope, request digest, mode, and availability so an R03 `complete` report cannot be read as full-machine `complete`. The full ten-position report stays `incomplete` while PROJECT-02 through PROJECT-09 are unavailable.

`Stage.run_id` is present only for `completed` or `failed`. A completed stage records the actual sealed id after publication and the trust transaction. A failed executed stage records the actual sealed id even when publication fails. A blocked, not-run, or routing-error stage has no `run_id`.

Live `run_id` values are not invented in advance. Expected report shape uses the design-data stand-in `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`, which is not a live runner allocation. Later tests assert recorded equality of the actual sealed identity. A negative report keeps the fixed fields of its case. Only the live `run_id`, when the stage has one, and a STORE status in `reason` are substituted, and the report is then re-SORTed.

**Engineering decision ED-37B-5, requiring Author approval.** Every non-completed `P01.count` row has a fixed `reason`. Accepted coordinator reasons are kept where the same event exists: `routing defect`, `prepare-refused`, `publication not attempted`, `output unreadable`, `output digest mismatch`, `output decode failure`, and the STORE status. A refused input STORE also uses its STORE status, because the accepted text `assemble refused` names an ASSEMBLE step that this path does not have. Three reasons are new, because the comparisons are new: `output provenance mismatch`, `count row mismatch`, and `output witness mismatch`. The complete matrix and its pinned reports are in [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md).

**Engineering decision ED-37B-6, requiring Author approval.** ED-6 records an attempt and an observed launch separately. An attempt means that `Runner.execute` was called for a sealed invocation. It does not prove that a process started:

- `artifact-refused` and `stale-output` are returned before the process function is called: observed launch `no`;
- `start-failed` covers a process that was never created and a process that was created but could not be controlled or waited for: observed launch `not-proven`;
- the other seven statuses follow a process that started: observed launch `yes`.

A sealed, attempted stage keeps its actual `run_id` in all ten cases. An id consumed by an unsealed `prepare` is diagnostic only and is never `Stage.run_id`. Nothing is inferred or filled in.

**Engineering decision ED-37C-3, requiring Author approval.** The attempt record is created from the admitted plan before any ledger read. At creation it holds that row's `stage_id` and `fixture_id`, `execute_attempted` `false`, `launch_observed` `no`, and `false` for both STORE-called fields. Every other field is `None`.

- Immediately before `execute` is called, `execute_attempted` becomes `true` and `launch_observed` becomes `not-proven`. If `execute` raises any ordinary exception, `launch_observed` stays `not-proven`, `execution` stays `None`, the sealed `run_id` is kept, and the result is `TrustRefusal`. `execute` is not called again.
- STORE status, the STORE claim, and all publication evidence are captured from the original `StoreOutcome` as soon as STORE returns, before any check or inspection. They therefore survive a later refusal. If STORE raised or returned another type, the status stays `None` and the STORE-called field is `true`.
- `seq`, `head`, `sha256`, and `size` reported by an accepted STORE are a claim. The verified `instance_id`, `seq`, and `head` come from the ledger row after the whole transaction has passed. The two are separate fields. A claim is never used as a trusted head.
- Any ordinary exception from `prepare` or `execute` is `TrustRefusal`, not only `CallerFault`.

The twenty-three publication rows exist only when STORE returns a `Publication`, which it does only for a refused publication. On success they are recorded as `not-exposed`. The coordinator does not publish again to obtain them, does not build a comparison CSV, and reads no private attribute of the runner.

Accepted `recover(section_root, trusted_seq, trusted_head, container, needed)` takes one container. Real component recovery uses the `p01.n6` view of ED-37B-1, the independently held head, and needed records whose `ruleset_id` is `p01.n6`. Recovery of that ledger with the coordinator container is `TrustRefusal`. Fixture, coordinator, and report records are not mixed into the real component ledger. The public `recover` API stays unchanged for this pilot.

## 10. Progressive verification

The approved progressive verification plan is preserved. The Assignment 37C ladder is [`PROGRESSIVE_VERIFICATION.md`](PROGRESSIVE_VERIFICATION.md). Permanent library entry points remain `verify_component`, `verify_connection`, `verify_integrated`, and `verify_complete`. No CLI is authorized. I-20 stays pending until both endpoints exist. §F.6 checkpoints A–F and §F.8 remain later gates.

## 11. What this design does not claim

It does not claim that PROJECT-01 is integrated. It does not claim that the coordinator extension is implemented or accepted. It does not claim §F.6 checkpoint A or §F.8. It does not treat Assignment 36 placement as coordinator integration. It does not authorize Python. It does not approve ED-37-4, ED-37-5, ED-37-8, ED-37B-1 through ED-37B-7, or ED-37C-1 through ED-37C-3.
