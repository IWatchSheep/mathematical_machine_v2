"""Permanent Assignment 17B trusted-anchor tests."""

import os
import shutil
import tempfile
import unittest
from unittest.mock import patch

from machine_runner.paths import inside_root

from project10_integration import MachineRun, TrustRefusal, recover, run_machine
from project10_integration.route_stage import RuntimeContainer
from project10_integration.tests.helpers import (
    compile_fixture,
    encode_machine_request,
    fixture_config,
    read_data,
    real_config,
    sha256,
)
from project10_integration.verify import (
    admit_anchor_location,
    persist_anchor,
    read_anchor,
)
from project10_integration.config import open_configuration


def _root_untouched(section_root):
    path = section_root.replace("/", os.sep)
    if not os.path.isdir(path):
        return True
    return not os.listdir(path)


class Assignment17B(unittest.TestCase):
    compiled = None
    temp_compile = None

    @classmethod
    def setUpClass(cls):
        cls.temp_compile = tempfile.TemporaryDirectory()
        cls.compiled = compile_fixture(cls.temp_compile.name)
        if cls.compiled is None:
            raise unittest.SkipTest("gcc is not available")

    @classmethod
    def tearDownClass(cls):
        if cls.temp_compile is not None:
            cls.temp_compile.cleanup()

    def test_p17a_01_oversized_malformed_anchor_is_trust_refusal(self):
        with tempfile.TemporaryDirectory() as temp:
            config = real_config(temp)
            original = b'{"head":"' + b"a" * 64 + b'","seq":' + b"9" * 5000 + b"}\n"
            with open(config["anchor_path"].replace("/", os.sep), "wb") as handle:
                handle.write(original)
            result = run_machine(read_data("T01.MachineRequest.json"), config)
            self.assertIsInstance(result, TrustRefusal, result)
            with open(config["anchor_path"].replace("/", os.sep), "rb") as handle:
                self.assertEqual(handle.read(), original)
            self.assertTrue(_root_untouched(config["section_root"]))

    def test_p17a_01_fixture_oversized_anchor_no_launch(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            original = b'{"head":"' + b"a" * 64 + b'","seq":' + b"9" * 5000 + b"}\n"
            with open(config["anchor_path"].replace("/", os.sep), "wb") as handle:
                handle.write(original)
            result = run_machine(request, config)
            self.assertIsInstance(result, TrustRefusal, result)
            with open(config["anchor_path"].replace("/", os.sep), "rb") as handle:
                self.assertEqual(handle.read(), original)
            self.assertFalse(
                os.path.isdir((config["section_root"] + "/ledger").replace("/", os.sep))
            )

    def test_p17a_02_t01_leftover_temp_is_trust_refusal(self):
        with tempfile.TemporaryDirectory() as temp:
            config = real_config(temp)
            leftover = config["anchor_path"] + ".tmp"
            with open(leftover.replace("/", os.sep), "wb") as handle:
                handle.write(b"untrusted prior write")
            result = run_machine(read_data("T01.MachineRequest.json"), config)
            self.assertIsInstance(result, TrustRefusal, result)
            with open(leftover.replace("/", os.sep), "rb") as handle:
                self.assertEqual(handle.read(), b"untrusted prior write")
            self.assertFalse(os.path.exists(config["anchor_path"].replace("/", os.sep)))
            self.assertTrue(_root_untouched(config["section_root"]))

    def test_p17a_02_fixture_leftover_temp_no_launch(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            leftover = config["anchor_path"] + ".tmp"
            with open(leftover.replace("/", os.sep), "wb") as handle:
                handle.write(b"untrusted prior write")
            result = run_machine(request, config)
            self.assertIsInstance(result, TrustRefusal, result)
            with open(leftover.replace("/", os.sep), "rb") as handle:
                self.assertEqual(handle.read(), b"untrusted prior write")
            self.assertFalse(
                os.path.isdir((config["section_root"] + "/ledger").replace("/", os.sep))
            )

    def test_p17a_02_final_leftover_after_t01_is_trust_refusal(self):
        with tempfile.TemporaryDirectory() as temp:
            config = real_config(temp)
            leftover = config["anchor_path"] + ".tmp"
            seen = {"loads": 0}
            real_snapshot = __import__(
                "project10_integration.coordinator",
                fromlist=["load_trusted_snapshot"],
            ).load_trusted_snapshot

            def wrapped(section_root, trusted_seq, trusted_head):
                seen["loads"] += 1
                if seen["loads"] == 2:
                    with open(leftover.replace("/", os.sep), "wb") as handle:
                        handle.write(b"late leftover")
                return real_snapshot(section_root, trusted_seq, trusted_head)

            with patch(
                "project10_integration.coordinator.load_trusted_snapshot",
                wrapped,
            ):
                result = run_machine(read_data("T01.MachineRequest.json"), config)
            self.assertIsInstance(result, TrustRefusal, result)
            with open(leftover.replace("/", os.sep), "rb") as handle:
                self.assertEqual(handle.read(), b"late leftover")

    def test_p17a_03_conflicting_genesis_refuses_before_writes(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            first = run_machine(request, config)
            self.assertIsInstance(first, MachineRun, first)
            with open(config["anchor_path"].replace("/", os.sep), "rb") as handle:
                prior = handle.read()
            shutil.move(
                config["section_root"].replace("/", os.sep),
                (temp.replace("\\", "/") + "/preserved-section-root").replace("/", os.sep),
            )
            os.makedirs(config["section_root"].replace("/", os.sep))
            config["trusted_seq"] = 0
            config["trusted_head"] = ""
            result = run_machine(request, config)
            self.assertIsInstance(result, TrustRefusal, result)
            self.assertTrue(_root_untouched(config["section_root"]))
            with open(config["anchor_path"].replace("/", os.sep), "rb") as handle:
                self.assertEqual(handle.read(), prior)

    def test_matching_restart_and_recover_control(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            first = run_machine(request, config)
            self.assertIsInstance(first, MachineRun, first)
            config["trusted_seq"] = first.evidence["seq"]
            config["trusted_head"] = first.evidence["head"]
            held = read_anchor(config["anchor_path"])
            self.assertEqual(held, (first.evidence["seq"], first.evidence["head"]))
            opened = open_configuration(config)
            runtime = RuntimeContainer(opened)
            published = None
            root = config["section_root"] + "/sections/p10-test/AResult"
            for name in os.listdir(root.replace("/", os.sep)):
                if name.endswith(".json"):
                    published = name[:-5]
            self.assertIsNotNone(published)
            recovered = recover(
                config["section_root"],
                first.evidence["seq"],
                first.evidence["head"],
                runtime,
                [{
                    "ruleset_id": "p10-test",
                    "bundle": "AResult",
                    "instance_id": published,
                }],
            )
            self.assertIsInstance(recovered, list, recovered)
            second = run_machine(request, config)
            self.assertNotEqual(
                getattr(second, "reason", None),
                "conflicting independently held records",
            )

    def test_valid_genesis_t01_and_canonical_persist(self):
        with tempfile.TemporaryDirectory() as temp:
            config = real_config(temp)
            result = run_machine(read_data("T01.MachineRequest.json"), config)
            self.assertIsInstance(result, MachineRun, result)
            self.assertFalse(os.path.exists(config["anchor_path"].replace("/", os.sep)))
        with tempfile.TemporaryDirectory() as temp:
            path = temp.replace("\\", "/") + "/anchor.json"
            self.assertIsNone(persist_anchor(path, 2, "ab" * 32))
            self.assertEqual(read_anchor(path), (2, "ab" * 32))
            with open(path.replace("/", os.sep), "rb") as handle:
                self.assertEqual(handle.read(), b'{"head":"' + b"ab" * 32 + b'","seq":2}\n')

    def test_p17a_04_simulated_windows_lexical_containment(self):
        root = "C:/Trial/Sections"
        target = "c:/trial/sections/anchor.json"
        with patch("os.name", "nt"):
            accepted = inside_root(target, root)
            with patch(
                "project10_integration.verify.walk_ancestors", return_value=None,
            ):
                actual = admit_anchor_location(target, root)
        self.assertTrue(accepted)
        self.assertIsInstance(actual, TrustRefusal, actual)

    def test_live_windows_case_alias_refused(self):
        if os.name != "nt":
            self.skipTest("live Windows case alias was not executed on Linux")
        with tempfile.TemporaryDirectory() as temp:
            root = temp.replace("\\", "/") + "/Sections"
            os.makedirs(root.replace("/", os.sep))
            alias = root[0].swapcase() + root[1:] + "/anchor.json"
            result = admit_anchor_location(alias, root)
            self.assertIsInstance(result, TrustRefusal, result)

    def test_linux_case_distinction_is_outside(self):
        if os.name == "nt":
            self.skipTest("Linux case distinction was not executed on Windows")
        with tempfile.TemporaryDirectory() as temp:
            root = temp.replace("\\", "/") + "/Sections"
            other_dir = temp.replace("\\", "/") + "/sections"
            os.makedirs(root.replace("/", os.sep))
            os.makedirs(other_dir.replace("/", os.sep))
            target = other_dir + "/anchor.json"
            self.assertFalse(inside_root(target, root))
            self.assertIsNone(admit_anchor_location(target, root))

    def test_sibling_prefix_is_outside(self):
        with tempfile.TemporaryDirectory() as temp:
            root = temp.replace("\\", "/") + "/Sections"
            sibling = temp.replace("\\", "/") + "/Sections-other"
            os.makedirs(root.replace("/", os.sep))
            os.makedirs(sibling.replace("/", os.sep))
            target = sibling + "/anchor.json"
            self.assertFalse(inside_root(target, root))
            self.assertIsNone(admit_anchor_location(target, root))

    def test_equal_root_anchor_is_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            root = temp.replace("\\", "/") + "/Sections"
            os.makedirs(root.replace("/", os.sep))
            result = admit_anchor_location(root, root)
            self.assertIsInstance(result, TrustRefusal, result)

    def test_persist_refuses_differing_existing_anchor(self):
        with tempfile.TemporaryDirectory() as temp:
            path = temp.replace("\\", "/") + "/anchor.json"
            self.assertIsNone(persist_anchor(path, 1, "a" * 64))
            with open(path.replace("/", os.sep), "rb") as handle:
                prior = handle.read()
            result = persist_anchor(path, 2, "b" * 64, previous_seq=0, previous_head="")
            self.assertIsInstance(result, TrustRefusal, result)
            with open(path.replace("/", os.sep), "rb") as handle:
                self.assertEqual(handle.read(), prior)
