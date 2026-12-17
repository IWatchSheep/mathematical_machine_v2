"""Independent expected results for the exact exchange.

This module does not import the implementation. The byte strings and
the SHA-256 values are copied from design/EXPECTED_RESULTS.md. Builders
below concatenate those published pieces. They are not a second codec.
"""

import hashlib

W0 = (
    '{"format":"machine_exchange","format_version":"1.0.0","payload":'
    '{"n":0,"q":"0","type":"Sample"},"schema":"witness-sample.io",'
    '"schema_version":"1.0.0"}'
)
W1 = (
    '{"format":"machine_exchange","format_version":"1.0.0","payload":'
    '{"n":2,"q":"3/2","type":"Sample"},"schema":"witness-sample.io",'
    '"schema_version":"1.0.0"}'
)
W1_FLAG = (
    '{"format":"machine_exchange","format_version":"1.0.0","payload":'
    '{"flag":false,"label":"row-a","n":2,"q":"-5/4","type":"Sample"},'
    '"schema":"witness-sample.io","schema_version":"1.0.0"}'
)
W1_PROVENANCE = (
    '{"format":"machine_exchange","format_version":"1.0.0","payload":'
    '{"n":2,"q":"3/2","type":"Sample"},"provenance":{"inputs":[{"name":'
    '"input.json","sha256":"9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d'
    '31148fcc6a2582c3"}],"producer":{"artifact_version":"1.0.0","component":'
    '"witness","interface_version":"1.0.0"}},"schema":"witness-sample.io",'
    '"schema_version":"1.0.0"}'
)
W2 = (
    '{"format":"machine_exchange","format_version":"1.0.0","payload":'
    '{"rows":[{"n":1,"q":"0","type":"Sample"},{"n":2,"q":"3/2","type":'
    '"Sample"}],"type":"Bundle"},"schema":"witness-bundle.io",'
    '"schema_version":"1.0.0"}'
)
OFFSET = (
    '{"format":"machine_exchange","format_version":"1.0.0","payload":'
    '{"n":2,"offset":"3/2","q":"0","type":"Sample","width":"1/2"},'
    '"schema":"witness-sample.io","schema_version":"1.0.0"}'
)

WITNESSES = (
    (W0, 150, "a01ed357c5fc82659703c051d9756aaa5b067c869443c88ad0e047fbf4730fd2"),
    (W1, 152, "9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3"),
    (W1_FLAG, 182, "50e5585da0b2f0e1c10d7c8e6bee3273697d2ffe98cb33b9a4443fdc34452f9c"),
    (W1_PROVENANCE, 366, "b0b03b6251effbe567d5b457aef511cb3d8aaec2f2be7ae1dfef354339cf8fed"),
    (W2, 211, "bc9d9c4ed0367eb918dd781a52eec282f985fcc9e29ac6a88ff932d239433072"),
    (OFFSET, 179, "55b4b526d29b9570cba87ab68307d1110c0cdb38bcf5d48849eb3591ceacb8d7"),
)

FLOAT_ERROR = (
    '{"format":"machine_exchange","format_version":"1.0.0","payload":'
    '{"errors":[{"category":"UnsupportedInput","column":70,"kind":'
    '"json-float","line":1,"location":"/payload/n","message":'
    '"A JSON float is not an exact integer.","type":"Error"}],'
    '"type":"ErrorReport"},"schema":"machine-exchange.error",'
    '"schema_version":"1.0.0"}'
)
FLOAT_ERROR_SHA = "dbad5043dfbeab149f91dbc71b9a57cf6fe3ca03335c30a547296b06cba64229"
FLOAT_CSV = (
    "role,kind,line,column,path,text,message\n"
    "value,json-float,1,70,/payload/n,1.0,A JSON float is not an exact integer.\n"
)
FLOAT_CSV_SHA = "af3d431b197917655c67c5cecbd7ec6ab2bc354493daa916865679183692f553"

THREE_ERROR_SHA = "a5be54fd2385e5759d13bc0be6845ebf26a3ae81ff453d6969c2b57f16c27c11"
THREE_CSV_SHA = "5f7a8037e9bad0bd7a07506b959cc444f629d93df137a5410969f9882f69a768"
MINUS_CSV_SHA = "1767d70d13150019c124f90006fd6800efcee959613f6e44bd24912a751b2886"
BYTE_ERROR_SHA = "129d0965a190a325924272172cd484ad91d2568995be8e0c9ca5445d5d638a88"
BYTE_CSV_SHA = "b3c5c9829d79d4f359c2c62cd2a1ab449ea265eb6d6f8ddcb309badf1b5825f2"

ONES = "1" * 100
ONES_INT_SHA = "fbdf38218d1e4684977116b88a1caa86114df79fb928719546ea0aed21629261"
ONES_FRAC_SHA = "5991874f51a46edf4a9d2b5ec2bad82d27c575a5e044d288052ebcce7b99921c"

NOTE_PREFIX = '{"format":"machine_exchange","format_version":"1.0.0","payload":{"note":"'
NOTE_SUFFIX = '","rows":[],"type":"Bundle"},"schema":"witness-bundle.io","schema_version":"1.0.0"}'
NOTE_ACCEPTED_SHA = "2763d8449e668392be188d046a359fd2ec5abb48823e09fe3cf34e489175a309"

NEST2_SHA = "0171cb60efbc82680e4edf4d29b247e2b3af5a1f640c502052ca3fac559ce7f9"
NEST30_SHA = "140407436e9aed6f3f77f3a2e5390b85ada9828bf8e3cd6855269c975991d975"

IDENTICAL_SHA = "ffc1674e9eb60fec4448578750291974323213df54bcd1779f843fd22fd5c17c"
TRUNCATION_SHA = "a375b2ca6f4e8ea27391a13faa258319d0adf36ca2068b353e0d1a909a9ffc06"
SUMMARY_SHA = "2555cea28aa38f99bfbae46bc548a712f30d543e17c09d72613ad008aadc3024"
SUMMARY_CSV_SHA = "701385c6f6a2bf3ef9bbac79432d37ce3fe9787a71bad7ecd480f9c6a98ce588"

NEWLINE_FRAGMENT = b'"a\\u000ab"'
NEWLINE_FRAGMENT_SHA = "b1a5ad2996a5f67a85d8398185b98b8819c580bfb3ce2e2f2c887cd3ccd6d93e"
FACE_FRAGMENT = '"😀"'.encode("utf-8")
FACE_FRAGMENT_SHA = "7a0c50b92434b015545fe93ab723db2d4b2cdd14a441405624a9ce8be29f1d5a"
KEY_FRAGMENT = '{"a":"z","b":"y","é":"x"}'.encode("utf-8")
KEY_FRAGMENT_SHA = "7076ff108fe8f63b73e34424eae120c669557cc61d60176a8360fe20ca9fafd6"

_IDENTICAL_OBJECT = (
    '{"category":"InputError","column":10,"kind":"schema","line":1,'
    '"location":"/payload/f","message":"The field is not declared.",'
    '"type":"Error"}'
)
_REPORT_PREFIX = (
    '{"format":"machine_exchange","format_version":"1.0.0","payload":{"errors":['
)
_REPORT_SUFFIX = (
    '],"type":"ErrorReport"},"schema":"machine-exchange.error",'
    '"schema_version":"1.0.0"}'
)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def sample_q(spelling):
    """One sample document whose fraction string is the given spelling."""

    return (
        '{"format":"machine_exchange","format_version":"1.0.0","payload":'
        '{"n":2,"q":"' + spelling + '","type":"Sample"},'
        '"schema":"witness-sample.io","schema_version":"1.0.0"}'
    )


def ones_integer():
    return (
        '{"format":"machine_exchange","format_version":"1.0.0","payload":'
        '{"n":' + ONES + ',"q":"0","type":"Sample"},'
        '"schema":"witness-sample.io","schema_version":"1.0.0"}'
    )


def ones_fraction():
    return sample_q(ONES).replace('"n":2', '"n":0', 1)


def note_input(count):
    return NOTE_PREFIX + ("\\n" * count) + NOTE_SUFFIX


def note_canonical(count):
    return NOTE_PREFIX + ("\\u000a" * count) + NOTE_SUFFIX


def nest_document(count):
    body = '{"type":"Nest"}'
    remaining = count - 1
    while remaining > 0:
        body = '{"child":' + body + ',"type":"Nest"}'
        remaining -= 1
    return (
        '{"format":"machine_exchange","format_version":"1.0.0","payload":'
        + body
        + ',"schema":"witness-nest.io","schema_version":"1.0.0"}'
    )


def identical_report(count):
    body = ",".join([_IDENTICAL_OBJECT] * count)
    return _REPORT_PREFIX + body + _REPORT_SUFFIX


def truncation_report():
    summary = (
        '{"category":"InputError","kind":"invalid-json","location":"",'
        '"message":"The rejection report omits 2 faults.","type":"Error"}'
    )
    body = ",".join([_IDENTICAL_OBJECT] * 7434)
    return _REPORT_PREFIX + body + "," + summary + _REPORT_SUFFIX


def summary_report():
    return (
        '{"format":"machine_exchange","format_version":"1.0.0","payload":'
        '{"errors":[{"category":"InputError","kind":"invalid-json",'
        '"location":"","message":"The rejection report omits 1 faults.",'
        '"type":"Error"}],"type":"ErrorReport"},'
        '"schema":"machine-exchange.error","schema_version":"1.0.0"}'
    )
