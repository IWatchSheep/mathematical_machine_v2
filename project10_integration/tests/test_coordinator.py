"""Coordinator fixture and admission tests. Expected rows are design-fixed."""

import os
import tempfile
import unittest
from unittest.mock import patch

from machine_exchange import Document, decode_document
from machine_sorter import assemble, generate, route
from machine_sorter.container import read_rules
from machine_sorter.generate import registry_for
from machine_sorter.route import PresentSource, RouteOutcome, StageContext
from machine_sorter.support import WriterContext
from machine_runner import Runner

from project10_integration import (
    ConfigurationRefusal,
    InputRejection,
    MachineRun,
    TrustRefusal,
    run_machine,
)
from project10_integration.report import payload_of
from project10_integration.schedule import apply_producer_defects
from project10_integration.tests.helpers import (
    compile_fixture,
    encode_machine_request,
    fixture_config,
    read_data,
    real_config,
    sha256,
)


def _payload(result):
    return payload_of(result.report)


def _stages(result):
    return {row["stage_id"]: row for row in _payload(result)["stages"]}


class Admission(unittest.TestCase):
    def test_t01_real_mode_no_launch(self):
        with tempfile.TemporaryDirectory() as temp:
            config = real_config(temp)
            result = run_machine(read_data("T01.MachineRequest.json"), config)
            self.assertIsInstance(result, MachineRun, result)
            payload = _payload(result)
            stages = payload["stages"]
            self.assertEqual(len(stages), 10)
            self.assertEqual(payload["status"][0]["status"], "incomplete")
            self.assertEqual(payload["status"][0]["not_run"], 10)
            self.assertEqual(payload["status"][0]["completed"], 0)
            reasons = {row["stage_id"]: row["reason"] for row in stages}
            self.assertEqual(reasons["P01.count"], "not-integrated")
            self.assertEqual(reasons["P03.merge"], "unavailable")
            for row in stages:
                self.assertEqual(row["schedule"], "not-run")
                self.assertNotIn("run_id", row)
                self.assertNotIn("blocked_by", row)
            self.assertEqual(result.evidence["launches"], 0)
            self.assertEqual(result.evidence["mode"], "real")
            self.assertEqual(
                result.report_bytes, read_data("T01.MachineReport.json"),
            )

    def test_t27_broken_inventory_is_configuration_refusal(self):
        with tempfile.TemporaryDirectory() as temp:
            config = real_config(temp)
            mutated = bytearray(config["inventory_bytes"])
            mutated[10] = mutated[10] ^ 1
            config["inventory_bytes"] = bytes(mutated)
            result = run_machine(read_data("T01.MachineRequest.json"), config)
            self.assertIsInstance(result, ConfigurationRefusal)

    def test_changed_inventory_and_forged_edges(self):
        with tempfile.TemporaryDirectory() as temp:
            config = real_config(temp)
            mutated = bytearray(config["inventory_bytes"])
            mutated[-2] = mutated[-2] ^ 1
            config["inventory_bytes"] = bytes(mutated)
            request = read_data("T01.MachineRequest.json").replace(
                config["inventory_sha256"].encode("ascii"),
                sha256(bytes(mutated)).encode("ascii"),
            )
            result = run_machine(request, config)
            self.assertIsInstance(result, ConfigurationRefusal)

    def test_registry_handoff_uses_registry_for(self):
        rules = read_rules(read_data("p10.coordinator.rules.json"))
        registries = generate(rules)
        self.assertFalse(hasattr(generate, "registry_for"))
        decoded = decode_document(
            read_data("T01.MachineRequest.json"),
            registry_for(registries, "MachineRequest"),
        )
        self.assertIs(type(decoded), Document)

    def test_empty_request_is_input_rejection(self):
        with tempfile.TemporaryDirectory() as temp:
            result = run_machine(b"{}", real_config(temp))
            self.assertIsInstance(result, InputRejection)

    def test_t21_fixture_against_real_registry(self):
        rules = read_rules(read_data("p10.coordinator.rules.json"))
        decoded = decode_document(
            read_data("F1.AResult.ok.json"),
            registry_for(generate(rules), "MachineReport"),
        )
        self.assertIsNot(type(decoded), Document)


class FixtureRuns(unittest.TestCase):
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

    def _run_bytes(self, request, config_mutator=None, **env):
        previous = {key: os.environ.get(key) for key in env}
        os.environ.update(env)
        temp = tempfile.TemporaryDirectory()
        try:
            config = fixture_config(temp.name, self.compiled)
            if config_mutator is not None:
                config_mutator(config)
            result = run_machine(request, config)
            return result, config, temp
        finally:
            for key, value in previous.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value

    def _run(self, request_name, **env):
        return self._run_bytes(read_data(request_name), **env)

    def test_t02_supported_subset(self):
        def mark_b(config):
            config["availability"][("FB", "take_b", "fixture")] = "unavailable"

        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [
                ("F1", "A", "FA", "emit_a"),
                ("F1", "B", "FB", "take_b"),
                ("F1", "C", "FC", "join_c"),
            ],
            [
                ("F1", "B", "A", "E-AB", "required"),
                ("F1", "C", "B", "E-BC", "required"),
                ("F1", "C", "A", "E-AC", "optional"),
            ],
        )
        result, config, temp = self._run_bytes(request, mark_b)
        try:
            self.assertIsInstance(result, MachineRun, result)
            stages = _stages(result)
            self.assertEqual(stages["A"]["schedule"], "completed")
            self.assertEqual(stages["B"]["schedule"], "not-run")
            self.assertEqual(stages["B"]["reason"], "unavailable")
            self.assertNotIn("blocked_by", stages["B"])
            self.assertEqual(stages["C"]["schedule"], "not-run")
            self.assertEqual(stages["C"]["blocked_by"], "B")
            self.assertEqual(_payload(result)["status"][0]["status"], "incomplete")
            self.assertEqual(result.evidence["launches"], 1)
            self.assertNotIn("run_id", stages["B"])
            self.assertNotIn("run_id", stages["C"])
        finally:
            temp.cleanup()

    def test_t03_required_route(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a"), ("F1", "B", "FB", "take_b")],
            [("F1", "B", "A", "E-AB", "required")],
        )
        result, config, temp = self._run_bytes(request)
        try:
            self.assertIsInstance(result, MachineRun, result)
            stages = _stages(result)
            self.assertEqual(stages["A"]["schedule"], "completed")
            self.assertEqual(stages["B"]["schedule"], "completed")
            self.assertEqual(_payload(result)["status"][0]["completed"], 2)
            self.assertEqual(_payload(result)["status"][0]["status"], "complete")
            edges = _payload(result)["edges"]
            self.assertEqual(edges[0]["from_run"], stages["A"]["run_id"])
            self.assertEqual(edges[0]["to_run"], stages["B"]["run_id"])
            self.assertEqual(edges[0]["outcome"], "routed")
            items = [
                row for row in _payload(result)["edge_items"]
                if row["edge_id"] == "E-AB"
            ]
            self.assertEqual(len(items), 7)
            self.assertTrue(all(row["passed"] for row in items))
        finally:
            temp.cleanup()

    def test_t04_required_block(self):
        result, config, temp = self._run(
            "F1.subset.MachineRequest.json", P10_A_STATUS="absent",
        )
        try:
            self.assertIsInstance(result, MachineRun, result)
            stages = _stages(result)
            self.assertEqual(stages["A"]["schedule"], "completed")
            self.assertEqual(stages["B"]["schedule"], "blocked")
            self.assertEqual(stages["B"]["blocked_by"], "A")
            self.assertEqual(stages["C"]["schedule"], "blocked")
            self.assertEqual(stages["C"]["blocked_by"], "B")
            self.assertNotIn("run_id", stages["B"])
            self.assertNotIn("run_id", stages["C"])
            self.assertEqual(
                _payload(result)["status"][0]["status"],
                "complete-with-nonexistence",
            )
            edge = [
                row for row in _payload(result)["edges"] if row["edge_id"] == "E-AB"
            ][0]
            self.assertEqual(edge["from_run"], stages["A"]["run_id"])
            self.assertNotIn("to_run", edge)
        finally:
            temp.cleanup()

    def test_t05_optional_absence_with_seed(self):
        result, config, temp = self._run(
            "T05.MachineRequest.json", P10_A_STATUS="absent",
        )
        try:
            self.assertIsInstance(result, MachineRun, result)
            stages = _stages(result)
            self.assertEqual(stages["A"]["schedule"], "completed")
            self.assertEqual(stages["O"]["schedule"], "completed")
            self.assertEqual(
                _payload(result)["status"][0]["status"],
                "complete-with-nonexistence",
            )
            notes = [row["text"] for row in _payload(result)["notes"]]
            self.assertTrue(
                any("optional input absent: blocked by A" in text for text in notes)
            )
            stored = None
            root = config["section_root"] + "/sections/p10-test/ORequest"
            for name in os.listdir(root.replace("/", os.sep)):
                if name.endswith(".json"):
                    with open(
                        (root + "/" + name).replace("/", os.sep), "rb",
                    ) as handle:
                        stored = handle.read()
            self.assertEqual(stored, read_data("F1.ORequest.assembled.absent.json"))
        finally:
            temp.cleanup()

    def test_t05_missing_o_fixture_rejected_before_launch(self):
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            config["fixture_documents"].pop(sha256(read_data("F1.ORequest.json")))
            result = run_machine(read_data("T05.MachineRequest.json"), config)
            self.assertIsInstance(result, InputRejection)

    def test_t06_optional_upstream_failure(self):
        result, config, temp = self._run(
            "T05.MachineRequest.json", P10_FAIL_COMMAND="emit_a",
        )
        try:
            self.assertIsInstance(result, MachineRun, result)
            stages = _stages(result)
            self.assertEqual(stages["A"]["schedule"], "failed")
            self.assertEqual(stages["O"]["schedule"], "not-run")
            self.assertNotIn("run_id", stages["O"])
            self.assertEqual(_payload(result)["status"][0]["status"], "incomplete")
        finally:
            temp.cleanup()

    def test_t08_mixed_block_and_mismatch(self):
        request = encode_machine_request(
            [
                ("F1", sha256(read_data("F1.ARequest.json"))),
                ("F1", sha256(read_data("F1.DRequest.json"))),
            ],
            [
                ("F1", "A", "FA", "emit_a"),
                ("F1", "D", "FD", "emit_d"),
                ("F1", "E", "FE", "pair_e"),
            ],
            [
                ("F1", "E", "A", "E-AE", "required"),
                ("F1", "E", "D", "E-DE", "required"),
            ],
        )
        real_route = route

        def mixed(producer_bytes, edge_id, *args, **kwargs):
            outcome = real_route(producer_bytes, edge_id, *args, **kwargs)
            if edge_id == "E-DE" and type(outcome) is RouteOutcome:
                return RouteOutcome(
                    "routed", outcome.records, outcome.rejections,
                    outcome.csv_bytes, ("copied-value",), (), outcome.step,
                    outcome.sources,
                )
            return outcome

        with patch("project10_integration.route_stage.route", side_effect=mixed):
            result, config, temp = self._run_bytes(
                request, P10_A_STATUS="absent",
            )
        try:
            self.assertIsInstance(result, MachineRun, result)
            stages = _stages(result)
            self.assertEqual(stages["A"]["schedule"], "completed")
            self.assertEqual(stages["D"]["schedule"], "completed")
            self.assertEqual(stages["E"]["schedule"], "routing-error")
            self.assertNotIn("run_id", stages["E"])
        finally:
            temp.cleanup()

    def test_t09_incomplete_routed_outcome(self):
        real_route = route

        def incomplete(producer_bytes, edge_id, *args, **kwargs):
            outcome = real_route(producer_bytes, edge_id, *args, **kwargs)
            if type(outcome) is RouteOutcome and outcome.complete:
                return RouteOutcome(
                    "routed", outcome.records, (), b"", ("problem",), (),
                    outcome.step, outcome.sources,
                )
            return outcome

        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a"), ("F1", "B", "FB", "take_b")],
            [("F1", "B", "A", "E-AB", "required")],
        )
        with patch("project10_integration.route_stage.route", side_effect=incomplete):
            result, config, temp = self._run_bytes(request)
        try:
            self.assertIsInstance(result, MachineRun, result)
            self.assertEqual(_stages(result)["B"]["schedule"], "routing-error")
            self.assertNotIn("run_id", _stages(result)["B"])
        finally:
            temp.cleanup()

    def test_t10_false_mathematical_block(self):
        real_route = route

        def false_block(producer_bytes, edge_id, *args, **kwargs):
            outcome = real_route(producer_bytes, edge_id, *args, **kwargs)
            if edge_id == "E-AB":
                return RouteOutcome("blocked")
            return outcome

        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a"), ("F1", "B", "FB", "take_b")],
            [("F1", "B", "A", "E-AB", "required")],
        )
        with patch("project10_integration.route_stage.route", side_effect=false_block):
            result, config, temp = self._run_bytes(request)
        try:
            self.assertIsInstance(result, MachineRun, result)
            # Digest still matches, so a bare blocked outcome without verified
            # producer identity is not accepted as mathematical absence.
            self.assertEqual(_stages(result)["B"]["schedule"], "routing-error")
        finally:
            temp.cleanup()

    def test_t11_binding_refusals(self):
        cases = []
        cases.append(encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a"), ("F1", "B", "FB", "take_b")],
            [("F1", "B", "A", "E-AB", "optional")],
        ))
        cases.append(encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "B", "FB", "take_b")],
            [("F1", "B", "A", "E-AB", "required")],
        ))
        cases.append(encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FB", "emit_a")],
            [],
        ))
        for request in cases:
            with tempfile.TemporaryDirectory() as temp:
                result = run_machine(request, fixture_config(temp, self.compiled))
                self.assertIsInstance(result, InputRejection, result)

    def test_t12_assemble_conflict(self):
        rules = read_data("p10-test.rules.json")
        architecture = read_data("p10-test.architecture.json")
        left = read_data("F1.AResult.ok.json")
        right = (
            b'{"format":"machine_exchange","format_version":"1.0.0",'
            b'"payload":{"token":[{"status":"ok","token_id":"t1","type":"Token",'
            b'"value":8}],"type":"AResult"},"schema":"p10-test.schema",'
            b'"schema_version":"1.0.0"}'
        )
        context_left = WriterContext(
            "edge", sha256(rules), command="take_b", edge_id="E-AB",
            from_run="a" * 32, to_stage="B", fixture_id="F1",
        )
        context_right = WriterContext(
            "edge", sha256(rules), command="take_b", edge_id="E-AB",
            from_run="b" * 32, to_stage="B", fixture_id="F1",
        )
        assembled = assemble(
            (
                PresentSource("left", "edge", context_left, left, edge_id="E-AB"),
                PresentSource("right", "edge", context_right, right, edge_id="E-AB"),
            ),
            ("left", "right"),
            rules, architecture, sha256(rules), sha256(architecture),
            StageContext("BRequest", "FB", "take_b"),
        )
        accepted = getattr(assembled, "accepted", False)
        self.assertFalse(accepted)

    def test_t13_unsealed_prepare(self):
        def tamper(config):
            path = config["calls"][("FA", "emit_a")]["artifact_path"] + "/" + (
                "child.exe" if os.name == "nt" else "child"
            )
            with open(path.replace("/", os.sep), "ab") as handle:
                handle.write(b"x")

        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        result, config, temp = self._run_bytes(request, tamper)
        try:
            self.assertIsInstance(result, MachineRun, result)
            stage = _stages(result)["A"]
            self.assertEqual(stage["schedule"], "not-run")
            self.assertEqual(stage["reason"], "prepare-refused")
            self.assertNotIn("run_id", stage)
            self.assertTrue(result.evidence["attempts"])
            self.assertEqual(result.evidence["attempts"][0]["prepare"], "refused")
        finally:
            temp.cleanup()

    def test_t14_artifact_tamper_after_prepare(self):
        original = Runner.execute

        def tamper_then_execute(self, run_id):
            invocation = self._invocations[run_id]
            path = invocation.artifact_path + "/" + invocation.executable_path
            with open(path.replace("/", os.sep), "ab") as handle:
                handle.write(b"y")
            return original(self, run_id)

        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with patch.object(Runner, "execute", tamper_then_execute):
            result, config, temp = self._run_bytes(request)
        try:
            self.assertIsInstance(result, MachineRun, result)
            stage = _stages(result)["A"]
            self.assertEqual(stage["schedule"], "failed")
            self.assertEqual(stage["execution"], "artifact-refused")
            self.assertEqual(stage["publication"], "refused")
            self.assertIn("run_id", stage)
        finally:
            temp.cleanup()

    def test_t15_publication_refused_after_ok(self):
        original = Runner.execute

        def mutate_output(self, run_id):
            result = original(self, run_id)
            path = self._invocations[run_id].work_directory + "/output.json"
            with open(path.replace("/", os.sep), "ab") as handle:
                handle.write(b" ")
            return result

        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        with patch.object(Runner, "execute", mutate_output):
            result, config, temp = self._run_bytes(request)
        try:
            self.assertIsInstance(result, MachineRun, result)
            stage = _stages(result)["A"]
            self.assertEqual(stage["schedule"], "failed")
            self.assertEqual(stage["execution"], "ok")
            self.assertEqual(stage["publication"], "refused")
        finally:
            temp.cleanup()

    def test_t16_substituted_destination_request(self):
        from machine_sorter import store
        from machine_sorter.support import WriterContext as Context

        fixture = read_data("F1.ARequest.json")
        rules = read_data("p10-test.rules.json")
        architecture = read_data("p10-test.architecture.json")
        context = Context(
            "fixture", sha256(rules), command="emit_a",
            fixture_document_sha256=sha256(fixture), to_stage="A",
            fixture_id="F1",
        )
        with tempfile.TemporaryDirectory() as temp:
            root = temp.replace("\\", "/")
            stored = store(
                "input",
                fixture_or_edge_bytes=fixture + b" ",
                source_context=context,
                offered_bytes=fixture,
                section_root=root,
                rule_bytes=rules,
                architecture_bytes=architecture,
                rules_sha256=sha256(rules),
                architecture_sha256=sha256(architecture),
            )
            self.assertNotEqual(stored.status, "accepted")

    def test_t17_head_advance(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a")],
            [],
        )
        result, config, temp = self._run_bytes(request)
        try:
            self.assertIsInstance(result, MachineRun, result)
            self.assertEqual(result.evidence["seq"], 2)
            self.assertTrue(result.evidence["head"])
            with open(config["anchor_path"].replace("/", os.sep), "rb") as handle:
                anchor = handle.read().decode("utf-8")
            self.assertIn(result.evidence["head"], anchor)
        finally:
            temp.cleanup()

    def test_t20_fixture_provenance(self):
        result, config, temp = self._run("F1.subset.MachineRequest.json")
        try:
            self.assertIsInstance(result, MachineRun, result)
            contribs = _payload(result)["contributions"]
            fixture_rows = [row for row in contribs if row["source"] == "fixture"]
            edge_rows = [row for row in contribs if row["source"] == "edge"]
            self.assertTrue(fixture_rows)
            self.assertTrue(all("from_run" not in row for row in fixture_rows))
            self.assertTrue(edge_rows)
            stages = _stages(result)
            ab = [row for row in edge_rows if row["edge_id"] == "E-AB"][0]
            self.assertEqual(ab["from_run"], stages["A"]["run_id"])
            root = config["section_root"] + "/sections/p10-test/BRequest"
            body = None
            for name in os.listdir(root.replace("/", os.sep)):
                if name.endswith(".json"):
                    with open(
                        (root + "/" + name).replace("/", os.sep), "rb",
                    ) as handle:
                        body = handle.read()
            self.assertIsNotNone(body)
            self.assertIn(b'"origin":"upstream"', body)
            self.assertIn(stages["A"]["run_id"].encode("ascii"), body)
        finally:
            temp.cleanup()

    def test_t22_two_fixtures(self):
        request = encode_machine_request(
            [
                ("F1", sha256(read_data("F1.ARequest.json"))),
                ("F2", sha256(read_data("F2.ARequest.json"))),
            ],
            [
                ("F1", "A", "FA", "emit_a"),
                ("F2", "A", "FA", "emit_a"),
            ],
            [],
        )
        result, config, temp = self._run_bytes(request)
        try:
            self.assertIsInstance(result, MachineRun, result)
            rows = _payload(result)["stages"]
            self.assertEqual(len(rows), 2)
            self.assertEqual({row["fixture_id"] for row in rows}, {"F1", "F2"})
            self.assertEqual(rows[0]["fixture_id"], "F1")
            self.assertNotEqual(rows[0]["run_id"], rows[1]["run_id"])
            self.assertEqual(_payload(result)["status"][0]["completed"], 2)
        finally:
            temp.cleanup()

    def test_t23_deterministic_repeat(self):
        request = encode_machine_request(
            [("F1", sha256(read_data("F1.ARequest.json")))],
            [("F1", "A", "FA", "emit_a"), ("F1", "B", "FB", "take_b")],
            [("F1", "B", "A", "E-AB", "required")],
        )
        first, config1, temp1 = self._run_bytes(request)
        second, config2, temp2 = self._run_bytes(request)
        try:
            self.assertIsInstance(first, MachineRun, first)
            self.assertIsInstance(second, MachineRun, second)
            left = [
                (row["stage_id"], row["schedule"])
                for row in _payload(first)["stages"]
            ]
            right = [
                (row["stage_id"], row["schedule"])
                for row in _payload(second)["stages"]
            ]
            self.assertEqual(left, right)
            self.assertNotEqual(
                _stages(first)["A"]["run_id"], _stages(second)["A"]["run_id"],
            )
        finally:
            temp1.cleanup()
            temp2.cleanup()

    def test_t24_restricted_n4_shape(self):
        result, config, temp = self._run(
            "F1.subset.MachineRequest.json", P10_A_STATUS="absent",
        )
        try:
            stages = _stages(result)
            self.assertEqual(stages["A"]["schedule"], "completed")
            self.assertEqual(stages["B"]["schedule"], "blocked")
            self.assertEqual(stages["C"]["schedule"], "blocked")
            self.assertEqual(
                _payload(result)["status"][0]["status"],
                "complete-with-nonexistence",
            )
        finally:
            temp.cleanup()

    def test_t25_restricted_n11_shape(self):
        result, config, temp = self._run(
            "F1.subset.MachineRequest.json", P10_C_STATUS="incomplete",
        )
        try:
            self.assertIsInstance(result, MachineRun, result)
            stages = _stages(result)
            self.assertEqual(stages["C"]["schedule"], "completed")
            self.assertEqual(_payload(result)["status"][0]["status"], "complete")
        finally:
            temp.cleanup()

    def test_t26_optional_absence_with_seed(self):
        self.test_t05_optional_absence_with_seed()

    def test_t26b_payload_incomplete_separate(self):
        result, config, temp = self._run(
            "F1.subset.MachineRequest.json", P10_C_STATUS="incomplete",
        )
        try:
            self.assertEqual(_payload(result)["status"][0]["status"], "complete")
            self.assertNotEqual(
                _payload(result)["status"][0]["status"],
                "complete-with-nonexistence",
            )
        finally:
            temp.cleanup()

    def test_t28_six_stage_fixture_run(self):
        result, config, temp = self._run("T28.MachineRequest.json")
        try:
            self.assertIsInstance(result, MachineRun, result)
            payload = _payload(result)
            self.assertEqual(payload["status"][0]["status"], "complete")
            self.assertEqual(payload["status"][0]["completed"], 6)
            self.assertEqual(result.evidence["mode"], "fixture")
            self.assertEqual(result.evidence["launches"], 6)
            run_ids = [row["run_id"] for row in payload["stages"]]
            self.assertEqual(len(set(run_ids)), 6)
            for row in payload["stages"]:
                self.assertEqual(row["schedule"], "completed")
                self.assertEqual(row["execution"], "ok")
                self.assertEqual(row["publication"], "accepted")
            root = config["section_root"] + "/sections/p10-test/ORequest"
            stored = None
            for name in os.listdir(root.replace("/", os.sep)):
                if name.endswith(".json"):
                    with open(
                        (root + "/" + name).replace("/", os.sep), "rb",
                    ) as handle:
                        stored = handle.read()
            self.assertIsNotNone(stored)
            self.assertIn(b'"seed":7', stored)
            self.assertIn(b'"status":"ok"', stored)
        finally:
            temp.cleanup()

    def test_t28_missing_o_fixture_rejected_before_launch(self):
        with tempfile.TemporaryDirectory() as temp:
            config = fixture_config(temp, self.compiled)
            request = read_data("T28.MachineRequest.json")
            o_sha = sha256(read_data("F1.ORequest.json"))
            config["fixture_documents"].pop(o_sha)
            result = run_machine(request, config)
            self.assertIsInstance(result, InputRejection)


class SchedulerInjection(unittest.TestCase):
    def test_t07_defect_wins_over_absence(self):
        recorded = {
            "A": {"schedule": "blocked", "stage": {
                "fixture_id": "F1", "component": "FA", "command": "emit_a",
            }},
            "D": {"schedule": "failed", "stage": {
                "fixture_id": "F1", "component": "FD", "command": "emit_d",
            }},
        }
        requirements = (
            {"requires_stage": "A", "mode": "required", "edge_id": "E-AE"},
            {"requires_stage": "D", "mode": "required", "edge_id": "E-DE"},
        )
        effect, blocked_by, completed, required_blocked, optional_blocked = (
            apply_producer_defects(requirements, recorded)
        )
        self.assertEqual(effect, "not-run")
        self.assertEqual(blocked_by, "D")

    def test_t07b_route_defect_wins(self):
        recorded = {
            "A": {"schedule": "blocked", "stage": {
                "fixture_id": "F1", "component": "FA", "command": "emit_a",
            }},
            "D": {"schedule": "completed", "stage": {
                "fixture_id": "F1", "component": "FD", "command": "emit_d",
            }},
        }
        requirements = (
            {"requires_stage": "A", "mode": "required", "edge_id": "E-AE"},
            {"requires_stage": "D", "mode": "required", "edge_id": "E-DE"},
        )
        effect, blocked_by, completed, required_blocked, optional_blocked = (
            apply_producer_defects(requirements, recorded)
        )
        self.assertEqual(effect, "proceed")
        self.assertEqual(len(required_blocked), 1)
        self.assertEqual(required_blocked[0]["requires_stage"], "A")
