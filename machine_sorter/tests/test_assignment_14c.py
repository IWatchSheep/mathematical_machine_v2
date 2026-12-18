"""Assignment 14C direct-edge and contribution-kind boundaries.

The untouched ``independent_review_14c.py`` stays byte-identical.
These tests use a forward-slash section root, which is the spelling
the frozen path policy accepts on Windows.
"""

import hashlib
import tempfile
import unittest
from pathlib import Path

from machine_exchange import decode_document
from machine_sorter import store
from machine_sorter.route import PresentSource, StageContext, assemble
from machine_sorter.schemas import ledger_schema
from machine_sorter.support import WriterContext
from machine_sorter.tests.test_sorter import (
    OTHER,
    bundle_bytes,
    fixture,
    lexical,
    pair,
    producer_rows,
    route_rules,
)


def _edge(packed):
    context = fixture(packed, "merge")
    context.kind = "edge"
    context.edge_id = "I-01"
    context.from_run = OTHER
    return context


def _store(root, packed, context, data, offered=None):
    return store(
        "input",
        fixture_or_edge_bytes=data,
        source_context=context,
        offered_bytes=offered,
        section_root=root,
        rule_bytes=packed[0],
        architecture_bytes=packed[1],
        rules_sha256=packed[2],
        architecture_sha256=packed[3],
    )


class DirectEdge(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = lexical(self.temp.name)
        self.packed = pair(route_rules())
        self.producer = bundle_bytes(self.packed, "FitRowsResult", producer_rows())
        self.fake = bundle_bytes(
            self.packed, "MergeRequest", {"lattice_a": "substituted"},
        )
        self.context = _edge(self.packed)
        self.stage = StageContext("MergeRequest", "P03", "merge")
        self.derived = assemble(
            (PresentSource(
                "I-01", "edge", self.context, self.producer, edge_id="I-01",
            ),),
            ("I-01",), *self.packed, self.stage,
        )
        self.assertTrue(self.derived.accepted, getattr(self.derived, "csv_bytes", b""))

    def tearDown(self):
        self.temp.cleanup()

    def test_substituted_destination_is_not_stored(self):
        result = _store(self.root, self.packed, self.context, self.fake)
        self.assertNotEqual(getattr(result, "status", None), "accepted")
        self.assertEqual(list(Path(self.root).rglob("*.json")), [])

    def test_producer_bytes_store_the_assembled_request(self):
        result = _store(self.root, self.packed, self.context, self.producer)
        self.assertEqual(result.status, "accepted")
        sections = list(Path(self.root, "sections").rglob("*.json"))
        self.assertEqual(len(sections), 1)
        self.assertEqual(sections[0].read_bytes(), self.derived.document_bytes)
        entry = decode_document(
            Path(self.root, "ledger", "1.json").read_bytes(), ledger_schema(),
        )
        self.assertEqual(entry.payload.get("writer_kind"), "edge")
        self.assertFalse(Path(self.root, "ledger", "1.contributors.json").exists())

    def test_offered_canonical_request_matches(self):
        result = _store(
            self.root, self.packed, self.context, self.producer,
            offered=self.derived.document_bytes,
        )
        self.assertEqual(result.status, "accepted")

    def test_offered_destination_is_a_payload_mismatch(self):
        result = _store(
            self.root, self.packed, self.context, self.producer, offered=self.fake,
        )
        self.assertEqual(result.status, "normalization-mismatch")
        self.assertEqual(getattr(result, "scope", ""), "payload")
        self.assertEqual(list(Path(self.root).rglob("*.json")), [])


class ContributionKind(unittest.TestCase):
    def setUp(self):
        self.packed = pair(route_rules())
        self.producer = bundle_bytes(self.packed, "FitRowsResult", producer_rows())
        self.fake = bundle_bytes(
            self.packed, "MergeRequest", {"lattice_a": "substituted"},
        )
        self.context = _edge(self.packed)
        self.stage = StageContext("MergeRequest", "P03", "merge")

    def test_edge_context_disguised_as_fixture_is_refused(self):
        self.context.fixture_document_sha256 = hashlib.sha256(self.fake).hexdigest()
        result = assemble(
            (PresentSource("I-01", "fixture", self.context, self.fake),),
            ("I-01",), *self.packed, self.stage,
        )
        self.assertFalse(getattr(result, "accepted", False))
        self.assertNotEqual(getattr(result, "outcome", None), "waiting")

    def test_unknown_kind_is_refused(self):
        result = assemble(
            (PresentSource("I-01", "bogus", self.context, self.fake),),
            ("I-01",), *self.packed, self.stage,
        )
        self.assertFalse(getattr(result, "accepted", False))
        self.assertEqual(result.rejections[0].reason, "contribution-kind")

    def test_waiting_does_not_hide_an_invalid_kind(self):
        result = assemble(
            (PresentSource("I-01", "bogus", self.context, self.fake),),
            ("I-01", "I-02"), *self.packed, self.stage,
        )
        self.assertFalse(getattr(result, "accepted", False))
        self.assertNotEqual(getattr(result, "outcome", None), "waiting")
        self.assertEqual(result.rejections[0].reason, "contribution-kind")

    def test_edge_id_must_match_the_writer(self):
        result = assemble(
            (PresentSource(
                "I-01", "edge", self.context, self.producer, edge_id="I-99",
            ),),
            ("I-01",), *self.packed, self.stage,
        )
        self.assertFalse(getattr(result, "accepted", False))
        self.assertEqual(result.rejections[0].reason, "contribution-kind")

    def test_destination_bundle_is_bound_before_the_producer_is_used(self):
        stage = StageContext("FitRowsRequest", "P02", "fit-rows")
        result = assemble(
            (PresentSource(
                "I-01", "edge", self.context, self.producer, edge_id="I-01",
            ),),
            ("I-01",), *self.packed, stage,
        )
        self.assertFalse(getattr(result, "accepted", False))
        self.assertEqual(result.rejections[0].reason, "contribution-kind")

    def test_store_keeps_a_mismatched_supplied_source(self):
        from machine_sorter.tests.test_sorter import StoreAndLedger
        case = StoreAndLedger()
        case.setUp()
        try:
            inner = fixture(self.packed, "merge")
            inner.kind = "edge"
            inner.edge_id = "I-01"
            inner.from_run = OTHER
            assembled = WriterContext(
                "assembled", self.packed[2], command="merge",
                contributors=(inner,),
            )
            disguised = PresentSource("I-01", "fixture", inner, self.fake)
            result = store(
                "input",
                fixture_or_edge_bytes=self.fake,
                source_context=assembled,
                offered_bytes=None,
                section_root=case.root,
                rule_bytes=self.packed[0],
                architecture_bytes=self.packed[1],
                rules_sha256=self.packed[2],
                architecture_sha256=self.packed[3],
                contributions=(disguised,),
            )
            self.assertNotEqual(getattr(result, "status", None), "accepted")
            self.assertEqual(list(Path(case.root).rglob("*.json")), [])
        finally:
            case.tearDown()
