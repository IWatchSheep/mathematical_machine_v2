# ED-25 expected results

**Status: proposed witnesses. The projection has not been implemented, and S.V10 has not been run.**

A missing run is not a pass. `meta.sv10_status` remains `complete: false`.

## Fixed source witnesses

These bytes are the current test documents, encoded by the accepted exchange through `pair`. They are inputs to the future round-trip. They were not produced by a meta projection.

| Document | Bytes | SHA-256 |
|---|---:|---|
| `pair(route_rules())` rules | 6121 | `ff52d4543d5b7cdaf9aed0cc456b2cde5df0edab7ffdd7423b752c4c5e91b246` |
| `pair(route_rules())` architecture | 6166 | `046773d2adce2be7f1a12eaee89cb9c86136a27cc8647d976b2da5d8f243e6f2` |
| `pair(count_rules())` rules | 1128 | `2afb7924e40cb754e89c7af6421aeac4330f011b87717cc4633b7efa34b6661f` |
| `pair(count_rules())` architecture | 1148 | `4cc817ccdc2ad9b7f1ed548b334aed2bcb8c154dd56304446f1fb9d0ce9b95f4` |

The route document is the witness that uses all three Literal slots. Its `I-01` / `main` steps project as follows. Every unlisted slot on these steps is `absent`, with no child row.

| Step | Op | Slot | Presence | Child |
|---|---|---|---|---|
| 1 | start | all three | absent | none |
| 2 | filter | `values` | nonempty | ordinal 1, kind `text`, text `A` |
| 3 | expect | all three | absent | none |
| 4 | join | all three | absent | none |
| 5 | filter | `values` | nonempty | ordinal 1, kind `text`, text `G` |
| 6 | status | `ok_values` | nonempty | ordinal 1, kind `text`, text `fitted` |
| 6 | status | `blocked_values` | nonempty | ordinal 1, kind `text`, text `unconstrained` |
| 7 | join | all three | absent | none |
| 8 | expect | all three | absent | none |

The architecture document projects those same steps into `ArchEdgeStep` and `ArchEdgeStepLiteral`, not into the normal tables.

The count document has no edges. All three presence columns are unused because it has no EdgeStep rows. Its `edges` collection is absent, not empty: the builder omits an empty root list. The inverse must omit `edges`, not write `[]`.

## Round-trip obligation

After implementation, each of the four documents above, the generated `machine-sorter.meta` rule document, and that document's architecture reference must pass `sv10_round_trip`. The comparison is canonical payload bytes. Shuffling projection rows while keeping keys and `source_ordinal` must keep the same canonical projection. Changing the text `fitted` to `other` must change the rebuilt payload.

A further CHECK-passing source, written at implementation time and not invented here, must carry one `int`, one `rat`, one `text`, and one `bool`, including `0` and `false`, on structurally valid steps. Separate steps may be required where one column's type cannot hold every literal kind. Until that document's bytes and digest are recorded, S.V10 is not complete.

## Negative cases

Each case is a refusal, and none of them is a successful round-trip.

| Case | Result |
|---|---|
| Nonempty slot with no child | `literal-presence` |
| Child present while the slot is `absent` or `empty` | `literal-presence` |
| `literal_kind` `text` with `int` present, or with no value | `literal-variant` |
| Ordinals `1, 3` or a repeated ordinal | `literal-ordinal` |
| Child whose (`edge_id`, `pipeline`, `step`) has no parent | `literal-parent` |
| Two rows with one semantic key | `duplicate-key` |
| `source_ordinal` gap or duplicate | `ordinal` |
| Catalogue id missing, repeated, or unknown | `collection-identity` |
| Normal EdgeStep row placed only in `ArchEdgeStep` | the rebuilt normal collection loses that row, so the payload differs or the inverse reports `data-loss` |
| `bool` `false` omitted, or `int` `0` omitted | payload differs |
| A rational written as text | `literal-variant` or a different payload |
| An extra value column | `literal-variant` |
| Unknown slot name | `literal-variant` |

The trusted reader of every source remains `machine-sorter.rules` 1.1.0. A generated `machine-sorter.meta` registry must reject those source bytes.
