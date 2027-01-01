"""Assignment 67. Native P01.equal-partitions, P01.refine, and P01.join-meet.

Test groups O1 to O8 of p01_operations_design/TEST_PLAN.md. No test launches the
approved executable, and none is a proof.
"""

import itertools
import json
import shutil
import unittest
from unittest import mock

from machine_runner import core as runner_core

from project10_integration import (
    ConfigurationRefusal, InputRejection, MachineRun, TrustRefusal, real_count,
    real_pins as pins, real_trust, run_machine,
)
from project10_integration.real_describe import table_request_problem, table_result_problem
from project10_integration.real_recover import recover_count, recover_describe, recover_operation
from project10_integration.tests import describe_helpers
from project10_integration.tests.count_helpers import POINTS, at, opened_paths
from project10_integration.tests.describe_helpers import (
    UNEXPECTED_STARTS, call_like, guarded_process,
)
from project10_integration.tests.operation_helpers import (
    ALL, BUNDLE, COMMAND, CONTAINERS, FOLDER, LIMIT, NUMBER, PLANS, REPORTS, REQUEST, RESULT,
    TABLES, TAG, CaseSite, case_of, changed, command_of, containers, digest, scopes_of,
)
from project10_integration.tests.real_helpers import OK, STANDIN, error_document, outcome

CONTAINER = "wrong container"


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
        before, launches = site.tree(), len(site.launches)
        self.refused(act(), kind, reason)
        self.assertEqual((site.tree(), len(site.launches)), (before, launches))


def lengths(n, cuts):
    ends = [0, *cuts, n]
    return tuple(b - a for a, b in zip(ends, ends[1:]))


def blocks(n, cuts):
    return [set(range(a, b)) for a, b in zip([0, *cuts], [*cuts, n])]


def partitions(n):
    return [c for k in range(n) for c in itertools.combinations(range(1, n), k)]


def refines(n, one, two):
    return all(any(small <= large for large in blocks(n, two)) for small in blocks(n, one))


def payload(body):
    return json.loads(body)["payload"]


class Mathematics(Check):
    """O1. The pinned answers, worked out again from the definitions by enumeration."""

    def test_equal_partitions_of_six(self):
        found = payload(RESULT["equal_n6"])
        equal = [c for c in partitions(6) if len(set(lengths(6, c))) == 1]
        equal.sort(key=lambda c: lengths(6, c)[0])
        self.assertEqual([tuple(row["cuts"]) for row in found["chains"]], equal)
        self.assertEqual([row["block_length"] for row in found["properties"]], [1, 2, 3, 6])
        self.assertEqual([tuple(row["composition"]) for row in found["properties"]],
                         [lengths(6, c) for c in equal])
        rows = [(set(range(r["start"], r["start"] + r["length"]))) for r in found["blocks"]]
        self.assertEqual(rows, [block for c in equal for block in blocks(6, c)])
        self.assertEqual(found["absences"], [])

    def test_no_equal_partition_of_four_into_threes(self):
        self.assertFalse([c for c in partitions(4) if set(lengths(4, c)) == {3}])
        found = payload(RESULT["equal_n4_d3"])
        self.assertEqual([found[name] for name in ("blocks", "chains", "properties")], [[], [], []])
        [row] = found["absences"]
        self.assertEqual((row["n"], row["d"], row["status"]), (4, 3, "no-equal-partition"))

    def test_refinement(self):
        chains = {row["chain_id"]: row["cuts"] for row in payload(REQUEST["refine_n4"])["chains"]}
        [row] = payload(RESULT["refine_n4"])["refinements"]
        fine, coarse = chains["a.fine"], chains["b.coarse"]
        self.assertEqual((row["a_refines_b"], row["b_refines_a"]),
                         (refines(4, fine, coarse), refines(4, coarse, fine)))
        self.assertEqual((row["a_refines_b"], row["b_refines_a"]), (True, False))

    def test_join_and_meet(self):
        """Uniqueness and extremality among all 2048 partitions of 12."""

        found = {row["chain_id"]: tuple(row["cuts"])
                 for row in payload(RESULT["joinmeet_n12"])["chains"]}
        one, two = found["k3"], found["k4"]
        fine = [c for c in partitions(12) if refines(12, c, one) and refines(12, c, two)]
        coarse = [c for c in partitions(12) if refines(12, one, c) and refines(12, two, c)]
        self.assertTrue(all(refines(12, c, found["join.p12"]) for c in fine))
        self.assertTrue(all(refines(12, found["meet.p12"], c) for c in coarse))
        self.assertIn(found["join.p12"], fine)
        self.assertIn(found["meet.p12"], coarse)


class Records(Check):
    """O2."""

    def test_data_come_from_the_accepted_documents(self):
        for name in TABLES:
            with self.subTest(case=name):
                request = (CONTAINERS / (name + ".request.sorted.json")).read_bytes().strip()
                self.assertEqual(REQUEST[name], request)
                document = json.loads(RESULT[name])
                self.assertEqual(document.pop("provenance"), {
                    "inputs": [{"name": "input.json", "sha256": digest(request)}],
                    "producer": {"artifact_version": "1.0.0", "component": "P01",
                                 "interface_version": "1.0.0"}})
                self.assertEqual(document, json.loads(
                    (CONTAINERS / (name + ".result.sorted.json")).read_bytes()))

    def test_constants_equal_the_data(self):
        def plain(tables):
            return {name: [{k: list(v) if type(v) is tuple else v for k, v in row} for row in value]
                    if type(value) is tuple else value for name, value in tables}

        def bare(body):
            found = payload(body)
            del found["type"]
            return {name: [{k: v for k, v in row.items() if k != "type"} for row in value]
                    if type(value) is list else value for name, value in found.items()}
        for name in TABLES:
            with self.subTest(case=name):
                case = case_of(name)
                rules, architecture = containers(name)
                self.assertEqual(
                    (case.command, case.ruleset_id, case.rules_sha256, case.architecture_sha256,
                     case.request_sha256, case.request_size, case.result_sha256, case.result_size,
                     case.folder, case.section_root_limit),
                    (COMMAND[name], "p01.n%d" % NUMBER[name], digest(rules), digest(architecture),
                     digest(REQUEST[name]), len(REQUEST[name]), digest(RESULT[name]),
                     len(RESULT[name]), FOLDER[name], LIMIT[name]))
                self.assertEqual(plain(case.request), bare(REQUEST[name]))
                self.assertEqual(plain(case.result), bare(RESULT[name]))
        self.assertEqual(len(pins.case_folders()), 10)
        self.assertEqual(set(pins.commands_by_decision().values()),
                         {"count", "describe", "equal-partitions", "refine", "join-meet"})
        for name, tag in TAG.items():
            op = pins.operation_of(next(case_of(n) for n in TABLES if COMMAND[n] == name))
            self.assertEqual(op.plan_scopes, {digest(PLANS[tag + x]): tag + x for x in ("02", "03")})

    def test_only_exact_records_are_approved(self):
        for name in TABLES:
            case = case_of(name)
            self.assertTrue(pins.is_approved(pins.TableCase(*case)))
            for field in case._fields:
                wrong = case._replace(**{field: None})
                self.assertFalse(pins.is_approved(wrong), field)
                self.assertFalse(pins.same_case(wrong, case))
            self.assertIsNone(pins.operation_of(case._replace(command="other")))
            self.assertIsNone(pins.operation_of(case._replace(command=[])))
        for name in (None, 1, "", "n4", "n4_cut2", "equal_n4", b"equal_n6"):
            self.assertIsNone(pins.approved_table_case(name))


class SuccessfulRuns(Check):
    """O3."""

    def test_both_plans_in_one_store(self):
        for name in TABLES:
            command = COMMAND[name]
            stage, key = "P01." + command, command.replace("-", "_") + "_request_sha256"
            with self.subTest(case=name), CaseSite(name) as site:
                held, before = {}, {}
                for number, scope in enumerate(scopes_of(name), 1):
                    result = site.run(scope, **held)
                    attempt = self.completed(result)
                    evidence = result.evidence
                    self.assertEqual(result.report_bytes, REPORTS[scope].replace(
                        STANDIN, attempt["run_id"].encode()))
                    self.assertEqual((site.argv[-1][0][0], *site.argv[-1][1:]),
                                     (command, REQUEST[name], 8000))
                    stages = payload(result.report_bytes)["stages"]
                    self.assertEqual([s["stage_id"] for s in stages if s["schedule"] == "completed"],
                                     [stage])
                    self.assertEqual(len(stages), (11, 1)[number - 1])
                    self.assertEqual(
                        (evidence["plan_scope"], evidence["status"], evidence["seq"],
                         evidence["launches"], evidence[key], evidence["request_sha256"]),
                        (scope, ("incomplete", "complete")[number - 1], 2 * number, 1,
                         digest(REQUEST[name]), digest(PLANS[scope])))
                    self.assertEqual([k for k in evidence if k.endswith("_request_sha256")], [key])
                    after = site.files()
                    self.assertEqual(site.entries(), 2 * number)
                    self.assertTrue(all(after[k] == v for k, v in before.items() if k != "anchor.json"))
                    self.check_entries(name, after, attempt, 2 * number)
                    before = after
                    held = {"trusted_seq": evidence["seq"], "trusted_head": evidence["head"]}

    def check_entries(self, name, files, attempt, last):
        command, pin = COMMAND[name], "p01.n%d" % NUMBER[name]
        for seq, kind, body, instance, extra in (
            (last - 1, "Request", REQUEST[name], attempt["input_instance_id"], {
                "writer_kind": "fixture", "stage": "P01." + command,
                "fixture_sha256": digest(REQUEST[name])}),
            (last, "Result", RESULT[name], attempt["run_id"], {
                "writer_kind": "invocation", "run_id": attempt["run_id"]}),
        ):
            bundle = BUNDLE[command] + kind
            path = "sections/%s/%s/%s.json" % (pin, bundle, instance)
            wanted = {
                "type": "SectionRecord", "command": command, "component": "P01", "ruleset_id": pin,
                "ruleset_sha256": digest(containers(name)[0]), "bundle": bundle, "path": path,
                "instance_id": instance, "seq": seq, "sha256": digest(body), "size": len(body), **extra}
            if seq > 1:
                wanted["previous_entry_sha256"] = digest(files["ledger/%d.json" % (seq - 1)])
            self.assertEqual(payload(files["ledger/%d.json" % seq]), wanted)
            self.assertEqual(files[path], body)

    def test_every_operation_in_one_process(self):
        for name in ("joinmeet_n12", "n12", "equal_n4_d3", "n4", "refine_n4", "comp_31", "equal_n6",
                     "n6", "joinmeet_n12"):
            with self.subTest(case=name), CaseSite(name) as site:
                self.assertEqual(self.completed(site.run())["stage_id"], "P01." + command_of(name))
                self.assertEqual(site.argv[0][0][0], command_of(name))


class Selection(Check):
    """O4. One run has one operation, one case, and a closed set of keys."""

    def test_availability(self):
        for name in TABLES:
            own = ("P01", COMMAND[name], "real")
            with CaseSite(name) as site:
                for table, reason in (
                    ({own: "integrated", ("P01", "count", "real"): "integrated"},
                     "foreign integrated command"),
                    ({own: "integrated", ("P01", "describe", "real"): "integrated"},
                     "foreign integrated command"),
                    ({own[:2]: "integrated"}, "legacy availability cannot bind"),
                    ({("P02", COMMAND[name], "real"): "integrated"}, "foreign integrated command"),
                    ({("P01", "count", "real"): "integrated"}, "operation selection mismatch"),
                    ({("P01", "describe", "real"): "integrated"}, "operation selection mismatch"),
                ):
                    with self.subTest(case=name, table=table):
                        self.untouched(site, lambda: site.run(availability=table),
                                       ConfigurationRefusal, reason)

    def test_without_integration_nothing_runs(self):
        for name in TABLES:
            with self.subTest(case=name), CaseSite(name) as site:
                config = {k: v for k, v in site.config().items() if not k.startswith(
                    ("operation", "p01", "work", "reserved"))}
                config.update(availability={}, coordinator_rules_sha256=pins.COORDINATOR_RULES_SHA256,
                              coordinator_architecture_sha256=pins.COORDINATOR_ARCHITECTURE_SHA256,
                              inventory_sha256=pins.INVENTORY_SHA256, calls={}, runner=None)
                result = run_machine(PLANS[scopes_of(name)[1]], config)
                self.assertIs(type(result), MachineRun, repr(result))
                [stage] = payload(result.report_bytes)["stages"]
                self.assertEqual((stage["schedule"], stage["reason"]), ("not-run", "not-integrated"))

    def test_keys_and_types(self):
        for name in TABLES:
            with CaseSite(name) as site:
                good = site.config()
                key = "p01_n%d_rule_bytes" % NUMBER[name]
                other = next(n for n in TABLES if NUMBER[n] != NUMBER[name])
                extra = {"p01_n%d_rule_bytes" % NUMBER[other]: containers(other)[0]}
                incomplete, unexpected, malformed = (
                    word + " trusted configuration" + tail for word, tail in (
                        ("incomplete", ""), ("unexpected", " field"), ("malformed", "")))
                bad = [({k: v for k, v in good.items() if k != gone}, incomplete)
                       for gone in good if gone not in ("mode", "availability")]
                bad += [({**good, **more}, unexpected) for more in (
                    extra, {"note": 1}, {"count_request_bytes": b"x"})]
                bad += [({**good, "trusted_seq": 0}, incomplete)]
                bad += [({**good, key_: value}, malformed) for key_, value in (
                    ("operation_case", None), ("operation_case", 1),
                    ("operation_request_bytes", bytearray(REQUEST[name])), (key, "x"),
                    ("timeout_ms", True), ("reserved_roots", []), ("reserved_roots", (1,)))]
                bad += [({**good, "operation_case": value}, "unknown operation case")
                        for value in ("", "n4", "n4_cut2", name.upper())]
                bad += [({**good, "describe_case": "n4_cut2"}, unexpected)]
                for config, reason in bad:
                    with self.subTest(case=name, reason=reason, keys=len(config)):
                        self.untouched(site, lambda: run_machine(PLANS[scopes_of(name)[1]], config),
                                       ConfigurationRefusal, reason)

    def test_requests_and_containers(self):
        for name in TABLES:
            with CaseSite(name) as site:
                for other in TABLES:
                    if other != name:
                        self.untouched(site, lambda: site.run(operation_request_bytes=REQUEST[other]),
                                       ConfigurationRefusal, COMMAND[name] + " request pin mismatch")
                self.untouched(site, lambda: site.run(
                    operation_request_bytes=REQUEST[name].replace(b'"n":', b'"n": ', 1)),
                    ConfigurationRefusal, COMMAND[name] + " request pin mismatch")
                self.untouched(site, lambda: site.run(
                    **{"p01_n%d_rule_bytes" % NUMBER[name]: containers(name)[1]}),
                    ConfigurationRefusal, "ruleset-not-approved")
                for scope, plan in {**PLANS, **describe_helpers.PLANS}.items():
                    if scope not in scopes_of(name):
                        with self.subTest(case=name, scope=scope):
                            self.untouched(site, lambda: site.run(plan), InputRejection,
                                           "bound request identity not approved")


class Comparison(Check):
    """O5. Every single value of every expected table is compared."""

    def variants(self, name):
        """(table, act) for each changed, lost, added, or exchanged part."""

        for table, rows in payload(RESULT[name]).items():
            if table == "type":
                continue
            for number, row in enumerate(rows):
                for column, value in row.items():
                    if column == "type":
                        continue
                    if type(value) is bool:
                        wrong = not value
                    elif type(value) is int:
                        wrong = value + 1
                    elif type(value) is list:
                        wrong = value + [1]
                    else:
                        wrong = value + "x"
                    yield table, lambda p, t=table, i=number, c=column, v=wrong: p[t][i].update({c: v})
                yield table, lambda p, t=table, i=number: p[t].pop(i)
            if len(rows) > 1:
                yield table, lambda p, t=table: p[t].reverse()

    def as_payload(self, body):
        def frozen(value):
            if type(value) is list:
                return tuple(map(frozen, value))
            if type(value) is dict:
                return {k: frozen(v) for k, v in value.items() if k != "type"}
            return value
        return frozen(payload(body))

    def test_every_single_difference(self):
        total = 0
        for name in TABLES:
            case = case_of(name)
            self.assertIsNone(table_result_problem(case, self.as_payload(RESULT[name])))
            for table, act in self.variants(name):
                total += 1
                self.assertEqual(
                    table_result_problem(case, self.as_payload(changed(name, act))),
                    "%s %s mismatch" % (COMMAND[name], table))
            for table, _rows in case.result:
                lost = self.as_payload(RESULT[name])
                del lost[table]
                self.assertEqual(table_result_problem(case, lost),
                                 "%s %s mismatch" % (COMMAND[name], table))
            for bad in (None, (), "x"):
                self.assertIsNotNone(table_result_problem(case, bad))
        # By hand: equal_n6 17 + 61 + 25, equal_n4_d3 5, refine_n4 4, joinmeet_n12 17 + 4.
        self.assertEqual(total, 133)

    def test_requests(self):
        for name in TABLES:
            case, good = case_of(name), self.as_payload(REQUEST[name])
            self.assertFalse(table_request_problem(case, good))
            for bad in (None, {}, {**good, "sources": ()}, {**good, "x": 1},
                        *({k: v for k, v in good.items() if k != gone} for gone in good),
                        *({**good, k: 5} for k in good), *({**good, k: ()} for k in good),
                        *({**good, k: float(v)} for k, v in good.items() if type(v) is int)):
                self.assertTrue(table_request_problem(case, bad), bad)

    def test_wrong_outputs_in_a_run(self):
        for name in TABLES:
            seen = {}
            for table, act in self.variants(name):
                seen.setdefault(table, act)
            for table, act in seen.items():
                with self.subTest(case=name, table=table), CaseSite(name) as site:
                    result = site.run(output=changed(name, act))
                    self.completed(result)
                    [stage] = payload(result.report_bytes)["stages"]
                    self.assertEqual((stage["schedule"], stage["publication"]), ("failed", "refused"))
                    self.assertEqual(stage["reason"], "%s %s mismatch" % (COMMAND[name], table))
                    self.assertEqual((site.entries(), result.evidence["seq"]), (1, 1))

    def test_the_witness_comes_last(self):
        for name in TABLES:
            with self.subTest(case=name), CaseSite(name) as site:
                result = site.run(output=changed(name, lambda p: p.update(sources=[])))
                [stage] = payload(result.report_bytes)["stages"]
                self.assertEqual(stage["reason"], "output witness mismatch")


class Failures(Check):
    """O6. A failed process is a reliability failure, never an absence."""

    def test_every_status(self):
        for turn, name in enumerate(TABLES):
            for number, (status, code, body) in enumerate((
                ("timeout", outcome(timed_out=True, exit_code=None), False),
                ("start-failed", outcome(start_failed=True, exit_code=None), False),
                ("abnormal-termination", outcome(exit_code=7), False),
                ("internal-error", outcome(exit_code=1), False),
                ("missing-output", OK, False), ("invalid-output", OK, RESULT[name][:-1]),
                ("input-error", outcome(exit_code=2), error_document()),
            )):
                scope = scopes_of(name)[(turn + number) % 2]
                with self.subTest(case=name, status=status), CaseSite(name) as site:
                    result = site.run(scope, code, body)
                    self.completed(result)
                    [stage] = [s for s in payload(result.report_bytes)["stages"]
                               if s["stage_id"] == "P01." + COMMAND[name]]
                    self.assertEqual((stage["schedule"], stage["execution"], stage["reason"]),
                                     ("failed", status, "publication not attempted"))
                    self.assertEqual((result.evidence["status"], site.entries()), ("incomplete", 1))

    def test_a_changed_program(self):
        for name in TABLES:
            with self.subTest(case=name), CaseSite(name) as site:
                site.executable.write_bytes(b"other")
                self.untouched(site, site.run, ConfigurationRefusal, "artifact not approved")


class ChangedCase:
    """O7. The case, request, or view exchanged at each of the eleven points."""

    name = None

    def setter(self, field, value):
        return lambda opened: setattr(opened, field, value(opened))

    def test_every_point(self):
        name = self.name
        other = TABLES[(TABLES.index(name) + 1) % 4]
        pin, word = COMMAND[name] + " request pin mismatch", COMMAND[name] + " case not approved"
        acts = (
            (self.setter("case", lambda _o: case_of(other)), pin, pin, "case"),
            (self.setter("case", lambda _o: case_of("n4")), pin, pin, "case"),
            (self.setter("case", lambda o: o.case._replace(result_size=1)), CONTAINER, word, "case"),
            (self.setter("case", lambda o: o.case._replace(command="count")), CONTAINER, word, "case"),
            (self.setter("case", lambda _o: None), CONTAINER, word, "case"),
            (self.setter("request_bytes", lambda _o: REQUEST[other]), pin, pin, None),
            (self.setter("request_bytes", lambda o: bytearray(o.request_bytes)), pin, pin, None),
            (lambda o: setattr(o.view, "rule_bytes", b"{}"), CONTAINER, word, "view"),
        )
        for number, (act, before, after, field) in enumerate(acts):
            for step, (point, (launches, entries)) in enumerate(POINTS.items()):
                with self.subTest(change=number, point=point), CaseSite(name) as site:
                    with at(point, act):
                        result = site.run(scopes_of(name)[(number + step) % 2])
                    self.assertEqual([a[0][0] for a in site.argv], [COMMAND[name]] * launches)
                    if point == "before plan binding":
                        self.refused(result, ConfigurationRefusal, before)
                        self.assertEqual((site.files(), site.runs()), ({}, []))
                        continue
                    self.refused(result, TrustRefusal, after)
                    self.assertEqual((result.evidence.get("field"), site.entries()), (field, entries))
                    self.assertEqual(result.evidence["bound_run"]["pair"][0], entries)

    def test_equal_copies(self):
        for step, point in enumerate(POINTS):
            def equal(opened):
                opened.case = pins.TableCase(*opened.case)
                opened.call = call_like(opened.call)
            with self.subTest(point=point), CaseSite(self.name) as site, at(point, equal):
                self.completed(site.run(scopes_of(self.name)[step % 2]))


for _name in TABLES:
    globals()["ChangedCase_" + _name] = type(
        "ChangedCase_" + _name, (ChangedCase, Check), {"name": _name, "__module__": __name__})


class Stores(Check):
    """O8. A store belongs to one case, and recovery proves it."""

    def test_named_stores_of_other_cases(self):
        for name in TABLES:
            with CaseSite(name) as site:
                for folder in sorted(pins.case_folders() - {FOLDER[name]}) + ["any"]:
                    for tail in (folder, folder + "/" + FOLDER[name]):
                        if folder == "any" and tail != "any":
                            continue
                        section = site.base / tail / "section"
                        section.mkdir(parents=True, exist_ok=True)
                        with self.subTest(case=name, tail=tail):
                            self.untouched(site, lambda: site.run(
                                section_root=section.as_posix(),
                                anchor_path=(section.parent / "anchor.json").as_posix()),
                                ConfigurationRefusal, "unsafe path")

    def test_the_new_folders_are_foreign_to_every_older_case(self):
        for name in describe_helpers.SIX:
            for folder in FOLDER.values():
                with self.subTest(case=name, folder=folder), \
                        CaseSite(name, "/%s/%s/section" % (folder, describe_helpers.FOLDERS[name])) as site:
                    self.untouched(site, site.run, ConfigurationRefusal, "unsafe path")

    def test_section_root_length(self):
        for name in TABLES:
            limit = LIMIT[name]
            with self.subTest(case=name), CaseSite(name, length=limit) as site, opened_paths() as paths:
                self.completed(site.run())
                root = site.section.as_posix()
                self.assertEqual(max(len(p) for p in list(paths) if p.startswith(root)), 200)
            with self.subTest(case=name, over=1), CaseSite(name, length=limit + 1) as site:
                self.untouched(site, site.run, ConfigurationRefusal, "unsafe path")

    def recover(self, name, *rest):
        act = {"count": recover_count, "describe": recover_describe}.get(command_of(name), recover_operation)
        if name in TABLES:
            rules, architecture = containers(name)
        else:
            doc = describe_helpers.N4 if name in describe_helpers.NAMES else describe_helpers.count_doc(name)
            rules, architecture = doc.rules, doc.architecture
        return act(name, *rest[:3], rules, architecture, rest[3])

    def test_recovery(self):
        for name in TABLES:
            with self.subTest(case=name), CaseSite(name) as site:
                attempt = self.completed(site.run())
                root, head, pin = site.section.as_posix(), attempt["output_head"], "p01.n%d" % NUMBER[name]
                bundle = BUNDLE[COMMAND[name]]
                needed = [
                    {"ruleset_id": pin, "bundle": bundle + "Request", "instance_id": attempt["input_instance_id"]},
                    {"ruleset_id": pin, "bundle": bundle + "Result", "instance_id": attempt["run_id"]}]
                before = site.tree()
                self.assertEqual(self.recover(name, root, 2, head, needed), [REQUEST[name], RESULT[name]])
                self.assertEqual(self.recover(name, root, 2, head, []), [])
                self.refused(self.recover(name, root, 2, "0" * 64, []), TrustRefusal)
                self.refused(self.recover(name, root, 0, "", []), TrustRefusal, "trusted head absent")
                self.refused(self.recover(name, root, 2, head, [{**needed[0], "bundle": "CountRequest"}]),
                             ConfigurationRefusal, CONTAINER)
                for bad in (None, "n4", "n4_cut2", ""):
                    self.refused(recover_operation(bad, root, 2, head, *containers(name), []),
                                 ConfigurationRefusal, "unknown operation case")
                for other in ALL:
                    if other != name:
                        self.refused(self.recover(other, root, 2, head, []), TrustRefusal, "unsafe-path")
                self.assertEqual(site.tree(), before)

    def test_a_used_store_under_another_name(self):
        """The ledger tells whose store it is, also when the folder was renamed."""

        for owner in ALL:
            with CaseSite(owner) as site:
                head = self.completed(site.run())["output_head"]
                for name in TABLES if owner not in TABLES else ALL:
                    if name == owner:
                        continue
                    folder = {**FOLDER, **describe_helpers.FOLDERS}[name]
                    target = site.base / "moved" / folder
                    shutil.copytree(site.section.parent, target)
                    with self.subTest(owner=owner, under=name):
                        self.refused(self.recover(name, (target / "section").as_posix(), 2, head, []),
                                     TrustRefusal, "cross-mode or foreign ledger")

    def test_a_run_on_a_foreign_ledger(self):
        for owner, name in (("equal_n6", "equal_n4_d3"), ("n4", "refine_n4"), ("n12", "joinmeet_n12"),
                            ("comp_31", "equal_n4_d3"), ("refine_n4", "equal_n4_d3")):
            with CaseSite(owner) as first:
                self.completed(first.run())
                files = first.files()
            with self.subTest(owner=owner, case=name), CaseSite(name) as site:
                for relative, body in files.items():
                    path = site.anchor if relative == "anchor.json" else site.section / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(body)
                before = site.files()
                self.refused(site.run(), TrustRefusal, "cross-mode or foreign ledger")
                self.assertEqual((site.files(), site.launches), (before, []))


class DirectQuestions(Check):
    def test_guards(self):
        for name in TABLES:
            case = case_of(name)
            made_up = case._replace(result_size=1)
            self.assertEqual(real_trust.case_entry_problem(made_up, {}, 1, None), "ruleset_id")
            self.assertTrue(real_count.request_differs(case, bytearray(REQUEST[name])))
            self.assertFalse(real_count.request_differs(case, REQUEST[name]))
            op = pins.operation_of(case)
            self.assertEqual(real_trust.entry_role(op, op.request_bundle), "input")
            self.assertEqual(real_trust.entry_role(op, op.result_bundle), "output")
            self.assertIsNone(real_trust.entry_role(op, "CountResult"))


if __name__ == "__main__":
    unittest.main()
