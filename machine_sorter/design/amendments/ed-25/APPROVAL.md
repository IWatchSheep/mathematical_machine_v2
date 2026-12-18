# ED-25 approval

**Status: approved design. The Author accepted the implementation on 2026-12-18. Publication is proposed and is not yet a commit.**

On 2026-12-18 the Author approved the ED-25 amendment, including the four engineering clarifications in the independent review, and authorized Assignment 14D. The same day ChatGPT recommended acceptance and the Author accepted the implementation. PROJECT-10 is not started.

The five frozen design documents were not edited. Their digests remain the table in `machine_sorter/design/FINGERPRINTS.md`. The original proposal files in this directory were not edited:

| File | Bytes | SHA-256 |
|---|---:|---|
| `REQUIREMENTS.md` | 9854 | `d2de0e29959ff3621e9dd56c92584795e8476bee3d0cd8469bba7edadc6126ec` |
| `PSEUDOCODE.md` | 5085 | `5bfde7de95da840efce06ed7e391d51e124a7821235467e59e1a8d79da88999e` |
| `EXPECTED_RESULTS.md` | 4081 | `6b1df851a0a422d013826a27b1cc02ab382324c43d26c83417cb15b444bbf4f8` |
| `CONSISTENCY.md` | 1396 | `506187a14d231bad9f1ec83bfb97a38209e25508a79dc49bce60f682728b268c` |
| `FLOWCHART_COMPARISON.md` | 1966 | `6936584ab43eb05e5e67aa6d67853394fbf25095e11a5ba0136e844c97524aa6` |

`INDEPENDENT_FLOWCHART.md` is the supplied independent flowchart, stored byte-identical. `FLOWCHART_COMPARISON_14D.md` compares that chart with the implementation. It does not replace `FLOWCHART_COMPARISON.md`.

## Four clarifications

1. The projected input bundle is a legal input section. Its owner is `META` and its command is `cross-check`. The request section is `MetaRuleset`. The result section is `MetaCheckResult`, a separate bundle with the required BOOL field `complete`. The same owner and command apply. The input writer id is `fixture` and its kind is `fixture`. The output writer id is `out`, its kind is `invocation`, and its component and command are `META` and `cross-check`. There is no invocation record and no output STORE. The schema id is `machine-sorter.meta` and the version is `1.0.0`. The rules document carries the description `S.V10 meta projection. Cross-check schema only. No mathematical result.` The architecture reference omits description. `SectionWriter.kind` keeps the bootstrap enumeration, including `job`. CHECK still rejects `job`. The schema shape does not erase it.
2. Empty and absent collections have no projected rows. A nonempty collection has at least one row. Every row carries the root `ruleset_id` and `version`. Every child is visited. Slots, sequences, optional states, and exactly one Literal variant are validated. Source ordinals and Literal ordinals are contiguous from 1. The inverse uses the sorted payload only.
3. The round trip covers every distinct CHECK-passing rule document used by the tests, both the rules bytes and the architecture bytes, the generated meta pair, and the fixed mixed witnesses. Invalid documents receive the specified refusal. The generated registry rejects bootstrap envelopes. The meta document is decoded with `machine-sorter.rules`, not with `machine-sorter.meta`.
4. `witnesses/MIXED_RULES.json` and `witnesses/MIXED_ARCHITECTURE.json` are the supplied independent bytes. The witness generator was re-run and its output matched those bytes. The four route and count digests in `EXPECTED_RESULTS.md` were not regenerated from the projection.

## Column placement

This is an engineering record of the approved representation. It does not add a mathematical object.

Key columns occupy the leading positions, in the §5.2 order, so the SORT key order is that order. `source_ordinal` follows the key. `ruleset_id` and `version` follow when they are not already in the key. The remaining bootstrap fields follow in registry order, skipping the three Literal lists. `EdgeStep` and `ArchEdgeStep` then carry `values_presence`, `ok_values_presence`, and `blocked_values_presence`.

`MetaCollection` has exactly `collection_id` and `presence`. Presence is `absent`, `empty`, or `nonempty`. `source_ordinal` is not a column of that table. The 26 collection ids are the bootstrap `Rules` fields after the root scalars, in that order. A different catalogue stops the projection rather than guessing a column.

Literal tables are `EdgeStepLiteral` and `ArchEdgeStepLiteral`. They are not catalogue collections. The child key is `edge_id`, `pipeline`, `step`, `slot`, `ordinal`. `ordinal` is 1-based within the slot. `source_ordinal` is 1-based emission order in that literal table. Exactly one of `int`, `rat`, `text`, and `bool` is present. The foreign keys `fk-edge-step-literal` and `fk-arch-edge-step-literal` bind `(edge_id, pipeline, step)` to the parent key, required, same-bundle.

Unit is the dash used by the bootstrap schema. Producers and consumers are `META`. Each table's `architecture_id` is `META.T.` followed by the table name. Required table fields have no minimum row count, so an empty list remains representable.

## Fixed witnesses

| File | Bytes | SHA-256 |
|---|---:|---|
| `INDEPENDENT_FLOWCHART.md` | 2378 | `f0b0ed9afb2f33b4ca16308d5b22cafe0795ea6fe600c94797181407a39498e6` |
| `witnesses/mixed_literal_witness.py` | 4023 | `5ccb0bf8342a6cb0a28ae56a90295378f14ddce26649f86f8d66be3153643714` |
| `witnesses/MIXED_RULES.json` | 4412 | `997aa22a8100208169aff64e5afc45e4b499c564edf6fba51090032ef31a873e` |
| `witnesses/MIXED_ARCHITECTURE.json` | 4388 | `741536c875b9c6ad9574ea30ea4025e40dcd30a10290f007709959aadee107f8` |
| `witnesses/WITNESS_RESULTS.txt` | 1095 | `34a96eafdd34790084969172b3db74626696c51f7bbf0f1ae442c3050aedb1eb` |

The route and count witnesses remain the four digests in the original `EXPECTED_RESULTS.md`.
