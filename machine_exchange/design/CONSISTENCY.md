# INFRA-01 — Joint design comparison, independent review 07

Decision: architecture and six positive canonical witnesses approved in principle; design revision required before Python. Reviewed archive `8ca0706aad54117faf9c2dde5b4c30edfee934fb8945cebca4a1df99f7db471d`. The source-based flowcharts are proposed for comparison, not a frozen implementation contract. No old source implementation inspected or copied. No repository changed.

## Agreement

| Area | README basis | Comparison |
|---|---|---|
| Infrastructure sequence | §F.0, E-G.1, §G.2, §G.4.4 | agree: exchange, runner, sorter, P01 CLI/executable, then P02 |
| Wire format | E-D.1–6, §G.1.1–2, §G.4.1 | agree: strict JSON, exact integers/rational strings, versioned schema, tags on payload objects, envelope/provenance columns as listed |
| Canonicalization | E-D.6, §G.1.5, S.V3 | agree: sorted object keys, UTF-8, no insignificant whitespace, ordered lists; sorter owns typed row order |
| Absence and mathematical results | §G.1.6, AR-5 | agree: no null; optional absent; project domain results are not codec failures |
| Scope of schema checks | S.V8, S-AR-8, AR-11 | agree: offset lower bound only in codec; relational width check in sorter; per-field checks only |
| Provenance | E-D.5, §G.4.1, §G.4.3 | agree: validate if present at generic codec layer; later result command must require it |
| Canonical witness fingerprints | EXPECTED_RESULTS §2 | independently reproduced six of six lengths and SHA-256 digests using separately constructed objects and standard-library serialization on these ASCII fixtures |

## Required clarifications before freezing the design

1. **Root rejection classification (F1/A7, F2/B1).** Pseudocode §4 and EXPECTED_RESULTS §5 classify a top-level array as `invalid-json`; §6 says any non-object is `wrong-type`. Choose a single contract. Recommend the explicit expected result: `invalid-json` for an inadmissible document root, while admitting ordinary JSON arrays as nested values when allowed. Define no fallthrough after this error.
2. **Fraction grammar (F3/C5–C6).** REQUIREMENTS §6 calls `3/02` noncanonical; PSEUDOCODE §3 describes an integer spelling that excludes leading zeros, so the same value can fall into malformed-fraction. Its `-0` numerator branch is likewise inconsistent with the spelling grammar. Define a broad ASCII decimal candidate grammar, then denominator-zero precedence and canonical spelling comparison, or a clearly stated alternative. Keep malformed shape distinct from mathematically interpretable noncanonical spelling. Fix cases such as `3/02`, `01`, `-0/3`, `1/00` and `1/0` explicitly in expected results. No change to existing six success hashes.
3. **Fault ordering and location (F2/B2–B9).** PSEUDOCODE §6's object loops run all unknown-field checks, then missing fields, then present fields, whereas its closing prose promises preorder in input order then missing fields. Decide one ordering, including envelope/provenance, and test mixtures of wrong known value, unknown key, missing required field, nested list error. Use decoded key identity for duplicates, retain token metadata until checking, define exact slash paths for float/null, a distinct missing-field identity (currently `text` empty and parent path could conceal which field is absent), and avoid root/empty-key path ambiguity. Do not look up an unhashable or invalid schema field or descend into a wrongly typed object; record the fault and skip dependent checks.
4. **Encoder representation and integrity (F4/D2).** Decoding stores rationals as exact rational values (§1), while §6 wire checker accepts rational strings. §7 encode says use same checks without defining conversion. Specify typed-to-wire projection or typed validation, including invalid forged record, deep immutability of nested containers, exact type boundaries and bool-before-int dispatch (Python bool subclasses int). Ensure fingerprint/canonical byte entry points validate or consume verified immutable values, not arbitrary mutable data. Add successful typed rational encode, round trips, bool encoding, invalid record rejection and input preservation tests.
5. **Unicode and limits (F1/A4–A6, F4/D4).** A valid ASCII byte sequence containing an isolated escaped surrogate such as `\ud800` cannot produce the required strict UTF-8 canonical spelling if accepted as a surrogate. Define rejection of unpaired escaped surrogates and acceptance of correctly paired escapes; test duplicate keys written with distinct escape spellings, non-ASCII key sorting, C0 escaping, supplementary-plane characters, line/column on multiline text. Define deterministic handling of excessive input size/depth and integer digit limits or clearly documented supported limits; do not silently round, truncate, or emit partial success. These are engineering constraints, not claims that the README listed them.
6. **Registry validation (F1/A2).** Check shape and type descriptors recursively (e.g. LIST of missing OBJECT, malformed ENUM contents, unknown type, invalid presence, duplicate type name). Define immutable snapshot or revalidation, and safe handling of recursive schemas. Caller faults must not masquerade as valid documents.
7. **Error records (F5/E5).** Complete the error document/record and CSV contract, including closed vocabulary, mapping from classes, required and optional coordinates, missing-field name, multi-fault packaging, exact path/lexeme representation, and deterministic serialization. A rejection must not return partial payload or a successful document fingerprint. Preserve caller-registry fault boundary. Define a trusted error schema/encoder so error reporting can succeed without decoding the malformed document. See proposal below.

These findings are engineering/design issues. Do not ask the Author to re-explain the mathematics. Resolve in the joint design and seek ordinary design authorization only when complete. No implementation yet.

## README research and wire vocabulary proposal

Full original README searched for `X.T.Error`, `X.T.Problem`, `14 kinds`, `InputError`, `category`, `role`, error/kind pairings and architecture correction references. §G.4.1 gives the field lists and the count 14, but no complete 14-item enumeration was located. §G.5.1 F and AR-5 explicitly name `InputError/schema` (also P02–P07 contracts). Later sorter rejection codes belong to INFRA-03, not this list; runner statuses likewise are not exchange kinds. The full historical spelling is not established by the README. Historical interface *documentation*, if independently available and allowed, may be consulted read-only to see whether an explicit compatible vocabulary exists; do not import old implementation or assume it is V2 acceptance.

The missing labels are engineering decisions for an independently developed repository, not unresolved mathematical propositions. Recommend preserving InputError/schema and agreeing a V2 mapping. Here is a concrete proposed mapping for comparison, **not** a source quotation or accepted contract. Eighteen internal classes in Grok §4 include one caller registry fault, leaving 17 document rejection classes; group two nonfinite classes and three structural classes to yield 14 wire kinds. Grouping does not discard the internal diagnostic distinction; preserve exact located information and explanatory message.

| Proposed wire kind | Internal class(es) |
|---|---|
| invalid-utf8 | invalid-utf8 |
| invalid-json | invalid-json |
| json-float | json-float |
| nonfinite-number | nan, infinity |
| duplicate-key | duplicate-key |
| json-null | json-null |
| malformed-fraction | malformed-fraction |
| zero-denominator | zero-denominator |
| noncanonical-fraction | noncanonical-fraction |
| bool-for-integer | bool-for-integer |
| schema | unknown-field, missing-field, type-constraint; later domain InputError/schema |
| wrong-type | wrong-type |
| unknown-schema | unknown-schema |
| format-mismatch | format-mismatch |

Proposed category `InputError` for document rejection; registry remains a separate caller fault, outside the 14. Do not add a new wire category for registry simply to bypass the caller boundary. Proposed problem roles `document`, `key`, `value`, `missing` denote location target, not ownership or sorter row roles. Fix deterministic assignment, including missing fields, absent coordinates and tokenless errors. Preserve the original §G.4.1 columns; if the internal class must remain separately machine-readable in a wire extension, that is a separate explicit interface proposal, not an unnoticed extra field. Consider alternatives and record why the chosen mapping is appropriate; label as engineering. If historical interface documentation establishes a different mandatory contract, compare before choosing. Do not describe these proposed spellings as historical fact.

## Acceptance status

- Approved in principle: source-derived scope, infrastructure sequence, six positive canonical witnesses, agreed architectural boundaries.
- Not approved: complete error contract and inconsistent/underspecified branches above. Revise REQUIREMENTS, PSEUDOCODE and EXPECTED_RESULTS; append explicit agreement or differences to this review and update the flowchart where needed by a reviewed revision, not a silent replacement.
- No INFRA-01 production Python or implementation suite yet. PROJECT-01 regression was executed separately. Full V2 design approval awaits revised five-document package and Author authorization.

## Revision recorded in Assignment 07A

The findings above are ChatGPT's. This section records how the revised requirements, pseudocode, and expected results close them. It does not delete the findings.

1. **Root classification.** Closed. A top-level non-object is `invalid-json` only. Envelope checking does not add `wrong-type`. There is no fallthrough. This agrees with F1.
2. **Fraction grammar.** Closed. The candidate is `^[+-]?[0-9]+(/[+-]?[0-9]+)?$`. A denominator whose integer value is 0, including `00`, is `zero-denominator` before any spelling comparison. Every other candidate that differs from the canonical spelling is `noncanonical-fraction`. So `6/4`, `2/1`, `01`, `3/02`, `-0`, `-0/3`, `+3/2`, and `5/-4` are noncanonical. `1/0` and `1/00` are zero-denominator. `3 / 2` and the empty string stay malformed. The six witness hashes are unchanged.
3. **Fault order and location.** Closed. Inside an object, keys are visited in input order. Nested faults of a well-kinded value are recorded before the next sibling. A wrong kind does not descend. Missing required fields follow, in registry order, and the location includes the absent name. Paths are JSON Pointer. The root location is `""`. The pointer `/` is an empty root key. Duplicate keys are compared after unescape. The float path is `/payload/n` at column 70. The null path is `/payload/flag` at column 73. The three-fault example in the expected results fixes columns 66, 80, and 65.
4. **Typed encoding.** Closed. Rationals are stored exact and projected to canonical strings on encode. A Boolean is rejected before an integer test. A forged record writes zero document bytes. The fingerprint is the SHA-256 of accepted canonical bytes. A raw hash is a different operation. Decode then encode of W1 returns the same 152 bytes.
5. **Unicode and limits.** Closed, as engineering bounds. Unpaired surrogate escapes are rejected. A paired `\uD83D\uDE00` becomes U+1F600 and canonicalizes to the raw UTF-8 character. C0 controls use `\u` and four lowercase hexadecimal digits, so a newline is `\u000a`. Key order is Unicode code point. The input limit is 1,048,576 bytes, the depth limit is 32 with the root at depth 1, and a JSON integer token is at most 100 digits. Exceeding a limit is one fault. There is no truncation and no partial document.
6. **Registry.** Closed. The snapshot is immutable and is checked before any document byte is read. Type descriptors are recursive. A cycle of OBJECT names that all exist is well formed. An ill-formed registry is class `registry`, with no error document.
7. **Error records.** Closed by an engineering decision, not by a README enumeration. Fourteen wire kinds are listed in the requirements. Internal classes stay distinct in the message and the lexeme. A read-only look at historical interface documentation found a different list of 14 spellings. That list is not adopted. It rejects the integer token `-0`, which this design canonicalizes, and it folds the separate fraction failures into one kind. It is not described here as a fact of the README.

The proposed mapping is accepted with one category difference. `json-float` and `nonfinite-number` use category `UnsupportedInput`. Every other document kind uses `InputError`. Kind `schema` with `InputError` preserves AR-5. `unpaired-surrogate` and `resource-limit` share wire kind `invalid-json` so the list stays 14. The caller-registry fault stays outside that list. Problem roles are `document`, `key`, `value`, and `missing`. The error document is an ordinary envelope, schema id `machine-exchange.error` version `1.0.0`, payload type `ErrorReport`. Absent coordinates are omitted. The problems CSV header is `role,kind,line,column,path,text,message`. The fixed messages are acceptance text. The six witness documents are unchanged.

## Revision recorded in Assignment 07B

ChatGPT accepted the 07A decisions in principle and required five resource boundaries. They are engineering decisions. The six witness documents are unchanged.

1. **Canonical size.** An accepted document's canonical UTF-8 is at most 1,048,576 bytes. Input length is checked first. Canonical length is checked after the schema checks succeed. The witness-bundle note of 174,736 newlines is accepted at 1,048,572 canonical bytes. One more newline is rejected, although the input is 349,630 bytes. The 180,000-escape illustration, 360,136 input bytes and 1,080,136 canonical bytes, is the same rejection.
2. **Fraction digits.** Each digit run is at most 100 digit characters. The check precedes conversion, a zero denominator, and the spelling comparison. One hundred `1` digits are accepted. One hundred one, and 5,000, are `resource-limit`. A denominator of 100 zeros is `zero-denominator`. A denominator of 101 zeros is the digit fault.
3. **Typed values.** Integers, rationals, nesting, and canonical length use those same bounds. The checks run before document bytes are written. `10^100` is rejected before its decimal spelling is built.
4. **Rejection reports.** The error document must itself fit in 1,048,576 bytes. The full list is kept when it fits. Otherwise the longest prefix that fits with one summary fault is kept. The summary states how many faults were omitted. A list of 7,436 identical faults becomes 7,434 faults plus a summary that omits 2. A fault that cannot fit at all becomes the summary alone. The packager does not call the decoder.
5. **Depth.** Depth counts values, not keys. The root is depth 1. Thirty `Nest` objects are accepted, with the deepest `type` string at depth 32. Thirty-one are rejected at the next `type` string, depth 33. An empty array at depth 32 is within the depth check. A value at depth 33 is not read.
