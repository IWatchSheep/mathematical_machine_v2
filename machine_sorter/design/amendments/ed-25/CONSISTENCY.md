# ED-25 consistency

**Status: Grok's comparison. Not ChatGPT's independent reading.**

| Passage | Amendment |
|---|---|
| REQUIREMENTS §12: meta is generated from the bootstrap schema and is not the trusted reader | The meta document is a bootstrap document. GENERATE runs only after that trusted CHECK. The generated registry is not used to read the source |
| REQUIREMENTS §12: lists of objects are not generated | The three Literal lists are child rows of scalar columns. No new list-of-object column is generated |
| REQUIREMENTS §5.2: `S.T.Literal` is carried by its owner | The owner key is `edge_id`, `pipeline`, `step`, plus `slot` and `ordinal` |
| README §G.4.4.2: lists hold scalars; KEY is the only structured column | Unchanged. ED-25 does not put a Literal inside KEY |
| ED-21: Arch* tables mirror comparison columns in a second document | Normal and Arch projections are separate tables. The meta rule set has its own architecture reference |
| S.V2: payload equality, not whole-envelope equality | The round-trip compares canonical payload bytes |
| Frozen S.V10 sentence: the meta bytes are not in the design | Still true of the five frozen files. This amendment names the binding and does not claim those bytes have been generated |

No frozen fingerprint changes. No governing mathematical statement is rewritten. Implementation is a later authorization.
