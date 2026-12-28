# PROJECT-10 real-mode P01.count binding expected results

**Status: Assignment 37C independently fixed expectations. Not implementation results.** These values are derived before any coordinator binding implementation. A later actual output is compared with these expectations. It does not rewrite them. Live `run_id` values are not invented in advance. The stand-in `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` is a design-data identity used only to SORT completed-stage reports. It is not a live runner allocation. The earlier originals are preserved in [`previous/assignment-37/`](previous/assignment-37/), [`previous/assignment-37a/`](previous/assignment-37a/), and [`previous/assignment-37b/`](previous/assignment-37b/). R02 and R03 success bytes are unchanged.

Pinned bytes are in [`data/`](data/). Identities are [`data/IDENTITIES.txt`](data/IDENTITIES.txt). Those files are unchanged by Assignments 37B and 37C. The negative stand-in reports are in [`negative/`](negative/), with identities in [`negative/IDENTITIES.txt`](negative/IDENTITIES.txt). Assignment 37C did not change them.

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

When ED-37B-2 returns `unbound`, the accepted T01 documents remain:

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

## Negative reports

This matrix fixes the `P01.count` row of every bound run that returns a `MachineRun` without completing. `Stage` also has `fixture_id` `real` and `stage_id` `P01.count`. `blocked_by` is absent in every case.

| Case | Event | `schedule` | `run_id` | `execution` | `publication` | `reason` |
|---|---|---|---|---|---|---|
| N01 | TAG or SORT of the pinned request refused | `routing-error` | absent | absent | absent | `routing defect` |
| N02 | input STORE ordinary refusal, held state intact | `routing-error` | absent | absent | absent | the STORE status; stand-in `normalization-mismatch` |
| N03 | `prepare` returned no invocation | `not-run` | absent | absent | absent | `prepare-refused` |
| N04 | `execute` returned a status other than `ok` | `failed` | sealed id | that status | `refused` | `publication not attempted` |
| N05 | `output.json` cannot be read | `failed` | sealed id | `ok` | `refused` | `output unreadable` |
| N06 | bytes differ from the sealed output digest | `failed` | sealed id | `ok` | `refused` | `output digest mismatch` |
| N07 | bytes are not a CountResult Document | `failed` | sealed id | `ok` | `refused` | `output decode failure` |
| N08 | producer or input provenance differs | `failed` | sealed id | `ok` | `refused` | `output provenance mismatch` |
| N09 | Count row differs from 6, 32, 4 | `failed` | sealed id | `ok` | `refused` | `count row mismatch` |
| N10 | any other difference from the 417-byte witness | `failed` | sealed id | `ok` | `refused` | `output witness mismatch` |
| N11 | output STORE ordinary refusal, held state intact | `failed` | sealed id | `ok` | `refused` | the STORE status; stand-in `publication` |

N04 has nine statuses: `artifact-refused`, `stale-output`, `start-failed`, `timeout`, `abnormal-termination`, `input-error`, `internal-error`, `missing-output`, `invalid-output`.

The status is `incomplete` in every case. Contributions, edges, edge items, and notes are empty. Assumptions and limitations are unchanged. In R02 the other nine positions stay `not-run` / `unavailable`.

| Schedule of `P01.count` | Scope | completed | blocked | not_run | routing_error | failed |
|---|---|---|---|---|---|---|
| `completed` | R02 | 1 | 0 | 9 | 0 | 0 |
| `completed` | R03 | 1 | 0 | 0 | 0 | 0 |
| `routing-error` | R02 | 0 | 0 | 9 | 1 | 0 |
| `routing-error` | R03 | 0 | 0 | 0 | 1 | 0 |
| `not-run` | R02 | 0 | 0 | 10 | 0 | 0 |
| `not-run` | R03 | 0 | 0 | 1 | 0 | 0 |
| `failed` | R02 | 0 | 0 | 9 | 0 | 1 |
| `failed` | R03 | 0 | 0 | 0 | 0 | 1 |

### Pinned stand-in reports

Each report was built twice: by the accepted `encode_report`, and by editing only the `P01.count` row and the status row of the pinned success stand-in as plain JSON. The two results are byte-identical. A live report replaces the stand-in `run_id`, and in N02 and N11 the STORE status, and is then re-SORTed. N01 and N03 have no live value, so their live reports equal the pinned bytes.

| Case | R02 bytes and SHA-256 | R03 bytes and SHA-256 |
|---|---|---|
| N01 | 2,526; `1f86be74f347cd60340ce73338574390ca032b0433abbd2c72b15ad1d8e850c0` | 1,568; `353440e8516319c87bb8b9eb5204a1c70c1fc31729be7492728484d61ba7fea9` |
| N02 | 2,534; `ef4a0a9326b7f132a6f2d3c925e7b4cb6ddfd2568bcc5dbeb51bec5406ea84db` | 1,576; `3a5ebc80dc51112015f3730af1d57dc7212fd2eb8e04b56d2fafb533b93fe64b` |
| N03 | 2,522; `b13a71f52ab61f8449b93609d33117b5075b4a1b36a285482b9512e6829495a8` | 1,563; `e52181eb43f841c5bacc617e5b1602c3a143597b17931238af3857dd15e22c7e` |
| N04 `artifact-refused` | 2,629; `719bcd58a17fa6ee96d466f7af5ea24af1e8594a30a420a94688c419ec587aa3` | 1,671; `72f70b8d954f3f6fb6c43062f1ad2862c7ffdbd84e35ad9759898e9c9fa94a91` |
| N04 `stale-output` | 2,625; `54cecf499d1c49377398cb50b624d18c3126f471a072c6790a2b6e6ee447a6ad` | 1,667; `ee2b247b431ae224604dea83abcd7cfd6ac092ed4e6b9303f8838cd542d62942` |
| N04 `start-failed` | 2,625; `a95e3a2b30450d35705cc9756e0d3ee04bf93f098ac9ef381572d2e0614fab70` | 1,667; `07ee2997f6b98ad00de27c01d07253782fef3ce2ce529ff6c4c4ac5d4f4d613f` |
| N04 `timeout` | 2,620; `3659c3fe038be5bb1f79da1a3aa709a09623c5ff5908d44bbd8d1e6b0e6665a3` | 1,662; `24b1688d755bf8435d89277399bcb59238805fcdeaf4db05ff6998e0598690e4` |
| N04 `abnormal-termination` | 2,633; `ced23e84e7bfde13d1a178fd5dafa8bd22cedf25ea6733a9b0596d5e7cd7461e` | 1,675; `b13c81f4e8c016768b245bba99f0c313b91db5372751c39e3775f81de728ef6d` |
| N04 `input-error` | 2,624; `58d0427446c8619eec8e412fdfa5123c86f5fcf44ce96293a6442778dfd029bc` | 1,666; `17cb8f496739d1710d87234a6ae8efee8982e2750aaf36e43515e579755e5601` |
| N04 `internal-error` | 2,627; `c07b4ea5a75fe2f77f22096ab04d389e6724e8357782506ca5f2a34ac0ec1d4f` | 1,669; `ee6b8dead1d598158bc0b1c1f40639cc3d804764169276d1f6e7e715f848aba5` |
| N04 `missing-output` | 2,627; `87cd01206fd084627aa7c15b074f28ed177534ec8c7656a6ec5f787bff6c917c` | 1,669; `66c56d9aeadfa5a5c919c902ed5263e7d99beb8701dff43130eb08a3254631fd` |
| N04 `invalid-output` | 2,627; `a52fac4bbbe557fa6da39be4c5ef33ecf21daf9ed072cf76bf021f05a676a0fb` | 1,669; `69100c8550bd2aca80a65a4e37e45f5a5dd98bae2e58c3a2d6c9526699407f08` |
| N05 | 2,607; `1f2f783ceb34eb656304285f15a23461496a546c81ecf565d2aad2c43d9c8d59` | 1,649; `c3def08de36c488a1b5a9b62d87215248933f0750f26f0210c964688b114b92a` |
| N06 | 2,612; `40193b4549e44d2e43423f0c9c500a2c45cfe3c16e64d198bce2e515a1d7fed2` | 1,654; `b2c1c3d6a3720fdbc38ea1ed69323ac9a04edf027fd7b57ec1817cc58ec55f49` |
| N07 | 2,611; `5ea86939fa9ff7b96d201b1c5650c4a93636883aa4fc8be66e0a772e6d0e530c` | 1,653; `3646a791b0736c877afaa7f5867a67653c36eb0aaa761b209d9d4ab6a077f700` |
| N08 | 2,616; `14b5c60f0b1f6c0a54fde24d346bb4b0da678c89759c4ae03ddfdd3a9617b654` | 1,658; `b6a186d2c1e684f913f1d7e5d2612972b1f7fc8613f0f114ab4aa9eeb8a419af` |
| N09 | 2,608; `51b276388a28533bbd6da4461b71c20361beffd804fb85b5b52ba506e08cab9c` | 1,650; `b7ff7bcc26e719c5f6f5031abede2ff05735bd657c255ab4be607040e64a49e4` |
| N10 | 2,613; `a7acf4e9dee3069539cbc476142a9bc6b77392d0eafdc83b326cab7823329554` | 1,655; `38616dcbb1fdff38d804d7aedff3be050fbf2fda2f8c93001d0d09e130b98865` |
| N11 | 2,601; `1e59363a257693c5fc12074e6061048d7a6baed6ae1e76fccbc035a438f15ad9` | 1,643; `393cd553fad5f839bfd2b36a61109b65527b583f4f857f6b0a33b626c2f825b8` |

### Reports are returned only with intact trust

N01 through N11 apply only when the final integrity check of ED-37B-7 passes. If the installed identity, the anchor, or the ledger is broken at that point, the result is `TrustRefusal` and there is no report. For example, `execute` returning `artifact-refused` because the installed files changed becomes `TrustRefusal`, because the final check still finds the change.

## Evidence by phase

`stage_id` and `fixture_id` hold the admitted plan row in every case. `execute_attempted` starts as `false` and `launch_observed` as `no`. For the other fields `None` means that nothing was obtained. No field is inferred.

| Point reached | `prepare` | `allocated_run_id` | `run_id` | `execute_attempted` | `launch_observed` | `execution` | `output_sha256` | `publication_rows` |
|---|---|---|---|---|---|---|---|---|
| ledger admission refused | `None` | `None` | `None` | `false` | `no` | `None` | `None` | `None` |
| N01, N02 | `None` | `None` | `None` | `false` | `no` | `None` | `None` | `None` |
| N03 | `refused` | present | `None` | `false` | `no` | `None` | `None` | `None` |
| `prepare` raised | `raised` | `None` | `None` | `false` | `no` | `None` | `None` | `None` |
| `execute` raised | `sealed` | present | present | `true` | `not-proven` | `None` | `None` | `None` |
| N04 `artifact-refused`, `stale-output` | `sealed` | present | present | `true` | `no` | that status | `None` | `None` |
| N04 `start-failed` | `sealed` | present | present | `true` | `not-proven` | that status | `None` | `None` |
| N04, other six | `sealed` | present | present | `true` | `yes` | that status | `None` | `None` |
| N05 through N10 | `sealed` | present | present | `true` | `yes` | `ok` | present | `None` |
| N11, status `publication` | `sealed` | present | present | `true` | `yes` | `ok` | present | 23 rows |
| N11, another status | `sealed` | present | present | `true` | `yes` | `ok` | present | `None` |
| completed | `sealed` | present | present | `true` | `yes` | `ok` | present | `not-exposed` |

`exit_code` is present only when the runner recorded one. It is absent for `artifact-refused`, `stale-output`, `start-failed`, and `timeout`, and may be absent for `abnormal-termination`.

### STORE evidence

The same rules apply to the input and the output. The verified identity is `instance_id`, `seq`, and `head` from the ledger row.

| STORE event | `store_called` | `store_status` | `store_claim` | Verified identity | Result |
|---|---|---|---|---|---|
| not reached | `false` | `None` | `None` | `None` | by the earlier phase |
| ordinary refusal, held state intact | `true` | that status | `None` | `None` | N02 or N11 |
| ordinary refusal, held state broken | `true` | that status | `None` | `None` | `TrustRefusal` |
| accepted, every check passed | `true` | `accepted` | present | present | verified |
| accepted, a candidate or read-back check failed | `true` | `accepted` | present | `None` | `TrustRefusal` |
| raised, or returned another type | `true` | `None` | `None` | `None` | `TrustRefusal` `uncertain STORE` |

When output STORE returns a `Publication`, all twenty-three rows, `accepted`, the findings, the CSV digest, and `destination_unchanged` are recorded, including when the held state is then found broken and the result is `TrustRefusal`.

## Availability decision

Each row is decided before any pin is read, anything is written, or anything is launched.

| Availability table in real mode | Decision |
|---|---|
| accepted T01 table; empty table; two-tuple P01 `not-integrated` only | `unbound`; R01 exactly; the absent `real` key raises nothing |
| T01 table plus a well-formed `fixture` key | `unbound`; R01 exactly; the key is ignored |
| `real` P01 `integrated`, others as in T01 | `bound` |
| `real` and two-tuple P01 both `integrated` | `bound` |
| `real` P01 `integrated`, two-tuple P01 `unavailable` | `conflicting availability keys` |
| `real` P01 `unavailable`, two-tuple P01 `integrated` | `conflicting availability keys` |
| the same conflict on another command, P01 absent | `conflicting availability keys` |
| two-tuple `integrated` only, P01 or another command | `legacy availability cannot bind` |
| `real` `integrated` on another command, with P01 absent, unbound, or bound | `foreign integrated command` |
| `fixture` key `integrated`; `real` key `fixture-only`; unknown qualifier or value; non-text value; non-tuple key; non-dict table | `malformed availability` |

## Trust transaction

In every refused row the anchor stays at the held pair and the evidence stays in place.

| STORE evidence | Expected |
|---|---|
| valid source-free input, no sibling | verified; anchor advances to the new pair |
| valid native output, no sibling | verified; `instance_id` = `run_id` = sealed id; anchor advances |
| second run in the same root | verified; four entries; new input instance id and new `run_id` |
| input with a wrong or absent stage, a malformed `in-` id, or a `run_id` | `TrustRefusal` |
| wrong writer kind, rules digest, ruleset, component, or fixture digest | `TrustRefusal` |
| contributor sibling, recorded or unrecorded | `TrustRefusal` |
| output with a stage, a fixture digest, or an id that differs from the sealed id | `TrustRefusal` |
| exception, non-`StoreOutcome`, wrong reported head, or two appends | `TrustRefusal` |
| stale temporary, orphan section, changed section byte, removed entry | `TrustRefusal` |
| anchor deleted, rolled back, or with a leftover temporary | `TrustRefusal` |
| anchor malformed, or unreadable after it was admitted | `TrustRefusal` `malformed anchor` |
| foreign entry that is coherently chained and anchored | `TrustRefusal` at admission |
| raw sorter `Container` passed to the inspector or `recover` | not permitted; it raises `AttributeError` in accepted code |

## Admission refusals

| Case | Expected | Plan binding | Ledger read |
|---|---|---|---|
| Malformed `MachineRequest` bytes | `InputRejection` `malformed MachineRequest`, unchanged | not called | no |
| Edge rule set not approved | `InputRejection` `edge rule set not approved`, unchanged | not called | no |
| Unknown fixture identity in the request | `InputRejection` `fixture identity mismatch`, unchanged | not called | no |
| Trusted request registry fault | `ConfigurationRefusal` `trusted registry fault`, unchanged | not called | no |
| Plan binding refuses | that refusal, unchanged | called once | no |

## Trusted pair not established

Each case returns the first `TrustRefusal` with its original reason and evidence. There is no `MachineReport`. The anchor file is not written. `bound_run.pair` is `None`, `bound_run.final.held_state` is `not-established`, and the attempt record is in its initial state.

| Case | Reason |
|---|---|
| Anchor file malformed: empty, not canonical, wrong field, or `seq` 0 with a head | `malformed anchor` |
| `read_anchor` returns `None` after the evidence was admitted | `malformed anchor` |
| Anchor leftover temporary | `untrusted leftover evidence` |
| Held pair in the configuration differs from the anchor | `conflicting independently held records` |
| Held pair other than `(0, "")` in the configuration, anchor absent | `missing independently held anchor` |
| Anchor absent, ledger not empty | `unexpected store` |
| Ledger verifies at the anchor, but an entry is foreign | `cross-mode or foreign ledger` |

If the installed files are also broken, that finding is added to `bound_run.final.installed_identity`. The first reason does not change.

## Refusal and failure cases

| Case | Expected | Launch | Write |
|---|---|---|---|
| Unbound T01 | R01 report | no | no component section |
| Wrong or old manifest digest | `ConfigurationRefusal` | no | no |
| Wrong rule, architecture, version, schema, bundle, or command pin | `ConfigurationRefusal` | no | no |
| Mismatched real registry, absent bundle, non-dict generate, failed CheckReport | `ConfigurationRefusal` | no | no |
| Malformed, conflicting, legacy-only, or foreign availability | `ConfigurationRefusal` | no | no |
| Extra, missing, or wrongly typed trusted configuration key | `ConfigurationRefusal` | no | no |
| Section root or anchor parent does not exist | `ConfigurationRefusal` | no | no |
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
| Input STORE ordinary refusal with intact prior state | N02 | no | no overwrite |
| Prepare unsealed | N03; allocation id diagnostic only | no; `execute` not called | input already committed |
| Sealed record differs from the trusted call | `TrustRefusal` | before execute: no | input retained |
| Runner non-ok | N04 | by status: `no`, `not-proven`, or `yes` | input retained; no output STORE |
| Unreadable, substituted, or digest-mismatched result | N05 through N10 | yes | input retained |
| Output STORE ordinary refusal with intact prior state | N11 | yes | input retained; no overwrite |
| STORE conflict or uncertain trust after a sealed run | no completed `MachineReport` | — | evidence retained; no overwrite |
| Changed installed identity, anchor, or ledger at the final check | `TrustRefusal`; no report, whatever the stage result was | — | evidence retained; never repair |
| Coordinator-container recover of a `p01.n6` ledger | `TrustRefusal` | — | no |

No fabricated completed record or `run_id` is written for an unavailable stage or a no-launch refusal. After input STORE, later failures do not promise no writes and do not roll back.

## Unchanged earlier cases

T01–T28 fixture cases and the accepted coordinator, wrapper, CLI, exchange, runner, and sorter suites remain required regression. Fixture complete is not real complete. I-20 remains pending. §F.6 A and §F.8 remain not applicable.
