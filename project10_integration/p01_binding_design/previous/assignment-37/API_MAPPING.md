# PROJECT-10 real-mode P01.count binding API mapping

**Status: Assignment 37 design mapping. Not an implementation.** Accepted APIs are used. No new infrastructure API is proposed.

## PROJECT-10

| API | Proposed real-mode use |
|---|---|
| `run_machine(request_bytes, config)` | Unchanged public entry. Real bound path uses the deltas in PSEUDOCODE.md |
| `open_configuration` | Keep coordinator and inventory checks. When P01.count is integrated, also open p01.n6 pins and registries |
| `admit_request` | Keep MachineRequest decode. Real bound path requires an empty fixtures table |
| `bind_stage_plan` | Replace the unconditional real-available missing-contributor rejection for P01.count only |
| `_availability` | Unbound remains not-integrated. Bound-broken is configuration refusal |
| `route_contributions` / `build_input` | Real CountRequest uses p01.n6 registries and container, not TEST_COMMANDS |
| `invoke_stage` | Real path uses the installed artifact, CountResult registry, and p01.n6 STORE arguments |
| `encode_report` | Unchanged coordinator container and report writer |
| `recover` | Unchanged independently held head |

## INFRA-01

| API | Use |
|---|---|
| `decode_document` | Exact `Document` before field reads |
| `encode_document` / `incoming` / `tagged` | Report and design-data encode |
| `Document` / `Rejection` / `RegistryFault` | Exact return types |

## INFRA-02

| API | Use |
|---|---|
| `call_record` | Eleven keyword fields. `CallerFault` is an exception |
| `call_digest` | Digest supplied to `prepare` |
| `Runner.verify_artifact` | Returns a tuple. `len(findings) == 0` means accept |
| `Runner.prepare` | Fresh work directory under the work root |
| `Runner.execute` | Isolated process of the installed executable |
| `Runner.publish` | Called by STORE output. Destination strictly inside an approved root |

The coordinator does not import the PROJECT-01 core. Direct native invocation is not `Runner.execute`.

## INFRA-03

| API | Use |
|---|---|
| `check` / `read_rules` / `generate` / `registry_for` | p01.n6 and coordinator containers |
| `tag` / `sort` | CountRequest, CountResult, MachineRequest, MachineReport |
| `WriterContext` | CountRequest uses approved writer kind `fixture` (ED-37-5). CountResult uses invocation from `expected_invocation` |
| `store("input", ...)` | Keywords: `fixture_or_edge_bytes`, `source_context`, `offered_bytes`, `section_root`, four container arguments |
| `store("output", ...)` | Keywords: `runner`, `result`, `offered_bytes`, `expected_invocation`, `section_root`, four container arguments |
| `load` | Consumption uses the trusted head |
| `assemble` / `route` | Not used for P01.count input. No incoming DATA edge |

STORE of a real result uses the coordinator sealed invocation `run_id`. The local normalization marker is not that identity.

## Pins

See [`CONTAINER.md`](CONTAINER.md). The original candidate digest is not the runtime manifest pin.
