# ED-25 flowchart comparison

**Status: Grok's comparison for review. Not ChatGPT's independent flowchart.**

The frozen flowchart is `machine_sorter/design/FLOWCHART.md`. Its prefix is ChatGPT's text. This file does not edit it.

## What the frozen chart already says

The trusted-container chart ends with two successors of GENERATE:

- SORT, TAG, ROUTE, ASSEMBLE, STORE, LOAD
- Meta round trip, cross-check only

That split is ED-25's boundary. The meta successor is not on the trusted path. The frozen chart does not name the projection tables, the Literal children, or the payload comparison. Those steps are the amendment.

## Steps the amendment adds on the cross-check side only

```mermaid
flowchart TD
 A[Bootstrap decode of the source document] --> B{Decode accepted?}
 B -->|No| X[Return that refusal]
 B -->|Yes| C[Project root, 26 collections, scalar lists, Literal children]
 C --> D[CHECK and GENERATE machine-sorter.meta by the trusted bootstrap path]
 D --> E[TAG and SORT the projection]
 E --> F[Invert from the sorted payload without calling project]
 F --> G{Canonical bootstrap payload bytes equal?}
 G -->|No| Y[payload-mismatch]
 G -->|Yes| H[S.V10 accepted for this document]
```

## Comparison

| Frozen chart | ED-25 |
|---|---|
| Fixed bootstrap registry, then CHECK, then GENERATE | Unchanged. Meta does not become that registry |
| Meta round trip is a separate successor | Unchanged. The new chart is that successor, expanded |
| SORT orders typed keys and does not overwrite | The projection uses those keys. `source_ordinal` restores collection order after SORT |
| Envelope is excluded from the TAG equality | The S.V10 comparison is payload bytes, as S.V2 already says |
| No Literal table is drawn | `EdgeStepLiteral` and `ArchEdgeStepLiteral` are the added tables |

ChatGPT's independent flowchart of this amendment is still to be written. This comparison is the input to that reading.
