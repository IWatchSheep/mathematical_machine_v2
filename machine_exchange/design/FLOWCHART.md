# INFRA-01 — ChatGPT's independent flowchart specification

Status: proposed for joint design review; not authorization to implement.
Source: Author's original README, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. Source-derived branches cite §F.2.6 E-C/E-D/E-G.1, §G.1.1–2, §G.1.5–6, §G.4.1–3, §G.4.4 S.V8/S-AR-8, §G.11 AR-5/AR-11 and §G.4.4.14 F-3. Later §G governs §F. This is a source-based independent interpretation, not a blind review (the handover and proposed engineering conventions were already visible). It is not a transcription of the old implementation. Node IDs are permanent review handles, not Python names.

## F1 — Document admission and strict decoding

```mermaid
flowchart TD
 A1[Caller supplies document bytes and schema registry] --> A2{Registry structurally valid?}
 A2 -->|No| A3[Return caller fault; no document]
 A2 -->|Yes| A4{Valid UTF-8 and admitted JSON syntax?}
 A4 -->|No| A8[Located rejection; no payload]
 A4 -->|Yes| A5[Read one complete value; retain token locations and object pairs]
 A5 --> A6{Duplicate key, float, nonfinite token, null, or invalid token?}
 A6 -->|Yes| A8
 A6 -->|No| A7{Exactly one top-level object and no trailing non-whitespace?}
 A7 -->|No| A8
 A7 -->|Yes| A9[Proceed to F2]
 A8 --> E1[Proceed to F5]
```

A2 is an engineering guard for E-D.1. E-D.3 requires duplicate-key, nonfinite and float rejection; §G.1.6 forbids null. UTF-8 and object envelope follow E-D.6 and §G.4.1. JSON admission must not discard duplicate keys before checking them. Proposed policy: fail on first scanning fault, classify non-object root consistently as invalid-json; reject BOM and unpaired Unicode surrogates; preserve decoded key identity and the opening token position. These details are engineering conventions, not new mathematics. Define token grammar, resource-bound policy and location retention before coding. A valid escaped surrogate pair decodes to one Unicode scalar. A8 never hashes or returns a partial document.

## F2 — Envelope, registry and recursive field validation

```mermaid
flowchart TD
 B1[Parsed object and located tokens] --> B2[Check required and optional envelope columns; reject extras]
 B2 --> B3[Validate format and schema identifier/version]
 B3 --> B4{Usable matching registry entry?}
 B4 -->|Yes| B5[Check payload root tag and declared fields]
 B4 -->|No| B6[Record selection or envelope fault; do not inspect payload against an invented schema]
 B5 --> B7[For each present field check type; recurse for lists and objects]
 B7 --> B8[Check missing required fields]
 B6 --> B9[Check optional provenance if present]
 B8 --> B9
 B9 --> B10{Any recorded fault?}
 B10 -->|Yes| B11[Return faults only; F5]
 B10 -->|No| B12[Return validated immutable exact document; F4]
```

E-D.1–5 and §G.4.1 govern B2–B9. No tag is added to envelope/provenance structural objects; payload bundle and row objects are tagged. This reading reconciles E-D.4 with §G.1.1 and F-3. Optional provenance is generic-envelope absence, not permission for a later exit-0 result to omit required provenance (§G.4.3). Producer fields and each input digest entry are checked. Registry is supplied, not inferred. Engineering: explicitly define deterministic traversal/precedence of faults, skip dependent checks after a wrong type or invalid identifier, preserve absent required field names. Validate recursive type descriptors. Do not sort tables, validate cross-field relations, enforce FK or PK rules, or run project mathematics: S.V8, S-AR-8, AR-5 and AR-11 reserve these responsibilities. OFFSET's nonnegative lower bound is per-field; its upper bound versus width belongs to the sorter.

## F3 — Exact field value and fraction checks

```mermaid
flowchart TD
 C1[Located field and declared type] --> C2{Wire kind matches?}
 C2 -->|No| C8[Record type fault; stop this field]
 C2 -->|Yes| C3{Rational type?}
 C3 -->|No| C4[Check integer bounds, string patterns, ENUM, BOOL; recurse for list/object]
 C3 -->|Yes| C5[Parse exact numerator and denominator]
 C5 --> C6{Valid denominator and canonical spelling?}
 C6 -->|No| C8
 C6 -->|Yes| C7[Check single-field bounds using exact arithmetic]
 C4 --> C9{Constraints satisfied?}
 C7 --> C9
 C9 -->|No| C8
 C9 -->|Yes| C10[Return validated exact value]
```

E-D.2–3, §G.1.2: integers are not Booleans; rational wire values are strings, with lowest terms and positive denominator. Denominator zero has no rational value. Canonical spelling of integer-valued rationals is the integer string, including zero. No floating-point conversion or rounding. The spelling comparison is independent of the numeric bound. The exact classification of leading-zero and signed-zero forms is an engineering contract; resolve the mismatch identified in CONSISTENCY before implementation.

## F4 — Canonical encoding and fingerprints

```mermaid
flowchart TD
 D1[Validated document or caller-supplied typed record] --> D2[Validate record and registry; convert exact typed values to admitted wire representation]
 D2 --> D3{Validation succeeds?}
 D3 -->|No| D9[Return faults only; F5]
 D3 -->|Yes| D4[Recursively encode values; sorted object keys; preserve list order]
 D4 --> D5[Emit canonical UTF-8 without insignificant whitespace]
 D5 --> D6[SHA-256 of those canonical bytes]
 D6 --> D7[Return canonical bytes and document fingerprint]
 D8[Raw input-file bytes from caller] --> D10[SHA-256 of exact supplied bytes; distinct raw-file hash]
```

E-D.2, E-D.5–6 and §G.1.2 govern. Proposed canonical spelling: Unicode code-point key order; no newline; quotes and reverse solidus escaped; all C0 controls as lowercase four-digit Unicode escapes; no escaping ordinary scalar characters or solidus. Explicitly approve those choices, including integer token -0 canonicalizing to 0. The document-to-wire projection must handle exact rational objects before wire-schema validation, or use equivalent typed validation. Distinguish Boolean from integer first in any Python dispatch. Deep-copy/freeze validated data and reject forged typed records or revalidate at every public serialization boundary. Invalid input cannot acquire a successful document fingerprint; raw-file hashing is not document acceptance. Decode(Encode(valid document)) preserves exact values, and re-encoding preserves canonical bytes. Do not sort array rows (S.V3 is later).

## F5 — Rejection reporting

```mermaid
flowchart TD
 E1[Faults from admission or schema checking] --> E2[Preserve class, path, field identity, token text and available position]
 E2 --> E3{Caller registry fault?}
 E3 -->|Yes| E4[Return separate caller fault; no successful document]
 E3 -->|No| E5{Approved wire mapping and error schema available?}
 E5 -->|No| E6[Design stop: specify mapping before production implementation]
 E5 -->|Yes| E7[Construct X.T.Error records with required fields]
 E7 --> E8[Construct corresponding X.T.Problem rows and CSV inspection form]
 E8 --> E9[Return rejection only; caller owns process status and file publication]
```

§G.4.1 states 14 wire kinds and the columns, but not the full enumeration. §G.11 AR-5 and §G.5.1 F explicitly use InputError/schema. Proposed engineering resolution (CONSISTENCY) preserves that pairing and offers a closed 14-kind mapping for Grok to compare, not a claim that it recovers the historical strings. Define one error record per rejection and how one or multiple errors are packaged; define optional coordinates in JSON and empty CSV coordinates when not located; no JSON null. The error serialization path must not require successful decoding of the malformed input. Do not introduce a dummy payload, emit partial output, choose process exit status, or report a mathematical non-existence as a codec fault. §G.1.6 and §G.4.3 govern downstream error document plus problems CSV and exit 2; E-C also covers handled internal failures and abnormal termination. Exact error schema/tag/envelope is a design decision to close before implementation.

## Revision recorded in Assignment 07A

The charts above are ChatGPT's reading. This section records the comparison. It does not replace the charts.

F1 agrees. A top-level value that is not an object is `invalid-json` only. There is no fallthrough to `wrong-type`. A BOM, an unpaired surrogate escape, and the three resource bounds are now specified. Nested arrays remain ordinary values when the schema allows them.

F2 agrees. The envelope is not the payload tag. Offset is a lower bound only. The payload is not walked unless a registry entry was selected and the payload is present. A wrong kind does not descend. Fault order is input-order keys, then missing required fields in registry order. A missing-field location includes the absent name. The root location is the empty string.

F3 agrees. The fraction check is a candidate grammar, then a zero denominator, then the canonical spelling. A leading zero is noncanonical. The integer token `-0` decodes to 0. The fraction string `-0` does not.

F4 agrees. Encoding projects typed values. A Boolean is tested before an integer. Nested values are immutable. A raw SHA-256 is not acceptance. Every C0 control is `\u` and four lowercase hexadecimal digits. A paired surrogate escape becomes one scalar.

F5 agrees, and the design stop is closed. The mapping is in the pseudocode. The error document and the problems CSV are in the expected results. A caller-registry fault still produces neither.

One difference is recorded. The proposal under F5 used category `InputError` for every document fault. This revision uses `UnsupportedInput` for `json-float` and `nonfinite-number`, because a float is named unsupported. Every other document kind uses `InputError`. Kind `schema` with `InputError` stays the AR-5 pair. The historical interface's 14 spellings are not adopted. They are not a README list. They reject the integer token `-0`, and they fold separate fraction failures into one kind. `unpaired-surrogate` and `resource-limit` share wire kind `invalid-json`. Their messages differ. They are not a fifteenth kind.

## Revision recorded in Assignment 07B

ChatGPT accepted the 07A vocabulary and asked for five resource boundaries. This note records those boundaries. It does not replace the charts.

F1 now distinguishes value depth from container depth. Every JSON value counts. The root value is depth 1. An object key does not count. A scalar or an empty container at depth 32 is within the bound. A value at depth 33 is one fault, and its children are not read. The input bound of 1,048,576 bytes remains. After a document would otherwise be accepted, its canonical length is measured. A longer spelling is one `resource-limit` fault, and those bytes are not a successful document. An accepted document therefore stays inside the decoder's own limit.

F3 now bounds each fraction digit run at 100 digit characters before conversion, before a zero denominator, and before the spelling comparison. The bound does not use a language runtime's conversion cap.

F4 applies the same digit, depth, and canonical-length bounds to typed values. A failing encode writes zero document bytes.

F5 packages every fault when the error document fits. When it does not, the report is the longest fitting prefix plus one explicit summary fault, or the summary alone. The packager does not decode the report and does not build a second report. The problems CSV has the same rows.
