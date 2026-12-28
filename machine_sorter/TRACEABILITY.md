# INFRA-03 traceability

**Status: implementation map of the accepted sorter, published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50`.** This file points from the frozen design to the Python. It is not a second specification. The five design documents were not edited to match the program.

ChatGPT's flowchart text is the prefix of [`design/FLOWCHART.md`](design/FLOWCHART.md). The Assignment 14 notes are appended after that prefix.

| Design step | Python |
|---|---|
| S.OP.READ | `read_rules` in `container.py` |
| S.OP.CHECK, S.K1–S.K11 | `check` and `check.py`. `CHECKS` is the mutation seam |
| S.OP.GENERATE | `generate` in `generate.py`. One schema per bundle, because one exchange registry root is one bundle |
| Trusted container, ED-19 | `open_container`. Every use rederives the digests, CHECK, and GENERATE |
| S.OP.TAG | `tag` and `tag_payload` |
| S.OP.SORT, steps 3–10 | `sort` and `sort_tagged`. `STEPS` is the mutation seam |
| Placements, ED-6 | `SortOutcome.placements`, beside the payload |
| S.OP.ROUTE | `route` in `route.py`. `ROUTE_STEPS["expect"]` is the cardinality seam |
| Contribution checks 3–6, ED-18 | `_contribution_checks`. A failure is `routing-error` and the structured rows are kept |
| S.OP.ASSEMBLE, ED-8 | `assemble`. Routing-error, then blocked, then waiting, then unauthorized-writer, then contribution-conflict, then one SORT |
| Fixture failure | The `SortOutcome` is returned. It is not given an edge outcome |
| S.OP.STORE output, ED-12 | `store_output`. The writer comes from `expected_invocation`. The stored bytes are the offered document |
| S.OP.STORE input, ED-22 | `store_input` and `_derive_request`. Payload scope, then document scope |
| Lock, ED-23 | `_acquire` before the final name. An existing lock is `ledger-busy` and creates no final file |
| Link | `_link`. File-exists is `section-exists`. Any other link failure is `store-unsupported` |
| Ledger, ED-20 and ED-24 | `verify_ledger_snapshot`, `append_entry`, `_entry_bytes` |
| S.OP.LOAD | `load`. No trusted head yields `chain-intact-unanchored` and the truncation sentence. A supplied head is compared with the current head digest |
| Runner publication, ED-5 and ED-13 | `runner.publish(result, offered_bytes, staging, expected_invocation)` after the lock. A mismatch of `output_sha256` asks `publish` before the lock so the returned record is the runner's refusal, and `publish` does not write |

The output-hash mismatch calls `publish` on an unused staging name so the refusal is the runner's `Publication`. The pseudocode says that call is not asked to store other bytes. The runner's comparisons refuse the publication, and the final path is not created.

Input instance ids are `in-` plus `secrets.token_hex(16)`. Ledger names are `ledger/<seq>.json` with no leading zero. `ledger/01.json` is not sequence 1.

Restart acceptance is re-verification of the files and the chain. There is no stored accepted bit and no HMAC input. A final file without a ledger entry stays on disk. LOAD reports `section-unrecorded`. A later STORE of that path reports `section-exists`.

## Assignment 14A

These corrections follow the frozen design. The five design documents were not edited.

| Defect | Python |
|---|---|
| S14-01, ED-10 | `_store_preflight` refuses a link or an unsafe ancestor before `_acquire`. `_ensure_real_directory` creates one missing level at a time |
| S14-02 | An assembled writer is permitted only when every contributor is permitted for that section, including the stage command |
| S14-03, ED-18 | `assemble` returns an exchange `Rejection`, a `CheckReport`, a stopped check, or a failed `SortOutcome` before `waiting` |
| S14-04, ED-24 | `_find_instance` on the verified snapshot refuses a removed file as `section-exists` and does not recreate it |
| S14-05 | A fixture claim that differs from the digest of the verified bytes is `not-accepted`. The stored `fixture_sha256` is that digest |
| S14-06, ED-19 | Supplied rule bytes that do not open or decode are returned as that refusal. Raw bytes are returned only when rules are omitted |
| S14-07 | A source key is the declared primary key. A destination unit other than the dash is retained |
| X.V1 through X.V4 | `verify_sources` compares producer bytes. Missing bytes are `identity_only` |
| Contributors | `ledger/<seq>.contributors.json` is linked before the entry. `contributors_sha256` is its digest |

## Assignment 14B

These corrections follow the frozen design. The five design documents were not edited. `contributions` names the verified inputs an assembled STORE already required. It is not a new mathematical input.

| Boundary | Python |
|---|---|
| S14B-01, N-5 | `store_input` accepts only an input section and a fixture, edge, or assembled `WriterContext`. An invocation context is `unauthorized-writer` before derivation and does not call `publish` |
| S14B-02, N-1 | An assembled STORE re-runs ASSEMBLE on the contributor bytes. A substituted request is `not-accepted` or `normalization-mismatch` |
| S14B-03, ED-24 | The snapshot reads each `contributors` sibling. A missing, changed, non-canonical, or wrong-sequence sibling is `ledger-mismatch`. A link is the runner finding |
| S14B-04 | ASSEMBLE binds a fixture claim to the source bytes before waiting, and a tagged wrapper must name this ruleset and bundle |
| S14B-05 | LOAD with supplied rules compares the ledger ruleset, bundle, owner, command, and direction with that container before decoding |
| S14B-06, X.V1–X.V4 | `verify_sources` requires the declared primary key and compares a fixture copied value. An unbound comparison is `identity_only` |
| S.V10 | `meta.sv10_status` records that the round-trip is not complete. `EdgeStep` literal lists are lists of objects, which §12 does not generate |

## Assignment 14C

The direct-edge correction follows the frozen input procedure: SORT for a fixture, ASSEMBLE for an edge. The five original design documents were not edited. At the close of Assignment 14C, ED-25 was the proposed S.V10 amendment in `design/amendments/ed-25/` and it was not implemented. Assignment 14D is the following section.

| Boundary | Python |
|---|---|
| S14C-01, N-1, §17.6 | `store_input` derives an edge request with `assemble` of the producer bytes. A supplied destination document is not that request. The stored writer remains the edge context |
| S14C-02 | `assemble` admits a contribution only when its kind is `fixture` or `edge` and equals the writer kind. An edge also requires the same `edge_id` and the edge's destination bundle. A mismatch is `not-accepted` before the bytes are decoded and before `waiting` |
| S.V10 | The ED-25 package names the projection tables, pseudocode, flowchart comparison, and expected results. `sv10_status` remains incomplete |

## Assignment 14D

The Author approved ED-25, including the four engineering clarifications, on 2026-12-18. The five frozen design documents and the five original proposal files were not edited. The Author accepted the projection on 2026-12-18. It is published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50`. It is not a public operation.

| Step | Python |
|---|---|
| Trusted meta pair | `meta_documents` in `meta.py`. CHECK uses the bootstrap reader |
| Column specs | `specification`. An unsupported bootstrap shape raises `MetaBlocked` |
| Projection | `project_rules`. The meta registry is not the reader |
| Literal children | `EdgeStepLiteral` and `ArchEdgeStepLiteral`. The three lists stay non-columns |
| TAG and SORT | `sv10_round_trip` calls `tag` and `sort` |
| Inverse | `invert` uses the sorted payload only |
| Payload comparison | `canonical_rules_bytes` |
| Status | `sv10_status` reports `complete: true`. The Author accepted the implementation. It is published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50` |
