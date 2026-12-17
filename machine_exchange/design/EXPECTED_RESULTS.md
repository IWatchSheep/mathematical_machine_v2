# Exact exchange expected results

**Status: revised for Assignment 07B. Awaiting the Author's design approval.** These values are a second construction from [`REQUIREMENTS.md`](REQUIREMENTS.md) and [`PSEUDOCODE.md`](PSEUDOCODE.md). They are not copied from an implementation. There is no implementation of this component. A later program that disagrees with a row here is wrong. The row is not rewritten to match the program. The Assignment 07 text is kept in [`previous/assignment-07/`](previous/assignment-07/). The Assignment 07A text is kept in [`previous/assignment-07a/`](previous/assignment-07a/).

The witness registry below is a review fixture. It is not a project command schema and it is not §G.5.1.

The six documents in §2 are unchanged from the review that reproduced them. Wire kind, category, role, and the fixed messages are results of Assignment 07A. They are an engineering vocabulary. They are not a claim that the README listed those spellings.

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
| `5/-4` | `noncanonical-fraction`, value −5/4, spelling `-5/4` |
| `3 / 2` | `malformed-fraction` |
| `+3/2` | `noncanonical-fraction`, value 3/2, spelling `3/2` |
| `01` | `noncanonical-fraction`, value 1, spelling `1` |
| `3/02` | `noncanonical-fraction`, value 3/2, spelling `3/2` |
| `-0/3` | `noncanonical-fraction`, value 0, spelling `0` |
| `1/00` | `zero-denominator` |
| a digit run of 100 digits | continues to the spelling check |
| a digit run of 101 digits | `resource-limit`, before conversion |
| `1/` and exactly 100 zeros | `zero-denominator` |
| `1/` and 101 zeros | `resource-limit`, not `zero-denominator` |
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
| `json-float` | `/payload/n` | 1 | 70 | `1.0` |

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

A UTF-8 BOM before W1 is `invalid-json` at line 1, column 1. Bytes that are not UTF-8 are `invalid-utf8`. A second JSON value after W1, other than whitespace, is `invalid-json`. An empty byte string is `invalid-json`. A top-level JSON array is `invalid-json` at the empty location. Envelope checking does not add `wrong-type` for that array.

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
| `json-null` | `/payload/flag` | 1 | 73 | `null` |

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
| `missing-field` | `/payload/q` | `q` |

The location includes the absent name. The opening `{` of the payload object is column 65 of that line, and that is the recorded column.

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
| 2 | `missing-field` | `/payload/q` | field `q` is absent |

Unknown keys are recorded in input order. Required absences are recorded afterwards, in registry order.

## 6. Caller registry

A registry that declares a field named `type`, or two fields with the same name, or a root type that is not defined, is class `registry`. The same class covers an invalid presence, two schemas with the same id and version, an ENUM that is empty or repeats a string, and a LIST or OBJECT descriptor whose named object type is not defined. A cycle of OBJECT names is well formed when every name in the cycle is defined. No document bytes are read as a successful document. This is a caller fault. It produces no error document and no problems CSV.

## 7. Acceptance conditions

A later implementation is acceptable only when every row in §§2–6 holds, and only when these also hold:

1. The fingerprint of a successful decode is the SHA-256 in the table, not the SHA-256 of the input bytes when the input used a different spelling.
2. A rejected input produces the classes, paths, and lexemes in §5, and produces no payload.
3. Each document rejection also produces the wire kind, category, role, and fixed message in §9, and produces no fingerprint of the rejected input. A caller-registry fault produces none of those wire fields.
4. The witness documents are not treated as PROJECT-01 results. Running them does not exercise the mathematical core.
5. The component does not sort the two rows of W2, does not reject the offset document, and does not start a process.
6. The boundary rows in §10 hold, and the six documents in §2 stay byte-for-byte as written.

## 8. What this file does not fix

It does not fix exit codes, manifest checks, row order by primary key, or any value in the PROJECT-01 expected results. Those files stay as accepted.

## 9. Wire records

Every document rejection in §5 uses the mapping below. The sentences are the acceptance text. They are an engineering vocabulary. The README does not list these 14 spellings, and a historical interface list is not adopted here.

| Internal class | Wire kind | Category | Role | Message |
|---|---|---|---|---|
| `invalid-utf8` | `invalid-utf8` | `InputError` | `document` | The input is not UTF-8. |
| `invalid-json` | `invalid-json` | `InputError` | `document` | The input is not one JSON object. |
| `unpaired-surrogate` | `invalid-json` | `InputError` | `key` or `value` | A string escape is not one Unicode scalar. |
| `resource-limit` | `invalid-json` | `InputError` | `document`, `key`, or `value` | `The input exceeds 1048576 bytes.` or `The canonical document exceeds 1048576 bytes.` or `The input exceeds depth 32.` or `The input exceeds 100 digits.` or `The rejection report omits N faults.` |
| `json-float` | `json-float` | `UnsupportedInput` | `value` | A JSON float is not an exact integer. |
| `nan` | `nonfinite-number` | `UnsupportedInput` | `value` | A non-finite number is not an exact value. |
| `infinity` | `nonfinite-number` | `UnsupportedInput` | `value` | A non-finite number is not an exact value. |
| `duplicate-key` | `duplicate-key` | `InputError` | `key` | An object key is repeated. |
| `json-null` | `json-null` | `InputError` | `value` | JSON null is not a value. |
| `malformed-fraction` | `malformed-fraction` | `InputError` | `value` | The fraction spelling is not a decimal candidate. |
| `zero-denominator` | `zero-denominator` | `InputError` | `value` | The fraction has a zero denominator. |
| `noncanonical-fraction` | `noncanonical-fraction` | `InputError` | `value` | The fraction spelling is not canonical. |
| `bool-for-integer` | `bool-for-integer` | `InputError` | `value` | A Boolean is not an integer. |
| `unknown-field` | `schema` | `InputError` | `key` | The field is not declared. |
| `missing-field` | `schema` | `InputError` | `missing` | The required field is absent. |
| `type-constraint` | `schema` | `InputError` | `value` | The value is outside the type constraint. |
| `wrong-type` | `wrong-type` | `InputError` | `value` | The JSON kind is not the kind required by the field. |
| `unknown-schema` | `unknown-schema` | `InputError` | `document` | The schema is not in the registry. |
| `format-mismatch` | `format-mismatch` | `InputError` | `document` | The format or format version is not the exchange format. |

`unknown-schema` is located at `/schema`, on the schema string. `format` equal to `other` is located at `/format`, on that string. A missing field has an empty lexeme. A top-level array, a BOM, an empty input, and a second JSON value stay `invalid-json` with role `document`. Their category is `InputError`. There is no second fault and no `wrong-type`.

`NaN` and `Infinity` share kind `nonfinite-number` and category `UnsupportedInput`. The lexeme stays `NaN` or `Infinity`. A JSON float uses category `UnsupportedInput` because a float is unsupported. Every other document kind in the table uses `InputError`. Kind `schema` with category `InputError` is the AR-5 pair.

### One float, as an error document

The float input in §5 produces one fault. The canonical error document is one line of UTF-8 with no trailing newline. Its schema id is `machine-exchange.error`. Line and column are present because a token locates the fault. Keys are sorted. The list contains that one error, in fault order.

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"errors":[{"category":"UnsupportedInput","column":70,"kind":"json-float","line":1,"location":"/payload/n","message":"A JSON float is not an exact integer.","type":"Error"}],"type":"ErrorReport"},"schema":"machine-exchange.error","schema_version":"1.0.0"}
```

| Bytes | SHA-256 |
|---|---|
| 319 | `dbad5043dfbeab149f91dbc71b9a57cf6fe3ca03335c30a547296b06cba64229` |

The problems CSV for that same fault is UTF-8, no BOM, and ends with one U+000A. The JSON document remains authoritative.

```
role,kind,line,column,path,text,message
value,json-float,1,70,/payload/n,1.0,A JSON float is not an exact integer.
```

| Bytes | SHA-256 |
|---|---|
| 115 | `af3d431b197917655c67c5cecbd7ec6ab2bc354493daa916865679183692f553` |

### Three faults, in recorded order

This input is 155 bytes, one line:

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"extra":1,"n":true,"type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Order | Class | Path | Line | Column | Lexeme |
|---|---|---|---|---|---|
| 1 | `unknown-field` | `/payload/extra` | 1 | 66 | `extra` |
| 2 | `bool-for-integer` | `/payload/n` | 1 | 80 | `true` |
| 3 | `missing-field` | `/payload/q` | 1 | 65 | empty |

Column 66 is the opening quotation mark of `extra`. Column 80 is the first character of `true`. Column 65 is the `{` of the payload object. Unknown keys come first, in input order. The Boolean is recorded when `n` is visited and is not treated as an integer. The absent `q` is recorded after the keys, in registry order. No payload of this input is returned.

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"errors":[{"category":"InputError","column":66,"kind":"schema","line":1,"location":"/payload/extra","message":"The field is not declared.","type":"Error"},{"category":"InputError","column":80,"kind":"bool-for-integer","line":1,"location":"/payload/n","message":"A Boolean is not an integer.","type":"Error"},{"category":"InputError","column":65,"kind":"schema","line":1,"location":"/payload/q","message":"The required field is absent.","type":"Error"}],"type":"ErrorReport"},"schema":"machine-exchange.error","schema_version":"1.0.0"}
```

| Bytes | SHA-256 |
|---|---|
| 599 | `a5be54fd2385e5759d13bc0be6845ebf26a3ae81ff453d6969c2b57f16c27c11` |

```
role,kind,line,column,path,text,message
key,schema,1,66,/payload/extra,extra,The field is not declared.
value,bool-for-integer,1,80,/payload/n,true,A Boolean is not an integer.
missing,schema,1,65,/payload/q,,The required field is absent.
```

| Bytes | SHA-256 |
|---|---|
| 239 | `5f7a8037e9bad0bd7a07506b959cc444f629d93df137a5410969f9882f69a768` |

The third data row has an empty text cell. That is two commas between the path and the message.

### A limit, with coordinates omitted

An input longer than 1,048,576 bytes produces one `resource-limit` fault. The role is `document`. The location is the empty string. Line and column are omitted from the JSON object. They are not JSON null. No shorter document is returned.

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"errors":[{"category":"InputError","kind":"invalid-json","location":"","message":"The input exceeds 1048576 bytes.","type":"Error"}],"type":"ErrorReport"},"schema":"machine-exchange.error","schema_version":"1.0.0"}
```

| Bytes | SHA-256 |
|---|---|
| 279 | `129d0965a190a325924272172cd484ad91d2568995be8e0c9ca5445d5d638a88` |

```
role,kind,line,column,path,text,message
document,invalid-json,,,,,The input exceeds 1048576 bytes.
```

| Bytes | SHA-256 |
|---|---|
| 99 | `b3c5c9829d79d4f359c2c62cd2a1ab449ea265eb6d6f8ddcb309badf1b5825f2` |

A value at depth 33 produces one fault, message `The input exceeds depth 32.`, and parsing stops before that value's children. A JSON integer token of 101 digit characters produces one fault, message `The input exceeds 100 digits.`, at that token. A leading `-` does not count toward the 100. Neither case rounds, truncates, or returns a payload. The counted boundaries are in §10.

### Spreadsheet prefix

The fraction string `-0` in the same position as `"6/4"` in §5 is `noncanonical-fraction` at column 76. Its lexeme is `-0`. The CSV text cell gains one leading apostrophe because the cell starts with `-`.

```
role,kind,line,column,path,text,message
value,noncanonical-fraction,1,76,/payload/q,'-0,The fraction spelling is not canonical.
```

| Bytes | SHA-256 |
|---|---|
| 128 | `1767d70d13150019c124f90006fd6800efcee959613f6e44bd24912a751b2886` |

### Unicode spellings

These are spellings of values. They are not additions to the six documents in §2.

| Value | Canonical bytes | SHA-256 |
|---|---|---|
| string U+0061, U+000A, U+0062 | `"a\u000ab"` is 10 bytes | `b1a5ad2996a5f67a85d8398185b98b8819c580bfb3ce2e2f2c887cd3ccd6d93e` |
| string U+1F600 | `"😀"` is 6 bytes | `7a0c50b92434b015545fe93ab723db2d4b2cdd14a441405624a9ce8be29f1d5a` |
| object keys `a`, `b`, `é` | `{"a":"z","b":"y","é":"x"}` is 26 bytes | `7076ff108fe8f63b73e34424eae120c669557cc61d60176a8360fe20ca9fafd6` |

The newline is `\u000a`, four lowercase hexadecimal digits. It is not the two-character escape `\n`. The face is the raw UTF-8 character. A source escape `\uD83D\uDE00` decodes to that same scalar and canonicalizes to those 6 bytes. Key order is Unicode code point: `a`, then `b`, then `é`.

The text `{"a":1,"\u0061":2}` is one `duplicate-key` fault. The keys match after unescape. The location is `/a`. The column is 8, the opening quotation mark of the second key. The lexeme is `a`. Parsing stops.

The label string `\ud800` in an otherwise sample-shaped document is one `unpaired-surrogate` fault at `/payload/label`, column 74, lexeme `\ud800`. The wire kind is `invalid-json` and the role is `value`. Parsing stops. The lexeme is the source escape, so the record stays UTF-8.

### Typed encoding

Encoding the typed values of W1, with `q` held as the rational 3/2, returns the 152 bytes and the fingerprint in §2. Decoding those bytes and encoding again returns the same bytes. The integer token `-0` in the W0 position decodes to the integer 0 and encodes as W0.

A forged sample whose `n` is the Boolean true produces `bool-for-integer` and zero document bytes. An unreduced rational produces `noncanonical-fraction` and zero document bytes. Hashing the caller's raw bytes does not accept those records. A rejected decode leaves the input bytes unchanged.

## 10. Resource boundaries

These rows are engineering bounds. They are not README quotations. The six documents in §2 stay as written. The largest of those six is 366 bytes, and no scalar in them is deeper than depth 5. Depth counts every value. The root value is depth 1. An object key does not add a level.

### Canonical length

The witness-bundle document whose `note` is K newlines has this canonical spelling. `P` is `{"format":"machine_exchange","format_version":"1.0.0","payload":{"note":"` and `S` is `","rows":[],"type":"Bundle"},"schema":"witness-bundle.io","schema_version":"1.0.0"}`. The bytes of `P` and `S` together are 156. The canonical note is the six characters `\u000a` repeated K times. The input note, when the rest of the document is already canonical, is the two characters `\n` repeated K times.

| K | Input bytes | Canonical bytes | Result |
|---|---|---|---|
| 174736 | 349,628 | 1,048,572 | accepted |

The accepted canonical bytes are SHA-256 `2763d8449e668392be188d046a359fd2ec5abb48823e09fe3cf34e489175a309`. Decoding the input spelling of those 174,736 escapes produces that same canonical document.

| K | Input bytes | Canonical bytes that are not returned | Result |
|---|---|---|---|
| 174737 | 349,630 | 1,048,578 | one `resource-limit` |

The input is under 1,048,576 bytes. The canonical spelling is over that bound, so the document is not accepted. The fault's message is `The canonical document exceeds 1048576 bytes.` The role is `document`, the location is empty, and line and column are omitted. There is no payload and no fingerprint.

The same rejection applies to a typed `note` of 174,737 U+000A scalars. Encode writes zero document bytes.

An independent illustration with a 136-byte wrapper and 180,000 copies of the escape `\n` is 360,136 input bytes and 1,080,136 canonical bytes. It is the same rejection. The pinned boundary above is the witness-bundle construction.

### Digits

One hundred `1` digits are inside the bound. Both of these documents are accepted.

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"n":1111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111,"q":"0","type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Bytes | SHA-256 |
|---|---|
| 249 | `fbdf38218d1e4684977116b88a1caa86114df79fb928719546ea0aed21629261` |

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"n":0,"q":"1111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111111","type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}
```

| Bytes | SHA-256 |
|---|---|
| 249 | `5991874f51a46edf4a9d2b5ec2bad82d27c575a5e044d288052ebcce7b99921c` |

One hundred one `1` digits are `resource-limit`, message `The input exceeds 100 digits.`, wire kind `invalid-json`, category `InputError`, role `value`. In the sample shape of §5, the JSON integer token starts at column 70. The fraction string's opening quotation mark is column 76. No integer conversion runs. A run of 5,000 `1` digits is the same fault. A denominator of exactly 100 zeros is `zero-denominator`. A denominator of 101 zeros is this digit fault instead.

A typed integer whose absolute value has 101 decimal digits, including `10^100`, produces `resource-limit` and zero document bytes. The decimal spelling is not built. A typed rational is judged the same way on its numerator and on its denominator, before reduction.

### Depth

`witness-nest.io` version `1.0.0` is a review fixture for this section. Its root type is `Nest`. The only registry field is `child`, optional, OBJECT `Nest`. The codec still supplies `type`.

This document is two Nest objects. The envelope object is depth 1. The payload object is depth 2. The child object is depth 3. The child's `type` string is depth 4. The payload's `type` string is depth 3.

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"child":{"type":"Nest"},"type":"Nest"},"schema":"witness-nest.io","schema_version":"1.0.0"}
```

| Bytes | SHA-256 |
|---|---|
| 156 | `0171cb60efbc82680e4edf4d29b247e2b3af5a1f640c502052ca3fac559ce7f9` |

The accepted boundary is 30 Nest objects: the payload and 29 `child` steps. The deepest object is depth 31. Its `type` string is depth 32. The canonical document is 828 bytes, SHA-256 `140407436e9aed6f3f77f3a2e5390b85ada9828bf8e3cd6855269c975991d975`.

One more `child` makes 31 Nest objects. The deepest object is depth 32, and its `type` string is depth 33. That string is one `resource-limit` fault, message `The input exceeds depth 32.`, at `/payload` followed by `/child` thirty times and then `/type`. Parsing stops. The string is not stored, and no later schema fault is added. Encode of that typed value writes zero bytes.

An empty array at depth 32 passes the depth check. The first array inside a root object is depth 2, so the 31st nested array is depth 32. A 32nd nested array is depth 33 and is rejected before its contents are read. The sketch `{"a":[0]}` is not a witness document: the object is depth 1, the array is depth 2, and the scalar is depth 3.

### Rejection report

A fault list that fits is reported in full. This single fault fits. The canonical report is 298 bytes, SHA-256 `ffc1674e9eb60fec4448578750291974323213df54bcd1779f843fd22fd5c17c`.

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"errors":[{"category":"InputError","column":10,"kind":"schema","line":1,"location":"/payload/f","message":"The field is not declared.","type":"Error"}],"type":"ErrorReport"},"schema":"machine-exchange.error","schema_version":"1.0.0"}
```

| Bytes | SHA-256 |
|---|---|
| 298 | `ffc1674e9eb60fec4448578750291974323213df54bcd1779f843fd22fd5c17c` |

The same fault repeated has a marginal cost of 141 canonical bytes. 7,435 copies are 1,048,492 bytes and fit. 7,436 copies are 1,048,633 bytes and do not. The report of those 7,436 faults is the first 7,434 faults and then one summary. The summary says `The rejection report omits 2 faults.` The canonical report is 1,048,477 bytes, SHA-256 `a375b2ca6f4e8ea27391a13faa258319d0adf36ca2068b353e0d1a909a9ffc06`. The CSV has those same 7,435 rows.

A fault whose own `Error` object cannot fit is omitted and counted. The report is then the summary alone, here for `N` equal to 1. It is 283 bytes, SHA-256 `2555cea28aa38f99bfbae46bc548a712f30d543e17c09d72613ad008aadc3024`.

```
{"format":"machine_exchange","format_version":"1.0.0","payload":{"errors":[{"category":"InputError","kind":"invalid-json","location":"","message":"The rejection report omits 1 faults.","type":"Error"}],"type":"ErrorReport"},"schema":"machine-exchange.error","schema_version":"1.0.0"}
```

| Bytes | SHA-256 |
|---|---|
| 283 | `2555cea28aa38f99bfbae46bc548a712f30d543e17c09d72613ad008aadc3024` |

```
role,kind,line,column,path,text,message
document,invalid-json,,,,,The rejection report omits 1 faults.
```

| Bytes | SHA-256 |
|---|---|
| 103 | `701385c6f6a2bf3ef9bbac79432d37ce3fe9787a71bad7ecd480f9c6a98ce588` |

The packager does not decode that report and does not build a further report about it.
