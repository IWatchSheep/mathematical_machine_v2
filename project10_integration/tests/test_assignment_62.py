"""Assignment 62. Native P01.describe for two n = 4 witnesses: mathematics, selection, results.

Test groups follow p01_describe_design/TEST_PLAN.md, T1 to T5 and T11. The groups T6
to T9 are in test_assignment_62_trust.py. No test launches the approved executable,
and none is a proof. T13 needs its own authorization.
"""

import ast
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from itertools import combinations
from pathlib import Path
from unittest import mock

from machine_runner import Runner
from machine_runner import core as runner_core

from project10_integration import (
    ConfigurationRefusal, InputRejection, MachineRun, TrustRefusal, real_config, real_count,
    real_describe, real_pins as pins, real_trust, run_machine,
)
from project10_integration.tests import helpers
from project10_integration.tests.describe_helpers import (
    APPROVED_PROGRAM, COUNT, COUNTS, DATA, DESCRIBE, DESIGN, FILES, FOLDERS, N4, NAMES, PLANS,
    REPORTS, REQUEST, RESULT, UNEXPECTED_STARTS, CaseSite, canonical, case_of, changed, count_doc,
    digest, guarded_process, other, stand_in_process,
)
from project10_integration.tests.real_helpers import (
    OK, STANDIN, after_execute, before_execute, error_document, outcome, store_seam,
)

PIN = "describe request pin mismatch"
UNAPPROVED = "describe case not approved"
INCOMPLETE = "incomplete trusted configuration"
UNEXPECTED = "unexpected trusted configuration field"
MALFORMED = "malformed trusted configuration"
MISMATCH = "operation selection mismatch"
FOREIGN_COMMAND = "foreign integrated command"
IDENTITY = "bound request identity not approved"
CHAIN = "describe chain mismatch"
BLOCK = "describe block mismatch"
PROPERTIES = "describe properties mismatch"
WITNESS = "output witness mismatch"
NOT_ATTEMPTED = "publication not attempted"
FOLDER = Path(real_count.__file__).parent
TABLES = {"chains": CHAIN, "blocks": BLOCK, "properties": PROPERTIES}


def setUpModule():
    guard = mock.patch.object(runner_core, "run_process", guarded_process)
    guard.start()
    unittest.addModuleCleanup(guard.stop)


def tearDownModule():
    if UNEXPECTED_STARTS:
        raise AssertionError("process starts without a recorder: %r" % UNEXPECTED_STARTS)


class Check(unittest.TestCase):
    def refused(self, result, kind, reason=None):
        self.assertIs(type(result), kind, repr(result) + repr(getattr(result, "evidence", "")))
        if reason is not None:
            self.assertEqual(result.reason, reason)
        return result

    def completed(self, result):
        self.assertIs(type(result), MachineRun, repr(result) + repr(getattr(result, "evidence", "")))
        return result.evidence["attempts"][0]

    def untouched(self, site, act, kind, reason=None):
        """A refusal that writes nothing and requests no process."""

        before, launches = site.tree(), len(site.launches)
        result = self.refused(act(), kind, reason)
        self.assertEqual(site.tree(), before)
        self.assertEqual(len(site.launches), launches)
        return result


def stage_of(result, stage_id="P01.describe"):
    stages = json.loads(result.report_bytes)["payload"]["stages"]
    return next(row for row in stages if row["stage_id"] == stage_id)


# The definitions of README 05, written here again without any project module.
def lengths(n, cuts):
    if type(n) is not int or n < 1 or any(type(c) is not int or not 1 <= c < n for c in cuts):
        raise ValueError("range")
    if any(b <= a for a, b in zip(cuts, cuts[1:])):
        raise ValueError("order")
    marks = [0, *cuts, n]
    return [b - a for a, b in zip(marks, marks[1:])]


def cut_list(parts):
    if not parts or any(type(part) is not int or part < 1 for part in parts):
        raise ValueError("parts")
    sums = [sum(parts[:k + 1]) for k in range(len(parts))]
    return sums[-1], sums[:-1]


def compositions(n):
    return [[]] if n == 0 else [
        [first, *rest] for first in range(1, n + 1) for rest in compositions(n - first)]


def described(chain_id, n, cuts):
    """The three result tables of one chain."""

    parts, start, blocks = lengths(n, cuts), 0, []
    for index, size in enumerate(parts):
        blocks.append({"type": "Block", "chain_id": chain_id, "block_index": index,
                       "start": start, "length": size})
        start += size
    row = {"type": "ChainProperties", "chain_id": chain_id, "block_count": len(parts),
           "is_equal": len(set(parts)) == 1, "composition": parts}
    if row["is_equal"]:
        row["block_length"] = parts[0]
    return {"chains": [{"type": "Chain", "chain_id": chain_id, "n": n, "cuts": cuts}],
            "blocks": blocks, "properties": [row]}


def document(payload, provenance=None):
    body = {"format": "machine_exchange", "format_version": "1.0.0", "schema": "project01.io",
            "schema_version": "1.0.0", "payload": payload}
    if provenance is not None:
        body["provenance"] = provenance
    return canonical(body)


def chain_request(n, cuts, chain_id="c.4.2"):
    return document({"type": "DescribeRequest", "chains": [
        {"type": "Chain", "chain_id": chain_id, "n": n, "cuts": cuts}]})


def parts_request(parts, chain_id="c.4.31"):
    return document({"type": "DescribeRequest", "compositions": [
        {"type": "Composition", "chain_id": chain_id, "parts": parts}]})


class Mathematics(Check):
    """T1."""

    def test_both_directions_for_every_n_to_8(self):
        """T1.1 and T1.2. Cut sets and compositions are listed separately."""

        for n in range(1, 9):
            cut_sets = [list(c) for size in range(n) for c in combinations(range(1, n), size)]
            direct = compositions(n)
            self.assertEqual((len(cut_sets), len(direct)), (2 ** (n - 1), 2 ** (n - 1)))
            self.assertEqual(sorted(lengths(n, cuts) for cuts in cut_sets), sorted(direct))
            for cuts in cut_sets:
                self.assertEqual(cut_list(lengths(n, cuts)), (n, cuts))
                tables = described("x", n, cuts)
                blocks, row = tables["blocks"], tables["properties"][0]
                self.assertEqual(sum(block["length"] for block in blocks), n)
                self.assertTrue(all(block["length"] >= 1 for block in blocks))
                self.assertEqual([b["start"] for b in blocks], [0, *cuts])
                self.assertEqual("block_length" in row, row["is_equal"])
                if row["is_equal"]:
                    self.assertEqual(n % row["block_length"], 0)
            for parts in direct:
                self.assertEqual(lengths(*cut_list(parts)), parts)
            equal = [parts[0] for parts in direct if len(set(parts)) == 1]
            self.assertEqual(sorted(equal), [d for d in range(1, n + 1) if n % d == 0])

    def test_requests_and_results_are_rebuilt(self):
        """T1.3."""

        built = {"n4_cut2": (chain_request(4, [2]), described("c.4.2", 4, [2])),
                 "comp_31": (parts_request([3, 1]), described("c.4.31", *cut_list([3, 1])))}
        for name, (request, tables) in built.items():
            self.assertEqual(request, REQUEST[name])
            self.assertEqual(document({"type": "DescribeResult", **tables}, {
                "producer": {"component": "P01", "artifact_version": "1.0.0",
                             "interface_version": "1.0.0"},
                "inputs": [{"name": "input.json", "sha256": digest(request)}],
            }), RESULT[name])

    def test_records_equal_the_design_and_the_data(self):
        """T1.4. Every field, with exact types."""

        design = (DESIGN / "EXPECTED_RESULTS.md").read_text(encoding="utf-8")

        def rows(table):
            return tuple(tuple(
                (column, tuple(value) if type(value) is list else value)
                for column, value in sorted(row.items()) if column != "type") for row in table)
        self.assertEqual(pins.DESCRIBE_CASE_NAMES, NAMES)
        for name, field in zip(NAMES, ("chains", "compositions")):
            case = case_of(name)
            result = json.loads(RESULT[name])["payload"]
            request = json.loads(REQUEST[name])["payload"]
            wanted = pins.DescribeCase(
                name, "p01.n4", digest(N4.rules), digest(N4.architecture),
                digest(REQUEST[name]), len(REQUEST[name]), digest(RESULT[name]), len(RESULT[name]),
                N4.rule_key, N4.architecture_key, 106, FOLDERS[name], field,
                rows(request[field]), rows(result["chains"]), rows(result["blocks"]),
                rows(result["properties"]))
            self.assertTrue(pins.exact_same(tuple(case), tuple(wanted)))
            self.assertTrue(pins.same_case(case, wanted))
            self.assertTrue(pins.is_approved(case))
            for value in (case.rules_sha256, case.architecture_sha256, case.request_sha256,
                          case.result_sha256):
                self.assertIn(value, design)
        self.assertEqual({digest(PLANS[scope]): scope for scope in REPORTS}, pins.DESCRIBE_PLAN_SCOPES)
        self.assertFalse(set(pins.DESCRIBE_PLAN_SCOPES) & set(pins.PLAN_SCOPES))

    def test_malformed_cuts_and_compositions(self):
        """T1.5 and T1.6. The accepted wrapper and the rules above refuse the same."""

        from project01_ordered_units.tests.test_wrapper import call
        for n, cuts in ((4, [0]), (4, [4]), (4, [5]), (4, [-1]), (4, [2, 2]), (4, [2, 1]),
                        (4, [True]), (4, [2.0]), (4, ["2"]), (0, [])):
            with self.subTest(n=n, cuts=cuts):
                self.assertRaises(ValueError, lengths, n, cuts)
                self.assertNotEqual(call("describe", chain_request(n, cuts), 4).status, "success")
        for parts in ([], [0], [4, 0], [5, -1], [3, True], [3, 1.0], ["3", 1]):
            with self.subTest(parts=parts):
                self.assertRaises(ValueError, cut_list, parts)
                self.assertNotEqual(call("describe", parts_request(parts), 4).status, "success")
        both = json.loads(REQUEST["n4_cut2"])
        both["payload"].update(json.loads(REQUEST["comp_31"])["payload"])
        self.assertNotEqual(call("describe", canonical(both), 4).status, "success")
        for name in NAMES:
            self.assertEqual(call("describe", REQUEST[name], 4).status, "success")

    def test_the_binding_calculates_nothing(self):
        """T1.7."""

        tree = ast.parse((FOLDER / "real_describe.py").read_text(encoding="utf-8"))
        names = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
        self.assertEqual(names, {"project10_integration"})
        self.assertFalse([node for node in ast.walk(tree) if isinstance(node, (ast.BinOp, ast.AugAssign))])
        for path in FOLDER.glob("real_*.py"):
            text = path.read_text(encoding="utf-8")
            self.assertNotIn("project01_ordered_units", text, path.name)
            for node in ast.walk(ast.parse(text)):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    self.assertNotIn(node.func.id, ("sum", "accumulate", "divmod"), path.name)

    def test_the_same_mathematics_in_the_other_form(self):
        """T1.8."""

        for name, body in (("n4_cut2", parts_request([2, 2], "c.4.2")),
                           ("comp_31", chain_request(4, [3], "c.4.31"))):
            self.assertNotEqual(body, REQUEST[name])
            with CaseSite(name) as site:
                self.untouched(site, lambda: site.run(describe_request_bytes=body),
                               ConfigurationRefusal, PIN)

    def test_the_frozen_design_is_unchanged(self):
        rows = [line.split(" ", 2) for line in
                (DESIGN / "FROZEN.txt").read_text(encoding="utf-8").splitlines()]
        self.assertEqual({name for _digest, _size, name in rows}, {
            path.relative_to(DESIGN).as_posix() for path in DESIGN.rglob("*")
            if path.is_file() and path.name != "FROZEN.txt"})
        for wanted, size, name in rows:
            # A checkout may give the text documents Windows line endings.
            body = (DESIGN / name).read_bytes()
            if name.endswith((".md", ".txt")):
                body = body.replace(b"\r\n", b"\n")
            self.assertEqual((digest(body), len(body)), (wanted, int(size)), name)


class Records(Check):
    """ED-61-2 to ED-61-4. Which record gives which operation."""

    def test_operations(self):
        for name in COUNTS:
            self.assertEqual(pins.operation_of(case_of(name)), pins.count_operation())
        for name in NAMES:
            op = pins.operation_of(case_of(name))
            self.assertEqual(
                (op.command, op.stage_id, op.request_bundle, op.result_bundle, op.decision,
                 op.evidence_key, op.reason_pin, op.reason_case, op.reason_rejected),
                ("describe", "P01.describe", "DescribeRequest", "DescribeResult", "bound-describe",
                 "describe_request_sha256", PIN, UNAPPROVED, "describe request rejected"))
        for thing in (None, "describe", (), tuple(case_of("n4")), tuple(case_of("comp_31")),
                      mock.Mock(command="describe")):
            self.assertIsNone(pins.operation_of(thing))
            self.assertFalse(pins.is_approved(thing))

    def test_accepted_constants_are_read_when_asked(self):
        with mock.patch.object(pins, "COMMAND", "changed"):
            self.assertEqual(pins.operation_of(case_of("n4")).command, "changed")
        self.assertEqual(pins.operation_of(case_of("n4")).command, "count")

    def test_names(self):
        for name in (None, "", "n4", "n6", "N4_CUT2", b"n4_cut2", 4, ("n4_cut2",)):
            self.assertIsNone(pins.approved_describe_case(name))
        for name in NAMES:
            self.assertIsNone(pins.approved_case(name))

    def test_only_exact_records_are_approved(self):
        for name in NAMES:
            case, foreign = case_of(name), case_of(other(name))
            self.assertTrue(pins.is_approved(pins.DescribeCase(*case)))
            with self.assertRaises(AttributeError):
                case.name = other(name)
            for field, value in zip(case._fields, case):
                wrong = [None, getattr(foreign, field)] if getattr(foreign, field) != value else [None]
                if type(value) is int:
                    wrong += [value + 1, float(value)]
                elif type(value) is str:
                    wrong += [value + "x", value.encode()]
                else:
                    wrong += [list(value), value + value, ()]
                for item in wrong:
                    record = case._replace(**{field: item})
                    self.assertFalse(pins.is_approved(record), (field, item))
                    self.assertFalse(pins.same_case(case, record), (field, item))
            row = case.properties[0]
            inexact = tuple((k, int(v) if type(v) is bool else v) for k, v in row)
            self.assertEqual(inexact, row)
            self.assertFalse(pins.is_approved(case._replace(properties=(inexact,))))
            self.assertFalse(pins.same_case(case, case_of("n4")))
            self.assertFalse(pins.same_case(tuple(case), tuple(case)))


class SuccessfulRuns(Check):
    """T2."""

    def test_both_plans_in_one_store(self):
        """T2.1 to T2.8, in the order of the later launches: D02, then D03."""

        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                installed = {p: p.read_bytes() for p in site.version.rglob("*") if p.is_file()}
                before, held = {}, {}
                for number, (scope, status, rows) in enumerate(
                        (("D02", "incomplete", 11), ("D03", "complete", 1)), 1):
                    result = site.run(scope, **held)
                    attempt = self.completed(result)
                    evidence, run_id = result.evidence, attempt["run_id"]
                    self.assertEqual(result.report_bytes,
                                     REPORTS[scope].replace(STANDIN, run_id.encode()))
                    self.assertEqual(site.argv[-1][0][:1] + [site.argv[-1][1], site.argv[-1][2]],
                                     ["describe", REQUEST[name], 8000])
                    self.assertEqual(len(site.launches), number)
                    self.check_evidence(name, scope, status, result, number)
                    stages = json.loads(result.report_bytes)["payload"]["stages"]
                    self.assertEqual(len(stages), rows)
                    self.assertEqual([s["stage_id"] for s in stages if s["schedule"] == "completed"],
                                     ["P01.describe"])
                    if scope == "D02":
                        self.assertEqual(stage_of(result, "P01.count")["reason"], "not-integrated")
                    self.assertFalse([s for s in stages if s["schedule"] == "failed"])
                    self.assertEqual(result.evidence["counts"]["failed"], 0)
                    after = site.files()
                    self.assertEqual(site.entries(), 2 * number)
                    self.assertTrue(all(after[key] == body for key, body in before.items()
                                        if key != "anchor.json"))
                    self.check_entries(name, after, attempt, 2 * number)
                    before = after
                    held = {"trusted_seq": evidence["seq"], "trusted_head": evidence["head"]}
                for wrong in ({"trusted_seq": 2}, {"trusted_head": "0" * 64},
                              {"trusted_seq": 0, "trusted_head": ""}):
                    self.untouched(site, lambda: site.run("D03", **{**held, **wrong}), TrustRefusal,
                                   "conflicting independently held records")
                self.assertEqual({p: p.read_bytes() for p in installed}, installed)

    def check_evidence(self, name, scope, status, result, number):
        evidence = result.evidence
        attempt = evidence["attempts"][0]
        self.assertEqual(set(evidence), {
            "interface_version", "mode", "plan_scope", "request_sha256", "availability",
            "manifest_sha256", "call_digest", "describe_request_sha256", "timeout_ms", "seq",
            "head", "status", "counts", "attempts", "launches"})
        self.assertEqual(
            (evidence["mode"], evidence["plan_scope"], evidence["request_sha256"],
             evidence["availability"], evidence["describe_request_sha256"], evidence["status"],
             evidence["seq"], evidence["launches"]),
            ("real", scope, digest(PLANS[scope]), "bound", digest(REQUEST[name]), status,
             2 * number, 1))
        self.assertEqual(set(attempt), set(real_trust.ATTEMPT_FIELDS))
        self.assertEqual((attempt["stage_id"], attempt["fixture_id"], attempt["execution"]),
                         ("P01.describe", "real", "ok"))

    def check_entries(self, name, files, attempt, last):
        """T2.7. The two newest entries, field by field, and the stored bytes."""

        chain = {seq: json.loads(files["ledger/%d.json" % seq])["payload"]
                 for seq in range(1, last + 1)}
        common = {"type": "SectionRecord", "command": "describe", "component": "P01",
                  "ruleset_id": "p01.n4", "ruleset_sha256": digest(N4.rules)}
        for seq, bundle, body, instance, extra in (
            (last - 1, "DescribeRequest", REQUEST[name], attempt["input_instance_id"], {
                "writer_kind": "fixture", "stage": "P01.describe",
                "fixture_sha256": digest(REQUEST[name])}),
            (last, "DescribeResult", RESULT[name], attempt["run_id"], {
                "writer_kind": "invocation", "run_id": attempt["run_id"]}),
        ):
            path = "sections/p01.n4/%s/%s.json" % (bundle, instance)
            wanted = {**common, **extra, "bundle": bundle, "instance_id": instance, "path": path,
                      "seq": seq, "sha256": digest(body), "size": len(body)}
            if seq > 1:
                wanted["previous_entry_sha256"] = digest(files["ledger/%d.json" % (seq - 1)])
            self.assertEqual(chain[seq], wanted)
            self.assertEqual(files[path], body)

    def test_changing_operations_in_one_process(self):
        """T2.9."""

        for name in ("n4_cut2", "n4", "comp_31", "n6", "n4_cut2", "n1", "comp_31", "n12"):
            with self.subTest(case=name), CaseSite(name) as site:
                describe = name in NAMES
                result = site.run("D02" if describe else "R02")
                attempt = self.completed(result)
                keys = {"describe_request_sha256", "count_request_sha256"} & set(result.evidence)
                own = "describe" if describe else "count"
                self.assertEqual(keys, {own + "_request_sha256"})
                self.assertEqual((site.argv[0][0][0], attempt["stage_id"]), (own, "P01." + own))
                self.assertEqual(result.evidence[own + "_request_sha256"], case_of(name).request_sha256)


class Selection(Check):
    """T3 and T11. Nothing is written and no process is requested."""

    def test_availability(self):
        """T3.1."""

        decide = real_config.normalize_real_availability
        for table, wanted in (
            ({DESCRIBE: "integrated"}, "bound-describe"), ({COUNT: "integrated"}, "bound"),
            ({}, "unbound"), ({DESCRIBE: "not-integrated"}, "unbound"),
            ({DESCRIBE: "integrated", COUNT: "not-integrated"}, "bound-describe"),
            ({DESCRIBE: "integrated", COUNT: "unavailable"}, "bound-describe"),
            ({DESCRIBE: "not-integrated", COUNT: "integrated"}, "bound"),
            ({DESCRIBE: "integrated", DESCRIBE[:2]: "integrated"}, "bound-describe"),
        ):
            self.assertEqual(decide(table), wanted, table)
        for table, reason in (
            ({DESCRIBE: "integrated", COUNT: "integrated"}, FOREIGN_COMMAND),
            ({DESCRIBE[:2]: "integrated"}, "legacy availability cannot bind"),
            ({DESCRIBE: "integrated", DESCRIBE[:2]: "unavailable"}, "conflicting availability keys"),
            ({DESCRIBE: "fixture-only"}, "malformed availability"),
        ):
            self.refused(decide(table), ConfigurationRefusal, reason)
        gate = real_config.real_availability
        count, describe = ({"component": "P01", "command": c} for c in ("count", "describe"))
        self.assertEqual(gate(describe, "bound-describe"), ("proceed", None))
        for stage, decision in ((count, "bound-describe"), (describe, "bound"), (describe, "unbound")):
            self.assertEqual(gate(stage, decision), ("not-run", "not-integrated"))

    def test_forbidden_operations(self):
        """T11. Three P01 commands can be bound since Assignment 67, by their own cases.

        For a describe case they stay refused, with nothing written. AM-67-2 changes the
        reason of these three to the one of a count that is named alone. T3.2.
        """

        inventory = json.loads(helpers.read_data("p10.planned-inventory.json"))
        commands = {("P01", name) for name in ("equal-partitions", "refine", "join-meet")}
        for edge in inventory["carrying_edges"]:
            for side in ("producer", "consumer"):
                commands.add((edge[side + "_component"], edge[side + "_command"]))
        # The inventory names the accepted count too. It is not a forbidden operation.
        self.assertIn(COUNT[:2], commands)
        commands.remove(COUNT[:2])
        self.assertEqual({component for component, _command in commands},
                         {"P%02d" % number for number in range(1, 10)})
        with CaseSite("n4_cut2") as site:
            for command in sorted(commands):
                for table in ({(*command, "real"): "integrated"},
                              {(*command, "real"): "integrated", DESCRIBE: "integrated"}):
                    alone = command[0] == "P01" and len(table) == 1
                    self.untouched(site, lambda: site.run(availability=table),
                                   ConfigurationRefusal, MISMATCH if alone else FOREIGN_COMMAND)

    def test_fixture_mode_refuses_describe(self):
        """T11. As before: the fixture registry has no such command."""

        temp = Path(tempfile.mkdtemp(prefix="p62f"))
        self.addCleanup(shutil.rmtree, temp, True)
        program = temp / "child.exe"
        program.write_bytes(b"not a program")
        config = helpers.fixture_config(str(temp), ("child.exe", program.read_bytes(), str(program)))
        config["availability"][DESCRIBE] = "integrated"
        body = helpers.encode_machine_request([], [("f", "P01.describe", "P01", "describe")], [])
        self.refused(run_machine(body, config), InputRejection, "unknown command")

    def test_the_two_selections_must_agree(self):
        """T3.2."""

        for name, key in [(n, COUNT) for n in NAMES] + [(n, DESCRIBE) for n in COUNTS]:
            with self.subTest(case=name), CaseSite(name) as site:
                for scope in ("D02", "D03", "R02", "R03"):
                    self.untouched(site, lambda: site.run(scope, availability={key: "integrated"}),
                                   ConfigurationRefusal, MISMATCH)

    def test_the_closed_key_set(self):
        """T3.3."""

        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                config = site.config()
                for key in set(config) - {"mode", "availability"}:
                    short = {k: v for k, v in config.items() if k != key}
                    with site.recorder():
                        self.untouched(site, lambda: run_machine(PLANS["D03"], short),
                                       ConfigurationRefusal, INCOMPLETE)
                extra = {"count_request_bytes": N4.request, "case": name, "n": 4,
                         "describe_request_sha256": digest(REQUEST[name]),
                         "result_sha256": digest(RESULT[name])}
                for number in (1, 6, 12):
                    extra.update(count_doc("n%d" % number).keys())
                for key, value in extra.items():
                    self.untouched(site, lambda: site.run(**{key: value}),
                                   ConfigurationRefusal, UNEXPECTED)
                for held in ({"trusted_seq": 0}, {"trusted_head": ""}):
                    self.untouched(site, lambda: site.run(**held), ConfigurationRefusal, INCOMPLETE)
        for name in COUNTS:
            with self.subTest(case=name), CaseSite(name) as site:
                for key, value in (("describe_case", "n4_cut2"),
                                   ("describe_request_bytes", REQUEST["n4_cut2"])):
                    self.untouched(site, lambda: site.run(**{key: value}),
                                   ConfigurationRefusal, UNEXPECTED)

    def test_exact_types(self):
        """T3.4."""

        class Text(str):
            pass

        class Body(bytes):
            pass
        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                for key, values in (
                    ("describe_case", (Text(name), name.encode(), None, 4, case_of(name))),
                    ("describe_request_bytes", (Body(REQUEST[name]), bytearray(REQUEST[name]),
                                                REQUEST[name].decode(), None)),
                    ("p01_n4_rule_bytes", (Body(N4.rules), N4.rules.decode(), None)),
                    ("p01_n4_architecture_bytes", (bytearray(N4.architecture), None)),
                    ("reserved_roots", ([], (1,))), ("timeout_ms", (True, 8000.0)),
                ):
                    for value in values:
                        self.untouched(site, lambda: site.run(**{key: value}),
                                       ConfigurationRefusal, MALFORMED)

    def test_case_names(self):
        """T3.5."""

        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                for value in ("", "n4", "n6", name.upper(), FILES[name], name + " ", FOLDERS[name]):
                    self.untouched(site, lambda: site.run(describe_case=value),
                                   ConfigurationRefusal, "unknown describe case")

    def test_other_requests(self):
        """T3.6 and T3.7. Every other cut set and composition of 4 too."""

        cut_sets = [list(c) for size in range(4) for c in combinations(range(1, 4), size)]
        for name in NAMES:
            chain_id = "c.4.2" if name == "n4_cut2" else "c.4.31"
            bodies = [REQUEST[other(name)]] + [count_doc(n).request for n in COUNTS]
            bodies += [chain_request(4, cuts, chain_id) for cuts in cut_sets]
            bodies += [parts_request(parts, chain_id) for parts in compositions(4)]
            good = json.loads(REQUEST[name])
            table = "chains" if name == "n4_cut2" else "compositions"
            for change in ({table: good["payload"][table] * 2}, {"sources": []}, {table: []},
                           {"chains": [], "compositions": []}):
                bodies.append(canonical({**good, "payload": {**good["payload"], **change}}))
            bodies += [json.dumps(good, sort_keys=True).encode(), REQUEST[name] + b"\n", b"", b"{"]
            wrong = [body for body in bodies if body != REQUEST[name]]
            self.assertEqual(len(bodies) - len(wrong), 1)
            with self.subTest(case=name), CaseSite(name) as site:
                for body in wrong:
                    self.untouched(site, lambda: site.run(describe_request_bytes=body),
                                   ConfigurationRefusal, PIN)

    def test_the_decoded_request_is_checked_too(self):
        """The digest check comes first. These answers need a changed pin."""

        sources = json.loads(REQUEST["n4_cut2"])
        sources["payload"]["sources"] = []
        for body, reason in ((chain_request(4, [1]), PIN), (canonical(sources), PIN), (b"{", None)):
            case = case_of("n4_cut2")._replace(request_sha256=digest(body), request_size=len(body))
            with self.subTest(body=body[-60:]), CaseSite("n4_cut2") as site, \
                    mock.patch.dict(pins._DESCRIBE_CASES, {"n4_cut2": case}):
                self.untouched(site, lambda: site.run(describe_request_bytes=body),
                               ConfigurationRefusal, reason)

    def test_other_containers(self):
        """T3.8."""

        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                for number in ("n1", "n6", "n12"):
                    doc = count_doc(number)
                    for change in ({"p01_n4_rule_bytes": doc.rules},
                                   {"p01_n4_architecture_bytes": doc.architecture},
                                   {"p01_n4_rule_bytes": doc.rules,
                                    "p01_n4_architecture_bytes": doc.architecture}):
                        self.untouched(site, lambda: site.run(**change),
                                       ConfigurationRefusal, "ruleset-not-approved")

    def test_machine_requests(self):
        """T3.9."""

        twice = helpers.encode_machine_request(
            [], [("real", "P01.describe", "P01", "describe"), ("two", "P01.describe", "P01", "describe")],
            [], pins.INVENTORY_SHA256)
        changed_byte = PLANS["D03"].replace(b"P01.describe", b"P01.describf")
        self.assertNotEqual(changed_byte, PLANS["D03"])
        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                for body in ("R02", "R03", twice, changed_byte):
                    self.untouched(site, lambda: site.run(body), InputRejection, IDENTITY)
                self.untouched(site, lambda: site.run(b"{"), InputRejection, "malformed MachineRequest")
        for name in COUNTS:
            with self.subTest(case=name), CaseSite(name) as site:
                for scope in ("D02", "D03"):
                    self.untouched(site, lambda: site.run(scope), InputRejection, IDENTITY)

    def test_plan_identity(self):
        """The plan rule behind the pinned digests, for both operations."""

        row = {"fixture_id": "real", "component": "P01"}
        for op in (pins.count_operation(), pins.operation_of(case_of("comp_31"))):
            good = {**row, "stage_id": op.stage_id, "command": op.command}
            for rows, wanted in (
                ([good], None), ([], "unauthorized command or pin"),
                ([good, good], "duplicate logical " + op.stage_id),
                ([{**good, "stage_id": "P01.x"}], "unauthorized command or pin"),
                ([{**good, "command": "refine"}], "unauthorized command or pin"),
                ([good, {**good, "fixture_id": "f"}], "foreign fixture_id"),
            ):
                self.assertEqual(real_count.plan_problem(rows, op), wanted)
        self.assertIsNone(real_count.plan_problem(
            [{**row, "stage_id": "P01.count", "command": "count"}]))


class Comparison(Check):
    """T4.3 to T4.5. The table comparison, asked directly."""

    def tables(self, name):
        case = case_of(name)
        return {table: tuple(dict(row) for row in getattr(case, table)) for table in TABLES}

    def test_exact_tables(self):
        for name in NAMES:
            case, good = case_of(name), self.tables(name)
            self.assertIsNone(real_describe.describe_result_problem(case, good))
            turned = {t: tuple(dict(reversed(row.items())) for row in rows) for t, rows in good.items()}
            self.assertIsNone(real_describe.describe_result_problem(case, turned))
            self.assertIsNone(real_describe.describe_result_problem(case, {**good, "sources": ()}))

    def wrong_tables(self, rows):
        first = rows[0]
        yield from (None, (), [dict(row) for row in rows], rows + (dict(first),), "x", 1)
        for row in (tuple(first.items()), list(first.items()), None, "x", list(first)):
            yield (row,) + rows[1:]
        if len(rows) > 1:
            yield tuple(reversed(rows))
            yield rows[:1]
        for index, row in enumerate(rows):
            for new in self.wrong_rows(row):
                yield rows[:index] + (new,) + rows[index + 1:]

    def wrong_rows(self, row):
        yield {**row, "extra": 1}
        yield {**row, 5: 1}
        yield {**row, "block_length": None} if "block_length" not in row else {**row, "extra": None}
        for column, value in row.items():
            yield {k: v for k, v in row.items() if k != column}
            yield {(k if k != column else k.encode()): v for k, v in row.items()}
            values = [None]
            if type(value) is tuple:
                values += [list(value), value + (1,), value[:-1], tuple(map(float, value)),
                           (True,) + value[1:]]
            elif type(value) is bool:
                values += [not value, int(value)]
            elif type(value) is int:
                values += [value + 1, float(value), str(value)]
                values += [bool(value)] if value in (0, 1) else []
            else:
                values += [value + "x", value.encode()]
            for wrong in values:
                yield {**row, column: wrong}

    def test_every_single_difference(self):
        for name in NAMES:
            case, good, count = case_of(name), self.tables(name), 0
            for table, reason in TABLES.items():
                for rows in self.wrong_tables(good[table]):
                    count += 1
                    found = real_describe.describe_result_problem(case, {**good, table: rows})
                    self.assertEqual(found, reason, (table, rows))
                short = {key: rows for key, rows in good.items() if key != table}
                self.assertEqual(real_describe.describe_result_problem(case, short), reason)
            self.assertGreater(count, 80)

    def test_the_first_reason(self):
        for name in NAMES:
            case, good = case_of(name), self.tables(name)
            for bad, reason in ((("chains", "blocks"), CHAIN), (("blocks", "properties"), BLOCK),
                                (("chains", "properties"), CHAIN), (tuple(TABLES), CHAIN)):
                found = real_describe.describe_result_problem(case, {**good, **dict.fromkeys(bad, ())})
                self.assertEqual(found, reason)
            for payload in (None, (), "x", {}, [good]):
                self.assertEqual(real_describe.describe_result_problem(case, payload), CHAIN)

    def test_a_constant_that_names_a_column_twice(self):
        for name in NAMES:
            case, good = case_of(name), self.tables(name)
            for table, reason in TABLES.items():
                rows = getattr(case, table)
                twice = case._replace(**{table: (rows[0] + rows[0][:1],) + rows[1:]})
                self.assertEqual(real_describe.describe_result_problem(twice, good), reason)
                self.assertFalse(pins.is_approved(twice))

    def test_the_request_rule(self):
        for name in NAMES:
            case = case_of(name)
            field = case.request_field
            rows = tuple(dict(row) for row in case.request_rows)
            absent = "compositions" if field == "chains" else "chains"
            ask = real_describe.describe_request_problem
            self.assertIs(ask(case, {field: rows}), False)
            for payload in (None, {}, (), {field: ()}, {field: rows * 2}, {field: list(rows)},
                            {absent: rows}, {field: rows, absent: ()}, {field: rows, "sources": ()}):
                self.assertTrue(ask(case, payload), payload)
            for row in self.wrong_rows(rows[0]):
                self.assertTrue(ask(case, {field: (row,)}), row)


def put(table, index, **values):
    return lambda payload: payload[table][index].update(values)


def every(*acts):
    def run(payload):
        for act in acts:
            act(payload)
    return run


def no_length(payload):
    payload["properties"][0].pop("block_length", None)


def wrong_outputs(name):
    """``(label, body, reason in a run, reason when asked)``. EXPECTED_RESULTS section 9."""

    equal = name == "n4_cut2"
    good = json.loads(RESULT[name])
    no_provenance = canonical({k: v for k, v in good.items() if k != "provenance"})
    decode, provenance = "output decode failure", "output provenance mismatch"

    def one(label, act, reason, asked=None):
        return label, changed(name, act), reason, asked or reason
    first, second = put("blocks", 0, length=1), put("blocks", 1, start=1, length=3)
    exchanged = [no_length] if equal else [put("properties", 0, block_length=3)]
    rows = [
        ("the other describe result", RESULT[other(name)], NOT_ATTEMPTED, provenance),
        ("no provenance", no_provenance, NOT_ATTEMPTED, provenance),
        ("the count result", N4.result, NOT_ATTEMPTED, decode),
        ("one byte absent", RESULT[name][:-1], NOT_ATTEMPTED, decode),
        ("empty", b"", NOT_ATTEMPTED, decode),
        one("a Boolean count", put("properties", 0, block_count=True), NOT_ATTEMPTED, decode),
        ("no file", False, NOT_ATTEMPTED, "output unreadable"),
        one("chain_id", put("chains", 0, chain_id="c.4.9"), CHAIN),
        one("n", put("chains", 0, n=5), CHAIN),
        one("cuts [1]", put("chains", 0, cuts=[1]), CHAIN),
        one("no cuts", put("chains", 0, cuts=[]), CHAIN),
        one("cuts [1, 3]", put("chains", 0, cuts=[1, 3]), CHAIN),
        one("second start", put("blocks", 1, start=1), BLOCK),
        one("first length", first, BLOCK),
        one("second block absent", lambda p: p["blocks"].pop(), BLOCK),
        one("blocks in the other order", lambda p: p["blocks"].reverse(), BLOCK),
        one("block_count 3", put("properties", 0, block_count=3), PROPERTIES),
        one("composition [1, 3]", put("properties", 0, composition=[1, 3]), PROPERTIES),
        one("equality only", put("properties", 0, is_equal=not equal), PROPERTIES),
        one("equality and its length", every(
            put("properties", 0, is_equal=not equal), *exchanged), PROPERTIES),
        one("block_length only", exchanged[0], PROPERTIES),
        one("cuts and composition", every(
            put("chains", 0, cuts=[1]), put("properties", 0, composition=[1, 3])), CHAIN),
        one("block and composition", every(
            first, put("properties", 0, composition=[1, 3])), BLOCK),
        one("the complete answer for cuts [1]", every(
            put("chains", 0, cuts=[1]), first, second,
            put("properties", 0, composition=[1, 3], is_equal=False), no_length), CHAIN),
        one("empty sources", lambda p: p.update(sources=[]), WITNESS),
        ("final line", RESULT[name] + b"\n", NOT_ATTEMPTED, WITNESS),
        ("spaces", json.dumps(good, sort_keys=True).encode(), NOT_ATTEMPTED, WITNESS),
    ]
    if equal:
        rows.append(one("block_length 4", put("properties", 0, block_length=4), PROPERTIES))
    return rows


class WrongResults:
    """T4.1, T4.2, and T4.6 for one case."""

    name = None

    def test_wrong_outputs(self):
        for number, (label, body, reason, asked) in enumerate(wrong_outputs(self.name)):
            with self.subTest(output=label), CaseSite(self.name) as site:
                result = site.run(("D02", "D03")[number % 2], output=body)
                attempt = self.completed(result)
                row = stage_of(result)
                self.assertEqual((row["schedule"], row["reason"]), ("failed", reason))
                word = "ok"
                if reason == NOT_ATTEMPTED:
                    word = "missing-output" if body is False else "invalid-output"
                self.assertEqual(attempt["execution"], word)
                self.assertEqual((site.entries(), len(site.launches)), (1, 1))
                self.assertFalse(attempt["output_store_called"])
                self.assertFalse([key for key in site.files() if "DescribeResult" in key])
                self.assertEqual(result.evidence["status"], "incomplete")
                opened = real_config.open_real_configuration(site.config())
                offered = None if body is False else body
                self.assertEqual(real_count.output_problem(
                    offered, digest(offered or b""), opened), asked)

    def test_the_order_of_the_checks(self):
        with CaseSite(self.name) as site:
            opened = real_config.open_real_configuration(site.config())
        good = RESULT[self.name]
        for offered, sealed, wanted in (
            (good, digest(good), None), (None, digest(good), "output unreadable"),
            (bytearray(good), digest(good), "output unreadable"),
            (b"x", "0" * 64, "output digest mismatch"), (b"x", digest(b"x"), "output decode failure"),
        ):
            self.assertEqual(real_count.output_problem(offered, sealed, opened), wanted)
        opened.case = opened.case._replace(result_size=1)
        self.assertEqual(real_count.output_problem(good, digest(good), opened),
                         "output provenance mismatch")
        opened.case = case_of("n4")
        self.assertEqual(real_count.output_problem(good, digest(good), opened),
                         "output provenance mismatch")


class WrongResultsCut2(WrongResults, Check):
    name = "n4_cut2"


class WrongResultsComp31(WrongResults, Check):
    name = "comp_31"


class PinnedFailures:
    """T4.7 and T5.1 to T5.3. All 42 pinned failure reports, for one case."""

    name = None

    def check(self, label, drive, execution=None, launch="no"):
        for scope in ("D02", "D03"):
            with self.subTest(report=label, scope=scope), CaseSite(self.name) as site:
                result = drive(site, scope)
                attempt = self.completed(result)
                body = result.report_bytes
                if attempt["run_id"]:
                    self.assertEqual(body.count(attempt["run_id"].encode()), 1)
                    body = body.replace(attempt["run_id"].encode(), STANDIN)
                self.assertEqual((digest(body), len(body)), self.pinned[scope + "." + label])
                self.assertEqual((attempt["execution"], attempt["launch_observed"]), (execution, launch))
                self.assertEqual(result.evidence["describe_request_sha256"], digest(REQUEST[self.name]))
                entries = 0 if label.startswith(("N01", "N02")) else 1
                self.assertEqual((result.evidence["seq"], site.entries()), (entries, entries))
                self.assertFalse([key for key in site.files() if "DescribeResult" in key])
                started = 0 if launch == "no" else 1
                self.assertEqual(len(site.launches), started)
                self.assertEqual(result.evidence["launches"], 1 if launch == "yes" else 0)
                self.seen.add(scope + "." + label)

    def test_pinned_reports(self):
        self.seen = set()
        self.pinned = {}
        for line in (DATA / "NEGATIVE_REPORTS.txt").read_text(encoding="utf-8").splitlines():
            wanted, size, label = line.split(" | ")[0].split(" ")
            self.pinned[label] = (wanted, int(size))
        self.assertEqual(len(self.pinned), 42)
        good = RESULT[self.name]
        bad_producer = good.replace(b'"component":"P01"', b'"component":"P02"')
        bad_chain = changed(self.name, put("chains", 0, cuts=[1]))

        def patched(target, name, value):
            def drive(site, scope):
                with mock.patch.object(target, name, value):
                    return site.run(scope)
            return drive

        def seamed(side, act):
            def drive(site, scope):
                with store_seam(side, act):
                    return site.run(scope)
            return drive

        def output(body):
            return lambda site, scope: site.run(scope, output=body)
        self.check("N01.routing-defect", patched(real_count, "tag", mock.Mock(return_value=None)))
        self.check("N01.routing-defect", patched(real_count, "sort", mock.Mock(return_value=object())))
        self.check("N02.input-store-refused", seamed("input", lambda call, _k: call(
            offered_bytes=REQUEST[other(self.name)])))

        def prepare_refused(site, scope):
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
            self.assertIsNone(attempt["run_id"])
            self.assertRegex(attempt["allocated_run_id"], r"\A[0-9a-f]{32}\Z")
            return result
        self.check("N03.prepare-refused", prepare_refused)
        for status, code, body in (
            ("timeout", outcome(timed_out=True, exit_code=None), False),
            ("start-failed", outcome(start_failed=True, exit_code=None), False),
            ("abnormal-termination", outcome(exit_code=7), False),
            ("abnormal-termination", outcome(signaled=True, exit_code=None), False),
            ("internal-error", outcome(exit_code=1), False),
            ("missing-output", OK, False), ("invalid-output", OK, good[:-1]),
            ("input-error", outcome(exit_code=2), error_document()),
        ):
            self.check("N04." + status, lambda site, scope: site.run(scope, code, body), status,
                       "not-proven" if status == "start-failed" else "yes")

        def stale(site, scope):
            with before_execute(lambda work: (work / "output.json").write_bytes(b"x")):
                return site.run(scope)
        self.check("N04.stale-output", stale, "stale-output")

        def artifact(site, scope):
            body = site.executable.read_bytes()
            with before_execute(lambda _w: site.executable.write_bytes(body + b"x")), \
                    after_execute(lambda _w: site.executable.write_bytes(body)):
                return site.run(scope)
        self.check("N04.artifact-refused", artifact, "artifact-refused")

        def after(act):
            def drive(site, scope):
                with after_execute(lambda work: act(work / "output.json")):
                    return site.run(scope)
            return drive
        self.check("N05.output-unreadable", after(os.remove), "ok", "yes")
        self.check("N06.output-digest-mismatch", after(lambda p: p.write_bytes(bad_chain)), "ok", "yes")
        real_problem = real_count.output_problem
        for label, body in (("N07.output-decode-failure", b"{}"),
                            ("N08.output-provenance-mismatch", bad_producer)):
            # The runner refuses these first, so the check is asked with other bytes.
            self.check(label, patched(
                real_count, "output_problem",
                lambda _offered, _digest, opened: real_problem(body, digest(body), opened)), "ok", "yes")
        for label, act in (
            ("N09.describe-chain-mismatch", put("chains", 0, cuts=[1])),
            ("N09.describe-block-mismatch", put("blocks", 0, length=1)),
            ("N09.describe-properties-mismatch", put("properties", 0, block_count=3)),
            ("N10.output-witness-mismatch", lambda p: p.update(sources=[])),
        ):
            self.check(label, output(changed(self.name, act)), "ok", "yes")
        self.check("N11.output-store-refused",
                   seamed("output", lambda call, _k: call(offered_bytes=bad_producer)), "ok", "yes")
        self.assertEqual(self.seen, set(self.pinned))


class PinnedFailuresCut2(PinnedFailures, Check):
    name = "n4_cut2"


class PinnedFailuresComp31(PinnedFailures, Check):
    name = "comp_31"


class NativeFailure(Check):
    """T5.2 and T5.4."""

    def test_raised_calls(self):
        for name in NAMES:
            for method, reason, tried, launch in (
                ("prepare", "prepare fault", False, "no"), ("execute", "execute fault", True, "not-proven"),
            ):
                with self.subTest(case=name, method=method), CaseSite(name) as site:
                    with mock.patch.object(Runner, method, side_effect=OSError("gone")):
                        result = self.refused(site.run(), TrustRefusal, reason)
                    bound = result.evidence["bound_run"]
                    attempt = bound["attempt"]
                    self.assertEqual((result.evidence["error"], result.evidence["message"]),
                                     ("OSError", "gone"))
                    self.assertEqual((attempt["execute_attempted"], attempt["launch_observed"]),
                                     (tried, launch))
                    self.assertEqual((site.entries(), len(site.launches), bound["pair"][0]), (1, 0, 1))

    def test_a_process_function_that_raises(self):
        """The request is counted once, and there is no retry."""

        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                self.refused(site.run(raises=OSError("gone")), TrustRefusal, "execute fault")
                self.assertEqual((site.entries(), len(site.launches)), (1, 1))

    def test_changed_installation(self):
        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                files = (site.executable, site.version / "manifest.json",
                         site.version / pins.ARTIFACT_FOLDER / "_internal/part03.bin")
                for path in files:
                    body = path.read_bytes()
                    path.write_bytes(body + b"x")
                    self.untouched(site, site.run, ConfigurationRefusal, "artifact not approved")
                    path.write_bytes(body)
            for part in range(3):
                with self.subTest(case=name, part=part), CaseSite(name) as site:
                    path = (site.executable, site.version / "manifest.json",
                            site.version / pins.ARTIFACT_FOLDER / "_internal/part03.bin")[part]

                    def damage(call, _kwargs):
                        value = call()
                        path.write_bytes(path.read_bytes() + b"x")
                        return value
                    with store_seam("input", damage):
                        self.refused(site.run(), TrustRefusal, "changed trusted artifact")
                    self.assertEqual((site.entries(), len(site.launches)), (1, 0))

    def test_a_failed_run_and_then_a_new_one(self):
        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                failed = site.run(result=outcome(exit_code=7), output=False)
                self.assertEqual(failed.evidence["seq"], 1)
                before = site.files()
                result = site.run()
                self.completed(result)
                after = site.files()
                self.assertEqual((result.evidence["seq"], len(site.launches)), (3, 2))
                self.assertTrue(all(after[k] == v for k, v in before.items() if k != "anchor.json"))


CHILD = """
#include <stdio.h>
#include <string.h>
int main(int argc, char **argv) {
  static const unsigned char body[] = {%s};
  FILE *handle;
  if (argc != 6 || strcmp(argv[1], "describe") != 0 || strcmp(argv[4], "--output") != 0) return 3;
  handle = fopen(argv[5], "wb");
  if (!handle) return 5;
  fwrite(body, 1, sizeof body, handle);
  fclose(handle);
  return 0;
}
"""


@unittest.skipUnless(shutil.which("gcc"), "gcc is not available")
class CompiledStandIn(Check):
    """A real process through the accepted runner. The program is a small stand-in."""

    def test_real_process(self):
        temp = Path(tempfile.mkdtemp(prefix="p62c"))
        self.addCleanup(shutil.rmtree, temp, True)
        for name in NAMES:
            source, target = temp / (name + ".c"), temp / (name + ".exe")
            source.write_text(CHILD % ",".join(map(str, RESULT[name])), encoding="utf-8")
            subprocess.run([shutil.which("gcc"), "-O2", "-o", str(target), str(source)],
                           check=True, capture_output=True)
            image = target.read_bytes()
            self.assertNotEqual(digest(image), APPROVED_PROGRAM)
            with self.subTest(case=name), CaseSite(name, executable=image) as site:
                with mock.patch.object(runner_core, "run_process", stand_in_process):
                    result = run_machine(PLANS["D02"], site.config())
                attempt = self.completed(result)
                self.assertEqual(result.report_bytes,
                                 REPORTS["D02"].replace(STANDIN, attempt["run_id"].encode()))
                self.assertEqual((attempt["launch_observed"], attempt["exit_code"]), ("yes", 0))


if __name__ == "__main__":
    unittest.main()
