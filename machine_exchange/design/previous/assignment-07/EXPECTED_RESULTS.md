# Exact exchange expected results

**Status: proposed with the requirements and the pseudocode. Awaiting the Author's design approval.** These values are a second construction from [`REQUIREMENTS.md`](REQUIREMENTS.md) and [`PSEUDOCODE.md`](PSEUDOCODE.md). They are not copied from an implementation. There is no implementation of this component. A later program that disagrees with a row here is wrong. The row is not rewritten to match the program.

The witness registry below is a review fixture. It is not a project command schema and it is not §G.5.1.

Message wording is not a result. Wire `kind`, `category`, and problem `role` are not results. §G.4.1 does not list them, and the pseudocode stops before assigning them.

## 1. Witness registry

Two schemas.

`witness-sample.io` version `1.0.0`, root `Sample`.

`witness-bundle.io` version `1.0.0`, root `Bundle`. Object types `Bundle` and `Sample`.

`Sample` fields, in this order:

| Field | Presence | Type |
|---|---|---|
| `n` | required | INT |
| `q` | required | RAT |
| `flag` | optional | BOOL |
| `label` | optional | ID |
| `width` | optional | WIDTH |
| `offset` | optional | OFFSET |

`Bundle` fields, in this order:

| Field | Presence | Type |
|---|---|---|
| `rows` | required | LIST of OBJECT `Sample` |
| `note` | optional | TEXT |

Neither field list contains `type`. Every payload object still carries `type` (E-D.4, F-3).

Envelope literals: `format` is `machine_exchange`, `format_version` is `1.0.0`.

## 2. Canonical documents

Each document is one line of UTF-8 with no trailing newline. The fingerprint is the lowercase SHA-256 of those exact bytes.

### W0, integer zero

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"n":0,"q":"0","type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Bytes | SHA-256 |
|---|---|
| 150 | `a01ed357c5fc82659703c051d9756aaa5b067c869443c88ad0e047fbf4730fd2` |

Decoded payload: `n` is the integer 0, `q` is the rational 0, `type` is `Sample`. Provenance is absent.

### W1, a non-integer fraction

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"n":2,"q":"3/2","type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Bytes | SHA-256 |
|---|---|
| 152 | `9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3` |

`q` is the rational 3/2. The JSON number `1.5` is not a spelling of this value.

### W1 with optional fields

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"flag":false,"label":"row-a","n":2,"q":"-5/4","type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Bytes | SHA-256 |
|---|---|
| 182 | `50e5585da0b2f0e1c10d7c8e6bee3273697d2ffe98cb33b9a4443fdc34452f9c` |

`flag` is the Boolean false. `label` is the ID `row-a`. `q` is the rational −5/4. Key order inside the payload is `flag`, `label`, `n`, `q`, `type`.

The same document with `flag` equal to `true` is also accepted. Its canonical spelling uses `true` in that same key position. Absence of `flag` is W1, which is a different document. JSON `null` is neither absence nor false.

### W1 with provenance

The input digest is the fingerprint of W1, the 152-byte document above.

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"n":2,"q":"3/2","type":"Sample"},"provenance":{"inputs":[{"name":"input.json","sha256":"9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3"}],"producer":{"artifact_version":"1.0.0","component":"witness","interface_version":"1.0.0"}},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Bytes | SHA-256 |
|---|---|
| 366 | `b0b03b6251effbe567d5b457aef511cb3d8aaec2f2be7ae1dfef354339cf8fed` |

Root key order is `format`, `format_version`, `payload`, `provenance`, `schema`, `schema_version`. Inside provenance, `inputs` precedes `producer`. Inside producer, the order is `artifact_version`, `component`, `interface_version`.

### W2, list order is kept

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"rows":[{"n":1,"q":"0","type":"Sample"},{"n":2,"q":"3/2","type":"Sample"}],"type":"Bundle"},"schema":"witness-bundle.io","schema_version":"1.0.0"}
```

| Bytes | SHA-256 |
|---|---|
| 211 | `bc9d9c4ed0367eb918dd781a52eec282f985fcc9e29ac6a88ff932d239433072` |

The row with `n = 1` stays before the row with `n = 2`. This component does not sort rows. The opposite order is a different document and a different fingerprint.

### Offset is not compared with width

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"n":2,"offset":"3/2","q":"0","type":"Sample","width":"1/2"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Bytes | SHA-256 |
|---|---|
| 179 | `55b4b526d29b9570cba87ab68307d1110c0cdb38bcf5d48849eb3591ceacb8d7` |

`offset` is 3/2 and `width` is 1/2. Both spellings are canonical. 3/2 is not less than 1/2. This component accepts the document. The comparison belongs to the sorter (S-AR-8), which is not this component.

## 3. Input that canonicalizes

### Whitespace and key order

This input is accepted. Its canonical bytes and fingerprint are W1.

```
{
  "schema_version": "1.0.0",
  "schema": "witness-sample.io",
  "payload": {"type": "Sample", "q": "3/2", "n": 2},
  "format_version": "1.0.0",
  "format": "machine_exchange"
}
```

The newline and the spaces are JSON whitespace. They are not part of the 152 canonical bytes.

### Integer token `-0`

A document that is W0 except that the payload integer is the token `-0` decodes to the integer 0 and its canonical bytes are W0. The fraction string `"-0"` does not. It is rejected as `noncanonical-fraction`.

## 4. Fraction strings

These are the string checks of `parse fraction`, before a field bound.

| String | Result |
|---|---|
| `3/2` | rational 3/2 |
| `-5/4` | rational −5/4 |
| `0` | rational 0 |
| `2` | rational 2/1, canonical spelling `2` |
| `-3` | rational −3/1, canonical spelling `-3` |
| `6/4` | `noncanonical-fraction` |
| `2/1` | `noncanonical-fraction` |
| `0/1` | `noncanonical-fraction` |
| `4/2` | `noncanonical-fraction` |
| `-0` | `noncanonical-fraction` |
| `1/0` | `zero-denominator` |
| `0/0` | `zero-denominator` |
| `5/-4` | `malformed-fraction` |
| `3 / 2` | `malformed-fraction` |
| `+3/2` | `malformed-fraction` |
| empty string | `malformed-fraction` |

Encoding the rational 3/2 produces the JSON string `"3/2"`, not a JSON number.

## 5. Rejections

Each row is one input and the faults decode must return. No payload and no fingerprint are returned. Line and column are 1-based on the input as written, which is a single line. The column is the first code point of the JSON token. For a string, that is the opening quotation mark, and the lexeme is the characters between the quotation marks. For any other token, the lexeme is the token.

### One syntax fault stops the parse

The float input is:

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"n":1.0,"q":"0","type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Class | Path | Line | Column | Lexeme |
|---|---|---|---|---|
| `json-float` | the value token | 1 | 70 | `1.0` |

`1.0` is a float even though it is numerically an integer. The field `q` is not also checked.

`NaN` in place of `1.0` is class `nan`, line 1, column 70, lexeme `NaN`.

`Infinity` in place of `1.0` is class `infinity`, line 1, column 70, lexeme `Infinity`.

The duplicate-key input is:

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"n":1,"n":2,"q":"0","type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Class | Path | Line | Column | Lexeme |
|---|---|---|---|---|
| `duplicate-key` | `/payload/n` | 1 | 72 | `n` |

The decoded integer is neither 1 nor 2. There is no document.

A UTF-8 BOM before W1 is `invalid-json` at line 1, column 1. Bytes that are not UTF-8 are `invalid-utf8`. A second JSON value after W1, other than whitespace, is `invalid-json`. An empty byte string is `invalid-json`. A top-level JSON array is `invalid-json`.

### Schema faults

Fraction `"6/4"`:

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"n":2,"q":"6/4","type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Class | Path | Line | Column | Lexeme |
|---|---|---|---|---|
| `noncanonical-fraction` | `/payload/q` | 1 | 76 | `6/4` |

Denominator 0, same shape with `q` equal to `"1/0"`:

| Class | Path | Line | Column | Lexeme |
|---|---|---|---|---|
| `zero-denominator` | `/payload/q` | 1 | 76 | `1/0` |

Boolean where an integer is required:

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"n":true,"q":"0","type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Class | Path | Line | Column | Lexeme |
|---|---|---|---|---|
| `bool-for-integer` | `/payload/n` | 1 | 70 | `true` |

JSON null, which is not the absence of `flag`:

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"flag":null,"n":2,"q":"0","type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Class | Path | Line | Column | Lexeme |
|---|---|---|---|---|
| `json-null` | the token | 1 | 73 | `null` |

This is a syntax fault, so it stops.

Unknown field:

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"extra":1,"n":2,"q":"0","type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Class | Path | Line | Column | Lexeme |
|---|---|---|---|---|
| `unknown-field` | `/payload/extra` | 1 | 66 | `extra` |

Missing required `q`:

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"n":2,"type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Class | Path | Absent field |
|---|---|---|
| `missing-field` | `/payload` | `q` |

The opening `{` of `/payload` is column 65 of that line.

WIDTH bound, after a canonical spelling:

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"n":2,"q":"0","type":"Sample","width":"0"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Class | Path | Line | Column | Lexeme |
|---|---|---|---|---|
| `type-constraint` | `/payload/width` | 1 | 104 | `0` |

`"0"` is a canonical fraction. The rejection is the WIDTH bound, not the spelling. `"-1/2"` on `width` is the same class. `"2/4"` on `width` is `noncanonical-fraction` and the bound is not reached.

A negative `offset` is `type-constraint`. A positive `offset` that is greater than or equal to `width` is the accepted document in §2.

`schema` equal to `missing.io` with version `1.0.0`, and an otherwise W0-shaped envelope, is `unknown-schema`. No payload check is performed.

`format` equal to `other` is `format-mismatch`.

An integer `1` in `flag` is `wrong-type` at `/payload/flag`. A Boolean is never an integer, and an integer is never a Boolean (§G.1.2).

`label` equal to `_bad` is `type-constraint` because an ID does not start with `_`. `label` equal to `row-a` is accepted, as in the optional-field document.

### Two schema faults, input order

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"n":true,"q":"6/4","type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Order | Class | Path | Lexeme |
|---|---|---|---|
| 1 | `bool-for-integer` | `/payload/n` | `true` |
| 2 | `noncanonical-fraction` | `/payload/q` | `6/4` |

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"extra":1,"n":2,"type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Order | Class | Path | Lexeme or absence |
|---|---|---|---|
| 1 | `unknown-field` | `/payload/extra` | `extra` |
| 2 | `missing-field` | `/payload` | field `q` is absent |

Unknown keys are recorded in input order. Required absences are recorded afterwards, in registry order.

## 6. Caller registry

A registry that declares a field named `type`, or two fields with the same name, or a root type that is not defined, is class `registry`. No document bytes are read as a successful document. This is a caller fault.

## 7. Acceptance conditions

A later implementation is acceptable only when every row in §§2–6 holds, and only when these also hold:

1. The fingerprint of a successful decode is the SHA-256 in the table, not the SHA-256 of the input bytes when the input used a different spelling.
2. A rejected input produces the classes, paths, and lexemes in §5, and produces no payload.
3. No wire `kind`, `category`, or `role` is required, because those lists remain unresolved.
4. The witness documents are not treated as PROJECT-01 results. Running them does not exercise the mathematical core.
5. The component does not sort the two rows of W2, does not reject the offset document, and does not start a process.

## 8. What this file does not fix

It does not fix exit codes, manifest checks, row order by primary key, or any value in the PROJECT-01 expected results. Those files stay as accepted.
