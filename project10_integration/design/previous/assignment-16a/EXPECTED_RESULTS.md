# PROJECT-10 Integrated Coordinator — expected results

**Status: proposed second construction for Assignment 16A.** These rows are derived from the governing README, from `REQUIREMENTS.md`, from ChatGPT's [`INDEPENDENT_EXPECTATIONS.md`](INDEPENDENT_EXPECTATIONS.md), and from the current availability of this repository. They are fixed before any PROJECT-10 Python. They are not to be revised to match a later program.

The Assignment 16 expected-results file is preserved in [`previous/assignment-16/EXPECTED_RESULTS.md`](previous/assignment-16/EXPECTED_RESULTS.md). Where that file and this revision differ, this revision governs.

There is no PROJECT-10 implementation. The implementation suite is not run. That absence is not a pass.

A fixture row is coordinator verification. It is not a mathematical result of PROJECT-01 through PROJECT-09, and it is not §F.8 acceptance.

Symbols A, B, and C are distinct planned commands in one fixture. `R_A` stands for an actual allocated and sealed run identity. It is not a fabricated literal. `absent` means omitted.

## 1. Acceptance matrix

| Gate | What it accepts | What it does not accept |
|---|---|---|
| Coordinator design | This package, after ChatGPT's review and the Author's approval | Implementation, fixtures as mathematics, §F.8 |
| Coordinator implementation with fixtures | T01–T28 on labeled fixture processes | Real PROJECT-01 integration |
| Real PROJECT-01 integration | Accepted PROJECT-01 artifact invoked through the coordinator | PROJECT-02 through PROJECT-09; §F.8 |
| Subsequent real components | Each later project, after its own acceptance, with progressive verification | Skipping a dependency |
| Final integrated machine | §F.8 items 1 through 9 | Coordinator-only acceptance; fixture reports |

## 2. Test-only container identities

Test-only containers copy README columns (F-16). They are not approved mathematical containers.

| Identity | Role |
|---|---|
| `p10-test.rules` | Test-only rule set for commands A, B, and C and the T01–T28 edges |
| `p10-test.architecture` | Matching architecture reference |
| Fixture `F1` | Direct fixture inputs for A |
| Fixture `F2` | Second fixture with the same stage names and different inputs (T22) |

Canonical bytes of those documents must be transcribed, hashed, and accepted by `machine_sorter.check` before implementation. This revision pins the identities and the structural expected fields. It does not invent a digest for untranscribed bytes. If a needed structure is outside rule language 1.1.0, the work stops under CR-19.

The planned architecture inventory for T01 names the nine real positions and their commands. T01 needs no runtime component container.

## 3. Common report fields for every completed machine report

Every `MachineReport` contains:

- one `Stage` row per planned command;
- `contributions` outcomes only;
- `EdgeCheck` and seven `EdgeCheckItem` rows for each actual routing attempt;
- `MachineStatus` with the five counts;
- assumptions A1–A6 as the full §F.4 statements;
- limitations, including abstract model only, no audio, no narrative meaning, no RH claim, fixture mode is not real integration, and coordinator acceptance is not §F.8.

A blocked, not-run, or routing-error stage has no `run_id`, no `execution`, and no `publication`.

## 4. T01 — current real mode, known unavailable positions

Plan: properly bound real plan of the nine known positions. No runtime containers.

| Field | Expected |
|---|---|
| Each stage schedule | `not-run` |
| PROJECT-01 reason | `not-integrated` |
| PROJECT-02 through PROJECT-09 reason | `unavailable` |
| `run_id`, `execution`, `publication` | absent |
| `blocked_by` | absent |
| EdgeCheck `from_run` / `to_run` | none |
| Mathematical rows | none |
| Counts | completed 0, blocked 0, not_run 9, routing_error 0, failed 0, for a nine-stage plan |
| Status | `incomplete` |
| Launches | none |

Counts use the actual planned commands. A later full M plan may contain more than nine commands.

## 5. T02 — supported subset

Fixture A available. B unavailable. C depends on B.

| Stage | Schedule | Reason | `run_id` |
|---|---|---|---|
| A | `completed` | absent | actual sealed id |
| B | `not-run` | `unavailable` | absent |
| C | `not-run` | prerequisite absence | absent; `blocked_by` B |

Status `incomplete`. One actual invocation. A's output preserved. No fabricated B or C source. Subset completion of A is not full-machine `complete`.

## 6. T03 — required route, both completed

A→B required. A completed and routed. B completed.

Counts: completed 2. Status `complete`. Actual A and B run ids. Edge `from_run` `R_A`. `to_run` only after B was prepared. Seven applicable checks passed.

## 7. T04 — required mathematical block

A completed. Valid required edge blocked. B blocked. C requires B.

A `completed`. B and C `blocked`. B and C no invocation. Edge `from_run` `R_A`, no `to_run`. Status `complete-with-nonexistence`.

## 8. T05 — optional mathematical block

A completed. Legitimate blocked optional edge to B. B otherwise valid.

Both `completed`. B field absent. Note `optional input absent: blocked by A`. Blocked edge no `to_run`. Status `complete-with-nonexistence`.

## 9. T06 — optional upstream failure

A `failed`. B optionally depends on A. B `not-run`. Status `incomplete`. B no invocation. Failed output is not routed.

## 10. T07 — defect wins over absence

A `blocked`. C `failed`. B depends on both. B `not-run`, not `blocked`. Status `incomplete`. The defect stays visible.

## 11. T08 — mixed required block and copied-value mismatch

Two completed producers. One required route blocked. The other route has a copied-value mismatch. Consumer `routing-error`. No invocation. Both actual outcomes preserved. Reverse evaluation order produces the same classification.

## 12. T09 — incomplete routed outcome

`routed` with nonempty `problems` or `identity_only`: `routing-error`. No accepted request, STORE, or launch.

## 13. T10 — false mathematical block

Blocked edge based on modified bytes or the wrong producer: `routing-error`, not `blocked`.

## 14. T11 — binding refusal

Wrong fixture, known producer component with the wrong command, missing producer, duplicate requirement, unknown or mismatched edge, or downgraded required mode: input rejection. No affected invocation. No unresolved schedule lookup.

## 15. T12 — conflict

Two contributions conflict on a cell or primary key: `routing-error`. No output. No substitution.

## 16. T13 — unsealed prepare

Prepare allocated but unsealed. No execute. No `to_run`. Stage `not-run`, reason `prepare-refused`. `Stage.run_id` absent. Consumed allocation id and findings in the attempt diagnostic. No invented runner status.

## 17. T14 — sealed artifact refusal

Sealed prepare, then artifact tamper. `execute` returns `artifact-refused`. Stage `failed`, actual `run_id`, execution `artifact-refused`, publication `refused`. Dependants `not-run`.

## 18. T15 — publication refused after ok

Sealed `ok`, then publication or normalization mismatch. Stage `failed`, execution `ok`, publication `refused`, real `run_id`. No trusted downstream.

## 19. T16 — substituted destination request

Stored input or original producer bytes substituted with the destination request: refusal. No invocation. Accepted 14C contract.

## 20. T17 — head advance

Trusted head H0. Input STORE H1. Output STORE H2. Next LOAD uses H2. Stale H0 or H1 refused.

## 21. T18 — restart mismatch

Restart with H2, ledger truncated to H1: refuse consumption. Coherent unanchored replacement: refuse. No anchor adoption. No overwrite.

## 22. T19 — interruption and stale lock

Crash after file before ledger, or after append before anchor preservation, or stale lock: no automatic trust or repair. Preserve evidence. Stop on mismatch or lock.

## 23. T20 — fixture provenance

Direct fixture input copied into a producer: origin `fixture`, no `source_run`. Subsequent route of the producer output in fixture mode: origin `upstream`, actual `R_A`, digest, exact typed key. Fixture mode remains separate.

## 24. T21 — fixture against real registry

Fixture output or context offered to the real registry with otherwise valid digest and schema: refused. No real completion.

## 25. T22 — two fixtures

Two fixtures with the same stage names and different inputs: independent primary keys and lineage. No cross-fixture reads. Deterministic order.

## 26. T23 — deterministic repeat

Identical synthetic run: schedule and payload projections equal, excluding fresh ids and digests tied to identity. Prior sections untouched. Byte-for-byte report equality is not claimed.

## 27. T24 — N-4 shape, restricted plan

Off-grid P04 output. P05 required I-05. P07 optional I-07 with valid I-06.

P04 `completed`. P05 `blocked`. P07 `completed`. Episode `terminal-not-valid` only if the stub is fixed to that output. Status `complete-with-nonexistence` in this restricted plan. This row does not claim that a stub computed the N-4 mathematics.

## 28. T25 — N-11 restricted plan, all inputs routed

P07 `not-arrived`. P08 `incomplete`. All required and optional inputs routed. Both `completed`. Scheduling status `complete`. No episode or outcome invented.

## 29. T26 — N-11 with optional P05 absence

Legitimate optional P05 absence. Status `complete-with-nonexistence` when no defect. Payload `incomplete` remains a separate value.

## 30. T27 — admission

Empty or invalid request: input rejection. Broken trusted pins: configuration refusal. Zero launches.

## 31. T28 — complete synthetic graph

Complete labeled synthetic multi-command, multi-producer graph. Every applicable EdgeCheck passes. Every stage `completed`. Status `complete`. Mode `fixture`. This report cannot establish real §F.8.

## 32. Later real integration

When PROJECT-01 through PROJECT-09 are accepted, integrated, and invoked in real mode, fixture M expects every stage completed and published and every EdgeCheck passed. The mathematical rows are the §F.5.2 and §G.7.2 values. I-01 through I-21, with I-16 as aggregation, are traced to the producing stage and the exact source checks. Negative fixtures keep the kinds in §F.5.3 and §G.8.

Until that later gate, those mathematical rows are not expected results of a V2 coordinator run.

## 33. Progressive verification

The progressive suite in [`PROGRESSIVE_VERIFICATION.md`](PROGRESSIVE_VERIFICATION.md) is a design proposal. Its later real rows use the same independently fixed mathematical values. Fixture coordinator tests remain a separate class.

## 34. What a later program must not do

It must not call the PROJECT-01 core in-process. It must not mark a fixture completion as integrated. It must not allocate a `Stage.run_id` for `blocked`, `not-run`, or `routing-error`. It must not treat unavailability as `blocked`. It must not treat T25 as `complete-with-nonexistence` merely because a payload says `incomplete`. It must not revise these rows to match its output.
