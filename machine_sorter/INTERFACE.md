# INFRA-03 interface

**Status: interface version 1 of this repository. The implementation is accepted and published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50`.** The Author approved the Assignment 14 amendment and authorized this implementation on 2026-12-17. Assignment 14C corrects the direct-edge and contribution-kind boundaries from the Assignment 14B review. The Author approved the ED-25 amendment, including the four engineering clarifications, and authorized Assignment 14D on 2026-12-18. On 2026-12-18 ChatGPT recommended acceptance and the Author accepted the implementation. This version is not rule language `1.1.0`, and it is not the exchange wire `format_version` `1.0.0`. This file does not authorize a commit, a push, PROJECT-10, a command-line program, or an executable.

The contract is the frozen design in [`design/`](design/). This file names the Python spelling. The sorter does not perform a mathematical operation, convert a unit, guess a missing value, or overwrite a conflicting record.

Import from `machine_sorter`. The standard library is the only dependency. The exact exchange and the process runner are imported and not modified. There is no command-line program.

`store` is the public storage operation. `load` is the public read. Both are named in `__all__`.

## Records

| Record | Meaning |
|---|---|
| `WriterContext` | Trusted writer argument. It is not read from a `SourceRef`. Kinds are `invocation`, `fixture`, `edge`, and `assembled` |
| `SortOutcome` | `accepted`, `rejections`, `csv_bytes`, `document_bytes`, `placements`, `payload`. A refusal has `document_bytes` `None` |
| `StoreOutcome` | `status`, and the fields that status uses: `scope`, `publication`, `seq`, `sha256`, `size`, `head`, `rejections`, `csv_bytes`, `document`, `truncation` |
| `RouteOutcome` | `outcome`, `records`, `rejections`, `csv_bytes`, `problems`, `identity_only`, `step`, `sources` |
| `CheckReport` | `passed`, `rows`, `csv_bytes`. An exchange rejection is returned unchanged and is not this record |
| `PresentSource` | One assemble contribution: contributor id, kind, context, producer bytes, and optional edge id |
| `StageContext` | Destination bundle, caller, and command for assemble |

An exchange `Rejection` is returned unchanged. No sorter row is added beside it.

## Operations

| Python name | Role |
|---|---|
| `check` | S.OP.CHECK. Bootstrap decode, then S.K1 through S.K11 |
| `tag` | S.OP.TAG. One record per present cell, row, scalar, or empty table |
| `sort` | S.OP.SORT. Decode the tagged document, then the numbered checks |
| `route` | S.OP.ROUTE. One edge, rederived from the approved container |
| `assemble` | S.OP.ASSEMBLE. Present contributions, then one request sort |
| `generate` | S.OP.GENERATE. One schema per bundle. The root name is the bundle |
| `read_rules` | S.OP.READ. The hand-written bootstrap registry |
| `store` | S.OP.STORE. `role` is `input` or `output` |
| `load` | S.OP.LOAD. Re-verifies the ledger. It does not trust an HMAC key |

`store("output", ...)` takes `runner`, `result`, `offered_bytes`, `expected_invocation`, `section_root`, and the four container arguments: rule bytes, architecture bytes, and the two trusted digests. The writer is built from `expected_invocation`. `runner.publish` is the accepted four-argument call, and its destination is a staging name.

`store("input", ...)` takes `fixture_or_edge_bytes`, `source_context`, `offered_bytes`, `section_root`, and the four container arguments. The writer kind is `fixture`, `edge`, or `assembled`, and the section role is input. An invocation context is `unauthorized-writer` and does not call `publish`. A fixture request is derived by SORT of the verified fixture bytes. An edge request is derived by ASSEMBLE of the verified producer bytes, and the stored writer remains that edge context. An assembled request is derived by ASSEMBLE of the contributor bytes. `contributions`, when supplied, is the list of `(WriterContext, bytes)` pairs. When it is omitted and there is one contributor, `fixture_or_edge_bytes` is that contributor's bytes. When `offered_bytes` is `None`, the stored bytes are the derived request. A different offered document is `normalization-mismatch` and nothing is stored.

`normalize` is the S.V2 comparison helper used by storage. It is not a ninth mathematical operation. The S.V10 round trip is `machine_sorter.meta.sv10_round_trip`. It is not a public operation and it is not in `__all__`.

## Storage statuses

`accepted`, `normalization-mismatch`, `unauthorized-writer`, `ledger-busy`, `section-exists`, `section-unrecorded`, `section-modified`, `ledger-mismatch`, `chain-intact-unanchored`, `hard-link`, `link-entry`, `special-file`, `store-unsupported`, `unsafe-path`, `publication`, and `not-accepted`.

`publication` carries the runner's `Publication`. No sorter spelling is added for that refusal. `normalization-mismatch` has scope `payload` or, for an input whose payloads match and whose document bytes differ, scope `document`.

A section root is a forward-slash absolute path that already passes the runner's lexical check. A backslash is refused. It is not rewritten.
