"""Acceptance tests for the exact exchange.

Expected bytes and fingerprints come from tests/oracle.py and from
design/EXPECTED_RESULTS.md. This file does not treat a passing run as
a proof, and it does not ask the implementation to invent the expected
bytes.
"""

import hashlib
import pathlib
import unittest

from machine_exchange import (
    Document,
    Incoming,
    RegistryFault,
    Rejection,
    Schema,
    Tagged,
    canonical_bytes,
    decode_document,
    encode_document,
    enumeration,
    fault,
    field,
    Field,
    fingerprint,
    fingerprint_of_bytes,
    incoming,
    input_item,
    list_of,
    ListType,
    object_of,
    ObjectRef,
    ObjectType,
    object_type,
    provenance,
    rational,
    rejection_package,
    scalar,
    schema,
    tagged,
    take_registry,
)
from machine_exchange.core import Rational, _OK, _canon
from machine_exchange.tests import oracle

ROOT = pathlib.Path(__file__).resolve().parents[2]
DESIGN = ROOT / "machine_exchange" / "design"


def _sample_registry():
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
    nest = object_type("Nest", [
        field("child", "optional", object_of("Nest")),
    ])
    return [
        schema("witness-sample.io", "1.0.0", "Sample", [sample]),
        schema("witness-bundle.io", "1.0.0", "Bundle", [bundle, sample]),
        schema("witness-nest.io", "1.0.0", "Nest", [nest]),
    ]


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _assert_accepted_or_published(test, payload, accepted, published):
    """Accept the accepted working-tree bytes or the published LF blob.

    Assignment 09. When the digests differ, each byte string is the other
    with CRLF reduced to LF or restored. Any other byte string fails.
    This comparison does not change the exchange.
    """

    digest = _sha(payload)
    test.assertIn(digest, {accepted, published})
    if accepted == published:
        test.assertNotIn(b"\r", payload)
        test.assertEqual(digest, accepted)
        return
    if b"\r" in payload:
        test.assertEqual(payload.count(b"\r"), payload.count(b"\r\n"))
        normalized = payload.replace(b"\r\n", b"\n")
        test.assertNotIn(b"\r", normalized)
        test.assertEqual(_sha(payload), accepted)
        test.assertEqual(_sha(normalized), published)
        return
    restored = payload.replace(b"\n", b"\r\n")
    test.assertEqual(digest, published)
    test.assertEqual(_sha(restored), accepted)


class DesignBytes(unittest.TestCase):
    def test_recorded_fingerprints_still_match(self):
        recorded = (
            ROOT / "machine_exchange" / "evidence" / "DESIGN_FINGERPRINTS.txt"
        ).read_text(encoding="utf-8")
        published_text = (
            ROOT / "machine_exchange" / "evidence" / "PUBLISHED_FINGERPRINTS.txt"
        ).read_text(encoding="utf-8")
        expected = {
            "REQUIREMENTS.md": (
                "9de1b70d15b7fe1759b39bf64df3301e4065e8bfdcf5c0483d616b3487554f09",
                "ca90e2087e3132e489dfa91aafafea4e3965998448948a695a5dd9a6c06b7f42",
            ),
            "PSEUDOCODE.md": (
                "37f5242323b1112bb329ec3fa9034372193f2218b454cec6d99b775fee5edadd",
                "9405ffe3fb9bad4de4e33500fc371b37c8cf6678f6161a76ac0e65bec5eea934",
            ),
            "FLOWCHART.md": (
                "eb3d432e117a2b56fba30a09ead0f40c74ac1da0109f778f077802adc2030e52",
                "eb3d432e117a2b56fba30a09ead0f40c74ac1da0109f778f077802adc2030e52",
            ),
            "CONSISTENCY.md": (
                "5c0d2053c835e6ceaa2553e5059eac55ad09e558bf20064b5671abe6e8257921",
                "5c0d2053c835e6ceaa2553e5059eac55ad09e558bf20064b5671abe6e8257921",
            ),
            "EXPECTED_RESULTS.md": (
                "1f4f557e065015616f54a14a7d4fffb63d6302489dc36db0ba85710d4e32c9bb",
                "8fe0cb6b89f81496f53bc4e8ed8a90311345cc91cca846c610b50c8d21924a76",
            ),
        }
        for name, (accepted, published) in expected.items():
            self.assertIn(accepted, recorded)
            self.assertIn(published, published_text)
            _assert_accepted_or_published(
                self, (DESIGN / name).read_bytes(), accepted, published,
            )
        _assert_accepted_or_published(
            self,
            (ROOT / "machine_exchange" / "core.py").read_bytes(),
            "dfb54b018b35321e984bac577c3389cfc676bc0ae5a990774de2c3275ffb18b2",
            "26cea9408c2df8c880073bdf29dd271f1b823ffd7df70bae2b83070ebab33459",
        )

    def test_section_two_has_the_six_witness_lines(self):
        text = (DESIGN / "EXPECTED_RESULTS.md").read_text(encoding="utf-8")
        section = text.split("## 2. Canonical documents", 1)[1].split("## 3.", 1)[0]
        lines = [
            line for line in section.splitlines()
            if line.startswith("{") and line.endswith("}")
        ]
        self.assertEqual(len(lines), 6)
        for line, (expected, size, digest) in zip(lines, oracle.WITNESSES):
            self.assertEqual(line, expected)
            self.assertEqual(len(line.encode("utf-8")), size)
            self.assertEqual(oracle.sha256(line.encode("utf-8")), digest)

    def test_oracle_does_not_import_the_implementation(self):
        source = (
            ROOT / "machine_exchange" / "tests" / "oracle.py"
        ).read_text(encoding="utf-8")
        self.assertNotIn("import machine_exchange", source)
        core = (ROOT / "machine_exchange" / "core.py").read_text(encoding="utf-8")
        self.assertNotIn("json.loads", core)
        self.assertNotIn("set_int_max_str_digits", core)


class Witnesses(unittest.TestCase):
    def setUp(self):
        self.registry = _sample_registry()

    def test_six_documents_round_trip(self):
        for text, size, digest in oracle.WITNESSES:
            raw = text.encode("utf-8")
            document = decode_document(raw, self.registry)
            self.assertIs(type(document), Document)
            self.assertEqual(document.canonical, raw)
            self.assertEqual(len(canonical_bytes(document)), size)
            self.assertEqual(fingerprint(document), digest)
            self.assertEqual(encode_document(document, self.registry), raw)

    def test_whitespace_and_key_order_become_w1(self):
        raw = (
            "{\n"
            '  "schema_version": "1.0.0",\n'
            '  "schema": "witness-sample.io",\n'
            '  "payload": {"type": "Sample", "q": "3/2", "n": 2},\n'
            '  "format_version": "1.0.0",\n'
            '  "format": "machine_exchange"\n'
            "}\n"
        ).encode("utf-8")
        document = decode_document(raw, self.registry)
        self.assertEqual(document.canonical.decode("utf-8"), oracle.W1)
        self.assertNotEqual(fingerprint(document), fingerprint_of_bytes(raw))
        self.assertIsNot(type(fingerprint_of_bytes(raw)), Document)

    def test_integer_token_minus_zero_is_w0(self):
        raw = oracle.W0.replace('"n":0', '"n":-0', 1).encode("utf-8")
        document = decode_document(raw, self.registry)
        self.assertEqual(document.payload.get("n"), 0)
        self.assertIs(type(document.payload.get("n")), int)
        self.assertEqual(document.canonical.decode("utf-8"), oracle.W0)

    def test_fraction_string_minus_zero_is_not_w0(self):
        raw = oracle.sample_q("-0").encode("utf-8")
        rejected = decode_document(raw, self.registry)
        self.assertIs(type(rejected), Rejection)
        self.assertEqual(rejected.faults[0].class_name, "noncanonical-fraction")
        self.assertEqual(rejected.faults[0].column, 76)
        self.assertEqual(_sha(rejected.csv_bytes), oracle.MINUS_CSV_SHA)
        self.assertNotIn(b'"payload":{"n"', rejected.error_bytes)

    def test_w1_values_and_typed_encode(self):
        document = decode_document(oracle.W1.encode("utf-8"), self.registry)
        ratio = document.payload.get("q")
        self.assertEqual((ratio.numerator, ratio.denominator), (3, 2))
        encoded = encode_document(incoming(
            "witness-sample.io", "1.0.0",
            tagged("Sample", {"n": 2, "q": rational(3, 2)}),
        ), self.registry)
        self.assertEqual(encoded.decode("utf-8"), oracle.W1)

    def test_provenance_and_bundle_order(self):
        encoded = encode_document(incoming(
            "witness-sample.io", "1.0.0",
            tagged("Sample", {"n": 2, "q": rational(3, 2)}),
            provenance(
                "witness", "1.0.0", "1.0.0",
                [input_item(
                    "input.json",
                    "9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3",
                )],
            ),
        ), self.registry)
        self.assertEqual(encoded.decode("utf-8"), oracle.W1_PROVENANCE)
        first = tagged("Sample", {"n": 1, "q": rational(0)})
        second = tagged("Sample", {"n": 2, "q": rational(3, 2)})
        forward = encode_document(incoming(
            "witness-bundle.io", "1.0.0",
            tagged("Bundle", {"rows": (first, second)}),
        ), self.registry)
        reverse = encode_document(incoming(
            "witness-bundle.io", "1.0.0",
            tagged("Bundle", {"rows": (second, first)}),
        ), self.registry)
        self.assertEqual(forward.decode("utf-8"), oracle.W2)
        self.assertNotEqual(forward, reverse)

    def test_offset_is_not_compared_with_width(self):
        document = decode_document(oracle.OFFSET.encode("utf-8"), self.registry)
        offset = document.payload.get("offset")
        width = document.payload.get("width")
        self.assertEqual((offset.numerator, offset.denominator), (3, 2))
        self.assertEqual((width.numerator, width.denominator), (1, 2))
        self.assertEqual(fingerprint(document), oracle.WITNESSES[5][2])

    def test_validated_values_are_immutable(self):
        document = decode_document(oracle.W1_FLAG.encode("utf-8"), self.registry)
        self.assertIs(document.payload.get("flag"), False)
        self.assertIs(type(document.payload.fields), tuple)
        with self.assertRaises(AttributeError):
            document.schema = "other"
        with self.assertRaises(AttributeError):
            document.payload.fields = ()
        self.assertEqual(document.canonical.decode("utf-8"), oracle.W1_FLAG)


class Admission(unittest.TestCase):
    def setUp(self):
        self.registry = _sample_registry()

    def _one(self, raw):
        if type(raw) is str:
            raw = raw.encode("utf-8")
        rejected = decode_document(raw, self.registry)
        self.assertIs(type(rejected), Rejection)
        self.assertEqual(len(rejected.faults), 1)
        self.assertFalse(hasattr(rejected, "canonical"))
        return rejected.faults[0]

    def test_utf8_and_json_admission(self):
        empty = self._one(b"")
        self.assertEqual(empty.class_name, "invalid-json")
        self.assertEqual((empty.line, empty.column), (1, 1))
        bom = self._one(b"\xef\xbb\xbf" + oracle.W1.encode("utf-8"))
        self.assertEqual(bom.class_name, "invalid-json")
        self.assertEqual((bom.line, bom.column), (1, 1))
        bad = self._one(b"\xff")
        self.assertEqual(bad.class_name, "invalid-utf8")
        self.assertIsNone(bad.line)
        self.assertEqual(bad.kind, "invalid-utf8")
        array = self._one(b"[]")
        self.assertEqual(array.class_name, "invalid-json")
        self.assertEqual(array.location, "")
        self.assertNotEqual(array.class_name, "wrong-type")
        root_bool = self._one(b"true")
        self.assertEqual(root_bool.class_name, "invalid-json")
        trailing = self._one(oracle.W1.encode("utf-8") + b" 1")
        self.assertEqual(trailing.class_name, "invalid-json")
        self.assertEqual(self._one(b'{"n":01}').class_name, "invalid-json")

    def test_unsupported_numbers_and_null(self):
        floated = oracle.W1.replace('"n":2', '"n":1.0', 1)
        item = self._one(floated)
        self.assertEqual(item.class_name, "json-float")
        self.assertEqual(item.kind, "json-float")
        self.assertEqual(item.category, "UnsupportedInput")
        self.assertEqual((item.line, item.column, item.text), (1, 70, "1.0"))
        self.assertEqual(item.location, "/payload/n")
        nan = self._one(oracle.W1.replace('"n":2', '"n":NaN', 1))
        self.assertEqual(nan.class_name, "nan")
        self.assertEqual(nan.kind, "nonfinite-number")
        self.assertEqual(nan.text, "NaN")
        self.assertEqual(nan.column, 70)
        infinity = self._one(oracle.W1.replace('"n":2', '"n":Infinity', 1))
        self.assertEqual(infinity.class_name, "infinity")
        self.assertEqual(infinity.kind, "nonfinite-number")
        self.assertEqual(infinity.text, "Infinity")
        negative = self._one(b'{"n":-Infinity}')
        self.assertEqual(negative.class_name, "infinity")
        self.assertEqual(negative.text, "-Infinity")
        null = self._one(oracle.W1_FLAG.replace('"flag":false', '"flag":null', 1))
        self.assertEqual(null.class_name, "json-null")
        self.assertEqual(null.kind, "json-null")
        self.assertEqual((null.column, null.location), (73, "/payload/flag"))

    def test_duplicate_key_stops(self):
        raw = (
            '{"format":"machine_exchange","format_version":"1.0.0","payload":'
            '{"n":1,"n":2,"q":"0","type":"Sample"},"schema":"witness-sample.io",'
            '"schema_version":"1.0.0"}'
        )
        item = self._one(raw)
        self.assertEqual(item.class_name, "duplicate-key")
        self.assertEqual(item.kind, "duplicate-key")
        self.assertEqual((item.column, item.location, item.text), (72, "/payload/n", "n"))
        escaped = self._one(b'{"a":1,"\\u0061":2}')
        self.assertEqual(escaped.column, 8)
        self.assertEqual(escaped.location, "/a")
        self.assertEqual(escaped.text, "a")

    def test_unpaired_surrogate_roles(self):
        raw = (
            '{"format":"machine_exchange","format_version":"1.0.0","payload":'
            '{"label":"\\ud800","n":0,"q":"0","type":"Sample"},'
            '"schema":"witness-sample.io","schema_version":"1.0.0"}'
        )
        item = self._one(raw)
        self.assertEqual(item.class_name, "unpaired-surrogate")
        self.assertEqual(item.kind, "invalid-json")
        self.assertEqual(item.role, "value")
        self.assertEqual(item.column, 74)
        self.assertEqual(item.text, "\\ud800")
        self.assertEqual(item.location, "/payload/label")
        key = self._one(b'{"\\ud800":1}')
        self.assertEqual(key.role, "key")
        self.assertEqual(key.location, "")
        self.assertEqual(key.column, 2)

    def test_paired_surrogate_and_controls(self):
        note = (
            '{"format":"machine_exchange","format_version":"1.0.0","payload":'
            '{"note":"\\uD83D\\uDE00","rows":[],"type":"Bundle"},'
            '"schema":"witness-bundle.io","schema_version":"1.0.0"}'
        )
        document = decode_document(note.encode("utf-8"), self.registry)
        self.assertIn("😀".encode("utf-8"), document.canonical)
        self.assertNotIn(b"\\uD83D", document.canonical)
        self.assertEqual(oracle.sha256(oracle.FACE_FRAGMENT), oracle.FACE_FRAGMENT_SHA)
        self.assertEqual(
            _canon("a\nb").encode("utf-8"), oracle.NEWLINE_FRAGMENT,
        )
        self.assertEqual(oracle.sha256(oracle.NEWLINE_FRAGMENT), oracle.NEWLINE_FRAGMENT_SHA)
        self.assertEqual(
            _canon({"b": "y", "é": "x", "a": "z"}).encode("utf-8"),
            oracle.KEY_FRAGMENT,
        )
        self.assertEqual(oracle.sha256(oracle.KEY_FRAGMENT), oracle.KEY_FRAGMENT_SHA)

    def test_caller_bytes_are_not_rewritten(self):
        mutable = bytearray(oracle.W0.encode("utf-8"))
        with self.assertRaises(TypeError):
            decode_document(mutable, self.registry)
        self.assertEqual(bytes(mutable), oracle.W0.encode("utf-8"))
        raw = oracle.sample_q("6/4").encode("utf-8")
        rejected = decode_document(raw, self.registry)
        self.assertEqual(raw, oracle.sample_q("6/4").encode("utf-8"))
        self.assertIs(type(rejected), Rejection)


class FractionsAndSchema(unittest.TestCase):
    def setUp(self):
        self.registry = _sample_registry()

    def test_fraction_table(self):
        accepted = {
            "3/2": (3, 2),
            "-5/4": (-5, 4),
            "0": (0, 1),
            "2": (2, 1),
            "-3": (-3, 1),
        }
        for spelling, pair in accepted.items():
            raw = oracle.W0.replace('"n":0,"q":"0"', f'"n":2,"q":"{spelling}"', 1)
            document = decode_document(raw.encode("utf-8"), self.registry)
            ratio = document.payload.get("q")
            self.assertEqual((ratio.numerator, ratio.denominator), pair, spelling)
        rejected = {
            "6/4": "noncanonical-fraction",
            "2/1": "noncanonical-fraction",
            "0/1": "noncanonical-fraction",
            "4/2": "noncanonical-fraction",
            "-0": "noncanonical-fraction",
            "5/-4": "noncanonical-fraction",
            "+3/2": "noncanonical-fraction",
            "01": "noncanonical-fraction",
            "3/02": "noncanonical-fraction",
            "-0/3": "noncanonical-fraction",
            "1/0": "zero-denominator",
            "0/0": "zero-denominator",
            "1/00": "zero-denominator",
            "3 / 2": "malformed-fraction",
            "": "malformed-fraction",
        }
        for spelling, class_name in rejected.items():
            document = '{"format":"machine_exchange","format_version":"1.0.0","payload":{"n":2,"q":' + '"' + spelling + '"' + ',"type":"Sample"},"schema":"witness-sample.io","schema_version":"1.0.0"}'
            if spelling == "":
                document = oracle.sample_q("")
            else:
                document = oracle.sample_q(spelling)
            result = decode_document(document.encode("utf-8"), self.registry)
            self.assertIs(type(result), Rejection, spelling)
            self.assertEqual(result.faults[0].class_name, class_name, spelling)

    def test_digit_boundaries_do_not_convert(self):
        base = oracle.sample_q("1/" + ("0" * 100))
        zero = decode_document(base.encode("utf-8"), self.registry)
        self.assertEqual(zero.faults[0].class_name, "zero-denominator")
        limited = decode_document(
            oracle.sample_q("1/" + ("0" * 101)).encode("utf-8"), self.registry,
        )
        self.assertEqual(limited.faults[0].class_name, "resource-limit")
        self.assertEqual(limited.faults[0].message, "The input exceeds 100 digits.")
        ones = decode_document(oracle.ones_integer().encode("utf-8"), self.registry)
        self.assertEqual(fingerprint(ones), oracle.ONES_INT_SHA)
        self.assertEqual(len(ones.canonical), 249)
        fraction = decode_document(oracle.ones_fraction().encode("utf-8"), self.registry)
        self.assertEqual(fingerprint(fraction), oracle.ONES_FRAC_SHA)
        huge = oracle.ones_integer().replace(oracle.ONES, "1" * 101)
        rejected = decode_document(huge.encode("utf-8"), self.registry)
        self.assertEqual(rejected.faults[0].column, 70)
        quoted = oracle.ones_fraction().replace(oracle.ONES, "1" * 101)
        rejected = decode_document(quoted.encode("utf-8"), self.registry)
        self.assertEqual(rejected.faults[0].column, 76)
        longer = oracle.ones_integer().replace(oracle.ONES, "1" * 5000)
        rejected = decode_document(longer.encode("utf-8"), self.registry)
        self.assertEqual(rejected.faults[0].class_name, "resource-limit")

    def test_schema_fault_order_and_kinds(self):
        raw = (
            '{"format":"machine_exchange","format_version":"1.0.0","payload":'
            '{"extra":1,"n":true,"type":"Sample"},"schema":"witness-sample.io",'
            '"schema_version":"1.0.0"}'
        )
        rejected = decode_document(raw.encode("utf-8"), self.registry)
        classes = [item.class_name for item in rejected.faults]
        self.assertEqual(classes, ["unknown-field", "bool-for-integer", "missing-field"])
        self.assertEqual(
            [item.column for item in rejected.faults], [66, 80, 65],
        )
        self.assertEqual(rejected.faults[0].kind, "schema")
        self.assertEqual(rejected.faults[0].role, "key")
        self.assertEqual(rejected.faults[1].kind, "bool-for-integer")
        self.assertEqual(rejected.faults[2].role, "missing")
        self.assertEqual(rejected.faults[2].text, "")
        self.assertEqual(len(rejected.error_bytes), 599)
        self.assertEqual(_sha(rejected.error_bytes), oracle.THREE_ERROR_SHA)
        self.assertEqual(_sha(rejected.csv_bytes), oracle.THREE_CSV_SHA)
        floated = oracle.W1.replace('"n":2', '"n":1.0', 1).encode("utf-8")
        float_rejection = decode_document(floated, self.registry)
        self.assertEqual(float_rejection.error_bytes.decode("utf-8"), oracle.FLOAT_ERROR)
        self.assertEqual(_sha(float_rejection.error_bytes), oracle.FLOAT_ERROR_SHA)
        self.assertEqual(float_rejection.csv_bytes.decode("utf-8"), oracle.FLOAT_CSV)

    def test_bounds_patterns_and_selection(self):
        width = (
            '{"format":"machine_exchange","format_version":"1.0.0","payload":'
            '{"n":2,"q":"0","type":"Sample","width":"0"},'
            '"schema":"witness-sample.io","schema_version":"1.0.0"}'
        )
        item = decode_document(width.encode("utf-8"), self.registry).faults[0]
        self.assertEqual(item.class_name, "type-constraint")
        self.assertEqual(item.kind, "schema")
        self.assertEqual(item.column, 104)
        negative = oracle.OFFSET.replace('"width":"1/2"', '"width":"-1/2"', 1)
        self.assertEqual(
            decode_document(negative.encode("utf-8"), self.registry).faults[0].class_name,
            "type-constraint",
        )
        unreduced = oracle.OFFSET.replace('"width":"1/2"', '"width":"2/4"', 1)
        self.assertEqual(
            decode_document(unreduced.encode("utf-8"), self.registry).faults[0].class_name,
            "noncanonical-fraction",
        )
        low = oracle.OFFSET.replace('"offset":"3/2"', '"offset":"-1/2"', 1)
        self.assertEqual(
            decode_document(low.encode("utf-8"), self.registry).faults[0].class_name,
            "type-constraint",
        )
        flag = oracle.W1_FLAG.replace('"flag":false', '"flag":1', 1)
        wrong = decode_document(flag.encode("utf-8"), self.registry).faults[0]
        self.assertEqual(wrong.class_name, "wrong-type")
        self.assertEqual(wrong.kind, "wrong-type")
        self.assertEqual(wrong.location, "/payload/flag")
        label = oracle.W1_FLAG.replace('"label":"row-a"', '"label":"_bad"', 1)
        self.assertEqual(
            decode_document(label.encode("utf-8"), self.registry).faults[0].class_name,
            "type-constraint",
        )
        unknown = oracle.W0.replace("witness-sample.io", "missing.io", 1)
        unknown = unknown.replace('"n":0,"q":"0","type":"Sample"', '"extra":1,"type":"Sample"', 1)
        result = decode_document(unknown.encode("utf-8"), self.registry)
        self.assertEqual(len(result.faults), 1)
        self.assertEqual(result.faults[0].class_name, "unknown-schema")
        self.assertEqual(result.faults[0].location, "/schema")
        self.assertEqual(result.faults[0].kind, "unknown-schema")
        mismatched = oracle.W0.replace('"format":"machine_exchange"', '"format":"other"', 1)
        item = decode_document(mismatched.encode("utf-8"), self.registry).faults[0]
        self.assertEqual(item.class_name, "format-mismatch")
        self.assertEqual(item.location, "/format")
        self.assertEqual(item.role, "document")
        both = (
            '{"format_version":"9.9.9","format":"other","payload":{"n":true,'
            '"q":"0","type":"Sample"},"schema":"witness-sample.io",'
            '"schema_version":"1.0.0"}'
        )
        faults = decode_document(both.encode("utf-8"), self.registry).faults
        self.assertEqual(
            [item.class_name for item in faults],
            ["format-mismatch", "format-mismatch", "bool-for-integer"],
        )
        pointer = oracle.W0.replace(
            '"n":0', '"a/b":1,"m~n":2,"n":0', 1,
        )
        faults = decode_document(pointer.encode("utf-8"), self.registry).faults
        self.assertEqual(faults[0].location, "/payload/a~1b")
        self.assertEqual(faults[1].location, "/payload/m~0n")

    def test_closed_patterns_and_provenance_order(self):
        kinds = object_type("Kinds", [
            field("n", "required", scalar("NAT")),
            field("p", "required", scalar("POS")),
            field("t", "required", scalar("TIME")),
            field("h", "required", scalar("HEIGHT")),
            field("name", "required", scalar("ID")),
            field("run", "required", scalar("RUN")),
            field("sha", "required", scalar("SHA")),
            field("ver", "required", scalar("VER")),
            field("flag", "required", scalar("BOOL")),
            field("tag", "required", enumeration(["red", "blue"])),
        ])
        registry = [schema("kinds.example", "1.0.0", "Kinds", [kinds])]
        good = (
            '{"format":"machine_exchange","format_version":"1.0.0","payload":'
            '{"flag":true,"h":"1","n":0,"name":"ab","p":1,"run":"'
            + ("ab" * 16)
            + '","sha":"' + ("cd" * 32) + '","t":"-5/4","tag":"red",'
            '"type":"Kinds","ver":"1.0.0"},"schema":"kinds.example",'
            '"schema_version":"1.0.0"}'
        )
        self.assertIs(type(decode_document(good.encode("utf-8"), registry)), Document)
        bad_nat = good.replace('"n":0', '"n":-1', 1)
        self.assertEqual(
            decode_document(bad_nat.encode("utf-8"), registry).faults[0].class_name,
            "type-constraint",
        )
        bad_pos = good.replace('"p":1', '"p":0', 1)
        self.assertEqual(
            decode_document(bad_pos.encode("utf-8"), registry).faults[0].class_name,
            "type-constraint",
        )
        bad_height = good.replace('"h":"1"', '"h":"3/2"', 1)
        self.assertEqual(
            decode_document(bad_height.encode("utf-8"), registry).faults[0].class_name,
            "type-constraint",
        )
        bad_ver = good.replace('"ver":"1.0.0"', '"ver":"01.0.0"', 1)
        self.assertEqual(
            decode_document(bad_ver.encode("utf-8"), registry).faults[0].class_name,
            "type-constraint",
        )
        bad_tag = good.replace('"tag":"red"', '"tag":"green"', 1)
        self.assertEqual(
            decode_document(bad_tag.encode("utf-8"), registry).faults[0].class_name,
            "type-constraint",
        )
        unit = good.replace('"t":"-5/4"', '"t":"1s"', 1)
        self.assertEqual(
            decode_document(unit.encode("utf-8"), registry).faults[0].class_name,
            "malformed-fraction",
        )
        missing = (
            '{"format":"machine_exchange","format_version":"1.0.0","payload":'
            '{"n":0,"q":"0","type":"Sample"},"provenance":{"producer":{}},'
            '"schema":"witness-sample.io","schema_version":"1.0.0"}'
        )
        faults = decode_document(missing.encode("utf-8"), self.registry).faults
        self.assertEqual(
            [item.location for item in faults],
            [
                "/provenance/producer/component",
                "/provenance/producer/interface_version",
                "/provenance/producer/artifact_version",
                "/provenance/inputs",
            ],
        )


class RegistryChecks(unittest.TestCase):
    def test_ill_formed_registry_does_not_read_bytes(self):
        seen = []

        class Boom:
            def __len__(self):
                seen.append("read")
                return 0

        bad = schema(
            "witness-sample.io", "1.0.0", "Sample",
            [object_type("Sample", [field("type", "required", scalar("INT"))])],
        )
        result = decode_document(Boom(), [bad])
        self.assertIs(type(result), RegistryFault)
        self.assertEqual(seen, [])
        self.assertFalse(hasattr(result, "error_bytes"))
        encode = encode_document(None, [bad])
        self.assertIs(type(encode), RegistryFault)

    def test_exact_containers_and_cycles(self):
        sample = object_type("Sample", [
            field("n", "required", scalar("INT")),
            field("q", "required", scalar("RAT")),
        ])
        good = schema("witness-sample.io", "1.0.0", "Sample", [sample])

        class BadList(list):
            pass

        self.assertIs(
            type(decode_document(oracle.W0.encode("utf-8"), BadList([good]))),
            RegistryFault,
        )

        class BadSchema(Schema):
            pass

        forged = object.__new__(BadSchema)
        self.assertIs(type(decode_document(b"{}", [forged])), RegistryFault)
        empty_enum = schema(
            "colors.example", "1.0.0", "Box",
            [object_type("Box", [field("tag", "required", enumeration([]))])],
        )
        self.assertIs(type(decode_document(b"{}", [empty_enum])), RegistryFault)
        repeated = schema(
            "colors.example", "1.0.0", "Box",
            [object_type("Box", [
                field("tag", "required", enumeration(["red", "red"])),
            ])],
        )
        self.assertIs(type(decode_document(b"{}", [repeated])), RegistryFault)
        self.assertIs(type(decode_document(b"{}", [good, good])), RegistryFault)
        left = object_type("Left", [field("other", "required", object_of("Right"))])
        right = object_type("Right", [field("other", "optional", object_of("Left"))])
        cycle = schema("cycle.example", "1.0.0", "Left", [left, right])
        document = (
            '{"format":"machine_exchange","format_version":"1.0.0","payload":'
            '{"other":{"type":"Right"},"type":"Left"},"schema":"cycle.example",'
            '"schema_version":"1.0.0"}'
        )
        self.assertIs(
            type(decode_document(document.encode("utf-8"), [cycle])), Document,
        )
        unknown = decode_document(oracle.W0.encode("utf-8"), [])
        self.assertEqual(unknown.faults[0].class_name, "unknown-schema")
        with self.assertRaises(TypeError):
            Schema("a", "1.0.0", "A", [])
        with self.assertRaises(TypeError):
            Document(1, 2)


class Resources(unittest.TestCase):
    def setUp(self):
        self.registry = _sample_registry()

    def test_input_byte_limit(self):
        raw = b"x" * 1048577
        rejected = decode_document(raw, self.registry)
        self.assertEqual(len(rejected.faults), 1)
        item = rejected.faults[0]
        self.assertEqual(item.message, "The input exceeds 1048576 bytes.")
        self.assertIsNone(item.line)
        self.assertEqual(item.location, "")
        self.assertEqual(_sha(rejected.error_bytes), oracle.BYTE_ERROR_SHA)
        self.assertEqual(_sha(rejected.csv_bytes), oracle.BYTE_CSV_SHA)
        self.assertEqual(raw, b"x" * 1048577)

    def test_canonical_length_boundary(self):
        self.assertEqual(len(oracle.NOTE_PREFIX) + len(oracle.NOTE_SUFFIX), 156)
        accepted = oracle.note_input(174736).encode("utf-8")
        document = decode_document(accepted, self.registry)
        self.assertEqual(document.canonical.decode("utf-8"), oracle.note_canonical(174736))
        self.assertEqual(len(document.canonical), 1048572)
        self.assertEqual(fingerprint(document), oracle.NOTE_ACCEPTED_SHA)
        rejected = decode_document(oracle.note_input(174737).encode("utf-8"), self.registry)
        self.assertEqual(len(rejected.faults), 1)
        self.assertEqual(
            rejected.faults[0].message,
            "The canonical document exceeds 1048576 bytes.",
        )
        self.assertIsNone(rejected.faults[0].line)
        typed = encode_document(incoming(
            "witness-bundle.io", "1.0.0",
            tagged("Bundle", {"rows": (), "note": "\n" * 174737}),
        ), self.registry)
        self.assertIs(type(typed), Rejection)
        self.assertNotIsInstance(typed, (bytes, bytearray))

    def test_depth_boundary(self):
        two = decode_document(oracle.nest_document(2).encode("utf-8"), self.registry)
        self.assertEqual(len(two.canonical), 156)
        self.assertEqual(fingerprint(two), oracle.NEST2_SHA)
        thirty = decode_document(oracle.nest_document(30).encode("utf-8"), self.registry)
        self.assertEqual(len(thirty.canonical), 828)
        self.assertEqual(fingerprint(thirty), oracle.NEST30_SHA)
        path = "/payload" + ("/child" * 30) + "/type"
        rejected = decode_document(oracle.nest_document(31).encode("utf-8"), self.registry)
        self.assertEqual(len(rejected.faults), 1)
        self.assertEqual(rejected.faults[0].location, path)
        self.assertEqual(rejected.faults[0].message, "The input exceeds depth 32.")

        def typed_nest(count):
            node = tagged("Nest", {})
            for _ in range(count - 1):
                node = tagged("Nest", {"child": node})
            return incoming("witness-nest.io", "1.0.0", node)

        self.assertEqual(
            encode_document(typed_nest(30), self.registry),
            oracle.nest_document(30).encode("utf-8"),
        )
        encoded = encode_document(typed_nest(31), self.registry)
        self.assertIs(type(encoded), Rejection)
        self.assertEqual(encoded.faults[0].location, path)

        def arrays(count, fill):
            body = fill
            for _ in range(count):
                body = "[" + body + "]"
            return '{"a":' + body + "}"

        shallow = decode_document(arrays(30, "0").encode("utf-8"), self.registry)
        self.assertEqual(shallow.faults[0].class_name, "unknown-field")
        deep = decode_document(arrays(31, "0").encode("utf-8"), self.registry)
        self.assertEqual(len(deep.faults), 1)
        self.assertEqual(deep.faults[0].class_name, "resource-limit")
        empty = decode_document(arrays(31, "").encode("utf-8"), self.registry)
        self.assertEqual(empty.faults[0].class_name, "unknown-field")
        deeper = decode_document(arrays(32, "").encode("utf-8"), self.registry)
        self.assertEqual(deeper.faults[0].class_name, "resource-limit")
        self.assertEqual(deeper.faults[0].location, "/a" + ("/0" * 31))

    def test_report_truncation(self):
        one = fault(
            "unknown-field", "/payload/f",
            message="The field is not declared.",
            role="key", line=1, column=10, text="f",
        )
        single = rejection_package([one])
        self.assertEqual(single.error_bytes.decode("utf-8"), oracle.identical_report(1))
        self.assertEqual(_sha(single.error_bytes), oracle.IDENTICAL_SHA)
        fitting = rejection_package([one] * 7435)
        self.assertEqual(len(fitting.error_bytes), 1048492)
        self.assertNotIn(b"omits", fitting.error_bytes)
        truncated = rejection_package([one] * 7436)
        self.assertEqual(truncated.error_bytes.decode("utf-8"), oracle.truncation_report())
        self.assertEqual(len(truncated.error_bytes), 1048477)
        self.assertEqual(_sha(truncated.error_bytes), oracle.TRUNCATION_SHA)
        self.assertEqual(truncated.csv_bytes.count(b"\n"), 7436)
        huge = fault(
            "unknown-field", "/" + ("a" * 2000000),
            message="The field is not declared.",
            role="key", line=1, column=1, text="a",
        )
        summary = rejection_package([huge])
        self.assertEqual(summary.error_bytes.decode("utf-8"), oracle.summary_report())
        self.assertEqual(_sha(summary.error_bytes), oracle.SUMMARY_SHA)
        self.assertEqual(_sha(summary.csv_bytes), oracle.SUMMARY_CSV_SHA)
        quoted = fault(
            "json-float", "/p", line=1, column=1, text='a,b',
        )
        csv = rejection_package([quoted]).csv_bytes.decode("utf-8")
        self.assertIn('"a,b"', csv)
        formula = fault("json-float", "/p", line=1, column=1, text="=1")
        self.assertIn("'=1", rejection_package([formula]).csv_bytes.decode("utf-8"))


class TypedRejection(unittest.TestCase):
    def setUp(self):
        self.registry = _sample_registry()

    def test_forged_records_write_no_success_bytes(self):
        boolean = encode_document(incoming(
            "witness-sample.io", "1.0.0",
            tagged("Sample", {"n": True, "q": rational(0)}),
        ), self.registry)
        self.assertIs(type(boolean), Rejection)
        self.assertEqual(boolean.faults[0].class_name, "bool-for-integer")
        self.assertIsNone(boolean.faults[0].line)
        ratio = object.__new__(Rational)
        object.__setattr__(ratio, "numerator", 6)
        object.__setattr__(ratio, "denominator", 4)
        object.__setattr__(ratio, "_token", None)
        planted = object.__new__(Tagged)
        object.__setattr__(planted, "type_name", "Sample")
        object.__setattr__(planted, "fields", (("n", 2), ("q", ratio)))
        object.__setattr__(planted, "_token", None)
        unreduced = encode_document(
            incoming("witness-sample.io", "1.0.0", planted), self.registry,
        )
        self.assertEqual(unreduced.faults[0].class_name, "noncanonical-fraction")
        zero = object.__new__(Rational)
        object.__setattr__(zero, "numerator", 1)
        object.__setattr__(zero, "denominator", 0)
        object.__setattr__(zero, "_token", None)
        zero_tag = object.__new__(Tagged)
        object.__setattr__(zero_tag, "type_name", "Sample")
        object.__setattr__(zero_tag, "fields", (("n", 0), ("q", zero)))
        object.__setattr__(zero_tag, "_token", None)
        zero_result = encode_document(
            incoming("witness-sample.io", "1.0.0", zero_tag), self.registry,
        )
        self.assertEqual(zero_result.faults[0].class_name, "zero-denominator")

        class BadInt(int):
            pass

        bad = object.__new__(Tagged)
        object.__setattr__(bad, "type_name", "Sample")
        object.__setattr__(bad, "fields", (("n", BadInt(2)), ("q", rational(0))))
        object.__setattr__(bad, "_token", None)
        subclass = encode_document(
            incoming("witness-sample.io", "1.0.0", bad), self.registry,
        )
        self.assertEqual(subclass.faults[0].class_name, "wrong-type")
        text = encode_document(incoming(
            "witness-sample.io", "1.0.0",
            tagged("Sample", {"n": 2, "q": "3/2"}),
        ), self.registry)
        self.assertEqual(text.faults[0].class_name, "wrong-type")
        huge = encode_document(incoming(
            "witness-sample.io", "1.0.0",
            tagged("Sample", {"n": 10**100, "q": rational(0)}),
        ), self.registry)
        self.assertEqual(huge.faults[0].message, "The input exceeds 100 digits.")
        self.assertNotIn(b"1" + b"0" * 100, huge.error_bytes)
        wide = object.__new__(Rational)
        object.__setattr__(wide, "numerator", 10**100)
        object.__setattr__(wide, "denominator", 2)
        object.__setattr__(wide, "_token", None)
        wide_tag = object.__new__(Tagged)
        object.__setattr__(wide_tag, "type_name", "Sample")
        object.__setattr__(wide_tag, "fields", (("n", 0), ("q", wide)))
        object.__setattr__(wide_tag, "_token", None)
        wide_result = encode_document(
            incoming("witness-sample.io", "1.0.0", wide_tag), self.registry,
        )
        self.assertEqual(wide_result.faults[0].class_name, "resource-limit")
        honest = encode_document(incoming(
            "witness-sample.io", "1.0.0",
            tagged("Sample", {"n": 2, "q": rational(6, 4)}),
        ), self.registry)
        self.assertEqual(honest.decode("utf-8"), oracle.W1)

    def test_constructors_and_forged_document(self):
        with self.assertRaises(TypeError):
            rational(True, 1)
        with self.assertRaises(ValueError):
            rational(1, 0)
        with self.assertRaises(TypeError):
            tagged("Sample", BadDict())
        with self.assertRaises(TypeError):
            encode_document(object.__new__(Document), self.registry)
        with self.assertRaises(TypeError):
            encode_document(object.__new__(Incoming), self.registry)
        forged = object.__new__(Document)
        object.__setattr__(forged, "_token", _OK)
        object.__setattr__(forged, "format", "machine_exchange")
        object.__setattr__(forged, "format_version", "1.0.0")
        object.__setattr__(forged, "schema", "witness-sample.io")
        object.__setattr__(forged, "schema_version", "1.0.0")
        object.__setattr__(forged, "payload", tagged(
            "Sample", {"n": True, "q": rational(0)},
        ))
        object.__setattr__(forged, "provenance", None)
        object.__setattr__(forged, "canonical", oracle.W0.encode("utf-8"))
        indexed = take_registry(self.registry)
        object.__setattr__(forged, "_schema", indexed[0])
        result = encode_document(forged, self.registry)
        self.assertIs(type(result), Rejection)
        self.assertEqual(result.faults[0].class_name, "bool-for-integer")
        with self.assertRaises(TypeError):
            canonical_bytes(forged)
        kept = []
        fields = [("n", 1), ("q", rational(0))]
        tagged("Sample", fields)
        fields.append(("flag", True))
        self.assertEqual(kept, [])
        self.assertEqual(len(fields), 3)


class ValidationCorrections(unittest.TestCase):
    """Assignment 08A. The four reproduced defects and the same classes nearby."""

    def setUp(self):
        self.registry = _sample_registry()

    def _reject(self, value):
        result = encode_document(value, self.registry)
        self.assertIs(type(result), Rejection)
        self.assertNotIsInstance(result, (bytes, bytearray))
        result.error_bytes.decode("utf-8")
        result.csv_bytes.decode("utf-8")
        return result

    def test_typed_surrogate_value_and_key(self):
        note = tagged("Bundle", {"rows": [], "note": "\ud800"})
        value = self._reject(incoming("witness-bundle.io", "1.0.0", note))
        fault_row = value.faults[0]
        self.assertEqual(fault_row.class_name, "unpaired-surrogate")
        self.assertEqual(fault_row.kind, "invalid-json")
        self.assertEqual(fault_row.role, "value")
        self.assertEqual(fault_row.location, "/payload/note")
        self.assertEqual(fault_row.text, "\\ud800")
        self.assertNotIn("\ud800", value.error_bytes.decode("utf-8"))
        self.assertNotIn("\ud800", value.csv_bytes.decode("utf-8"))
        self.assertIn("\\ud800", value.csv_bytes.decode("utf-8"))
        low = tagged("Bundle", {"rows": [], "note": "\udfff"})
        low_result = self._reject(incoming("witness-bundle.io", "1.0.0", low))
        self.assertEqual(low_result.faults[0].text, "\\udfff")
        key = tagged("Bundle", {"rows": [], "\ud800": 1})
        keyed = self._reject(incoming("witness-bundle.io", "1.0.0", key))
        self.assertEqual(keyed.faults[0].class_name, "unpaired-surrogate")
        self.assertEqual(keyed.faults[0].role, "key")
        self.assertEqual(keyed.faults[0].location, "/payload")
        self.assertEqual(keyed.faults[0].text, "\\ud800")
        self.assertNotIn("\ud800", keyed.error_bytes.decode("utf-8"))
        label = tagged("Sample", {"n": 0, "q": rational(0), "label": "\ud800"})
        labeled = self._reject(incoming("witness-sample.io", "1.0.0", label))
        self.assertEqual(labeled.faults[0].location, "/payload/label")
        producer = provenance("\ud800", "1.0.0", "1.0.0", ())
        produced = self._reject(incoming(
            "witness-sample.io", "1.0.0",
            tagged("Sample", {"n": 0, "q": rational(0)}),
            producer,
        ))
        self.assertEqual(produced.faults[0].location, "/provenance/producer/component")
        face = encode_document(incoming(
            "witness-bundle.io", "1.0.0",
            tagged("Bundle", {"rows": [], "note": "\U0001f600"}),
        ), self.registry)
        self.assertIs(type(face), bytes)
        self.assertIn("\U0001f600".encode("utf-8"), face)
        self.assertEqual(decode_document(face, self.registry).payload.get("note"), "\U0001f600")

    def test_canonical_bytes_recheck_resources(self):
        accepted = decode_document(oracle.W0.encode(), self.registry)
        self.assertEqual(canonical_bytes(accepted), accepted.canonical)
        self.assertEqual(fingerprint(accepted), oracle.WITNESSES[0][2])
        document = decode_document(oracle.W0.encode(), self.registry)
        object.__setattr__(document, "payload", tagged("Sample", {
            "n": 10**100,
            "q": rational(0),
        }))
        object.__setattr__(document, "canonical", oracle.W0.replace(
            '"n":0', '"n":' + str(10**100),
        ).encode())
        with self.assertRaises(TypeError):
            canonical_bytes(document)
        with self.assertRaises(TypeError):
            fingerprint(document)
        self.assertEqual(
            fingerprint_of_bytes(oracle.W0.encode()),
            oracle.WITNESSES[0][2],
        )
        wide = object.__new__(Rational)
        object.__setattr__(wide, "numerator", 1)
        object.__setattr__(wide, "denominator", 10**100)
        object.__setattr__(wide, "_token", None)
        fraction = decode_document(oracle.W0.encode(), self.registry)
        planted = tagged("Sample", {"n": 0, "q": rational(0)})
        object.__setattr__(planted, "fields", (("n", 0), ("q", wide)))
        object.__setattr__(fraction, "payload", planted)
        object.__setattr__(
            fraction, "canonical",
            oracle.W0.replace('"q":"0"', '"q":"1/' + "1" + ("0" * 100) + '"').encode(),
        )
        with self.assertRaises(TypeError):
            canonical_bytes(fraction)
        with self.assertRaises(TypeError):
            fingerprint(fraction)
        deep = decode_document(oracle.nest_document(2).encode("utf-8"), self.registry)
        node = tagged("Nest", {})
        for _ in range(30):
            node = tagged("Nest", {"child": node})
        object.__setattr__(deep, "payload", node)
        object.__setattr__(deep, "canonical", oracle.nest_document(31).encode("utf-8"))
        with self.assertRaises(TypeError):
            canonical_bytes(deep)
        with self.assertRaises(TypeError):
            fingerprint(deep)
        expanded = decode_document(oracle.note_input(174736).encode("utf-8"), self.registry)
        object.__setattr__(expanded, "payload", tagged(
            "Bundle", {"rows": (), "note": "\n" * 174737},
        ))
        object.__setattr__(
            expanded, "canonical", oracle.note_canonical(174737).encode("utf-8"),
        )
        with self.assertRaises(TypeError):
            canonical_bytes(expanded)
        with self.assertRaises(TypeError):
            fingerprint(expanded)

    def test_incomplete_registry_before_admission(self):
        seen = []

        class Probe:
            def __len__(self):
                seen.append("read")
                return 0

        self.assertIs(
            type(decode_document(Probe(), [object.__new__(Schema)])),
            RegistryFault,
        )
        self.assertEqual(seen, [])
        blank = object.__new__(Field)
        obj = object.__new__(ObjectType)
        object.__setattr__(obj, "name", "Sample")
        object.__setattr__(obj, "fields", (blank,))
        entry = object.__new__(Schema)
        object.__setattr__(entry, "schema_id", "witness-sample.io")
        object.__setattr__(entry, "version", "1.0.0")
        object.__setattr__(entry, "root", "Sample")
        object.__setattr__(entry, "types", (obj,))
        self.assertIs(type(decode_document(Probe(), [entry])), RegistryFault)
        loop = object.__new__(ListType)
        object.__setattr__(loop, "item", loop)
        loop_field = object.__new__(Field)
        object.__setattr__(loop_field, "name", "n")
        object.__setattr__(loop_field, "presence", "required")
        object.__setattr__(loop_field, "type", loop)
        loop_type = object.__new__(ObjectType)
        object.__setattr__(loop_type, "name", "Sample")
        object.__setattr__(loop_type, "fields", (loop_field,))
        loop_schema = object.__new__(Schema)
        object.__setattr__(loop_schema, "schema_id", "witness-sample.io")
        object.__setattr__(loop_schema, "version", "1.0.0")
        object.__setattr__(loop_schema, "root", "Sample")
        object.__setattr__(loop_schema, "types", (loop_type,))
        self.assertIs(type(decode_document(Probe(), [loop_schema])), RegistryFault)
        left = object.__new__(ListType)
        right = object.__new__(ListType)
        object.__setattr__(left, "item", right)
        object.__setattr__(right, "item", left)
        pair_field = object.__new__(Field)
        object.__setattr__(pair_field, "name", "n")
        object.__setattr__(pair_field, "presence", "required")
        object.__setattr__(pair_field, "type", left)
        pair_type = object.__new__(ObjectType)
        object.__setattr__(pair_type, "name", "Sample")
        object.__setattr__(pair_type, "fields", (pair_field,))
        pair_schema = object.__new__(Schema)
        object.__setattr__(pair_schema, "schema_id", "witness-sample.io")
        object.__setattr__(pair_schema, "version", "1.0.0")
        object.__setattr__(pair_schema, "root", "Sample")
        object.__setattr__(pair_schema, "types", (pair_type,))
        self.assertIs(type(decode_document(Probe(), [pair_schema])), RegistryFault)
        missing_name = object.__new__(ObjectRef)
        name_field = object.__new__(Field)
        object.__setattr__(name_field, "name", "child")
        object.__setattr__(name_field, "presence", "optional")
        object.__setattr__(name_field, "type", missing_name)
        name_type = object.__new__(ObjectType)
        object.__setattr__(name_type, "name", "Nest")
        object.__setattr__(name_type, "fields", (name_field,))
        name_schema = object.__new__(Schema)
        object.__setattr__(name_schema, "schema_id", "witness-nest.io")
        object.__setattr__(name_schema, "version", "1.0.0")
        object.__setattr__(name_schema, "root", "Nest")
        object.__setattr__(name_schema, "types", (name_type,))
        self.assertIs(type(decode_document(Probe(), [name_schema])), RegistryFault)
        surrogate_name = schema(
            "witness-sample.io", "1.0.0", "Sample",
            [object_type("Sample", [field("\ud800", "required", scalar("INT"))])],
        )
        surrogate_enum = schema(
            "colors.example", "1.0.0", "Box",
            [object_type("Box", [field("tag", "required", enumeration(["red", "\ud800"]))])],
        )
        self.assertIs(type(decode_document(Probe(), [surrogate_name])), RegistryFault)
        self.assertIs(type(decode_document(Probe(), [surrogate_enum])), RegistryFault)
        self.assertEqual(seen, [])

    def test_duplicate_typed_fields_write_no_document(self):
        payload = tagged("Sample", {"n": 0, "q": rational(0)})
        planted = (("n", 0), ("n", 1), ("q", rational(0)))
        object.__setattr__(payload, "fields", planted)
        result = self._reject(incoming("witness-sample.io", "1.0.0", payload))
        self.assertEqual(payload.fields, planted)
        self.assertEqual(result.faults[0].class_name, "duplicate-key")
        self.assertEqual(result.faults[0].kind, "duplicate-key")
        self.assertEqual(result.faults[0].location, "/payload/n")
        self.assertEqual(result.faults[0].text, "n")
        self.assertIsNone(result.faults[0].line)
        self.assertNotIn(b'"n":1', result.error_bytes)
        row = tagged("Sample", {"n": 0, "q": rational(0)})
        object.__setattr__(row, "fields", planted)
        nested = self._reject(incoming(
            "witness-bundle.io", "1.0.0",
            tagged("Bundle", {"rows": [row]}),
        ))
        self.assertEqual(nested.faults[0].location, "/payload/rows/0/n")
        repeated_type = tagged("Sample", {"n": 0, "q": rational(0)})
        object.__setattr__(repeated_type, "fields", (
            ("n", 0), ("q", rational(0)), ("type", "Other"),
        ))
        typed = self._reject(incoming("witness-sample.io", "1.0.0", repeated_type))
        self.assertEqual(typed.faults[0].class_name, "duplicate-key")
        self.assertEqual(typed.faults[0].location, "/payload/type")
        huge = tagged("Sample", {"n": 0, "q": rational(0)})
        object.__setattr__(huge, "fields", (("n", 0), ("n", 10**100), ("q", rational(0))))
        limited = self._reject(incoming("witness-sample.io", "1.0.0", huge))
        self.assertEqual(limited.faults[0].class_name, "resource-limit")
        self.assertNotIn(b"1" + b"0" * 100, limited.error_bytes)
        forged = decode_document(oracle.W0.encode(), self.registry)
        object.__setattr__(forged, "payload", payload)
        object.__setattr__(forged, "canonical", oracle.W1.encode())
        with self.assertRaises(TypeError):
            canonical_bytes(forged)
        with self.assertRaises(TypeError):
            fingerprint(forged)


class RecordValidation(unittest.TestCase):
    """Assignment 08B. Envelope literals and incomplete records stay refused."""

    def setUp(self):
        self.registry = _sample_registry()

    def _accepted(self):
        document = decode_document(oracle.W0.encode(), self.registry)
        self.assertIs(type(document), Document)
        return document

    def test_forged_literals_are_refused(self):
        accepted = self._accepted()
        self.assertEqual(canonical_bytes(accepted), accepted.canonical)
        self.assertEqual(fingerprint(accepted), oracle.WITNESSES[0][2])
        for attribute, planted in (
            ("format", "bogus"),
            ("format_version", "9.0.0"),
        ):
            document = self._accepted()
            object.__setattr__(document, attribute, planted)
            with self.assertRaises(TypeError):
                canonical_bytes(document)
            with self.assertRaises(TypeError):
                fingerprint(document)
            encoded = encode_document(document, self.registry)
            self.assertIs(type(encoded), Rejection)
            self.assertNotIsInstance(encoded, (bytes, bytearray))
            self.assertEqual(encoded.faults[0].class_name, "format-mismatch")
            self.assertEqual(encoded.faults[0].location, "/" + attribute)
            self.assertEqual(encoded.faults[0].text, planted)
        both = self._accepted()
        object.__setattr__(both, "format", "bogus")
        object.__setattr__(both, "format_version", "9.0.0")
        paired = encode_document(both, self.registry)
        self.assertEqual(
            [item.location for item in paired.faults],
            ["/format", "/format_version"],
        )
        numeric = self._accepted()
        object.__setattr__(numeric, "format", 1)
        numbered = encode_document(numeric, self.registry)
        self.assertEqual(numbered.faults[0].class_name, "wrong-type")
        self.assertEqual(numbered.faults[0].location, "/format")
        surrogate = self._accepted()
        object.__setattr__(surrogate, "format", "\ud800")
        escaped = encode_document(surrogate, self.registry)
        self.assertEqual(escaped.faults[0].class_name, "unpaired-surrogate")
        self.assertEqual(escaped.faults[0].text, "\\ud800")
        self.assertNotIn("\ud800", escaped.error_bytes.decode("utf-8"))
        self.assertNotIn("\ud800", escaped.csv_bytes.decode("utf-8"))

    def test_incomplete_records_do_not_raise_attribute_error(self):
        document = self._accepted()
        object.__setattr__(document, "_schema", object.__new__(Schema))
        with self.assertRaises(TypeError):
            canonical_bytes(document)
        with self.assertRaises(TypeError):
            fingerprint(document)
        with self.assertRaises(TypeError):
            encode_document(document, self.registry)
        unindexed = self._accepted()
        object.__setattr__(unindexed, "_schema", self.registry[0])
        with self.assertRaises(TypeError):
            canonical_bytes(unindexed)
        for attribute in ("payload", "schema_id", "schema_version", "provenance"):
            value = incoming(
                "witness-sample.io", "1.0.0",
                tagged("Sample", {"n": 0, "q": rational(0)}),
            )
            object.__delattr__(value, attribute)
            with self.assertRaises(TypeError):
                encode_document(value, self.registry)
        broken = self._accepted()
        object.__delattr__(broken, "format")
        with self.assertRaises(TypeError):
            canonical_bytes(broken)
        with self.assertRaises(TypeError):
            encode_document(broken, self.registry)
        payload = tagged("Sample", {"n": 0, "q": rational(0)})
        object.__delattr__(payload, "type_name")
        typed = encode_document(
            incoming("witness-sample.io", "1.0.0", payload), self.registry,
        )
        self.assertIs(type(typed), Rejection)
        producer = provenance("witness", "1.0.0", "1.0.0", ())
        object.__delattr__(producer, "component")
        produced = encode_document(incoming(
            "witness-sample.io", "1.0.0",
            tagged("Sample", {"n": 0, "q": rational(0)}),
            producer,
        ), self.registry)
        self.assertIs(type(produced), Rejection)
        self.assertEqual(produced.faults[0].class_name, "wrong-type")


class RecordValidationMatrix(unittest.TestCase):
    """Assignment 08B. One matrix for every public record, not one field at a time."""

    def setUp(self):
        self.registry = _sample_registry()

    def _document(self):
        document = decode_document(oracle.W0.encode(), self.registry)
        self.assertIs(type(document), Document)
        return document

    def _type_error(self, func):
        with self.assertRaises(TypeError):
            func()

    def test_validation_matrix(self):
        accepted = self._document()
        expected = accepted.canonical
        self.assertEqual(canonical_bytes(accepted), expected)
        self.assertEqual(encode_document(accepted, self.registry), expected)
        self.assertEqual(fingerprint(accepted), oracle.WITNESSES[0][2])

        for name in (
            "format", "format_version", "schema", "schema_version",
            "payload", "provenance", "canonical", "_schema",
        ):
            document = self._document()
            object.__delattr__(document, name)
            self._type_error(lambda document=document: canonical_bytes(document))
            self._type_error(lambda document=document: fingerprint(document))
            self._type_error(lambda document=document: encode_document(document, self.registry))

        for name in ("schema_id", "schema_version", "payload", "provenance"):
            value = incoming(
                "witness-sample.io", "1.0.0",
                tagged("Sample", {"n": 0, "q": rational(0)}),
            )
            object.__delattr__(value, name)
            self._type_error(lambda value=value: encode_document(value, self.registry))

        for name in (
            "class_name", "location", "line", "column", "text",
            "message", "role", "kind", "category", "_token",
        ):
            item = fault("wrong-type", "/payload", text="x")
            object.__delattr__(item, name)
            self._type_error(lambda item=item: rejection_package((item,)))

        alien = fault("wrong-type", "/payload", text="x")
        object.__setattr__(alien, "kind", "not-a-kind")
        self._type_error(lambda: rejection_package((alien,)))
        renamed = fault("wrong-type", "/payload", text="x")
        object.__setattr__(renamed, "class_name", "nope")
        self._type_error(lambda: rejection_package((renamed,)))
        surrogate = fault("wrong-type", "/payload", text="x")
        object.__setattr__(surrogate, "text", "\ud800")
        self._type_error(lambda: rejection_package((surrogate,)))
        packed = rejection_package((fault("wrong-type", "/payload", text="x"),))
        self.assertIs(type(packed), Rejection)
        self.assertEqual(packed.faults[0].kind, "wrong-type")

        broken = self._document()
        object.__delattr__(broken._schema.types[0], "fields")
        self._type_error(lambda: canonical_bytes(broken))
        self._type_error(lambda: fingerprint(broken))
        self._type_error(lambda: encode_document(broken, self.registry))

        cycled = self._document()
        loop = object.__new__(ListType)
        object.__setattr__(loop, "item", loop)
        object.__setattr__(cycled._schema.types[0].fields[0], "type", loop)
        self._type_error(lambda: canonical_bytes(cycled))
        self._type_error(lambda: encode_document(cycled, self.registry))

        mismatched = self._document()
        object.__setattr__(mismatched, "canonical", b"{}")
        self._type_error(lambda: canonical_bytes(mismatched))
        self._type_error(lambda: fingerprint(mismatched))
        encoded = encode_document(mismatched, self.registry)
        self.assertEqual(encoded, expected)
        self.assertNotEqual(encoded, b"{}")

        forged = self._document()
        object.__setattr__(forged, "format", "bogus")
        object.__setattr__(forged, "format_version", "9.0.0")
        refused = encode_document(forged, self.registry)
        self.assertIs(type(refused), Rejection)
        self.assertEqual(
            [item.location for item in refused.faults],
            ["/format", "/format_version"],
        )
        self._type_error(lambda: canonical_bytes(forged))

        payload = tagged("Sample", {"n": 0, "q": rational(0)})
        object.__delattr__(payload, "type_name")
        nested = self._document()
        object.__setattr__(nested, "payload", payload)
        self._type_error(lambda: canonical_bytes(nested))
        missing_name = encode_document(nested, self.registry)
        self.assertIs(type(missing_name), Rejection)
        self.assertEqual(missing_name.faults[0].class_name, "wrong-type")

        ratio = object.__new__(Rational)
        object.__setattr__(ratio, "numerator", 6)
        object.__setattr__(ratio, "denominator", 4)
        planted = tagged("Sample", {"n": 0, "q": rational(0)})
        object.__setattr__(planted, "fields", (("n", 0), ("q", ratio)))
        unreduced = encode_document(
            incoming("witness-sample.io", "1.0.0", planted), self.registry,
        )
        self.assertEqual(unreduced.faults[0].class_name, "noncanonical-fraction")
        self.assertNotIsInstance(unreduced, (bytes, bytearray))

        duplicated = tagged("Sample", {"n": 0, "q": rational(0)})
        object.__setattr__(duplicated, "fields", (("n", 0), ("n", 1), ("q", rational(0))))
        repeated = encode_document(
            incoming("witness-sample.io", "1.0.0", duplicated), self.registry,
        )
        self.assertEqual(repeated.faults[0].class_name, "duplicate-key")

        huge = encode_document(incoming(
            "witness-sample.io", "1.0.0",
            tagged("Sample", {"n": 10**100, "q": rational(0)}),
        ), self.registry)
        self.assertEqual(huge.faults[0].class_name, "resource-limit")
        self.assertNotIn(b"1" + b"0" * 100, huge.error_bytes)

        for name in ("line", "column"):
            for bad in (0, -1, 10**100, 10**5000):
                self._type_error(lambda name=name, bad=bad: fault(
                    "wrong-type", "/payload", **{name: bad},
                ))
                item = fault("wrong-type", "/payload", line=1, column=1)
                object.__setattr__(item, name, bad)
                self._type_error(lambda item=item: rejection_package((item,)))
        within = rejection_package((
            fault("wrong-type", "/payload", line=10**99, column=1),
        ))
        self.assertIs(type(within), Rejection)
        within_column = rejection_package((
            fault("wrong-type", "/payload", line=1, column=10**99),
        ))
        self.assertIs(type(within_column), Rejection)
        absent = rejection_package((fault("wrong-type", "/payload"),))
        self.assertIs(type(absent), Rejection)
        self.assertIsNone(absent.faults[0].line)
        self.assertIsNone(absent.faults[0].column)

        listed = self._document()
        object.__setattr__(
            listed.payload, "fields", list(listed.payload.fields),
        )
        self._type_error(lambda: canonical_bytes(listed))
        self._type_error(lambda: fingerprint(listed))
        self._type_error(lambda: encode_document(listed, self.registry))

        row = tagged("Sample", {"n": 0, "q": rational(0)})
        bundle = tagged("Bundle", {"rows": (row,)})
        object.__setattr__(bundle, "fields", (("rows", [row]),))
        self._type_error(lambda: encode_document(incoming(
            "witness-bundle.io", "1.0.0", bundle,
        ), self.registry))
        nested_row = tagged("Sample", {"n": 0, "q": rational(0)})
        object.__setattr__(nested_row, "fields", list(nested_row.fields))
        nested_bundle = tagged("Bundle", {"rows": (nested_row,)})
        self._type_error(lambda: encode_document(incoming(
            "witness-bundle.io", "1.0.0", nested_bundle,
        ), self.registry))

        producer = provenance(
            "witness", "1.0.0", "1.0.0",
            [input_item(
                "input.json",
                "9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3",
            )],
        )
        self.assertIs(type(producer.inputs), tuple)
        object.__setattr__(producer, "inputs", list(producer.inputs))
        self._type_error(lambda: encode_document(incoming(
            "witness-sample.io", "1.0.0",
            tagged("Sample", {"n": 0, "q": rational(0)}),
            producer,
        ), self.registry))

        copied = tagged("Sample", [("n", 0), ("q", rational(0))])
        self.assertIs(type(copied.fields), tuple)
        copied_bytes = encode_document(incoming(
            "witness-sample.io", "1.0.0", copied,
        ), self.registry)
        self.assertEqual(copied_bytes, expected)

        cycle = tagged("Nest", {})
        object.__setattr__(cycle, "fields", (("child", cycle),))
        cycled = encode_document(
            incoming("witness-nest.io", "1.0.0", cycle), self.registry,
        )
        self.assertIs(type(cycled), Rejection)
        self.assertEqual(cycled.faults[0].class_name, "resource-limit")


class BadDict(dict):
    pass


if __name__ == "__main__":
    unittest.main()
