"""Permanent Assignment 17C trusted-anchor boundary tests."""

import os
import tempfile
import unittest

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
from project10_integration.verify import persist_anchor, read_anchor
from project10_integration.config import open_configuration


def _root_snapshot(section_root):
    root = section_root.replace("/", os.sep)
    if not os.path.isdir(root):
        return {}
    snapshot = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root).replace("\\", "/")
            with open(path, "rb") as handle:
                snapshot[rel] = sha256(handle.read())
    return snapshot


def _root_untouched(section_root):
    path = section_root.replace("/", os.sep)
    if not os.path.isdir(path):
        return True
    return not os.listdir(path)


class Assignment17C(unittest.TestCase):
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

    def test_p17b_01_nested_malformed_anchor_is_trust_refusal(self):
        with tempfile.TemporaryDirectory() as temp:
            config = real_config(temp)
            original = b'{"head":' + b"[" * 10000 + b"0" + b"]" * 10000 + b',"seq":0}\n'
            with open(config["anchor_path"].replace("/", os.sep), "wb") as handle:
                handle.write(original)
            result = run_machine(read_data("T01.MachineRequest.json"), config)
            self.assertIsInstance(result, TrustRefusal, result)
            with open(config["anchor_path"].replace("/", os.sep), "rb") as handle:
                self.assertEqual(handle.read(), original)
            self.assertTrue(_root_untouched(config["section_root"]))

    def test_p17b_01_fixture_nested_anchor_no_launch(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            original = b'{"head":' + b"[" * 10000 + b"0" + b"]" * 10000 + b',"seq":0}\n'
            with open(config["anchor_path"].replace("/", os.sep), "wb") as handle:
                handle.write(original)
            result = run_machine(request, config)
            self.assertIsInstance(result, TrustRefusal, result)
            with open(config["anchor_path"].replace("/", os.sep), "rb") as handle:
                self.assertEqual(handle.read(), original)
            self.assertFalse(
                os.path.isdir((config["section_root"] + "/ledger").replace("/", os.sep))
            )

    def test_p17b_02_missing_non_genesis_anchor_refuses_before_writes(self):
        def request(fixture):
            return encode_machine_request(
                [(fixture, sha256(read_data(fixture + ".ARequest.json")))],
                [(fixture, "A", "FA", "emit_a")],
                [],
            )

        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            first = run_machine(request("F1"), config)
            self.assertIsInstance(first, MachineRun, first)
            config["trusted_seq"] = first.evidence["seq"]
            config["trusted_head"] = first.evidence["head"]
            os.remove(config["anchor_path"].replace("/", os.sep))
            before = _root_snapshot(config["section_root"])
            result = run_machine(request("F2"), config)
            self.assertIsInstance(result, TrustRefusal, result)
            self.assertEqual(result.reason, "missing independently held anchor")
            self.assertEqual(_root_snapshot(config["section_root"]), before)
            self.assertFalse(os.path.exists(config["anchor_path"].replace("/", os.sep)))

    def test_matching_restart_control(self):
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
            self.assertIsInstance(second, MachineRun, second)

    def test_empty_genesis_and_canonical_control(self):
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
