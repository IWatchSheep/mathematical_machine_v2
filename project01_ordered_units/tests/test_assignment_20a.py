"""Assignment 20A wrapper-boundary tests.

These tests cover the reproduced W20-01 through W20-04 defects.
Fault injection is labeled and stays inside the tests.
A passing test is not a proof.
"""

from __future__ import annotations

import json
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

from machine_sorter.sort import SortOutcome
from machine_sorter.support import RejectionRow
from project01_ordered_units.tests.test_wrapper import (
    CONTEXT,
    WITNESS,
    call,
    encode_request,
    load_pin,
)
from project01_ordered_units.wrapper import (
    APPROVED_PINS,
    LOCAL_MARKER,
    NormalizationContext,
    TrustedPin,
    WrapperOutcome,
    conservative_result_bytes,
    wrap,
)

ROOT = Path(__file__).resolve().parents[2]


def long_id(index: int) -> str:
    return f"{index:03d}" + "x" * 61


class TestTrustedPinFields(unittest.TestCase):
    def assert_internal(self, outcome):
        self.assertIsInstance(outcome, WrapperOutcome)
        self.assertEqual(outcome.status, "internal-failure")
        self.assertIsNone(outcome.result_bytes)

    def test_bool_and_float_declared_n_are_internal(self):
        pin = load_pin(1)
        request = (WITNESS / "count_n1.request.json").read_bytes()
        with patch("project01_ordered_units.wrapper.partition_count") as partitions:
            self.assert_internal(wrap("count", request, replace(pin, declared_n=True), CONTEXT))
            self.assert_internal(wrap("count", request, replace(pin, declared_n=1.0), CONTEXT))
        partitions.assert_not_called()

    def test_unhashable_rule_set_and_non_bytes_rules_are_internal(self):
        pin = load_pin(1)
        request = (WITNESS / "count_n1.request.json").read_bytes()
        self.assert_internal(wrap("count", request, replace(pin, rule_set=[]), CONTEXT))
        self.assert_internal(wrap("count", request, replace(pin, rules_bytes="invalid"), CONTEXT))

    def test_wrong_digest_type_bytearray_and_missing_fields_are_internal(self):
        pin = load_pin(1)
        request = (WITNESS / "count_n1.request.json").read_bytes()
        self.assert_internal(wrap("count", request, replace(pin, rules_sha256=b"0" * 64), CONTEXT))
        self.assert_internal(
            wrap("count", request, replace(pin, rules_bytes=bytearray(pin.rules_bytes)), CONTEXT)
        )
        missing = object.__new__(TrustedPin)
        self.assert_internal(wrap("count", request, missing, CONTEXT))

    def test_invalid_normalization_and_missing_run_id_are_internal(self):
        pin = load_pin(1)
        request = (WITNESS / "count_n1.request.json").read_bytes()
        self.assert_internal(wrap("count", request, pin, NormalizationContext("not-hex")))
        self.assert_internal(wrap("count", request, pin, NormalizationContext(1)))
        missing = object.__new__(NormalizationContext)
        self.assert_internal(wrap("count", request, pin, missing))
        self.assertEqual(LOCAL_MARKER, CONTEXT.run_id)


class TestImmutableInventory(unittest.TestCase):
    def assert_internal(self, outcome):
        self.assertEqual(outcome.status, "internal-failure")
        self.assertIsNone(outcome.result_bytes)

    def test_outer_and_nested_inventory_mutation_fail(self):
        with self.assertRaises(TypeError):
            APPROVED_PINS["p01.n5"] = {
                "declared_n": 5,
                "rules_sha256": load_pin(6).rules_sha256,
                "architecture_sha256": load_pin(6).architecture_sha256,
            }
        with self.assertRaises(TypeError):
            APPROVED_PINS["p01.n1"]["declared_n"] = 5
        self.assertEqual(set(APPROVED_PINS), {"p01.n1", "p01.n4", "p01.n6", "p01.n12"})
        self.assertEqual(APPROVED_PINS["p01.n1"]["declared_n"], 1)
        self.assertEqual(
            APPROVED_PINS["p01.n6"]["rules_sha256"],
            "6421f9f09db02abd8263fbbbea59bb6f154723a800bf65a2d80c72af75b081ee",
        )

    def test_fifth_pin_and_wrong_declared_n_binding_are_internal(self):
        pin = load_pin(6)
        request = (WITNESS / "count_n6.request.json").read_bytes()
        fifth = TrustedPin(
            "p01.n5",
            5,
            pin.rules_bytes,
            pin.architecture_bytes,
            pin.rules_sha256,
            pin.architecture_sha256,
        )
        self.assert_internal(wrap("count", request, fifth, CONTEXT))
        rebound = replace(pin, declared_n=1)
        self.assert_internal(wrap("count", request, rebound, CONTEXT))
        wrong_set = replace(pin, rule_set="p01.n1")
        self.assert_internal(wrap("count", request, wrong_set, CONTEXT))


class TestInfrastructureShape(unittest.TestCase):
    def assert_internal(self, outcome):
        self.assertEqual(outcome.status, "internal-failure")
        self.assertIsNone(outcome.result_bytes)

    def test_infrastructure_sort_refusal_is_internal(self):
        pin = load_pin(1)
        request = (WITNESS / "count_n1.request.json").read_bytes()
        with patch(
            "project01_ordered_units.wrapper.sort",
            return_value=SortOutcome(False, (RejectionRow("ruleset-not-approved", step=1),)),
        ):
            self.assert_internal(wrap("count", request, pin, CONTEXT))
        with patch(
            "project01_ordered_units.wrapper.sort",
            return_value=SortOutcome(False, (RejectionRow("unauthorized-writer", step=3),)),
        ):
            self.assert_internal(wrap("count", request, pin, CONTEXT))

    def test_invalid_accepted_payload_and_missing_registry_are_internal(self):
        pin = load_pin(1)
        request = (WITNESS / "count_n1.request.json").read_bytes()
        with patch(
            "project01_ordered_units.wrapper.sort",
            return_value=SortOutcome(True, payload=object()),
        ):
            self.assert_internal(wrap("count", request, pin, CONTEXT))
        with patch("project01_ordered_units.wrapper.generate", return_value={}):
            self.assert_internal(wrap("count", request, pin, CONTEXT))

    def test_malformed_sort_shape_is_internal_without_core_call(self):
        pin = load_pin(1)
        request = (WITNESS / "count_n1.request.json").read_bytes()
        with patch("project01_ordered_units.wrapper.partition_count") as partitions:
            with patch(
                "project01_ordered_units.wrapper.sort",
                return_value=SortOutcome(1, payload=object()),
            ):
                self.assert_internal(wrap("count", request, pin, CONTEXT))
            with patch(
                "project01_ordered_units.wrapper.sort",
                return_value=SortOutcome(False, ["not-a-row"]),
            ):
                self.assert_internal(wrap("count", request, pin, CONTEXT))
        partitions.assert_not_called()

    def test_authentic_input_sort_row_remains_input_refusal(self):
        pin = load_pin(4)
        duplicate = encode_request(4, "DescribeRequest", {
            "chains": [
                {"chain_id": "c.4.2", "n": 4, "cuts": [2]},
                {"chain_id": "c.4.2", "n": 4, "cuts": [1]},
            ],
        })
        outcome = wrap("describe", duplicate, pin, CONTEXT)
        self.assertEqual(outcome.status, "input-refusal")
        self.assertIsNone(outcome.result_bytes)


class TestConservativeSizeBound(unittest.TestCase):
    def test_hundred_long_ids_estimate_covers_actual_bytes(self):
        pin = load_pin(1)
        rows = [{"chain_id": long_id(index), "n": 1, "cuts": []} for index in range(100)]
        request = encode_request(1, "DescribeRequest", {"chains": rows})
        estimate = conservative_result_bytes("describe", {"chains": rows}, 1)
        outcome = wrap("describe", request, pin, CONTEXT)
        self.assertEqual(outcome.status, "success")
        self.assertGreaterEqual(estimate, len(outcome.result_bytes))
        self.assertEqual(estimate, 71424)

    def test_max_length_ids_and_supported_n_stay_under_estimate(self):
        long_chain = "c" * 64
        long_pair = "p" * 59
        for n in (1, 4, 6, 12):
            cases = [
                (
                    "count",
                    encode_request(n, "CountRequest", {"n": n}),
                    {"n": n},
                ),
                (
                    "describe",
                    encode_request(n, "DescribeRequest", {
                        "chains": [{"chain_id": long_chain, "n": n, "cuts": list(range(1, n))}],
                    }),
                    {"chains": [{"chain_id": long_chain, "n": n, "cuts": list(range(1, n))}]},
                ),
                (
                    "equal-partitions",
                    encode_request(n, "EqualPartitionsRequest", {"n": n}),
                    {"n": n},
                ),
                (
                    "equal-partitions",
                    encode_request(n, "EqualPartitionsRequest", {"n": n, "d": 10 ** 99}),
                    {"n": n, "d": 10 ** 99},
                ),
                (
                    "refine",
                    encode_request(n, "RefineRequest", {
                        "chains": [
                            {"chain_id": long_chain, "n": n, "cuts": list(range(1, n))},
                            {"chain_id": "d" * 64, "n": n, "cuts": []},
                        ],
                        "pairs": [{
                            "pair_id": long_pair,
                            "a_chain_id": long_chain,
                            "b_chain_id": "d" * 64,
                        }],
                    }),
                    {"pairs": [{"pair_id": long_pair}]},
                ),
                (
                    "join-meet",
                    encode_request(n, "JoinMeetRequest", {
                        "chains": [
                            {"chain_id": long_chain, "n": n, "cuts": list(range(1, n))},
                            {"chain_id": "d" * 64, "n": n, "cuts": []},
                        ],
                        "pairs": [{
                            "pair_id": long_pair,
                            "a_chain_id": long_chain,
                            "b_chain_id": "d" * 64,
                        }],
                    }),
                    {
                        "chains": [{"chain_id": long_chain}, {"chain_id": "d" * 64}],
                        "pairs": [{"pair_id": long_pair}],
                    },
                ),
            ]
            for command, request, payload in cases:
                outcome = call(command, request, n)
                self.assertEqual(outcome.status, "success", (command, n))
                estimate = conservative_result_bytes(command, payload, n)
                self.assertGreaterEqual(estimate, len(outcome.result_bytes), (command, n))

    def test_size_guard_refuses_without_core_call(self):
        pin = load_pin(1)
        rows = [{"chain_id": long_id(index), "n": 1, "cuts": []} for index in range(100)]
        request = encode_request(1, "DescribeRequest", {"chains": rows})
        with patch("project01_ordered_units.wrapper.RESULT_BYTE_LIMIT", 100):
            with patch("project01_ordered_units.wrapper.describe") as described, patch(
                "project01_ordered_units.wrapper.chain_from_cuts"
            ) as cuts:
                outcome = wrap("describe", request, pin, CONTEXT)
        self.assertEqual(outcome.status, "internal-failure")
        self.assertIsNone(outcome.result_bytes)
        described.assert_not_called()
        cuts.assert_not_called()

    def test_witness_estimates_cover_approved_result_bytes(self):
        identities = json.loads((WITNESS / "IDENTITIES.json").read_text(encoding="utf-8"))
        self.assertTrue(identities)
        for stem, command, n in (
            ("count_n1", "count", 1),
            ("describe_n4_cut2", "describe", 4),
            ("equal_n6", "equal-partitions", 6),
            ("equal_n4_d3", "equal-partitions", 4),
            ("refine_n4", "refine", 4),
            ("joinmeet_n12", "join-meet", 12),
        ):
            request = json.loads((WITNESS / (stem + ".request.json")).read_text(encoding="utf-8"))
            expected = (WITNESS / (stem + ".result.json")).read_bytes()
            estimate = conservative_result_bytes(command, request["payload"], n)
            self.assertGreaterEqual(estimate, len(expected), stem)


if __name__ == "__main__":
    unittest.main()
