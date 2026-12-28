"""Assignments 38 and 38A. Real-mode P01.count binding, n = 6. New implementation tests.

No test here launches the approved executable. See real_helpers.
"""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from machine_runner import CallerFault, Runner
from machine_runner import core as runner_core
from machine_runner.paths import UNKNOWN, lexical_absolute
from machine_sorter.container import open_container
from machine_sorter.store import StoreOutcome

import project10_integration
from project10_integration import (
    ConfigurationRefusal, InputRejection, MachineRun, TrustRefusal, recover, run_machine,
)
from project10_integration import (
    coordinator, real_config, real_count, real_pins as pins, real_trust,
)
from project10_integration.tests import helpers
from project10_integration.tests.real_helpers import (
    ARCHITECTURE, INSTALLED, OK, REAL_KEY, REQUEST, REQUESTS, RESULT, RULES, STANDIN,
    SUCCESS, Site, after_execute, anchor_bytes, before_execute, design_data, digest,
    error_document, fake_accepted, forge, negative, outcome, store_seam,
)

INITIAL = {
    "stage_id": "P01.count", "fixture_id": "real", "input_store_called": False,
    "output_store_called": False, "execute_attempted": False, "launch_observed": "no",
}
BAD_PRODUCER = RESULT.replace(b'"component":"P01"', b'"component":"P02"')
BAD_ROW = RESULT.replace(b'"partitions":32,', b'"partitions":31,')
CODES = {
    "timeout": (outcome(timed_out=True, exit_code=None), None),
    "start-failed": (outcome(start_failed=True, exit_code=None), None),
    "abnormal-termination": (outcome(exit_code=7), None),
    "internal-error": (outcome(exit_code=1), None),
    "missing-output": (OK, None),
    "invalid-output": (OK, RESULT[:-1]),
}


def filled(record):
    return {key: value for key, value in record.items() if value is not None}


class Bound(unittest.TestCase):
    genuine = False

    def setUp(self):
        self.site = Site(genuine=self.genuine)
        self.addCleanup(self.site.close)

    def refused(self, result, kind, reason=None):
        self.assertIs(type(result), kind, repr(result))
        if reason is not None:
            self.assertEqual(result.reason, reason)
        return result

    def bound_run(self, result, reason=None):
        self.refused(result, TrustRefusal, reason)
        self.assertIs(type(result.evidence), dict)
        return result.evidence["bound_run"]

    def pair(self):
        return real_trust.read_anchor(self.site.anchor.as_posix())

    def seed(self, scope="R02"):
        result = self.site.run(scope)
        self.assertIs(type(result), MachineRun, repr(result))
        self.site.launches.clear()
        return result


class Unbound(unittest.TestCase):
    """R01. The accepted unbound path is unchanged."""

    def config(self, table):
        temp = tempfile.mkdtemp(prefix="p38u")
        self.addCleanup(shutil.rmtree, temp, True)
        config = helpers.real_config(temp)
        if table is not None:
            config["availability"] = table
        return config

    def test_r01_exact_report_for_every_unbound_table(self):
        request = helpers.read_data("T01.MachineRequest.json")
        expected = helpers.read_data("T01.MachineReport.json")
        self.assertEqual(expected, design_data("R01.T01.MachineReport.json"))
        base = self.config(None)["availability"]
        for table in (
            None, {}, {("P01", "count"): "not-integrated"},
            {**base, ("FA", "emit_a", "fixture"): "fixture-only"},
            {("P02", "fit-rows", "real"): "unavailable"},
        ):
            with self.subTest(table=table):
                config = self.config(table)
                with mock.patch.object(runner_core, "run_process", side_effect=AssertionError):
                    result = run_machine(request, config)
                self.assertIs(type(result), MachineRun, repr(result))
                self.assertEqual(result.report_bytes, expected)
                self.assertEqual(result.evidence["launches"], 0)
                self.assertEqual(os.listdir(config["section_root"]), [])
                self.assertFalse(os.path.lexists(config["anchor_path"]))

    def test_unbound_evidence_keys_are_the_accepted_ones(self):
        result = run_machine(helpers.read_data("T01.MachineRequest.json"), self.config(None))
        self.assertEqual(set(result.evidence), {
            "interface_version", "mode", "head", "seq", "attempts", "launches",
            "status", "counts",
        })

    def test_no_table_or_no_mapping_keeps_the_accepted_refusal(self):
        for config in (None, [], {}, {"mode": "real"}, {"mode": 1, "availability": {}},
                       {"mode": "other", "availability": {}}):
            with self.subTest(config=config):
                self.assertIs(type(run_machine(b"{}", config)), ConfigurationRefusal)

    def test_availability_refusal_comes_before_every_other_check(self):
        with mock.patch.object(coordinator, "open_configuration", side_effect=AssertionError):
            result = run_machine(b"{}", {"mode": "real", "availability": {"x": "integrated"}})
        self.assertEqual(result.reason, "malformed availability")

    def test_public_interface_is_unchanged(self):
        self.assertEqual(project10_integration.INTERFACE_VERSION, "1")
        self.assertEqual(set(project10_integration.__all__), {
            "INTERFACE_VERSION", "ConfigurationRefusal", "InputRejection", "MachineRun",
            "TrustRefusal", "recover", "run_machine",
        })


class Availability(unittest.TestCase):
    def test_decision_table(self):
        p, f = ("P01", "count"), ("P02", "fit-rows")
        rp, rf = p + ("real",), f + ("real",)
        conflict = "conflicting availability keys"
        legacy = "legacy availability cannot bind"
        foreign = "foreign integrated command"
        malformed = "malformed availability"
        for table, wanted in (
            ({}, "unbound"),
            ({p: "not-integrated"}, "unbound"),
            ({rp: "not-integrated"}, "unbound"),
            ({rp: "integrated"}, "bound"),
            ({rp: "integrated", p: "integrated"}, "bound"),
            ({rp: "integrated", p + ("fixture",): "unavailable"}, "bound"),
            ({rp: "integrated", p: "unavailable"}, conflict),
            ({rp: "unavailable", p: "integrated"}, conflict),
            ({rf: "unavailable", f: "integrated"}, conflict),
            ({p: "integrated"}, legacy),
            ({f: "integrated"}, legacy),
            ({rf: "integrated"}, foreign),
            ({rp: "not-integrated", rf: "integrated"}, foreign),
            ({rp: "integrated", rf: "integrated"}, foreign),
            ({p + ("fixture",): "integrated"}, malformed),
            ({rp: "fixture-only"}, malformed),
            ({p + ("Real",): "integrated"}, malformed),
            ({rp: "Integrated"}, malformed),
            ({rp: True}, malformed),
            ({rp: None}, malformed),
            ({"P01.count": "integrated"}, malformed),
            ({("P01",): "integrated"}, malformed),
            ({("P01", 1): "integrated"}, malformed),
            ([(rp, "integrated")], malformed),
        ):
            with self.subTest(table=table):
                got = real_config.normalize_real_availability(table)
                self.assertEqual(got if type(got) is str else got.reason, wanted)

    def test_scheduling_gate_uses_only_the_decision(self):
        stage = {"component": "P01", "command": "count"}
        other = {"component": "P05", "command": "census"}
        self.assertEqual(real_config.real_availability(stage, "bound"), ("proceed", None))
        self.assertEqual(real_config.real_availability(stage, "unbound"),
                         ("not-run", "not-integrated"))
        self.assertEqual(real_config.real_availability(other, "bound"),
                         ("not-run", "unavailable"))


class Success(Bound):
    def expected(self, scope, run_id):
        return SUCCESS[scope].replace(STANDIN, run_id.encode())

    def test_r02_and_r03(self):
        for scope, status in (("R02", "incomplete"), ("R03", "complete")):
            with self.subTest(scope=scope), Site() as site:
                before = {p: p.read_bytes() for p in site.version.rglob("*") if p.is_file()}
                result = site.run(scope)
                self.assertIs(type(result), MachineRun, repr(result))
                attempt = result.evidence["attempts"][0]
                self.assertEqual(result.report_bytes, self.expected(scope, attempt["run_id"]))
                self.assertEqual(site.launches, [site.executable.as_posix()])
                files = site.files()
                published = [name for name, body in files.items() if body == RESULT]
                self.assertEqual(published, [
                    "sec/sections/p01.n6/CountResult/" + attempt["run_id"] + ".json"])
                self.assertEqual(sum(name.startswith("sec/sections/") for name in files), 2)
                self.assertEqual(sum(name.startswith("sec/ledger/") for name in files), 2)
                self.assertEqual({p: p.read_bytes() for p in site.version.rglob("*") if p.is_file()}, before)
                evidence = result.evidence
                self.assertEqual(set(evidence), {
                    "interface_version", "mode", "plan_scope", "request_sha256", "availability",
                    "manifest_sha256", "call_digest", "count_request_sha256", "timeout_ms",
                    "seq", "head", "status", "counts", "attempts", "launches"})
                self.assertEqual(
                    (evidence["plan_scope"], evidence["mode"], evidence["status"],
                     evidence["availability"], evidence["launches"], evidence["seq"],
                     evidence["request_sha256"], evidence["timeout_ms"]),
                    (scope, "real", status, "bound", 1, 2, digest(REQUESTS[scope]), 8000))
                self.assertEqual(site.anchor.read_bytes(), anchor_bytes(2, evidence["head"]))

    def test_success_evidence(self):
        attempt = self.site.run().evidence["attempts"][0]
        self.assertEqual(set(attempt), set(real_trust.ATTEMPT_FIELDS))
        for name, value in {
            "input_store_called": True, "input_store_status": "accepted", "input_seq": 1,
            "artifact_findings": (), "prepare": "sealed", "prepare_findings": (),
            "execute_attempted": True, "launch_observed": "yes", "execution": "ok",
            "exit_code": 0, "output_sha256": pins.RESULT_SHA256, "runner_findings": (),
            "error_document_sha256": None, "output_store_called": True,
            "output_store_status": "accepted", "publication_rows": "not-exposed",
            "publication_accepted": None, "output_seq": 2,
        }.items():
            self.assertEqual(attempt[name], value, name)
        self.assertRegex(attempt["input_instance_id"], r"\Ain-[0-9a-f]{32}\Z")
        self.assertEqual(attempt["output_instance_id"], attempt["run_id"])
        self.assertEqual(attempt["allocated_run_id"], attempt["run_id"])
        for side, size, sha in (("input", 143, pins.REQUEST_SHA256), ("output", 417, pins.RESULT_SHA256)):
            self.assertEqual(attempt[side + "_store_claim"], {
                "seq": attempt[side + "_seq"], "head": attempt[side + "_head"],
                "size": size, "sha256": sha})

    def test_report_is_the_sorted_admitted_document(self):
        from machine_sorter import sort, tag
        from machine_sorter.support import WriterContext
        rules = helpers.read_data("p10.coordinator.rules.json")
        architecture = helpers.read_data("p10.coordinator.architecture.json")
        args = (rules, architecture, digest(rules), digest(architecture))
        for scope in REQUESTS:
            with self.subTest(scope=scope), Site() as site:
                body = site.run(scope).report_bytes
                writer = WriterContext("invocation", args[2], component="P10",
                                       command="machine", run_id="0" * 32)
                self.assertEqual(sort(tag(body, *args, "MachineReport"), writer, *args).document_bytes, body)

    def test_restart_keeps_earlier_sections_and_uses_new_identities(self):
        first = self.seed().evidence["attempts"][0]
        kept = {k: v for k, v in self.site.files().items() if k.startswith("sec/")}
        seq, head = self.pair()
        second = self.site.run("R03", trusted_seq=seq, trusted_head=head)
        self.assertIs(type(second), MachineRun, repr(second))
        now = self.site.files()
        self.assertEqual({k: now[k] for k in kept}, kept)
        attempt = second.evidence["attempts"][0]
        self.assertEqual(second.evidence["seq"], 4)
        self.assertNotEqual(attempt["run_id"], first["run_id"])
        self.assertNotEqual(attempt["input_instance_id"], first["input_instance_id"])

    def test_configuration_is_not_changed_and_result_uses_no_caller_runner(self):
        config = self.site.config()
        before = dict(config)
        with self.site.recorder():
            self.assertIs(type(run_machine(REQUESTS["R03"], config)), MachineRun)
        self.assertEqual(config, before)

    def test_availability_table_is_read_once(self):
        with mock.patch.object(real_config, "normalize_real_availability",
                               wraps=real_config.normalize_real_availability) as spy:
            self.assertIs(type(self.site.run()), MachineRun)
        self.assertEqual(spy.call_count, 1)

        class Table(dict):
            get = __getitem__ = None
        opened = real_config.open_real_configuration(self.site.config())
        opened.base.config["availability"] = Table()
        admitted = real_count.admit_real_request(REQUESTS["R02"], opened)
        self.assertIs(type(real_count.bind_real_stage_plan(admitted, opened, "bound")), tuple)


class Recovery(Bound):
    def test_recover_with_the_view(self):
        attempt = self.seed().evidence["attempts"][0]
        seq, head = self.pair()
        section = self.site.section.as_posix()
        needed = [
            {"ruleset_id": "p01.n6", "bundle": "CountRequest", "instance_id": attempt["input_instance_id"]},
            {"ruleset_id": "p01.n6", "bundle": "CountResult", "instance_id": attempt["run_id"]},
        ]
        self.assertEqual(recover(section, seq, head, self.site.view(), needed), [REQUEST, RESULT])
        with self.assertRaises(AttributeError):
            recover(section, seq, head, open_container(
                RULES, ARCHITECTURE, pins.RULES_SHA256, pins.ARCHITECTURE_SHA256), needed)
        view = self.site.view()
        view.rule_bytes = helpers.read_data("p10.coordinator.rules.json")
        view.architecture_bytes = helpers.read_data("p10.coordinator.architecture.json")
        view.rules_sha256 = pins.COORDINATOR_RULES_SHA256
        view.architecture_sha256 = pins.COORDINATOR_ARCHITECTURE_SHA256
        self.refused(recover(section, seq, head, view, needed), TrustRefusal)
        self.refused(recover(section, seq, "0" * 64, self.site.view(), needed), TrustRefusal)

    def test_view_refuses_anything_but_the_approved_bytes(self):
        view = real_config.p01_n6_container_view
        self.assertEqual(self.site.view().ruleset_id, "p01.n6")
        coordinator_pair = (helpers.read_data("p10.coordinator.rules.json"),
                            helpers.read_data("p10.coordinator.architecture.json"))
        for pair in ((RULES + b" ", ARCHITECTURE), (ARCHITECTURE, RULES), coordinator_pair,
                     (RULES.decode(), ARCHITECTURE)):
            self.refused(view(*pair), ConfigurationRefusal)


class NegativeReports(unittest.TestCase):
    """All 38 pinned reports, each produced by run_machine."""

    maxDiff = None

    def check(self, case, drive, execution=None, launch=None, reason=None):
        for scope in ("R02", "R03"):
            with self.subTest(case=case, scope=scope), Site() as site:
                result = drive(site, scope)
                self.assertIs(type(result), MachineRun, repr(result) + repr(getattr(result, "evidence", "")))
                attempt = result.evidence["attempts"][0]
                expected = negative(scope, case)
                if attempt["run_id"]:
                    self.assertIn(STANDIN, expected)
                    expected = expected.replace(STANDIN, attempt["run_id"].encode())
                self.assertEqual(result.report_bytes, expected)
                self.assertEqual(attempt["execution"], execution)
                self.assertEqual(attempt["launch_observed"], launch or "no")
                self.assertEqual(result.evidence["launches"], 1 if launch == "yes" else 0)
                self.assertEqual(result.evidence["status"], "incomplete")
                seq = 0 if case in ("N01.routing-defect", "N02.input-store-refused") else 1
                self.assertEqual(result.evidence["seq"], seq)
                self.assertIsNone(attempt["output_instance_id"])

    def test_n01_routing_defect(self):
        def tag_refused(site, scope):
            with mock.patch.object(real_count, "tag", return_value=None):
                return site.run(scope)

        def sort_refused(site, scope):
            with mock.patch.object(real_count, "sort", return_value=object()):
                return site.run(scope)
        self.check("N01.routing-defect", tag_refused)
        self.check("N01.routing-defect", sort_refused)

    def test_n02_input_store_refused(self):
        def drive(site, scope):
            with store_seam("input", lambda call, _k: call(
                    offered_bytes=REQUEST.replace(b'"n":6', b'"n":7'))):
                return site.run(scope)
        self.check("N02.input-store-refused", drive)

    def test_n03_prepare_refused(self):
        def drive(site, scope):
            real_prepare = Runner.prepare

            def replaced(runner, *args):
                body = site.executable.read_bytes()
                site.executable.write_bytes(body + b"x")
                try:
                    return real_prepare(runner, *args)
                finally:
                    site.executable.write_bytes(body)
            with mock.patch.object(Runner, "prepare", replaced):
                result = site.run(scope)
            attempt = result.evidence["attempts"][0]
            self.assertEqual(attempt["prepare"], "refused")
            self.assertRegex(attempt["allocated_run_id"], r"\A[0-9a-f]{32}\Z")
            self.assertIsNone(attempt["run_id"])
            self.assertEqual(site.launches, [])
            return result
        self.check("N03.prepare-refused", drive)

    def test_n04_statuses_that_reach_the_process_function(self):
        for status, (code, output) in CODES.items():
            def drive(site, scope, code=code, output=output):
                result = site.run(scope, code, output)
                self.assertEqual(len(site.launches), 1)
                return result
            self.check("N04." + status, drive, status,
                       "not-proven" if status == "start-failed" else "yes")

    def test_n04_input_error_retains_the_error_document(self):
        def drive(site, scope):
            result = site.run(scope, outcome(exit_code=2), error_document())
            attempt = result.evidence["attempts"][0]
            self.assertRegex(attempt["error_document_sha256"], r"\A[0-9a-f]{64}\Z")
            return result
        self.check("N04.input-error", drive, "input-error", "yes")

    def test_n04_statuses_before_the_process_function(self):
        def stale(site, scope):
            with before_execute(lambda work: (work / "output.json").write_bytes(b"x")):
                result = site.run(scope)
            self.assertEqual(site.launches, [])
            return result
        self.check("N04.stale-output", stale, "stale-output", "no")

        def refused(site, scope):
            body = site.executable.read_bytes()
            with before_execute(lambda _w: site.executable.write_bytes(body + b"x")), \
                    after_execute(lambda _w: site.executable.write_bytes(body)):
                result = site.run(scope)
            self.assertEqual(site.launches, [])
            return result
        self.check("N04.artifact-refused", refused, "artifact-refused", "no")

    def test_n05_and_n06(self):
        def unreadable(site, scope):
            with after_execute(lambda work: os.remove(work / "output.json")):
                return site.run(scope)
        self.check("N05.output-unreadable", unreadable, "ok", "yes")

        def changed(site, scope):
            with after_execute(lambda work: (work / "output.json").write_bytes(BAD_ROW)):
                return site.run(scope)
        self.check("N06.output-digest-mismatch", changed, "ok", "yes")

    def test_n07_to_n10_with_a_matching_digest(self):
        """The accepted runner normally refuses these first, so the digest is supplied."""

        real_problem = real_count.output_problem
        request_name = RESULT.replace(b'"input.json"', b'"other.json"')
        spaced = RESULT.replace(b'"n":6,', b'"n":6 ,')
        end = b'}],"type":"CountResult"'
        undeclared = RESULT.replace(end, b'}],"zzz":[],"type":"CountResult"')
        empty_sources = RESULT.replace(end, b'}],"sources":[],"type":"CountResult"')
        self.assertNotIn(RESULT, (BAD_PRODUCER, BAD_ROW, request_name, undeclared, empty_sources, spaced))
        for case, body in (
            ("N07.output-decode-failure", b"{}"),
            ("N07.output-decode-failure", undeclared),
            ("N07.output-decode-failure", RESULT.replace(
                end, b'}],"sources":[{"type":"SourceRef","path":"x"}],"type":"CountResult"')),
            # The accepted registries give every bundle an optional sources
            # field, so an added empty one decodes. The exact witness refuses it.
            ("N10.output-witness-mismatch", empty_sources),
            ("N10.output-witness-mismatch", spaced),
            ("N08.output-provenance-mismatch", BAD_PRODUCER),
            ("N08.output-provenance-mismatch", request_name),
            ("N09.count-row-mismatch", BAD_ROW),
        ):
            def drive(site, scope, body=body):
                with mock.patch.object(
                    real_count, "output_problem",
                    lambda _o, _d, registry: real_problem(body, digest(body), registry),
                ):
                    return site.run(scope)
            self.check(case, drive, "ok", "yes")

        def witness(site, scope):
            with mock.patch.object(pins, "RESULT_SHA256", "0" * 64):
                return site.run(scope)
        self.check("N10.output-witness-mismatch", witness, "ok", "yes")

    def test_n11_output_store_refused(self):
        def drive(site, scope):
            with store_seam("output", lambda call, _k: call(offered_bytes=BAD_PRODUCER)):
                result = site.run(scope)
            attempt = result.evidence["attempts"][0]
            self.assertEqual(len(attempt["publication_rows"]), 23)
            self.assertIs(attempt["publication_accepted"], False)
            self.assertIsNone(attempt["output_store_claim"])
            return result
        self.check("N11.output-store-refused", drive, "ok", "yes")

    def test_every_pinned_report_is_covered(self):
        source = Path(__file__).read_text(encoding="utf-8")
        from project10_integration.tests.real_helpers import DESIGN
        names = {path.name for path in (DESIGN / "negative").glob("*.json")}
        self.assertEqual(len(names), 38)
        cases = {".".join(name.split(".")[1:3]) for name in names}
        self.assertEqual(len(cases), 19)
        for case in cases:
            group, status = case.split(".")
            self.assertTrue(case in source or (group == "N04" and status in CODES), case)
        for line in (DESIGN / "negative" / "IDENTITIES.txt").read_text().splitlines():
            wanted, size, name = line.split()
            body = (DESIGN / "negative" / name).read_bytes()
            self.assertEqual((digest(body), len(body)), (wanted, int(size)))


class ConfigurationRefusals(Bound):
    def run_config(self, scope="R02", **changes):
        return self.guarded(lambda: self.site.run(scope, **changes))

    def guarded(self, act):
        """Run and require of a refusal: no STORE, no execution, no file change."""

        before = self.site.tree()
        calls = []
        patches = [mock.patch.object(owner, name, side_effect=lambda *_a, _n=name, **_k: calls.append(_n))
                   for owner, name in ((real_count, "store"), (Runner, "prepare"),
                                       (Runner, "execute"), (Runner, "publish"))]
        for patch in patches:
            patch.start()
        try:
            result = act()
        finally:
            for patch in patches:
                patch.stop()
        self.assertEqual(calls, [])
        self.assertEqual(self.site.tree(), before)
        return result

    def none_written(self, result, reason=None):
        self.refused(result, ConfigurationRefusal, reason)
        self.assertEqual(self.site.launches, [])
        self.assertEqual(self.site.runs(), [])

    def test_closed_key_set_and_types(self):
        extra = "unexpected trusted configuration field"
        for name in ("runner", "runners", "calls", "fixture_documents", "test_rule_bytes",
                     "manifest_sha256", "p01_n6_rules_sha256", "coordinator_rules_sha256",
                     "inventory_sha256", "count_request_sha256", "version_root"):
            with self.subTest(extra=name):
                self.none_written(self.run_config(**{name: None}), extra)
        for name in self.site.config():
            if name in ("mode", "availability"):
                continue
            with self.subTest(missing=name):
                config = self.site.config()
                del config[name]
                with self.site.recorder():
                    self.none_written(self.guarded(lambda: run_machine(REQUESTS["R02"], config)),
                                      "incomplete trusted configuration")
        for half in ({"trusted_seq": 0}, {"trusted_head": ""}):
            self.none_written(self.run_config(**half), "incomplete trusted configuration")
        for name, value in (
            ("timeout_ms", True), ("timeout_ms", 1.0), ("p01_n6_rule_bytes", bytearray(RULES)),
            ("reserved_roots", []), ("reserved_roots", (1,)), ("work_root", None),
            ("count_request_bytes", REQUEST.decode()), ("section_root", b"x"),
        ):
            with self.subTest(name=name, value=type(value)):
                self.none_written(self.run_config(**{name: value}), "malformed trusted configuration")
        self.none_written(self.run_config(trusted_seq=False, trusted_head=""),
                          "malformed trusted configuration")
        for value in (0, -1, 86400001):
            self.none_written(self.run_config(timeout_ms=value), "timeout")

    def test_wrong_documents(self):
        for name, value in (
            ("coordinator_rule_bytes", RULES), ("coordinator_architecture_bytes", ARCHITECTURE),
            ("inventory_bytes", b"{}"), ("p01_n6_rule_bytes", RULES + b" "),
            ("p01_n6_architecture_bytes", RULES), ("p01_n6_rule_bytes", helpers.read_data("p10-test.rules.json")),
        ):
            with self.subTest(name=name):
                self.none_written(self.run_config(**{name: value}))
        for body in (REQUEST.replace(b'"n":6', b'"n":4'), REQUEST + b" ", b""):
            self.none_written(self.run_config(count_request_bytes=body), "count request pin mismatch")

    def test_container_and_registry_faults(self):
        report = mock.Mock(passed=False)
        with mock.patch.object(real_config, "check", return_value=report):
            self.none_written(self.run_config(), "rule check failed")
        with mock.patch.object(real_config, "open_container", return_value=None):
            self.none_written(self.run_config(), "rule check failed")
        with mock.patch.object(pins, "RULESET_ID", "p01.n4"):
            self.none_written(self.run_config(), "wrong container")
        with mock.patch.object(pins, "RESULT_BUNDLE", "CountRequest"):
            self.none_written(self.run_config(), "wrong container")
        fault = ConfigurationRefusal("trusted registry fault")
        with mock.patch.object(real_config, "generated_registry", return_value=fault):
            self.none_written(self.run_config(), "trusted registry fault")
        with mock.patch.object(real_config, "call_record", side_effect=CallerFault("x")):
            self.none_written(self.run_config(), "substituted call metadata")

    def test_root_layout(self):
        base = self.site.base.as_posix()
        work, section = self.site.work.as_posix(), self.site.section.as_posix()
        version = self.site.version.as_posix()
        anchor = self.site.anchor.as_posix()
        for name, changes in {
            "section is work": {"section_root": work},
            "section inside work": {"section_root": work + "/project01"},
            "section inside version": {"section_root": version + "/project01_v1.0.0"},
            "work inside section": {"section_root": base},
            "anchor in section": {"anchor_path": section + "/anchor.json"},
            "anchor is section": {"anchor_path": section},
            "anchor in version": {"anchor_path": version + "/anchor.json"},
            "anchor is work": {"anchor_path": work},
            "anchor holds work": {"anchor_path": base},
            "anchor is a directory": {"anchor_path": base + "/held"},
            "section absent": {"section_root": base + "/absent"},
            "anchor parent absent": {"anchor_path": base + "/absent/anchor.json"},
            "section is a file": {"section_root": version + "/manifest.json"},
            "work absent": {"work_root": base + "/absent/dist"},
            "reserved is section": {"reserved_roots": (section,)},
            "reserved holds everything": {"reserved_roots": (base,)},
            "reserved inside section": {"reserved_roots": (section + "/x",)},
            "reserved is work": {"reserved_roots": (work,)},
            "reserved inside work": {"reserved_roots": (work + "/x/y",)},
            "reserved is the anchor": {"reserved_roots": (anchor,)},
            "reserved below the anchor": {"reserved_roots": (anchor + "/x",)},
            "reserved holds the anchor": {"reserved_roots": (base + "/other", base + "/held")},
            "reserved spelling": {"reserved_roots": ("relative",)},
            "reserved below a file": {"reserved_roots": (version + "/manifest.json/x",)},
        }.items():
            with self.subTest(name=name):
                self.none_written(self.run_config(**changes), "unsafe path")
        for path in (work, base):
            self.assertEqual(self.layout(anchor_path=path), "overlapping roots")
        for changes in ({"section_root": "relative"}, {"anchor_path": "relative"},
                        {"work_root": "relative"}, {"work_root": work + "/../dist"}):
            self.none_written(self.run_config(**changes))

    def filesystem_root(self):
        return self.site.base.as_posix()[:3] if os.name == "nt" else "/"

    def test_filesystem_root_contains_everything(self):
        root = self.filesystem_root()
        self.assertEqual(self.layout(reserved_roots=(root,)), "reserved root")
        self.none_written(self.run_config(reserved_roots=(root,)), "unsafe path")
        for name in ("work_root", "section_root", "anchor_path"):
            with self.subTest(name=name):
                self.none_written(self.run_config(**{name: root}))
        contains = real_config._contains
        for path in (self.site.work.as_posix(), root + "x", root):
            self.assertTrue(contains(root, path))
            self.assertEqual(contains(path, root), path == root)
        if os.name == "nt":
            self.assertTrue(contains(root.lower(), self.site.work.as_posix()))
            other = "Q:/" if root.lower() != "q:/" else "R:/"
            self.assertFalse(contains(other, self.site.work.as_posix()))

    def test_absent_reserved_paths_are_admitted(self):
        base = self.site.base.as_posix()
        (self.site.base / "other").mkdir()
        (self.site.base / "note.txt").write_bytes(b"x")
        reserved = [base + "/fixture", base + "/backup/deep/er", base + "/other",
                    base + "/other/x", base + "/note.txt", base + "/dist2", base + "/sec2"]
        if os.name == "nt":
            letters = [c for c in "QRSTUVWXYZ" if not os.path.lexists(c + ":/")]
            reserved += [letters[0] + ":/", letters[0] + ":/backup"] if letters else []
        self.assertIsNone(self.layout(reserved_roots=tuple(reserved)))
        self.assertIs(type(self.site.run(reserved_roots=tuple(reserved))), MachineRun)
        self.assertFalse(os.path.lexists(base + "/fixture"))

    def layout(self, **changes):
        config = self.site.config(**changes)
        return real_config.layout_problem(*(config[name] for name in (
            "work_root", "section_root", "anchor_path", "reserved_roots")))

    def test_work_root_is_the_dist_directory(self):
        for name in ("work", "dist2", "xdist", "dist.old"):
            with self.subTest(name=name):
                other = self.site.base / name
                shutil.copytree(self.site.work, other)
                self.assertEqual(self.layout(work_root=other.as_posix()), "work root is not dist")
                self.none_written(self.run_config(work_root=other.as_posix()), "unsafe path")
        self.assertIsNone(self.layout())
        root = self.filesystem_root()
        self.assertNotEqual(self.layout(work_root=root + "dist"), "work root is not dist")

    def test_path_length_limits(self):
        self.assertEqual((pins.SECTION_ROOT_LIMIT, pins.WORK_ROOT_LIMIT), (109, 106))
        for option, attribute, limit in (
            ("section_length", "section", 109), ("work_length", "work", 106),
        ):
            for length in (limit, limit + 1):
                with self.subTest(option=option, length=length), Site(**{option: length}) as site:
                    kept, self.site = self.site, site
                    try:
                        path = getattr(site, attribute).as_posix()
                        self.assertEqual(len(path), length)
                        self.assertTrue(all(len(part) <= 80 for part in path.split("/")))
                        self.assertIsNotNone(lexical_absolute(path))
                        if length > limit:
                            self.assertEqual(self.layout(), "path length")
                            self.none_written(self.run_config(), "unsafe path")
                        else:
                            self.assertIsNone(self.layout())
                            self.assertIs(type(site.run()), MachineRun)
                    finally:
                        self.site = kept

    def link_cases(self, link):
        """Every protected and reserved position, through links made by ``link``."""

        base = self.site.base
        targets = {"work": self.site.work, "section": self.site.section,
                   "held": self.site.anchor.parent, "all": base}
        (base / "alias").mkdir()
        for name, target in targets.items():
            link(target, base / "alias" / name)
        (base / "elsewhere").mkdir()
        link(base / "elsewhere", base / "alias" / "free")
        link(self.site.work, base / "alias" / "dist")
        at = (base / "alias").as_posix()
        for name, changes in {
            "reserved alias of work": {"reserved_roots": (at + "/work",)},
            "reserved alias of section": {"reserved_roots": (at + "/section",)},
            "reserved alias of the anchor parent": {"reserved_roots": (at + "/held",)},
            "reserved alias above everything": {"reserved_roots": (at + "/all",)},
            "reserved inside an alias": {"reserved_roots": (at + "/section/ledger",)},
            "reserved absent path inside an alias": {"reserved_roots": (at + "/work/a/b",)},
            "reserved link to an unrelated place": {"reserved_roots": (at + "/free",)},
            "reserved below that link": {"reserved_roots": (at + "/free/x",)},
            "work root is a link": {"work_root": at + "/dist"},
            "work root below a link": {"work_root": at + "/all/dist"},
            "section root is a link": {"section_root": at + "/free"},
            "section root below a link": {"section_root": at + "/all/sec"},
            "anchor below a link": {"anchor_path": at + "/held/anchor.json"},
        }.items():
            with self.subTest(name=name):
                self.none_written(self.run_config(**changes), "unsafe path")

    def test_symbolic_links(self):
        probe = self.site.base / "probe"
        try:
            os.symlink(self.site.section, probe, target_is_directory=True)
        except (OSError, NotImplementedError) as error:
            self.skipTest("symbolic links are not available: " + type(error).__name__)
        os.unlink(probe)
        self.link_cases(lambda target, path: os.symlink(target, path, target_is_directory=True))
        base = self.site.base.as_posix()
        os.symlink(base + "/nowhere", base + "/dangling")
        self.none_written(self.run_config(reserved_roots=(base + "/dangling",)), "unsafe path")
        (self.site.base / "real.json").write_bytes(anchor_bytes(0, ""))
        os.symlink(base + "/real.json", self.site.anchor)
        self.none_written(self.run_config(), "unsafe path")

    @unittest.skipUnless(os.name == "nt", "junctions exist only on Windows")
    def test_windows_junctions(self):
        import _winapi
        self.link_cases(lambda target, path: _winapi.CreateJunction(str(target), str(path)))

    def test_hard_links(self):
        base = self.site.base.as_posix()
        (self.site.base / "one").write_bytes(b"x")
        try:
            os.link(base + "/one", base + "/two")
        except (OSError, NotImplementedError) as error:
            self.skipTest("hard links are not available: " + type(error).__name__)
        self.none_written(self.run_config(reserved_roots=(base + "/two",)), "unsafe path")
        os.link(base + "/one", self.site.anchor)
        self.none_written(self.run_config(), "unsafe path")
        self.none_written(self.run_config(reserved_roots=(base + "/two",)), "unsafe path")
        os.remove(self.site.anchor)
        os.link(self.site.executable, base + "/copy.exe")
        self.none_written(self.run_config(), "artifact not approved")

    def test_same_identity_under_another_spelling(self):
        """Stand-in for a bind mount, which has no link and no other real path."""

        reserved = self.site.base / "mounted"
        reserved.mkdir()
        real = real_config.file_identity
        for target in (self.site.section, self.site.work, self.site.anchor.parent, self.site.base):
            def identity(path, target=target.as_posix()):
                return real(target if path == reserved.as_posix() else path)
            with self.subTest(target=target.name), \
                    mock.patch.object(real_config, "file_identity", identity):
                for path in (reserved.as_posix(), reserved.as_posix() + "/absent"):
                    inside_only = path.endswith("absent") and target in (
                        self.site.anchor.parent, self.site.base)
                    self.assertEqual(self.layout(reserved_roots=(path,)),
                                     None if inside_only else "reserved root")
                self.none_written(
                    self.run_config(reserved_roots=(reserved.as_posix(),)), "unsafe path")

    def test_unknown_identity_and_substituted_spelling(self):
        """Stand-ins for a failed query and for a substituted Windows drive."""

        reserved = (self.site.base.as_posix() + "/mounted",)
        (self.site.base / "mounted").mkdir()
        with mock.patch.object(real_config, "file_identity", return_value=UNKNOWN):
            self.assertEqual(self.layout(), "unsafe physical path")
            self.none_written(self.run_config(), "unsafe path")
        denied = os.lstat

        def lstat(path, **options):
            if str(path).endswith("mounted"):
                raise PermissionError(13, "denied")
            return denied(path, **options)
        with mock.patch.object(real_config.os, "lstat", lstat):
            self.assertEqual(self.layout(reserved_roots=reserved), "unsafe physical path")
        real = os.path.realpath

        def realpath(path, **options):
            return real(self.site.section if str(path).endswith("mounted") else path, **options)
        with mock.patch.object(real_config.os.path, "realpath", realpath):
            self.assertEqual(self.layout(reserved_roots=reserved), "unsafe physical path")
        self.assertIsNone(self.layout(reserved_roots=reserved))

    def test_refused_availability_has_no_effect(self):
        for table in ({REAL_KEY: "integrated", ("P01", "count"): "unavailable"},
                      {("P01", "count"): "integrated"}, {"x": "integrated"},
                      {("P02", "fit-rows", "real"): "integrated"}, None):
            with self.subTest(table=table):
                self.none_written(self.run_config(availability=table))

    def test_installed_identity(self):
        folder = self.site.version / pins.ARTIFACT_FOLDER
        nested = folder / "_internal"

        def add(path, body=b"x"):
            path.write_bytes(body)
            return lambda: os.remove(path)

        def change(path, body):
            old = path.read_bytes()
            path.write_bytes(body)
            return lambda: path.write_bytes(old)

        def remove(path):
            old = path.read_bytes()
            os.remove(path)
            return lambda: path.write_bytes(old)

        def make(path):
            path.mkdir()
            return lambda: path.rmdir()
        for name, act in {
            "changed executable": lambda: change(self.site.executable, b"other"),
            "changed member": lambda: change(nested / "part00.bin", b"other"),
            "missing member": lambda: remove(nested / "part00.bin"),
            "missing executable": lambda: remove(self.site.executable),
            "missing manifest": lambda: remove(self.site.version / "manifest.json"),
            "changed manifest": lambda: change(self.site.version / "manifest.json", b"{}"),
            "extra member": lambda: add(nested / "extra.bin"),
            "extra top file": lambda: add(self.site.version / "notes.txt"),
            "extra directory": lambda: make(nested / "extra"),
            "extra top directory": lambda: make(self.site.version / ("f" * 32)),
        }.items():
            with self.subTest(name=name):
                undo = act()
                try:
                    self.none_written(self.run_config(), "artifact not approved")
                finally:
                    undo()
        for name, value in (("MANIFEST_SHA256", "44e8a2c913b90ea1f8af8421efbab7cf5ec05f6f7f92c26e0b0303bd8091e89e"),
                            ("MANIFEST_SIZE", 1), ("FOLDER_SHA256", "0" * 64),
                            ("EXECUTABLE_SHA256", "0" * 64), ("EXECUTABLE_SIZE", 1)):
            with self.subTest(pin=name), mock.patch.object(pins, name, value):
                self.none_written(self.run_config(), "artifact not approved")
        self.assertIs(type(self.site.run()), MachineRun)


class RequestRefusals(Bound):
    def no_binding(self, request, kind, reason):
        with mock.patch.object(real_count, "bind_stage_plan", side_effect=AssertionError), \
                mock.patch.object(real_count, "admit_real_ledger", side_effect=AssertionError):
            self.refused(self.site.run(request), kind, reason)
        self.assertEqual(self.site.files(), {})
        self.assertEqual(self.site.launches, [])

    def test_refusals_return_before_plan_binding(self):
        good = REQUESTS["R02"]
        edges = pins.INVENTORY_SHA256.encode()
        self.no_binding(b"{", InputRejection, "malformed MachineRequest")
        self.no_binding(good.replace(edges, b"0" * 64), InputRejection, "edge rule set not approved")
        row = [("P01.count", "P01.count", "P01", "count")]
        plan = [("real",) + row[0][1:]]
        encode = helpers.encode_machine_request
        self.no_binding(encode([("real", "0" * 64)], plan, [], pins.INVENTORY_SHA256),
                        InputRejection, "fixture identity mismatch")
        unapproved = "bound request identity not approved"
        for other in (
            [("other", "P01.count", "P01", "count")],
            [("real", "P01.count", "P01", "count"), ("two", "P01.count", "P01", "count")],
            [("real", "P02.fit-rows", "P02", "fit-rows")],
        ):
            self.no_binding(encode([], other, [], pins.INVENTORY_SHA256), InputRejection, unapproved)

    def test_registry_fault_is_returned_unchanged(self):
        real_open = real_config.open_configuration

        def broken(config):
            opened = real_open(config)
            opened.request_registry = object()
            return opened
        with mock.patch.object(real_config, "open_configuration", broken):
            self.no_binding(REQUESTS["R02"], ConfigurationRefusal, "trusted registry fault")

    def test_admitted_fixtures_are_refused(self):
        opened = real_config.open_real_configuration(self.site.config())
        real_admit = real_count.admit_request
        with mock.patch.object(real_count, "admit_request",
                               lambda body, base: (real_admit(body, base)[0], [("real", "x", b"", None)])):
            result = real_count.admit_real_request(REQUESTS["R02"], opened)
        self.refused(result, InputRejection, "real source-free request is not a fixture")

    def test_plan_identity_rule(self):
        row = {"fixture_id": "real", "stage_id": "P01.count", "component": "P01", "command": "count"}
        self.assertIsNone(real_count.plan_problem([row]))
        self.assertEqual(real_count.plan_problem([{**row, "fixture_id": "x"}]), "foreign fixture_id")
        self.assertEqual(real_count.plan_problem([row, {**row, "stage_id": "y"}]), "duplicate logical P01.count")
        self.assertEqual(real_count.plan_problem([{**row, "stage_id": "y"}]), "unauthorized command or pin")
        self.assertEqual(real_count.plan_problem([{**row, "command": "z"}]), "unauthorized command or pin")

    def test_plan_binding_refusal_is_returned_unchanged(self):
        refusal = InputRejection("plan violates dependency graph")
        with mock.patch.object(real_count, "bind_stage_plan", return_value=refusal) as bind, \
                mock.patch.object(real_count, "admit_real_ledger", side_effect=AssertionError):
            self.assertIs(self.site.run(), refusal)
        self.assertEqual(bind.call_count, 1)


class LedgerAdmission(Bound):
    """No trusted pair is established, invented, or repaired."""

    def unestablished(self, reason, damaged=False, **changes):
        before = self.site.files()
        if damaged:
            body = self.site.executable.read_bytes()
            real_admit = real_count.admit_real_ledger

            def admit(*args):
                self.site.executable.write_bytes(body + b"x")
                return real_admit(*args)
            with mock.patch.object(real_count, "admit_real_ledger", admit):
                result = self.site.run(**changes)
            self.site.executable.write_bytes(body)
        else:
            result = self.site.run(**changes)
        bound = self.bound_run(result, reason)
        self.assertIsNone(bound["pair"])
        self.assertEqual(bound["final"]["held_state"], "not-established")
        self.assertEqual(bound["final"]["installed_identity"], "artifact" if damaged else "intact")
        self.assertEqual(filled(bound["attempt"]), INITIAL)
        self.assertIsNone(bound["replaced_result"])
        self.assertEqual(self.site.files(), before)
        self.assertEqual(self.site.launches, [])
        self.assertEqual(self.site.runs() if not self.seeded else [], [])
        return result

    seeded = False

    def test_malformed_anchor(self):
        for body in (b"", b"{}", b"\xff\xfe", b'{"head":"","seq":0}',
                     b'{"seq":1,"head":"' + b"a" * 64 + b'"}\n',
                     b'{"head":"' + b"a" * 64 + b'","seq":0}\n',
                     b'{"head":"' + b"A" * 64 + b'","seq":1}\n', b"[" * 100000):
            for damaged in (False, True):
                with self.subTest(body=body[:20], damaged=damaged):
                    self.site.anchor.write_bytes(body)
                    result = self.unestablished("malformed anchor", damaged)
                    self.assertEqual(result.evidence["path"], self.site.anchor.as_posix())
                    self.assertEqual(result.evidence["bound_run"]["final"]["anchor_evidence"], "malformed anchor")

    def test_anchor_none_after_admission(self):
        with mock.patch.object(real_trust, "read_anchor", return_value=None):
            result = self.unestablished("malformed anchor")
        self.assertEqual(result.evidence["bound_run"]["final"]["anchor_evidence"], "admitted")

    def test_ledger_is_not_loaded_without_a_pair(self):
        self.site.anchor.write_bytes(b"{}")
        with mock.patch.object(real_trust, "load_trusted_snapshot", side_effect=AssertionError):
            self.unestablished("malformed anchor")
        self.assertEqual(
            real_trust.held_state(self.site.section.as_posix(), self.site.anchor.as_posix(), None).reason,
            "trusted pair not established")

    def test_leftovers_and_held_pair(self):
        temp = self.site.anchor.parent / ".anchor-tmp-00"
        temp.write_bytes(b"x")
        self.unestablished("untrusted leftover evidence")
        os.remove(temp)
        self.unestablished("missing independently held anchor", trusted_seq=1, trusted_head="0" * 64)
        self.unestablished("conflicting independently held records", trusted_seq=-1, trusted_head="")
        self.assertIs(type(self.site.run(trusted_seq=0, trusted_head="")), MachineRun)

    def test_existing_ledger(self):
        self.seed()
        self.seeded = True
        seq, head = self.pair()
        self.unestablished("conflicting independently held records", trusted_seq=2, trusted_head="0" * 64)
        self.unestablished("conflicting independently held records", trusted_seq=1, trusted_head=head)
        good = self.site.anchor.read_bytes()
        for body, reason in (
            (anchor_bytes(0, ""), "unexpected store"),
            (anchor_bytes(1, "0" * 64), "stale truncated or unanchored store"),
            (anchor_bytes(3, head), "stale truncated or unanchored store"),
        ):
            self.site.anchor.write_bytes(body)
            self.unestablished(reason)
        os.remove(self.site.anchor)
        self.unestablished("unexpected store")
        self.site.anchor.write_bytes(good)
        lock = self.site.section / "ledger" / ".lock"
        lock.write_bytes(b"")
        self.unestablished("ledger-busy")
        os.remove(lock)
        orphan = self.site.section / "sections/p01.n6/CountRequest" / ("in-" + "b" * 32 + ".json")
        orphan.write_bytes(REQUEST)
        self.unestablished("orphan or unexpected store evidence")
        os.remove(orphan)
        path = next((self.site.section / "sections").rglob("in-*.json"))
        path.write_bytes(REQUEST[:-1] + b"!")
        self.unestablished("section-modified")
        path.write_bytes(REQUEST)
        self.seeded = False
        self.assertIs(type(self.site.run(trusted_seq=seq, trusted_head=head)), MachineRun)

    def test_coherently_anchored_foreign_entries(self):
        for change in (
            {"ruleset_id": "p10-test"}, {"ruleset_sha256": "0" * 64}, {"stage": "P02.fit-rows"},
            {"instance_id": "a" * 32}, {"writer_kind": "edge"}, {"stage": None},
            {"bundle": "CountResult", "writer_kind": "invocation", "instance_id": "d" * 32,
             "run_id": "d" * 32, "fixture_sha256": None, "stage": None, "sha256": pins.RESULT_SHA256},
        ):
            with self.subTest(change=change), Site() as site:
                self.site, kept = site, self.site
                with store_seam("output", lambda call, _k: StoreOutcome("not-accepted")):
                    site.run()
                site.launches.clear()
                seq, head = self.pair()
                self.assertEqual(seq, 1)
                forged = forge(site.section, StoreOutcome(
                    "accepted", seq=1, sha256=pins.REQUEST_SHA256, size=143, head=head), change)
                site.anchor.write_bytes(anchor_bytes(1, forged.head))
                self.seeded = True
                # The last change also contradicts the stored section bytes.
                self.unestablished("section-modified" if "bundle" in change
                                   else "cross-mode or foreign ledger")
                self.seeded = False
                self.site = kept

    def test_result_must_follow_its_request(self):
        self.assertEqual(real_trust.entry_problem({"bundle": "AResult"}, 1, None), "bundle")
        self.assertEqual(real_trust.entry_problem({"bundle": ["x"]}, 1, None), "bundle")
        self.seed()
        section = self.site.section.as_posix()
        snapshot = real_trust.load_trusted_snapshot(section, *self.pair())
        row = snapshot["2.json"][3]
        previous = digest(snapshot["1.json"][1])
        self.assertIsNone(real_trust.entry_problem(row, 2, previous, row["run_id"]))
        self.assertEqual(real_trust.entry_problem(row, 2, "0" * 64), "previous_entry_sha256")
        self.assertEqual(real_trust.entry_problem(row, 2, previous, "0" * 32), "sealed run_id")
        only = dict(snapshot["1.json"][3])
        result_first = {k: v for k, v in row.items() if k != "previous_entry_sha256"}
        result_first["seq"] = 1
        fake = {"1.json": (None, b"x", None, result_first)}
        with mock.patch.object(real_trust, "held_state", return_value=fake):
            refused = real_trust.admit_real_ledger(section, self.site.anchor.as_posix(), None)
        self.assertEqual(refused.evidence["field"], "result without its request")
        self.assertIsNone(real_trust.entry_problem(only, 1, None))

    def test_request_without_a_result_is_an_ordinary_earlier_failure(self):
        self.site.run("R02", outcome(exit_code=7), None)
        self.assertEqual(self.pair()[0], 1)
        self.assertEqual(self.site.run().evidence["seq"], 3)


class StoreTransactions(Bound):
    """D37A-02, D37B-03. The anchor moves only after every check."""

    def candidate(self, side, act, reason, claim=True, status="accepted"):
        with mock.patch.object(real_trust, "inspect_store_outcome",
                               wraps=real_trust.inspect_store_outcome) as inspector, \
                store_seam(side, act):
            result = self.site.run()
        bound = self.bound_run(result, reason)
        # Refused by the transaction itself, not only by the final check.
        self.assertIsNone(bound["replaced_result"])
        attempt = bound["attempt"]
        held = 0 if side == "input" else 1
        self.assertEqual(self.pair()[0], held)
        self.assertEqual(bound["pair"][0], held)
        self.assertIs(attempt[side + "_store_called"], True)
        self.assertEqual(attempt[side + "_store_status"], status)
        self.assertEqual(attempt[side + "_store_claim"] is not None, claim)
        for name in ("_instance_id", "_seq", "_head"):
            self.assertIsNone(attempt[side + name])
        if side == "input":
            self.assertIs(attempt["execute_attempted"], False)
            self.assertEqual(self.site.launches, [])
        return result, inspector.call_count - held

    def each(self, side, cases):
        for name, act, reason in cases:
            with self.subTest(name=name), Site() as site:
                kept, self.site = self.site, site
                try:
                    _result, inspected = self.candidate(side, act, reason)
                    self.assertEqual(inspected, 0, "the inspector ran before the checks")
                    again = site.run()
                    self.refused(again, TrustRefusal)
                    self.assertIsNone(again.evidence["bound_run"]["pair"])
                finally:
                    self.site = kept

    def forged(self, change, sibling=None):
        return lambda call, k: forge(k["section_root"], call(), change, sibling)

    def test_input_candidates(self):
        good = {"instance_id": "in-" + "0" * 32}
        unexpected = "unexpected store"
        self.each("input", [
            ("wrong stage", self.forged({"stage": "P02.fit-rows"}), unexpected),
            ("no stage", self.forged({"stage": None}), unexpected),
            ("id without prefix", self.forged({"instance_id": "a" * 32}), unexpected),
            ("id upper case", self.forged({"instance_id": "in-" + "A" * 32}), unexpected),
            ("id short", self.forged({"instance_id": "in-" + "a" * 31}), unexpected),
            ("run_id present", self.forged({"run_id": "a" * 32}), unexpected),
            ("writer kind", self.forged({"writer_kind": "edge"}), unexpected),
            ("rules digest", self.forged({"ruleset_sha256": "0" * 64}), unexpected),
            ("ruleset", self.forged({"ruleset_id": "p10-test"}), unexpected),
            ("component", self.forged({"component": "P02"}), unexpected),
            ("command", self.forged({"command": "merge"}), unexpected),
            ("fixture digest", self.forged({"fixture_sha256": "0" * 64}), unexpected),
            ("recorded sibling", self.forged(good, "recorded"), unexpected),
            ("unrecorded sibling", self.forged(good, "extra"),
             "orphan or unexpected store evidence"),
            ("two appends", lambda call, _k: (call(), call())[1], "unexpected sequence"),
        ])

    def test_output_candidates(self):
        unexpected = "unexpected store"
        self.each("output", [
            ("stage present", self.forged({"stage": "P01.count"}), unexpected),
            ("fixture digest present", self.forged({"fixture_sha256": pins.REQUEST_SHA256}), unexpected),
            ("instance differs", self.forged({"instance_id": "c" * 32}), unexpected),
            ("run differs", self.forged({"run_id": "c" * 32}), unexpected),
            ("both differ", self.forged({"instance_id": "c" * 32, "run_id": "c" * 32}), unexpected),
            ("claim one too high", lambda call, k: self.twice(call, k), "unexpected sequence"),
        ])

    @staticmethod
    def twice(call, kwargs):
        stored = call()
        return StoreOutcome("accepted", seq=stored.seq + 1, sha256=stored.sha256,
                            size=stored.size, head=stored.head)

    def test_wrong_claim_and_damaged_evidence(self):
        def wrong_head(call, _k):
            stored = call()
            return StoreOutcome("accepted", seq=stored.seq, sha256=stored.sha256,
                                size=stored.size, head="0" * 64)

        def leftover(call, k):
            stored = call()
            Path(k["section_root"] + "/ledger/.deadbeef.entry").write_bytes(b"x")
            return stored

        def anchor_moved(call, _k):
            stored = call()
            self.site.anchor.write_bytes(anchor_bytes(9, "0" * 64))
            return stored
        self.each("input", [
            ("wrong head", wrong_head, "stale truncated or unanchored store"),
            ("leftover entry", leftover, "untrusted leftover evidence"),
        ])
        with store_seam("input", anchor_moved), \
                mock.patch.object(real_trust, "inspect_store_outcome", side_effect=AssertionError):
            result = self.site.run()
        self.bound_run(result, "conflicting independently held anchor")
        self.assertEqual(self.site.anchor.read_bytes(), anchor_bytes(9, "0" * 64))

    def test_prior_prefix(self):
        self.seed()
        real_load = real_trust.load_trusted_snapshot

        def altered(section, seq, head):
            snapshot = real_load(section, seq, head)
            if seq == 3:
                snapshot = {**snapshot, "1.json": (None, b"other", None, {})}
            return snapshot
        with mock.patch.object(real_trust, "load_trusted_snapshot", altered):
            self.bound_run(self.site.run(), "prior ledger prefix changed")
        self.assertEqual(self.pair()[0], 2)

    def test_store_raises_or_returns_another_type(self):
        def raises(_call, _k):
            raise RuntimeError("append uncertain")
        for side in ("input", "output"):
            for act in (raises, lambda _c, _k: fake_accepted(), lambda _c, _k: None):
                with self.subTest(side=side), Site() as site:
                    kept, self.site = self.site, site
                    result, _count = self.candidate(side, act, "uncertain STORE", False, None)
                    self.site = kept
                    if act is raises:
                        self.assertEqual(result.evidence["error"], "RuntimeError")
                        self.assertEqual(result.evidence["message"], "append uncertain")

    def test_store_is_deferred_until_the_held_state_is_verified(self):
        calls = []

        def break_anchor(*_):
            (self.site.anchor.parent / ".anchor-tmp-00").write_bytes(b"x")

        def counted(call, _k):
            calls.append(1)
            return call()
        real_route = real_count.route_real_count

        def route(opened, stage):
            routed = real_route(opened, stage)
            break_anchor()
            return routed
        with mock.patch.object(real_count, "route_real_count", route), store_seam("input", counted):
            attempt = self.bound_run(self.site.run(), "untrusted leftover evidence")["attempt"]
        self.assertEqual((calls, attempt["input_store_called"], attempt["input_store_status"]), ([], False, None))
        with Site() as site:
            self.site = site
            with after_execute(break_anchor), store_seam("output", counted):
                attempt = self.bound_run(site.run(), "untrusted leftover evidence")["attempt"]
            self.assertEqual((calls, attempt["output_store_called"]), ([], False))
            self.assertEqual(attempt["execution"], "ok")

    def test_ordinary_refusal_with_broken_held_state(self):
        def input_refused(call, _k):
            stored = call(offered_bytes=REQUEST.replace(b'"n":6', b'"n":7'))
            (self.site.anchor.parent / ".anchor-tmp-00").write_bytes(b"x")
            return stored

        def output_refused(call, _k):
            stored = call(offered_bytes=BAD_PRODUCER)
            (self.site.anchor.parent / ".anchor-tmp-00").write_bytes(b"x")
            return stored
        result, _count = self.candidate("input", input_refused, "untrusted leftover evidence",
                                        False, "normalization-mismatch")
        self.assertEqual(result.evidence["bound_run"]["final"]["held_state"], "untrusted leftover evidence")
        with Site() as site:
            self.site = site
            result, _count = self.candidate("output", output_refused, "untrusted leftover evidence",
                                            False, "publication")
            attempt = result.evidence["bound_run"]["attempt"]
            self.assertEqual(len(attempt["publication_rows"]), 23)
            self.assertIs(attempt["publication_accepted"], False)
            self.assertIs(type(attempt["publication_findings"]), tuple)
            self.assertRegex(attempt["publication_csv_sha256"], r"\A[0-9a-f]{64}\Z")
            self.assertIsNotNone(attempt["publication_destination_unchanged"])

    def test_anchor_none_inside_the_transaction(self):
        real_read = real_trust.read_anchor
        for fail_at in range(1, 9):
            with self.subTest(fail_at=fail_at), Site() as site:
                count = [0]

                def read(path):
                    count[0] += 1
                    return None if count[0] == fail_at else real_read(path)
                with mock.patch.object(real_trust, "read_anchor", read):
                    result = site.run()
                self.refused(result, TrustRefusal, "malformed anchor")


class Invocation(Bound):
    def test_prepare_raises(self):
        for error in (CallerFault("fault"), OSError("disk")):
            with self.subTest(error=error), Site() as site:
                with mock.patch.object(Runner, "prepare", side_effect=error):
                    result = site.run()
                bound = self.bound_run(result, "prepare fault")
                attempt = bound["attempt"]
                self.assertEqual(result.evidence["error"], type(error).__name__)
                self.assertEqual((attempt["prepare"], attempt["run_id"], attempt["execute_attempted"],
                                  attempt["launch_observed"]), ("raised", None, False, "no"))
                self.assertEqual(bound["pair"][0], 1)

    def test_execute_raises(self):
        def runs(site, patch):
            with patch:
                return site.run()
        for name, patch, options in (
            ("process function", None, {"raises": OSError("lost handle")}),
            ("caller fault", mock.patch.object(Runner, "execute", side_effect=CallerFault("fault")), {}),
        ):
            with self.subTest(name=name), Site() as site:
                if patch is None:
                    result = site.run(**options)
                    self.assertEqual(len(site.launches), 1)
                else:
                    result = runs(site, patch)
                bound = self.bound_run(result, "execute fault")
                attempt = bound["attempt"]
                self.assertIn(result.evidence["error"], ("OSError", "CallerFault"))
                self.assertEqual(
                    (attempt["execute_attempted"], attempt["launch_observed"], attempt["execution"],
                     attempt["output_store_called"]), (True, "not-proven", None, False))
                self.assertEqual(attempt["run_id"], attempt["allocated_run_id"])
                self.assertEqual(bound["pair"][0], 1)

    def test_second_artifact_check(self):
        real_transaction = real_count.store_transaction

        def damage(*args):
            loaded = real_transaction(*args)
            self.site.executable.write_bytes(b"changed")
            return loaded
        with mock.patch.object(real_count, "store_transaction", damage), \
                mock.patch.object(Runner, "prepare", side_effect=AssertionError):
            bound = self.bound_run(self.site.run(), "changed trusted artifact")
        self.assertGreater(len(bound["attempt"]["artifact_findings"]), 0)
        self.assertEqual(bound["final"]["installed_identity"], "artifact")
        self.assertIsNone(bound["attempt"]["prepare"])

    def test_sealed_identity(self):
        real_problem = real_count.sealed_problem
        for at, attempted in ((1, False), (2, True)):
            with self.subTest(at=at), Site() as site:
                count = [0]

                def problem(record, opened, run_id):
                    count[0] += 1
                    return real_problem(record, opened, "0" * 32 if count[0] == at else run_id)
                with mock.patch.object(real_count, "sealed_problem", problem):
                    result = site.run()
                attempt = self.bound_run(result, "sealed identity mismatch")["attempt"]
                self.assertEqual(result.evidence["field"], "run_id")
                self.assertEqual(attempt["execute_attempted"], attempted)
                self.assertEqual(attempt["run_id"] is not None, attempted)
        opened = real_config.open_real_configuration(self.site.config())
        prepared = opened.runner.prepare(opened.call, REQUEST, 8000, opened.digest)
        self.assertIsNone(real_problem(prepared.invocation, opened, prepared.run_id))
        opened.config = {**opened.config, "timeout_ms": 1}
        self.assertEqual(real_problem(prepared.invocation, opened, prepared.run_id), "timeout_ms")

    def test_execute_is_called_once_with_pinned_bytes(self):
        seen = []

        def replaced(executable, argv, work, timeout):
            seen.append((argv[1:], Path(argv[3]).read_bytes(), timeout))
            Path(argv[-1]).write_bytes(RESULT)
            return OK
        with mock.patch.object(runner_core, "run_process", replaced):
            run_machine(REQUESTS["R02"], self.site.config())
        self.assertEqual(len(seen), 1)
        argv, body, timeout = seen[0]
        self.assertEqual((argv[0], argv[1], argv[3], body, timeout),
                         ("count", "--input", "--output", REQUEST, 8000))

    def test_observed_launch(self):
        wanted = {"artifact-refused": "no", "stale-output": "no", "start-failed": "not-proven"}
        for status in ("ok", "timeout", "abnormal-termination", "input-error", "internal-error",
                       "missing-output", "invalid-output", *wanted):
            self.assertEqual(real_count.observed_launch(status), wanted.get(status, "yes"))


class FinalIntegrity(Bound):
    """A broken final state replaces every result with TrustRefusal."""

    def results(self):
        return {
            "completed": lambda: self.site.run(),
            "failed": lambda: self.site.run("R02", outcome(exit_code=7), None),
            "not-run": self.unsealed,
            "routing-error": self.unrouted,
        }

    def unrouted(self):
        with mock.patch.object(real_count, "tag", return_value=None):
            return self.site.run()

    def unsealed(self):
        prepared = mock.Mock(run_id="e" * 32, findings=(), invocation=None)
        with mock.patch.object(Runner, "prepare", return_value=prepared):
            return self.site.run()

    def test_each_result_with_each_failure(self):
        def artifact():
            self.site.executable.write_bytes(b"changed")

        def member():
            (self.site.version / "extra.txt").write_bytes(b"x")

        def anchor():
            self.site.anchor.write_bytes(b"{}")

        def leftover():
            (self.site.anchor.parent / ".anchor-tmp-00").write_bytes(b"x")

        def ledger():
            (self.site.section / "ledger").mkdir(exist_ok=True)
            (self.site.section / "ledger" / "stray.json").write_bytes(b"x")
        for breakage, reason, part in (
            (artifact, "changed trusted artifact", "installed_identity"),
            (member, "changed trusted artifact", "installed_identity"),
            (anchor, "malformed anchor", "held_state"),
            (leftover, "untrusted leftover evidence", "held_state"),
            (ledger, "orphan or unexpected store evidence", "held_state"),
        ):
            for schedule in ("completed", "failed", "not-run", "routing-error"):
                with self.subTest(breakage=breakage.__name__, schedule=schedule), Site() as site:
                    kept, self.site = self.site, site
                    real_final = real_count._final_check

                    def final(opened, state):
                        breakage()
                        return real_final(opened, state)
                    try:
                        with mock.patch.object(real_count, "_final_check", final):
                            result = self.results()[schedule]()
                        bound = self.bound_run(result, reason)
                        self.assertEqual(bound["replaced_result"]["schedule"], schedule)
                        self.assertNotEqual(bound["final"][part], "intact")
                        self.assertIsNotNone(bound["pair"])
                    finally:
                        self.site = kept

    def test_first_reason_and_evidence_are_kept(self):
        real_final = real_count._final_check

        def final(opened, state):
            self.site.anchor.write_bytes(b"{}")
            return real_final(opened, state)
        with mock.patch.object(real_count, "_final_check", final), \
                mock.patch.object(Runner, "prepare", side_effect=OSError("disk")):
            result = self.site.run()
        bound = self.bound_run(result, "prepare fault")
        self.assertEqual({k: v for k, v in result.evidence.items() if k != "bound_run"},
                         {"error": "OSError", "message": "disk"})
        self.assertEqual(bound["final"]["held_state"], "malformed anchor")

    def test_report_refusal_keeps_committed_sections(self):
        with mock.patch.object(real_count, "encode_report", return_value=None):
            self.refused(self.site.run(), ConfigurationRefusal, "report admission failed")
        self.assertEqual(self.pair()[0], 2)

    def test_defensive_unestablished_result(self):
        opened = real_config.open_real_configuration(self.site.config())
        state = real_trust.RunState(self.site.section.as_posix(), self.site.anchor.as_posix())
        result = real_count.finish_bound_run(
            opened, state, {"schedule": "completed"}, [], {}, REQUESTS["R02"], "R02")
        self.refused(result, TrustRefusal, "trusted pair not established")


@unittest.skipUnless(INSTALLED.is_dir(), "the approved installation is not on this host")
class GenuineInstallation(Bound):
    """Unpatched pins on a disposable copy of the approved files. Never launched."""

    genuine = True

    def test_pins_success_and_final_change(self):
        for scope in REQUESTS:
            with self.subTest(scope=scope):
                result = self.site.run(scope)
                self.assertIs(type(result), MachineRun, repr(result))
                run_id = result.evidence["attempts"][0]["run_id"]
                self.assertEqual(result.report_bytes, SUCCESS[scope].replace(STANDIN, run_id.encode()))
        self.assertEqual(len(self.site.launches), 2)
        (self.site.version / "extra.txt").write_bytes(b"x")
        self.refused(self.site.run(), ConfigurationRefusal, "artifact not approved")
        os.remove(self.site.version / "extra.txt")
        with after_execute(lambda _w: (self.site.version / "extra.txt").write_bytes(b"x")):
            result = self.site.run()
        self.assertEqual(self.bound_run(result, "changed trusted artifact")["final"]["installed_identity"],
                         "membership")


CHILD = """
#include <stdio.h>
#include <string.h>
int main(int argc, char **argv) {
  static const unsigned char body[] = {%s};
  const char *out = 0; int i; FILE *handle;
  if (argc != 6 || strcmp(argv[1], "count") != 0) return 3;
  for (i = 2; i + 1 < argc; i += 2) if (strcmp(argv[i], "--output") == 0) out = argv[i + 1];
  if (!out) return 4;
  if (%d) return %d;
  handle = fopen(out, "wb");
  if (!handle) return 5;
  fwrite(body, 1, sizeof body, handle);
  fclose(handle);
  return 0;
}
"""


@unittest.skipUnless(shutil.which("gcc"), "gcc is not available")
class CompiledStandIn(unittest.TestCase):
    """A real process through the accepted runner. The program is a stand-in."""

    def program(self, code):
        temp = tempfile.mkdtemp(prefix="p38c")
        self.addCleanup(shutil.rmtree, temp, True)
        source, target = Path(temp) / "child.c", Path(temp) / "child.exe"
        source.write_text(CHILD % (",".join(str(b) for b in RESULT), code, code))
        subprocess.run([shutil.which("gcc"), "-O2", "-o", str(target), str(source)],
                       check=True, capture_output=True)
        return target.read_bytes()

    def test_real_process(self):
        image = self.program(0)
        self.assertNotEqual(digest(image), pins.EXECUTABLE_SHA256)
        with Site(executable=image) as site:
            result = run_machine(REQUESTS["R02"], site.config())
            self.assertIs(type(result), MachineRun, repr(result))
            attempt = result.evidence["attempts"][0]
            self.assertEqual(result.report_bytes, SUCCESS["R02"].replace(STANDIN, attempt["run_id"].encode()))
            self.assertEqual((attempt["launch_observed"], attempt["exit_code"]), ("yes", 0))

    def test_real_process_failure(self):
        with Site(executable=self.program(7)) as site:
            result = run_machine(REQUESTS["R02"], site.config())
            attempt = result.evidence["attempts"][0]
            self.assertEqual((attempt["execution"], attempt["exit_code"]), ("abnormal-termination", 7))


class Pins(unittest.TestCase):
    def test_pins_equal_the_approved_design(self):
        from project10_integration.tests.real_helpers import DESIGN
        text = (DESIGN / "CONTAINER.md").read_text(encoding="utf-8")
        for name in ("MANIFEST_SHA256", "FOLDER_SHA256", "EXECUTABLE_SHA256", "RULES_SHA256",
                     "ARCHITECTURE_SHA256", "COORDINATOR_RULES_SHA256",
                     "COORDINATOR_ARCHITECTURE_SHA256", "INVENTORY_SHA256", "REQUEST_SHA256",
                     "RESULT_SHA256"):
            self.assertIn(getattr(pins, name), text, name)
        for value in list(pins.PLAN_SCOPES) + ["7,802", "2,451,416"]:
            self.assertIn(value, text)
        self.assertEqual({digest(body): scope for scope, body in REQUESTS.items()}, pins.PLAN_SCOPES)
        self.assertEqual((digest(REQUEST), len(REQUEST)), (pins.REQUEST_SHA256, pins.REQUEST_SIZE))
        self.assertEqual((digest(RESULT), len(RESULT)), (pins.RESULT_SHA256, pins.RESULT_SIZE))
        row = json.loads(RESULT)["payload"]["counts"][0]
        self.assertEqual((row["n"], row["partitions"], row["equal_partitions"]),
                         (pins.N, pins.PARTITIONS, pins.EQUAL_PARTITIONS))

    def test_the_binding_does_not_import_the_mathematical_core(self):
        folder = Path(real_count.__file__).parent
        for path in folder.glob("real_*.py"):
            self.assertNotIn("project01_ordered_units", path.read_text(encoding="utf-8"), path.name)


if __name__ == "__main__":
    unittest.main()
