"""Permanent Assignment 17A tests. Expected outcomes follow the frozen contract."""

import json
import os
import tempfile
import unittest
from unittest.mock import patch

from machine_exchange import Document, decode_document
from machine_sorter import sort, store, tag
from machine_sorter.generate import registry_for
from machine_sorter.support import WriterContext
from machine_sorter.tests.builders import fixture_context, invocation

from project10_integration import (
    InputRejection,
    MachineRun,
    TrustRefusal,
    run_machine,
)
from project10_integration.config import open_configuration
from project10_integration.report import payload_of
from project10_integration.route_stage import RuntimeContainer
from project10_integration.tests.helpers import (
    compile_fixture,
    encode_machine_request,
    fixture_config,
    read_data,
    sha256,
)
from project10_integration.verify import persist_anchor, verify_append_and_readback


def _payload(result):
    return payload_of(result.report)


class Assignment17A(unittest.TestCase):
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

    def test_p17_01_fixture_scoped_to_run(self):
        request = encode_machine_request(
            [
                ("F1", sha256(read_data("F1.ARequest.json"))),
                ("F2", sha256(read_data("F2.ARequest.json"))),
            ],
            [
                ("F1", "A", "FA", "emit_a"),
                ("F1", "B", "FB", "take_b"),
                ("F2", "A", "FA", "emit_a"),
                ("F2", "B", "FB", "take_b"),
            ],
            [
                ("F1", "B", "A", "E-AB", "required"),
                ("F2", "B", "A", "E-AB", "required"),
            ],
        )
        with tempfile.TemporaryDirectory() as temp:
            result = run_machine(request, fixture_config(temp, self.compiled))
            self.assertIsInstance(result, MachineRun, result)
            payload = _payload(result)
            self.assertEqual(payload["status"][0]["status"], "complete")
            runs = {
                (row["fixture_id"], row["stage_id"]): row["run_id"]
                for row in payload["stages"]
            }
            self.assertNotEqual(runs[("F1", "B")], runs[("F2", "B")])
            for edge in payload["edges"]:
                self.assertEqual(edge["from_run"], runs[(edge["fixture_id"], "A")])
                self.assertEqual(edge["to_run"], runs[(edge["fixture_id"], "B")])

    def test_p17_02_duplicate_fixture_contributor_rejected_before_launch(self):
        request = encode_machine_request(
            [
                ("F1", sha256(read_data("F1.ARequest.json"))),
                ("F1", sha256(read_data("F2.ARequest.json"))),
            ],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            result = run_machine(request, config)
            self.assertIsInstance(result, InputRejection, result)
            self.assertEqual(result.reason, "duplicate contributor")
            self.assertFalse(os.path.exists(config["anchor_path"].replace("/", os.sep)))
            ledger = config["section_root"] + "/ledger"
            self.assertFalse(os.path.isdir(ledger.replace("/", os.sep)))

    def test_t28_distinct_fixture_bundles_still_accepted(self):
        with tempfile.TemporaryDirectory() as temp:
            result = run_machine(
                read_data("T28.MachineRequest.json"),
                fixture_config(temp, self.compiled),
            )
            self.assertIsInstance(result, MachineRun, result)
            self.assertEqual(_payload(result)["status"][0]["completed"], 6)

    def test_substituted_call_metadata_rejected_before_launch(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            config["calls"][("FA", "emit_a")]["command"] = "take_b"
            result = run_machine(request, config)
            self.assertIsInstance(result, InputRejection, result)
            self.assertFalse(os.path.exists(config["anchor_path"].replace("/", os.sep)))

    def test_p17_03_store_exception_is_trust_refusal(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            with patch(
                "project10_integration.route_stage.store",
                side_effect=OSError("injected STORE failure"),
            ):
                result = run_machine(request, config)
            self.assertIsInstance(result, TrustRefusal, result)

    def test_output_store_exception_including_last_stage_is_trust_refusal(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            with patch(
                "project10_integration.invoke.store",
                side_effect=OSError("injected output STORE failure"),
            ):
                result = run_machine(request, config)
            self.assertIsInstance(result, TrustRefusal, result)

    def test_p17_04_blocked_edge_unperformed_checks(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a"), ("F1", "B", "FB", "take_b")],
            [("F1", "B", "A", "E-AB", "required")],
        )
        previous = os.environ.get("P10_A_STATUS")
        os.environ["P10_A_STATUS"] = "absent"
        try:
            with tempfile.TemporaryDirectory() as temp:
                result = run_machine(request, fixture_config(temp, self.compiled))
        finally:
            if previous is None:
                os.environ.pop("P10_A_STATUS", None)
            else:
                os.environ["P10_A_STATUS"] = previous
        self.assertIsInstance(result, MachineRun, result)
        items = {
            row["check"]: row
            for row in _payload(result)["edge_items"]
            if row["edge_id"] == "E-AB"
        }
        self.assertEqual(len(items), 7)
        for check in ("X.V3", "X.V4", "units"):
            self.assertFalse(items[check]["passed"])
            self.assertEqual(items[check]["detail"], "not-performed")
        self.assertTrue(items["X.V1"]["passed"])
        self.assertEqual(
            _payload(result)["status"][0]["status"],
            "complete-with-nonexistence",
        )

    def test_p17_05_stale_config_after_success_is_control(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            first = run_machine(request, config)
            self.assertIsInstance(first, MachineRun, first)
            second = run_machine(request, config)
            self.assertIsInstance(second, TrustRefusal, second)

    def test_p17_06_preexisting_temp_link_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            root = temp.replace("\\", "/")
            target = root + "/unrelated.txt"
            with open(target.replace("/", os.sep), "wb") as handle:
                handle.write(b"DO NOT CHANGE")
            link = root + "/anchor.json.tmp"
            try:
                os.symlink(target.replace("/", os.sep), link.replace("/", os.sep))
            except OSError as error:
                self.skipTest("symlink privilege unavailable: " + str(error))
            result = persist_anchor(root + "/anchor.json", 1, "a" * 64)
            self.assertIsInstance(result, TrustRefusal, result)
            with open(target.replace("/", os.sep), "rb") as handle:
                self.assertEqual(handle.read(), b"DO NOT CHANGE")
            self.assertFalse(os.path.lexists((root + "/anchor.json").replace("/", os.sep)))

    def test_anchor_hard_link_destination_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            root = temp.replace("\\", "/")
            target = root + "/unrelated.txt"
            with open(target.replace("/", os.sep), "wb") as handle:
                handle.write(b"DO NOT CHANGE")
            dest = root + "/anchor.json"
            try:
                os.link(target.replace("/", os.sep), dest.replace("/", os.sep))
            except OSError as error:
                self.skipTest("hard link unavailable: " + str(error))
            result = persist_anchor(dest, 1, "a" * 64)
            self.assertIsInstance(result, TrustRefusal, result)
            with open(target.replace("/", os.sep), "rb") as handle:
                self.assertEqual(handle.read(), b"DO NOT CHANGE")

    def test_malformed_anchor_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            path = temp.replace("\\", "/") + "/anchor.json"
            with open(path.replace("/", os.sep), "wb") as handle:
                handle.write(b'{"seq":1,"head":"nope"}\n')
            result = persist_anchor(path, 1, "a" * 64)
            self.assertIsInstance(result, TrustRefusal, result)
            with open(path.replace("/", os.sep), "rb") as handle:
                self.assertEqual(handle.read(), b'{"seq":1,"head":"nope"}\n')

    def test_p17_08_wrong_expected_writer_and_digest_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            opened = open_configuration(config)
            runtime = RuntimeContainer(opened)
            fixture = read_data("F1.ARequest.json")
            context = fixture_context(runtime.rules_sha256, "emit_a", sha256(fixture), "A")
            outcome = store(
                "input",
                fixture_or_edge_bytes=fixture,
                source_context=context,
                offered_bytes=fixture,
                section_root=config["section_root"],
                rule_bytes=runtime.rule_bytes,
                architecture_bytes=runtime.architecture_bytes,
                rules_sha256=runtime.rules_sha256,
                architecture_sha256=runtime.architecture_sha256,
            )
            self.assertEqual(outcome.status, "accepted")
            result = verify_append_and_readback(
                outcome, config["section_root"], 0, "", runtime, config["anchor_path"],
                {
                    "bundle": "ARequest",
                    "ruleset_id": "p10-test",
                    "writer": "edge",
                    "sha256": "0" * 64,
                },
            )
            self.assertIsInstance(result, TrustRefusal, result)
            self.assertFalse(os.path.exists(config["anchor_path"].replace("/", os.sep)))

    def test_wrong_expected_run_identity_refused(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            first = run_machine(request, config)
            self.assertIsInstance(first, MachineRun, first)
            opened = open_configuration(config)
            runtime = RuntimeContainer(opened)
            from machine_sorter.store import verify_ledger_snapshot
            snapshot = verify_ledger_snapshot(config["section_root"])
            stored_head = first.evidence["head"]
            class Fake:
                status = "accepted"
                seq = first.evidence["seq"]
                head = stored_head
                sha256 = snapshot[str(first.evidence["seq"]) + ".json"][3]["sha256"]
                size = snapshot[str(first.evidence["seq"]) + ".json"][3]["size"]
            result = verify_append_and_readback(
                Fake(), config["section_root"], first.evidence["seq"] - 1,
                snapshot[str(first.evidence["seq"]) + ".json"][3].get(
                    "previous_entry_sha256"
                ) or "",
                runtime, config["anchor_path"],
                {
                    "bundle": "AResult",
                    "ruleset_id": "p10-test",
                    "writer_kind": "invocation",
                    "sha256": Fake.sha256,
                    "run_id": "0" * 32,
                    "component": "FA",
                    "command": "emit_a",
                },
            )
            self.assertIsInstance(result, TrustRefusal, result)

    def test_p17_07_t28_report_matches_independent_sort(self):
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            result = run_machine(read_data("T28.MachineRequest.json"), config)
            self.assertIsInstance(result, MachineRun, result)
            tagged = tag(
                result.report_bytes,
                config["coordinator_rule_bytes"],
                config["coordinator_architecture_bytes"],
                config["coordinator_rules_sha256"],
                config["coordinator_architecture_sha256"],
                "MachineReport",
            )
            sorted_result = sort(
                tagged,
                invocation(config["coordinator_rules_sha256"], "P10", "machine", "b" * 32),
                config["coordinator_rule_bytes"],
                config["coordinator_architecture_bytes"],
                config["coordinator_rules_sha256"],
                config["coordinator_architecture_sha256"],
            )
            self.assertTrue(sorted_result.accepted)
            self.assertEqual(sorted_result.document_bytes, result.report_bytes)

    def test_t28_orequest_matches_assembled_witness_after_dynamic_fields(self):
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            result = run_machine(read_data("T28.MachineRequest.json"), config)
            self.assertIsInstance(result, MachineRun, result)
            stages = {
                (row["fixture_id"], row["stage_id"]): row
                for row in _payload(result)["stages"]
            }
            root = config["section_root"] + "/sections/p10-test/ORequest"
            stored = None
            for name in os.listdir(root.replace("/", os.sep)):
                if name.endswith(".json"):
                    with open((root + "/" + name).replace("/", os.sep), "rb") as handle:
                        stored = handle.read()
            self.assertIsNotNone(stored)
            witness = json.loads(read_data("F1.ORequest.assembled.present.json"))
            actual = json.loads(stored)
            producer_run = stages[("F1", "A")]["run_id"]
            producer_root = config["section_root"] + "/sections/p10-test/AResult"
            producer_bytes = None
            for name in os.listdir(producer_root.replace("/", os.sep)):
                if name.endswith(".json"):
                    with open(
                        (producer_root + "/" + name).replace("/", os.sep), "rb",
                    ) as handle:
                        producer_bytes = handle.read()
            digest = sha256(producer_bytes)
            for row in witness["payload"]["sources"]:
                row["source_run"] = producer_run
                row["source_document_sha256"] = digest
            self.assertEqual(actual["payload"]["seed"], witness["payload"]["seed"])
            self.assertEqual(actual["payload"]["token"], witness["payload"]["token"])
            self.assertEqual(actual["payload"]["sources"], witness["payload"]["sources"])

    def test_copied_output_value_mismatch_refuses_publication(self):
        from machine_sorter.container import open_container, read_rules
        from project10_integration.invoke import verify_output_provenance

        rules = read_data("p10-test.rules.json")
        architecture = read_data("p10-test.architecture.json")
        container = open_container(
            rules, architecture, sha256(rules), sha256(architecture),
        )
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a"), ("F1", "B", "FB", "take_b")],
            [("F1", "B", "A", "E-AB", "required")],
        )
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            result = run_machine(request, config)
            self.assertIsInstance(result, MachineRun, result)
            opened = open_configuration(config)
            root = config["section_root"] + "/sections/p10-test"
            bodies = {}
            for bundle in ("BRequest", "BResult"):
                folder = root + "/" + bundle
                for name in os.listdir(folder.replace("/", os.sep)):
                    if name.endswith(".json"):
                        with open(
                            (folder + "/" + name).replace("/", os.sep), "rb",
                        ) as handle:
                            bodies[bundle] = handle.read()
            loaded_input = decode_document(
                bodies["BRequest"],
                registry_for(opened.test_registries, "BRequest"),
            )
            decoded = decode_document(
                bodies["BResult"],
                registry_for(opened.test_registries, "BResult"),
            )
            self.assertIs(type(loaded_input), Document)
            self.assertIs(type(decoded), Document)
            ok, detail = verify_output_provenance(
                opened, {"command": "take_b"}, decoded, loaded_input,
            )
            self.assertTrue(ok, detail)
            mutated = bodies["BResult"].replace(b'"value":7', b'"value":8')
            forged = decode_document(
                mutated, registry_for(opened.test_registries, "BResult"),
            )
            self.assertIs(type(forged), Document)
            ok, detail = verify_output_provenance(
                opened, {"command": "take_b"}, forged, loaded_input,
            )
            self.assertFalse(ok)
            self.assertEqual(detail, "copied output value mismatch")
            local = decode_document(
                read_data("F1.AResult.ok.json"),
                registry_for(opened.test_registries, "AResult"),
            )
            ok, detail = verify_output_provenance(
                opened, {"command": "emit_a"}, local, loaded_input,
            )
            self.assertTrue(ok, detail)
            self.assertEqual(detail, "local-output-no-applicable-sourcerefs")

    def test_final_mutation_after_blocked_last_stage_is_trust_refusal(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a"), ("F1", "B", "FB", "take_b")],
            [("F1", "B", "A", "E-AB", "required")],
        )
        previous = os.environ.get("P10_A_STATUS")
        os.environ["P10_A_STATUS"] = "absent"
        try:
            with tempfile.TemporaryDirectory() as temp:
                config = fixture_config(temp, self.compiled)
                seen = {"blocked_consumer": False}
                real_route = __import__(
                    "project10_integration.coordinator",
                    fromlist=["route_contributions"],
                ).route_contributions
                real_snapshot = __import__(
                    "project10_integration.coordinator",
                    fromlist=["load_trusted_snapshot"],
                ).load_trusted_snapshot

                def wrapped_route(opened, stage, *args, **kwargs):
                    result = real_route(opened, stage, *args, **kwargs)
                    if stage["stage_id"] == "B":
                        seen["blocked_consumer"] = True
                    return result

                def wrapped_snapshot(section_root, trusted_seq, trusted_head):
                    if seen["blocked_consumer"]:
                        root = config["section_root"] + "/sections/p10-test/AResult"
                        if os.path.isdir(root.replace("/", os.sep)):
                            for name in os.listdir(root.replace("/", os.sep)):
                                if name.endswith(".json"):
                                    target = (root + "/" + name).replace("/", os.sep)
                                    with open(target, "ab") as handle:
                                        handle.write(b" ")
                    return real_snapshot(section_root, trusted_seq, trusted_head)

                with patch(
                    "project10_integration.coordinator.route_contributions",
                    wrapped_route,
                ), patch(
                    "project10_integration.coordinator.load_trusted_snapshot",
                    wrapped_snapshot,
                ):
                    result = run_machine(request, config)
        finally:
            if previous is None:
                os.environ.pop("P10_A_STATUS", None)
            else:
                os.environ["P10_A_STATUS"] = previous
        self.assertIsInstance(result, TrustRefusal, result)
