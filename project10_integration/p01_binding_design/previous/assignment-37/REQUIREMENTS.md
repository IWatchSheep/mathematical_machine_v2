# PROJECT-10 real-mode P01.count binding requirements

**Status: Assignment 37 design proposal. Not approved. Not implemented.** On 2026-12-24 the Author accepted Assignment 36 independent placement confirmation and authorized Assignment 37, PROJECT-10 real-mode P01.count binding and integration design only. This package does not authorize implementation, a rebuild, accepted-code modification, a backup change, a commit, a push, PROJECT-02, I-20, or §F.8. `FLOWCHART.md` and `CONSISTENCY.md` are absent for ChatGPT's independent flowchart and consistency review. Frozen coordinator design bytes and production coordinator bytes stay unchanged. A passing test is not a proof. Fixture complete is not real complete.

The governing text is the original Mathematical Machine README, 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. Quoted passages are in [`GOVERNING_PASSAGES.md`](GOVERNING_PASSAGES.md). Where §G and §F differ, §G governs. The accepted PROJECT-10 design remains [`../design/`](../design/). The accepted PROJECT-01 integration design remains [`../../project01_ordered_units/integration_design/`](../../project01_ordered_units/integration_design/). The later-gate note [`../../project01_ordered_units/integration_design/COORDINATOR_EXTENSION.md`](../../project01_ordered_units/integration_design/COORDINATOR_EXTENSION.md) names the production boundaries this package designs. It is not itself an implementation authorization.

## 1. Where this design sits

**Governing requirement (V2 development order; §F.2.6; §G.5.10; §G.6).** After the fixture-verified coordinator exists and the accepted PROJECT-01 v1.0.0 artifact is placed, PROJECT-01 is fitted to that architecture without changing its accepted mathematical core. PROJECT-10 schedules, invokes through INFRA-02, stores through INFRA-03, and reports. It performs no mathematics. The coordinator never imports `project01_ordered_units.core`.

**Engineering decision ED-37-1.** The design files live in `project10_integration/p01_binding_design/`. That directory is separate from the frozen coordinator design in `project10_integration/design/` and from production `project10_integration/*.py`. This proposal creates no Python package.

**Engineering decision ED-37-2.** Distinct later gates, each requiring its own Author authorization:

1. ChatGPT independent flowchart and consistency review of this package.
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

## 3. What stays unchanged

- Accepted PROJECT-01 core, wrapper, CLI, packaging contract, placed artifact bytes, and final manifest.
- INFRA-01, INFRA-02, and INFRA-03 public APIs and accepted bytes.
- Frozen PROJECT-10 design, planned inventory, T01 request and report, coordinator rules and architecture, and current production coordinator bytes.
- Fixture-mode semantics, schedule enum, arithmetic, canonical exchange, and rules language.
- T01 remains the ten-position unbound real-mode baseline: `P01.count` `not-run` / `not-integrated`, P02–P09 `unavailable`, status `incomplete`, contributions empty.
- I-20 remains pending until PROJECT-09 exists.
- PROJECT-02 through PROJECT-09 remain unstarted.

A later necessary change to a protected contract is a separate proposal with independent review.

## 4. Current production boundaries that a later implementation must change

Configuration alone cannot activate real mode. The accepted production code currently:

| Location | Current behavior |
|---|---|
| `coordinator.admit_request` | Decodes fixture bundles only in fixture mode |
| `coordinator.bind_stage_plan` lines 242–243 | Always rejects a real available stage as a missing contributor |
| `coordinator._availability` | Treats real P01 as `not-integrated` unless availability is `integrated` |
| `route_stage.build_input` / `route_contributions` | Uses `TEST_COMMANDS`, `test_registries`, and the `p10-test` container |
| `invoke.verify_input_sources` / `verify_output_provenance` / `invoke_stage` | Requires fixture mode, `p10-test.schema`, and fixture-only availability |
| `config.open_configuration` | Real mode opens the coordinator container and planned inventory only |
| `RuntimeContainer` | Always `p10-test` |
| STORE | Uses the test-only container arguments |

The exact proposed deltas are in [`PSEUDOCODE.md`](PSEUDOCODE.md). They are not written as Python in this assignment.

## 5. Contributor representation, identities, and mode separation

**Governing requirement (§G.5.10; §G.1.4; PROJECT-10 REQUIREMENTS §5.1 item 8 and §6).** `MachineRequest.fixtures` names fixture input documents by SHA. `P10.T.Contribution.source` is ENUM(`edge`, `fixture`). PROJECT-01 has no incoming DATA edge. The source-free CountRequest is a locally produced request. A row with no SourceRef is locally produced.

The real source-free CountRequest is not a synthetic coordinator fixture, and it is not an upstream published run. Treating it as either would mislabel provenance. Putting it in `MachineRequest.fixtures` would make a real mathematical input a fixture document. Recording `Contribution.source` `fixture` would change the report's meaning of that enum. Adding a third Contribution source value would change rules language, which this assignment is forbidden to do.

**Engineering decision ED-37-4, requiring Author approval.** Keep `MachineRequest` and `Contribution.source` unchanged. For this first real invocation:

- `MachineRequest.fixtures` stays empty;
- the CountRequest bytes and digest are independently pinned trusted configuration, not a request-supplied fixture document;
- report `contributions` stay empty, because there is no incoming edge and the request is not a coordinator fixture;
- request identity is recorded in trusted configuration, section writer records, and ED-6 evidence.

**Engineering decision ED-37-5, requiring Author approval.** The accepted `p01.n6` architecture declares CountRequest writer `in-count` of kind `fixture`, and CountResult writer `out-count` of kind `invocation` of `P01` `count`. Accepted STORE input admits writer kinds `fixture`, `edge`, and `assembled` only. Changing those writer rows would change approved container bytes. This design therefore uses the approved container writer kind `fixture` for CountRequest TAG, SORT, and STORE, with `fixture_document_sha256` equal to the independently pinned CountRequest digest and `command` `count`. That INFRA-03 writer classification is the approved writer of a source-free request with no incoming DATA edge. It is not a claim that the CountRequest is a coordinator fixture document, a fixture process, or a `MachineRequest.fixtures` row. CountResult STORE uses the sealed invocation writer built from `expected_invocation`. The library local normalization marker `ffffffffffffffffffffffffffffffff` is never a runner `run_id`.

These two decisions are reported as design gaps until ChatGPT's review and the Author's approval. They are not invented governing precedence. The alternative of changing rules language or INFRA-03 is not proposed.

Mode separation remains: fixture mode and real mode do not mix registries, section roots, or availability. A fixture section is not real upstream evidence. Real and fixture roots stay separate.

## 6. Trusted independently pinned configuration

When real `P01.count` is bound as `integrated`, trusted configuration additionally holds, independently of any supplied request or manifest contents:

| Pin | Value |
|---|---|
| Installed version root, relative | `dist/project01/v1.0.0/` |
| Artifact folder, relative | `project01_v1.0.0` |
| Executable relative path | `project01.exe` |
| Manifest sibling | `manifest.json` |
| Final manifest bytes and digest | 7,802; `d54a4ec3c7194a44894a948c9fc1e88ac00073ba5d9f99c0b4e780d3f405fc14` |
| Original candidate digest | `44e8a2c913b90ea1f8af8421efbab7cf5ec05f6f7f92c26e0b0303bd8091e89e` is not the runtime pin |
| Folder digest | `6be4e7c3dd10a5d62a0a1c92c4208d79a0a9bdae301487a1f2c1b43b2f83ac82` |
| `project01.exe` | 2,451,416 bytes; `97111f0350e86a87c14ba92860c073c260db49d7341be5b9c640cbec8330a9ee` |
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
| Expected CountResult digest | `36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590` |

No private absolute path is written in this tracked design. Approved absolute paths are derived from a trusted root. They are never taken from a user request.

**Engineering decision ED-37-6.** Path admission uses the accepted lexical and physical policy: forward-slash absolute paths, `MAX_PATH` 200, links, reparse points, and hard links refused, `inside_root` strict segment containment. The Runner lists both the work root and the coordinator section root. The call `approved_root` is the work root, not the installed version root. The work directory is `approved_root + "/" + run_id`. Publication destination stays strictly inside an approved root; a destination equal to the root is refused. Work, output, section, and anchor stay outside the installed version root, staging, and backups. The anchor stays outside the section root. The version root remains immutable. No path-policy broadening is proposed.

**Engineering decision ED-37-7.** Unbound availability and a bound but broken configuration stay distinct:

- availability not `integrated`: T01 behavior, `not-run` / `not-integrated`, no launch, no `run_id`;
- availability `integrated` with a missing, wrong, old, or mismatched pin, registry, artifact, rule, architecture, version, bundle, or path: configuration refusal before any launch;
- no substitution, no current-directory fallback, and no fixture fallback.

The original candidate digest against the final manifest is a wrong pin. It refuses before launch.

## 7. Admission, registries, and typed failures

Real request and result registries are generated from the exact CHECK-valid `p01.n6` rule document. Admission uses accepted `read_rules`, `check`, `generate`, and `registry_for`. `RegistryFault` is a returned record. Exact `Document` is required before any field read.

| Step | Failure class |
|---|---|
| Missing or broken trusted field, wrong pin, failed CHECK, registry fault | `ConfigurationRefusal` |
| Malformed `MachineRequest`, unknown command, missing contributor, unauthorized N or command, nonempty SourceRefs, fixture substituted for the real request | `InputRejection` |
| Ledger, anchor, path, or STORE trust failure | `TrustRefusal`; no completed report |
| Unsealed prepare | stage `not-run`, reason `prepare-refused`; no `Stage.run_id` |
| Sealed non-ok execution, or ok execution with refused publication | stage `failed` with the actual `run_id` |

No new infrastructure API is proposed.

## 8. Input STORE, invocation, output STORE, and report

The later real path is: CHECK the pinned container; GENERATE CountRequest and CountResult registries; TAG and SORT the pinned request; STORE the input; `Runner.prepare` / `execute`; read exact `work_directory/output.json`; verify digest, decode, provenance, and Count row; STORE the output through accepted `store("output", ...)`; record the sealed invocation `run_id` only after publication and the trust transaction.

The existing ledger and anchor trust transaction of the frozen coordinator design applies, with the component-specific `p01.n6` container for Count sections and the coordinator container for `MachineReport`. Verify before STORE and after append. Never overwrite a conflict. Emit no completed report on trust refusal.

Invocation failure, `TrustRefusal`, and stage `failed` stay distinct. An unavailable stage or a no-launch refusal fabricates neither a completed record nor a `run_id`.

Math stays in the accepted executable. The sorter performs no mathematical computation. The runner executes. The coordinator schedules.

## 9. Report subset and machine status

**Governing requirement (§G.5.10; PROJECT-10 REQUIREMENTS §12).** `incomplete` if any stage is `routing-error` or `failed`, or any stage is `not-run` because of a defect or unavailability. A supported subset report names the planned commands. Subset `complete` is not full-machine `complete`. P05 has two positions in the full plan: `trajectory` and `census`.

| Case | Plan | Expected status |
|---|---|---|
| R01 / T01 unbound | ten positions | `incomplete`; ten `not-run`; no `run_id` |
| R02 bound full plan | ten positions; `P01.count` completed only if actually invoked | `incomplete`; nine remaining positions `not-run`; P02–P09 `unavailable` |
| R03 declared P01.count subset | one position | subset `complete` only if that stage completed; not a full-machine claim |

A completed P01.count subset cannot imply full machine complete. The full ten-position report stays `incomplete` while PROJECT-02 through PROJECT-09 are unavailable.

Live `run_id` values are not invented in advance. Expected report shape uses the design-data stand-in `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`, which is not a live runner allocation. Later tests assert recorded equality of the actual sealed identity.

## 10. Progressive verification

The approved progressive verification plan is preserved. The Assignment 37 ladder is [`PROGRESSIVE_VERIFICATION.md`](PROGRESSIVE_VERIFICATION.md). Permanent library entry points remain `verify_component`, `verify_connection`, `verify_integrated`, and `verify_complete`. No CLI is authorized. I-20 stays pending until both endpoints exist. §F.6 checkpoints A–F and §F.8 remain later gates.

## 11. What this design does not claim

It does not claim that PROJECT-01 is integrated. It does not claim that the coordinator extension is implemented or accepted. It does not claim §F.6 checkpoint A or §F.8. It does not treat Assignment 36 placement as coordinator integration. It does not authorize Python.
