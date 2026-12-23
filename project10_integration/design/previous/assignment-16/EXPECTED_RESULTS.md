# PROJECT-10 Integrated Coordinator — expected results

**Status: proposed second construction for Assignment 16.** These rows are derived from the governing README, from `REQUIREMENTS.md`, and from the current availability of this repository. They are fixed before any PROJECT-10 Python. They are not to be revised to match a later program. ChatGPT independently fixes expectations during review.

There is no PROJECT-10 implementation. The implementation suite is not run. That absence is not a pass.

A fixture row is coordinator verification. It is not a mathematical result of PROJECT-01 through PROJECT-09, and it is not §F.8 acceptance.

Where a cell is not stated in the README, this file does not invent a mathematical value. Master-example numbers remain the component contracts in §F.5.2 and §G.7.2. The coordinator reports those values only after the producing component has published them.

## 1. Acceptance matrix

| Gate | What it accepts | What it does not accept |
|---|---|---|
| Coordinator design | This package, after ChatGPT's flowchart, consistency comparison, and the Author's approval | Implementation, fixtures as mathematics, §F.8 |
| Coordinator implementation with fixtures | Schedule, routing, refusal, recovery, and fixture identity on labeled fixture processes | Real PROJECT-01 integration; any PROJECT-02 through PROJECT-09 result |
| Real PROJECT-01 integration | Accepted PROJECT-01 artifact invoked through the coordinator, core mathematics unchanged | PROJECT-02 through PROJECT-09; §F.8 |
| Subsequent real components | Each later project, after its own acceptance, invoked in dependency order | Skipping a dependency; fabricating a missing component |
| Final integrated machine | §F.8 items 1 through 9 | Coordinator-only acceptance; fixture reports |

## 2. Current real mode, no integrated mathematical component

Request: a plan that names all nine mathematical positions, real mode, current V2 registry.

| Stage | Schedule | `run_id` | Mathematical rows |
|---|---|---|---|
| PROJECT-01 | `not-run`, reason `not-integrated` | absent | none |
| PROJECT-02 | `not-run`, reason `unavailable` | absent | none |
| PROJECT-03 | `not-run`, reason `unavailable` | absent | none |
| PROJECT-04 | `not-run`, reason `unavailable` | absent | none |
| PROJECT-05 | `not-run`, reason `unavailable` | absent | none |
| PROJECT-06 | `not-run`, reason `unavailable` | absent | none |
| PROJECT-07 | `not-run`, reason `unavailable` | absent | none |
| PROJECT-08 | `not-run`, reason `unavailable` | absent | none |
| PROJECT-09 | `not-run`, reason `unavailable` | absent | none |

`MachineStatus.status` = `incomplete`. Counts: completed 0, blocked 0, not_run 9, routing_error 0, failed 0, for a nine-stage plan. Assumptions A1–A6 and the limitations are listed. No EdgeCheck has a `to_run`.

A supported subset cannot occur in real mode until the corresponding artifacts are integrated. Naming PROJECT-02 in a real plan while it is unavailable is still `not-run`.

## 3. No available components, fixture mode with an empty fixture registry

Every planned stage is `not-run`, reason `no fixture process registered`. No `run_id`. Status `incomplete`. The coordinator does not invent a stub.

## 4. Complete synthetic fixture chain

Mode `fixture`. Every planned stage has a labeled fixture process whose published bytes are the independently fixed fixture outputs for that command. The chain is visibly fixture. Expected schedule: every stage `completed`, every EdgeCheck `routed` and passed, status `complete`. The report mode is `fixture`. Availability remains not `integrated`. This row does not assert the §F.5.2 numbers unless the fixture bytes are those independently calculated values; if they are, the coordinator reports the published rows and does not recompute them.

A fixture report with status `complete` is not §F.8.

## 5. Missing prerequisite

A required `StageRequirement` names a producer stage that is absent from the plan, or a required field has no contributor. Expected: that consumer is `routing-error`, no `run_id`. Dependants `not-run`. Status `incomplete`.

## 6. Upstream refusal or failure

A fixture producer is prepared and then returns a non-ok runner status, or publication is refused. Expected: producer `failed`, with a `run_id`. Required consumers `not-run`, no `run_id`. Optional consumers `not-run`. Status `incomplete`. The failure stays visible. It is not rewritten as mathematical non-existence.

## 7. Mathematical non-existence, N-4

Fixture P04 publishes TerminalSpan `off-grid`. Expected: P05 `blocked`, `blocked_by` the P04 stage, no `run_id`. P07 `journey` still runs because P05 is optional, and reports episode_status `terminal-not-valid`. Status `complete-with-nonexistence` if nothing failed. P10.V3: the off-grid result is not a number and not `failed`.

## 8. N-11 optional path

Fixture P07 publishes `not-arrived`. P08 `outcome` runs and reports `incomplete`. Status `complete-with-nonexistence` if nothing failed.

## 9. Mismatched identity, hash, or schema

| Case | Expected |
|---|---|
| Fixture SHA in the request ≠ bytes | Configuration refusal. No stage scheduled |
| Rule-set SHA ≠ trusted digest | Configuration refusal `ruleset-not-approved` |
| Artifact manifest digest ≠ call manifest | Runner refusal. If a `run_id` was allocated, schedule `failed`; otherwise configuration or prepare refusal as the runner defines |
| Request schema incompatible | Exchange or sorter rejection. Consumer `routing-error`, no `run_id` |
| Copied value ≠ source value | X.V3 fails. `routing-error` |

## 10. Incompatible or missing artifact

Real mode, component marked `integrated`, artifact path missing or a file hash wrong. Expected: runner findings, status `artifact-refused`. Schedule `failed` if prepared. Dependants `not-run`. The coordinator does not search for another executable.

Current V2 real mode never reaches this row for PROJECT-01 through PROJECT-09, because those positions are not `integrated`. The row is the later real-integration expectation.

## 11. Duplicated or conflicting data

Two contributions supply the same destination cell with different values. Expected: `contribution-conflict` or sorter `conflict`. Nothing overwritten. Consumer `routing-error`, no `run_id`. Status `incomplete`.

## 12. Stale evidence

| Case | Expected |
|---|---|
| Output file existed before the run | Runner `stale-output`. Schedule `failed` |
| Stored section bytes changed | LOAD `section-modified`. Bytes not used. Consumer `routing-error` |
| Ledger rewritten, trusted head supplied | `ledger-mismatch`. Bytes not used |
| Unanchored chain | `chain-intact-unanchored`. Coordinator refuses consumption |
| Final section file without ledger entry | `section-unrecorded`. Instance not reused |

## 13. Deterministic repeat

Two fixture-mode runs with the same fixtures, plan, and trusted configuration produce the same schedule values, the same EdgeCheck outcomes, the same published mathematical or stub rows, and the same `MachineStatus`. `run_id` values and input instance ids differ, because they are freshly allocated. Earlier sections stay byte-for-byte unchanged.

## 14. Recovery

After a completed fixture run, a new process LOADs with the ledger head recorded in the report. Expected: verified bytes. A deliberately broken chain with that head: `ledger-mismatch`. An interrupted STORE that linked a final file and did not append the ledger: `section-unrecorded`, new run required. A leftover lock: `ledger-busy`, not broken automatically.

## 15. Unauthorized and fixture masquerade

A P03 invocation context storing into a P02 output section: `unauthorized-writer`. A fixture process offered in real mode: refused. A real artifact offered as an unmarked fixture: refused. Provenance rows cannot grant writer permission.

## 16. Master example and negative fixtures, later real integration

When, and only when, PROJECT-01 through PROJECT-09 are accepted, integrated, and invoked in real mode, fixture M expects every stage completed and published and every EdgeCheck passed (§G.7.2 P10). The mathematical rows are the §F.5.2 and §G.7.2 values, produced by the components. Negative fixtures N-1 through N-12, M′, Gap-in-group, and Blocked keep the kinds in §F.5.3 and §G.8. The coordinator does not compute those values.

Until that later gate, those mathematical rows are not expected results of a V2 coordinator run.

## 17. Configuration refusal

Broken trusted configuration: no `MachineReport` of scheduled stages, no `run_id`. The library returns the refusal. A later CLI, if authorized, would exit 1 (§G.5.10 F).

## 18. What a later program must not do

It must not call the PROJECT-01 core in-process. It must not mark a fixture completion as integrated. It must not allocate a `run_id` for `blocked`, `not-run`, or `routing-error`. It must not treat unavailability as `blocked`. It must not revise these rows to match its output.
