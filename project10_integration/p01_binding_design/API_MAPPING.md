# PROJECT-10 real-mode P01.count binding API mapping

**Status: Assignment 37C design mapping. Not an implementation.** Accepted APIs are used. No new infrastructure API is proposed. The earlier originals are preserved in [`previous/assignment-37/`](previous/assignment-37/), [`previous/assignment-37a/`](previous/assignment-37a/), and [`previous/assignment-37b/`](previous/assignment-37b/).

## PROJECT-10

| API | Proposed real-mode use |
|---|---|
| `run_machine(request_bytes, config)` | Unchanged public entry. Real bound path uses the deltas in PSEUDOCODE.md. Returns `MachineRun`, `ConfigurationRefusal`, `InputRejection`, or `TrustRefusal` |
| `open_configuration` | Unbound: receives the caller's configuration unchanged. Bound: receives a coordinator-made mapping with pinned digests, `calls` `{}`, and `runner` `None`. It tests only that those two keys exist. ED-37B-3 |
| `generated_registry` | Exact Document, exact dict, required bundle, exact registry. `registry_for` KeyError is a configuration refusal |
| `admit_request` | Keep MachineRequest decode. Real bound path requires an empty fixtures table and an ED-37-8 request identity. Returns a pair, `InputRejection`, or `ConfigurationRefusal`. The type is checked before unpacking. ED-37C-1 |
| `bind_stage_plan` | Replace the unconditional real-available missing-contributor rejection for P01.count only. Uses the normalized decision |
| `_availability` | Bound path uses the normalized decision and does not read the table. Unbound keeps this lookup, which cannot reach an integrated value after normalization. ED-37B-2 |
| `route_contributions` / `build_input` | Real CountRequest uses p01.n6 registries and container, not TEST_COMMANDS |
| `invoke_stage` | Real path uses the coordinator-owned Runner, CountResult registry, `p01.n6` STORE arguments, and the reasons of ED-37B-5 |
| `inspect_store_outcome` | Called after the coordinator's candidate checks. Receives the byte-bearing view of ED-37B-1. `contributors` omitted. Persists the anchor when it succeeds |
| `admit_anchor_evidence`, `load_trusted_snapshot`, `read_anchor` | Held-state recheck before each STORE, after each refusal, and before return. `read_anchor` returns `(0, "")` for an absent file and `None` for a malformed or unreadable one. `load_trusted_snapshot` reads a `None` sequence with no head as an empty store, so it is never called without a pair. ED-37C-2 |
| `TrustRefusal(reason, evidence)` | Reason and original evidence keys kept. One key, `bound_run`, is added |
| `route_stage.RuntimeContainer` | Model for the view. Not reused, because it is fixed to `p10-test` |
| `encode_report` | Unchanged coordinator container and report writer. Returns canonical sorted report. Not STORE. Requires `reason` on every routing-error, not-run, and failed row, and `run_id`, `execution`, and `publication` on every completed and failed row |
| `recover` | Unchanged public signature. Real component recovery uses the same byte-bearing view and the independently held head |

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
| `Runner.execute` | One attempt for a sealed invocation. `artifact-refused` and `stale-output` return before the process function. `start-failed` does not prove a start. An exception leaves the launch `not-proven`. ED-37C-3 |
| `Runner.findings`, `Runner.evidence` | Public diagnostics for one allocated run. No private attribute is read |
| `Runner.publish` | Called by STORE output. Destination strictly inside an approved root |

The coordinator does not import the PROJECT-01 core. Direct native invocation is not `Runner.execute`. No Runner API is added.

## INFRA-03

| API | Use |
|---|---|
| `check` / `read_rules` / `generate` / `registry_for` | p01.n6 and coordinator containers. `check` returns exact `CheckReport` |
| `open_container` | Returns a sorter `Container` with `rules`, `architecture`, `registry`, two digests, and `index`. It has no `rule_bytes` and no `architecture_bytes`. Used to validate the view, never passed to inspection or recovery |
| `tag` / `sort` | CountRequest, CountResult comparison, MachineRequest, MachineReport |
| `WriterContext` | CountRequest uses approved writer kind `fixture` (ED-37-5). CountResult uses invocation from `expected_invocation` with no `to_stage` |
| `store("input", ...)` | Keywords: `fixture_or_edge_bytes`, `source_context`, `offered_bytes`, `section_root`, four container arguments. STORE allocates `in-` instance id |
| `store("output", ...)` | Keywords: `runner`, `result`, `offered_bytes`, `expected_invocation`, `section_root`, four container arguments. Compares normalized payload and publishes original full bytes. `StoreOutcome.publication` is set only for a refused publication |
| `StoreOutcome` | `status`, `seq`, `head`, `sha256`, `size`, and `publication` are captured before inspection. It has no instance id. Its values are a claim until the ledger row is verified. ED-37C-3 |
| `Publication` | Public `accepted`, `rows`, `findings`, `csv`, and `destination_unchanged`. `csv` is text; its digest is taken over UTF-8 |
| `load` | Consumption uses the trusted head |
| `assemble` / `route` | Not used for P01.count input. No incoming DATA edge |

STORE of a real result uses the coordinator sealed invocation `run_id`. The local normalization marker, the report SORT sentinel, and the design stand-in are not that identity. CountResult SORT bytes are not published.

## Pins

See [`CONTAINER.md`](CONTAINER.md). The original candidate digest is not the runtime manifest pin. The CountResult SORT digest is not the published result digest.
