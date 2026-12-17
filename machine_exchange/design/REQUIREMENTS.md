# Exact exchange requirements

**Status: revised for Assignment 07B. Awaiting the Author's design approval.** This file states what the exact exchange component must do. It does not authorize Python. No operation below was taken from an implementation. The Assignment 07 text is kept in [`previous/assignment-07/`](previous/assignment-07/). The Assignment 07A text is kept in [`previous/assignment-07a/`](previous/assignment-07a/).

The governing text is the original Mathematical Machine README, 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. The passages this component uses are quoted in [`../../reference/INFRA_01_GOVERNING_PASSAGES.md`](../../reference/INFRA_01_GOVERNING_PASSAGES.md). Where §G and §F differ, §G governs.

This component is supporting engineering. It contains no mathematics of the ten projects (E-G.1). It is not an eleventh project (§F.0).

ChatGPT's flowchart is [`FLOWCHART.md`](FLOWCHART.md). The comparison and this revision are [`CONSISTENCY.md`](CONSISTENCY.md).

## 1. Where this component sits

**Governing requirement (§F.0; E-G.1; E-18; §G.2; §G.4.4).** After the mathematical core of PROJECT-01, the shared infrastructure is built in this order:

1. Exact exchange: `machine_exchange/`. Documents, exact numbers, canonical form, fingerprints, and error records. This design.
2. Safe process runner: `machine_runner/`. Manifest check, fresh working directory, stale-output guard, timeouts, and publication of a run. It consumes exchange documents. It is not designed here.
3. Universal sorter and section store: INFRA-03. Rule tables, tagging, sorting, routing, assembly, and sealed sections. It is built on the exchange component and uses the runner for published outputs. It is not designed here.
4. PROJECT-01's command-line program and executable, only after those three, with the accepted mathematical core unchanged.
5. PROJECT-02 only after that executable pattern. PROJECT-02 is not started.

**Engineering decision.** The design files live in `machine_exchange/design/`. The directory name `machine_exchange/` is the name in §F.2.5, E-G.1, and E-18. No Python package is created by this proposal.

## 2. Responsibility

The component reads and writes exchange documents.

- A document is one JSON object with the columns of `X.T.Document` (§G.4.1).
- Integers are JSON integers. Fractions are canonical strings (E-D.2).
- A fingerprint is the SHA-256 of the canonical UTF-8 bytes and of no other spelling (E-D.6).
- A schema is a versioned registry entry supplied by the caller (E-D.1). This component checks a document against that entry. It does not contain a project's command tables.
- A rejection is data. This component does not exit a process and does not choose exit codes 0, 1, or 2 (E-C; §G.4.3).

On the wire, a table is a JSON list of tagged row objects inside a document. A command request or result is one bundle object. JSON is authoritative. CSV is inspection only (§G.1.1).

## 3. Boundaries

| Concern | Owner | This design |
|---|---|---|
| Strict JSON, exact integers and fractions, canonical bytes, fingerprints, document and error records | Exact exchange | Specified here |
| Call manifest, artifact-folder verification, fresh directory, stale output, timeouts, process exit | Safe process runner | Not specified |
| Rule tables, tagging, row order by primary key, routing, section store | Sorter (§G.4.4, S.V3) | Not specified |
| Mathematical operations and domain results | The project that owns the statement (§F.2.3; AR-5) | Not specified |
| PROJECT-01 command bundles in §G.5.1 | A later command-line stage | Not specified |
| `KeyPart` and `SourceRef` row schemas | Each project's registry (§G.4.1) | Not built into this component |
| Relational check `offset < width` | Sorter relation rules (S-AR-8) | Not specified. A single OFFSET value is checked only for being a canonical fraction ≥ 0 |

**Later wording governs.** Payload objects, including a bundle and each row, carry `type` (E-D.4; §G.1.1). The envelope and provenance use the §G.4.1 columns and do not carry `type`. The field name `type` is reserved (F-3).

A top-level JSON value that is not an object is rejected at admission as `invalid-json`. Envelope checking does not also record `wrong-type` for that value. There is no second fault and no fallthrough.

## 4. Document

**Governing requirement (§G.4.1).** One document has `format`, `format_version`, `schema`, `schema_version`, `payload`, and optional `provenance`. Unknown fields are rejected (E-D.3). A missing required field is rejected (§G.1.1). JSON `null` is never a value (§G.1.6).

**Engineering decision.** The format literal is `machine_exchange`. The format-version literal is `1.0.0`. A different literal is `format-mismatch`. These spellings are the ones in the six approved witness documents. Acceptance of this design does not by itself accept an interface version.

**Governing requirement (E-D.5).** When provenance is present it has `producer` (`component` ID, `interface_version` VER, `artifact_version` VER) and `inputs`, an array of `name` TEXT and `sha256` SHA, in the caller's order. This component hashes bytes it is given. It does not open a path.

## 5. Admission

Input is a byte string. The checks below stop at the first fault. No payload and no document fingerprint are returned.

| Fault | When |
|---|---|
| Size limit | More than 1,048,576 input bytes, before decoding |
| `invalid-utf8` | The bytes are not UTF-8 |
| `invalid-json` | A BOM, empty input, a broken token, a leading zero on a JSON number, a plus sign on a number, trailing non-whitespace, or a top-level value that is not one object |
| `unpaired-surrogate` | A JSON string escape that is an unpaired surrogate, or a pair that is not a high surrogate followed by a low surrogate |
| `json-float` | A number token with a point or an exponent, including `1.0` and `1e2` |
| `nan` | The token `NaN` |
| `infinity` | The token `Infinity` or `-Infinity` |
| `json-null` | The token `null` |
| `duplicate-key` | A key whose decoded text repeats an earlier key of the same object |
| Digit limit | More than 100 digit characters in a JSON integer token, not counting a leading `-`, or in one side of a fraction |
| Depth limit | A JSON value whose depth is greater than 32 |

**Engineering decision.** These limits are supported bounds for this repository. The README does not state them. Exceeding one is a rejection, not a truncated document and not a rounded number. The integer token `-0` is the integer 0 and is later written `0`. Duplicate keys are compared after JSON-string unescaping, so `"a"` and `"\u0061"` are one key.

**Engineering decision, value depth.** Depth counts every JSON value. The root value is depth 1. The value of an object member, and each element of an array, is one deeper than that container. An object key is not a value and does not add a level. A scalar at depth 32 is read. A value at depth 33 is not read, and its children are not read. An empty container at depth 32 has no children, so the depth check accepts it. A container at depth 32 that has a member fails when that member's value is entered, because the member is at depth 33.

**Engineering decision, canonical closure.** Every accepted document has a canonical UTF-8 spelling of at most 1,048,576 bytes. Input at or under the input limit is not enough. After the schema checks succeed, the canonical bytes are measured. If they are longer than 1,048,576, the result is one `resource-limit` fault. Those bytes are not returned, and there is no payload and no fingerprint. Decoding the canonical bytes of an accepted document is therefore inside the same limit. A two-character escape such as `\n` becomes `\u000a`, six bytes. That expansion is why the second check exists.

A correctly paired surrogate escape decodes to one Unicode scalar. The canonical spelling of that scalar is the UTF-8 character, not the surrogate escapes.

## 6. Canonical fraction

**Governing requirement (E-D.2, E-D.3).** The stated spellings are `"3/2"`, `"-5/4"`, and `"0"`. `"6/4"` is non-canonical. A zero denominator is its own rejection.

**Engineering decision.** A fraction string is a candidate when it matches `^[+-]?[0-9]+(/[+-]?[0-9]+)?$` and nothing else. The checks run in this order:

1. Not a candidate: `malformed-fraction`. Spaces, an empty string, and a second slash are in this class.
2. Either digit run has more than 100 digit characters. A leading `+` or `-` does not count. This is `resource-limit`. It precedes integer conversion, the zero-denominator check, and the spelling check. The conversion does not depend on a language runtime's digit cap. A run of 101 digits is this class, including 101 zeros. A run of 100 digits continues.
3. A denominator is present and its integer value is 0, including leading zeros: `zero-denominator`. This precedes the spelling check. `1/0` and `1/00` are this class. A denominator of exactly 100 zeros is this class. A denominator of 101 zeros stopped at the previous step.
4. Otherwise interpret the candidate as a rational, reduce it, and compare the original text with the canonical spelling. A difference is `noncanonical-fraction`. `6/4`, `2/1`, `3/02`, `01`, `-0`, `-0/3`, `+3/2`, and `5/-4` are this class.
5. An exact match is the rational.

The canonical spelling is `0` for zero; otherwise the decimal digits of a non-zero integer with a leading `-` when negative and with no leading zeros; and, when the value is not an integer, that integer spelling, `/`, and a denominator greater than 1. The denominator is positive. The greatest common divisor of the absolute numerator and the denominator is 1.

A JSON number and a fraction string are different. The number `01` is `invalid-json`. The string `01` is `noncanonical-fraction`. The number `-0` is the integer 0. The string `-0` is `noncanonical-fraction`.

## 7. Canonical bytes

**Governing requirement (E-D.6).** UTF-8, sorted object keys, no insignificant whitespace, fractions as above. The fingerprint is SHA-256 of those bytes, 64 lowercase hex digits (§G.1.2).

**Engineering decision.** Key order is Unicode code-point order. Array order is kept. No added newline. A string escapes only `"`, `\`, and U+0000 through U+001F. Each of those controls is `\u` and four lowercase hex digits, including U+000A. Solidus is not escaped. Other scalars are written as UTF-8. This is the one fingerprint spelling.

This component does not sort table rows (S.V3 belongs to the sorter).

## 8. Schema and registry

The caller supplies a registry. Each entry has a schema id (ID), a version (VER), one root object type, and named object types. Each field has a name, presence `required` or `optional`, and a type from §G.1.2. A registry field must not be named `type`.

**Engineering decision.** Before any document byte is read, the registry is copied into an immutable snapshot and checked recursively:

- schema identities are unique and well typed;
- object-type names are unique inside one schema;
- the root name exists;
- field names are unique;
- presence is exactly `required` or `optional`;
- ENUM is a non-empty list of distinct strings;
- LIST and OBJECT types are checked down to a scalar, an ENUM, or an object-type name that exists in the same schema;
- a cycle among object-type names is allowed. It does not by itself make the registry ill-formed. A document that nests past the depth limit is rejected while it is read.

An ill-formed registry is a caller fault. It is not an exchange error document, and the document bytes are not decoded.

Single-value checks are those in the previous proposal: INT, NAT ≥ 0, POS ≥ 1, RAT and TIME as canonical fractions, WIDTH > 0, HEIGHT in `[0, 1]`, OFFSET ≥ 0 with no sibling comparison, BOOL, ID, SHA, RUN, VER without leading zeros, ENUM membership, TEXT, LIST, and a tagged object. `true` or `false` where an integer is required is `bool-for-integer`. An integer where BOOL is required is `wrong-type`. A fraction bound is checked only after the spelling is canonical.

A wrong JSON kind, an unknown field, or a non-object where an object is required is recorded, and the check does not descend into that value and does not look up a type for an unknown field.

## 9. Fault order

**Engineering decision.** Admission faults stop at the first one. Their path is a JSON Pointer. The root path is the empty string, never `/`, because `/` is the pointer for an empty key at the root. `~` and `/` in a key are escaped as `~0` and `~1`.

After a top-level object has been parsed, schema faults are collected, and a partial document is still not returned:

1. Envelope keys in input order. An unknown key is recorded and its value is not inspected. `format` and `format_version` are checked against the literals. `schema` and `schema_version` are checked as ID and VER.
2. Missing required envelope fields, in the order `format`, `format_version`, `schema`, `schema_version`, `payload`.
3. Payload is walked only when a registry entry was selected and `payload` is present. If `payload` is not an object, record `wrong-type` at `/payload` and do not descend.
4. Provenance, when the key is present, is checked against its fixed shape even if the payload was not walked. Its key order in the input does not move this step.

Inside an object, keys are visited in input order. Unknown keys and wrong-kind values are recorded without descent. A well-kinded value is checked, and nested faults are recorded before the next sibling. Required fields that are absent are then recorded in registry order. For a payload object, a missing `type` is recorded before those registry fields. The location of a missing field is the pointer of that field, including its name, so the parent path alone is not the identity.

## 10. Typed values and encoding

A decoded document is immutable at every level. Integers, Booleans, strings of Unicode scalars, exact rationals, lists, and tagged objects stay distinct. A Boolean is tested before any integer test.

Encoding projects those values back to the wire: an integer to a JSON integer, a rational to its canonical string, a Boolean to `true` or `false`, a string to the canonical string spelling, a list in order, an object with sorted keys and its `type`. The same schema checks run on the typed values. A forged record, including a Boolean in an integer field, an unreduced rational, or a value of the wrong kind, produces faults and zero document bytes.

**Engineering decision.** Typed values use the same resource bounds, and they are applied before any document byte is written.

- A Boolean is tested before an integer.
- An integer whose absolute value has more than 100 decimal digits is `resource-limit`. Its decimal spelling is not built. Zero has 1 digit. The count is the number of digits in the canonical spelling, without a sign.
- A rational whose numerator or denominator has more than 100 decimal digits is `resource-limit` before reduction and before a spelling is built.
- Value depth is the same function as on input. The first value deeper than 32, in code-point order of keys and in index order of lists, is one `resource-limit` fault. Its children are not visited.
- After those checks and the schema checks, the canonical byte length is measured. More than 1,048,576 bytes is one `resource-limit` fault and zero document bytes.

`fingerprint` of a document is the SHA-256 of canonical bytes of a value that passed these checks, including the canonical-length check. Hashing raw caller bytes is a separate operation and is not acceptance of a document. Decode of the canonical bytes of an accepted document returns the same values, and encoding them returns the same bytes. Those canonical bytes are at most 1,048,576 bytes. Rejected input bytes are left unchanged.

## 11. Wire vocabulary

**Unresolved in the README.** §G.4.1 says `kind` has 14 kinds and does not list them. A read-only look at the original machine's interface documentation finds a different list of 14 spellings. That list is a historical record. It is not a statement of this README, and it is not accepted here as the V2 vocabulary. In particular it rejects the integer token `-0`, which this design canonicalizes, and it folds the README's separate fraction failures into one kind.

**Engineering decision.** Document rejections use these 14 wire kinds. Internal classes stay distinct in the message and the lexeme. This mapping is not a quotation and not a historical fact.

| Wire kind | Internal class | Category | Problem role |
|---|---|---|---|
| `invalid-utf8` | `invalid-utf8` | `InputError` | `document` |
| `invalid-json` | `invalid-json`, `unpaired-surrogate`, `resource-limit` | `InputError` | `document`, or `value` or `key` when a token locates it |
| `json-float` | `json-float` | `UnsupportedInput` | `value` |
| `nonfinite-number` | `nan`, `infinity` | `UnsupportedInput` | `value` |
| `duplicate-key` | `duplicate-key` | `InputError` | `key` |
| `json-null` | `json-null` | `InputError` | `value` |
| `malformed-fraction` | `malformed-fraction` | `InputError` | `value` |
| `zero-denominator` | `zero-denominator` | `InputError` | `value` |
| `noncanonical-fraction` | `noncanonical-fraction` | `InputError` | `value` |
| `bool-for-integer` | `bool-for-integer` | `InputError` | `value` |
| `schema` | `unknown-field`, `missing-field`, `type-constraint` | `InputError` | `key`, `missing`, or `value` |
| `wrong-type` | `wrong-type` | `InputError` | `value` |
| `unknown-schema` | `unknown-schema` | `InputError` | `document` |
| `format-mismatch` | `format-mismatch` | `InputError` | `document` |

`InputError` with kind `schema` is the AR-5 pair. Later domain checks of a project use that same pair. They are not new exchange kinds. A float uses category `UnsupportedInput` because E-1 and §F.2.2 name a float as unsupported. A caller-registry fault has no wire kind and no error document.

An unpaired surrogate and a resource limit share the wire kind `invalid-json` so the closed list stays 14. Their messages differ. `NaN` and `Infinity` share `nonfinite-number`; the lexeme keeps which token appeared.

## 12. Error document and problems CSV

A document rejection produces one error document and one problems CSV. It does not produce a payload of the rejected input or a fingerprint of that input.

The error document uses the ordinary envelope. Its schema id is `machine-exchange.error`, version `1.0.0`. That id is an **engineering decision**. The payload type is `ErrorReport` with one required field `errors`, a list of `Error` objects, in fault order. Each `Error` has the §G.4.1 columns only: `category`, `kind`, `message`, `location`, and `line` and `column` when a token locates the fault. Absent coordinates are omitted, not null. The trusted encoder writes this document from the fault list. It does not decode the rejected bytes again.

Messages are the fixed sentences in the pseudocode. They are part of this revision's acceptance.

**Engineering decision, report bound.** The error document is itself a document and must be at most 1,048,576 canonical bytes, so a later decode of that report stays inside the same limit. The packager writes the bytes from the fault list. It does not decode them, and it does not build a second report about the report.

When the full fault list fits, every fault is one `Error` object, in fault order. When it does not fit, the report is the longest prefix of that list that fits together with one final summary fault. The summary is `resource-limit`, wire kind `invalid-json`, category `InputError`, role `document`, location `""`, with no line and no column. Its message is `The rejection report omits N faults.` where `N` is the number of faults left out, in decimal without leading zeros. `N` is at least 1. A fault that cannot fit as a whole object is left out of the prefix and counted in `N`. If no original fault fits with the summary, the report is the summary alone. The problems CSV has exactly those same rows, including the summary when it is present. Omission is that row. It is not a silent drop, and it is not a second recursive failure.

The CSV is UTF-8, no BOM, U+000A line breaks, header `role,kind,line,column,path,text,message`, one data row per fault in the same order. An unknown coordinate is an empty cell. A cell that contains a comma, quotation mark, CR, or LF is quoted by the usual CSV rule. A cell whose first character is `=`, `+`, `-`, `@`, tab, or CR gains one leading apostrophe so a spreadsheet is less likely to treat it as a formula. The JSON error document remains authoritative (§G.1.1).

The lexeme of an unpaired surrogate is the source escape, so the record stays UTF-8.

## 13. Acceptance of this design

The design is acceptable for implementation only when all of the following hold:

1. The flowchart, this revision, and the expected results agree, including the seven closures in [`CONSISTENCY.md`](CONSISTENCY.md).
2. The Author approves the package.
3. The six approved witness fingerprints stay as written.
4. The PROJECT-01 mathematical core and its five design documents stay the accepted bytes.
5. No runner, sorter, command-line program, executable, or PROJECT-02 behavior is added in order to make this component pass.

There is no implementation suite. That absence blocks implementation acceptance. It does not block review of this design.

## 14. Out of scope

Process isolation, manifests, timeouts, exit codes, packaging, the sorter, section storage, PROJECT-01 commands, and every later project's mathematics.
