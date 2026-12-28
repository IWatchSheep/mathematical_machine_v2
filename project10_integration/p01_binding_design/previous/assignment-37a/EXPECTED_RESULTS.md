# PROJECT-10 real-mode P01.count binding expected results

**Status: Assignment 37A independently fixed expectations. Not implementation results.** These values are derived before any coordinator binding implementation. A later actual output is compared with these expectations. It does not rewrite them. Live `run_id` values are not invented in advance. The stand-in `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` is a design-data identity used only to SORT completed-stage reports. It is not a live runner allocation. The Assignment 37 originals are preserved in [`previous/assignment-37/`](previous/assignment-37/). R02 and R03 success bytes are unchanged.

Pinned bytes are in [`data/`](data/). Identities are [`data/IDENTITIES.txt`](data/IDENTITIES.txt).

## Mathematical witness

Independent count for n = 6:

- compositions of 6: 32, because 2^(6−1) = 32;
- divisors of 6: 1, 2, 3, 6, so τ(6) = 4.

| Field | Expected |
|---|---|
| CountRequest bytes | 143 |
| CountRequest SHA-256 | `a57f3138a8b629f232350520482e23a793c7a1350c7801d9568e9c32160b3216` |
| CountRequest payload | `n = 6`, type `CountRequest`, no `sources` |
| CountResult bytes | 417 |
| CountResult SHA-256 | `36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590` |
| CountResult SORT document SHA-256 | `e93f6d71e02ceaefa5861d72f40ee2cc7b643fa0b37a36e780d1b78ba1c313ac` |
| Count row | `n = 6`, `partitions = 32`, `equal_partitions = 4` |
| Provenance producer | `P01`, interface `1.0.0`, artifact `1.0.0` |
| Provenance input | `input.json` / CountRequest digest |

The published result is the 417-byte provenance-bearing native witness. The SORT document is a payload-normalized comparison artifact. It is not published. The coordinator does not recompute the counts. The accepted executable produces them. Success compares exact bytes, not Document object identity.

## Bound request identities

| Scope | Bytes | SHA-256 |
|---|---|---|
| R02 / T01 request | 3,258 | `db81af5f5e6d72daff0848eec54070cc0dc51ea0d6e8d6c14b2a739c2ec88bc2` |
| R03 subset request | 365 | `72b6de14fcf915bb4de038f6b54aaba0ea2cb5188e9392dc3e96d7e13c5b6fed` |

Any other bound `MachineRequest` identity is `InputRejection`. Unbound T01 keeps the accepted request.

## R01 — T01 unbound baseline

When `P01.count` is not `integrated`, the accepted T01 documents remain:

| Document | Bytes | SHA-256 |
|---|---|---|
| `T01.MachineRequest.json` | 3,258 | `db81af5f5e6d72daff0848eec54070cc0dc51ea0d6e8d6c14b2a739c2ec88bc2` |
| `T01.MachineReport.json` | 2,521 | `cf3d8481ba6bc9dd34d69143a8072284c9b93af0ddce0572d9569c3129a64b6a` |

Expected report: ten stages, all `not-run`; `P01.count` reason `not-integrated`; P02–P09 reason `unavailable`; no `run_id`; contributions empty; edges empty; status `incomplete`; completed 0; not_run 10. No component STORE.

This case remains valid after the extension exists. Binding is not implied by placement.

## R02 — bound full ten-position report

Request bytes equal the T01 request. Fixtures table empty. Plan has ten positions, including `P05.trajectory` and `P05.census`. Every plan row uses `fixture_id` `real`.

If `P01.count` is actually invoked, published, and trusted:

| Stage | Schedule | Other fields |
|---|---|---|
| `P01.count` | `completed` | `run_id` present, 32 lowercase hex, equal to the sealed invocation; `execution` `ok`; `publication` `accepted`; no `reason` |
| `P02.fit-rows` through `P09.correspond` | `not-run` | reason `unavailable`; no `run_id` |

Status `incomplete`. Counts: completed 1, blocked 0, not_run 9, routing_error 0, failed 0. Contributions empty. Edges empty. Edge items empty. Notes empty. Assumptions A1–A6. Limitations L1–L6.

The stand-in sorted report is 2,582 bytes, SHA-256 `b204ea85869ebbf2ecfca7577545fe2aabd42237ddc39273b45be917672f02e6`. A live report replaces only the stand-in `run_id` with the actual sealed identity and is then re-SORTed. The live digest is not fixed in advance. The live `run_id` is not the stand-in, not the local normalization marker, and not the report SORT sentinel.

Genesis success writes exactly two `p01.n6` component sections: CountRequest and CountResult. The report is not a third ledger entry.

A completed `P01.count` does not make the full machine `complete`. ED-6 records `plan_scope` `R02`.

## R03 — declared P01.count subset

| Document | Bytes | SHA-256 |
|---|---|---|
| subset request | 365 | `72b6de14fcf915bb4de038f6b54aaba0ea2cb5188e9392dc3e96d7e13c5b6fed` |
| stand-in subset report | 1,622 | `8f60b7275af4d336484b4b388600ce1be927d9538bc9d5a5aee06624035e15e3` |

The subset request plans only `P01.count`, empty fixtures, empty requirements, `fixture_id` `real`, and `edges` equal to the planned-inventory digest.

If that one stage completed: status `complete` inside the declared subset; completed 1; not_run 0. That subset `complete` is not full-machine `complete`. ED-6 records `plan_scope` `R03`, the request digest, mode `real`, and availability. The full planned report remains the R02 incomplete case required by COORDINATOR_EXTENSION.md.

## Negative report substitution

A later failed or refused bound run keeps the same fixed schedule, reason, execution, publication, and count fields named below. If a stage executed, the live `run_id` is substituted for the stand-in and the report is re-SORTed. If no stage executed, no `run_id` is written. The live digest is not fixed in advance.

| Negative case | P01.count fields | Other stages | Status |
|---|---|---|---|
| Input routing-error after intact ordinary STORE refusal | `routing-error`; no `run_id` | remaining planned positions keep own unavailability | `incomplete` |
| Prepare refused | `not-run` `prepare-refused`; no `run_id` | remaining planned positions keep own unavailability | `incomplete` |
| Execute non-ok | `failed`; actual `run_id`; actual execution; `publication` `refused` | remaining planned positions keep own unavailability | `incomplete` |
| Substituted or digest-mismatched result | `failed`; actual `run_id`; `execution` `ok`; `publication` `refused` | remaining planned positions keep own unavailability | `incomplete` |
| Output STORE ordinary refusal with intact prior state | `failed`; actual `run_id`; `publication` `refused` | remaining planned positions keep own unavailability | `incomplete` |

## Refusal and failure cases

| Case | Expected | Launch | Write |
|---|---|---|---|
| Unbound T01 | R01 report | no | no component section |
| Wrong or old manifest digest | `ConfigurationRefusal` | no | no |
| Wrong rule, architecture, version, schema, bundle, or command pin | `ConfigurationRefusal` | no | no |
| Mismatched real registry, absent bundle, non-dict generate, failed CheckReport | `ConfigurationRefusal` | no | no |
| Conflicting availability keys or foreign integrated command | `ConfigurationRefusal` | no | no |
| Caller-substituted runner, call, or digest | `ConfigurationRefusal` | no | no |
| Missing artifact | `ConfigurationRefusal` or prepare refusal before execute | no successful launch | no completed record |
| Altered artifact before admission | findings nonempty; `ConfigurationRefusal` | no | no |
| Altered artifact after input STORE | `TrustRefusal`; no completed report | no further launch | input may already be committed |
| CountRequest pin mismatch, including n ≠ 6 or nonempty SourceRefs on the pin | `ConfigurationRefusal` | no | no |
| Bound request identity other than R02 or R03 | `InputRejection` | no | no |
| Foreign `fixture_id` or duplicate logical `P01.count` | `InputRejection` | no | no |
| Nonempty `MachineRequest.fixtures` | `InputRejection` | no | no |
| Unauthorized command | `InputRejection` | no | no |
| Fixture substituted for the real request | `InputRejection` | no | no |
| Fixture mode request in real binding | mode separation refusal | no real launch | no |
| Fixture ledger presented as a real ledger | `TrustRefusal` | no | no |
| Unsafe path, equal or nested roots, work inside version root, anchor inside section | `ConfigurationRefusal` or `TrustRefusal` | no | no |
| Stale or mismatched ledger or anchor, leftover temp, orphan sibling | `TrustRefusal` | no further launch | no completed report |
| Input STORE non-`StoreOutcome` or uncertain append | `TrustRefusal` | no | evidence retained |
| Input STORE ordinary refusal with intact prior state | stage `routing-error`; no `run_id` | no | no overwrite |
| Prepare unsealed | stage `not-run` `prepare-refused`; no `Stage.run_id`; allocation id diagnostic only | allocated, not executed | input may already be committed |
| Runner non-ok | stage `failed`; actual `run_id`; publication refused | yes | input retained; no trusted output STORE |
| Substituted or digest-mismatched result | stage `failed`; actual `run_id`; publication refused | yes | input retained |
| Output STORE ordinary refusal with intact prior state | stage `failed`; actual `run_id` | yes | input retained; no overwrite |
| STORE conflict or uncertain trust after a sealed run | no completed `MachineReport` | — | evidence retained; no overwrite |
| Changed installed identity at final post-check | `TrustRefusal`; no completed report | — | evidence retained; never repair |
| Coordinator-container recover of a `p01.n6` ledger | `TrustRefusal` | — | no |

No fabricated completed record or `run_id` is written for an unavailable stage or a no-launch refusal. After input STORE, later failures do not promise no writes and do not roll back.

## Unchanged earlier cases

T01–T28 fixture cases and the accepted coordinator, wrapper, CLI, exchange, runner, and sorter suites remain required regression. Fixture complete is not real complete. I-20 remains pending. §F.6 A and §F.8 remain not applicable.
