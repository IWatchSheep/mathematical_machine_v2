# Exact exchange pseudocode

**Status: revised for Assignment 07B. Awaiting the Author's design approval.** This is not Python. A later implementation adds no branch that is not written here.

Each operation cites a governing passage or is marked **Engineering decision**. The requirements are [`REQUIREMENTS.md`](REQUIREMENTS.md). The fixed values are [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md). The Assignment 07 pseudocode is kept in [`previous/assignment-07/`](previous/assignment-07/). The Assignment 07A pseudocode is kept in [`previous/assignment-07a/`](previous/assignment-07a/).

Names of operations are an **Engineering decision**.

## 1. Records

**Engineering decision.** A decoded document is immutable, including every nested list and object:

- envelope strings `format`, `format_version`, `schema`, `schema_version`;
- `payload`, a tagged object;
- `provenance`, absent or present.

A value is an integer, a Boolean, a string of Unicode scalars, a rational in lowest terms with a positive denominator, a list, or a tagged object. JSON `null` is never stored (§G.1.6). A Boolean is not an integer. Every test that accepts an integer rejects a Boolean first (E-D.3).

A fault has an internal class, a JSON Pointer `location`, an optional `line` and `column`, a `text` lexeme, and a `message`. Line and column are 1-based. The column is the first code point of the token. For a string token that is the opening quotation mark, and `text` is the decoded contents, except an unpaired surrogate, whose `text` is the source escape. The root location is the empty string. The pointer `/` means a root key that is empty.

A caller-registry fault is not a document fault. It has class `registry` and no wire kind.

## 2. Registry snapshot

```
take registry (registry):
    # Engineering decision for E-D.1. Copy first, then check the copy.
    snapshot ← a deep immutable copy
    if the copy is not well formed: return one registry fault and do not read document bytes
    return snapshot

registry well formed? (snapshot):
    for each schema:
        schema id matches ID and version matches VER
        no other schema has the same pair
        object-type names are unique
        root names one of those types
        for each object type:
            field names are unique and none is "type"          # F-3
            each presence is "required" or "optional"
            each type descriptor is well formed
    a type descriptor is well formed when:
        it is a scalar from the §G.1.2 set, or
        it is ENUM of a non-empty list of distinct strings, or
        it is LIST of a well-formed descriptor, or
        it is OBJECT of a name that exists in this schema
    a cycle of OBJECT names is well formed
    any failure returns registry
```

## 3. Fraction grammar

```
parse fraction (text):
    # E-D.2 and E-D.3. Engineering decision for the candidate grammar.
    if text does not match ^[+-]?[0-9]+(/[+-]?[0-9]+)?$ :
        return malformed-fraction
    if either digit run has more than 100 digit characters:
        return resource-limit
        # Signs do not count. Do not convert. Do not test the denominator.
        # 101 digits, and 1/ followed by 101 zeros, stop here.
    if text has a denominator and that side's integer value is 0:
        return zero-denominator
        # 1/0, 1/00, and a denominator of exactly 100 zeros stop here.
        # Do not compare spelling.
    value ← the rational named by the candidate, denominator 1 when the slash is absent
    if text is not spell fraction(value):
        return noncanonical-fraction
    return value

spell fraction (value):
    # Already reduced, denominator > 0.
    if the numerator is 0: return "0"
    if the denominator is 1: return spell integer(numerator)
    return spell integer(numerator) + "/" + spell integer(denominator)

spell integer (n):
    if n = 0: return "0"
    if n < 0: return "-" and the decimal digits of -n, without leading zeros
    return the decimal digits of n, without leading zeros
```

## 4. Wire mapping

**Engineering decision.** Not a README quotation and not a historical spelling. Messages are fixed.

| Internal class | Wire kind | Category | Role | Message |
|---|---|---|---|---|
| `invalid-utf8` | `invalid-utf8` | `InputError` | `document` | The input is not UTF-8. |
| `invalid-json` | `invalid-json` | `InputError` | `document` | The input is not one JSON object. |
| `unpaired-surrogate` | `invalid-json` | `InputError` | `key` or `value` | A string escape is not one Unicode scalar. |
| `resource-limit` | `invalid-json` | `InputError` | `document`, `key`, or `value` | one of the sentences below |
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

The resource-limit messages are `The input exceeds 1048576 bytes.`, `The canonical document exceeds 1048576 bytes.`, `The input exceeds depth 32.`, and `The input exceeds 100 digits.` The summary message is `The rejection report omits N faults.` with `N` in decimal and no leading zeros. An unpaired surrogate in a key uses role `key`; in a value, role `value`. A digit or depth limit uses role `value` or `key` when the token has a path, and role `document` for either byte-size limit and for the summary. A missing field has an empty lexeme. Its column is the opening `{` of the parent object, and its location includes the absent name. `unknown-schema` is located at `/schema`, on the schema string token. `format-mismatch` is located at `/format` or `/format_version`, whichever key failed, in input order.

## 5. Decode

```
decode document (bytes, registry):
    # E-D; §G.4.1; §G.1.6. F1 then F2.
    snapshot ← take registry(registry)
    if snapshot is a registry fault: return that fault
    if the length of bytes is greater than 1048576:
        return one resource-limit fault at location "" with no line or column
    if bytes are not UTF-8: return invalid-utf8
    text ← Unicode scalars
    faults ← admission(text)
    if faults is not empty: return rejection package(faults)
    checked ← check envelope(the parsed object, snapshot)
    if checked is faults: return rejection package(faults)
    spelled ← canonical bytes(checked)
    if the length of spelled is greater than 1048576:
        return rejection package of one resource-limit
            message "The canonical document exceeds 1048576 bytes."
            location "" and no line or column
        # Do not return spelled.
    return checked
```

```
admission (text):
    # First fault stops. F1/A7: a non-object root is invalid-json and does not continue.
    if text starts with U+FEFF: invalid-json at line 1, column 1
    value ← parse one value at depth 1
    if parse failed: return that fault
    if non-whitespace remains: invalid-json at the first extra character
    if value is not an object: invalid-json at the first token
    return no fault
```

```
parse one value (text, depth):
    # depth is this value's depth. The root call uses depth 1.
    # A scalar at 32 is read. A value at 33 stops here, before its children.
    # An empty container at 32 has no children and passes this test.
    # A container at 32 is entered. Each member value is then tried at 33.
    if depth is greater than 32: resource-limit and stop
    skip space, tab, line feed, and carriage return
    if at the end: invalid-json
    if token is null: json-null and stop
    if token is NaN: nan and stop
    if token is Infinity or -Infinity: infinity and stop
    if token is true or false: return that Boolean
    if token is a string:
        decode escapes
        a paired surrogate becomes one scalar
        an unpaired surrogate: unpaired-surrogate and stop
        return the string
    if token is a number:
        if it has more than 100 digit characters: resource-limit and stop
        # A leading "-" does not count. Do not use a runtime digit cap.
        if it is "-" and then "0": return integer 0
        if it is "0" or a non-zero digit run, with an optional leading "-": return that integer
        if it is otherwise a JSON number: json-float and stop
        invalid-json and stop
    if token is "[":
        read values at depth + 1, in order; a trailing comma is invalid-json
        return the list
    if token is "{":
        read pairs at depth + 1
        compare keys by decoded text
        the second occurrence of a key: duplicate-key at that key and stop
        return the pairs in input order
    invalid-json and stop
```

A line break is U+000A. U+000D immediately before U+000A is one break.

## 6. Envelope and fields

```
check envelope (pairs, snapshot):
    # §G.4.1. Collect schema faults. Do not return a document if any exist.
    declared ← format, format_version, schema, schema_version, payload, provenance
    for each key in input order:
        if the key is not declared:
            record unknown-field at the pointer of that key
            do not inspect the value
        else if the key is format or format_version:
            a non-string is wrong-type
            a string other than "machine_exchange" or "1.0.0" is format-mismatch
        else if the key is schema or schema_version:
            check ID or VER; a wrong kind is wrong-type; a bad pattern is type-constraint
    for each of format, format_version, schema, schema_version, payload, in that order:
        if absent: record missing-field at the pointer of that field
    selected ← the registry entry when schema and schema_version are valid and present
    if they are present and valid and no entry matches: record unknown-schema
    if selected exists and payload is present:
        if payload is not an object: record wrong-type at "/payload" and do not descend
        else: check object(payload, selected root, "/payload", selected)
    if the provenance key is present:
        check provenance
    if any fault was recorded: return the faults in the order recorded
    return a frozen document
```

```
check object (value, type name, path, schema):
    if value is not an object: record wrong-type at path and do not descend
    for each key in input order:
        if the key is "type":
            if the value is not the string type name: record wrong-type and continue
        else if the key is not a field:
            record unknown-field and do not inspect the value
        else:
            check type(the value, the field's type, path + "/" + escaped key, schema)
            # a wrong kind records one fault and does not descend
    if "type" was absent: record missing-field at path + "/type"
    for each required field, in registry order:
        if absent: record missing-field at path + "/" + escaped field name
```

```
check type (value, type, path, schema):
    # §G.1.2. Boolean before integer.
    if type is INT, NAT, or POS:
        if value is a Boolean: bool-for-integer and do not continue
        if value is not an integer: wrong-type and do not continue
        if NAT and value < 0, or POS and value < 1: type-constraint
    if type is RAT, TIME, WIDTH, HEIGHT, or OFFSET:
        if value is not a string: wrong-type and do not continue
        fraction ← parse fraction(value)
        if fraction is a fault: record it and do not apply a bound
        else apply WIDTH > 0, HEIGHT in [0, 1], or OFFSET ≥ 0
        TIME does not convert units
        OFFSET does not read another field
    if type is BOOL:
        if value is not a Boolean: wrong-type
    if type is TEXT:
        if value is not a string: wrong-type
    if type is ID, SHA, RUN, or VER:
        if value is not a string: wrong-type
        else if the pattern fails: type-constraint
    if type is ENUM:
        if value is not a string: wrong-type
        else if it is outside the closed list: type-constraint
    if type is LIST:
        if value is not a list: wrong-type and do not descend
        else check each item at path + "/" + index, in order
    if type is OBJECT:
        check object
```

## 7. Encode

```
encode document (typed, registry):
    # F4. Validate the typed value. Do not accept a wire string in place of a rational.
    snapshot ← take registry(registry)
    if snapshot is a registry fault: return it and write no bytes
    if a typed integer is a Boolean: bool-for-integer and write no bytes
    if a typed integer has more than 100 decimal digits: resource-limit and write no bytes
        # Do not build the decimal spelling. 10^100 has 101 digits.
    if a typed rational has a numerator or denominator of more than 100 decimal digits:
        resource-limit and write no bytes
        # This precedes reduction.
    if a typed value has depth greater than 32:
        resource-limit at that value and write no bytes
        # Walk keys in code-point order and lists in index order.
        # Do not visit children of the failing value.
    project each rational with spell fraction
    project each integer with spell integer, after rejecting a Boolean
    project true and false only for Booleans
    run the same field checks as check envelope on the projected value
    if any fault: return the faults and write no bytes
    spelled ← canonical bytes of the frozen value
    if the length of spelled is greater than 1048576:
        return one resource-limit and write no bytes
        # message "The canonical document exceeds 1048576 bytes."
    return spelled

canonical bytes (document):
    # E-D.6. The argument is a frozen document this component already accepted,
    # or encode document has just accepted it. Otherwise refuse.
    return UTF-8 of the canonical spelling, with no added newline

fingerprint (document):
    return lowercase hexadecimal SHA-256 of canonical bytes(document)

fingerprint of bytes (bytes):
    # E-D.5. This does not accept a document.
    return lowercase hexadecimal SHA-256 of those exact bytes
```

Object keys in the canonical spelling are sorted by Unicode code point. List order is kept. String escaping is §7 of the requirements.

Decode of canonical bytes, then encode, returns those bytes. Encode of a typed value, then decode, returns the same integers, Booleans, strings, and rationals. A rejection writes no document bytes and does not change the caller's input.

## 8. Rejection records

```
rejection package (faults):
    # §G.4.1. F5, closed by the mapping in §4.
    if the only fault is registry: return the caller fault
        and do not build an error document
    rows ← one Error object per fault, in fault order
    each Error has category, kind, message, location
    line and column are present only when the fault has them
    if canonical length of the report of rows is greater than 1048576:
        # Engineering decision. One shot. Do not decode the report.
        k ← the greatest count such that the first k faults,
            followed by one summary fault, fit in 1048576 bytes
        N ← the number of faults not in that prefix
        the summary is resource-limit, kind invalid-json, category InputError,
            role document, location "", no line or column,
            message "The rejection report omits N faults."
        rows ← that prefix and then the summary
        # k may be 0. The summary alone fits.
    document ← the envelope
        format "machine_exchange", format_version "1.0.0",
        schema "machine-exchange.error", schema_version "1.0.0",
        payload type ErrorReport, field errors = rows
    bytes ← canonical bytes of that document, using the built-in error schema
    csv ← the same rows, in that order, including the summary when present
    return bytes and csv
    do not return a payload of the rejected input
    do not return a fingerprint of the rejected input
```

The built-in error schema is part of this component. Building the error document does not parse the rejected input again.

## 9. Not this component

Manifest check, fresh directory, stale output, timeout, process exit, row sorting by primary key, tagging, routing, section storage, an OFFSET compared with a width, lattice conversion, a mathematical "does not exist" result, and the PROJECT-01 command bundles.
