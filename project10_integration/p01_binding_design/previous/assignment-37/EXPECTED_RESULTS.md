# PROJECT-10 real-mode P01.count binding expected results

**Status: Assignment 37 independently fixed expectations. Not implementation results.** These values are derived before any coordinator binding implementation. A later actual output is compared with these expectations. It does not rewrite them. Live `run_id` values are not invented in advance. The stand-in `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` is a design-data identity used only to SORT completed-stage reports. It is not a live runner allocation.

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
| Count row | `n = 6`, `partitions = 32`, `equal_partitions = 4` |
| Provenance producer | `P01`, interface `1.0.0`, artifact `1.0.0` |
| Provenance input | `input.json` / CountRequest digest |

The coordinator does not recompute the counts. The accepted executable produces them.

## R01 — T01 unbound baseline

When `P01.count` is not `integrated`, the accepted T01 documents remain:

| Document | Bytes | SHA-256 |
|---|---|---|
| `T01.MachineRequest.json` | 3,258 | `db81af5f5e6d72daff0848eec54070cc0dc51ea0d6e8d6c14b2a739c2ec88bc2` |
| `T01.MachineReport.json` | 2,521 | `cf3d8481ba6bc9dd34d69143a8072284c9b93af0ddce0572d9569c3129a64b6a` |

Expected report: ten stages, all `not-run`; `P01.count` reason `not-integrated`; P02–P09 reason `unavailable`; no `run_id`; contributions empty; edges empty; status `incomplete`; completed 0; not_run 10.

This case remains valid after the extension exists. Binding is not implied by placement.

## R02 — bound full ten-position report

Request bytes equal the T01 request: 3,258 bytes, SHA-256 `db81af5f5e6d72daff0848eec54070cc0dc51ea0d6e8d6c14b2a739c2ec88bc2`. Fixtures table empty. Plan has ten positions, including `P05.trajectory` and `P05.census`.

If `P01.count` is actually invoked, published, and trusted:

| Stage | Schedule | Other fields |
|---|---|---|
| `P01.count` | `completed` | `run_id` present, 32 lowercase hex, equal to the sealed invocation; `execution` `ok`; `publication` `accepted`; no `reason` |
| `P02.fit-rows` through `P09.correspond` | `not-run` | reason `unavailable`; no `run_id` |

Status `incomplete`. Counts: completed 1, blocked 0, not_run 9, routing_error 0, failed 0. Contributions empty. Edges empty. Edge items empty. Notes empty. Assumptions A1–A6. Limitations L1–L6.

The stand-in sorted report is 2,582 bytes, SHA-256 `b204ea85869ebbf2ecfca7577545fe2aabd42237ddc39273b45be917672f02e6`. A live report replaces only the stand-in `run_id` with the actual sealed identity and is then re-SORTed. The live digest is not fixed in advance. The live `run_id` is not the stand-in and is not the local normalization marker.

A completed `P01.count` does not make the full machine `complete`.

## R03 — declared P01.count subset

| Document | Bytes | SHA-256 |
|---|---|---|
| subset request | 365 | `72b6de14fcf915bb4de038f6b54aaba0ea2cb5188e9392dc3e96d7e13c5b6fed` |
| stand-in subset report | 1,622 | `8f60b7275af4d336484b4b388600ce1be927d9538bc9d5a5aee06624035e15e3` |

The subset request plans only `P01.count`, empty fixtures, empty requirements, and `edges` equal to the planned-inventory digest.

If that one stage completed: status `complete` inside the declared subset; completed 1; not_run 0. That subset `complete` is not full-machine `complete`. The full planned report remains the R02 incomplete case required by COORDINATOR_EXTENSION.md.

## Refusal and failure cases

| Case | Expected | Launch | Write |
|---|---|---|---|
| Unbound T01 | R01 report | no | no component section |
| Wrong or old manifest digest | `ConfigurationRefusal` | no | no |
| Wrong rule, architecture, version, schema, bundle, or command pin | `ConfigurationRefusal` | no | no |
| Mismatched real registry | `ConfigurationRefusal` | no | no |
| Missing artifact | `ConfigurationRefusal` or prepare refusal before execute | no successful launch | no completed record |
| Altered artifact | findings nonempty; refuse before trusted output | no trusted result | no |
| CountRequest pin mismatch | `ConfigurationRefusal` | no | no |
| Nonempty SourceRefs | refusal before launch | no | no |
| Unauthorized N or command | `InputRejection` or configuration refusal | no | no |
| Fixture substituted for the real request | `InputRejection` | no | no |
| Fixture mode request in real binding | mode separation refusal | no real launch | no |
| Unsafe path, work inside version root, anchor inside section | `ConfigurationRefusal` or `TrustRefusal` | no | no |
| Stale or mismatched ledger or anchor | `TrustRefusal` | no further launch | no completed report |
| Prepare unsealed | stage `not-run` `prepare-refused`; no `Stage.run_id` | allocated, not executed | no publication |
| Runner non-ok | stage `failed`; actual `run_id`; publication refused | yes | no trusted output STORE |
| Substituted or digest-mismatched result | stage `failed`; publication refused | yes | no |
| STORE conflict | no overwrite; `TrustRefusal` or ordinary refusal after intact-state check | — | no overwrite |
| Trust refusal after a sealed run | no completed `MachineReport` | — | evidence retained |

No fabricated completed record or `run_id` is written for an unavailable stage or a no-launch refusal.

## Unchanged earlier cases

T01–T28 fixture cases and the accepted coordinator, wrapper, CLI, exchange, runner, and sorter suites remain required regression. Fixture complete is not real complete. I-20 remains pending. §F.6 A and §F.8 remain not applicable.
