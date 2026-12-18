# ED-25 implementation comparison

**Status: comparison of the supplied independent flowchart with the Assignment 14D program. Not an acceptance.**

The independent flowchart is `INDEPENDENT_FLOWCHART.md`. Its bytes are the file supplied with the review. This comparison does not edit that file, `FLOWCHART_COMPARISON.md`, or the five frozen design documents.

The program follows the chart's order. The trusted branch builds and approves the meta pair before GENERATE. The cross-check branch retains the bootstrap canonical payload, projects, then uses TAG and SORT, then inverts the sorted payload and compares canonical bytes. A refusal is returned at the gate where the chart says refuse. A rejected source is not given a successful round trip.

| Chart step | Program |
|---|---|
| Bootstrap schema plus known semantic keys | `specification` reads `rules_schema` and the ED-25 key table |
| Generate ordinary meta rule and architecture pair | `meta_documents` |
| Decode pair using the fixed bootstrap reader | `read_rules` inside `open_container` |
| CHECK all and approved digests | `open_container` compares the digests, then `check` |
| GENERATE meta projection registry | `generate` inside `open_container` |
| Original bytes | the document argument of `sv10_round_trip` |
| Fixed bootstrap decode | `read_rules` |
| Retain independent canonical source payload | `canonical_rules_bytes` before projection |
| Project root and catalogue presence | `_project_payload` writes the root scalars and `MetaCollection` |
| Project semantic keys, typed fields, and source ordinals | `_project_parent` |
| Project Literal slot presence and child ordinals | the three presence columns and `_project_literal` |
| TAG and universal SORT | `tag` and `sort`, with the fixture writer from `meta_writer` |
| Accepted projection | a failed `SortOutcome` or exchange refusal is returned |
| Validate bindings and invert | `invert` reads only the sorted payload |
| Canonical encode with the fixed bootstrap | `canonical_rules_bytes` of the rebuilt payload |
| Canonical payload equals the independent source | byte comparison in `sv10_round_trip` |
| All distinct accepted documents, including meta | `test_assignment_14d.py` corpus, both sides, plus the meta pair and the mixed witnesses |
| Negative cases | `invert` and `project_rules` return the named refusal |

SORT orders by the typed semantic key. `invert` restores collection order from `source_ordinal` and restores each Literal slot from the child `ordinal`. Those two orders are not the same operation.

The generated `machine-sorter.meta` registry is the SORT registry for the projection. It is not the reader of the source, and it is not the reader of the meta rule document. Both of those documents stay on `machine-sorter.rules` 1.1.0.

No acceptance of the sorter follows from a projection, a classification, or a passing test.
