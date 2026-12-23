# PROJECT-10 CR-18 coordinator container and test-only design data

**Status: Assignment 16B design artifact. Not an approved mathematical container. Not production Python.** The Author authorized Assignment 16B on 2026-12-22. Canonical bytes live in [`data/`](data/). Accepted `machine_sorter.check` passed S.K1 through S.K11 for both containers. This file does not authorize implementation, a command-line program, an executable, a commit, or a push.

PROJECT-02 through PROJECT-09 containers are not transcribed. The planned inventory is static architecture metadata.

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

This is the CR-18 transcription of the G.5.10 request and report tables, with the labeled engineering fields of ED-17. `FixtureRef` primary key is (`fixture_id`, `document_sha256`), so one fixture may name several documents.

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

## 2. Test-only graph

| Item | Value |
|---|---|
| Ruleset | `p10-test` `1.0.0` |
| Schema | `p10-test.schema` `1.0.0` |
| Rule bytes | 14,188; SHA-256 `82bd2d727f4fba05b62129c22d0aa1e417e5a7b2f5c069b0bf8bd866b4810f8c` |
| Architecture bytes | 14,160; SHA-256 `4c4f1f8a0404a9a528c03f8a394cf4a86ff85face189ecd9ec67a845a8fc8624` |
| CHECK | S.K1–S.K11 pass |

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

These rows copy no mathematical column of PROJECT-01 through PROJECT-09. They are coordinator fixture verification only.

## 3. Planned inventory

`p10.planned-inventory.json` is 4,569 bytes, SHA-256 `6407bfa15270dc07a217265ae2ab9af4a0ca4856562bdaabde374ca1c1612b72`. It names the nine current real positions, the later P09 `project` and `losses` commands, and the G.6 carrying-edge identities. It is not a PROJECT-02 through PROJECT-09 container.

## 4. Checked fixture documents

| Document | Bytes | SHA-256 | Accepted operation |
|---|---|---|---|
| `T01.MachineRequest.json` | 2,845 | `4cbed8b39f4810c6780bac9ca18fa3491f063b5780e059364aa37aaef9a1a527` | SORT accepted |
| `T01.MachineReport.json` | 2,340 | `c501f19d6ebaddd9191e6c10dcace3558f6e9d87aa85d0fd7c0ac19b99e9d3c6` | SORT accepted |
| `F1.subset.MachineRequest.json` | 1,009 | `0a564f4996abf8a247d9fa8acb7b05f26f3e7dc9267cf47ea24b487fd9d63b45` | SORT accepted |
| `T28.MachineRequest.json` | 1,754 | `fadab25e9a6857c8663f74006d00ceffdaa09e1be525f5599ad3c7073fa1c8a7` | SORT accepted |
| `F1.ARequest.json` | 145 | `7c12440888d48b61b5a4df58764213b357d0a8003414a0344513eb34ac5fd1bc` | SORT accepted; seed 7 |
| `F1.DRequest.json` | 145 | `c57ca93aad04df1728613cd781c043c172c750e4138d2cb1348737e7d3dc9b2c` | SORT accepted; seed 7 |
| `F2.ARequest.json` | 146 | `401461816b81ab0074193f729c10d6c14e4de6f399b339edc9580a469878d91f` | SORT accepted; seed 11 |
| `F1.AResult.ok.json` | 202 | `89c9689b33620da0c316bc635a5bdcd7199c1bebacf8ada127c1212ebdae39c3` | SORT accepted; ROUTE E-AB `routed` and `complete` |
| `F1.AResult.absent.json` | 206 | `3ab226a356870792983f6587be9ce0803ada469221e0370092dbc11066118930` | SORT accepted; ROUTE E-AB `blocked` |
| `F1.BRequest.assembled.json` | 1,041 | `8ed5f332b4ebc006144b0fffd663a6ae2b7dd66521cccd50095657b8523910e7` | ASSEMBLE accepted `SortOutcome`; origin `upstream`; `source_run` `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` |

The run identity `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` is a design-data stand-in used only to SORT and ROUTE a producer document. It is not a live runner allocation. Later tests assert recorded equality and inequality of fresh identities. They do not invent those identities in advance.

The review-only construction script is `review/build_design_data_16b.py`. It is not coordinator Python.

## 5. What this transcription does not do

It does not implement PROJECT-10. It does not transcribe real PROJECT-02 through PROJECT-09 containers. It does not claim §F.8. A passing CHECK or SORT is not a proof.
