"""Assignment 49. Native P01.count binding for n = 1, 4, and 12 beside n = 6.

Test groups follow p01_count_extension_design/TEST_PLAN.md. No test launches the
approved executable, and none is a proof. T10 needs its own authorization.
"""

import ast
import inspect
import json
import os
import re
import unittest
from itertools import combinations, permutations
from pathlib import Path
from unittest import mock

from machine_exchange import BYTE_LIMIT
from machine_runner import Runner
from machine_runner import core as runner_core

from project10_integration import (
    ConfigurationRefusal, InputRejection, MachineRun, TrustRefusal, real_config, real_count,
    real_pins as pins, real_trust, recover, run_machine,
)
from project10_integration.real_recover import recover_count
from project10_integration.tests import helpers
from project10_integration.tests.count_helpers import (
    DOCS, EXTENSION, NEW, NUMBERS, POINTS, REQUESTS, CaseSite, at, canonical, digest,
    fabricated, opened_paths,
)
from project10_integration.tests.real_helpers import (
    OK, ROOT, STANDIN, SUCCESS, Site, after_execute, anchor_bytes, before_execute, error_document, negative,
    outcome, store_seam,
)

PIN = "count request pin mismatch"
UNAPPROVED = "count case not approved"
INCOMPLETE = "incomplete trusted configuration"
UNEXPECTED = "unexpected trusted configuration field"
MALFORMED = "malformed trusted configuration"
FOREIGN = "cross-mode or foreign ledger"
FOLDER = Path(real_count.__file__).parent


def case_of(n):
    return pins.approved_case("n%d" % n)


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

        before = site.tree()
        launches = len(site.launches)
        result = self.refused(act(), kind, reason)
        self.assertEqual(site.tree(), before)
        self.assertEqual(len(site.launches), launches)
        return result


class Mathematics(Check):
    """T1. The counts are derived here again, without any project module."""

    def test_counts_by_enumeration_and_divisors(self):
        def sums(n):
            return [()] if n == 0 else [
                (first,) + rest for first in range(1, n + 1) for rest in sums(n - first)]
        table = {1: (1, 1), 2: (2, 2), 3: (4, 2), 4: (8, 3), 5: (16, 2), 6: (32, 4),
                 7: (64, 2), 8: (128, 4), 9: (256, 3), 10: (512, 4), 11: (1024, 2), 12: (2048, 6)}
        for n, wanted in table.items():
            ordered = set(sums(n))
            cuts = {
                tuple(b - a for a, b in zip((0,) + cut, cut + (n,)))
                for size in range(n) for cut in combinations(range(1, n), size)
            }
            self.assertEqual(ordered, cuts)
            equal = [blocks for blocks in ordered if len(set(blocks)) == 1]
            divisors = [d for d in range(1, n + 1) if n % d == 0]
            self.assertEqual(sorted(blocks[0] for blocks in equal), divisors)
            self.assertEqual((len(ordered), len(equal)), wanted)
            count, rest, prime = 1, n, 2
            while rest > 1:
                power = 0
                while rest % prime == 0:
                    rest, power = rest // prime, power + 1
                count, prime = count * (power + 1), prime + 1
            self.assertEqual(count, len(divisors))
            if n in NUMBERS:
                case = case_of(n)
                self.assertEqual((case.partitions, case.equal_partitions), wanted)

    def test_witness_bytes_are_rebuilt_from_the_values(self):
        for n, doc in DOCS.items():
            case = case_of(n)
            request, result = json.loads(doc.request), json.loads(doc.result)
            self.assertEqual((request["payload"]["n"], result["payload"]["counts"][0]["n"]), (n, n))
            self.assertEqual((canonical(request), canonical(result)), (doc.request, doc.result))
            self.assertIn(digest(doc.request).encode(), doc.result)
            self.assertEqual(doc.result, DOCS[6].result.replace(
                b'"equal_partitions":4,"n":6,"partitions":32',
                b'"equal_partitions":%d,"n":%d,"partitions":%d' % (case.equal_partitions, n, case.partitions),
            ).replace(digest(DOCS[6].request).encode(), digest(doc.request).encode()))

    def test_records_equal_the_design_and_the_inventory(self):
        design = (EXTENSION / "EXPECTED_RESULTS.md").read_text(encoding="utf-8")
        inventory = (Path(ROOT) / "project01_ordered_units/integration_design/CONTAINER.md").read_text(
            encoding="utf-8")
        for n, doc in DOCS.items():
            case = case_of(n)
            self.assertEqual(tuple(case), (
                "n%d" % n, n, doc.pin, digest(doc.rules), digest(doc.architecture),
                digest(doc.request), len(doc.request), doc.row["partitions"],
                doc.row["equal_partitions"], digest(doc.result), len(doc.result),
                doc.rule_key, doc.architecture_key, doc.limit, doc.folder))
            for value in (case.rules_sha256, case.architecture_sha256):
                self.assertIn(value, design)
                self.assertIn(value, inventory)
            for value in (case.request_sha256, case.result_sha256):
                self.assertIn(value, design)
        self.assertEqual(set(pins.CASE_NAMES), {doc.name for doc in DOCS.values()})
        for name in ("n2", "n5", "p01.n1", "", None, 1, ("n1",)):
            self.assertIsNone(pins.approved_case(name))

    def test_the_binding_imports_no_core_and_computes_no_count(self):
        for path in FOLDER.glob("real_*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom):
                    self.assertFalse(node.module.startswith("project01"), path.name)
                if isinstance(node, ast.BinOp):
                    self.assertNotIsInstance(node.op, (ast.Pow, ast.LShift, ast.FloorDiv), path.name)

    def test_the_frozen_design_is_unchanged(self):
        rows = [line.split(" ", 2) for line in
                (EXTENSION / "FROZEN.txt").read_text(encoding="utf-8").splitlines()]
        self.assertEqual({name for _d, _s, name in rows}, {
            p.relative_to(EXTENSION).as_posix() for p in EXTENSION.rglob("*")
            if p.is_file() and p.name != "FROZEN.txt"})
        for wanted, size, name in rows:
            body = (EXTENSION / name).read_bytes()
            self.assertEqual((digest(body), len(body)), (wanted, int(size)), name)


class SuccessfulRuns(Check):
    """T2."""

    def test_each_case_in_both_plans_twice_and_recovered(self):
        for n in NUMBERS:
            for scope, status in (("R02", "incomplete"), ("R03", "complete")):
                with self.subTest(n=n, scope=scope), CaseSite(n) as site:
                    installed = {p: p.read_bytes() for p in site.version.rglob("*") if p.is_file()}
                    result = site.run(scope)
                    attempt = self.completed(result)
                    self.assertEqual(result.report_bytes, SUCCESS[scope].replace(
                        STANDIN, attempt["run_id"].encode()))
                    evidence = result.evidence
                    self.assertEqual(set(evidence), {
                        "interface_version", "mode", "plan_scope", "request_sha256", "availability",
                        "manifest_sha256", "call_digest", "count_request_sha256", "timeout_ms",
                        "seq", "head", "status", "counts", "attempts", "launches"})
                    self.assertEqual(set(attempt), set(real_trust.ATTEMPT_FIELDS))
                    self.assertEqual(
                        (evidence["count_request_sha256"], evidence["status"], evidence["seq"],
                         evidence["launches"], evidence["plan_scope"]),
                        (digest(site.doc.request), status, 2, 1, scope))
                    self.assertEqual(site.launches, [site.executable.as_posix()])
                    first = site.files()
                    stored = "section/sections/%s/CountResult/%s.json" % (site.doc.pin, attempt["run_id"])
                    self.assertEqual(first[stored], site.doc.result)
                    again = site.run(scope, trusted_seq=2, trusted_head=evidence["head"])
                    second = self.completed(again)
                    self.assertEqual(again.evidence["seq"], 4)
                    self.assertNotEqual(second["run_id"], attempt["run_id"])
                    later = site.files()
                    self.assertTrue(all(
                        later[name] == body for name, body in first.items() if name != "anchor.json"))
                    needed = [
                        {"ruleset_id": site.doc.pin, "bundle": "CountRequest",
                         "instance_id": attempt["input_instance_id"]},
                        {"ruleset_id": site.doc.pin, "bundle": "CountResult",
                         "instance_id": attempt["run_id"]},
                    ]
                    self.assertEqual(recover(
                        site.section.as_posix(), 4, again.evidence["head"], site.view(), needed,
                    ), [site.doc.request, site.doc.result])
                    self.assertEqual({p: p.read_bytes() for p in installed}, installed)


class Selection(Check):
    """T3 and T4. Nothing is written and no process is requested."""

    def test_container_keys(self):
        with CaseSite(1) as site:
            base = {k: v for k, v in site.config().items() if not k.startswith("p01_n")}

            def run(keys, **extra):
                with site.recorder():
                    return run_machine(REQUESTS["R02"], {**base, **keys, **extra})
            self.untouched(site, lambda: run({}), ConfigurationRefusal, INCOMPLETE)
            for doc in DOCS.values():
                for key, value in doc.keys().items():
                    self.untouched(site, lambda: run({key: value}), ConfigurationRefusal, INCOMPLETE)
                    self.untouched(site, lambda: run({**doc.keys(), key: value.decode()}),
                                   ConfigurationRefusal, MALFORMED)
                for name in ("n", "case", "case_name", "partitions", "p01_n2_rule_bytes",
                             "count_result_sha256", "request_sha256"):
                    self.untouched(site, lambda: run(doc.keys(), **{name: 1}),
                                   ConfigurationRefusal, UNEXPECTED)
            for left, right in combinations(DOCS.values(), 2):
                self.untouched(site, lambda: run({**left.keys(), **right.keys()}),
                               ConfigurationRefusal, UNEXPECTED)
            for left, right in permutations(DOCS.values(), 2):
                self.untouched(site, lambda: run({**left.keys(), right.rule_key: right.rules}),
                               ConfigurationRefusal, UNEXPECTED)
                self.untouched(site, lambda: run(
                    {left.rule_key: left.rules, right.architecture_key: right.architecture}),
                    ConfigurationRefusal, UNEXPECTED)

    def test_foreign_containers_and_requests(self):
        for n, m in permutations(NUMBERS, 2):
            with self.subTest(n=n, other=m), CaseSite(n) as site:
                doc, other = DOCS[n], DOCS[m]
                self.untouched(site, lambda: site.run(**{
                    doc.rule_key: other.rules, doc.architecture_key: other.architecture,
                }), ConfigurationRefusal, "ruleset-not-approved")
                self.untouched(site, lambda: site.run(count_request_bytes=other.request),
                               ConfigurationRefusal, PIN)

    def test_unsupported_and_invalid_inputs(self):
        for n in NUMBERS:
            with self.subTest(n=n), CaseSite(n) as site:
                old = b'"n":%d' % n
                self.assertEqual(site.doc.request.count(old), 1)
                bodies = [site.doc.request.replace(old, b'"n":' + text) for text in (
                    b"2", b"3", b"5", b"7", b"8", b"13", b"333", b"334", b"0", b"-1",
                    b'"%d"' % n, b"%d.0" % n, b'"1/2"', b"true", b"null", b"%d " % n,
                    b"%d,\"n\":%d" % (n, n), b'%d,"sources":[]' % n)]
                bodies += [site.doc.request.replace(old, b""), b""]
                for body in bodies:
                    self.untouched(site, lambda: site.run(count_request_bytes=body),
                                   ConfigurationRefusal, PIN)

    def test_accepted_type_rules(self):
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                for change in ({"reserved_roots": (1,)}, {"reserved_roots": []}, {"timeout_ms": True},
                               {"trusted_seq": "0", "trusted_head": ""}):
                    self.untouched(site, lambda: site.run(**change), ConfigurationRefusal, MALFORMED)
                self.untouched(site, lambda: site.run(trusted_seq=0), ConfigurationRefusal, INCOMPLETE)

    def test_section_root_limits(self):
        for n in NUMBERS:
            limit = DOCS[n].limit
            for length, admitted in ((limit, True), (limit + 1, False)):
                with self.subTest(n=n, length=length), CaseSite(n, section_length=length) as site:
                    self.assertEqual(len(site.section.as_posix()), length)
                    if not admitted:
                        self.untouched(site, site.run, ConfigurationRefusal, "unsafe path")
                        continue
                    with opened_paths() as paths:
                        self.completed(site.run())
                        paths = list(paths)
                    root = site.section.as_posix()
                    # T14.10, amended from 196 to 187 for the output. Assignment 49A.
                    self.assertEqual(max(len(p) for p in paths if p.startswith(root)), 200)
                    self.assertEqual(self.longest(paths, root, "CountRequest"), 200)
                    self.assertEqual(self.longest(paths, root, "CountResult"), 187)

    def longest(self, paths, root, bundle):
        return max(len(p) for p in paths if p.startswith(root) and "/%s/" % bundle in p)


class WrongResults(Check):
    """T5.1 to T5.5."""

    def test_wrong_results(self):
        for n in NEW:
            doc = DOCS[n]
            p, e = doc.row["partitions"], doc.row["equal_partitions"]
            cases = [(DOCS[m].result, None) for m in NUMBERS if m != n]
            cases += [(doc.changed(**change), None if 0 in change.values() else "count row mismatch")
                      for change in (
                          {"partitions": p + 1}, {"partitions": p - 1}, {"equal_partitions": e + 1},
                          {"equal_partitions": e - 1}, {"n": n + 1},
                          {"partitions": e, "equal_partitions": p}) if n != 1 or len(change) == 1]
            cases += [(doc.with_rows(0), "count row mismatch"), (doc.with_rows(2), "count row mismatch")]
            end = b'}],"type":"CountResult"'
            cases.append((doc.result.replace(end, b'}],"sources":[],"type":"CountResult"'),
                          "output witness mismatch"))
            cases += [(doc.result[:-1], None), (b"", None), (False, "missing-output")]
            cases.append((doc.result + b" " * BYTE_LIMIT, None))
            for body, reason in cases:
                with self.subTest(n=n, reason=reason, body=body if body is False else body[-60:]), \
                        CaseSite(n) as site:
                    result = site.run(output=body)
                    attempt = self.completed(result)
                    row = next(r for r in json.loads(result.report_bytes)["payload"]["stages"]
                               if r["stage_id"] == "P01.count")
                    self.assertEqual(row["schedule"], "failed")
                    if reason in (None, "missing-output"):
                        self.assertEqual((attempt["execution"], row["reason"]),
                                         (reason or "invalid-output", "publication not attempted"))
                    else:
                        self.assertEqual((attempt["execution"], row["reason"]), ("ok", reason))
                    self.assertEqual((site.entries(), len(site.launches)), (1, 1))
                    self.assertFalse(attempt["output_store_called"])
                    self.assertEqual(result.evidence["status"], "incomplete")


class PinnedFailures:
    """T5.6. The 38 pinned reports for one new case."""

    n = None

    def check(self, name, drive, execution=None, launch="no"):
        for scope in ("R02", "R03"):
            with self.subTest(case=name, scope=scope), CaseSite(self.n) as site:
                result = drive(site, scope)
                attempt = self.completed(result)
                expected = negative(scope, name)
                if attempt["run_id"]:
                    expected = expected.replace(STANDIN, attempt["run_id"].encode())
                self.assertEqual(result.report_bytes, expected)
                self.assertEqual((attempt["execution"], attempt["launch_observed"]), (execution, launch))
                self.assertEqual(result.evidence["count_request_sha256"], digest(site.doc.request))
                first = name.startswith(("N01", "N02"))
                self.assertEqual((result.evidence["seq"], site.entries()), (0, 0) if first else (1, 1))
                self.seen.add((scope, name))

    def test_pinned_reports(self):
        self.seen = set()
        doc = DOCS[self.n]
        row = b'"partitions":%d,' % doc.row["partitions"]
        bad_row = doc.changed(partitions=doc.row["partitions"] + 1)
        bad_producer = doc.result.replace(b'"component":"P01"', b'"component":"P02"')
        self.assertIn(row, doc.result)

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
        self.check("N01.routing-defect", patched(real_count, "tag", mock.Mock(return_value=None)))
        self.check("N01.routing-defect", patched(real_count, "sort", mock.Mock(return_value=object())))
        self.check("N02.input-store-refused", seamed("input", lambda call, _k: call(
            offered_bytes=DOCS[4 if self.n != 4 else 1].request)))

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
        for status, code, output in (
            ("timeout", outcome(timed_out=True, exit_code=None), False),
            ("start-failed", outcome(start_failed=True, exit_code=None), False),
            ("abnormal-termination", outcome(exit_code=7), False),
            ("internal-error", outcome(exit_code=1), False),
            ("missing-output", OK, False), ("invalid-output", OK, doc.result[:-1]),
            ("input-error", outcome(exit_code=2), error_document()),
        ):
            self.check("N04." + status, lambda site, scope: site.run(scope, code, output), status,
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
        self.check("N06.output-digest-mismatch", after(lambda p: p.write_bytes(bad_row)), "ok", "yes")
        real_problem = real_count.output_problem
        for name, body in (
            ("N07.output-decode-failure", b"{}"), ("N08.output-provenance-mismatch", bad_producer),
            ("N09.count-row-mismatch", bad_row),
            ("N10.output-witness-mismatch", doc.result.replace(row, row[:-1] + b" ,")),
        ):
            self.check(name, patched(real_count, "output_problem",
                                     lambda _o, _d, opened: real_problem(body, digest(body), opened)),
                       "ok", "yes")
        self.check("N11.output-store-refused",
                   seamed("output", lambda call, _k: call(offered_bytes=bad_producer)), "ok", "yes")
        self.assertEqual(self.seen, {
            tuple(p.name.split(".MachineReport")[0].split(".", 1))
            for p in (FOLDER / "p01_binding_design/negative").glob("*.MachineReport.standin.json")})
        self.assertEqual(len(self.seen), 38)


class PinnedFailuresN1(PinnedFailures, Check):
    n = 1


class PinnedFailuresN4(PinnedFailures, Check):
    n = 4


class PinnedFailuresN12(PinnedFailures, Check):
    n = 12


class LedgerAndAnchor(Check):
    """T6 and T7."""

    def test_foreign_ledger_in_the_own_folder(self):
        for m in NUMBERS:
            with CaseSite(m) as other:
                self.completed(other.run("R03"))
                for n in NUMBERS:
                    if n == m:
                        continue
                    with self.subTest(n=n, ledger=m), CaseSite(n) as site:
                        site.adopt(other)
                        before = site.files()
                        result = self.refused(site.run(), TrustRefusal, FOREIGN)
                        self.assertEqual((result.evidence["entry"], result.evidence["field"]),
                                         (1, "ruleset_id"))
                        self.assertIsNone(result.evidence["bound_run"]["pair"])
                        self.assertEqual((site.files(), site.launches), (before, []))

    def test_one_foreign_entry_in_a_coherent_chain(self):
        """T6.2. A real entry of another case, with a matching anchor."""

        stage = {"stage_id": "P01.count", "fixture_id": "real"}
        for n in NEW:
            for m in NUMBERS:
                if m == n:
                    continue
                with self.subTest(n=n, entry=m), CaseSite(n) as site, CaseSite(m) as other:
                    self.completed(site.run("R03"))
                    opened = real_config.open_real_configuration(other.config())
                    body, writer = real_count.route_real_count(opened, stage)
                    stored = real_count.store(
                        "input", fixture_or_edge_bytes=body, source_context=writer, offered_bytes=body,
                        section_root=site.section.as_posix(),
                        **real_config.container_arguments(opened.view))
                    self.assertEqual((stored.status, stored.seq), ("accepted", 3))
                    site.anchor.write_bytes(anchor_bytes(3, stored.head))
                    before, launches = site.files(), len(site.launches)
                    result = self.refused(site.run(), TrustRefusal, FOREIGN)
                    self.assertEqual((result.evidence["entry"], result.evidence["field"]), (3, "ruleset_id"))
                    self.assertEqual((site.files(), len(site.launches)), (before, launches))
                    self.refused(recover_count(
                        DOCS[n].name, site.section.as_posix(), 3, stored.head, DOCS[n].rules,
                        DOCS[n].architecture, []), TrustRefusal, FOREIGN)

    def test_accepted_layout_rules(self):
        """T7.1 and T7.2, with the internal reason of each refusal."""

        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                case, name = case_of(n), DOCS[n].folder
                inside, missing = site.work / name / "section", site.base / "new" / name / "section"
                inside.mkdir(parents=True)
                missing.parent.mkdir(parents=True)
                other = site.base / "work"
                other.mkdir()
                folder = site.base / "dir" / name
                (folder / "section").mkdir(parents=True)
                (folder / "anchor.json").mkdir()
                own = site.section.as_posix()
                for reason, change in (
                    ("overlapping roots", {"section_root": inside.as_posix(),
                                           "anchor_path": inside.parent.as_posix() + "/anchor.json"}),
                    ("not an ordinary directory", {"section_root": missing.as_posix(),
                                                   "anchor_path": missing.parent.as_posix() + "/anchor.json"}),
                    ("anchor is a directory", {"section_root": folder.as_posix() + "/section",
                                               "anchor_path": folder.as_posix() + "/anchor.json"}),
                    ("work root is not dist", {"work_root": other.as_posix()}),
                    ("path spelling", {"section_root": own + "/"}),
                    ("path spelling", {"section_root": own.replace("/", "\\")}),
                    ("path spelling", {"section_root": own + "/../section"}),
                    ("reserved root", {"reserved_roots": (own,)}),
                    ("reserved root", {"reserved_roots": (site.section.parent.as_posix(),)}),
                    ("reserved root", {"reserved_roots": (own + "/ledger",)}),
                    ("reserved root", {"reserved_roots": (site.anchor.as_posix(),)}),
                ):
                    config = site.config(**change)
                    self.assertEqual(real_config.case_layout_problem(case, *(config[key] for key in (
                        "work_root", "section_root", "anchor_path", "reserved_roots"))), reason, change)
                    # The accepted general configuration check sees a bad spelling first.
                    self.untouched(site, lambda: site.run(**change), ConfigurationRefusal,
                                   "unsafe section root" if reason == "path spelling" else "unsafe path")

    def test_each_changed_entry_field(self):
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                run = self.completed(site.run("R03"))
                snapshot = real_trust.load_trusted_snapshot(
                    site.section.as_posix(), *real_trust.read_anchor(site.anchor.as_posix()))
                case, first, second = case_of(n), snapshot["1.json"], snapshot["2.json"][3]
                rule = real_trust.case_entry_problem
                self.assertIsNone(rule(case, first[3], 1, None))
                self.assertIsNone(rule(case, second, 2, digest(first[1]), run["run_id"]))
                for row, seq, previous in ((first[3], 1, None), (second, 2, digest(first[1]))):
                    for name, value in row.items():
                        for wrong in ({name: "x"} if type(value) is str else {name: value + 1},
                                      {name: None}):
                            self.assertIsNotNone(rule(case, {**row, **wrong}, seq, previous), name)
                        self.assertEqual(
                            rule(case, {k: v for k, v in row.items() if k != name}, seq, previous),
                            "bundle" if name == "bundle" else "keys")
                for other in NUMBERS:
                    if other != n:
                        self.assertEqual(rule(case_of(other), first[3], 1, None), "ruleset_id")

    def test_anchor_leftover_and_changed_section(self):
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                first = site.run("R03")
                self.completed(first)
                body = site.anchor.read_bytes()
                section = next((site.section / "sections").rglob("CountResult/*.json"))
                kept = section.read_bytes()

                def damaged(path, new, reason):
                    old = path.read_bytes() if path.exists() else None
                    path.unlink(missing_ok=True)
                    if new is not None:
                        path.write_bytes(new)
                    self.refused(site.run(), TrustRefusal, reason)
                    path.unlink(missing_ok=True)
                    if old is not None:
                        path.write_bytes(old)
                damaged(site.anchor, None, "unexpected store")
                damaged(site.anchor, b"{}", "malformed anchor")
                damaged(site.anchor, body.replace(b'"seq":2', b'"seq":1'),
                        "stale truncated or unanchored store")
                damaged(site.anchor.parent / ".anchor-tmp-00", b"x", "untrusted leftover evidence")
                damaged(section, kept + b" ", None)
                self.refused(site.run(trusted_seq=1, trusted_head=first.evidence["head"]),
                             TrustRefusal, "conflicting independently held records")
                self.assertEqual((site.entries(), len(site.launches)), (2, 1))
                self.completed(site.run("R03"))

    def test_failure_after_the_input_store_then_a_new_run(self):
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                self.assertEqual(site.run(result=outcome(exit_code=7), output=False).evidence["seq"], 1)
                before = site.files()
                result = site.run("R03")
                self.completed(result)
                after = site.files()
                self.assertEqual(result.evidence["seq"], 3)
                self.assertTrue(all(after[k] == v for k, v in before.items() if k != "anchor.json"))

    def test_changed_installation(self):
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                for path in (site.executable, site.version / "manifest.json",
                             site.version / pins.ARTIFACT_FOLDER / "_internal/part03.bin"):
                    body = path.read_bytes()
                    path.write_bytes(body + b"x")
                    self.untouched(site, site.run, ConfigurationRefusal, "artifact not approved")
                    path.write_bytes(body)


class Unsupported(Check):
    """T8."""

    def test_foreign_commands_plans_and_modes(self):
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                for key in (("P01", "describe", "real"), ("P02", "fit-rows", "real")):
                    self.untouched(site, lambda: site.run(availability={
                        ("P01", "count", "real"): "integrated", key: "integrated"}),
                        ConfigurationRefusal, "foreign integrated command")
                for plan in ([("real", "P01.describe", "P01", "describe")],
                             [("real", "P01.count", "P01", "count"), ("two", "P01.count", "P01", "count")]):
                    body = helpers.encode_machine_request([], plan, [], pins.INVENTORY_SHA256)
                    self.untouched(site, lambda: site.run(body), InputRejection)
                self.untouched(site, lambda: site.run(b"{"), InputRejection, "malformed MachineRequest")


class StoreOwnership(Check):
    """T11. Every refusal writes nothing and requests no process."""

    def paths(self, site, section, anchor=None, **changes):
        section.mkdir(parents=True, exist_ok=True)
        anchor = anchor or section.parent / "anchor.json"
        anchor.parent.mkdir(parents=True, exist_ok=True)
        return lambda: site.run(
            "R03", section_root=section.as_posix(), anchor_path=anchor.as_posix(), **changes)

    def test_empty_and_used_foreign_stores(self):
        for n in NEW:
            for m in NUMBERS:
                if m == n:
                    continue
                with self.subTest(n=n, store=m), CaseSite(n) as site, CaseSite(m) as other:
                    act = self.paths(site, other.section, other.anchor)
                    self.untouched(other, act, ConfigurationRefusal, "unsafe path")
                    self.completed(other.run("R03"))
                    self.untouched(other, act, ConfigurationRefusal, "unsafe path")
                    self.assertEqual(site.launches, [])

    def test_anchor_must_be_the_own_one(self):
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                name = DOCS[n].folder
                for anchor in (
                    site.base / "p01-n6" / "anchor.json", site.base / "held" / "anchor.json",
                    site.base / DOCS[4 if n != 4 else 12].folder / "anchor.json",
                    site.base / "second" / name / "anchor.json",
                    site.section.parent / "anchor2.json", site.section.parent / "Anchor.json",
                ):
                    self.untouched(site, self.paths(site, site.section, anchor),
                                   ConfigurationRefusal, "unsafe path")

    def test_folder_names(self):
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                name = DOCS[n].folder
                for section in (
                    site.base / "a" / name / "sec", site.base / "b" / (name + "x") / "section",
                    site.base / "c" / name.upper() / "section", site.base / "d" / name / "Section",
                    site.base / "e" / "section", site.base / "f" / name / "x" / "section",
                    site.base / "g" / name / name / "section",
                    site.base / "h" / "P01-N6" / name / "section",
                    site.base / "i" / DOCS[4 if n != 4 else 1].folder / name / "section",
                ):
                    self.untouched(site, self.paths(site, section), ConfigurationRefusal, "unsafe path")
                self.completed(self.paths(site, site.base / "ok" / name / "section")())

    def test_nesting_in_an_n6_store(self):
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site, CaseSite(6) as six:
                inner = self.paths(site, six.section / DOCS[n].folder / "section")
                # The recorded limit T11.6: an empty n = 6 store is not recognized.
                self.untouched(six, self.paths(
                    site, six.section / DOCS[n].folder / "section",
                    reserved_roots=(six.section.as_posix(),)), ConfigurationRefusal, "unsafe path")
                self.completed(inner())
                site.launches.clear()
                self.refused(six.run("R03"), TrustRefusal, "orphan or unexpected store evidence")
            with CaseSite(n) as site, CaseSite(6) as six:
                self.completed(six.run("R03"))
                self.untouched(six, self.paths(site, six.section / "sections" / DOCS[n].folder / "section"),
                               ConfigurationRefusal, "unsafe path")

    def test_a_link_is_refused(self):
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                target = site.base / "real" / DOCS[n].folder
                (target / "section").mkdir(parents=True)
                link = site.base / "linked"
                if os.name == "nt":
                    import _winapi
                    _winapi.CreateJunction(str(site.base / "real"), str(link))
                else:
                    os.symlink(site.base / "real", link)
                try:
                    folder = link / DOCS[n].folder
                    result = site.run(section_root=(folder / "section").as_posix(),
                                      anchor_path=(folder / "anchor.json").as_posix())
                    self.refused(result, ConfigurationRefusal, "unsafe path")
                    self.assertEqual((os.listdir(target), site.launches), (["section"], []))
                finally:
                    os.rmdir(link) if os.name == "nt" else os.unlink(link)

    def test_a_copied_anchor(self):
        for m in NUMBERS:
            with CaseSite(m) as other:
                self.completed(other.run("R03"))
                body = other.anchor.read_bytes()
            for n in NEW:
                if n != m:
                    with self.subTest(n=n, anchor=m), CaseSite(n) as site:
                        site.anchor.write_bytes(body)
                        self.untouched(site, site.run, TrustRefusal, "stale truncated or unanchored store")

    def test_n6_keeps_free_names_and_refuses_the_new_folders(self):
        """ED-48A-2, approved separately."""

        with Site() as site:
            for name in ("anything", "p01-n6", "p01-n10", "xp01-n1"):
                section = site.base / name / "store"
                self.completed(self.paths(site, section)())
                self.completed(self.paths(site, section)())
            for n in NEW:
                folder = DOCS[n].folder
                for section, anchor in (
                    (site.base / folder / "section", None), (site.base / folder.upper() / "x", None),
                    (site.base / "deep" / folder / "x" / "y", None),
                    (site.base / "own", site.base / folder / "anchor.json"),
                ):
                    act = self.paths(site, section, anchor)
                    self.untouched(site, act, ConfigurationRefusal, "unsafe path")


class Recovery(Check):
    """T12."""

    def test_the_counterexample_and_its_correction(self):
        with CaseSite(6) as site:
            run = site.run("R03")
            root, seq, head = site.section.as_posix(), run.evidence["seq"], run.evidence["head"]
            before = site.tree()
            one = DOCS[1]
            self.assertEqual(recover(root, seq, head, one.view(), []), [])
            self.assertEqual(recover(root, seq, head, None, []), [])
            self.refused(recover_count("n1", root, seq, head, one.rules, one.architecture, []),
                         TrustRefusal, "unsafe-path")
            self.assertEqual(site.tree(), before)

    def test_every_pair_of_case_and_ledger(self):
        for m in NUMBERS:
            with CaseSite(m) as other:
                run = other.run("R03")
                attempt = self.completed(run)
                seq, head = run.evidence["seq"], run.evidence["head"]
                for n in NUMBERS:
                    with self.subTest(n=n, ledger=m), CaseSite(n) as site:
                        site.adopt(other)
                        doc = DOCS[n]
                        need = [{"ruleset_id": doc.pin, "bundle": "CountResult",
                                 "instance_id": attempt["run_id"]},
                                {"ruleset_id": doc.pin, "bundle": "CountRequest",
                                 "instance_id": attempt["input_instance_id"]}]
                        before = site.tree()
                        for needed, answer in (([], []), (need, [doc.result, doc.request])):
                            result = recover_count(doc.name, site.section.as_posix(), seq, head,
                                                   doc.rules, doc.architecture, needed)
                            if n == m:
                                self.assertEqual(result, answer)
                                self.assertEqual(result, recover(
                                    site.section.as_posix(), seq, head, doc.view(), needed))
                            else:
                                self.refused(result, TrustRefusal, FOREIGN)
                        if n != m:
                            # T6.5. Accepted recover, once a section is requested.
                            self.refused(recover(
                                site.section.as_posix(), seq, head, doc.view(), need), TrustRefusal)
                        self.assertEqual(site.tree(), before)

    def test_refusals(self):
        for n in NUMBERS:
            with self.subTest(n=n), CaseSite(n) as site:
                run = site.run("R03")
                attempt = self.completed(run)
                doc, other = DOCS[n], DOCS[4 if n != 4 else 6]
                good = {"ruleset_id": doc.pin, "bundle": "CountResult", "instance_id": attempt["run_id"]}

                def call(name=doc.name, seq=2, head=run.evidence["head"], rules=doc.rules,
                         architecture=doc.architecture, needed=(), section=site.section.as_posix()):
                    needed = [] if needed == () else needed
                    return recover_count(name, section, seq, head, rules, architecture, needed)
                before = site.tree()
                for name in ("n2", "n5", doc.pin, None, n, case_of(n)):
                    self.refused(call(name=name), ConfigurationRefusal, "wrong container")
                self.refused(call(rules=other.rules), ConfigurationRefusal, "ruleset-not-approved")
                self.refused(call(rules=doc.architecture, architecture=doc.rules),
                             ConfigurationRefusal, "ruleset-not-approved")
                self.refused(call(rules=doc.rules.decode()), ConfigurationRefusal, "rule document rejected")
                for needed in ((good,), None, [None], [[good]], [{**good, "x": "y"}],
                               [{"bundle": "CountResult"}], [{**good, "instance_id": 1}]):
                    self.refused(call(needed=needed), ConfigurationRefusal, MALFORMED)
                for change in ({"ruleset_id": other.pin}, {"bundle": "DescribeResult"}):
                    self.refused(call(needed=[good, {**good, **change}]),
                                 ConfigurationRefusal, "wrong container")
                self.refused(call(head=""), TrustRefusal, "trusted head absent")
                self.refused(call(head=None), TrustRefusal, "trusted head absent")
                stale = "stale truncated or unanchored store"
                self.refused(call(seq=1), TrustRefusal, stale)
                self.refused(call(head="0" * 64), TrustRefusal, stale)
                self.refused(call(needed=[{**good, "instance_id": "0" * 32}]), TrustRefusal)
                self.refused(call(section="relative"), TrustRefusal, "unsafe-path")
                self.assertEqual(site.tree(), before)
                for entry in sorted((site.section / "ledger").glob("*.json")):
                    body = entry.read_bytes()
                    entry.write_bytes(body.replace(doc.pin.encode(), other.pin.encode()))
                    self.assertNotEqual(entry.read_bytes(), body)
                    self.refused(call(), TrustRefusal)
                    entry.write_bytes(body)
                self.assertEqual(call(), [])
                (site.section / "ledger" / ".x").write_bytes(b"x")
                self.refused(call(), TrustRefusal, "untrusted leftover evidence")


GENERAL = {
    real_config: ("count_container_view", "store_owner_problem", "case_layout_problem"),
    real_trust: ("case_refusal", "admit_case_ledger", "ledger_problem", "case_entry_problem",
                 "store_transaction", "candidate_problem"),
    real_count: ("_provenance_exact",),
}


class CaseRecords(Check):
    """T13.1 to T13.7 and T13.11."""

    def test_the_case_is_required(self):
        for module, names in GENERAL.items():
            for name in names:
                function = getattr(module, name)
                first = next(iter(inspect.signature(function).parameters.values()))
                self.assertEqual((first.name, first.default), ("case", inspect.Parameter.empty), name)
                with self.assertRaises(TypeError):
                    function()
        first = next(iter(inspect.signature(real_count._expected).parameters.values()))
        self.assertEqual((first.name, first.default), ("binding", inspect.Parameter.empty))
        with self.assertRaises(AttributeError):
            real_count._expected(case_of(4), "CountRequest", None)
        self.assertIs(real_count.admit_real_ledger, real_trust.admit_case_ledger)
        self.assertIsNone(real_trust.RunState("a", "b").binding)
        with self.assertRaises(AttributeError):
            real_trust.RunState("a", "b").binding = 1

    def wrong_records(self):
        records = [None, "n1", {}, tuple(case_of(1)), case_of(1)._replace(n=True)]
        for n in NUMBERS:
            case = case_of(n)
            for name in case._fields:
                value = getattr(case, name)
                records.append(case._replace(**{name: value + 1 if type(value) is int else value + "x"}))
                other = getattr(case_of(4 if n != 4 else 12), name)
                if other != value:
                    records.append(case._replace(**{name: other}))
        return records

    def test_only_exact_records_are_approved(self):
        for n in NUMBERS:
            case = case_of(n)
            self.assertTrue(pins.is_approved(case))
            self.assertTrue(pins.is_approved(pins.CountCase(*case)))
            with self.assertRaises(AttributeError):
                case.n = 5
        records = self.wrong_records()
        self.assertGreater(len(records), 100)
        view = DOCS[1]
        for record in records:
            self.assertFalse(pins.is_approved(record), record)
            self.refused(real_config.count_container_view(record, view.rules, view.architecture),
                         ConfigurationRefusal, "wrong container")
            self.assertEqual(real_config.store_owner_problem(record, "x", None), "store owner")
            self.assertEqual(real_config.case_layout_problem(record, 1, 2, 3, 4), "store owner")
            for result in (
                real_trust.case_refusal(record), real_trust.ledger_problem(record, {}),
                real_trust.admit_case_ledger(record, None, None, None),
                real_trust.candidate_problem(record, None, None, None, None, None),
                real_trust.store_transaction(
                    record, self.fail, None, None, None, None, None, None, {}, "input"),
            ):
                self.refused(result, TrustRefusal, UNAPPROVED)
            self.assertEqual(real_trust.case_entry_problem(record, {}, 1, None), "ruleset_id")
            self.assertIs(real_count._provenance_exact(record, None), False)
            opened = mock.Mock(case=record)
            self.refused(real_count.route_real_count(opened, None), TrustRefusal, UNAPPROVED)
            self.assertEqual(real_count.sealed_problem(None, opened, None), "input_sha256")
            self.refused(real_count.bind_real_stage_plan((None, [], "R02"), opened, "bound"),
                         ConfigurationRefusal, "wrong container")
        self.assertIsNone(real_trust.ledger_problem(case_of(1), {}))

    def test_an_unapproved_case_never_passes_the_output_check(self):
        with CaseSite(4) as site:
            opened = real_config.open_real_configuration(site.config())
            body = site.doc.result
            self.assertIsNone(real_count.output_problem(body, digest(body), opened))
            opened.case = fabricated(opened.case)
            self.assertEqual(real_count.output_problem(body, digest(body), opened),
                             "output provenance mismatch")

    def test_the_bound_path_uses_no_legacy_entry_point(self):
        names = ((real_config, "p01_n6_container_view"), (real_config, "layout_problem"),
                 (real_trust, "admit_real_ledger"), (real_trust, "entry_problem"))
        for n in NUMBERS:
            with self.subTest(n=n), CaseSite(n) as site:
                patches = [mock.patch.object(module, name, side_effect=AssertionError)
                           for module, name in names]
                for patch in patches:
                    patch.start()
                try:
                    self.completed(site.run())
                    self.completed(site.run("R03"))
                finally:
                    for patch in patches:
                        patch.stop()

    def test_n6_constants_are_used_only_in_the_record(self):
        """T14.9."""

        constants = {"N", "RULESET_ID", "RULES_SHA256", "ARCHITECTURE_SHA256", "PARTITIONS",
                     "EQUAL_PARTITIONS", "REQUEST_SHA256", "REQUEST_SIZE", "RESULT_SHA256",
                     "RESULT_SIZE", "SECTION_ROOT_LIMIT"}
        for path in FOLDER.glob("*.py"):
            text = path.read_text(encoding="utf-8")
            for node in ast.walk(ast.parse(text)):
                if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) \
                        and node.value.id == "pins":
                    self.assertNotIn(node.attr, constants, path.name)
            if path.name != "real_pins.py":
                self.assertNotIn("p01_n6_rule_bytes", text)
        table = (EXTENSION / "SUBSTITUTIONS.md").read_text(encoding="utf-8")
        self.assertEqual(len(re.findall(r"^\| `real_[^|]+\| `[^|]+\| \d+ \|", table, re.M)), 39)


class EveryPoint:
    """One change at every point of a run, for one case."""

    n = None

    def expect(self, act, before, after, field):
        for point, (launches, entries) in POINTS.items():
            with self.subTest(n=self.n, point=point, after=after), CaseSite(self.n) as site:
                encoded = []
                real_encode = real_count.encode_report

                def encode(*args):
                    encoded.append(1)
                    return real_encode(*args)
                with mock.patch.object(real_count, "encode_report", encode), at(point, act):
                    result = site.run("R03")
                # The refusal comes at the next check, not at a later one.
                self.assertEqual(len(encoded), 1 if point == "during report encoding" else 0)
                if point == "before plan binding":
                    self.refused(result, ConfigurationRefusal, before)
                    self.assertEqual(site.files(), {})
                    self.assertEqual(site.launches, [])
                    continue
                self.refused(result, TrustRefusal, after)
                self.assertEqual(result.evidence.get("field"), field)
                self.assertEqual((len(site.launches), site.entries()), (launches, entries))
                bound = result.evidence["bound_run"]
                attempt = bound["attempt"]
                self.assertEqual(bound["pair"][0], entries)
                self.assertEqual(bound["final"]["held_state"], "intact")
                self.assertEqual(attempt["input_store_called"], entries > 0)
                self.assertEqual(attempt["prepare"], None if point in (
                    "before routing", "before input STORE", "before prepare") else "sealed")
                self.assertEqual(attempt["run_id"] is None, attempt["prepare"] is None
                                 or point == "after prepare")
                self.assertEqual(attempt["execute_attempted"], launches == 1)
                self.assertEqual(attempt["launch_observed"], "yes" if launches else "no")
                self.assertEqual(attempt["output_store_called"], entries == 2)
                self.assertEqual(attempt["output_instance_id"] is not None, entries == 2)
                self.assertNotIn("count_request_sha256", result.evidence)
                if entries:
                    self.assertEqual(real_trust.read_anchor(site.anchor.as_posix()), bound["pair"])
                if entries == 2:
                    self.assertEqual(bound["replaced_result"]["schedule"], "completed")


class CaseChanges(EveryPoint):
    """T13.8 to T13.10. BC-48A-1 for one case, at every point of a run."""

    def test_another_approved_case(self):
        for m in NUMBERS:
            if m != self.n:
                self.expect(lambda opened: setattr(opened, "case", case_of(m)), PIN, PIN, "case")

    def test_a_fabricated_case(self):
        self.expect(lambda opened: setattr(opened, "case", fabricated(opened.case)),
                    "wrong container", UNAPPROVED, "case")

    def test_another_view(self):
        view = DOCS[4 if self.n != 4 else 12].view()
        self.expect(lambda opened: setattr(opened, "view", view), "wrong container", UNAPPROVED, "view")

    def test_changed_request_bytes(self):
        body = DOCS[4 if self.n != 4 else 12].request
        self.expect(lambda opened: setattr(opened, "request_bytes", body), PIN, PIN, None)

    def test_an_equal_copy_is_the_same_case(self):
        for point in POINTS:
            with self.subTest(point=point), CaseSite(self.n) as site:
                with at(point, lambda opened: setattr(opened, "case", pins.CountCase(*opened.case))):
                    result = site.run()
                self.completed(result)
                self.assertEqual(result.evidence["count_request_sha256"], digest(site.doc.request))


class CaseChangesN1(CaseChanges, Check):
    n = 1


class CaseChangesN4(CaseChanges, Check):
    n = 4


class CaseChangesN6(CaseChanges, Check):
    n = 6


class CaseChangesN12(CaseChanges, Check):
    n = 12


class RefusalsAndEvidence(Check):
    """T13.12 and T14."""

    def test_an_earlier_failure_stays_first(self):
        for n in NEW:
            foreign = case_of(6)
            with self.subTest(n=n, first="prepare"), CaseSite(n) as site:
                with mock.patch.object(Runner, "prepare", side_effect=OSError("disk")), \
                        at("during the final check", lambda opened: setattr(opened, "case", foreign)):
                    result = self.refused(site.run(), TrustRefusal, "prepare fault")
                self.assertEqual({k: v for k, v in result.evidence.items() if k != "bound_run"},
                                 {"error": "OSError", "message": "disk"})
            for part, reason in (("anchor", "malformed anchor"), ("artifact", "changed trusted artifact")):
                with self.subTest(n=n, first=part), CaseSite(n) as site:
                    def act(opened):
                        opened.case = foreign
                        (site.anchor if part == "anchor" else site.executable).write_bytes(b"{}")
                    with at("after output STORE", act):
                        # The STORE transaction itself sees a broken anchor.
                        result = self.refused(site.run(), TrustRefusal, reason)
                    self.assertIn("bound_run", result.evidence)

    def test_routing_distinctions(self):
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                opened = real_config.open_real_configuration(site.config())
                stage = {"stage_id": "P01.count", "fixture_id": "real"}
                self.assertEqual(real_count.route_real_count(opened, stage)[0], site.doc.request)
                real_sort = real_count.sort

                def other_bytes(*args, **kwargs):
                    sorted_outcome = real_sort(*args, **kwargs)
                    return type("SortOutcome", (), {
                        "accepted": True, "document_bytes": sorted_outcome.document_bytes + b" "})()
                with mock.patch.object(real_count, "sort", other_bytes):
                    self.assertIsNone(real_count.route_real_count(opened, stage))
                admitted = real_count.admit_real_request(REQUESTS["R02"], opened)
                opened.request_bytes += b" "
                self.assertEqual(self.refused(
                    real_count.route_real_count(opened, stage), TrustRefusal, PIN).evidence, {})
                self.refused(real_count.bind_real_stage_plan(admitted, opened, "bound"),
                             ConfigurationRefusal, PIN)

    def test_registry_refusals_and_common_pins(self):
        fault = ConfigurationRefusal("trusted registry fault")
        real_registry = real_config.generated_registry
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                for name in ("CountRequest", "CountResult"):
                    with mock.patch.object(real_config, "generated_registry", lambda rules, bundle: (
                            fault if bundle == name else real_registry(rules, bundle))):
                        self.assertIs(self.untouched(site, site.run, ConfigurationRefusal), fault)
                with mock.patch.object(pins, "RESULT_BUNDLE", "CountRequest"):
                    self.untouched(site, site.run, ConfigurationRefusal, "wrong container")
                with mock.patch.object(real_config, "check", return_value=mock.Mock(passed=False)):
                    self.untouched(site, site.run, ConfigurationRefusal, "rule check failed")

    def test_claims_are_not_verified_identities(self):
        for n in NEW:
            for side, entries in (("input", 0), ("output", 1)):
                with self.subTest(n=n, side=side), CaseSite(n) as site:
                    def claim(call, _kwargs):
                        stored = call()
                        return type(stored)("accepted", seq=stored.seq + 1, sha256=stored.sha256,
                                            size=stored.size, head=stored.head)
                    with store_seam(side, claim):
                        result = self.refused(site.run(), TrustRefusal, "unexpected sequence")
                    bound = result.evidence["bound_run"]
                    self.assertEqual(bound["pair"][0], entries)
                    self.assertEqual(bound["attempt"][side + "_store_claim"]["seq"], entries + 2)
                    self.assertIsNone(bound["attempt"][side + "_instance_id"])
                    self.assertEqual(len(site.launches), entries)

    def test_raised_calls(self):
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                with mock.patch.object(Runner, "execute", side_effect=OSError("gone")):
                    result = self.refused(site.run(), TrustRefusal, "execute fault")
                attempt = result.evidence["bound_run"]["attempt"]
                self.assertEqual((result.evidence["error"], result.evidence["message"]), ("OSError", "gone"))
                self.assertEqual((attempt["execute_attempted"], attempt["launch_observed"]),
                                 (True, "not-proven"))
                self.assertEqual(attempt["run_id"], attempt["allocated_run_id"])

    def test_no_pair_and_refused_report(self):
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                site.anchor.write_bytes(b"{}")
                with mock.patch.object(real_trust, "load_trusted_snapshot", side_effect=AssertionError):
                    result = self.refused(site.run(), TrustRefusal, "malformed anchor")
                bound = result.evidence["bound_run"]
                self.assertIsNone(bound["pair"])
                self.assertEqual(bound["final"]["held_state"], "not-established")
                site.anchor.unlink()
                with mock.patch.object(real_count, "encode_report", return_value=None):
                    self.refused(site.run(), ConfigurationRefusal, "report admission failed")
                self.assertEqual(real_trust.read_anchor(site.anchor.as_posix())[0], 2)

    def test_one_process_request_with_the_pinned_bytes(self):
        for n in NEW:
            with self.subTest(n=n), CaseSite(n) as site:
                seen = []

                def process(executable, argv, work, timeout):
                    seen.append((argv[1], argv[2], argv[4], Path(argv[3]).read_bytes(), timeout))
                    Path(argv[-1]).write_bytes(site.doc.result)
                    return OK
                with mock.patch.object(runner_core, "run_process", process):
                    self.completed(run_machine(REQUESTS["R03"], site.config()))
                self.assertEqual(seen, [("count", "--input", "--output", site.doc.request, 8000)])


if __name__ == "__main__":
    unittest.main()
