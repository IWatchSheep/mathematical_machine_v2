# Exact exchange requirements

**Status: design proposed for independent review. Awaiting ChatGPT's flowchart and the Author's design approval.** This file states what the exact exchange component must do. It does not authorize Python. No operation below was taken from the original implementation. Historical acceptance of INFRA-01, including commit `adada2c` and interface 1.0.0 on the original machine, is not acceptance of this design.

The governing text is the original Mathematical Machine README, 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. The passages this component uses are quoted in [`../../reference/INFRA_01_GOVERNING_PASSAGES.md`](../../reference/INFRA_01_GOVERNING_PASSAGES.md). Where §G and §F differ, §G governs.

This component is supporting engineering. It contains no mathematics of the ten projects (E-G.1). It is not an eleventh project (§F.0).

## 1. Where this component sits

**Governing requirement (§F.0; E-G.1; E-18; §G.2; §G.4.4).** After the mathematical core of PROJECT-01, the shared infrastructure is built in this order:

1. Exact exchange: `machine_exchange/`. Documents, exact numbers, canonical form, fingerprints, and error records. This design.
2. Safe process runner: `machine_runner/`. Manifest check, fresh working directory, stale-output guard, timeouts, and publication of a run. It consumes exchange documents. It is not designed here.
3. Universal sorter and section store: INFRA-03. Rule tables, tagging, sorting, routing, assembly, and sealed sections. It is built on the exchange component and uses the runner for published outputs. It is not designed here.
4. PROJECT-01's command-line program and executable, only after those three, with the accepted mathematical core unchanged.
5. PROJECT-02 only after that executable pattern. PROJECT-02 is not started.

§F.0 names the exchange package and the runner in one step, and the historical machine published them as two components, INFRA-01 and then INFRA-02. §G.2 records the runner as depending on the exchange component, and §G.4.4 says the exchange component provides every document, exact number, canonical form, and error. One independently reviewable component is the exchange component. The runner and the sorter are later components.

**Engineering decision.** The design files of this proposal live in `machine_exchange/design/`. The directory name `machine_exchange/` is the name in §F.2.5, E-G.1, and E-18. No Python package is created by this proposal.

## 2. Responsibility

The component reads and writes exchange documents.

- A document is one JSON object with the columns of `X.T.Document` (§G.4.1).
- Integers are JSON integers. Fractions are canonical strings (E-D.2).
- A fingerprint is the SHA-256 of the canonical UTF-8 bytes and of no other spelling (E-D.6).
- A schema is a versioned registry entry supplied by the caller (E-D.1). This component checks a document against that entry. It does not contain a project's command tables.
- A rejection is data. This component does not exit a process and does not choose exit codes 0, 1, or 2. Those codes are the command contract of a later program (E-C; §G.4.3).

On the wire, a table is a JSON list of tagged row objects inside a document. A command request or result is one bundle object. JSON is authoritative. CSV is inspection only (§G.1.1).

## 3. Boundaries

| Concern | Owner | This design |
|---|---|---|
| Strict JSON, exact integers and fractions, canonical bytes, fingerprints, document and error records | Exact exchange | Specified here |
| Call manifest, artifact-folder verification, fresh directory, stale output, timeouts, process exit | Safe process runner (§F.2.6 E-B, E-E; §G.4.2) | Not specified |
| Rule tables, tagging, row order by primary key, routing, section store | Sorter (§G.4.4, including S.V3) | Not specified |
| Mathematical operations, domain results such as `NoEqualPartition` or `Unconstrained` | The project that owns the statement (§F.2.3; AR-5) | Not specified |
| PROJECT-01 command bundles in §G.5.1 | A later command-line stage | Not specified |
| `KeyPart` and `SourceRef` row schemas | Each project's registry (§G.4.1). The columns are stated in §G.1.4 for that later registry | Not built into this component |
| Relational check `0 ≤ offset < width` | Sorter relation rules (S-AR-8) | Not specified. A single OFFSET value is checked only for being a canonical fraction ≥ 0 |

AR-5 keeps domain validation in the project that owns the domain and leaves this component unchanged. A well-formed document whose mathematical answer is "does not exist" is not a rejection by this component.

**Later wording governs.** E-D.4 says every object is tagged. §G.4.1 lists the document columns and does not include `type`. §G.1.1 says the tagged objects are the row objects inside the document. The envelope, including provenance, uses the listed columns and is not given a `type` field. Every payload object, including a bundle object and each row, has a `type` tag (E-D.4). The field name `type` is reserved by this component (F-3).

## 4. Document

**Governing requirement (§G.4.1).** One document has:

| Field | Presence | Value |
|---|---|---|
| `format` | required | the format literal below |
| `format_version` | required | the version literal below |
| `schema` | required | schema identifier, type ID |
| `schema_version` | required | type VER |
| `payload` | required | one JSON object, checked against the selected schema's root type |
| `provenance` | optional | omitted when absent; never JSON `null` (§G.1.6) |

Unknown fields are rejected (E-D.3). A missing required field is rejected (§G.1.1).

**Engineering decision.** The format literal is `machine_exchange`. The format-version literal is `1.0.0`. §G.2 names interface 1.0.0 for the historical exchange component and does not give a different format token. These two literals are this repository's spelling of the envelope. A document whose `format` or `format_version` differs is rejected. Acceptance of this design does not by itself accept an interface version.

**Governing requirement (E-D.5; §G.4.1).** When provenance is present it is an object with exactly:

- `producer`, an object with exactly `component` (ID), `interface_version` (VER), and `artifact_version` (VER);
- `inputs`, a JSON array of objects. Each object has exactly `name` (TEXT) and `sha256` (SHA).

The array order is the caller's order. This component does not sort it. It hashes bytes it is given. It does not open a filesystem path and does not search for a file. The runner owns paths and manifests.

## 5. Values

**Governing requirement (E-D.2, E-D.3; §G.1.2; §G.1.6).**

| Wire value | Rule |
|---|---|
| JSON integer | An optional minus and digits, with no leading zero except for zero itself. No fraction, no exponent, no plus sign. `true` and `false` are not integers |
| JSON float, including `1.0` and `1e2` | Rejected, even when the field would otherwise be an integer |
| `NaN`, `Infinity`, `-Infinity` | Rejected |
| Fraction | A string in the canonical spelling of §6. The JSON number `2` is not a fraction |
| JSON `null` | Rejected. An optional field is omitted |
| Boolean | `true` or `false` only, and only for a BOOL field |
| Duplicate object key | Rejected. The second occurrence is the fault. A parser that keeps one of the two values is not this component |

Input may contain JSON whitespace between tokens. That whitespace is not part of the canonical bytes. Whitespace inside a string is significant. Bytes that are not UTF-8 are rejected before parsing. A UTF-8 BOM is rejected. After one JSON value, only whitespace may remain.

## 6. Canonical fraction

**Governing requirement (E-D.2, E-D.3).** The stated spellings are `"3/2"`, `"-5/4"`, and `"0"`. The stated non-canonical example is `"6/4"`. A zero denominator is rejected on its own, not as a non-canonical spelling.

**Reading of those examples.** The canonical spelling of a rational is one of:

- `0` for zero;
- the decimal spelling of a non-zero integer, with a leading `-` when the integer is negative, and with no leading zeros;
- a non-zero integer spelling, a slash, and a denominator greater than 1, with no leading zeros, when the rational is not an integer. The denominator is positive. The greatest common divisor of the absolute value of the numerator and the denominator is 1.

Thus `"2/1"`, `"0/1"`, `"4/2"`, `"-0"`, and `"3/02"` are not canonical. `"5/-4"` and `"3 / 2"` are malformed. `"1/0"` and `"0/0"` are zero denominators.

Lowest terms are this integer condition. They are not a result of PROJECT-06.

## 7. Canonical bytes and fingerprints

**Governing requirement (E-D.6).** The canonical byte string is UTF-8. Object keys are sorted. There is no insignificant whitespace. Fractions use the spelling above. The fingerprint is SHA-256 of those bytes only, written as 64 lowercase hexadecimal characters (§G.1.2, type SHA).

**Engineering decision.** Key order is Unicode code-point order of the key strings. Array order is kept. The encoder writes no space and no newline. A JSON string is written with raw UTF-8 for every character except quotation mark, reverse solidus, and the control characters U+0000 through U+001F, which use the JSON escapes. Solidus is not escaped. Hexadecimal escapes use lowercase digits. This is the one spelling that a fingerprint may use. An input string that uses a longer escape is accepted and then rewritten in this spelling.

**Engineering decision.** The integer token `-0` is the integer zero on input and is written `0` in the canonical bytes. The fraction string `"-0"` is non-canonical and is rejected.

This component does not sort table rows. Row order by primary key is S.V3, which belongs to the sorter. Shuffling rows changes the canonical bytes of this component. That is intended.

## 8. Schema check

**Governing requirement (E-D.1, E-D.3; §G.1.1; §G.1.2).** The caller supplies a registry. Each entry has a schema identifier, a schema version, one root object type, and the object types that payload may use. Each field is required or optional and has one type from §G.1.2.

The single-value constraints of that type table are checks of this component:

| Type | Accepted value |
|---|---|
| INT | a JSON integer |
| NAT | a JSON integer ≥ 0 |
| POS | a JSON integer ≥ 1 |
| RAT, TIME | a canonical fraction string. TIME is not converted to a lattice index |
| WIDTH | a canonical fraction string whose value is > 0 |
| HEIGHT | a canonical fraction string whose value lies in `[0, 1]` |
| OFFSET | a canonical fraction string whose value is ≥ 0. No comparison with another field |
| BOOL | `true` or `false` |
| ID | a string matching `[A-Za-z0-9][A-Za-z0-9_.-]*` of 1 to 64 characters |
| RUN | 32 lowercase hexadecimal characters |
| SHA | 64 lowercase hexadecimal characters |
| VER | `X.Y.Z` with each part a decimal integer and no leading zeros |
| ENUM | a string in the entry's closed list |
| TEXT | a JSON string |
| LIST | a JSON array of the stated item type, including an empty array. Order is kept |
| object | a JSON object whose `type` equals the object type name, with the registry's fields |

`true` or `false` where an integer type is required is the rejection E-D names for that case. An integer where a BOOL field is required is a wrong type (§G.1.2: a Boolean is never an integer).

**Engineering decision.** A registry field must not be named `type`. The codec supplies the tag rule. A registry that repeats a field name, names a missing object type, or breaks the ID or VER rules for its own identifiers is a caller fault. No document is decoded from a caller fault.

Unknown schema identifier or version is a document rejection (E-D.1). Project command schemas, including §G.5.1, are not entries of this design. The witness registry in the expected results is a fixture for review. It is not a project interface.

## 9. Errors

**Governing requirement (§G.4.1; §G.1.6).** A rejection does not return a payload. The error record has the columns `category`, `kind`, `message`, `location`, and optional `line` and `column`. The problems table has `role`, `kind`, `line`, `column`, `path`, `text`, and `message`.

**Unresolved (§G.4.1).** The same table says `kind` has 14 kinds and does not list them. It names `category` and `role` and does not list their values. The search of the governing README finds no list. This design does not assign those strings. The pseudocode stops at that assignment. The rejection behavior in §§5–8 is still specified. Message wording is not an acceptance contract.

**Engineering decision.** Until those lists are supplied by a governing passage, acceptance of a rejection matches the rejection class, the location, the line and column when the class has a token, and the lexeme. It does not match a wire `kind` or `category`. Inventing 14 labels in order to match the count would choose the unresolved point. That guess is not used.

**Engineering decision.** A syntax fault, a float, `NaN`, `Infinity`, or a duplicate key stops at the first fault. Schema faults on a fully parsed value are collected in input order, so the problems table can hold more than one row. The two open vocabulary columns are not filled.

## 10. Acceptance of this design

The design is acceptable for implementation only when all of the following hold:

1. ChatGPT has constructed the flowchart from the governing README, not from this pseudocode.
2. The comparison of the README, the pseudocode, and that flowchart is recorded, including the unresolved kind list.
3. The Author approves the resulting package.
4. The expected results in [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md) are unchanged by the later program. A numerical pass is not a reason to rewrite them.
5. The PROJECT-01 mathematical core, its tests, and its five design documents stay the accepted bytes.
6. No runner, sorter, command-line program, executable, or PROJECT-02 behavior is added in order to make this component pass.

There is no implementation suite for this component. That absence blocks implementation acceptance. It does not block review of this design.

## 11. Out of scope

Process isolation, manifests, timeouts, exit codes, packaging, the sorter, section storage, PROJECT-01 commands, and every later project's mathematics.
