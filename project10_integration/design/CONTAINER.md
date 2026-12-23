# PROJECT-10 CR-18 coordinator container and test-only design data

**Status: approved Assignment 17 design data. Not an approved mathematical container.** The Author accepted the PROJECT-10 design on 2026-12-22 and authorized Assignment 17. Canonical bytes live in [`data/`](data/) and are unchanged from Assignment 16C. Accepted `machine_sorter.check` passed S.K1 through S.K11 for both containers. This file does not authorize a command-line program, an executable, a commit, or a push.

The Assignment 16B transcription is preserved in [`previous/assignment-16b/CONTAINER.md`](previous/assignment-16b/CONTAINER.md). PROJECT-02 through PROJECT-09 containers are not transcribed. The planned inventory is static architecture metadata.

## 1. Coordinator container

| Item | Value |
|---|---|
| Ruleset | `p10.coordinator` `1.0.0` |
| Schema | `p10.coordinator.schema` `1.0.0` |
| Command | `machine` of `P10` |
| Request | `MachineRequest` |
| Result | `MachineReport` |
| Rule bytes | 15,029; SHA-256 `097581baef26b9c2f3bf2ecaf6a2116f4ee60bda77c56652ca56f1997676f0ee` |
| Architecture bytes | 14,980; SHA-256 `5bec183fee5864f41f6fc808ed8e8ccb26090647687e736db2964bcf802cfc79` |
| CHECK | S.K1–S.K11 pass |

These coordinator bytes are unchanged from Assignment 16B. This is the CR-18 transcription of the G.5.10 request and report tables, with the labeled engineering fields of ED-17. `FixtureRef` primary key is (`fixture_id`, `document_sha256`), so one fixture may name several documents.

### Request fields

| Field | Kind | Presence |
|---|---|---|
| `fixtures` | table `FixtureRef` | required, min 0 |
| `plan` | table `StagePlan` | required, min 1 |
| `requirements` | table `StageRequirement` | required, min 0 |
| `edges` | scalar SHA | required |

### Report fields

| Field | Kind | Presence | Note |
|---|---|---|---|
| `stages` | table `Stage` | required, min 1 | G.5.10 |
| `contributions` | table `Contribution` | required, min 0 | outcomes only |
| `edges` | table `EdgeCheck` | required, min 0 | G.5.10 |
| `edge_items` | table `EdgeCheckItem` | required, min 0 | ED-17; G.5.10 C |
| `notes` | table `StageNote` | required, min 0 | ED-17 |
| `status` | table `MachineStatus` | required, min 1, max 1 | `status_id` `machine` |
| `assumptions` | table `Assumption` | required, min 6, max 6 | A1–A6 |
| `limitations` | table `Limitation` | required, min 1 | stated limits |

`Stage.blocked_by` and `EdgeCheck.to_run` are wire-optional. Coordinator admission enforces the stronger presence contract (ED-20). Rule language 1.1.0 expressed every table used here. No CR-19 stop was required.

Interface version `1` is not this schema version.

Admission decodes `MachineRequest` with `registry_for(generate(rule_document), "MachineRequest")`. Report admission uses `registry_for(..., "MachineReport")`. Passing the bare generated schema record raises `RegistryFault`.

## 2. Test-only graph

| Item | Value |
|---|---|
| Ruleset | `p10-test` `1.0.0` |
| Schema | `p10-test.schema` `1.0.0` |
| Rule bytes | 14,188; SHA-256 `82bd2d727f4fba05b62129c22d0aa1e417e5a7b2f5c069b0bf8bd866b4810f8c` |
| Architecture bytes | 14,160; SHA-256 `4c4f1f8a0404a9a528c03f8a394cf4a86ff85face189ecd9ec67a845a8fc8624` |
| CHECK | S.K1–S.K11 pass |

These test-only bytes are unchanged from Assignment 16B. The existing writers already express `ORequest` fixture seed and optional `E-AO` token. No synthetic-rule correction was required.

| Command | Component | Request | Result |
|---|---|---|---|
| `emit_a` | `FA` | `ARequest` | `AResult` |
| `emit_d` | `FD` | `DRequest` | `DResult` |
| `take_b` | `FB` | `BRequest` | `BResult` |
| `join_c` | `FC` | `CRequest` | `CResult` |
| `pair_e` | `FE` | `ERequest` | `EResult` |
| `opt_o` | `FO` | `ORequest` | `OResult` |

| Edge | Producer | Consumer | Policy | Blocked when |
|---|---|---|---|---|
| `E-AB` | `FA` `AResult` | `FB` `BRequest` | required | `Token.status` `absent` |
| `E-BC` | `FB` `BResult` | `FC` `CRequest` | required | — |
| `E-AC` | `FA` `AResult` | `FC` `CRequest` | optional | `Token.status` `absent` |
| `E-AE` | `FA` `AResult` | `FE` `ERequest` | required | `Token.status` `absent` |
| `E-DE` | `FD` `DResult` | `FE` `ERequest` | required | `Chip.status` `absent` |
| `E-AO` | `FA` `AResult` | `FO` `ORequest` | optional | `Token.status` `absent` |

`ORequest.seed` is required and is supplied by the fixture. `E-AO` carries `token` only. These rows copy no mathematical column of PROJECT-01 through PROJECT-09. They are coordinator fixture verification only.

## 3. Planned inventory

`p10.planned-inventory.json` is 6,196 bytes, SHA-256 `ae399fa8b2f519e935ffa15b94680ee02afa582311b0c4a6db19a851572bb133`. Trusted configuration holds that digest independently of the request. Admission hashes the actual inventory bytes and refuses a one-byte change even when `request.edges` is rewritten to match the changed bytes.

T01 invocation positions, distinct from project numbers:

| Stage identity | Component | Command | Request | Result |
|---|---|---|---|---|
| `P01.count` | `P01` | `count` | `CountRequest` | `CountResult` |
| `P02.fit-rows` | `P02` | `fit-rows` | `FitRowsRequest` | `FitRowsResult` |
| `P03.merge` | `P03` | `merge` | `MergeRequest` | `MergeResult` |
| `P04.row1` | `P04` | `row1` | `Row1Request` | `Row1Result` |
| `P05.trajectory` | `P05` | `trajectory` | `TrajectoryRequest` | `TrajectoryResult` |
| `P05.census` | `P05` | `census` | `CensusRequest` | `CensusResult` |
| `P06.arithmetic` | `P06` | `arithmetic` | `ArithmeticRequest` | `ArithmeticResult` |
| `P07.journey` | `P07` | `journey` | `JourneyRequest` | `JourneyResult` |
| `P08.outcome` | `P08` | `outcome` | `OutcomeRequest` | `OutcomeResult` |
| `P09.correspond` | `P09` | `correspond` | `CorrespondRequest` | `CorrespondResult` |

`P05.trajectory` produces curves, knots, samples, and shapes. It does not produce `CensusRow`. `I-13` originates from `P05.census`. `P09.correspond` therefore binds `I-13`, `I-14`, and `I-20`.

Later approved commands remain planned and are not executed by T01: P01 `describe`, `equal-partitions`, `refine`, `join-meet`; P02 `fit-set`, `skeleton`; P05 `refine`; P08 `catalogue`; P09 `project`, `losses`. Bundle names follow §G.4.3 `<Command>Request` / `<Command>Result`. The inventory is not a PROJECT-02 through PROJECT-09 container.

Carrying-edge producer and consumer commands match §G.6 and §G.5.1–9, including required or optional mode.

## 4. Checked fixture documents

| Document | Bytes | SHA-256 | Accepted operation |
|---|---|---|---|
| `T01.MachineRequest.json` | 3,258 | `db81af5f5e6d72daff0848eec54070cc0dc51ea0d6e8d6c14b2a739c2ec88bc2` | SORT accepted |
| `T01.MachineReport.json` | 2,521 | `cf3d8481ba6bc9dd34d69143a8072284c9b93af0ddce0572d9569c3129a64b6a` | SORT accepted |
| `F1.subset.MachineRequest.json` | 1,009 | `0a564f4996abf8a247d9fa8acb7b05f26f3e7dc9267cf47ea24b487fd9d63b45` | SORT accepted |
| `T05.MachineRequest.json` | 809 | `d945fff690dfce37c5f272453190ec1ee69ee43ffcf1abe647984ddf8f965eb7` | SORT accepted |
| `T28.MachineRequest.json` | 1,879 | `752b7b27fb67ea00751dea945080c9c3b1d1c1ef30997d251013c7f01599153d` | SORT accepted |
| `F1.ARequest.json` | 145 | `7c12440888d48b61b5a4df58764213b357d0a8003414a0344513eb34ac5fd1bc` | SORT accepted; seed 7 |
| `F1.DRequest.json` | 145 | `c57ca93aad04df1728613cd781c043c172c750e4138d2cb1348737e7d3dc9b2c` | SORT accepted; seed 7 |
| `F1.ORequest.json` | 145 | `ed9369fed48cef3fca25ff211d66c566ede9ac7417fb707a4670b89e3781dba7` | TAG/SORT accepted; seed 7 |
| `F2.ARequest.json` | 146 | `401461816b81ab0074193f729c10d6c14e4de6f399b339edc9580a469878d91f` | SORT accepted; seed 11 |
| `F1.AResult.ok.json` | 202 | `89c9689b33620da0c316bc635a5bdcd7199c1bebacf8ada127c1212ebdae39c3` | SORT accepted; ROUTE E-AB and E-AO `routed` and `complete` |
| `F1.AResult.absent.json` | 206 | `3ab226a356870792983f6587be9ce0803ada469221e0370092dbc11066118930` | SORT accepted; ROUTE E-AB and E-AO `blocked` |
| `F1.BRequest.assembled.json` | 1,041 | `8ed5f332b4ebc006144b0fffd663a6ae2b7dd66521cccd50095657b8523910e7` | ASSEMBLE accepted `SortOutcome`; origin `upstream`; `source_run` `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` |
| `F1.ORequest.assembled.present.json` | 1,050 | `6dd6e901d87fc8a5c8618b2f4550541393d5e94227eec34f80375392acb92b16` | ASSEMBLE accepted; seed 7; token present |
| `F1.ORequest.assembled.absent.json` | 145 | `ed9369fed48cef3fca25ff211d66c566ede9ac7417fb707a4670b89e3781dba7` | ASSEMBLE accepted; seed 7; token absent |

T28 names `F1.ARequest`, `F1.DRequest`, and `F1.ORequest`. T05 names `F1.ARequest` and `F1.ORequest`. A T28 plan that omits the O fixture is an input rejection before launch.

The run identity `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` is a design-data stand-in used only to SORT and ROUTE a producer document. It is not a live runner allocation. Later tests assert recorded equality and inequality of fresh identities. They do not invent those identities in advance.

The review-only construction script is `review/build_design_data_16c.py`. It is not coordinator Python.

## 5. What this transcription does not do

It does not implement PROJECT-10. It does not transcribe real PROJECT-02 through PROJECT-09 containers. It does not claim §F.8. A passing CHECK or SORT is not a proof.
