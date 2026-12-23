# PROJECT-10 Integrated Coordinator — requirements

**Status: proposed design revision for Assignment 16A. Awaiting ChatGPT's independent design review and the Author's design approval.** The Author authorized Assignment 16A on 2026-12-22. No PROJECT-10 Python is written. This file does not authorize implementation, a command-line program, an executable, a commit, a push, PROJECT-01 restructuring, or PROJECT-02 through PROJECT-09.

The Assignment 16 originals are preserved in [`previous/assignment-16/`](previous/assignment-16/). ChatGPT's independent flowchart is [`FLOWCHART.md`](FLOWCHART.md). The original chart bytes are unchanged. Revision notes are appended after those bytes. ChatGPT's consistency review is [`CONSISTENCY.md`](CONSISTENCY.md). The original review bytes are unchanged. Assignment 16A resolution notes are appended after those bytes. ChatGPT's independently fixed cases are [`INDEPENDENT_EXPECTATIONS.md`](INDEPENDENT_EXPECTATIONS.md).

The governing text is the original Mathematical Machine README, 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. Where §G and §F differ, §G governs. Quoted passages are in [`../../reference/PROJECT_10_GOVERNING_PASSAGES.md`](../../reference/PROJECT_10_GOVERNING_PASSAGES.md). The PROJECT-10 source row names 06 §§3–10 and 13–16. The coordinator does not recompute them.

Where an Assignment 16 sentence and this revision differ, this revision governs.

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

**Engineering decision ED-3.** This design specifies a library operation `run_machine`. There is no command-line program and no executable. §G.5.10 F says PROJECT-10 itself exits 0 with the report, unless its own trusted configuration is broken (exit 1). The library returns a `MachineReport`, an input rejection, or a configuration refusal. It does not exit the process.

## 3. What stays outside this design

- Accepted PROJECT-01 core, `machine_exchange/`, `machine_runner/`, and `machine_sorter/` stay unchanged.
- PROJECT-01 CLI, executable, packaging, and coordinator integration are not approved. The accepted core is not invoked in-process.
- PROJECT-02 through PROJECT-09 are not started. Their containers are not transcribed here.
- CR-18 transcription of the PROJECT-10 container is a later reviewed design-only deliverable. It must be fixed before production Python. This design does not invent a new kind of rule (CR-19). If a needed structure is outside rule language 1.1.0, the design stops and names CR-19.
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

**Engineering decision ED-12.** For a bound plan whose stages are all unavailable or not-integrated, each such stage reports its own absence: `unavailable` or `not-integrated`. A later stage is not rewritten as `blocked_by` an earlier unavailable stage when the later stage is itself unavailable. After a stage that would have been eligible except for an upstream defect, the consumer is `not-run` with `blocked_by` that producer. T01 uses own-absence reasons. T02 uses `blocked_by` for C after B is unavailable.

## 5. Admission: configuration, request, and plan

Trusted configuration of one coordinator instance contains:

- the planned architecture inventory: every approved component, command, request bundle, and result bundle;
- the call manifest: for each approved artifact, component, command, exact path, artifact version, interface version, and manifest SHA-256 (§F.2.6 E-E);
- the availability registry of ED-4, with mode binding;
- approved rule-set bytes and architecture-reference bytes, with both trusted SHA-256 digests (F-17);
- the approved edge rule-set SHA named by `MachineRequest`;
- the section root, a forward-slash absolute path that already passes the runner's lexical check;
- `timeout_ms`, an integer from 1 through 86400000;
- the runner success registry and approved roots;
- the mode: `real` or `fixture`;
- the independently held trusted ledger head, or the empty-genesis marker when the section root has no ledger.

**Engineering decision ED-5.** A missing or broken trusted field is a configuration refusal. No stage is scheduled. No `run_id` is allocated. The library returns the refusal. A later CLI, if authorized, would exit 1.

**Engineering decision ED-13.** A malformed `MachineRequest`, including a bad fixture SHA, an unknown user-requested command or edge, a duplicate primary key, a missing producer stage, a downgraded required mode, or a plan that is not a command-level DAG subset of §F.1.1 / §G.3 / §G.6, is an input rejection. No stage is scheduled. This is distinct from a configuration refusal (C1; §G.4.3).

`MachineRequest` fields (§G.5.10): `fixtures` by SHA; `plan`; `requirements`; `edges` by SHA.

`P10.T.StagePlan`: (`fixture_id`, `stage_id`) PK · `component` · `command`. One stage is one planned command. A project may have several commands. A full fixture M plan covers the master-example commands, not nine labels.

`P10.T.StageRequirement`: (`fixture_id`, `stage_id`, `requires_stage`, `edge_id`) PK · `mode` ENUM(`required`, `optional`).

### 5.1 StagePlan binding (CR-16, F-7, F-18; P10-D01)

Before any invocation, for every `StagePlan` row and every `StageRequirement` row:

1. Decode the request with INFRA-01. Check exact fields and primary keys.
2. The planned `component` and `command` exist in the trusted planned architecture inventory.
3. The producer stage named by `requires_stage` exists in the same plan and the same `fixture_id`.
4. `edge_id` exists in the approved edge set. Its producer component, command, and bundle match the producer stage. Its consumer command and bundle match the planned stage. The fixture identity matches.
5. The requirement mode equals the approved edge policy. A required edge cannot be marked optional.
6. Every applicable carrying edge of the planned command is present, including optional edges. I-16 is report aggregation, not a carrying DATA edge. BUNDLED is a manifest prerequisite. VERIFY is never scheduled as DATA.
7. Every required request field has every applicable contributor: a fixture document named by the request, or a `StageRequirement` whose producer is in the plan. One contributor is not enough when the architecture names several.
8. Fixture field authorization matches the selected mode.
9. The requirement graph is a command-level DAG. The coordinator does not invent an order the graph forbids.

**Engineering decision ED-7.** A plan that fails binding is an input rejection. The earlier Assignment 16 wording that used a numeric prefix is withdrawn. Coverage is the validated command-level graph.

**Engineering decision ED-14.** Deterministic schedule order is topological. When two ready stages have no DATA dependence, the tie order is ascending `fixture_id`, then ascending project number, then ascending `command`, then ascending `stage_id`. Multiple causes are recorded in that same stage order. Defect wins over mathematical absence. Among defects, `failed` is recorded before `routing-error` before `not-run` when classifying the consumer; the consumer schedule for any of those producer defects is `not-run`.

## 6. Report contract (P10-D02)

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

`contributions` records outcomes only. `assumptions` lists the full A1–A6 statements. `limitations` includes the abstract-model limits of §F.8 items 6–9, fixture-versus-real, and the current unavailability of integrated mathematical artifacts.

**Engineering decision ED-6.** Supplementary report evidence, identified independently of the governing schema: coordinator interface version `1`; mode; availability of each planned command; the trusted ledger-head digest after the run; fixture-process identities in fixture mode; prepare-attempt diagnostics of ED-15. These fields do not replace a §G.5.10 field. They are not a wire `schema_version`.

The report is admitted only after every planned stage has a final schedule, the five counts match the stage rows, and the canonical document decodes. No fabricated row is reported. JSON `null` is never used. An omitted field is absent.

CR-18 transcription remains a reviewed deliverable before wire or report implementation acceptance. Test-only containers are pinned by identity in `EXPECTED_RESULTS.md` and are distinct from approved mathematical containers.

## 7. Scheduling

Schedule values are exactly `completed`, `blocked`, `not-run`, `routing-error`, and `failed`. Scheduling status is not execution status.

Optional-dependency and required-dependency rules remain the §G.5.10 tables. Only legitimate mathematical non-existence lets a stage proceed without an input. Every defect stops its dependants.

A required edge may itself return `blocked` even though its producer completed (N-4, I-05). A mixed defect and absence is a defect. Every present eligible route is evaluated before the consumer schedule is chosen (T08).

## 8. Routing, sources, and blocked precedence (P10-D04)

For each carrying contribution:

1. LOAD the published producer, or the verified fixture bytes, with the current trusted head.
2. Call `machine_sorter.route(producer_bytes, edge_id, source_context, rule_bytes, architecture_bytes, rules_sha256, architecture_sha256, caller)`.
3. Accept a route only when the result is `RouteOutcome` with `outcome` `routed`, empty `problems`, and empty `identity_only`, and every applicable edge check passes. `route.complete` is that condition.
4. Any other result fails closed: `Rejection`, checker refusal, `unauthorized-reader`, `routing-error`, `routed` with problems or `identity_only`, or an unexpected type.
5. A `blocked` outcome is accepted only after producer identity and bytes are verified. Modified bytes or the wrong producer are `routing-error`, not a mathematical block (T10).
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

Output SourceRefs are verified against the actual original source rows before publication is trusted or a row is forwarded.

If a copying or checking operation cannot be expressed with the accepted INFRA-03 API and rule language 1.1.0, the design stops and names that limit. It does not change INFRA-03.

## 9. Assemble, store, and invoke (P10-D03, P10-D05)

`assemble` is called with `PresentSource` records of the original verified bytes and contexts, the required contributor ids, the four pinned-container arguments, and `StageContext(bundle, caller, command)`. Optional blocked inputs that were proven absent are omitted. Every other authorized fixture and routed context is retained. `waiting`, rejections, `identity_only`, and any non-accepted outcome stop the stage as `routing-error`.

`store("input", ...)` rederives the request from the original producer or fixture bytes and contexts. A destination request offered as the original is refused (14C). A single edge writer remains `edge`. A fixture remains `fixture`. Multiple contributors use `assembled`. Only `accepted` progresses.

Accepted input STORE returns `seq`, `sha256`, `size`, and `head`. It does not return `instance_id` or the bytes. The coordinator reads the verified ledger entry for that `seq`, takes the generated `instance_id`, then LOAD with the trusted head. The canonical bytes whose SHA-256 equals the STORE digest are the bytes later given to `prepare`.

`call_record` uses the eleven call fields. `call_digest(call)` is the digest supplied to `prepare`. `timeout_ms` is the trusted integer. `Runner.verify_artifact` findings are recorded. `prepare` and `execute` remain the authoritative launch checks.

**Engineering decision ED-15.** Prepare mapping, proposed for Author approval:

- `CallerFault` before allocation: configuration or input refusal as the fault's cause requires. No `run_id`. No execute.
- `Prepared` with `invocation` `None`: the allocation id is consumed. `execute` is not called. The stage is `not-run` with reason `prepare-refused`. `Stage.run_id` is absent. No `EdgeCheck.to_run`. The consumed allocation id and numbered findings are retained in the ED-6 attempt diagnostic. No ten-status value is invented. No publication is invented.
- Sealed prepare, then `execute` returns a non-ok status, including `artifact-refused` after a sealed invocation: schedule `failed`, actual `run_id`, actual execution status, `publication` `refused`, with the note that publication was not attempted because execution was not `ok`.
- Sealed `ok`, then output validation or STORE refuses: schedule `failed`, execution `ok`, `publication` `refused`.

A preflight `verify_artifact` finding is recorded. It does not replace `prepare`. A preflight refusal is distinguishable from a sealed execution `artifact-refused`.

After `execute` returns `ok`, the coordinator reads the ordinary output file named by the sealed result, compares its SHA-256 with `output_sha256`, and only then calls `store("output", runner, result, offered_bytes, expected_invocation, section_root, ...)`. STORE itself calls the accepted four-argument `publish`. The coordinator does not publish to the final section. STORE returns `Publication` evidence when publication is refused. When STORE accepts, it returns section metadata. The twenty-three comparison rows remain the runner publication evidence of that STORE call. The coordinator does not invent a CSV that STORE did not return.

A completed stage requires intact published bytes, accepted STORE, committed ledger read-back, and an advanced trusted head.

## 10. Trusted ledger-head lifecycle (P10-D06)

**Engineering decision ED-10.** Coordinator consumption requires `load` status `accepted` with the supplied trusted head. `chain-intact-unanchored` is refused.

Lifecycle:

1. Empty genesis: no ledger entries, and the trusted configuration records the empty-genesis marker.
2. Before any new STORE, read the current head and require that it equals the in-memory trusted head, or empty genesis.
3. After every accepted input STORE and every accepted output STORE, require that the returned `head` extends the previous trusted head, then advance the in-memory anchor.
4. Persist that anchor as independently held progress evidence at each accepted boundary. The final `MachineReport` records the head. The independently held identity of that report is distinct from the report bytes.
5. The next LOAD uses the advanced head. An old head is refused (T17).
6. Restart uses the independently held head. A truncated ledger or a coherent unanchored replacement is refused. The coordinator does not adopt a new anchor (T18).
7. A crash after the file and before the ledger, or after the append and before anchor persistence, is not trusted. A stale lock is `ledger-busy` and is not removed (T19).
8. If a section is committed and read-back or anchor persistence fails, the stage is not `completed`.

LOAD with the four container arguments returns a `Document` in `StoreOutcome.document`. Canonical bytes are `document.canonical`. Other statuses fail closed: `hard-link`, `link-entry`, `special-file`, `not-accepted`, `section-modified`, `ledger-mismatch`, `section-unrecorded`, `ledger-busy`, `unsafe-path`, and an exchange `Rejection`.

One coordinator instance owns one section root and serializes STORE. CR-17 backup destinations remain deferred. The logical contract is the independently held head.

## 11. Fixture provenance (P10-D07)

G.1.4: a row copied from a published process output has origin `upstream`, with `source_run` and the output digest. A direct fixture input row has origin `fixture` and no `source_run`. The accepted sorter `route` generates origin `upstream`.

Fixture mode is bound in the trusted registry, the call manifest, the section evidence, and the report. A fixture section is not real upstream evidence, even when the digest and schema match. Fixture and real registries are not mixed. A published output is not relabeled as a direct fixture input.

The registry supports several commands and versions per component. Mode binding is a trusted registry field, not a Boolean supplied by the process.

A fixture process is launched through the same runner and STORE path. A synthetic fixture artifact is not a real executable acceptance.

## 12. MachineStatus (P10-D08)

Aggregate only after every stage has a final schedule.

- `incomplete` if any stage is `routing-error` or `failed`, or any stage is `not-run` because of a defect or unavailability.
- `complete-with-nonexistence` if nothing failed and some stage is `blocked`, or some completed stage omitted an optional input because of mathematical non-existence.
- `complete` if every stage completed and no optional input was omitted.

Optional absence is recorded separately from the schedule. N-11 with P07 `not-arrived` and P08 `incomplete`, and with every required and optional input routed, is scheduling status `complete` (T25). The same payloads with a legitimate optional P05 absence are `complete-with-nonexistence` (T26).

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

Fixture data and fixture processes are visibly identified. A fixture `MachineReport` has mode `fixture`. Fixture completions do not update availability to `integrated` and do not satisfy §F.8.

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
| P10.V11 | T01–T28 structural fields match the independently fixed cases | Assignment 16A |
| P10.C1 | Documented interface, later demonstration, independent checks, limitations, review, Author acceptance | §C |
| P10.C2 | §F.8 remains the final abstract-machine gate | §F.8 |

## 20. Incompatibilities with current accepted infrastructure

1. §F.2.6 requires a frozen executable per project. V2 has authorized no executable. Real invocation is therefore unavailable.
2. PROJECT-01's accepted core is a library. In-process use is refused.
3. INFRA-03 has no PROJECT-10 container and no PROJECT-02 through PROJECT-09 containers. Test-only rule sets copy README columns (F-16). Canonical test-only bytes must pass accepted `check` before implementation.
4. INFRA-02 `prepare` requires a call manifest entry and an artifact folder.
5. Historical §G.2 interface versions and original-machine manifests are not V2 artifacts.
6. Accepted STORE returns section metadata. The twenty-three publication comparisons are the runner `Publication` evidence of that STORE. The coordinator does not invent a second CSV.

## 21. Engineering decisions

| ID | Decision |
|---|---|
| ED-1 | Directory `project10_integration/`; interface version `1` |
| ED-2 | One design package for the whole coordinator |
| ED-3 | Library `run_machine`; no CLI |
| ED-4 | Availability registry; planned inventory distinct from runtime artifacts |
| ED-5 | Trusted configuration contents; configuration refusal |
| ED-6 | Extra report evidence, labeled as engineering fields |
| ED-7 | Command-level DAG binding; failed binding is an input rejection |
| ED-8 | Module boundaries |
| ED-9 | Unavailability and not-integrated map to `not-run`, not `blocked` |
| ED-10 | Consumption requires anchored `accepted` LOAD |
| ED-11 | Fixture processes are a separate registry class |
| ED-12 | All-unavailable stages report own absence; dependants of an eligible failed producer report `blocked_by` |
| ED-13 | Malformed request or plan is an input rejection |
| ED-14 | Deterministic tie order and multiple-cause order |
| ED-15 | Unsealed prepare is `not-run` `prepare-refused`, with a separate attempt diagnostic |
| ED-16 | Progressive verification entry points and permanent regression, design only |

## 22. What this design does not claim

It does not claim that PROJECT-10 is implemented, accepted, or published. It does not claim §F.8. It does not claim that fixture M has been run. It does not claim that PROJECT-01 is integrated. A later implementation needs the Author's approval of this design package.
