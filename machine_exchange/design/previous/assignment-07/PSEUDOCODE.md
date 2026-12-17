# Exact exchange pseudocode

**Status: proposed for ChatGPT's independent flowchart. Awaiting the Author's design approval.** This is not Python. A later implementation adds no branch that is not written here.

Each operation cites a governing passage or is marked **Engineering decision**. The requirements are [`REQUIREMENTS.md`](REQUIREMENTS.md). The fixed values are [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md).

Names of operations are an **Engineering decision**. The exchange rules are the cited passages.

Where §G.4.1 names `kind`, `category`, or `role` and does not list the strings, the operation stops. It does not invent the string.

## 1. Values this component stores

**Engineering decision.** A decoded document is an immutable record:

- `format`, `format_version`, `schema`, `schema_version`: strings;
- `payload`: a tagged object value;
- `provenance`: either absent or a provenance record.

A provenance record has `producer` (`component`, `interface_version`, `artifact_version`) and `inputs`, a list of (`name`, `sha256`) in the order read.

A value is one of: integer, Boolean, string, list of values, object (a type name plus a map of field name to value), or absent. JSON `null` is never stored (§G.1.6). A fraction is stored as an exact rational in lowest terms, with a positive denominator, together with the fact that its wire form is a string (E-D.2).

A rejection is a list of fault records. A fault has:

- `class`, one of the class names in §4 (an **Engineering decision** for the behavior groups the README already separates; not a wire `kind`);
- `path`, a slash path;
- `line` and `column`, present when a token was located. Both are 1-based. The column is the first code point of the token. For a string token that is the opening quotation mark;
- `text`, the string contents, or the whole token when the token is not a string, or empty when the fault is an absence;
- `message`, explanatory text. Message wording is not an acceptance contract.

The wire fields `category`, `kind`, and problem `role` are not filled (§9).

## 2. Registry

**Engineering decision**, carrying E-D.1 and §G.1.2. A registry is a list of schemas. A schema has `schema_id`, `schema_version`, `root` (an object-type name), and a map of object-type name to a field list. A field has a name, a presence (`required` or `optional`), and a type. A type is INT, NAT, POS, RAT, TIME, WIDTH, HEIGHT, OFFSET, BOOL, ID, SHA, RUN, VER, TEXT, ENUM of a non-empty list of distinct strings, LIST of a type, or OBJECT of an object-type name.

```
registry well formed? (registry):
    # Engineering decision. A caller fault is not a document rejection.
    for each schema:
        schema_id matches ID
        schema_version matches VER
        root names an object type of this schema
        no two schemas share (schema_id, schema_version)
        for each object type:
            field names are unique
            no field is named "type"          # F-3
            every OBJECT type name exists in this schema
            every ENUM list is non-empty and has distinct strings
    if any of these fail: return a single fault of class registry
```

## 3. Canonical spelling

```
spell integer (n):
    # E-D.2. Engineering decision for the digit spelling.
    if n = 0: return "0"
    if n < 0: return "-" followed by the decimal digits of -n, no leading zeros
    return the decimal digits of n, no leading zeros

greatest common divisor (a, b):
    # E-D.2, the meaning of lowest terms. a and b are non-negative integers.
    while b ≠ 0:
        replace (a, b) with (b, a remainder b)
    return a

spell fraction (numerator, denominator):
    # E-D.2. denominator > 0, and the pair is already in lowest terms.
    if numerator = 0: return "0"
    if denominator = 1: return spell integer(numerator)
    return spell integer(numerator) + "/" + spell integer(denominator)

parse fraction (text):
    # E-D.2 and E-D.3.
    if text is "0": return the rational 0
    if text matches "-" then "0", with nothing else: class noncanonical-fraction
    if text matches an integer spelling, including a leading "-":
        return that integer as a rational with denominator 1
    if text has the shape integer-spelling "/" unsigned-integer-spelling:
        if the denominator spelling is "0": class zero-denominator
        if the numerator spelling is "-0": class malformed-fraction
        reduce by the greatest common divisor
        if the original denominator is 1, or the original numerator is 0,
           or the greatest common divisor is not 1:
            class noncanonical-fraction
        return the reduced rational
    class malformed-fraction
```

Integer spelling here means `0` or a non-zero digit followed by digits, with an optional leading `-` on a non-zero value. A leading `+`, a space, a second slash, or an empty side is malformed.

## 4. Rejection classes

These names group the governing rejections. They are not the 14 wire kinds.

| Class | Governing source | When |
|---|---|---|
| `invalid-utf8` | E-D.6, UTF-8 | the byte string is not UTF-8 |
| `invalid-json` | E-D, one JSON document | empty input, a BOM, a broken token, a leading zero, a plus sign, trailing non-whitespace, or a top-level value that is not an object |
| `json-float` | E-D.3 | a number token with a point or an exponent, including `1.0` and `1e2` |
| `nan` | E-D.3 | the token `NaN` |
| `infinity` | E-D.3 | the token `Infinity` or `-Infinity` |
| `duplicate-key` | E-D.3 | the second occurrence of an object key |
| `json-null` | §G.1.6 | the token `null` |
| `malformed-fraction` | E-D.3 | a fraction string that is not a spelling in §3 |
| `zero-denominator` | E-D.3 | a fraction string whose denominator is 0 |
| `noncanonical-fraction` | E-D.3, the example `"6/4"` | a fraction that denotes a rational but is not the canonical spelling |
| `bool-for-integer` | E-D.3 | `true` or `false` where INT, NAT, or POS is required |
| `unknown-field` | E-D.3 | a key that the envelope or the registry does not declare |
| `missing-field` | §G.1.1 | a required field is absent |
| `wrong-type` | E-D.3; §G.1.2 | a JSON kind other than the kind the type requires, including an integer where BOOL is required and a `type` string that is not the object-type name |
| `type-constraint` | §G.1.2 | the JSON kind is right and the single-value constraint fails |
| `unknown-schema` | E-D.1 | (`schema`, `schema_version`) is not in the registry |
| `format-mismatch` | §G.4.1, with the literals of the requirements | `format` or `format_version` is not the stated literal |
| `registry` | Engineering decision | the caller registry is ill-formed |

## 5. Reading bytes

```
decode document (bytes, registry):
    # E-D; §G.4.1; §G.1.6.
    if the registry is not well formed: return that registry fault
    if bytes are not UTF-8: return invalid-utf8
    text ← the Unicode string
    if text starts with U+FEFF: return invalid-json at line 1, column 1
    value, position ← parse one value (text)
    if parse failed: return that one fault          # first syntax fault stops
    if non-whitespace remains: return invalid-json at the first extra character
    return check envelope (value, registry)
```

```
parse one value (text):
    # Engineering decision for the scan. The rejections are E-D.3 and §G.1.6.
    skip JSON whitespace (space, tab, line feed, carriage return)
    if at the end: invalid-json
    if the token is "null": json-null at this token
    if the token is "NaN": nan
    if the token is "Infinity" or "-Infinity": infinity
    if the token is "true" or "false": return that Boolean
    if the token is a string: return the unescaped string
        # JSON string rules. A raw control character inside a string is invalid-json.
    if the token is a number:
        if it is exactly an optional "-" and then "0" or a non-zero digit run:
            if the token is "-0": return the integer 0
            return that integer
        if it is otherwise a JSON number: json-float
        invalid-json
    if the token is "[":
        read values separated by commas, allow whitespace, require "]"
        a trailing comma is invalid-json
        return the list in this order
    if the token is "{":
        read pairs, in input order
        if a key string repeats an earlier key of this object:
            duplicate-key at the second key, and stop
        return the object pairs
    invalid-json
```

A syntax fault does not continue. `json-float`, `nan`, `infinity`, `json-null`, and `duplicate-key` are syntax faults of this codec even where ordinary JSON would accept a float.

Line and column are counted on `text`. A line break is U+000A. A U+000D that is immediately followed by U+000A is one break. Column is the code-point index on the line, starting at 1.

## 6. Envelope and payload

```
check envelope (pairs, registry):
    # §G.4.1. Collect every schema fault; do not return a partial document.
    if the top-level value is not an object: wrong-type at path "/"
    declared ← format, format_version, schema, schema_version, payload, provenance
    for each key in input order:
        if the key is not in declared: unknown-field at "/<key>"
    for each of format, format_version, schema, schema_version, payload:
        if absent: missing-field at "/" for that name
    check format and format_version as strings equal to
        "machine_exchange" and "1.0.0"
        otherwise format-mismatch
    check schema as ID and schema_version as VER
        otherwise type-constraint or wrong-type
    if (schema, schema_version) is not in the registry: unknown-schema
    if provenance is present: check provenance
    if provenance is null: this was already json-null during the parse
    if a schema was selected and payload is present:
        check object (payload, root type of that schema, path "/payload")
    if any fault was recorded: return the faults in the order found
    return the document record
```

Path segments escape `~` as `~0` and `/` as `~1`. Array indexes are decimal segments. The path of a field `n` of the payload is `/payload/n`.

```
check provenance (value):
    # E-D.5; §G.4.1. No type tag on these envelope objects.
    the value is an object whose keys are exactly producer and inputs
    producer is an object whose keys are exactly
        component (ID), interface_version (VER), artifact_version (VER)
    inputs is an array
    each element is an object whose keys are exactly name (TEXT) and sha256 (SHA)
    array order is kept
```

```
check object (value, type name, path):
    # E-D.4; F-3; §G.1.2.
    if value is not an object: wrong-type at path
    if "type" is absent: missing-field for "type"
    if "type" is present and is not the string type name: wrong-type
    field list ← the registry's fields for type name
    for each key other than "type", in input order:
        if key is not a field name: unknown-field
    for each required field:
        if absent: missing-field
    for each present field other than "type":
        check type (value, field type, path + "/" + field name)
```

```
check type (value, type, path):
    # §G.1.2 and E-D.3.
    if type is INT, NAT, or POS:
        if value is a Boolean: bool-for-integer
        if value is not an integer: wrong-type
        if type is NAT and value < 0: type-constraint
        if type is POS and value < 1: type-constraint
    if type is RAT or TIME:
        if value is not a string: wrong-type
        otherwise parse fraction; a fraction fault keeps this path
        TIME does not call a lattice conversion          # §G.1.3 is PROJECT-02
    if type is WIDTH or HEIGHT or OFFSET:
        the same fraction check
        WIDTH rejects a value ≤ 0 as type-constraint
        HEIGHT rejects a value outside [0, 1] as type-constraint
        OFFSET rejects a value < 0 as type-constraint
        OFFSET does not read a sibling width             # S-AR-8 is the sorter
    if type is BOOL:
        if value is not a Boolean: wrong-type
    if type is TEXT:
        if value is not a string: wrong-type
    if type is ID, SHA, RUN, or VER:
        if value is not a string: wrong-type
        if the string fails the §G.1.2 pattern: type-constraint
        VER parts have no leading zeros. "1.0.0" passes. "01.0.0" fails
    if type is ENUM:
        if value is not a string in the closed list: type-constraint
        a non-string is wrong-type
    if type is LIST:
        if value is not a list: wrong-type
        check each item at path + "/" + its index, in order
    if type is OBJECT:
        check object at this path
```

A fraction fault is `malformed-fraction`, `zero-denominator`, or `noncanonical-fraction`, not `type-constraint`. A bound is checked only after the spelling is canonical. `"2/4"` on a WIDTH field is `noncanonical-fraction`. `"0"` on a WIDTH field is `type-constraint`.

Schema faults are collected in a preorder walk: the object's keys in input order, and inside a key the nested faults, then the next key. Required-field absences are recorded when that field is visited in registry order after the unknown keys of the object. The expected-results rows name the cases that have a single fault, so the collection order is visible there only when a case has two faults.

## 7. Canonical bytes

```
canonical bytes (document):
    # E-D.6.
    return UTF-8 of canonical value (the envelope object), with no added newline

canonical value (value):
    if value is an integer: spell integer
    if value is a Boolean: "true" or "false"
    if value is a string: a JSON string in the one escape spelling below
    if value is a rational: a JSON string of spell fraction
    if value is a list: "[" + items separated by "," + "]"
        # order kept. No spaces. §G.1.2 LIST. Not S.V3.
    if value is an object:
        keys in Unicode code-point order
        each key as a canonical string, ":", then the canonical value
        "{" and "}" with no spaces
        a payload object includes the key "type"
```

String spelling: quotation marks around the contents; `"` and `\` escaped; each character U+0000 through U+001F written as `\u` and four lowercase hexadecimal digits; every other character written as UTF-8. Solidus is not escaped.

```
fingerprint (document):
    # E-D.6; §G.1.2 SHA.
    return the lowercase hexadecimal SHA-256 of canonical bytes (document)
```

```
encode document (document, registry):
    # Used when the caller already holds a decoded value.
    build the same checks as check envelope on that value
    if they fail: return the faults and write no bytes
    return canonical bytes
```

**Round trip (E-D.6).** For every byte string that decodes to a document, `canonical bytes` of that document is the fingerprint input, and decoding those canonical bytes yields the same document and the same bytes. Whitespace and object-key order in the input are not preserved. Array order is preserved. A rejected byte string has no fingerprint.

```
fingerprint of bytes (bytes):
    # E-D.5, for a caller who supplies input-file bytes.
    # This does not interpret the bytes as a document.
    return the lowercase hexadecimal SHA-256 of those exact bytes
```

## 8. What is returned

```
if decode document succeeds:
    return the document
    do not return faults
if it fails:
    return the fault list
    do not return a payload, a canonical byte string, or a fingerprint
```

This function does not create a process and does not return an exit code (E-C is the later program).

## 9. Stop: wire kind, category, and role

```
fill wire error (fault):
    # §G.4.1, X.T.Error.
    # The columns are category, kind, message, location, line, column.
    # The README says kind has 14 kinds and does not list them.
    # It does not list category.
    STOP. Do not choose category. Do not choose kind.
    The determined location is fault.path.
    Line and column are copied when the fault has them.
    message is not an acceptance contract.

fill problem row (fault):
    # §G.4.1, X.T.Problem.
    # The columns are role, kind, line, column, path, text, message.
    # role and kind are not listed.
    STOP before role and before kind.
    path, text, line, and column are the determined fields.
```

**Engineering decision, inspection rendering, for the determined columns only.** When a later passage supplies `role` and `kind`, the CSV is UTF-8, no BOM, one header line `role,kind,line,column,path,text,message`, then one data line per fault in fault order, line breaks U+000A. A field that contains a comma, a quotation mark, CR, or LF is wrapped in quotation marks, and each inner quotation mark is doubled. JSON remains the authoritative rejection (§G.1.1). This rendering is not emitted with blank guesses in `role` and `kind`.

## 10. Not this component

The following are not operations here. A later design cites them on its own.

- Manifest check, fresh directory, stale-output guard, timeout, process exit (E-B, E-E, E-C; §G.4.2).
- Sorting rows by primary key, tagging, routing, rule check, section store (§G.4.4, S.V3).
- Comparing an OFFSET with a sibling width (S-AR-8).
- Lattice index conversion (§G.1.3).
- Any mathematical "does not exist" result (§F.2.3; AR-5).
- The PROJECT-01 command bundles (§G.5.1).
