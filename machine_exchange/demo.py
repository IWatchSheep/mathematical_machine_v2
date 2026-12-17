"""Standalone demonstration of the fixed exchange witnesses.

This is not a command-line program. It has no options. It prints the
six approved documents' fingerprints are not all printed: it prints
W0, W1, the float rejection, and the accepted offset document, and it
stops if a value does not match design/EXPECTED_RESULTS.md.

Run, from the repository root:

    python -m machine_exchange.demo
"""

import hashlib

from machine_exchange.core import (
    decode_document,
    field,
    fingerprint,
    list_of,
    object_of,
    object_type,
    scalar,
    schema,
)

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
OFFSET = (
    '{"format":"machine_exchange","format_version":"1.0.0","payload":'
    '{"n":2,"offset":"3/2","q":"0","type":"Sample","width":"1/2"},'
    '"schema":"witness-sample.io","schema_version":"1.0.0"}'
)
FLOAT_ERROR_SHA = "dbad5043dfbeab149f91dbc71b9a57cf6fe3ca03335c30a547296b06cba64229"


def _registry():
    integer = scalar("INT")
    ratio = scalar("RAT")
    flag = scalar("BOOL")
    label = scalar("ID")
    width = scalar("WIDTH")
    offset = scalar("OFFSET")
    sample = object_type("Sample", [
        field("n", "required", integer),
        field("q", "required", ratio),
        field("flag", "optional", flag),
        field("label", "optional", label),
        field("width", "optional", width),
        field("offset", "optional", offset),
    ])
    bundle = object_type("Bundle", [
        field("rows", "required", list_of(object_of("Sample"))),
        field("note", "optional", scalar("TEXT")),
    ])
    return [
        schema("witness-sample.io", "1.0.0", "Sample", [sample]),
        schema("witness-bundle.io", "1.0.0", "Bundle", [bundle, sample]),
    ]


def main():
    print("INFRA-01 exact exchange demonstration")
    registry = _registry()
    zero = decode_document(W0.encode("utf-8"), registry)
    one = decode_document(W1.encode("utf-8"), registry)
    offset = decode_document(OFFSET.encode("utf-8"), registry)
    floated = W1.replace('"n":2', '"n":1.0', 1)
    rejected = decode_document(floated.encode("utf-8"), registry)
    checks = (
        ("W0", len(zero.canonical), fingerprint(zero),
         "a01ed357c5fc82659703c051d9756aaa5b067c869443c88ad0e047fbf4730fd2"),
        ("W1", len(one.canonical), fingerprint(one),
         "9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3"),
        ("offset", len(offset.canonical), fingerprint(offset),
         "55b4b526d29b9570cba87ab68307d1110c0cdb38bcf5d48849eb3591ceacb8d7"),
    )
    for name, size, digest, expected in checks:
        print(f"{name}: bytes={size} sha256={digest}")
        if digest != expected:
            raise SystemExit(f"{name} does not match the expected fingerprint")
    digest = hashlib.sha256(rejected.error_bytes).hexdigest()
    print(f"float rejection: sha256={digest}")
    if digest != FLOAT_ERROR_SHA:
        raise SystemExit("float rejection does not match the expected fingerprint")
    if offset.payload.get("offset").numerator != 3:
        raise SystemExit("offset was not kept as the rational 3/2")
    print("offset 3/2 with width 1/2 is accepted")


if __name__ == "__main__":
    main()
