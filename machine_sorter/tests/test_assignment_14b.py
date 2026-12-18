"""Assignment 14B ownership, provenance, and ledger boundaries.

These tests sit beside the untouched independent probes. They do not
weaken those probes, and they do not collect ``StoreAndLedger`` twice.
"""

import hashlib
import os
import unittest
from pathlib import Path

from machine_exchange import (
    Document,
    Rejection,
    decode_document,
    encode_document,
    incoming,
    tagged,
)
from machine_sorter import assemble, load, store
from machine_sorter.container import open_container
from machine_sorter.generate import registry_for
from machine_sorter.meta import sv10_status
from machine_sorter.route import PresentSource, StageContext, verify_sources
from machine_sorter.schemas import (
    CONTRIBUTORS_ID,
    CONTRIBUTORS_VERSION,
    LEDGER_ID,
    LEDGER_VERSION,
    contributor_schema,
    ledger_schema,
)
from machine_sorter.sort import encode_tagged
from machine_sorter.support import WriterContext
from machine_sorter.tests.test_sorter import (
    OTHER,
    StoreAndLedger,
    bundle_bytes,
    count_rules,
    fixture,
    pair,
    producer_rows,
    route_rules,
)


def _case():
    case = StoreAndLedger()
    case.setUp()
    return case


class Direction(unittest.TestCase):
    def test_output_context_is_not_an_input_store(self):
        case = _case()
        try:
            from machine_sorter.tests.builders import invocation
            ctx = invocation(case.packed[2], "P01", "count", "a" * 32)
            data = bundle_bytes(case.packed, "CountResult", {"value": 999})
            result = case.store_input(None, context=ctx, request=data)
            self.assertEqual(result.status, "unauthorized-writer")
            self.assertEqual(list(Path(case.root).rglob("*.json")), [])
        finally:
            case.tearDown()

    def test_subclass_and_missing_command_are_refused(self):
        case = _case()
        try:
            class Sub(WriterContext):
                pass

            digest = hashlib.sha256(case.request).hexdigest()
            sub = Sub(
                "fixture", case.packed[2], command="count",
                fixture_document_sha256=digest,
            )
            blank = WriterContext(
                "fixture", case.packed[2], fixture_document_sha256=digest,
            )
            self.assertEqual(case.store_input(None, context=sub).status, "unauthorized-writer")
            self.assertEqual(case.store_input(None, context=blank).status, "unauthorized-writer")
            self.assertEqual(list(Path(case.root).rglob("*.json")), [])
        finally:
            case.tearDown()

    def test_wrong_bundle_bytes_are_not_stored(self):
        case = _case()
        try:
            data = bundle_bytes(case.packed, "CountResult", {"value": 1})
            ctx = fixture(case.packed, "count")
            ctx.fixture_document_sha256 = hashlib.sha256(data).hexdigest()
            result = case.store_input(None, context=ctx, request=data)
            self.assertNotEqual(getattr(result, "status", None), "accepted")
            self.assertEqual(list(Path(case.root).rglob("*.json")), [])
        finally:
            case.tearDown()


class AssemblyBinding(unittest.TestCase):
    def test_legitimate_assembly_stores_the_derived_request(self):
        case = _case()
        try:
            inner = fixture(case.packed, "count")
            inner.fixture_document_sha256 = hashlib.sha256(case.request).hexdigest()
            assembled = WriterContext(
                "assembled", case.packed[2], contributors=(inner,),
            )
            stored = store(
                "input",
                fixture_or_edge_bytes=case.request,
                source_context=assembled,
                offered_bytes=None,
                section_root=case.root,
                rule_bytes=case.packed[0],
                architecture_bytes=case.packed[1],
                rules_sha256=case.packed[2],
                architecture_sha256=case.packed[3],
                contributions=((inner, case.request),),
            )
            self.assertEqual(stored.status, "accepted", getattr(stored, "status", stored))
            entry = decode_document(Path(case._ledger(1)).read_bytes(), ledger_schema())
            loaded = load(
                "project01.io", "CountRequest", entry.payload.get("instance_id"),
                case.root, stored.head, *case.packed,
            )
            self.assertEqual(loaded.status, "accepted")
            self.assertIsInstance(loaded.document, Document)
            self.assertEqual(loaded.document.payload.get("n"), 6)
        finally:
            case.tearDown()

    def test_offered_substitution_is_refused(self):
        case = _case()
        try:
            inner = fixture(case.packed, "count")
            inner.fixture_document_sha256 = hashlib.sha256(case.request).hexdigest()
            assembled = WriterContext(
                "assembled", case.packed[2], contributors=(inner,),
            )
            substituted = bundle_bytes(case.packed, "CountRequest", {"n": 999})
            result = store(
                "input",
                fixture_or_edge_bytes=case.request,
                source_context=assembled,
                offered_bytes=substituted,
                section_root=case.root,
                rule_bytes=case.packed[0],
                architecture_bytes=case.packed[1],
                rules_sha256=case.packed[2],
                architecture_sha256=case.packed[3],
                contributions=((inner, case.request),),
            )
            self.assertEqual(result.status, "normalization-mismatch")
            self.assertEqual(list(Path(case.root).rglob("*.json")), [])
        finally:
            case.tearDown()

    def test_omitted_contributor_bytes_are_not_a_request(self):
        case = _case()
        try:
            first = fixture(case.packed, "count")
            second = fixture(case.packed, "count")
            first.fixture_document_sha256 = hashlib.sha256(case.request).hexdigest()
            second.fixture_document_sha256 = hashlib.sha256(case.request).hexdigest()
            assembled = WriterContext(
                "assembled", case.packed[2], contributors=(first, second),
            )
            result = case.store_input(None, context=assembled)
            self.assertEqual(result.status, "not-accepted")
            self.assertEqual(list(Path(case.root).rglob("*.json")), [])
        finally:
            case.tearDown()


class ContributorEvidence(unittest.TestCase):
    def _assembled(self, case):
        inner = fixture(case.packed, "count")
        inner.fixture_document_sha256 = hashlib.sha256(case.request).hexdigest()
        assembled = WriterContext("assembled", case.packed[2], contributors=(inner,))
        stored = case.store_input(None, context=assembled)
        self.assertEqual(stored.status, "accepted", getattr(stored, "status", stored))
        return stored

    def test_changed_and_missing_sibling_are_not_accepted(self):
        case = _case()
        try:
            stored = self._assembled(case)
            entry = decode_document(Path(case._ledger(1)).read_bytes(), ledger_schema())
            ident = entry.payload.get("instance_id")
            sibling = Path(case.root, "ledger", "1.contributors.json")
            sibling.write_bytes(b"changed")
            changed = load("project01.io", "CountRequest", ident, case.root, stored.head)
            self.assertNotEqual(changed.status, "accepted")
            self.assertIsNone(changed.document)
            sibling.unlink()
            missing = load("project01.io", "CountRequest", ident, case.root, stored.head)
            self.assertEqual(missing.status, "ledger-mismatch")
            self.assertIsNone(missing.document)
        finally:
            case.tearDown()

    def test_hard_link_sibling_is_hard_link(self):
        case = _case()
        try:
            stored = self._assembled(case)
            entry = decode_document(Path(case._ledger(1)).read_bytes(), ledger_schema())
            sibling = os.path.join(case.root, "ledger", "1.contributors.json")
            os.link(sibling, sibling + ".alias")
            result = load(
                "project01.io", "CountRequest", entry.payload.get("instance_id"),
                case.root, stored.head,
            )
            self.assertEqual(result.status, "hard-link")
            self.assertIsNone(result.document)
        finally:
            case.tearDown()

    def test_noncanonical_sibling_is_ledger_mismatch(self):
        case = _case()
        try:
            stored = self._assembled(case)
            entry = decode_document(Path(case._ledger(1)).read_bytes(), ledger_schema())
            sibling = Path(case.root, "ledger", "1.contributors.json")
            sibling.write_bytes(b" " + sibling.read_bytes())
            result = load(
                "project01.io", "CountRequest", entry.payload.get("instance_id"),
                case.root, stored.head,
            )
            self.assertEqual(result.status, "ledger-mismatch")
            self.assertIsNone(result.document)
        finally:
            case.tearDown()

    def test_wrong_sequence_is_ledger_mismatch(self):
        case = _case()
        try:
            stored = self._assembled(case)
            entry = decode_document(Path(case._ledger(1)).read_bytes(), ledger_schema())
            sibling = encode_document(incoming(
                CONTRIBUTORS_ID, CONTRIBUTORS_VERSION,
                tagged("ContributorList", {"contributors": (
                    tagged("Contributor", {
                        "contributor_index": 1, "kind": "fixture", "seq": 2,
                    }),
                )}),
            ), contributor_schema())
            self.assertIsInstance(sibling, bytes)
            fields = {
                key: entry.payload.get(key)
                for key, _value in entry.payload.fields
                if key != "contributors_sha256"
            }
            fields["contributors_sha256"] = hashlib.sha256(sibling).hexdigest()
            rewritten = encode_document(incoming(
                LEDGER_ID, LEDGER_VERSION, tagged("SectionRecord", fields),
            ), ledger_schema())
            self.assertIsInstance(rewritten, bytes)
            Path(case.root, "ledger", "1.contributors.json").write_bytes(sibling)
            Path(case.root, "ledger", "1.json").write_bytes(rewritten)
            result = load(
                "project01.io", "CountRequest", entry.payload.get("instance_id"),
                case.root, hashlib.sha256(rewritten).hexdigest(),
            )
            self.assertEqual(result.status, "ledger-mismatch")
            self.assertIsNone(result.document)
        finally:
            case.tearDown()

    def test_leftover_sibling_is_not_an_entry(self):
        case = _case()
        try:
            path = Path(case.root, "ledger")
            path.mkdir()
            (path / "1.contributors.json").write_bytes(b"{}")
            result = load("project01.io", "CountRequest", "in-" + "a" * 32, case.root)
            self.assertEqual(result.status, "section-unrecorded")
            self.assertIsNone(result.document)
        finally:
            case.tearDown()

    def test_lock_blocks_load(self):
        case = _case()
        try:
            stored = case.store_input(None)
            self.assertEqual(stored.status, "accepted")
            lock = Path(case.root, "ledger", ".lock")
            lock.write_bytes(b"")
            result = load(
                "project01.io", "CountRequest", "in-" + "ab" * 16, case.root, stored.head,
            )
            self.assertEqual(result.status, "ledger-busy")
            self.assertIsNone(result.document)
        finally:
            case.tearDown()


class FixtureIdentity(unittest.TestCase):
    def test_wrong_digest_is_refused_before_waiting(self):
        case = _case()
        try:
            ctx = fixture(case.packed, "count")
            ctx.fixture_document_sha256 = "c" * 64
            source = PresentSource("fixture-a", "fixture", ctx, case.request)
            outcome = assemble(
                (source,), ("fixture-a", "fixture-b"), *case.packed,
                StageContext("CountRequest", "P01", "count"),
            )
            self.assertFalse(getattr(outcome, "accepted", False))
            self.assertNotEqual(getattr(outcome, "outcome", None), "waiting")
        finally:
            case.tearDown()

    def test_malformed_and_wrong_tagged_identity_are_refused(self):
        case = _case()
        try:
            malformed = b"not JSON"
            ctx = fixture(case.packed, "count")
            ctx.fixture_document_sha256 = hashlib.sha256(malformed).hexdigest()
            bad = assemble(
                (PresentSource("fixture-a", "fixture", ctx, malformed),),
                ("fixture-a",), *case.packed,
                StageContext("CountRequest", "P01", "count"),
            )
            self.assertIsInstance(bad, Rejection)
            container = open_container(*case.packed)
            tagged_bytes = encode_tagged(container, "CountRequest", ())
            self.assertIsInstance(tagged_bytes, bytes)
            wrong = tagged_bytes.replace(b"CountRequest", b"CountResult", 1)
            ctx.fixture_document_sha256 = hashlib.sha256(wrong).hexdigest()
            refused = assemble(
                (PresentSource("fixture-a", "fixture", ctx, wrong),),
                ("fixture-a",), *case.packed,
                StageContext("CountRequest", "P01", "count"),
            )
            self.assertFalse(getattr(refused, "accepted", False))
            self.assertNotEqual(getattr(refused, "outcome", None), "waiting")
        finally:
            case.tearDown()


class RulesIdentity(unittest.TestCase):
    def test_a_different_approved_ruleset_does_not_decode(self):
        case = _case()
        try:
            stored = case.store_input(None)
            entry = decode_document(Path(case._ledger(1)).read_bytes(), ledger_schema())
            body = count_rules()
            body["version"] = "1.0.1"
            other = pair(body)
            self.assertNotEqual(other[2], case.packed[2])
            refused = load(
                "project01.io", "CountRequest", entry.payload.get("instance_id"),
                case.root, stored.head, *other,
            )
            self.assertEqual(refused.status, "not-accepted")
            self.assertIsNone(refused.document)
            raw = load(
                "project01.io", "CountRequest", entry.payload.get("instance_id"),
                case.root, stored.head,
            )
            self.assertEqual(raw.status, "accepted")
            self.assertIsInstance(raw.document, bytes)
            self.assertNotIsInstance(raw.document, Document)
        finally:
            case.tearDown()


class SourceBinding(unittest.TestCase):
    def test_primary_key_and_fixture_value(self):
        packed = pair(route_rules())
        data = bundle_bytes(packed, "FitRowsResult", producer_rows())
        ctx = fixture(packed, "merge")
        ctx.kind = "edge"
        ctx.edge_id = "I-01"
        ctx.from_run = OTHER
        from machine_sorter import route
        routed = route(data, "I-01", ctx, *packed, "P03")
        self.assertEqual(routed.outcome, "routed")
        container = open_container(*packed)
        document = decode_document(data, registry_for(container.registry, "FitRowsResult"))
        self.assertTrue(verify_sources(
            document, routed.sources, container.index["edge_maps"],
            data, container, routed.records,
        )[2])
        from machine_sorter.tests.test_sorter import rat
        ref = dict(routed.sources[0])
        ref["source_key"] = ({"column": "width", "rat": rat(2)},)
        problems, _identity, complete = verify_sources(
            document, (ref,), container.index["edge_maps"], data, container, routed.records,
        )
        self.assertFalse(complete)
        self.assertTrue(problems)
        forged_source = dict(routed.sources[0])
        forged_source["origin"] = "fixture"
        forged_source.pop("source_run", None)
        record = dict(routed.records[0])
        record["_value"] = "forged"
        problems, identity, complete = verify_sources(
            document, (forged_source,), container.index["edge_maps"],
            data, container, (record,),
        )
        self.assertFalse(complete)
        self.assertTrue(problems or identity)
        _problems, identity_only, complete = verify_sources(
            document, routed.sources, container.index["edge_maps"],
            b"", container, routed.records,
        )
        self.assertFalse(complete)
        self.assertTrue(identity_only)


class MetaObligation(unittest.TestCase):
    def test_sv10_names_the_unrepresentable_literal_lists(self):
        status = sv10_status()
        self.assertTrue(status["complete"])
        self.assertEqual(status["unrepresentable"], (
            ("EdgeStep", "values", "list-of-Literal"),
            ("EdgeStep", "ok_values", "list-of-Literal"),
            ("EdgeStep", "blocked_values", "list-of-Literal"),
        ))
        self.assertIn("machine-sorter.rules", status["reason"])
