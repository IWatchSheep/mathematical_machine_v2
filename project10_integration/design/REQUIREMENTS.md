# PROJECT-10 Integrated Coordinator — requirements

**Status: approved design for Assignment 17.** On 2026-12-22 ChatGPT recommended Author acceptance of the Assignment 16C design with two binding implementation clarifications. On the same day the Author accepted that design, including those two clarifications, and authorized Assignment 17, the PROJECT-10 coordinator implementation. The Assignment 16C originals are preserved in [`previous/assignment-16c/`](previous/assignment-16c/). This file does not authorize a command-line program, an executable, a commit, a push, PROJECT-01 restructuring, or PROJECT-02 through PROJECT-09. PROJECT-10 implementation is authorized and is not accepted.

The Assignment 16 originals are preserved in [`previous/assignment-16/`](previous/assignment-16/). The Assignment 16A revision is preserved in [`previous/assignment-16a/`](previous/assignment-16a/). The Assignment 16B revision is preserved in [`previous/assignment-16b/`](previous/assignment-16b/). ChatGPT's independent flowchart is [`FLOWCHART.md`](FLOWCHART.md). The original chart bytes are unchanged. Assignment 16A, 16B, 16C, and 17 notes are appended after those bytes. ChatGPT's consistency reviews are [`CONSISTENCY.md`](CONSISTENCY.md). The original review bytes are unchanged. Resolution notes are appended. ChatGPT's independently fixed cases are [`INDEPENDENT_EXPECTATIONS.md`](INDEPENDENT_EXPECTATIONS.md). That file is unchanged. Where it and this revision differ, this revision governs the corrected T01 ten-position plan and the C1–C4 contract. The CR-18 transcription and pinned design data are [`CONTAINER.md`](CONTAINER.md) and [`data/`](data/).

The governing text is the original Mathematical Machine README, 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. Where §G and §F differ, §G governs. Quoted passages are in [`../../reference/PROJECT_10_GOVERNING_PASSAGES.md`](../../reference/PROJECT_10_GOVERNING_PASSAGES.md). The PROJECT-10 source row names 06 §§3–10 and 13–16. The coordinator does not recompute them.

Where an Assignment 16, 16A, or 16B sentence and this revision differ, this revision governs.

## 1. Where this component sits

**Governing requirement (§C PROJECT-10; §F.3 PROJECT-10; §G.2; §G.5.10).** PROJECT-10 coordinates verified components. It contains no mathematics of its own. It does not wrap or reimplement a component's logic. Integration consumes documented interfaces.

**V2 engineering order, adopted 2026-12-17.** INFRA-03 is published and independently confirmed. Then PROJECT-10 is designed, and later implemented, verified, accepted, and published. Then PROJECT-01 is fitted to that architecture without changing its accepted mathematical core. Then PROJECT-02 through PROJECT-09 are developed one at a time. Then final integrated verification. The mathematical dependencies stay in force for real execution. Coordinator-first construction and fixture verification are not final real mathematical integration.

**Engineering decision ED-1.** The design files live in `project10_integration/design/`. The directory name is the name in §F.2.5. This proposal creates no Python package. The interface version of this component in this repository is the string `1`. That string is not the historical §G.2 row `1.0.0`, not the original machine's Stage 1 commit, and not a wire `format_version` or `schema_version`.

**Engineering decision ED-2.** §G.2 records PROJECT-10 Stage 1 as accepted on the original machine. This repository specifies the whole coordinator in one design package. Historical Stage 1 and Stage 2 notes are history.

## 2. Responsibility

| Mechanism | Responsibility | Boundary |
|---|---|---|
| PROJECT-10 | Schedule, invoke, route, record, report, restart | No mathematics. §F.3; §G.4.4.1 |
| INFRA-01 | Documents, exact numbers, canonical bytes, fingerprints, rejections | Used, not changed |
| INFRA-02 | Artifact check, isolated run, ten statuses, publication | Used, not changed |
| INFRA-03 | Check, tag, sort, route, assemble, store, load | Used, not changed. Scheduling stays in PROJECT-10 |
| PROJECT-01 through PROJECT-09 | Mathematical operations | Coordinator never substitutes its own computation |
| Fixtures | Supplied abstract inputs | Visibly identified. They are not accepted mathematical artifacts |

**Engineering decision ED-3.** This design specifies a library operation `run_machine`. There is no command-line program and no executable. §G.5.10 F says PROJECT-10 itself exits 0 with the report, unless its own trusted configuration is broken (exit 1). The library returns a `MachineReport`, an input rejection, a configuration refusal, or a trust refusal. It does not exit the process.

## 3. What stays outside this design

- Accepted PROJECT-01 core, `machine_exchange/`, `machine_runner/`, and `machine_sorter/` stay unchanged.
- PROJECT-01 CLI, executable, packaging, and coordinator integration are not approved. The accepted core is not invoked in-process.
- PROJECT-02 through PROJECT-09 are not started. Their containers are not transcribed here.
- CR-18 coordinator request and report tables are transcribed in this revision as checked rule and architecture bytes. Real PROJECT-02 through PROJECT-09 containers remain untranscribed. If a needed structure is outside rule language 1.1.0, the design stops and names CR-19. This revision found no such gap for the coordinator tables or the test-only graph.
- Test-only containers copy README columns (F-16). They are not approved mathematical containers.
- Audio, narrative meaning, Phase 2, a GUI, and a Riemann-hypothesis claim stay out of scope.
- Backup destinations stay the Author's choice. CR-17 records the logical trusted-anchor contract. It does not choose a path.
- Historical original-machine executables and Stage 1 code are not copied.

## 4. Current availability

**Engineering decision ED-4.** Availability is a coordinator registry, not a mathematical result. The trusted planned architecture inventory names every approved command. The runtime registry names only artifacts that exist in the selected mode. A known command whose artifact is absent is unavailable. It is not an unknown command.

| Position | Core in this repository | Real CLI / executable / integration | Coordinator treatment now |
|---|---|---|---|
| PROJECT-01 | Accepted mathematical core, published | Not approved | Real stage: `not-run`, reason `not-integrated`. No `run_id` |
| PROJECT-02 through PROJECT-09 | Not started | Unavailable | Real stage: `not-run`, reason `unavailable`. No `run_id` |
| INFRA-01, INFRA-02, INFRA-03 | Accepted and published | Libraries | Used through their public interfaces |

An unavailable or not-integrated component produces no fabricated `run_id`, no fabricated mathematical rows, no mathematical acceptance, and no real downstream result. Unavailability is a defect relative to a complete machine, so `MachineStatus` is `incomplete`. It is not `blocked`.

**Engineering decision ED-12.** Own unavailability is decided before prerequisite effects. If the stage itself is unavailable or not-integrated, it reports that own absence: `unavailable` or `not-integrated`. It is not rewritten as `blocked`, and it is not given `blocked_by` an earlier stage. Only an available consumer evaluates prerequisite effects. After an eligible producer that is unavailable, failed, routing-error, or not-run, the available consumer is `not-run` with `blocked_by` that producer. T01 uses own-absence reasons for all ten invocation positions. T02 uses `blocked_by` B for available C after B is unavailable. The phrase "prerequisite absence" means an unavailable or defective prerequisite. It does not mean mathematical non-existence.

Project numbers are distinct from invocation-position stage identities. One project may have several commands. P05 `trajectory` and P05 `census` are distinct planned commands.

## 5. Admission: configuration, request, and plan

Trusted configuration of one coordinator instance contains:

- the planned architecture inventory: every approved component, command, request bundle, result bundle, and carrying-edge identity with producer and consumer endpoints and required or optional policy;
- the independently held trusted SHA-256 of those planned-inventory bytes (C1; ED-24);
- the call manifest: for each approved artifact, component, command, exact path, artifact version, interface version, and manifest SHA-256 (§F.2.6 E-E);
- the availability registry of ED-4, with mode binding;
- approved coordinator rule-set bytes and architecture-reference bytes, with both trusted SHA-256 digests (F-17);
- in fixture mode, the checked test-only rule-set bytes and architecture-reference bytes, with both trusted digests;
- the approved edge-rule SHA named by `MachineRequest`;
- the section root, a forward-slash absolute path that already passes the runner's lexical check, owned exclusively by this coordinator instance as the single writer (C4; ED-27);
- `timeout_ms`, an integer from 1 through 86400000;
- the runner success registry and approved roots;
- the mode: `real` or `fixture`;
- the independently held trusted ledger head and sequence, or the empty-genesis marker when the section root has no ledger.

**Engineering decision ED-5.** A missing or broken trusted field is a configuration refusal. No stage is scheduled. No `run_id` is allocated. The library returns the refusal. A later CLI, if authorized, would exit 1.

**Engineering decision ED-13.** A malformed `MachineRequest`, including a bad fixture SHA, an unknown user-requested command or edge, a duplicate primary key, a missing producer stage, a missing consumer stage, a downgraded required mode, or a plan that is not a command-level DAG subset of §F.1.1 / §G.3 / §G.6, is an input rejection. No stage is scheduled. This is distinct from a configuration refusal (C1; §G.4.3).

**Engineering decision ED-19.** Real-mode T01 opens the coordinator container and the planned inventory. It does not decode absent PROJECT-02 through PROJECT-09 runtime containers, and it does not invent fixture inputs. `open_configuration` checks the coordinator rule pins and hashes the actual planned-inventory bytes against the independently held trusted inventory digest. `admit_request` decodes `MachineRequest` with `registry_for(generate(rule_document), "MachineRequest")`. Binding uses the planned inventory. Fixture-mode binding uses the checked test-only container. A known unavailable command is not an unknown command.

**Engineering decision ED-23.** Current real-mode binding of a known unavailable or not-integrated command checks command identity, carrying-edge endpoints, and the command-level DAG against the planned inventory. It does not require a runtime container or a fixture document for that unavailable command. An available command still requires every applicable contributor. T01 therefore admits the ten-position plan with the carrying-edge requirements of those planned commands and with an empty fixtures table. This is not a full master fixture. Later P09 `project` and `losses` remain planned and are not executed by T01.

**Engineering decision ED-24.** Admission hashes the actual planned-inventory bytes and compares that digest with the independently held trusted inventory digest. A one-byte inventory change is a configuration refusal even when `request.edges` is rewritten to match the changed bytes. Real-mode `MachineRequest.edges` equals the trusted inventory digest, not a digest recomputed from possibly mutated inventory bytes.

**Engineering decision ED-25.** `generate(rule_document)` returns one schema record per bundle. That schema record is not a registry. Admission uses the accepted decoded rule `Document` and `registry_for(registries, "MachineRequest")`, which is `(registries["MachineRequest"],)`. The same handoff is used for `MachineReport`. `RegistryFault` from trusted configuration is a configuration refusal. No field of a decoded document is read until the value is exactly `Document`. Passing the bare generated schema record to `decode_document` is a configuration defect, not a malformed user request.

**Assignment 17 clarification 1 (C2 / ED-25).** `machine_sorter.generate` is an exported function. It has no `registry_for` attribute. The successful calls are `from machine_sorter.generate import registry_for`, `registries = machine_sorter.generate(rule_document)`, and `registry = registry_for(registries, bundle)`. `RegistryFault` is a returned record, not an Exception subclass. It is not caught as an exception. Return types are handled before field reads. `ConfigurationRefusal` is propagated through `run_machine`. Fixture containers generate only their actual bundles, not `MachineRequest` or `MachineReport`. Coordinator request and report schemas belong to the coordinator container. This is an interface transcription clarification. It is not a new API.

`MachineRequest` fields (§G.5.10): `fixtures` by SHA; `plan`; `requirements`; `edges` by SHA.

`P10.T.FixtureRef`: (`fixture_id`, `document_sha256`) PK. This table transcribes "fixture input documents (by SHA)". One `fixture_id` may name several documents. The fixture documents themselves stay outside the request.

`P10.T.StagePlan`: (`fixture_id`, `stage_id`) PK · `component` ID · `command` ID. One stage is one planned command. A project may have several commands. A full fixture M plan covers the master-example commands, not nine labels.

`P10.T.StageRequirement`: (`fixture_id`, `stage_id`, `requires_stage`, `edge_id`) PK · `mode` ENUM(`required`, `optional`).

`MachineRequest.edges` is the SHA-256 of the approved edge rule set. In current real mode that digest is the independently held trusted planned-inventory digest. In fixture mode it is the test-only rule-set digest.

### 5.1 StagePlan binding (CR-16, F-7, F-18; P10-D01; B1)

Before any invocation, for every `StagePlan` row and every `StageRequirement` row:

1. Decode the request with INFRA-01 against `registry_for(generate(rule_document), "MachineRequest")`. Require exact `Document` before any field read. Check exact fields and primary keys.
2. The planned `component` and `command` exist in the trusted planned architecture inventory.
3. The consumer stage named by `stage_id` exists in the same plan and the same `fixture_id`.
4. The producer stage named by `requires_stage` exists in the same plan and the same `fixture_id`.
5. `edge_id` exists in the approved edge set. Its producer component, command, and bundle match the producer stage. Its consumer component, command, and bundle match the planned consumer stage. The fixture identity matches.
6. The requirement mode equals the approved edge policy. A required edge cannot be marked optional.
7. Every applicable carrying edge of the planned command is present, including optional edges. Applicability is taken from the approved architecture and command, not from caller choice. I-16 is report aggregation, not a carrying DATA edge. BUNDLED is a manifest prerequisite. VERIFY is never scheduled as DATA.
8. Every required request field has every applicable contributor: a fixture document named by the request, or a `StageRequirement` whose producer is in the plan. One contributor is not enough when the architecture names several. A missing applicable field with no DATA edge is an input rejection. Duplicate contributors for the same field are an input rejection. An available O stage requires the `ORequest` fixture seed. `E-AO` carries token only. A missing O fixture is rejected before launch. It is not invented. SORT of `MachineRequest` validates shape. It does not by itself prove that a named contributor is available. Binding does.
9. One carrying edge has one producer for one consumer instance, matching G.6 and the `EdgeCheck` primary key (`fixture_id`, `edge_id`, `to_stage`). I-04 is one P02 producer. Two producer outputs are not assembled through one edge. If a later real fixture requires a shape outside that rule, the work stops for review.
10. A fixture contributor cannot substitute for a required real upstream published run.
11. Fixture field authorization matches the selected mode.
12. The requirement graph is a command-level DAG. The coordinator does not invent an order the graph forbids.

**Engineering decision ED-7.** A plan that fails binding is an input rejection. Coverage is the validated command-level graph.

**Engineering decision ED-14.** Deterministic schedule order is topological. When two ready stages have no DATA dependence, the tie order is ascending `fixture_id`, then ascending project number, then ascending `command`, then ascending `stage_id`. Multiple causes are recorded in that same stage order. `blocked_by` names the first producer in that order among the causes of the chosen schedule. Defect wins over mathematical absence. Among defects, `failed` is recorded before `routing-error` before `not-run` when classifying the consumer; the consumer schedule for any of those producer defects is `not-run`.

**Engineering decision ED-22.** Each carrying edge instance names exactly one producer stage. The `EdgeCheck` primary key is therefore unique.

## 6. Report contract (P10-D02; B4)

The governing result bundle is `MachineReport`: `stages`; `contributions`; `edges`; `status`; `assumptions`; `limitations`.

`P10.T.Stage` keeps the §G.5.10 columns. Conditional fields:

| Schedule | `run_id` | `execution` | `publication` | `blocked_by` | `reason` |
|---|---|---|---|---|---|
| `completed` | present | `ok` | `accepted` | absent | absent |
| `failed` | present | the sealed INFRA-02 status | `accepted` or `refused` | absent | present |
| `blocked` | absent | absent | absent | present | present |
| `not-run` | absent | absent | absent | present when a producer caused it; otherwise absent | present |
| `routing-error` | absent | absent | absent | absent | present |

A completed stage with an omitted optional input still records the note `optional input absent: blocked by <stage>`. The note is not `Stage.reason`.

`P10.T.EdgeCheck`: (`fixture_id`, `edge_id`, `to_stage`) PK · `from_run` · `outcome` · `to_run` only after the consumer was prepared and the edge was `routed` · `reason` when not `routed`.

`P10.T.EdgeCheckItem`: (`fixture_id`, `edge_id`, `to_stage`, `check`) PK · `check` ENUM(`X.V1`, `X.V2`, `X.V3`, `X.V4`, `version`, `units`, `assumptions`) · `passed` · `detail`. An unperformed check is recorded with `passed` false and `detail` `not-performed`. It is never reported as a pass.

`P10.T.Contribution` records outcomes only: (`fixture_id`, `to_stage`, `contribution_id`) PK · `source` ENUM(`edge`, `fixture`) · `edge_id` and `from_run` when the source is `edge` · `outcome` · `reason` when not `routed`. Direct fixture contributions have no `from_run` and create no `EdgeCheck`.

`P10.T.Assumption`: (`assumption_id`) PK · `statement`. Rows A1–A6 carry the full §F.4 statements.

`P10.T.Limitation`: (`limitation_id`) PK · `statement`. The report includes abstract model only, no audio, no narrative meaning, no RH claim, fixture mode is not real integration, and coordinator acceptance is not §F.8.

**Engineering decision ED-17.** The governing result-bundle list names `edges` as `EdgeCheck`. G.5.10 C also requires `EdgeCheckItem`. The report therefore includes engineering field `edge_items`. The optional-dependency table requires a stage note that is not `Stage.reason`. The report therefore includes engineering field `notes` of `P10.T.StageNote`. `MachineStatus` is one row; rule language requires a primary key, so the row uses `status_id` `machine`. `Contribution.records` is omitted because G.5.10 says outcomes only. These choices do not change a mathematical statement. Interface version `1` is not a wire schema version. The coordinator schema identity is `p10.coordinator.schema` `1.0.0`.

**Engineering decision ED-20.** Rule language 1.1.0 cannot express "blocked_by present only when a producer caused not-run". `Stage.blocked_by` and `EdgeCheck.to_run` are therefore wire-optional. Coordinator report admission enforces the stronger presence contract in the table above. This is not a CR-19 gap: the tables are expressible, and the stronger rule is coordinator-owned.

`contributions` records outcomes only. `assumptions` lists the full A1–A6 statements. `limitations` includes the abstract-model limits of §F.8 items 6–9, fixture-versus-real, and the current unavailability of integrated mathematical artifacts.

**Engineering decision ED-6.** Supplementary report evidence, identified independently of the governing schema: coordinator interface version `1`; mode; availability of each planned command; the trusted ledger-head digest and sequence after the run; fixture-process identities in fixture mode; prepare-attempt diagnostics of ED-15. These fields do not replace a §G.5.10 field. They are not a wire `schema_version`. They are not written into `MachineReport`.

The report is admitted only after every planned stage has a final schedule, the five counts match the stage rows, and the canonical document decodes and sorts. Report decode uses `registry_for(generate(rule_document), "MachineReport")` and requires exact `Document`. No fabricated row is reported. JSON `null` is never used. An omitted field is absent.

A configuration refusal, an input rejection, and a trust refusal are not `MachineReport` documents.

The pinned coordinator container identities are in [`CONTAINER.md`](CONTAINER.md). Test-only containers are distinct from approved mathematical containers.

## 7. Scheduling (B1)

Schedule values are exactly `completed`, `blocked`, `not-run`, `routing-error`, and `failed`. Scheduling status is not execution status.

For each stage in ED-14 order:

1. If the stage itself is unavailable or not-integrated, record own absence and continue. Do not evaluate prerequisites first.
2. If the stage is available, collect every requirement. A producer defect (`not-run`, `routing-error`, `failed`) makes the consumer `not-run`. Do not invent a route attempt for an absent producer.
3. For every eligible completed producer, evaluate the actual route. Record every eligible outcome before choosing the consumer schedule.
4. Any actual route defect wins over mathematical absence. A mixed case such as producer A schedule `blocked` and producer C completed with a failed X.V3 check is `routing-error`, not `blocked`.
5. Only after every eligible route is free of defect does a required mathematical block make the consumer `blocked`. A required producer whose schedule is already `blocked` is not routed. After the eligible routes are free of defect, that blocked producer makes the available consumer `blocked`. T04 therefore records C `blocked` by B after B is `blocked`.
6. Optional blocked inputs are omitted and noted. Optional defects stop the consumer.

Optional-dependency and required-dependency rules remain the §G.5.10 tables. Only legitimate mathematical non-existence lets a stage proceed without an input. Every defect stops its dependants.

A required edge may itself return `blocked` even though its producer completed (N-4, I-05). A mixed defect and absence is a defect. Every present eligible route is evaluated before the consumer schedule is chosen (T08).

## 8. Routing, sources, and blocked precedence (P10-D04; B1; B2)

Direct fixture contributions are not edges. They use a fixture `WriterContext` and `PresentSource` through accepted `assemble`. They have no `from_run` and they create no `EdgeCheck`. Fixture validation and contribution evidence are retained separately. When every edge is optional and absent, assemble uses only the eligible direct fixture input. Required data that is absent is a refusal.

For each carrying contribution of an eligible completed producer:

1. LOAD the published producer, or the verified fixture bytes, with the current trusted head.
2. Call `machine_sorter.route(producer_bytes, edge_id, source_context, rule_bytes, architecture_bytes, rules_sha256, architecture_sha256, caller)`.
3. Accept a route only when the result is `RouteOutcome` with `outcome` `routed`, empty `problems`, and empty `identity_only`, and every applicable edge check passes. `route.complete` is the first of those conditions. It is not proof of every G.6 predicate. The seven checks are recorded independently.
4. Any other result fails closed: `Rejection`, checker refusal, `unauthorized-reader`, `routing-error`, `routed` with problems or `identity_only`, or an unexpected type.
5. A `blocked` outcome is accepted only after producer identity and bytes are verified. Modified bytes or the wrong producer are `routing-error`, not a mathematical block (T10). Blocked status is judged on the actual output with the approved edge condition.
6. Record `EdgeCheck` after the final classification.
7. Never emit `to_run` for a blocked edge, an absent contribution, or an unsealed prepare. Never invent `from_run` when the producer is missing.

Every edge checks X.V1–X.V4, interface versions, units U1 and U2, and recorded assumptions, using approved rule maps and exact equality. The coordinator does not recompute, convert, or guess.

G.6 preconditions, recorded as trusted checks:

| Edge | Precondition evidence |
|---|---|
| I-01, I-02 | Fit status `fitted`; requested fit mode; I-02 is a different row from I-01 |
| I-03, I-04 | Same fixture; P03 SourceRefs are I-01/I-02 of that fixture; I-04 uses the same P02 run or runs as I-01/I-02 |
| I-05 | TerminalSpan status `valid`; otherwise the P05 stage is `blocked` |
| I-06 | One P04 producer; TerminalSpan and GroupSpan from that run; P07 computes Phase |
| I-07 | Curve `terminal_span` SourceRef equals the I-06 P04 row |
| I-08 | Row-units always; cycle-count only if M2 exists |
| I-09 | TerminalSpan status `valid` |
| I-10 | Same curve as I-07 |
| I-11 | Exact journey and episode rows |
| I-12 | Optional; field absent if M2 does not exist |
| I-13, I-14, I-20 | `n` equal |
| I-15 | Episode and Phase from the same fixture |
| I-17, I-18, I-19, I-21 | Same fixture and the named producer |
| I-16 | Report aggregation only |

Output SourceRefs are verified against the actual original source rows before publication is trusted or a row is forwarded. The accepted public `route` checks new edge SourceRefs. The coordinator therefore performs structural equality and identity checks permitted by AR-13 and G.6: typed source key, original run and digest, same fixture, versions, units, and assumptions. Direct fixture origin is preserved only for a direct fixture row. If a particular evidence item cannot be verified, the stage is refused. It is not called complete. `verify_sources` is not a public sorter operation and is not invented here.

If a copying or checking operation cannot be expressed with the accepted INFRA-03 API and rule language 1.1.0, the design stops and names that limit. It does not change INFRA-03.

## 9. Assemble, store, and invoke (P10-D03, P10-D05; B2)

`assemble` is called with `PresentSource` records of the original verified bytes and contexts, the required contributor ids, the four pinned-container arguments, and `StageContext(bundle, caller, command)`. Optional blocked inputs that were proven absent are omitted. Every other authorized fixture and routed context is retained. Accepted `assemble` returns `SortOutcome` with `accepted` true and `document_bytes`. It has no `complete` property. A `RouteOutcome` with `complete` is not a finished sorted request. Only an accepted `SortOutcome` with exact canonical bytes can enter STORE input. `waiting`, rejections, `identity_only`, a `RouteOutcome`, an exchange `Rejection`, and any non-accepted outcome stop the stage as `routing-error`.

`store("input", ...)` is called with keywords only: `fixture_or_edge_bytes`, `source_context`, `offered_bytes`, `section_root`, `rule_bytes`, `architecture_bytes`, `rules_sha256`, `architecture_sha256`, and `contributions` when there is more than one contributor. STORE rederives the request from the original producer or fixture bytes and contexts. `offered_bytes` is `assembled.document_bytes`, so a destination request offered as the original is refused (14C). A single edge writer remains `edge`. A fixture remains `fixture`. Multiple contributors use `assembled`. The return value is checked for type before status. Only a `StoreOutcome` with status `accepted` progresses.

Accepted input STORE returns `seq`, `sha256`, `size`, and `head`. It does not return `instance_id` or the bytes. The coordinator reads the verified ledger entry for that `seq`, takes the generated `instance_id`, then LOAD with the candidate head after the trust transaction of §10. The canonical bytes whose SHA-256 equals the STORE digest are the bytes later given to `prepare`.

`call_record` is called with the eleven call fields as keywords. It raises `CallerFault`. It does not return a fault value. The coordinator catches that exception. `call_digest(call)` is the digest supplied to `prepare`. `timeout_ms` is the trusted integer. `Runner.verify_artifact` findings are recorded. `prepare` and `execute` remain the authoritative launch checks.

**Engineering decision ED-15.** Prepare mapping:

- `CallerFault` before allocation: configuration or input refusal as the fault's cause requires. No `run_id`. No execute.
- `Prepared` with `invocation` `None`: the allocation id is consumed. `execute` is not called. The stage is `not-run` with reason `prepare-refused`. `Stage.run_id` is absent. No `EdgeCheck.to_run`. The consumed allocation id and numbered findings are retained in the ED-6 attempt diagnostic. No ten-status value is invented. No publication is invented.
- Sealed prepare, then `execute` returns a non-ok status, including `artifact-refused` after a sealed invocation: schedule `failed`, actual `run_id`, actual execution status, `publication` `refused`, with the note that publication was not attempted because execution was not `ok`. Non-ok results have no trusted output.
- Sealed `ok`, then output validation, provenance, or STORE refuses: schedule `failed`, execution `ok`, `publication` `refused`, actual `run_id`, reason present.

A preflight `verify_artifact` finding is recorded. It does not replace `prepare`. A preflight refusal is distinguishable from a sealed execution `artifact-refused`.

After `execute` returns `ok`, the coordinator reads the ordinary file `work_directory/output.json` named by the sealed invocation. `Result` has `work_directory`. It does not have an output-path field. The coordinator compares the file SHA-256 with `output_sha256`, verifies output SourceRefs against the original loaded rows, and only then calls:

```
store("output",
      runner=runner,
      result=result,
      offered_bytes=offered_bytes,
      expected_invocation=prepared.invocation,
      section_root=section_root,
      rule_bytes=rule_bytes,
      architecture_bytes=architecture_bytes,
      rules_sha256=rules_sha256,
      architecture_sha256=architecture_sha256)
```

STORE itself calls the accepted four-argument `publish`. The coordinator does not publish to the final section. STORE returns `Publication` evidence when publication is refused. When STORE accepts, it returns section metadata. The twenty-three comparison rows remain the runner publication evidence of that STORE call. Accepted output STORE does not expose those twenty-three rows. The coordinator does not invent a CSV that STORE did not return. No private runner snapshot is read.

A completed stage requires intact published bytes, accepted STORE, committed ledger read-back, verified provenance, and an advanced trusted head.

## 10. Trusted ledger-head lifecycle (P10-D06; B3; C4)

**Engineering decision ED-10.** Coordinator consumption requires `load` status `accepted` with the supplied trusted head. `chain-intact-unanchored` is refused.

**Engineering decision ED-18.** One common trust transaction is used for input STORE and output STORE, including a last-stage STORE. There is no later STORE that can mask a missing check. The last independently held head and sequence are the trust record.

**Engineering decision ED-27.** The coordinator owns one isolated section root and is the single writer. Pre-check and post-check verify that exclusive root. They do not claim protection against an uncontrolled concurrent writer.

Path admission runs before any ledger read, before STORE, and again on STORE refusal. The coordinator applies the accepted ordinary-file, ancestor, no-link, no-hard-link, and path checks to the section root, its ancestors, and the needed ledger and section files, and it checks lock absence. Trust is not parsed from a single head file. The coordinator uses the accepted ledger snapshot check that `store` and `load` already perform, and accepted `load`. Decode and load failures map to `TrustRefusal`. No new public sorter operation is invented.

**Assignment 17 clarification 2 (C4 / ED-18 / ED-27).** `verify_ledger_snapshot` returns a mapping, `None` on an invalid chain, or a path status string. It does not detect an orphan section or a lock by itself. `None` is interpreted as mismatch. The lock is checked explicitly before the ledger read. Current sequence and head are derived from the verified mapping. Sequence and head equality alone is not the stronger §10 requirement. Committed-section files are validated against ledger paths, lengths, and digests. Committed contributor siblings are validated against their references. Ordinary final files and ledger evidence in the exclusive root are enumerated. Unexpected or orphan final sections, entries, or siblings, an unable-to-verify state, and any ambiguous mutation after a refused STORE are `TrustRefusal`. Safe directory creation alone is not a successful section commit. Leftover temporary files or stale locks are untrusted. They are not reused, deleted, or repaired. Where a changed or unexplained file prevents establishing the prior intact state, the result is `TrustRefusal`. For accepted STORE the candidate full snapshot and exactly one append are verified, prefix, sequence, and head and the exact entry, writer, and identity are checked, LOAD is performed against the candidate head, and only then is the anchor persisted. An unanchored current head is not adopted. An unchanged ledger with an orphan final section is `TrustRefusal`, with no completed report and no subsequent invocation. Evidence is retained. Ordinary rejection with verified intact prior state remains ordinary. No change is made to the accepted sorter or runner.

Before STORE:

1. Admit the section paths. A link, hard link, special file, or unsafe path is `TrustRefusal`.
2. Take the accepted ledger snapshot. `ledger-busy` and `ledger-mismatch` are distinct outcomes. Either one that prevents verification is `TrustRefusal`.
3. If the trusted record is empty genesis, require that the snapshot is empty and that the section root has no unanchored chain.
4. Otherwise require that the current committed sequence and head equal the independently held sequence and head. A stale, unexpected, unanchored, or truncated store is refused. No write is attempted.

After every STORE, including a non-accepted result:

1. A non-accepted STORE result does not bypass trust verification. Accepted STORE can return `not-accepted` after a final-section hard link.
2. Re-verify the exclusive root, the snapshot, and the independently held sequence and head.
3. If that re-verification cannot establish the intact prior state, including an uncertain append, an orphan section or entry, an I/O exception, a busy ledger that prevents verification, or a head mismatch, return `TrustRefusal`. Emit no completed report. Launch no further invocation. Do not delete or repair evidence.
4. If the prior trusted state is intact, classify the ordinary routing or publication refusal.

After accepted STORE:

1. Read the exact ledger entry at the returned `seq` from the verified snapshot.
2. Require `seq` equal to previous sequence plus 1, entry hash equal to the returned head, `previous_entry_sha256` equal to the previous trusted head, or absent at genesis, and the expected bundle, ruleset, writer, content digest, size, and instance identity.
3. Verify the whole chain and the actual stored document with LOAD against the candidate returned head.
4. Distinguish the provisional candidate digest from the independently persisted anchor.
5. Use the verified canonical read-back bytes. No new sorter API is invented.
6. Advance and persist the external trust record only after the append, the read-back, and the actual evidence are verified. Then update the in-memory head and sequence. Subsequent LOAD uses that head. An unanchored current disk head is not adopted.

A committed file or entry followed by read-back failure, an unexpected tail, or failed anchor persistence stops trusted processing. STORE or publication acceptance is distinct from coordinator trust refusal. The library returns `TrustRefusal` with the preserved partial evidence. It does not emit a completed `MachineReport`. Scheduling does not continue after uncertain anchor integrity. An orphan or a stale lock is not deleted. A new head is not adopted.

LOAD with the four container arguments returns a `Document` in `StoreOutcome.document`. Canonical bytes are `document.canonical`. Other statuses fail closed: `hard-link`, `link-entry`, `special-file`, `not-accepted`, `section-modified`, `ledger-mismatch`, `section-unrecorded`, `ledger-busy`, `unsafe-path`, and an exchange `Rejection`.

Lifecycle summary:

1. Empty genesis: no ledger entries, and the trusted configuration records the empty-genesis marker.
2. Before any new STORE, verify the current committed ledger against the previously trusted sequence and head.
3. After every accepted input STORE and every accepted output STORE, verify the append and the read-back, then advance the in-memory anchor.
4. Persist that anchor as independently held progress evidence at each accepted boundary. The final `MachineReport` records the head. The independently held identity of that report is distinct from the report bytes.
5. The next LOAD uses the advanced head. An old head is refused (T17).
6. Restart uses the independently held head. A truncated ledger or a coherent unanchored replacement is refused. The coordinator does not adopt a new anchor (T18).
7. A crash after the file and before the ledger, or after the append and before anchor persistence, is not trusted. A stale lock is `ledger-busy` and is not removed (T19).
8. If a section is committed and read-back or anchor persistence fails, the stage is not `completed`, and no completed report is returned.

CR-17 backup destinations remain deferred. The logical contract is the independently held head. Test-only trusted-root policy is distinct from permanent backup destinations.

## 11. Fixture provenance (P10-D07)

G.1.4: a row copied from a published process output has origin `upstream`, with `source_run` and the output digest. A direct fixture input row has origin `fixture` and no `source_run`. The accepted sorter `route` generates origin `upstream`.

Fixture mode is bound in the trusted registry, the call manifest, the section evidence, and the report. A fixture section is not real upstream evidence, even when the digest and schema match. Fixture and real registries are not mixed. Real and fixture section roots are separate. A published output is not relabeled as a direct fixture input.

The registry supports several commands and versions per component. Mode binding is a trusted registry field, not a Boolean supplied by the process.

A fixture process is launched through the same runner and STORE path. A synthetic fixture artifact is not a real executable acceptance. Fixture processes themselves are later implementation. They are not mathematical substitutes.

## 12. MachineStatus (P10-D08)

Aggregate only after every stage has a final schedule.

- `incomplete` if any stage is `routing-error` or `failed`, or any stage is `not-run` because of a defect or unavailability.
- `complete-with-nonexistence` if nothing failed and some stage is `blocked`, or some completed stage omitted an optional input because of mathematical non-existence.
- `complete` if every stage completed and no optional input was omitted.

Optional absence is recorded separately from the schedule. N-11 with P07 `not-arrived` and P08 `incomplete`, and with every required and optional input routed, is scheduling status `complete` (T25). T26 uses the A→O fixture graph: optional `E-AO` absence with the O fixture seed is `complete-with-nonexistence`. The full A→B→C graph cannot express that optional absence, because absent A also blocks B and therefore C. T24 and T25 remain restricted scheduling-shape cases. T26b keeps N-11 payload incompleteness as a separate restricted test. These rows do not claim that a stub computed the N-4 or N-11 mathematics.

Test tiers (C3; ED-26):

| Tier | Cases | Claim |
|---|---|---|
| Fixture process integration | T01–T06, T08–T11, T13–T23, T27, T28, T05, T26 | Labeled fixture processes, actual routing, and assembled requests |
| Injected scheduler-state unit test | T07, T07b | A blocked A schedule injected into the scheduler. A is a root in the concrete graph, so this is not a valid real fixture run |
| Direct ASSEMBLE or stub fault injection | T12 | Conflict classification of two admitted contributors. Not a completed process integration |
| Restricted scheduling shape | T24, T25, T26b | Shape only. Not N-4 or N-11 mathematics |

T11 remains the early duplicate-binding refusal. T12 is not that refusal. T08 remains the actual completed-producer edge-precedence case.

A supported subset report names the planned commands. Subset `complete` is not full-machine `complete`. Counts use the actual planned commands.

## 13. Ownership of state

| State | Owner |
|---|---|
| Mathematical rows and mathematical non-existence | The producing component |
| Documents, fingerprints, rejections | INFRA-01 |
| Run identity, execution status, publication | INFRA-02 |
| Sections, ledger, routing outcomes | INFRA-03 |
| StagePlan, StageRequirement, schedule, EdgeCheck, MachineStatus, availability, mode, trusted ledger head | PROJECT-10 |
| Fixture bytes | The supplied fixture, identified by SHA-256 |

## 14. Protection

Unauthorized writer, stale output, malformed document, conflicting contributions, missing artifact, incompatible schema, duplicated data, stale evidence, and fixture masquerade fail closed. Nothing is overwritten. The coordinator does not search for an executable by name.

## 15. Restart and recovery

After a restart, INFRA-02 HMAC keys are not used. LOAD verifies SHA-256, the hash chain, and the independently held head. An interrupted STORE is `section-unrecorded`. Leftover temps are untrusted. A new machine execution uses new input instance ids and new `run_id` values. Earlier accepted sections stay byte-for-byte unchanged.

## 16. Fixture mode and real mode

Fixture data and fixture processes are visibly identified. A fixture `MachineReport` has mode `fixture` in the ED-6 evidence. Fixture completions do not update availability to `integrated` and do not satisfy §F.8.

Current real mode: no mathematical component is `integrated`. A real request records every planned mathematical stage `not-run`. `MachineStatus` is `incomplete`.

## 17. Progressive integration verification

The Author's permanent progressive integration verification system is adopted as a design proposal. The governing authority is §F.5, §F.6, §F.7, §F.8, and §G.6. The full proposal is [`PROGRESSIVE_VERIFICATION.md`](PROGRESSIVE_VERIFICATION.md). It is not implemented in this assignment.

## 18. Proposed module boundaries

**Engineering decision ED-8.** A later implementation, if authorized, uses: `config`, `registry`, `schedule`, `route_stage`, `invoke`, `report`, `recover`, and `verify`. No module imports `project01_ordered_units.core` for a machine run.

## 19. Acceptance conditions

| ID | Condition | Source |
|---|---|---|
| P10.V1 | Every completed stage has a published, intact result row | §G.5.10 E |
| P10.V2 | Every edge's EdgeCheck passed before its consumer ran | §G.5.10 E |
| P10.V3 | A non-existence result blocks dependants; it never becomes `failed` or a number | §G.5.10 E |
| P10.V4 | `blocked`, `not-run`, and `routing-error` stages have no `run_id`; EdgeCheck has `to_run` only after prepare | §G.5.10 E |
| P10.V5 | The report lists A1–A6 and the limitations | §G.5.10 E |
| P10.V6 | StagePlan coverage holds before invocation | CR-16; F-7; F-18 |
| P10.V7 | LOAD for consumption uses the trusted ledger head | CR-17; SS-6 |
| P10.V8 | An unavailable or not-integrated component is `not-run` with no `run_id` and no mathematical rows | V2 order; §G.5.10 |
| P10.V9 | Fixture mode cannot satisfy real integration or §F.8 | Assignment 16; §F.8 |
| P10.V10 | The coordinator performs no mathematical operation | §F.3; §G.5.10 G |
| P10.V11 | T01–T28 structural fields match the independently fixed cases, with the 16C T01 ten-position plan and the C3 realizable fixture cases | Assignment 16A; 16B; 16C |
| P10.V12 | Own unavailability is decided before prerequisite effects | B1; ED-12 |
| P10.V13 | Trust advances only after verified append and read-back | B3; ED-18 |
| P10.V14 | Planned command and edge identities match §G.4.3, §G.5.1–9, and §G.6; inventory bytes match the trusted digest | C1; ED-24 |
| P10.V15 | Request and report decode use `registry_for` and require exact `Document` | C2; ED-25 |
| P10.V16 | Path admission precedes any ledger read; a non-accepted STORE re-verifies prior state | C4; ED-18; ED-27 |
| P10.C1 | Documented interface, later demonstration, independent checks, limitations, review, Author acceptance | §C |
| P10.C2 | §F.8 remains the final abstract-machine gate | §F.8 |

## 20. Incompatibilities with current accepted infrastructure

1. §F.2.6 requires a frozen executable per project. V2 has authorized no executable. Real invocation is therefore unavailable.
2. PROJECT-01's accepted core is a library. In-process use is refused.
3. INFRA-03 had no PROJECT-10 container. This revision transcribes the coordinator container and a test-only graph. PROJECT-02 through PROJECT-09 containers remain untranscribed.
4. INFRA-02 `prepare` requires a call manifest entry and an artifact folder.
5. Historical §G.2 interface versions and original-machine manifests are not V2 artifacts.
6. Accepted STORE returns section metadata. The twenty-three publication comparisons are the runner `Publication` evidence of that STORE. The coordinator does not invent a second CSV.
7. Rule language cannot express every coordinator presence rule. ED-20 records that limit. It is not a CR-19 stop.

## 21. Engineering decisions

| ID | Decision |
|---|---|
| ED-1 | Directory `project10_integration/`; interface version `1` |
| ED-2 | One design package for the whole coordinator |
| ED-3 | Library `run_machine`; no CLI |
| ED-4 | Availability registry; planned inventory distinct from runtime artifacts |
| ED-5 | Trusted configuration contents; configuration refusal |
| ED-6 | Extra report evidence, labeled as engineering fields, outside `MachineReport` |
| ED-7 | Command-level DAG binding; failed binding is an input rejection |
| ED-8 | Module boundaries |
| ED-9 | Unavailability and not-integrated map to `not-run`, not `blocked` |
| ED-10 | Consumption requires anchored `accepted` LOAD |
| ED-11 | Fixture processes are a separate registry class |
| ED-12 | Own unavailability first; dependants of an eligible unavailable producer report `blocked_by` |
| ED-13 | Malformed request or plan is an input rejection |
| ED-14 | Deterministic tie order and multiple-cause order |
| ED-15 | Unsealed prepare is `not-run` `prepare-refused`, with a separate attempt diagnostic |
| ED-16 | Progressive verification entry points and permanent regression, design only |
| ED-17 | CR-18 transcription choices: `edge_items`, `notes`, `status_id`, `FixtureRef`, contribution outcomes only |
| ED-18 | Trust-integrity failure returns `TrustRefusal`; no completed report |
| ED-19 | T01 binding uses the planned inventory, not absent runtime containers |
| ED-20 | `blocked_by` and `to_run` are wire-optional; coordinator admission enforces presence |
| ED-22 | One producer per carrying edge and consumer instance |
| ED-23 | Unavailable-command binding uses the planned inventory; no fabricated fixture inputs |
| ED-24 | Planned-inventory bytes are verified against an independently held trusted digest |
| ED-25 | Registry handoff uses `generate` then `registry_for`; exact `Document` before field reads |
| ED-26 | Test tiers distinguish fixture-run, injected scheduler-state, ASSEMBLE fault injection, and restricted shape cases |
| ED-27 | Exclusive coordinator-owned section root and single writer |

## 22. What this design does not claim

It does not claim that PROJECT-10 is accepted or published. It does not claim §F.8. It does not claim that fixture M has been run. It does not claim that PROJECT-01 is integrated. Assignment 17 implements this approved design. Implementation acceptance remains a later independent review and the Author's acceptance.
