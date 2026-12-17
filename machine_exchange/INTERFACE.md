# INFRA-01 interface

**Status: interface version 1 of this repository, accepted and published.** The Author approved the INFRA-01 design and authorized this implementation on 2026-12-17. ChatGPT gave independent technical acceptance on 2026-12-17, and the Author accepted the implementation the same day. This version is not the wire `format_version` `1.0.0`, and it is not a historical command-line version. This file does not authorize a process runner, a sorter, a command-line program, or PROJECT-02.

The contract is the approved design in [`design/`](design/). This file names the Python spelling. Exception text is not part of the contract. A document fault is a `Rejection`. An ill-formed registry is a `RegistryFault`. A value of the wrong Python type, after a well-formed registry, is `TypeError`.

Import from `machine_exchange`. The standard library is the only dependency. There is no command-line program.

## Records

| Record | Fields | Meaning |
|---|---|---|
| `Document` | `format`, `format_version`, `schema`, `schema_version`, `payload`, `provenance`, `canonical` | Accepted document. `format` is `machine_exchange`. `format_version` is `1.0.0`. `payload` is a `Tagged` value. `provenance` is absent or a `Provenance`. `canonical` is the UTF-8 spelling. The record is immutable |
| `Tagged` | `type_name`, `fields` | One tagged object. `fields` is a tuple of `(name, value)` in Unicode code-point order. The name `type` is not a field |
| `Rational` | `numerator`, `denominator` | Exact ratio in lowest terms. The denominator is positive |
| `Provenance` | `component`, `interface_version`, `artifact_version`, `inputs` | Fixed provenance shape. No `type` tag. `inputs` keeps the caller's order |
| `InputItem` | `name`, `sha256` | One provenance input |
| `Incoming` | `schema_id`, `schema_version`, `payload`, `provenance` | Typed value to encode. The format literals are supplied by encode |
| `Rejection` | `faults`, `error_bytes`, `csv_bytes` | Document rejection. `error_bytes` is the error document. `csv_bytes` is the problems CSV of those same rows. There is no successful document and no fingerprint of the rejected input |
| `Fault` | `class_name`, `kind`, `category`, `role`, `location`, `line`, `column`, `text`, `message` | One defect. `kind` and `category` are the approved wire mapping. Absent coordinates are `None` |
| `RegistryFault` | `message` | The caller registry is ill-formed. No error document and no CSV |
| `Schema` | `schema_id`, `version`, `root`, `types` | One registry entry |
| `ObjectType` | `name`, `fields` | Field order is the registry order used for missing fields |
| `Field` | `name`, `presence`, `type` | Presence is `required` or `optional` |
| `Scalar` | `name` | One §G.1.2 scalar |
| `EnumType` | `values` | Closed list of strings |
| `ListType` | `item` | List of one descriptor |
| `ObjectRef` | `name` | Object type named in the same schema |

`decode_document` is the only successful way to create a `Document`. Calling `Document(...)`, `Rational(...)`, `Tagged(...)`, `Schema(...)`, or the other record constructors directly raises `TypeError`.

## Operations

| Python name | Arguments | Returns |
|---|---|---|
| `decode_document` | `bytes`, registry | `Document`, `Rejection`, or `RegistryFault` |
| `encode_document` | `Incoming` or `Document`, registry | `bytes`, `Rejection`, or `RegistryFault` |
| `canonical_bytes` | `Document` | the canonical UTF-8 bytes, or `TypeError` |
| `fingerprint` | `Document` | lowercase SHA-256 of those bytes, or `TypeError` |
| `fingerprint_of_bytes` | `bytes` | lowercase SHA-256 of those exact bytes. This does not accept a document |
| `rejection_package` | list or tuple of `Fault` | `Rejection`. The report is truncated when it would exceed 1,048,576 bytes |
| `take_registry` | list or tuple of `Schema` | an immutable snapshot, or `RegistryFault` |
| `rational` | exact integers | `Rational`, reduced |
| `tagged` | type name, fields | `Tagged` |
| `incoming` | schema id, version, payload, optional provenance | `Incoming` |
| `provenance` | component, interface version, artifact version, inputs | `Provenance` |
| `input_item` | name, sha256 | `InputItem` |
| `schema` | id, version, root, object types | `Schema` |
| `object_type` | name, fields | `ObjectType` |
| `field` | name, presence, descriptor | `Field` |
| `scalar` | scalar name | `Scalar` |
| `enumeration` | strings | `EnumType` |
| `list_of` | descriptor | `ListType` |
| `object_of` | object-type name | `ObjectRef` |
| `fault` | internal class, location, and the optional coordinates | `Fault` |

`INTERFACE_VERSION` is `"1"`. `FORMAT_NAME` is `machine_exchange`. `FORMAT_VERSION` is `1.0.0`. `BYTE_LIMIT` is 1048576. `MAX_DEPTH` is 32. `MAX_DIGITS` is 100.

## Containers and rejection

| Input | Accepted | Rejected |
|---|---|---|
| Document bytes | exact `bytes`, after a well-formed registry | `TypeError` for `bytearray` and every other type. An ill-formed registry returns `RegistryFault` without reading the bytes |
| Registry | exact `list` or `tuple` of exact `Schema` records | `RegistryFault` for any other container, for a subclass of `list`, `tuple`, or `Schema`, for a missing slot, for a cyclic list descriptor, for a registry string that is not a Unicode scalar, and for a schema that fails the pseudocode §2 checks |
| Integer | exact `int` | a Boolean is not an integer. A subclass of `int` is not an integer |
| Rational | `rational` reduces a ratio of exact integers | `TypeError` for a Boolean. `ValueError` for a zero denominator. A forged unreduced record is a document fault at encode |
| Tagged field value | `int`, `bool`, `str`, `Rational`, `Tagged`, or a `list` or `tuple` of those | `TypeError` for another container or a subclass. A Boolean in an integer field, a string in a rational field, a forged unreduced rational, an unpaired surrogate, and a repeated field name are document faults at encode |
| Encode success | exact `bytes` | `Rejection` writes no successful document. `RegistryFault` writes none either |

A caller list or tuple is copied. The codec does not append to it. Rejected input bytes are left unchanged.

`canonical_bytes` and `fingerprint` refuse a forged document. They repeat the digit bound, the depth bound, the Unicode-scalar check, the field checks, and the canonical-length bound. A stored spelling is not accepted when those checks fail. `fingerprint_of_bytes` hashes its argument and does not accept a document. `encode_document` rechecks a document against the caller registry. A Boolean planted in an integer field is a `Rejection` even when the private construction token was copied.

A typed string is a sequence of Unicode scalars. An unpaired surrogate in a value or a field name is `unpaired-surrogate`. Its lexeme is the `\u` escape, so the error document and the CSV stay UTF-8. A repeated typed field name is `duplicate-key`, and encode writes no successful document bytes. An incomplete registry record is `RegistryFault` before any document byte is read. A cycle of object-type names remains well formed.

A stored `format` or `format_version` other than the exchange literals is refused. Those stored literals are checked. They are not replaced by the constants and then accepted. `canonical_bytes` and `fingerprint` raise `TypeError`. `encode_document` returns `format-mismatch` and no successful document. A missing document or incoming slot is `TypeError`. A stored schema is accepted only when it is the complete indexed snapshot for that document; a missing schema slot is `TypeError`. `rejection_package` refuses a fault whose slots are missing, whose text is not a Unicode scalar, or whose wire kind is not the approved mapping. A present line or column is a 1-based integer of at most 100 digits. A stored field table, a nested array, and provenance inputs are tuples. These refusals are not attribute errors.

## Wire and errors

The wire format literal and format version are the design literals. The package interface version is not written into a document.

The 14 wire kinds, their categories, roles, and messages are pseudocode §4. `json-float` and `nonfinite-number` use category `UnsupportedInput`. The other document kinds use `InputError`. Kind `schema` with `InputError` is the AR-5 pair. A registry fault has no wire kind.

The error document uses schema id `machine-exchange.error` version `1.0.0`. Absent line and column are omitted, not JSON null. The problems CSV header is `role,kind,line,column,path,text,message`. JSON remains authoritative.

## Outside this interface

No process runner, universal sorter, command line, executable, or PROJECT-02 schema. Witness schemas are built by the caller. They are not stored in this package.

## Checks

From the repository root, with the project virtual environment:

```
python -m unittest -v machine_exchange.tests.test_exchange
python -m machine_exchange.demo
python -m unittest -v project01_ordered_units.tests.test_project01
python -m project01_ordered_units.demo
```
