"""Library wrapper tests for Assignment 20.

Expected witness bytes are the approved files. They are not regenerated
from wrapper output. A passing test is not a proof.
"""

from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import patch

from machine_exchange import (
    Document,
    decode_document,
    encode_document,
    incoming,
    tagged,
)
from machine_sorter import check, generate
from machine_sorter.container import read_rules
from machine_sorter.generate import registry_for
from project01_ordered_units.wrapper import (
    APPROVED_PINS,
    LOCAL_MARKER,
    NormalizationContext,
    TrustedPin,
    WrapperOutcome,
    conservative_result_bytes,
    count_within_limit,
    cuts_within_limit,
    wrap,
)

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "project01_ordered_units" / "integration_design"
DATA = DESIGN / "data"
WITNESS = DESIGN / "witnesses"
CONTEXT = NormalizationContext(LOCAL_MARKER)

WITNESS_CASES = (
    ("count_n1", "count", 1),
    ("count_n6", "count", 6),
    ("describe_n4_cut2", "describe", 4),
    ("describe_comp_31", "describe", 4),
    ("equal_n6", "equal-partitions", 6),
    ("equal_n4_d3", "equal-partitions", 4),
    ("refine_n4", "refine", 4),
    ("joinmeet_n12", "join-meet", 12),
)


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_pin(n: int) -> TrustedPin:
    rule_set = "p01.n" + str(n)
    rules = (DATA / (rule_set + ".rules.json")).read_bytes()
    architecture = (DATA / (rule_set + ".architecture.json")).read_bytes()
    approved = APPROVED_PINS[rule_set]
    return TrustedPin(
        rule_set,
        n,
        rules,
        architecture,
        approved["rules_sha256"],
        approved["architecture_sha256"],
    )


def registries_for(n: int):
    pin = load_pin(n)
    report = check(pin.rules_bytes, pin.architecture_bytes)
    if not report.passed:
        raise AssertionError("CHECK failed for n=" + str(n))
    return generate(read_rules(pin.rules_bytes))


def encode_request(n: int, bundle: str, fields: dict) -> bytes:
    registries = registries_for(n)
    encoded = encode_document(
        incoming("project01.io", "1.0.0", typed_payload(bundle, fields)),
        registry_for(registries, bundle),
    )
    if type(encoded) is not bytes:
        raise AssertionError("request encode failed " + repr(encoded))
    return encoded


def typed_payload(bundle, fields):
    table_types = {
        "chains": "Chain",
        "compositions": "Composition",
        "pairs": "ChainPair",
        "sources": "SourceRef",
    }
    body = {}
    for name, value in fields.items():
        if name in table_types:
            body[name] = [tagged(table_types[name], row) for row in value]
        else:
            body[name] = value
    return tagged(bundle, body)


def call(command, request, n):
    return wrap(command, request, load_pin(n), CONTEXT)


class WrapperWitnessTests(unittest.TestCase):
    def test_eight_source_free_witnesses_match_byte_for_byte(self):
        identities = json.loads((WITNESS / "IDENTITIES.json").read_text(encoding="utf-8"))
        self.assertEqual(
            sha256((WITNESS / "IDENTITIES.json").read_bytes()),
            "2fc609a6601b844a88b1c5342e29f34223fddb7e0f0438a247770ce8ce39d0fd",
        )
        for stem, command, n in WITNESS_CASES:
            request = (WITNESS / (stem + ".request.json")).read_bytes()
            expected = (WITNESS / (stem + ".result.json")).read_bytes()
            outcome = call(command, request, n)
            self.assertEqual(outcome.status, "success", stem)
            self.assertEqual(outcome.result_bytes, expected, stem)
            self.assertIsNone(outcome.error_bytes)
            self.assertNotIn(b'"sources"', outcome.result_bytes)
            self.assertIn(fingerprint_line(request), outcome.result_bytes)
            self.assertNotIn(LOCAL_MARKER.encode("ascii"), outcome.result_bytes)

    def test_all_four_pins_and_supplementary_commands(self):
        for n, partitions, equal_count in ((1, 1, 1), (4, 8, 3), (6, 32, 4), (12, 2048, 6)):
            request = encode_request(n, "CountRequest", {"n": n})
            outcome = call("count", request, n)
            self.assertEqual(outcome.status, "success", n)
            payload = json.loads(outcome.result_bytes)["payload"]["counts"][0]
            self.assertEqual(payload["n"], n)
            self.assertEqual(payload["partitions"], partitions)
            self.assertEqual(payload["equal_partitions"], equal_count)

        describe_cuts = encode_request(4, "DescribeRequest", {
            "chains": [{"chain_id": "c.4.2", "n": 4, "cuts": [2]}],
        })
        described = call("describe", describe_cuts, 4)
        self.assertEqual(described.status, "success")
        self.assertEqual(
            json.loads(described.result_bytes)["payload"]["properties"][0]["composition"],
            [2, 2],
        )

        describe_comp = encode_request(4, "DescribeRequest", {
            "compositions": [{"chain_id": "c.4.31", "parts": [3, 1]}],
        })
        composed = call("describe", describe_comp, 4)
        self.assertEqual(composed.status, "success")
        self.assertFalse(json.loads(composed.result_bytes)["payload"]["properties"][0]["is_equal"])

        omitted = call("equal-partitions", encode_request(6, "EqualPartitionsRequest", {"n": 6}), 6)
        self.assertEqual(omitted.status, "success")
        ids = [row["chain_id"] for row in json.loads(omitted.result_bytes)["payload"]["chains"]]
        self.assertEqual(ids, ["eq.6.1", "eq.6.2", "eq.6.3", "eq.6.6"])

        divisor = call(
            "equal-partitions",
            encode_request(4, "EqualPartitionsRequest", {"n": 4, "d": 2}),
            4,
        )
        self.assertEqual(divisor.status, "success")
        self.assertEqual(
            json.loads(divisor.result_bytes)["payload"]["chains"][0]["cuts"],
            [2],
        )

        nondivisor = call(
            "equal-partitions",
            encode_request(4, "EqualPartitionsRequest", {"n": 4, "d": 3}),
            4,
        )
        self.assertEqual(nondivisor.status, "success")
        absence = json.loads(nondivisor.result_bytes)["payload"]["absences"][0]
        self.assertEqual(absence["reason"], "d does not divide n")

        refine = call(
            "refine",
            encode_request(4, "RefineRequest", {
                "chains": [
                    {"chain_id": "a.fine", "n": 4, "cuts": [1, 2, 3]},
                    {"chain_id": "b.coarse", "n": 4, "cuts": [2]},
                ],
                "pairs": [{"pair_id": "p1", "a_chain_id": "a.fine", "b_chain_id": "b.coarse"}],
            }),
            4,
        )
        row = json.loads(refine.result_bytes)["payload"]["refinements"][0]
        self.assertTrue(row["a_refines_b"])
        self.assertFalse(row["b_refines_a"])

        reverse = call(
            "refine",
            encode_request(4, "RefineRequest", {
                "chains": [
                    {"chain_id": "a.fine", "n": 4, "cuts": [1, 2, 3]},
                    {"chain_id": "b.coarse", "n": 4, "cuts": [2]},
                ],
                "pairs": [{"pair_id": "p1", "a_chain_id": "b.coarse", "b_chain_id": "a.fine"}],
            }),
            4,
        )
        reverse_row = json.loads(reverse.result_bytes)["payload"]["refinements"][0]
        self.assertFalse(reverse_row["a_refines_b"])
        self.assertTrue(reverse_row["b_refines_a"])

        joined = call(
            "join-meet",
            encode_request(12, "JoinMeetRequest", {
                "chains": [
                    {"chain_id": "k3", "n": 12, "cuts": [3, 6, 9]},
                    {"chain_id": "k4", "n": 12, "cuts": [4, 8]},
                ],
                "pairs": [{"pair_id": "p12", "a_chain_id": "k4", "b_chain_id": "k3"}],
            }),
            12,
        )
        payload = json.loads(joined.result_bytes)["payload"]
        cuts = {row["chain_id"]: row["cuts"] for row in payload["chains"]}
        self.assertEqual(cuts["join.p12"], [3, 4, 6, 8, 9])
        self.assertEqual(cuts["meet.p12"], [])


def fingerprint_line(request: bytes) -> bytes:
    return sha256(request).encode("ascii")


class WrapperNegativeTests(unittest.TestCase):
    def assert_input(self, outcome, fragment=None):
        self.assertIsInstance(outcome, WrapperOutcome)
        self.assertEqual(outcome.status, "input-refusal")
        self.assertIsNone(outcome.result_bytes)
        self.assertIsNotNone(outcome.error_bytes)
        self.assertIsNotNone(outcome.csv_bytes)
        if fragment is not None:
            self.assertIn(fragment, outcome.error_bytes)

    def assert_internal(self, outcome):
        self.assertEqual(outcome.status, "internal-failure")
        self.assertIsNone(outcome.result_bytes)

    def test_malformed_json_and_scalar_types(self):
        pin = load_pin(6)
        self.assert_input(wrap("count", b"{", pin, CONTEXT))
        self.assert_input(wrap("count", b'{"n":6.0}', pin, CONTEXT))
        float_request = (
            b'{"format":"machine_exchange","format_version":"1.0.0",'
            b'"payload":{"n":6.0,"type":"CountRequest"},'
            b'"schema":"project01.io","schema_version":"1.0.0"}'
        )
        self.assert_input(wrap("count", float_request, pin, CONTEXT))
        bool_request = (
            b'{"format":"machine_exchange","format_version":"1.0.0",'
            b'"payload":{"n":true,"type":"CountRequest"},'
            b'"schema":"project01.io","schema_version":"1.0.0"}'
        )
        self.assert_input(wrap("count", bool_request, pin, CONTEXT))
        null_request = (
            b'{"format":"machine_exchange","format_version":"1.0.0",'
            b'"payload":{"n":null,"type":"CountRequest"},'
            b'"schema":"project01.io","schema_version":"1.0.0"}'
        )
        self.assert_input(wrap("count", null_request, pin, CONTEXT))

    def test_unknown_command_and_wrong_bundle(self):
        request = (WITNESS / "count_n6.request.json").read_bytes()
        self.assert_input(wrap("no-such", request, load_pin(6), CONTEXT), b"unknown command")
        self.assert_input(call("describe", request, 6))

    def test_duplicate_row_cut_and_range(self):
        duplicate = encode_request(4, "DescribeRequest", {
            "chains": [
                {"chain_id": "c.4.2", "n": 4, "cuts": [2]},
                {"chain_id": "c.4.2", "n": 4, "cuts": [1]},
            ],
        })
        self.assert_input(call("describe", duplicate, 4))
        repeated = encode_request(4, "DescribeRequest", {
            "chains": [{"chain_id": "c.4.2", "n": 4, "cuts": [1, 1]}],
        })
        self.assert_input(call("describe", repeated, 4))
        out_of_range = encode_request(4, "DescribeRequest", {
            "chains": [{"chain_id": "c.4.2", "n": 4, "cuts": [0]}],
        })
        self.assert_input(call("describe", out_of_range, 4))
        high = encode_request(4, "DescribeRequest", {
            "chains": [{"chain_id": "c.4.2", "n": 4, "cuts": [4]}],
        })
        self.assert_input(call("describe", high, 4))

    def test_bad_n_d_and_describe_xor(self):
        n_zero = (
            b'{"format":"machine_exchange","format_version":"1.0.0",'
            b'"payload":{"n":0,"type":"CountRequest"},'
            b'"schema":"project01.io","schema_version":"1.0.0"}'
        )
        self.assert_input(call("count", n_zero, 6))
        d_zero = (
            b'{"format":"machine_exchange","format_version":"1.0.0",'
            b'"payload":{"d":0,"n":4,"type":"EqualPartitionsRequest"},'
            b'"schema":"project01.io","schema_version":"1.0.0"}'
        )
        self.assert_input(call("equal-partitions", d_zero, 4))
        both = encode_request(4, "DescribeRequest", {
            "chains": [{"chain_id": "c.4.2", "n": 4, "cuts": [2]}],
            "compositions": [{"chain_id": "c.4.31", "parts": [3, 1]}],
        })
        self.assert_input(call("describe", both, 4), b"exactly one")
        both_empty = encode_request(4, "DescribeRequest", {
            "chains": [{"chain_id": "c.4.2", "n": 4, "cuts": [2]}],
            "compositions": [],
        })
        self.assert_input(call("describe", both_empty, 4))
        neither = encode_request(4, "DescribeRequest", {})
        self.assert_input(call("describe", neither, 4))
        empty = encode_request(4, "DescribeRequest", {"chains": []})
        self.assert_input(call("describe", empty, 4))

    def test_composition_sum_missing_fk_and_mixed_n(self):
        mismatch = encode_request(4, "DescribeRequest", {
            "compositions": [{"chain_id": "c.bad", "parts": [2, 1]}],
        })
        self.assert_input(call("describe", mismatch, 4), b"unsupported trusted-container scope")
        missing = encode_request(4, "RefineRequest", {
            "chains": [{"chain_id": "a.fine", "n": 4, "cuts": [1, 2, 3]}],
            "pairs": [{"pair_id": "p1", "a_chain_id": "a.fine", "b_chain_id": "missing"}],
        })
        self.assert_input(call("refine", missing, 4))
        mixed = encode_request(4, "DescribeRequest", {
            "chains": [
                {"chain_id": "a", "n": 4, "cuts": [2]},
                {"chain_id": "b", "n": 6, "cuts": [3]},
            ],
        })
        self.assert_input(call("describe", mixed, 4))

    def test_long_derived_id_and_collision(self):
        pair_id = "p" * 60
        long_id = encode_request(12, "JoinMeetRequest", {
            "chains": [
                {"chain_id": "k3", "n": 12, "cuts": [3, 6, 9]},
                {"chain_id": "k4", "n": 12, "cuts": [4, 8]},
            ],
            "pairs": [{"pair_id": pair_id, "a_chain_id": "k4", "b_chain_id": "k3"}],
        })
        self.assert_input(call("join-meet", long_id, 12), b"64 characters")
        collision = encode_request(12, "JoinMeetRequest", {
            "chains": [
                {"chain_id": "join.p12", "n": 12, "cuts": [3, 6, 9]},
                {"chain_id": "k4", "n": 12, "cuts": [4, 8]},
            ],
            "pairs": [{"pair_id": "p12", "a_chain_id": "k4", "b_chain_id": "join.p12"}],
        })
        self.assert_input(call("join-meet", collision, 12), b"collides")

    def test_no_source_original_and_forged_witness(self):
        original = (WITNESS / "joinmeet_n12_src.request.json").read_bytes()
        self.assert_input(call("join-meet", original, 12), b"no-source")
        forged = original.replace(
            b"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
            b"0000000000000000000000000000000000000000000000000000000000000000",
        ).replace(b'"text":"k3"', b'"text":"not-in-request"', 1)
        self.assert_input(call("join-meet", forged, 12))

    def test_empty_optional_sources_are_admitted(self):
        request = encode_request(6, "CountRequest", {"n": 6, "sources": []})
        outcome = call("count", request, 6)
        self.assertEqual(outcome.status, "success")
        self.assertNotIn(b'"sources"', outcome.result_bytes)

    def test_wrong_digest_architecture_and_fifth_pin(self):
        pin = load_pin(6)
        request = (WITNESS / "count_n6.request.json").read_bytes()
        bad_digest = TrustedPin(
            pin.rule_set, pin.declared_n, pin.rules_bytes, pin.architecture_bytes,
            "0" * 64, pin.architecture_sha256,
        )
        self.assert_internal(wrap("count", request, bad_digest, CONTEXT))
        other = load_pin(4)
        swapped = TrustedPin(
            pin.rule_set, pin.declared_n, pin.rules_bytes, other.architecture_bytes,
            pin.rules_sha256, other.architecture_sha256,
        )
        self.assert_internal(wrap("count", request, swapped, CONTEXT))
        fifth = TrustedPin(
            "p01.n5", 5, pin.rules_bytes, pin.architecture_bytes,
            pin.rules_sha256, pin.architecture_sha256,
        )
        self.assert_internal(wrap("count", request, fifth, CONTEXT))

    def test_local_marker_is_not_provenance(self):
        outcome = call("count", (WITNESS / "count_n6.request.json").read_bytes(), 6)
        self.assertEqual(outcome.status, "success")
        document = json.loads(outcome.result_bytes)
        self.assertEqual(document["provenance"]["producer"]["component"], "P01")
        self.assertNotIn("run_id", document["provenance"])
        self.assertNotIn(LOCAL_MARKER, outcome.result_bytes.decode("utf-8"))

    def test_unpinned_333_and_334_under_production_pins(self):
        request_333 = encode_request(6, "CountRequest", {"n": 333})
        request_334 = encode_request(6, "CountRequest", {"n": 334})
        self.assert_input(call("count", request_333, 6), b"unsupported trusted-container scope")
        self.assert_input(call("count", request_334, 6), b"unsupported trusted-container scope")

    def test_test_only_numeric_preflight_limits(self):
        # Labeled test-only numeric checks. No huge core call. Not a production pin.
        self.assertTrue(count_within_limit(333, 333))
        self.assertFalse(count_within_limit(334, 333))
        self.assertTrue(cuts_within_limit(10001, 1, 10000))
        self.assertFalse(cuts_within_limit(10002, 1, 10000))
        fifth = TrustedPin(
            "p01.n333", 333, load_pin(6).rules_bytes, load_pin(6).architecture_bytes,
            load_pin(6).rules_sha256, load_pin(6).architecture_sha256,
        )
        request = (WITNESS / "count_n6.request.json").read_bytes()
        self.assert_internal(wrap("count", request, fifth, CONTEXT))

    def test_byte_cap_refusal_without_huge_allocation(self):
        request = (WITNESS / "count_n6.request.json").read_bytes()
        with patch("project01_ordered_units.wrapper.RESULT_BYTE_LIMIT", 100):
            outcome = call("count", request, 6)
        self.assert_internal(outcome)
        self.assertNotIn(b"CountResult", outcome.error_bytes or b"")

    def test_complete_preflight_makes_no_core_call_on_malformed_later_row(self):
        request = encode_request(4, "DescribeRequest", {
            "chains": [
                {"chain_id": "good", "n": 4, "cuts": [2]},
                {"chain_id": "bad", "n": 4, "cuts": [0]},
            ],
        })
        with patch("project01_ordered_units.wrapper.describe") as described, patch(
            "project01_ordered_units.wrapper.chain_from_cuts"
        ) as cuts:
            outcome = call("describe", request, 4)
        self.assert_input(outcome)
        described.assert_not_called()
        cuts.assert_not_called()

    def test_malformed_input_does_not_call_count_core(self):
        request = (
            b'{"format":"machine_exchange","format_version":"1.0.0",'
            b'"payload":{"n":0,"type":"CountRequest"},'
            b'"schema":"project01.io","schema_version":"1.0.0"}'
        )
        with patch("project01_ordered_units.wrapper.partition_count") as partitions, patch(
            "project01_ordered_units.wrapper.equal_partition_count"
        ) as equal_count:
            outcome = call("count", request, 6)
        self.assert_input(outcome)
        partitions.assert_not_called()
        equal_count.assert_not_called()

    def test_empty_composition_and_zero_part(self):
        empty_parts = (
            b'{"format":"machine_exchange","format_version":"1.0.0",'
            b'"payload":{"compositions":[{"chain_id":"c.bad","parts":[],"type":"Composition"}],'
            b'"type":"DescribeRequest"},"schema":"project01.io","schema_version":"1.0.0"}'
        )
        self.assert_input(call("describe", empty_parts, 4))
        zero_part = (
            b'{"format":"machine_exchange","format_version":"1.0.0",'
            b'"payload":{"compositions":[{"chain_id":"c.bad","parts":[0],"type":"Composition"}],'
            b'"type":"DescribeRequest"},"schema":"project01.io","schema_version":"1.0.0"}'
        )
        self.assert_input(call("describe", zero_part, 4))

    def test_hundred_and_one_digit_integer_is_input_refusal(self):
        digits = b"1" * 101
        request = (
            b'{"format":"machine_exchange","format_version":"1.0.0",'
            b'"payload":{"n":' + digits + b',"type":"CountRequest"},'
            b'"schema":"project01.io","schema_version":"1.0.0"}'
        )
        self.assert_input(call("count", request, 6))

    def test_check_failure_injection_is_internal(self):
        request = (WITNESS / "count_n6.request.json").read_bytes()
        with patch("project01_ordered_units.wrapper.check", return_value="not-report"):
            outcome = call("count", request, 6)
        self.assert_internal(outcome)

    def test_fault_injection_tag_and_sort_are_labeled_test_only(self):
        request = (WITNESS / "count_n6.request.json").read_bytes()
        with patch("project01_ordered_units.wrapper.tag", return_value="not-bytes"):
            outcome = call("count", request, 6)
        self.assert_internal(outcome)
        with patch("project01_ordered_units.wrapper.sort", return_value="not-outcome"):
            outcome = call("count", request, 6)
        self.assert_internal(outcome)

    def test_result_encode_rejection_is_internal(self):
        request = (WITNESS / "count_n6.request.json").read_bytes()

        def broken_encode(value, registry):
            encoded = encode_document(value, registry)
            if type(encoded) is bytes and b"CountResult" in encoded and b"provenance" in encoded:
                return decode_document(b"{", registry)
            return encoded

        with patch("project01_ordered_units.wrapper.encode_document", side_effect=broken_encode):
            outcome = call("count", request, 6)
        self.assert_internal(outcome)
        self.assertIsNone(outcome.result_bytes)

    def test_conservative_estimate_is_finite_for_witnesses(self):
        payload = {"n": 6}
        self.assertLess(conservative_result_bytes("count", payload, 6), 1048576)


if __name__ == "__main__":
    unittest.main()
