# PROJECT-01 integration API mapping

**Status: Assignment 19A design mapping.** This file names the accepted APIs the later wrapper and coordinator binding use. It does not authorize implementation.

## Accepted PROJECT-01 core

Import from `project01_ordered_units`. The wrapper calls only these public operations for the five commands:

| Command | Core calls |
|---|---|
| `describe` from cuts | `chain_from_cuts`, then `describe` |
| `describe` from compositions | `chain_from_composition`, then `describe` |
| `equal-partitions` with `d` | `equal_partition` |
| `equal-partitions` without `d` | `equal_partitions` |
| `refine` | `chain_from_cuts` for each row, then `refines` twice |
| `join-meet` | `chain_from_cuts`, then `boolean_join` and `boolean_meet` |
| `count` | `partition_count`, `equal_partition_count` |

`equal_partition_join`, `all_segmented_chains`, and `positive_divisors` remain core operations. The five commands do not expose the equal-partition join. `positive_divisors` may be used only as a check, not as a second count algorithm. The count command uses the accepted count functions.

## INFRA-01

| API | Use |
|---|---|
| `decode_document` | Admit request bytes against `registry_for` of the request bundle |
| `encode_document` | Write the result or the error document |
| `incoming` / `tagged` / `provenance` | Typed encode constructors. Direct `Incoming(...)` is refused |
| `canonical_bytes` / `fingerprint` | Identity of an accepted document |
| `fingerprint_of_bytes` | Hash of exact request bytes for provenance |
| `rejection_package` | Error document and problems CSV. `type-constraint` maps to `InputError` / `schema` |

Limits: `BYTE_LIMIT` 1048576, `MAX_DEPTH` 32, `MAX_DIGITS` 100. A Boolean is not an integer. JSON `null` is never used.

## INFRA-02

| API | Use |
|---|---|
| `call_record` | Trusted call identity |
| `Runner.prepare` | Fresh directory, input write, sealed invocation |
| `Runner.execute` | Isolated process; working directory is the fresh directory |
| `Runner.publish` | Twenty-three comparisons; only `ok` is publishable |

The child arguments are the absolute executable, the command, `--input`, the absolute input path, `--output`, and the absolute partial path.

## INFRA-03

| API | Use |
|---|---|
| `check` | Rule and architecture check of an n-specific container |
| `generate` / `registry_for` | Bundle registries, separately for request and result |
| `tag` / `sort` | Request and result organization. Empty `sources` are omitted |
| `assemble` | Later edge assembly; PROJECT-01 has no incoming DATA edge now |
| `store` / `load` | Section publication and verified reload. Offered `sources: []` is `normalization-mismatch` |

Rule-set table name `Count` is F-2. Bundle name remains `CountResult`. Pins are in `CONTAINER.md`.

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
