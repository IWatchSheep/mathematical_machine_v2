# PROJECT-01 integration API mapping

**Status: Assignment 20A library mapping of the Author-approved design.** This file names the accepted APIs the library wrapper uses. Assignment 20A corrects wrapper-boundary checks only. Command-line mapping and coordinator binding remain later gates.

## Accepted PROJECT-01 core

Import from `project01_ordered_units`. The wrapper calls only these public operations for the five commands:

| Command | Core calls |
|---|---|
| `describe` from cuts | `chain_from_cuts`, then `describe` |
| `describe` from compositions | `chain_from_composition`, then `describe` |
| `equal-partitions` with `d` | `equal_partition`, after remainder, ID, and materialization preflight |
| `equal-partitions` without `d` | `equal_partitions` |
| `refine` | `chain_from_cuts` for each row, then `refines` twice |
| `join-meet` | `chain_from_cuts`, then `boolean_join` and `boolean_meet` |
| `count` | `partition_count`, `equal_partition_count` |

`equal_partition_join`, `all_segmented_chains`, and `positive_divisors` remain core operations. The five commands do not expose the equal-partition join. `positive_divisors` may be used only as a check, not as a second count algorithm. The count command uses the accepted count functions. Remainder and quotient on `n` and `d` are size guards only.

## INFRA-01

| API | Use |
|---|---|
| `decode_document` | Admit request bytes against `registry_for` of the request bundle. Exact `Document` before field reads |
| `encode_document` | Write the result or the error document |
| `incoming` / `tagged` / `provenance` | Typed encode constructors. Direct `Incoming(...)` is refused |
| `canonical_bytes` / `fingerprint` | Identity of an accepted document |
| `fingerprint_of_bytes` | Hash of exact request bytes for provenance |
| `fault` | P01.E1 uses `fault("type-constraint", location, message=...)`. `"schema"` is not a fault class |
| `rejection_package` | Error document and problems CSV. `type-constraint` maps to `InputError` / `schema` |
| `Document` / `Rejection` / `RegistryFault` | Exact return types. SORT rejection rows are not `Fault` objects |

Limits: `BYTE_LIMIT` 1048576, `MAX_DEPTH` 32, `MAX_DIGITS` 100. A Boolean is not an integer. JSON `null` is never used.

## INFRA-02

| API | Use |
|---|---|
| `call_record` | Trusted call identity |
| `Runner.prepare` | Fresh directory, input write, sealed invocation. `run_id` is 32 lowercase hex |
| `Runner.execute` | Isolated process; working directory is the fresh directory. Child arguments: executable, command, `--input`, input path, `--output`, partial path |
| `Runner.publish` | Twenty-three comparisons; only `ok` is publishable |

The child arguments after the executable are five tokens. The later CLI derives `run_id` from the work-directory basename. The library wrapper does not call the runner.

## INFRA-03

| API | Use |
|---|---|
| `check` | Rule and architecture check of an n-specific container. Failed CHECK is exit 1 |
| `generate` / `registry_for` | Bundle registries, separately for request and result |
| `tag` / `sort` | Request and result organization. Empty `sources` are omitted. TAG must return bytes before SORT |
| `WriterContext` | Fixture context for requests. Invocation context for results. Empty `run_id` is refused |
| `SortOutcome` | Accepted outcome required. Rejection rows are converted, not treated as exchange faults |
| `assemble` | Later edge assembly; PROJECT-01 has no incoming DATA edge now |
| `store` / `load` | Section publication and verified reload. Offered `sources: []` is `normalization-mismatch`. STORE uses the coordinator sealed invocation |

Rule-set table name `Count` is F-2. Bundle name remains `CountResult`. Pins are in `CONTAINER.md`. SORT is not X.V1–X.V4 source verification.

The library local normalization marker is `ffffffffffffffffffffffffffffffff`. It is not a runner `run_id`.

The library entry is `project01_ordered_units.wrapper.wrap`. It returns `WrapperOutcome`. Production pin admission uses the four approved inventory rows. Those rows are exposed as a read-only mapping. `TrustedPin` and `NormalizationContext` fields are checked for exact types before lookup or hashing. `generate` must return a mapping that contains both bundle registries. An accepted SORT payload is an exact `Tagged` value. `read_rules` admits the checked rule document before `generate`. The published `project01_ordered_units.__init__` exports remain the mathematical core only.

## PROJECT-10

| API | Use |
|---|---|
| `run_machine` | Later real invocation of `P01.count`, after the coordinator extension |
| trusted configuration | mode, pins, availability, calls, runner, inventory digest |
| T01 | Remains the real-mode unavailability baseline until integration is authorized and bound |
| `bind_stage_plan` | Currently rejects a real available stage as a missing contributor |

The coordinator does not import the PROJECT-01 core.

## Inventory pins

| Item | Value |
|---|---|
| Planned inventory | `project10_integration/design/data/p10.planned-inventory.json` |
| Inventory SHA-256 | `ae399fa8b2f519e935ffa15b94680ee02afa582311b0c4a6db19a851572bb133` |
| First real position | `P01.count` / `count` / `CountRequest` / `CountResult` |
| Later P01 commands | `describe`, `equal-partitions`, `refine`, `join-meet` |
| I-20 | producer P01 `count` → consumer P09 `correspond`; pending |
