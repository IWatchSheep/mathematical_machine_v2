# INFRA-01 traceability

**Status: reading aid for the implementation.** The approved specification is [`design/FLOWCHART.md`](design/FLOWCHART.md), [`design/PSEUDOCODE.md`](design/PSEUDOCODE.md), and [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md). Those files were not rewritten. The tables below are the map used to write `core.py`.

`FLOWCHART.md` is ChatGPT's text. Its Mermaid charts are the flowchart specification. This file does not replace them. The Assignment 07A and 07B revision notes are part of that file. The notes below name the Python that follows those notes.

## F1 — Document admission and strict decoding

| Node | Chart | Python |
|---|---|---|
| A1 | Caller supplies bytes and a registry | `decode_document` |
| A2 | Registry structurally valid | `take_registry` |
| A3 | Caller fault, no document | `RegistryFault` before any read of the bytes |
| A4 | UTF-8 and admitted JSON | the byte-length test, then `bytes.decode`, then `_admit` |
| A5 | One value, with locations and pairs | `_Parser.parse_value` |
| A6 | Duplicate key, float, nonfinite token, null, or invalid token | the keyword, number, and string branches. The first fault returns |
| A7 | One top-level object and no trailing non-whitespace | `_admit` after the parse |
| A8 | Located rejection, no payload | `rejection_package` |
| A9 | Proceed to F2 | `_check_envelope` |

Assignment 07A. A top-level value that is not an object is `invalid-json` only. There is no fallthrough to `wrong-type`.

Assignment 07B. `_Parser.parse_value` tests `depth > 32` before it reads that value. A scalar or an empty container at depth 32 is read. A value at depth 33 is one `resource-limit` fault, and its children are not read. An input longer than 1,048,576 bytes is one `resource-limit` fault with no line or column, before UTF-8 decoding. After F2 accepts a document, `decode_document` measures `canonical` and returns one `resource-limit` fault when that spelling is longer than 1,048,576 bytes. Those bytes are not returned.

A number token with more than 100 digit characters is `resource-limit` inside `_number`, before `int` and before the float-or-invalid classification. A leading `-` is not a digit.

## F2 — Envelope, registry, and fields

| Node | Chart | Python |
|---|---|---|
| B1 | Parsed object | the object from `_admit` |
| B2 | Envelope columns, reject extras | the input-order loop in `_check_envelope` |
| B3 | Format literals, ID, and VER | the same loop |
| B4 | Matching registry entry | `_lookup`, only when the id and version match their patterns |
| B5 | Payload root tag and fields | `_check_object` |
| B6 | Selection fault, payload not checked against an invented schema | `unknown-schema`, and no call to `_check_object` |
| B7 | Present fields, recurse | `_check_type` |
| B8 | Missing required fields | after the keys, in registry order, including the absent name |
| B9 | Provenance when present | `_check_provenance`, even if the payload was not walked |
| B10 | Any fault | the collected tuple |
| B11 | Faults only | `rejection_package` |
| B12 | Immutable document | `_install_document` |

A wrong kind records one fault and does not descend. Format mismatch does not by itself skip a selected payload. Provenance field order is producer, then inputs. Producer order is component, interface version, artifact version. Each input is name, then sha256. Those objects have no `type` tag.

## F3 — Exact field value and fraction checks

| Node | Chart | Python |
|---|---|---|
| C1 | Field and declared type | `_check_type` |
| C2 | Wire kind matches | Boolean before integer; then the kind tests |
| C3 | Rational type | `_RATIONAL_SCALARS` |
| C4 | Integer bounds, patterns, ENUM, BOOL, list, object | the scalar, enum, list, and object branches |
| C5 | Numerator and denominator | `_parse_fraction` for a wire string. A typed string is `wrong-type` |
| C6 | Denominator and canonical spelling | zero denominator, then `_spell_fraction` |
| C7 | Single-field bounds | `_check_bounds`. OFFSET does not read width |
| C8 | Type fault, stop this field | one appended fault, no descent |
| C9 | Constraints | the bound and pattern tests |
| C10 | Validated exact value | `_extract` after the fault list is empty |

Assignment 07A. The integer token `-0` becomes 0. The fraction string `-0` is `noncanonical-fraction`.

Assignment 07B. `_parse_fraction` returns `resource-limit` when either digit run has more than 100 digit characters, before `int`, before a zero denominator, and before the spelling comparison. A typed rational uses the same digit test on the stored numerator and denominator before reduction.

## F4 — Canonical encoding and fingerprints

| Node | Chart | Python |
|---|---|---|
| D1 | Validated document or typed record | `encode_document` |
| D2 | Validate and project | `_resource_incoming`, then `_check_envelope` on `_typed_envelope` |
| D3 | Validation succeeds | a fault tuple returns `rejection_package` and no success bytes |
| D4 | Encode, sorted keys, list order kept | `_canon` |
| D5 | Canonical UTF-8, no added newline | `_document_spelling` |
| D6 | SHA-256 | `fingerprint` |
| D7 | Return bytes and the document can be fingerprinted | encode returns `bytes`. `fingerprint` reads them |
| D8 | Raw caller bytes | the argument of `fingerprint_of_bytes` |
| D10 | Hash of those bytes, not acceptance | `fingerprint_of_bytes` |

A Boolean is tested before an integer in `_canon` and in `_check_type`. `canonical_bytes` recomputes the spelling and refuses a forged record. Decode of the canonical bytes, then encode, returns those bytes.

Assignment 08A. `_resource_walk` rejects a surrogate in a typed string before a path can contain it, and `_surrogate_fault` stores the `\u` escape. `_check_object` rejects a repeated typed field as `duplicate-key` and does not keep the later value. `canonical_bytes` runs `_resource_incoming` and `_check_envelope` before it trusts `canonical`. `take_registry` reads missing slots and cyclic list descriptors as `RegistryFault` and does not read document bytes.

Assignment 08B. `_document_view` and `_require_incoming` refuse a missing slot. `_schema_complete` requires every slot of the stored indexed snapshot. `_typed_envelope` and `_resource_incoming` check the stored format literals and do not replace them with the constants. `_fault_complete` refuses an incomplete fault or a wire kind outside the approved mapping before an error document is spelled. `_coordinate` refuses a line or column that is not a 1-based integer of at most 100 digits, including a value forged after `fault`. `_stored_tuples` refuses a list standing in for a stored field table, nested array, or provenance input. Constructors still copy a caller list into a tuple. `canonical_bytes` and `fingerprint` refuse a forged literal, an incomplete schema, or a stored spelling that disagrees with the checked value.

Assignment 07B. `_resource_incoming` walks keys in code-point order and lists in index order. The first value deeper than 32 is one fault. Its children are not visited. An integer or rational with more than 100 digits is one fault, and the decimal spelling of that integer is not built. The canonical-length test is the same one named under F1.

## F5 — Rejection reporting

| Node | Chart | Python |
|---|---|---|
| E1 | Faults | the tuple passed to `rejection_package` |
| E2 | Class, path, lexeme, position | `Fault` |
| E3 | Registry fault | `take_registry` returns `RegistryFault` and does not build a document |
| E4 | Separate caller fault | no `error_bytes` and no `csv_bytes` |
| E5 | Approved mapping | `_WIRE` |
| E7 | Error records | `_error_object`. Line and column are omitted when absent |
| E8 | Problem rows and CSV | `_csv_bytes` |
| E9 | Rejection only | `Rejection` |

Assignment 07A. `json-float` and `nonfinite-number` use category `UnsupportedInput`. Every other document kind uses `InputError`.

Assignment 07B. When the full report is longer than 1,048,576 bytes, `rejection_package` keeps the longest prefix that fits with one summary fault. The summary message is `The rejection report omits N faults.` The packager does not decode that report.
