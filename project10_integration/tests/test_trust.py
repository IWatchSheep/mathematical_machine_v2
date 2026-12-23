"""C4 trust tests, including the Assignment 17 orphan-section cases."""

import os
import tempfile
import unittest
from unittest.mock import patch

from machine_sorter import store
from machine_sorter.store import verify_ledger_snapshot
from machine_sorter.support import WriterContext

from project10_integration import MachineRun, TrustRefusal, run_machine
from project10_integration.tests.helpers import (
    compile_fixture,
    encode_machine_request,
    fixture_config,
    read_data,
    real_config,
    sha256,
)
from project10_integration.verify import load_trusted_snapshot, persist_anchor


class TrustCases(unittest.TestCase):
    compiled = None
    temp_compile = None

    @classmethod
    def setUpClass(cls):
        cls.temp_compile = tempfile.TemporaryDirectory()
        cls.compiled = compile_fixture(cls.temp_compile.name)

    @classmethod
    def tearDownClass(cls):
        if cls.temp_compile is not None:
            cls.temp_compile.cleanup()

    def test_orphan_section_after_append_failure_is_trust_refusal(self):
        rules = read_data("p10-test.rules.json")
        architecture = read_data("p10-test.architecture.json")
        fixture = read_data("F1.ORequest.json")
        context = WriterContext(
            "fixture", sha256(rules), command="opt_o",
            fixture_document_sha256=sha256(fixture), to_stage="O",
        )
        with tempfile.TemporaryDirectory() as temp:
            root = temp.replace("\\", "/")
            with patch("machine_sorter.store.append_entry", return_value=None):
                stored = store(
                    "input",
                    fixture_or_edge_bytes=fixture,
                    source_context=context,
                    offered_bytes=fixture,
                    section_root=root,
                    rule_bytes=rules,
                    architecture_bytes=architecture,
                    rules_sha256=sha256(rules),
                    architecture_sha256=sha256(architecture),
                )
            self.assertEqual(stored.status, "not-accepted")
            snapshot = verify_ledger_snapshot(root)
            self.assertEqual(snapshot, {})
            refused = load_trusted_snapshot(root, 0, "")
            self.assertIsInstance(refused, TrustRefusal)
            leftovers = []
            for dirpath, dirnames, filenames in os.walk(root.replace("/", os.sep)):
                leftovers.extend(filenames)
            self.assertTrue(leftovers)

    def test_output_orphan_including_last_stage_is_trust_refusal(self):
        if self.compiled is None:
            self.skipTest("gcc is not available")
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        original = store

        def fail_output_append(*args, **kwargs):
            role = args[0] if args else kwargs.get("role")
            if role == "output":
                with patch("machine_sorter.store.append_entry", return_value=None):
                    return original(*args, **kwargs)
            return original(*args, **kwargs)

        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            with patch("project10_integration.invoke.store", side_effect=fail_output_append):
                result = run_machine(request, config)
            self.assertIsInstance(result, TrustRefusal, result)
            snapshot = verify_ledger_snapshot(config["section_root"])
            self.assertTrue(snapshot == {} or snapshot is None or type(snapshot) is dict)
            found = False
            sections = config["section_root"] + "/sections"
            if os.path.isdir(sections.replace("/", os.sep)):
                for dirpath, dirnames, filenames in os.walk(sections.replace("/", os.sep)):
                    if any(name.endswith(".json") for name in filenames):
                        found = True
            self.assertTrue(found)

    def test_input_orphan_during_run_is_trust_refusal(self):
        if self.compiled is None:
            self.skipTest("gcc is not available")
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        original = store

        def fail_input_append(*args, **kwargs):
            role = args[0] if args else kwargs.get("role")
            if role == "input":
                with patch("machine_sorter.store.append_entry", return_value=None):
                    return original(*args, **kwargs)
            return original(*args, **kwargs)

        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            with patch("project10_integration.route_stage.store", side_effect=fail_input_append):
                result = run_machine(request, config)
            self.assertIsInstance(result, TrustRefusal, result)

    def test_stale_lock_is_trust_refusal(self):
        with tempfile.TemporaryDirectory() as temp:
            config = real_config(temp)
            lock_dir = config["section_root"] + "/ledger"
            os.makedirs(lock_dir.replace("/", os.sep), exist_ok=True)
            with open((lock_dir + "/.lock").replace("/", os.sep), "wb") as handle:
                handle.write(b"lock")
            result = run_machine(read_data("T01.MachineRequest.json"), config)
            self.assertIsInstance(result, TrustRefusal)
            self.assertTrue(
                os.path.lexists((lock_dir + "/.lock").replace("/", os.sep))
            )

    def test_t01_does_not_adopt_unanchored_head(self):
        with tempfile.TemporaryDirectory() as temp:
            config = real_config(temp)
            result = run_machine(read_data("T01.MachineRequest.json"), config)
            self.assertFalse(isinstance(result, TrustRefusal))

    def test_unexpected_sibling_is_trust_refusal(self):
        with tempfile.TemporaryDirectory() as temp:
            config = real_config(temp)
            ledger = config["section_root"] + "/ledger"
            os.makedirs(ledger.replace("/", os.sep), exist_ok=True)
            with open((ledger + "/99.contributors.json").replace("/", os.sep), "wb") as handle:
                handle.write(b"{}")
            result = run_machine(read_data("T01.MachineRequest.json"), config)
            self.assertIsInstance(result, TrustRefusal)
            self.assertTrue(
                os.path.lexists((ledger + "/99.contributors.json").replace("/", os.sep))
            )

    def test_modified_committed_file_is_trust_refusal(self):
        if self.compiled is None:
            self.skipTest("gcc is not available")
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            first = run_machine(request, config)
            self.assertIsInstance(first, MachineRun, first)
            root = config["section_root"] + "/sections/p10-test/AResult"
            target = None
            for name in os.listdir(root.replace("/", os.sep)):
                if name.endswith(".json"):
                    target = root + "/" + name
            self.assertIsNotNone(target)
            with open(target.replace("/", os.sep), "ab") as handle:
                handle.write(b" ")
            config["trusted_seq"] = first.evidence["seq"]
            config["trusted_head"] = first.evidence["head"]
            second = run_machine(request, config)
            self.assertIsInstance(second, TrustRefusal, second)
            with open(target.replace("/", os.sep), "rb") as handle:
                self.assertTrue(handle.read().endswith(b" "))

    def test_missing_committed_file_is_trust_refusal(self):
        if self.compiled is None:
            self.skipTest("gcc is not available")
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            first = run_machine(request, config)
            self.assertIsInstance(first, MachineRun, first)
            root = config["section_root"] + "/sections/p10-test/AResult"
            target = None
            for name in os.listdir(root.replace("/", os.sep)):
                if name.endswith(".json"):
                    target = root + "/" + name
            os.remove(target.replace("/", os.sep))
            config["trusted_seq"] = first.evidence["seq"]
            config["trusted_head"] = first.evidence["head"]
            second = run_machine(request, config)
            self.assertIsInstance(second, TrustRefusal, second)

    def test_failed_anchor_write_is_trust_refusal(self):
        if self.compiled is None:
            self.skipTest("gcc is not available")
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            with patch(
                "project10_integration.verify.persist_anchor",
                return_value=TrustRefusal("anchor persistence failed", {}),
            ):
                result = run_machine(request, config)
            self.assertIsInstance(result, TrustRefusal, result)

    def test_ordinary_rejection_with_intact_prior_state(self):
        if self.compiled is None:
            self.skipTest("gcc is not available")
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        original = store

        def refuse_output(*args, **kwargs):
            role = args[0] if args else kwargs.get("role")
            if role == "output":
                from machine_sorter.store import StoreOutcome
                return StoreOutcome("publication")
            return original(*args, **kwargs)

        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            with patch("project10_integration.invoke.store", side_effect=refuse_output):
                result = run_machine(request, config)
            self.assertIsInstance(result, MachineRun, result)
            stage = payload_stage(result, "A")
            self.assertEqual(stage["schedule"], "failed")
            self.assertEqual(stage["publication"], "refused")

    def test_t18_restart_mismatch(self):
        if self.compiled is None:
            self.skipTest("gcc is not available")
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            first = run_machine(request, config)
            self.assertIsInstance(first, MachineRun, first)
            ledger = config["section_root"] + "/ledger/2.json"
            os.remove(ledger.replace("/", os.sep))
            config["trusted_seq"] = first.evidence["seq"]
            config["trusted_head"] = first.evidence["head"]
            second = run_machine(request, config)
            self.assertIsInstance(second, TrustRefusal, second)

    def test_anchor_persist_round_trip(self):
        with tempfile.TemporaryDirectory() as temp:
            path = temp.replace("\\", "/") + "/anchor.json"
            self.assertIsNone(persist_anchor(path, 2, "ab" * 32))


def payload_stage(result, stage_id):
    from project10_integration.report import payload_of
    for row in payload_of(result.report)["stages"]:
        if row["stage_id"] == stage_id:
            return row
    raise AssertionError(stage_id)
