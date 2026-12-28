# PROJECT-10 real-mode P01.count binding API mapping

**Status: Assignment 37A design mapping. Not an implementation.** Accepted APIs are used. No new infrastructure API is proposed. The Assignment 37 originals are preserved in [`previous/assignment-37/`](previous/assignment-37/).

## PROJECT-10

| API | Proposed real-mode use |
|---|---|
| `run_machine(request_bytes, config)` | Unchanged public entry. Real bound path uses the deltas in PSEUDOCODE.md. Returns `MachineRun`, `ConfigurationRefusal`, `InputRejection`, or `TrustRefusal` |
| `open_configuration` | Keep coordinator and inventory checks. When P01.count is integrated, also open p01.n6 pins and registries |
| `generated_registry` | Exact Document, exact dict, required bundle, exact registry. `registry_for` KeyError is a configuration refusal |
| `admit_request` | Keep MachineRequest decode. Real bound path requires an empty fixtures table and an ED-37-8 request identity |
| `bind_stage_plan` | Replace the unconditional real-available missing-contributor rejection for P01.count only |
| `_availability` | Bound real path uses the mode-qualified key. Unbound remains not-integrated. Bound-broken is configuration refusal |
| `route_contributions` / `build_input` | Real CountRequest uses p01.n6 registries and container, not TEST_COMMANDS |
| `invoke_stage` | Real path uses the coordinator-owned Runner, CountResult registry, and p01.n6 STORE arguments |
| `inspect_store_outcome` | Receives the p01.n6 container view with `index` and four pin arguments |
| `encode_report` | Unchanged coordinator container and report writer. Returns canonical sorted report. Not STORE |
| `recover` | Unchanged public signature. Real component recovery uses the p01.n6 container and independently held head |

## INFRA-01

| API | Use |
|---|---|
| `decode_document` | Exact `Document` before field reads |
| `encode_document` / `incoming` / `tagged` | Report and design-data encode |
| `Document` / `Rejection` / `RegistryFault` | Exact return types |

## INFRA-02

| API | Use |
|---|---|
| `Runner(registry, roots)` | Coordinator constructs and owns the real Runner with the generated CountResult registry and `[work_root, section_root]` |
| `call_record` | Eleven keyword fields. `CallerFault` is an exception |
| `call_digest` | Digest supplied to `prepare`. Not taken from the request |
| `Runner.verify_artifact` | Returns a tuple. `len(findings) == 0` means accept. Artifact and manifest must lie strictly inside an approved root |
| `Runner.prepare` | `approved_root` exactly a Runner root. Fresh work directory under the work root |
| `Runner.execute` | Isolated process of the installed executable |
| `Runner.publish` | Called by STORE output. Destination strictly inside an approved root |

The coordinator does not import the PROJECT-01 core. Direct native invocation is not `Runner.execute`. No Runner API is added.

## INFRA-03

| API | Use |
|---|---|
| `check` / `read_rules` / `generate` / `registry_for` | p01.n6 and coordinator containers. `check` returns exact `CheckReport` |
| `open_container` | Real STORE and recover use the ready p01.n6 `Container`, including `index` |
| `tag` / `sort` | CountRequest, CountResult comparison, MachineRequest, MachineReport |
| `WriterContext` | CountRequest uses approved writer kind `fixture` (ED-37-5). CountResult uses invocation from `expected_invocation` with no `to_stage` |
| `store("input", ...)` | Keywords: `fixture_or_edge_bytes`, `source_context`, `offered_bytes`, `section_root`, four container arguments. STORE allocates `in-` instance id |
| `store("output", ...)` | Keywords: `runner`, `result`, `offered_bytes`, `expected_invocation`, `section_root`, four container arguments. Compares normalized payload and publishes original full bytes |
| `load` | Consumption uses the trusted head |
| `assemble` / `route` | Not used for P01.count input. No incoming DATA edge |

STORE of a real result uses the coordinator sealed invocation `run_id`. The local normalization marker, the report SORT sentinel, and the design stand-in are not that identity. CountResult SORT bytes are not published.

## Pins

See [`CONTAINER.md`](CONTAINER.md). The original candidate digest is not the runtime manifest pin. The CountResult SORT digest is not the published result digest.
