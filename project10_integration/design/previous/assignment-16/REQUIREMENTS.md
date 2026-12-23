# PROJECT-10 Integrated Coordinator — requirements

**Status: proposed design for Assignment 16. Awaiting ChatGPT's independent flowchart and the Author's design approval.** The Author authorized this design on 2026-12-22. No PROJECT-10 Python is written. This file does not authorize implementation, a command-line program, an executable, a commit, a push, PROJECT-01 restructuring, or PROJECT-02 through PROJECT-09.

`FLOWCHART.md` and `CONSISTENCY.md` are absent. ChatGPT writes the flowchart from the governing README, then the comparison.

The governing text is the original Mathematical Machine README, 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. Where §G and §F differ, §G governs. Quoted passages are in [`../../reference/PROJECT_10_GOVERNING_PASSAGES.md`](../../reference/PROJECT_10_GOVERNING_PASSAGES.md). The PROJECT-10 source row names 06 §§3–10 and 13–16 and the corrected study documents. Those sections are the mathematics the report must preserve. The coordinator does not recompute them.

## 1. Where this component sits

**Governing requirement (§C PROJECT-10; §F.3 PROJECT-10; §G.2; §G.5.10).** PROJECT-10 coordinates verified components. It contains no mathematics of its own. It does not wrap or reimplement a component's logic. Integration consumes documented interfaces.

**V2 engineering order, adopted 2026-12-17.** INFRA-03 is published and independently confirmed. Then PROJECT-10 is designed, and later implemented, verified, accepted, and published, as a completed Integrated Coordinator. Then PROJECT-01 is fitted to that architecture without changing its accepted mathematical core. Then PROJECT-02 through PROJECT-09 are developed one at a time, preserving their governing dependency order. Then final integrated verification. This order does not change the original README. The mathematical dependencies stay in force for real execution. Coordinator-first construction and fixture verification are not final real mathematical integration.

**Engineering decision ED-1.** The design files live in `project10_integration/design/`. The directory name is the name in §F.2.5. This proposal creates no Python package. The interface version of this component in this repository is the string `1`. That string is not the historical §G.2 row `1.0.0`, not the original machine's Stage 1 commit, and not a wire `format_version`.

**Engineering decision ED-2.** §G.2 records PROJECT-10 Stage 1 as accepted on the original machine. This repository specifies the whole coordinator in one design package. Historical Stage 1 and Stage 2 notes are history. They are not a V2 acceptance and not a reason to copy code.

## 2. Responsibility

| Mechanism | Responsibility | Boundary |
|---|---|---|
| PROJECT-10 | Schedule, invoke, route, record, report, restart | No mathematics. §F.3; §G.4.4.1 |
| INFRA-01 | Documents, exact numbers, canonical bytes, fingerprints, rejections | Used, not changed |
| INFRA-02 | Artifact check, isolated run, ten statuses, publication | Used, not changed |
| INFRA-03 | Check, tag, sort, route, assemble, store, load | Used, not changed. Scheduling stays in PROJECT-10 |
| PROJECT-01 through PROJECT-09 | Mathematical operations | Coordinator never substitutes its own computation |
| Fixtures | Supplied abstract inputs | Visibly identified. They are not accepted mathematical artifacts |

The public command named in §G.5.10 is `machine`. **Engineering decision ED-3.** This design specifies a library operation `run_machine`. There is no command-line program and no executable. §G.5.10 F says PROJECT-10 itself exits 0 with the report, unless its own trusted configuration is broken (exit 1). The library returns the report, or a configuration refusal. It does not exit the process.

## 3. What stays outside this design

- Accepted PROJECT-01 core, `machine_exchange/`, `machine_runner/`, and `machine_sorter/` stay unchanged. Their public interfaces are used.
- PROJECT-01 CLI, executable, packaging, and coordinator integration are not approved. The accepted core is not invoked in-process as a substitute for §F.2.6.
- PROJECT-02 through PROJECT-09 are not started. Their containers are not transcribed here.
- The PROJECT-10 rule container (CR-18) is specified here as tables. Its INFRA-03 rule-document transcription is a later reviewed artifact. This design does not invent a new kind of rule (CR-19).
- Audio, narrative meaning, Phase 2, a GUI, and a Riemann-hypothesis claim stay out of scope (§C; §F.8; 06 §§13–14).
- Backup destinations stay the Author's choice. This design records that a trusted ledger head is kept with the report and the later backup records (CR-17; SS-6). It does not choose a path.
- Historical original-machine executables, fingerprints, and Stage 1 code are not copied.

## 4. Current availability in this repository

**Engineering decision ED-4.** Availability is a coordinator registry, not a mathematical result.

| Position | Core in this repository | Real CLI / executable / integration | Coordinator treatment now |
|---|---|---|---|
| PROJECT-01 | Accepted mathematical core, published | Not approved | Real stage: `not-run`, reason `not-integrated`. No `run_id`. Fixture process may be used only in fixture mode |
| PROJECT-02 | Not started | Unavailable | Real stage: `not-run`, reason `unavailable`. No `run_id` |
| PROJECT-03 | Not started | Unavailable | Same as PROJECT-02 |
| PROJECT-04 | Not started | Unavailable | Same as PROJECT-02 |
| PROJECT-05 | Not started | Unavailable | Same as PROJECT-02 |
| PROJECT-06 | Not started | Unavailable | Same as PROJECT-02 |
| PROJECT-07 | Not started | Unavailable | Same as PROJECT-02 |
| PROJECT-08 | Not started | Unavailable | Same as PROJECT-02 |
| PROJECT-09 | Not started | Unavailable | Same as PROJECT-02 |
| INFRA-01, INFRA-02, INFRA-03 | Accepted and published | Libraries, not project executables | Used through their public interfaces |

An unavailable or not-integrated component produces no fabricated `run_id`, no fabricated mathematical rows, no mathematical acceptance, and no real downstream result. Dependants of a required unavailable stage are `not-run`. Unavailability is a defect relative to a complete machine, so `MachineStatus` is `incomplete`. It is not `blocked`. `blocked` is reserved for mathematical non-existence (§G.5.10; P10.V3).

## 5. Documents and trusted configuration

INFRA-01 provides every document. Format `machine_exchange` `1.0.0`. JSON `null` is never used. Rationals are canonical fraction strings.

INFRA-02 provides every real or fixture process. The accepted call is `call_record`, `Runner.verify_artifact`, `prepare`, `execute`, and `publish(result, offered, destination, expected_invocation)`. The ten statuses stay the runner's. Only `ok` with an intact sealed row is publishable.

INFRA-03 provides check, tag, sort, route, assemble, store, and load. The accepted `load` takes an optional `trusted_head`. The accepted `store` roles are `input` and `output`.

**Engineering decision ED-5.** Trusted configuration of one coordinator instance contains:

- the call manifest: for each approved artifact, component, command, exact path, artifact version, interface version, and manifest SHA-256 (§F.2.6 E-E);
- the availability registry of ED-4;
- approved rule-set bytes and architecture-reference bytes, with both trusted SHA-256 digests (F-17);
- the approved edge rule-set SHA named by `MachineRequest`;
- the section root, a forward-slash absolute path that already passes the runner's lexical check;
- the mode: `real` or `fixture`;
- the last trusted ledger-head digest, when one has been recorded.

Changing the call manifest is a reviewed change (E-E.3). The coordinator never searches for an executable by name (E-E.1).

A broken trusted configuration is a configuration refusal. No stage is scheduled. That is the §G.5.10 F case.

## 6. Request, plan, and report

`MachineRequest` (§G.5.10): fixture documents by SHA; `StagePlan`; `StageRequirement`; approved edge rule set by SHA.

`P10.T.StagePlan`: (`fixture_id`, `stage_id`) · `component` · `command`.

`P10.T.StageRequirement`: (`fixture_id`, `stage_id`, `requires_stage`, `edge_id`) · `mode` ENUM(`required`, `optional`).

`MachineReport`: `stages`; `contributions` (outcomes only); `edges` (`EdgeCheck`); `status` (`MachineStatus`); `assumptions`; `limitations`.

**Engineering decision ED-6.** The report also records: coordinator interface version; mode `real` or `fixture`; availability of each of the nine positions; the ledger-head digest after the run; and, for fixture mode, the fixture-process identities. Those extra fields do not replace a §G.5.10 field.

`MachineStatus.status` is `complete`, `complete-with-nonexistence`, or `incomplete`, with the five schedule counts (§G.5.10).

Every report lists assumptions A1 through A6 and the limitations (P10.V5; §F.4; §F.8 items 6–9).

## 7. Scheduling

OP.SCHEDULE is a topological order of `StagePlan` (§G.5.10 D). The §F.1.1 graph has no cycles. Every DATA edge goes from a lower to a higher project number (§G.3).

**Engineering decision ED-7.** A plan whose requirement edges are not a prefix of that graph is a configuration refusal. The coordinator does not invent an order that the graph forbids.

Schedule values are exactly `completed`, `blocked`, `not-run`, `routing-error`, and `failed`. Scheduling status is not execution status.

| Schedule | Meaning | `run_id` |
|---|---|---|
| `completed` | Ran and published | Present |
| `blocked` | A required input is a mathematical non-existence result | Absent |
| `not-run` | A requirement was `not-run`, `routing-error`, or `failed`; or the component is unavailable or not-integrated | Absent |
| `routing-error` | A required contribution failed to route, or request-level SORT failed, before any invocation | Absent |
| `failed` | Prepared and executed, with a non-ok execution status or a refused publication | Present |

Optional-dependency rules (§G.5.10):

| Optional dependency | Consumer | Report |
|---|---|---|
| `completed` | Runs, with the input included | Normal |
| `blocked` | Runs without that input; the field is absent | Note: optional input absent, blocked by that stage |
| `routing-error` | `not-run` | The defect stays visible |
| `failed` | `not-run` | The failure stays visible |
| `not-run` | `not-run` | |

Only legitimate mathematical non-existence lets a stage proceed without an input. Every defect stops its dependants.

Required-dependency rules: a required `blocked` requirement makes the stage `blocked`; a required `not-run`, `routing-error`, or `failed` requirement makes the stage `not-run`.

Examples from §G.5.10: P07 `journey` requires P04 (`required`) and P05 (`optional`). With N-4, P05 is `blocked`, and the journey still runs and reports `terminal-not-valid`. P08 `outcome` requires P07 (`required`) and P05 (`optional`). With N-11 it runs and reports `incomplete`. P06 requires P03 (`required`) and P04 (`optional`: terminal-count only if valid).

## 8. StagePlan binding (CR-16, F-7, F-18)

INFRA-03 checks rule-level coverage. Planned-stage coverage belongs to PROJECT-10.

Before any invocation, for every `StagePlan` row:

1. The component and command exist in the approved architecture reference.
2. Every required request field of that command has at least one contributor: a fixture document named by the request, or a `StageRequirement` edge whose producer stage is in the same plan.
3. Every `StageRequirement.edge_id` exists in the approved edge rule set, and its consumer command matches the planned stage.
4. A required field with no contributor is `routing-error` for that stage. No `run_id` is allocated.

A fixture contribution and an edge contribution for the same field are both allowed only when assembly accepts them. A conflict is `contribution-conflict`, reported as `routing-error`. Nothing is overwritten.

## 9. Invocation and data flow

For one planned stage that is eligible to run:

1. LOAD each published producer section with the trusted ledger head (CR-17). An unanchored load is not used for coordinator consumption.
2. ROUTE each carrying edge from the verified producer bytes. Outcomes are `routed`, `blocked`, or `routing-error` (§G.4.4.5).
3. CHECK-EDGE: X.V1 through X.V4, interface versions, units U1 and U2, and recorded assumptions (§G.6). A failed check is `routing-error`. Non-existence propagates as `blocked`, never as a number.
4. ASSEMBLE the authorized contributions. Each WriterContext is authorized separately.
5. STORE the assembled request as an input section. Writer kind `assembled`, or `fixture` when the only contributor is a fixture.
6. In `real` mode, the component must be `integrated`. Otherwise the stage is `not-run` and no process starts.
7. In `fixture` mode, the registered process must be marked fixture. A fixture process is refused in `real` mode.
8. `verify_artifact`, then `prepare`, then `execute`. A `prepare` that does not seal is `failed` only if a `run_id` was allocated; a caller fault before allocation is a configuration or request refusal and allocates nothing.
9. STORE the output section from the sealed result. Publication uses the accepted four-argument `publish`.
10. Record `EdgeCheck.to_run` only after the consumer was prepared (P10.V4).

The coordinator never reads an output file that existed before the run started (§F.2.6 E-B.2). Stale output is the runner status `stale-output`, schedule `failed`.

OP.BUILD-INPUT copies published rows and adds SourceRef (§G.5.10 D; AR-7). In this architecture the copy is INFRA-03 ROUTE and ASSEMBLE. The coordinator does not recompute a copied value.

## 10. Ownership of state

| State | Owner |
|---|---|
| Mathematical rows and mathematical non-existence | The producing component |
| Documents, fingerprints, rejections | INFRA-01 |
| Run identity, execution status, publication | INFRA-02 |
| Sections, ledger, routing outcomes | INFRA-03 |
| StagePlan, StageRequirement, schedule, EdgeCheck, MachineStatus, availability, mode, trusted ledger head | PROJECT-10 |
| Fixture bytes | The supplied fixture, identified by SHA-256 |

The coordinator does not keep a mathematical cache that could replace a published section.

## 11. Protection

| Threat | Response |
|---|---|
| Unauthorized writer | INFRA-03 `unauthorized-writer`. Stage `routing-error` or `failed` according to whether invocation had started |
| Stale output | Runner `stale-output`. Schedule `failed` |
| Malformed document | INFRA-01 `Rejection`, or runner `invalid-output` / `input-error` |
| Conflicting contributions | `contribution-conflict`. No overwrite |
| Missing artifact or hash mismatch | Runner findings, status `artifact-refused`. Schedule `failed` if prepared; otherwise configuration refusal if the manifest itself is broken |
| Incompatible schema | Exchange rejection or sorter rejection. `routing-error` before invocation |
| Duplicated data | Sorter `duplicate` or `conflict` |
| Stale evidence | LOAD `section-modified`, `ledger-mismatch`, `section-unrecorded`, or `chain-intact-unanchored`. The bytes are not used |
| Fixture masquerading as a real artifact | Refused. Fixture identity is required in fixture mode and forbidden in real mode |

## 12. Restart and recovery

After a restart, INFRA-02 HMAC keys are not used for saved sections (§G.4.4.13). LOAD verifies SHA-256, the hash chain, and the trusted head recorded in the previous `MachineReport` (SS-6; CR-17).

An interrupted STORE that left a final file without a ledger entry is `section-unrecorded`. That instance is not reused. A new run is required. Leftover temps are untrusted. A stale lock is `ledger-busy` and is not broken automatically.

A new machine execution uses new input instance ids and new `run_id` values. Earlier accepted sections stay byte-for-byte unchanged.

Without a trusted head, LOAD may report `chain-intact-unanchored`. The coordinator does not consume that result. The report states the truncation limit.

## 13. Fixture mode

Fixture data and fixture processes are visibly identified, deterministic in their mathematical or stub outputs, and incapable of satisfying final real integration acceptance.

A fixture `MachineReport` has mode `fixture`. Its completed stages are fixture completions. They are not accepted mathematical artifacts. They do not update the availability registry to `integrated`.

A complete synthetic fixture chain may exercise every schedule path, including N-4 blocked, optional absence, routing-error, and failed. That chain is coordinator verification. It is not §F.8.

## 14. Real mode on the current repository

No mathematical component is `integrated`. A real `machine` request therefore records every planned mathematical stage `not-run`, with no `run_id` and no mathematical rows. `MachineStatus` is `incomplete`. Assumptions and limitations are still listed. This is the honest current result. It is not a defect in INFRA-01, INFRA-02, or INFRA-03.

## 15. Proposed module boundaries

**Engineering decision ED-8.** A later implementation, if authorized, uses these modules and no others unless a reviewed change adds one:

| Module | Role |
|---|---|
| `config` | Trusted configuration and configuration refusal |
| `registry` | Availability, call manifest, fixture identities |
| `schedule` | StagePlan order, StagePlan binding, requirement evaluation |
| `route_stage` | LOAD, ROUTE, CHECK-EDGE, ASSEMBLE, STORE input |
| `invoke` | verify_artifact, prepare, execute, STORE output |
| `report` | MachineReport, assumptions, limitations, ledger head |
| `recover` | Restart LOAD with the trusted head |

No module imports `project01_ordered_units.core` for a machine run.

## 16. Acceptance conditions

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
| P10.C1 | Documented interface, later demonstration, independent checks, limitations, review, Author acceptance | §C |
| P10.C2 | §F.8 remains the final abstract-machine gate, after all ten components and their artifacts | §F.8 |

## 17. Incompatibilities with current accepted infrastructure

These are recorded. They are not repaired by changing an accepted package.

1. §F.2.6 requires a frozen executable per project. V2 has authorized no executable. Real invocation is therefore unavailable.
2. PROJECT-01's accepted core is a library. Using it in-process would skip the accepted runner, sorter, and section store. That path is refused.
3. INFRA-03 has no PROJECT-10 container and no PROJECT-02 through PROJECT-09 containers. Fixture verification of routing needs test-only rule sets that copy README columns (F-16), or later approved containers. This design does not write those rule documents.
4. INFRA-02 `prepare` requires a call manifest entry and an artifact folder. A missing artifact is a runner refusal, not a coordinator invention of success.
5. Historical §G.2 interface versions `1.0.0` and original-machine manifests are not V2 artifacts.

## 18. Engineering decisions

| ID | Decision |
|---|---|
| ED-1 | Directory `project10_integration/`; interface version `1` |
| ED-2 | One design package for the whole coordinator |
| ED-3 | Library `run_machine`; no CLI; configuration refusal returned as data |
| ED-4 | Availability registry and the four treatments in §4 |
| ED-5 | Trusted configuration contents |
| ED-6 | Extra report fields for mode, availability, ledger head, fixture identities |
| ED-7 | A plan that violates the dependency graph is a configuration refusal |
| ED-8 | Module boundaries in §15 |
| ED-9 | Unavailability and not-integrated map to `not-run`, not `blocked` |
| ED-10 | Coordinator consumption refuses `chain-intact-unanchored` |
| ED-11 | Fixture processes are a separate registry class and are refused in real mode |

## 19. Ambiguities

No mathematical ambiguity is left open. The original README settles scheduling, non-existence, and the coordinator's lack of mathematics.

The V2 order versus §F.0's original sequence is an Author-adopted engineering amendment. It is labeled as such. It is not a new mathematical reading.

CR-18 remains a later transcription of the tables in §G.5.10. Leaving that transcription unwritten in this assignment is a sequencing choice, not an unresolved mathematical point.

## 20. What this design does not claim

It does not claim that PROJECT-10 is implemented, accepted, or published. It does not claim §F.8. It does not claim that fixture M has been run in this repository. It does not claim that PROJECT-01 is integrated. A later implementation needs the Author's approval of this design package, including ChatGPT's flowchart and the consistency comparison.
