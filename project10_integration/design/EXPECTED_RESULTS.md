# PROJECT-10 Integrated Coordinator — expected results

**Status: approved expected results for Assignment 17.** These rows are derived from the governing README, from `REQUIREMENTS.md`, from ChatGPT's [`INDEPENDENT_EXPECTATIONS.md`](INDEPENDENT_EXPECTATIONS.md), from the pinned design data in [`CONTAINER.md`](CONTAINER.md), and from the current availability of this repository. They were fixed before PROJECT-10 Python. They are not to be revised to match a later program.

The Assignment 16 expected-results file is preserved in [`previous/assignment-16/EXPECTED_RESULTS.md`](previous/assignment-16/EXPECTED_RESULTS.md). The Assignment 16A file is preserved in [`previous/assignment-16a/EXPECTED_RESULTS.md`](previous/assignment-16a/EXPECTED_RESULTS.md). The Assignment 16B file is preserved in [`previous/assignment-16b/EXPECTED_RESULTS.md`](previous/assignment-16b/EXPECTED_RESULTS.md). The Assignment 16C file is preserved in [`previous/assignment-16c/EXPECTED_RESULTS.md`](previous/assignment-16c/EXPECTED_RESULTS.md). Where those files and this revision differ, this revision governs.

Assignment 17 implements these rows. A passing test is not a proof. Fixture completion is not real integration and is not §F.8.

A fixture row is coordinator verification. It is not a mathematical result of PROJECT-01 through PROJECT-09, and it is not §F.8 acceptance.

Symbols A, B, C, D, E, and O are distinct planned commands in one fixture. `R_A` stands for an actual allocated and sealed run identity. It is not a fabricated literal, except the design-data stand-in named in `CONTAINER.md` for SORT and ROUTE of a producer document. `absent` means omitted.

## 1. Acceptance matrix

| Gate | What it accepts | What it does not accept |
|---|---|---|
| Coordinator design | This package, after ChatGPT's review and the Author's approval | Implementation, fixtures as mathematics, §F.8 |
| Coordinator implementation with fixtures | The fixture-run cases named below, on labeled fixture processes | Real PROJECT-01 integration |
| Real PROJECT-01 integration | Accepted PROJECT-01 artifact invoked through the coordinator | PROJECT-02 through PROJECT-09; §F.8 |
| Subsequent real components | Each later project, after its own acceptance, with progressive verification | Skipping a dependency |
| Final integrated machine | §F.8 items 1 through 9 | Coordinator-only acceptance; fixture reports |

## 1.1 Test tiers

| Tier | Cases | What the later test may claim |
|---|---|---|
| Fixture process integration | T01–T06, T08–T11, T13–T23, T27, T28, T05, T26 | Labeled fixture processes, actual routing, and assembled requests |
| Injected scheduler-state unit test | T07, T07b | A blocked A schedule injected into the scheduler. A is a root in the concrete graph, so this is not a valid real fixture run |
| Direct ASSEMBLE or stub fault injection | T12 | Conflict classification of two admitted contributors. Not a completed process integration |
| Restricted scheduling shape | T24, T25, T26b | Shape only. Not N-4 or N-11 mathematics |

T11 remains the early duplicate-binding refusal. T12 is not that refusal.

## 2. Pinned containers and common base

| Identity | SHA-256 |
|---|---|
| `p10.coordinator` rules | `097581baef26b9c2f3bf2ecaf6a2116f4ee60bda77c56652ca56f1997676f0ee` |
| `p10.coordinator` architecture | `5bec183fee5864f41f6fc808ed8e8ccb26090647687e736db2964bcf802cfc79` |
| `p10-test` rules | `82bd2d727f4fba05b62129c22d0aa1e417e5a7b2f5c069b0bf8bd866b4810f8c` |
| `p10-test` architecture | `4c4f1f8a0404a9a528c03f8a394cf4a86ff85face189ecd9ec67a845a8fc8624` |
| planned inventory | `ae399fa8b2f519e935ffa15b94680ee02afa582311b0c4a6db19a851572bb133` |

Accepted CHECK of both containers passed S.K1 through S.K11. The coordinator and test-only container bytes are unchanged from Assignment 16B.

Common fixture base `F1`:

- fixture id `F1`
- `F1.ARequest` seed 7, SHA-256 `7c12440888d48b61b5a4df58764213b357d0a8003414a0344513eb34ac5fd1bc`
- `F1.DRequest` seed 7, SHA-256 `c57ca93aad04df1728613cd781c043c172c750e4138d2cb1348737e7d3dc9b2c`
- `F1.ORequest` seed 7, SHA-256 `ed9369fed48cef3fca25ff211d66c566ede9ac7417fb707a4670b89e3781dba7`
- plan stages A=`emit_a`, B=`take_b`, C=`join_c` unless a named variation says otherwise
- requirements B requires A by `E-AB` required; C requires B by `E-BC` required; C optionally requires A by `E-AC`
- `MachineRequest.edges` = test-only rule SHA-256

Common fixture base `F2` uses the same stage names and `F2.ARequest` seed 11, SHA-256 `401461816b81ab0074193f729c10d6c14e4de6f399b339edc9580a469878d91f`.

Named variations change only the listed fields.

## 3. Common report fields for every completed machine report

Every `MachineReport` contains:

- one `Stage` row per planned command;
- `contributions` outcomes only;
- `EdgeCheck` and seven `EdgeCheckItem` rows for each actual routing attempt;
- `edge_items` and `notes`;
- `MachineStatus` with the five counts and `status_id` `machine`;
- assumptions A1–A6 as the full §F.4 statements;
- limitations, including abstract model only, no audio, no narrative meaning, no RH claim, fixture mode is not real integration, and coordinator acceptance is not §F.8.

A blocked, not-run, or routing-error stage has no `run_id`, no `execution`, and no `publication`. Direct fixture contributions have no `EdgeCheck`. ED-6 evidence stays outside the report.

A configuration refusal, an input rejection, and a trust refusal are not reports.

Report decode uses `registry_for(generate(rule_document), "MachineReport")` and requires exact `Document`.

## 4. T01 — current real mode, known unavailable positions

Plan: `T01.MachineRequest.json`. Ten planned invocation positions. Empty fixtures. Carrying-edge requirements for every G.6 edge whose consumer command is in that ten-position plan: I-01, I-02, I-03, I-04, I-05, I-06, I-07, I-08, I-09, I-10, I-11, I-13, I-14, I-20. `I-13` requires `P05.census`. `I-07` and `I-10` require `P05.trajectory`. `edges` equals the trusted planned-inventory digest. No runtime component containers. ED-23 admits this plan without fabricated fixture inputs. This is not a full master fixture. Later P09 `project` and `losses` remain planned and are not executed.

| Field | Expected |
|---|---|
| Each stage schedule | `not-run` |
| `P01.count` reason | `not-integrated` |
| Other nine positions reason | `unavailable` |
| `run_id`, `execution`, `publication` | absent |
| `blocked_by` | absent |
| EdgeCheck `from_run` / `to_run` | none |
| Mathematical rows | none |
| Counts | completed 0, blocked 0, not_run 10, routing_error 0, failed 0 |
| Status | `incomplete` |
| Launches | none |
| Request witness | `T01.MachineRequest.json`, SHA-256 `db81af5f5e6d72daff0848eec54070cc0dc51ea0d6e8d6c14b2a739c2ec88bc2` |
| Report witness | `T01.MachineReport.json`, SHA-256 `cf3d8481ba6bc9dd34d69143a8072284c9b93af0ddce0572d9569c3129a64b6a` |

The ten stages report their own absence. `P03.merge` is not `blocked_by` `P02.fit-rows`. A one-byte inventory change is a configuration refusal even when `request.edges` is rewritten to match the changed bytes.

A valid fixture-mode subset request is `F1.subset.MachineRequest.json`, SHA-256 `0a564f4996abf8a247d9fa8acb7b05f26f3e7dc9267cf47ea24b487fd9d63b45`. Its FixtureRef names `F1.ARequest`. Subset completion is not full-machine `complete`.

## 5. T02 — supported subset

Fixture A available. B unavailable. C depends on B. C itself is available.

| Stage | Schedule | Reason | `run_id` |
|---|---|---|---|
| A | `completed` | absent | actual sealed id |
| B | `not-run` | `unavailable` | absent; `blocked_by` absent |
| C | `not-run` | prerequisite unavailable | absent; `blocked_by` B |

Status `incomplete`. One actual invocation. A's output preserved. No fabricated B or C source. Subset completion of A is not full-machine `complete`.

If C were itself unavailable, C would report own absence, not `blocked_by` B.

## 6. T03 — required route, both completed

A→B required. A completed and routed. B completed.

Counts: completed 2. Status `complete`. Actual A and B run ids. Edge `from_run` `R_A`. `to_run` only after B was prepared. Seven applicable checks passed. Design-data ROUTE of `F1.AResult.ok` over `E-AB` is `routed` and `complete`. ASSEMBLE of that contribution is an accepted `SortOutcome`.

## 7. T04 — required mathematical block

A completed with `Token.status` `absent`. Valid required edge `E-AB` blocked. B blocked. C requires B.

A `completed`. B and C `blocked`. B `blocked_by` A. C `blocked_by` B. B and C no invocation. Edge `from_run` `R_A`, no `to_run`. Status `complete-with-nonexistence`. Design-data ROUTE of `F1.AResult.absent` over `E-AB` is `blocked`.

## 8. T05 — optional mathematical block

Variation: stages A and O. Request witness `T05.MachineRequest.json`, SHA-256 `d945fff690dfce37c5f272453190ec1ee69ee43ffcf1abe647984ddf8f965eb7`. Fixtures `F1.ARequest` and `F1.ORequest`, both seed 7. O requires fixture seed and optional `E-AO`. A completed with `Token.status` `absent`.

Both `completed`. Assembled `ORequest` is `F1.ORequest.assembled.absent.json`: seed 7, token absent. Note `optional input absent: blocked by A`. Blocked edge no `to_run`. Status `complete-with-nonexistence`. Design-data ROUTE of `F1.AResult.absent` over `E-AO` is `blocked`. Design-data ASSEMBLE of the fixture seed alone is an accepted `SortOutcome`.

A missing `F1.ORequest` is an input rejection before launch.

## 9. T06 — optional upstream failure

A `failed`. O optionally depends on A. O `not-run`. Status `incomplete`. O no invocation. Failed output is not routed. The O fixture seed remains required for a launch that does occur; this case does not invent it.

## 10. T07 — defect wins over absence

Tier: injected scheduler-state unit test. A is a root in the concrete graph and cannot become `blocked` by a real fixture run.

Variation: stages A, D, E. E requires A by `E-AE` and D by `E-DE`. The test injects A schedule `blocked`.

A `blocked`. D `failed`. E `not-run`, not `blocked`. `blocked_by` D. Status `incomplete`. The defect stays visible.

T07b: injected A schedule `blocked`. D completed, but the D route fails X.V3. E requires both. E `routing-error`, not `blocked`. No invocation of E.

T08 remains the actual completed-producer edge-precedence case.

## 11. T08 — mixed required block and copied-value mismatch

Variation: stages A, D, E. Both producers completed. `E-AE` blocked. `E-DE` has a copied-value mismatch.

E `routing-error`. No invocation. Both actual outcomes preserved. Reverse evaluation order produces the same classification.

## 12. T09 — incomplete routed outcome

`routed` with nonempty `problems` or `identity_only`: `routing-error`. No accepted request, STORE, or launch.

## 13. T10 — false mathematical block

Blocked edge based on modified bytes or the wrong producer: `routing-error`, not `blocked`.

## 14. T11 — binding refusal

Wrong fixture, known producer component with the wrong command, missing producer, missing consumer, duplicate requirement, unknown or mismatched edge, incorrect consumer component or bundle, missing applicable field with no DATA edge, duplicate contributor, fixture contributor offered for a required real upstream run, missing `ORequest` fixture for an available O stage, or downgraded required mode: input rejection. No affected invocation. No unresolved schedule lookup.

This is the early binding refusal. It is not T12.

## 15. T12 — conflict

Tier: direct ASSEMBLE or stub fault injection. Two legitimately admitted contributors conflict on a cell or primary key: `routing-error`. No output. No substitution.

The current test graph does not give two fixture-run producers overlapping keys. This case is not reported as a completed process integration. Fault precedence is unchanged: defect still wins over mathematical absence.

## 16. T13 — unsealed prepare

Prepare allocated but unsealed. No execute. No `to_run`. Stage `not-run`, reason `prepare-refused`. `Stage.run_id` absent. Consumed allocation id and findings in the attempt diagnostic. No invented runner status.

## 17. T14 — sealed artifact refusal

Sealed prepare, then artifact tamper. `execute` returns `artifact-refused`. Stage `failed`, actual `run_id`, execution `artifact-refused`, publication `refused`. Dependants `not-run`. No trusted output.

## 18. T15 — publication refused after ok

Sealed `ok`, then publication or normalization mismatch. Stage `failed`, execution `ok`, publication `refused`, real `run_id`. No trusted downstream. Prior trusted state is re-verified. If that prior state cannot be established, the result is `TrustRefusal`, not a completed report.

## 19. T16 — substituted destination request

Stored input or original producer bytes substituted with the destination request: refusal. No invocation. Accepted 14C contract. `offered_bytes` is the assembled canonical request.

## 20. T17 — head advance

Trusted head H0. Input STORE H1. Output STORE H2. Next LOAD uses H2. Stale H0 or H1 refused. The head advances only after verified append and read-back. Path admission runs before any ledger read.

## 21. T18 — restart mismatch

Restart with H2, ledger truncated to H1: refuse consumption. Coherent unanchored replacement: refuse. No anchor adoption. No overwrite.

## 22. T19 — interruption and stale lock

Crash after file before ledger, or after append before anchor preservation, or stale lock: no automatic trust or repair. Preserve evidence. Stop on mismatch or lock. `ledger-busy` that prevents verification is `TrustRefusal`.

## 23. T20 — fixture provenance

Direct fixture input copied into a producer: origin `fixture`, no `source_run`. Subsequent route of the producer output in fixture mode: origin `upstream`, actual `R_A`, digest, exact typed key. Design-data assembled `BRequest` records origin `upstream`, `source_run` `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa`, and source digest `89c9689b33620da0c316bc635a5bdcd7199c1bebacf8ada127c1212ebdae39c3`. Fixture mode remains separate. Direct fixture contributions create no `EdgeCheck`.

## 24. T21 — fixture against real registry

Fixture output or context offered to the real registry with otherwise valid digest and schema: refused. No real completion.

## 25. T22 — two fixtures

F1 seed 7 and F2 seed 11, same stage names: independent primary keys and lineage. No cross-fixture reads. Deterministic order.

## 26. T23 — deterministic repeat

Identical synthetic run: schedule and payload projections equal, excluding fresh ids and digests tied to identity. Prior sections untouched. Byte-for-byte report equality is not claimed. Fresh identities are compared by recorded equality and inequality.

## 27. T24 — N-4 shape, restricted plan

Scheduling-shape only. A completed with `Token.status` `absent`. B requires A by `E-AB`. C requires B by `E-BC`.

A `completed`. B `blocked`. C `blocked` because required B is blocked. Status `complete-with-nonexistence`. This restricted test graph cannot express the later N-4 case in which P07 still runs, because that case needs P04 completed with a valid I-06 row and P05 blocked on I-05. That case waits for the real PROJECT-04, PROJECT-05, and PROJECT-07 containers. This row does not claim that a stub computed the N-4 mathematics.

## 28. T25 — N-11 restricted plan, all inputs routed

Scheduling-shape only. C completed with `Outcome.status` `incomplete`. All required and optional inputs routed. Status `complete`. No episode or outcome invented.

## 29. T26 — optional absence with seed

Fixture-run case. Stages A and O. Same request as T05. A completed with `Token.status` `absent`. O has fixture seed 7. Optional `E-AO` is blocked. O runs without token. Status `complete-with-nonexistence` when no defect.

The full A→B→C graph cannot express this optional absence: absent A also blocks B and therefore C.

## 29.1 T26b — N-11 payload incomplete, restricted

Restricted test. Payload `incomplete` remains a separate value from scheduling status. This row does not claim that the current fixture graph yields both N-11 payload incompleteness and optional P05 absence.

## 30. T27 — admission

Empty or invalid request: input rejection. Broken trusted pins, including a one-byte inventory change: configuration refusal. `RegistryFault` from trusted generated registries: configuration refusal. Zero launches.

## 31. T28 — complete synthetic graph

Complete labeled synthetic multi-command, multi-producer graph of `p10-test`. Request witness `T28.MachineRequest.json`, SHA-256 `752b7b27fb67ea00751dea945080c9c3b1d1c1ef30997d251013c7f01599153d`. Fixture F1 names `F1.ARequest`, `F1.DRequest`, and `F1.ORequest`. All six stages are planned. Assembled `ORequest` is `F1.ORequest.assembled.present.json`: seed 7, token present. Every applicable EdgeCheck passes. Every stage `completed`. Status `complete`. Mode `fixture`. This report cannot establish real §F.8.

A T28 request that omits the O fixture is an input rejection before launch. SORT of `MachineRequest` validates shape. It does not by itself prove that a named contributor is available. Binding does.

## 32. Trust additions

| Case | Expected |
|---|---|
| Tampered old head before STORE | no write; `TrustRefusal`; no completed report |
| Path, link, or hard-link defect before ledger read | `TrustRefusal`; no ledger parse from a single head file |
| Decode or snapshot failure | `TrustRefusal` |
| Non-accepted STORE, including `not-accepted` after a final-section hard link | re-verify prior state; ordinary refusal only if prior state is intact; otherwise `TrustRefusal` |
| `ledger-mismatch` or `ledger-busy` | distinct outcomes; busy verification failure is `TrustRefusal` |
| Incorrect new predecessor or sequence | `TrustRefusal`; no trusted downstream |
| Missing or different read-back bytes | `TrustRefusal`; stage not `completed` |
| Failure to persist anchor | `TrustRefusal`; scheduling stops |
| Last-stage STORE failure | same verification; no later STORE masks a missing check |
| Forged output SourceRef | stage `failed`, execution `ok`, publication `refused`; no provenance-invalid publication |
| Input append then output append | head and sequence advance only after verified read-back |
| Uncontrolled concurrent writer | outside the claimed boundary; exclusive coordinator-owned root and single writer are required |
| Actual STORE failure after creating a final file but before appending, on an input path | unchanged ledger with orphan; `TrustRefusal`; no completed report; no subsequent invocation; evidence retained |
| The same append failure on an output path, including a last-stage STORE | same `TrustRefusal`; no later STORE masks the missing check |
| Unexpected sibling | `TrustRefusal`; evidence retained |
| Missing or modified committed file | `TrustRefusal`; evidence retained |
| Stale lock | `TrustRefusal`; lock not removed |
| Failed anchor write after accepted STORE and verified read-back | `TrustRefusal`; scheduling stops; unanchored head not adopted |
| Changed inventory plus matching forged `request.edges` | configuration refusal; zero launches |
| Ordinary STORE rejection with verified intact prior state | ordinary routing or publication refusal; not `TrustRefusal` |

## 33. Later real integration

When PROJECT-01 through PROJECT-09 are accepted, integrated, and invoked in real mode, fixture M expects every stage completed and published and every EdgeCheck passed. The mathematical rows are the §F.5.2 and §G.7.2 values. I-01 through I-21, with I-16 as aggregation, are traced to the producing stage and the exact source checks. Negative fixtures keep the kinds in §F.5.3 and §G.8.

Until that later gate, those mathematical rows are not expected results of a V2 coordinator run.

## 34. Progressive verification

The progressive suite in [`PROGRESSIVE_VERIFICATION.md`](PROGRESSIVE_VERIFICATION.md) is a design proposal. Its later real rows use the same independently fixed mathematical values. Fixture coordinator tests remain a separate class. Future edges and gates stay pending. They are not passed by default.

## 35. What a later program must not do

It must not call the PROJECT-01 core in-process. It must not mark a fixture completion as integrated. It must not allocate a `Stage.run_id` for `blocked`, `not-run`, or `routing-error`. It must not treat unavailability as `blocked`. It must not evaluate prerequisites before own unavailability. It must not treat T25 as `complete-with-nonexistence` merely because a payload says `incomplete`. It must not emit a completed report after a trust refusal. It must not invent a missing O fixture. It must not treat T07 as a real fixture run. It must not treat T12 as completed process integration. It must not revise these rows to match its output.
