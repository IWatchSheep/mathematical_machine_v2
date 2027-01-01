"""Assignment 62. Native P01.describe: stores, ledger, changed data, and recovery.

Test groups T6 to T9 of p01_describe_design/TEST_PLAN.md. No test launches the
approved executable, and none is a proof.
"""

import os
import shutil
import types
import unittest
from pathlib import Path
from unittest import mock

from machine_runner import Runner, call_digest
from machine_runner import core as runner_core

from project10_integration import (
    ConfigurationRefusal, MachineRun, TrustRefusal, real_config, real_count, real_pins as pins,
    real_trust,
)
from project10_integration.real_recover import recover_count, recover_describe
from project10_integration.tests.count_helpers import DOCS, POINTS, at, opened_paths
from project10_integration.tests.describe_helpers import (
    FILES, FOLDERS, N4, NAMES, PLANS, REPORTS, REQUEST, RESULT, SIX, UNEXPECTED_STARTS,
    CaseSite, call_like, case_of, count_doc, digest, guarded_process, other,
)
from project10_integration.tests.real_helpers import STANDIN, store_seam

PIN = "describe request pin mismatch"
UNAPPROVED = "describe case not approved"
COUNT_WORD = "count case not approved"
CONTAINER = "wrong container"
FOREIGN = "cross-mode or foreign ledger"
STALE = "stale truncated or unanchored store"
SEALED = "sealed identity mismatch"
REQUEST_KEYS = {"describe_request_sha256", "count_request_sha256"}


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


class Stores(Check):
    """T6."""

    def unsafe(self, site, section=None, anchor=None, **changes):
        section = site.section if section is None else section
        section.mkdir(parents=True, exist_ok=True)
        anchor = section.parent / "anchor.json" if anchor is None else anchor
        anchor.parent.mkdir(parents=True, exist_ok=True)
        self.untouched(site, lambda: site.run(
            section_root=section.as_posix(), anchor_path=anchor.as_posix(), **changes),
            ConfigurationRefusal, "unsafe path")

    def test_named_stores_of_other_cases(self):
        """T6.1. The 30 ordered pairs, with an empty and with a used store."""

        pairs = set()
        for owner in SIX:
            with CaseSite(owner) as site:
                for state in ("empty", "used"):
                    if state == "used":
                        self.completed(site.run())
                    for name in SIX:
                        if name != owner:
                            with self.subTest(owner=owner, state=state, case=name):
                                site.name = name
                                self.unsafe(site)
                                pairs.add((owner, name, state))
                    site.name = owner
        self.assertEqual(len(pairs), 60)

    def test_below_other_named_folders(self):
        """T6.2."""

        for name in SIX:
            with CaseSite(name) as site:
                for owner in SIX:
                    if owner != name:
                        with self.subTest(case=name, below=owner):
                            self.unsafe(site, site.base / "b" / FOLDERS[owner] / "x" / FOLDERS[name] / "section")
                            self.unsafe(site, site.base / "c" / FOLDERS[owner] / FOLDERS[name] / "section")

    def test_wrong_places(self):
        """T6.3."""

        for name in NAMES + ("n1", "n4", "n12"):
            with self.subTest(case=name), CaseSite(name) as site:
                folder, base = FOLDERS[name], site.base
                for section in (
                    base / "a" / folder / "store", base / "b" / folder / "Section",
                    base / "c" / folder.upper() / "section", base / "d" / (folder + "-2") / "section",
                    base / "e" / folder / "x" / "section", base / "f" / "section",
                ):
                    self.unsafe(site, section)
                for anchor in (
                    base / "other" / folder / "anchor.json", base / "held" / "anchor.json",
                    site.section.parent / "held.json", site.section / "anchor.json",
                ):
                    self.unsafe(site, anchor=anchor)
                for root in (base, site.section.parent, site.section, site.section / "x"):
                    self.unsafe(site, reserved_roots=(root.as_posix(),))
                for number, entry in enumerate(("ledger", "sections")):
                    above = base / ("up%d" % number)
                    (above / entry).mkdir(parents=True)
                    self.unsafe(site, above / folder / "section")

    def test_a_link_is_refused(self):
        """T6.3."""

        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                target = site.base / "real" / FOLDERS[name]
                (target / "section").mkdir(parents=True)
                link = site.base / "linked"
                if os.name == "nt":
                    import _winapi
                    _winapi.CreateJunction(str(site.base / "real"), str(link))
                else:
                    os.symlink(site.base / "real", link)
                try:
                    folder = link / FOLDERS[name]
                    result = site.run(section_root=(folder / "section").as_posix(),
                                      anchor_path=(folder / "anchor.json").as_posix())
                    self.refused(result, ConfigurationRefusal, "unsafe path")
                    self.assertEqual((os.listdir(target), site.launches), (["section"], []))
                finally:
                    os.rmdir(link) if os.name == "nt" else os.unlink(link)

    def test_another_ordinary_base(self):
        """T6.4. The base is the operator's choice."""

        for name in SIX:
            with self.subTest(case=name), CaseSite(name, "/another/base/%s/section" % FOLDERS[name]) as site:
                self.completed(site.run())

    def test_accepted_limits_of_n6(self):
        """T6.5."""

        with CaseSite("n6", "/any/name") as site:
            self.completed(site.run())
        with CaseSite("n6", "/old/inner") as site:
            (site.base / "old" / "ledger").mkdir()
            self.unsafe(site, reserved_roots=((site.base / "old").as_posix(),))
            self.completed(site.run())

    def test_copied_used_stores(self):
        """T6.6. Every pair with a describe case, refused by the ledger."""

        pairs = 0
        for owner in SIX:
            with CaseSite(owner) as site:
                self.completed(site.run())
                source = site.section.parent
                for name in SIX:
                    if name == owner or not {owner, name} & set(NAMES):
                        continue
                    with self.subTest(owner=owner, under=name):
                        target = site.base / "moved" / FOLDERS[name]
                        shutil.copytree(source, target)
                        site.name = name
                        site.place(target / "section")
                        result = self.untouched(site, site.run, TrustRefusal, FOREIGN)
                        field = "size" if {owner, name} == set(NAMES) else "bundle"
                        self.assertEqual((result.evidence["entry"], result.evidence["field"]), (1, field))
                        pairs += 1
        self.assertEqual(pairs, 18)

    def test_known_limit_a_renamed_empty_store(self):
        """T6.7. Nothing in an empty store tells its former owner. No protection is claimed."""

        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                new = other(name)
                (site.base / "new").mkdir()
                shutil.move(str(site.section.parent), str(site.base / "new" / FOLDERS[new]))
                site.name = new
                site.place(site.base / "new" / FOLDERS[new] / "section")
                self.completed(site.run())

    def test_wrong_anchors(self):
        """T6.8."""

        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site, CaseSite(other(name)) as foreign:
                self.completed(site.run())
                self.completed(foreign.run())
                own = site.anchor.read_bytes()
                for body, reason in ((foreign.anchor.read_bytes(), STALE), (b"{}", "malformed anchor"),
                                     (own.replace(b'"seq":2', b'"seq":1'), STALE)):
                    self.assertNotEqual(body, own)
                    site.anchor.write_bytes(body)
                    self.untouched(site, site.run, TrustRefusal, reason)
                site.anchor.unlink()
                self.untouched(site, site.run, TrustRefusal, "unexpected store")
                site.anchor.write_bytes(own)
                self.completed(site.run())

    def test_section_root_length(self):
        """T6.9."""

        for name in NAMES:
            with self.subTest(case=name), CaseSite(name, length=106) as site, opened_paths() as paths:
                self.assertEqual(len(site.section.as_posix()), 106)
                self.completed(site.run("D02"))
                root = site.section.as_posix()
                seen = [path for path in list(paths) if path.startswith(root)]
                longest = [max(len(p) for p in seen if "/%s/" % bundle in p)
                           for bundle in ("DescribeRequest", "DescribeResult")]
                self.assertEqual((longest, max(map(len, seen))), ([200, 187], 200))
            with self.subTest(case=name, length=107), CaseSite(name, length=107) as site:
                self.unsafe(site)


def ledger_row(case, role, seq):
    """One correct entry, written here from EXPECTED_RESULTS section 6."""

    op = pins.operation_of(case)
    is_input = role == "input"
    instance = ("in-" if is_input else "") + "b" * 32
    bundle = op.request_bundle if is_input else op.result_bundle
    row = {
        "bundle": bundle, "command": op.command, "component": "P01", "instance_id": instance,
        "path": "sections/%s/%s/%s.json" % (case.ruleset_id, bundle, instance),
        "ruleset_id": case.ruleset_id, "ruleset_sha256": case.rules_sha256, "seq": seq,
        "sha256": case.request_sha256 if is_input else case.result_sha256,
        "size": case.request_size if is_input else case.result_size,
        "writer_kind": "fixture" if is_input else "invocation",
    }
    row.update({"fixture_sha256": case.request_sha256, "stage": op.stage_id} if is_input
               else {"run_id": instance})
    if seq > 1:
        row["previous_entry_sha256"] = "c" * 64
    return row


class Ledger(Check):
    """T7."""

    def test_every_field(self):
        """T7.1."""

        rule = real_trust.case_entry_problem
        for name in SIX:
            case = case_of(name)
            for role in ("input", "output"):
                for seq in (1, 2):
                    good, previous = ledger_row(case, role, seq), "c" * 64 if seq > 1 else None
                    self.assertIsNone(rule(case, good, seq, previous))
                    for field, value in good.items():
                        # The path of an entry is built from its instance, so it differs first.
                        first = "path" if field == "instance_id" else field
                        wrong = [None, "x"]
                        wrong += [value + 1, float(value)] if type(value) is int else [value.encode()]
                        for item in wrong:
                            with self.subTest(case=name, role=role, seq=seq, field=field, item=item):
                                self.assertEqual(rule(case, {**good, field: item}, seq, previous), first)
                        absent = {k: v for k, v in good.items() if k != field}
                        self.assertEqual(rule(case, absent, seq, previous),
                                         "bundle" if field == "bundle" else "keys")
                    extra = ["contributors", "contributors_sha256", "more",
                             "run_id" if role == "input" else "stage"]
                    extra += ["previous_entry_sha256"] if seq == 1 else []
                    for field in extra:
                        self.assertEqual(rule(case, {**good, field: None}, seq, previous), "keys")
            bad = {**ledger_row(case, "output", 1), "instance_id": "B" * 32, "run_id": "B" * 32}
            bad["path"] = bad["path"].replace("b" * 32, "B" * 32)
            self.assertEqual(rule(case, bad, 1, None), "instance_id")
            self.assertEqual(rule(case, ledger_row(case, "output", 1), 1, None, "d" * 32), "sealed run_id")

    def test_both_roles_under_every_case(self):
        """T7.3."""

        for name in SIX:
            for under in SIX:
                wanted = "ruleset_id"
                if name == under:
                    wanted = None
                elif {name, under} == set(NAMES):
                    wanted = "size"
                elif {name, under} & set(NAMES):
                    wanted = "bundle"
                for role in ("input", "output"):
                    self.assertEqual(real_trust.case_entry_problem(
                        case_of(under), ledger_row(case_of(name), role, 1), 1, None), wanted)

    def test_a_result_needs_its_request(self):
        """T7.2."""

        for name in SIX:
            case = case_of(name)

            def snapshot(*roles):
                found, previous = {}, None
                for seq, role in enumerate(roles, 1):
                    row, body = ledger_row(case, role, seq), b"entry %d" % seq
                    if seq > 1:
                        row["previous_entry_sha256"] = previous
                    previous = digest(body)
                    found["%d.json" % seq] = (None, body, None, row)
                return found
            for roles in ((), ("input",), ("input", "output"), ("input", "input", "output")):
                self.assertIsNone(real_trust.ledger_problem(case, snapshot(*roles)))
            for roles in (("output",), ("input", "output", "output")):
                found = self.refused(real_trust.ledger_problem(case, snapshot(*roles)), TrustRefusal, FOREIGN)
                self.assertEqual(found.evidence, {"entry": len(roles), "field": "result without its request"})

    def test_changed_ledger_files(self):
        """T7.2."""

        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                self.completed(site.run())
                self.completed(site.run())
                for seq in (1, 2, 3, 4):
                    path = site.section / "ledger" / ("%d.json" % seq)
                    body = path.read_bytes()
                    path.write_bytes(body.replace(b'"command":"describe"', b'"command":"describf"'))
                    self.assertNotEqual(path.read_bytes(), body)
                    self.untouched(site, site.run, TrustRefusal)
                    path.write_bytes(body)
                extra = site.section / "ledger" / "2.contributors.json"
                extra.write_bytes(b"{}")
                self.untouched(site, site.run, TrustRefusal)
                extra.unlink()
                self.completed(site.run())

    def test_the_key_table(self):
        """T7.4."""

        self.assertEqual(set(real_trust._ROLE_KEYS), {"input", "output"})
        self.assertFalse(hasattr(real_trust, "_KEYS"))
        op = pins.operation_of(case_of("n4_cut2"))
        for bundle, role in (("DescribeRequest", "input"), ("DescribeResult", "output"),
                             ("CountRequest", None), ("CountResult", None), (None, None),
                             (b"DescribeResult", None), (["DescribeResult"], None)):
            self.assertEqual(real_trust.entry_role(op, bundle), role)


def setter(name, value):
    return lambda opened: setattr(opened, name, value(opened))


def in_view(name, value):
    return lambda opened: setattr(opened.view, name, value(getattr(opened.view, name)))


def nested(opened):
    opened.view.index["sections"]["DescribeResult"]["command"] = "count"


def count_call(opened):
    opened.call = call_like(opened.call, command="count")


def count_call_and_digest(opened):
    count_call(opened)
    opened.digest = call_digest(opened.call)


class EveryPoint:
    """T8.1 to T8.4. One change at each of the eleven points, for one case."""

    name = None

    def expect(self, act, before, after, field):
        for number, (point, (launches, entries)) in enumerate(POINTS.items()):
            with self.subTest(case=self.name, point=point), CaseSite(self.name) as site:
                encoded = []
                real_encode = real_count.encode_report

                def encode(*args):
                    encoded.append(1)
                    return real_encode(*args)
                with mock.patch.object(real_count, "encode_report", encode), at(point, act):
                    result = site.run(("D02", "D03")[number % 2])
                self.assertEqual(len(encoded), 1 if point == "during report encoding" else 0)
                self.assertTrue(all(argv[0] == "describe" for argv, _body, _time in site.argv))
                if point == "before plan binding":
                    self.refused(result, ConfigurationRefusal, before)
                    self.assertEqual((site.files(), site.launches, site.runs()), ({}, [], []))
                    continue
                self.refused(result, TrustRefusal, after)
                self.assertEqual(result.evidence.get("field"), field)
                self.assertFalse(REQUEST_KEYS & set(result.evidence))
                self.assertEqual((len(site.launches), site.entries()), (launches, entries))
                self.check_attempt(site, point, result.evidence["bound_run"], launches, entries)

    def check_attempt(self, site, point, bound, launches, entries):
        attempt = bound["attempt"]
        self.assertEqual((bound["pair"][0], bound["final"]), (
            entries, {"installed_identity": "intact", "held_state": "intact"}))
        self.assertEqual((attempt["stage_id"], attempt["fixture_id"]), ("P01.describe", "real"))
        self.assertEqual(attempt["input_store_called"], entries > 0)
        self.assertEqual(attempt["prepare"], None if point in (
            "before routing", "before input STORE", "before prepare") else "sealed")
        self.assertEqual(attempt["run_id"] is None,
                         attempt["prepare"] is None or point == "after prepare")
        self.assertEqual((attempt["execute_attempted"], attempt["launch_observed"]),
                         (launches == 1, "yes" if launches else "no"))
        self.assertEqual((attempt["output_store_called"], attempt["output_instance_id"] is not None),
                         (entries == 2, entries == 2))
        self.assertEqual(bound["replaced_result"],
                         {"schedule": "completed", "reason": None} if entries == 2 else None)
        if entries:
            self.assertEqual(real_trust.read_anchor(site.anchor.as_posix()), bound["pair"])


class ChangedCase(EveryPoint):
    def test_the_other_describe_case(self):
        self.expect(setter("case", lambda _o: case_of(other(self.name))), PIN, PIN, "case")

    def test_a_count_case(self):
        self.expect(setter("case", lambda _o: case_of("n4")), PIN, PIN, "case")

    def test_a_made_up_case(self):
        self.expect(setter("case", lambda o: o.case._replace(result_size=1)),
                    CONTAINER, UNAPPROVED, "case")

    def test_an_equal_but_inexact_case(self):
        case = case_of(self.name)
        row = tuple((k, int(v) if type(v) is bool else v) for k, v in case.properties[0])
        inexact = case._replace(properties=(row,))
        self.assertEqual(inexact, case)
        self.expect(setter("case", lambda _o: inexact), CONTAINER, UNAPPROVED, "case")

    def test_no_case(self):
        self.expect(setter("case", lambda _o: None), CONTAINER, UNAPPROVED, "case")


class ChangedRequest(EveryPoint):
    def test_the_other_request(self):
        self.expect(setter("request_bytes", lambda _o: REQUEST[other(self.name)]), PIN, PIN, None)

    def test_a_copy_that_can_change(self):
        self.expect(setter("request_bytes", lambda o: bytearray(o.request_bytes)), PIN, PIN, None)

    def test_no_request(self):
        self.expect(setter("request_bytes", lambda _o: None), PIN, PIN, None)


class ChangedView(EveryPoint):
    def fault(self, act):
        self.expect(act, CONTAINER, UNAPPROVED, "view")

    def test_rule_bytes(self):
        self.fault(in_view("rule_bytes", lambda _old: DOCS[6].rules))

    def test_rule_bytes_that_can_change(self):
        self.fault(in_view("rule_bytes", bytearray))

    def test_architecture_bytes(self):
        self.fault(in_view("architecture_bytes", lambda _old: DOCS[6].architecture))

    def test_recorded_digest(self):
        self.fault(in_view("rules_sha256", lambda _old: "0" * 64))

    def test_name(self):
        self.fault(in_view("ruleset_id", lambda _old: "p01.n1"))

    def test_one_command_in_the_index(self):
        self.fault(nested)

    def test_another_order_of_the_index(self):
        self.fault(in_view("index", lambda old: dict(reversed(list(old.items())))))


class ChangedCall(EveryPoint):
    def test_a_count_call_with_its_digest(self):
        self.expect(count_call_and_digest, CONTAINER, UNAPPROVED, "call")

    def test_a_count_call_only(self):
        self.expect(count_call, CONTAINER, UNAPPROVED, "call")

    def test_no_call(self):
        self.expect(setter("call", lambda _o: None), CONTAINER, UNAPPROVED, "call")

    def test_a_deleted_call(self):
        self.expect(lambda opened: delattr(opened, "call"), CONTAINER, UNAPPROVED, "call")

    def test_another_digest(self):
        self.expect(setter("digest", lambda _o: "0" * 64), CONTAINER, UNAPPROVED, "digest")

    def test_no_digest(self):
        self.expect(setter("digest", lambda _o: None), CONTAINER, UNAPPROVED, "digest")

    def test_a_deleted_digest(self):
        self.expect(lambda opened: delattr(opened, "digest"), CONTAINER, UNAPPROVED, "digest")


class EqualCopies(EveryPoint):
    """T8.5."""

    def complete(self, act):
        for number, point in enumerate(POINTS):
            scope = ("D02", "D03")[number % 2]
            with self.subTest(case=self.name, point=point), CaseSite(self.name) as site:
                with at(point, act):
                    result = site.run(scope)
                attempt = self.completed(result)
                self.assertEqual(result.report_bytes,
                                 REPORTS[scope].replace(STANDIN, attempt["run_id"].encode()))
                self.assertEqual((len(site.launches), site.entries()), (1, 2))

    def test_an_equal_case(self):
        self.complete(setter("case", lambda o: pins.DescribeCase(*o.case)))

    def test_an_equal_new_call(self):
        self.complete(setter("call", lambda o: call_like(o.call)))


class ChangedCaseCut2(ChangedCase, Check):
    name = "n4_cut2"


class ChangedCaseComp31(ChangedCase, Check):
    name = "comp_31"


class ChangedRequestCut2(ChangedRequest, Check):
    name = "n4_cut2"


class ChangedRequestComp31(ChangedRequest, Check):
    name = "comp_31"


class ChangedViewCut2(ChangedView, Check):
    name = "n4_cut2"


class ChangedViewComp31(ChangedView, Check):
    name = "comp_31"


class ChangedCallCut2(ChangedCall, Check):
    name = "n4_cut2"


class ChangedCallComp31(ChangedCall, Check):
    name = "comp_31"


class EqualCopiesCut2(EqualCopies, Check):
    name = "n4_cut2"


class EqualCopiesComp31(EqualCopies, Check):
    name = "comp_31"


class AfterTheLastCheck(Check):
    """T8.11 and the order of faults."""

    def test_change_at_the_start_of_a_store(self):
        """The view was just checked. STORE and its inspection use the private copy."""

        changes = (
            (in_view("rule_bytes", lambda _old: DOCS[6].rules), UNAPPROVED, "view"),
            (in_view("index", lambda _old: {}), UNAPPROVED, "view"), (nested, UNAPPROVED, "view"),
            (setter("view", lambda _o: None), UNAPPROVED, "view"),
            (setter("request_bytes", lambda _o: None), PIN, None),
            (lambda opened: delattr(opened, "call"), UNAPPROVED, "call"),
            (lambda opened: delattr(opened, "digest"), UNAPPROVED, "digest"),
        )
        for name in NAMES:
            for number, (act, reason, field) in enumerate(changes):
                for side, launches, entries in (("input", 0, 1), ("output", 1, 2)):
                    with self.subTest(case=name, change=number, side=side), CaseSite(name) as site:
                        held, given = [], []
                        real_open = real_count.open_real_configuration

                        def opening(config):
                            held.append(real_open(config))
                            return held[-1]

                        def stored(call, kwargs):
                            act(held[-1])
                            given.append(kwargs)
                            return call()
                        with mock.patch.object(real_count, "open_real_configuration", opening), \
                                store_seam(side, stored):
                            result = self.refused(site.run(), TrustRefusal, reason)
                        bound = result.evidence["bound_run"]
                        self.assertEqual(result.evidence.get("field"), field)
                        self.assertEqual([k["rule_bytes"] for k in given], [N4.rules])
                        self.assertEqual((len(site.launches), site.entries()), (launches, entries))
                        self.assertEqual((bound["pair"][0], bound["final"]["held_state"]),
                                         (entries, "intact"))
                        self.assertIsNotNone(bound["attempt"][side + "_instance_id"])
                        self.assertEqual(real_trust.read_anchor(site.anchor.as_posix()), bound["pair"])

    def test_the_private_copy_shares_nothing_that_can_change(self):
        for name in NAMES:
            case = case_of(name)
            view = real_config.count_container_view(case, N4.rules, N4.architecture)
            private = real_config.approved_view(case, view)
            self.assertIsNot(private, view)
            view.index["sections"].clear()
            self.assertIn("DescribeResult", private.index["sections"])
            self.assertIsNone(real_config.approved_view(case, view))

    def test_an_earlier_failure_stays_first(self):
        for name in NAMES:
            with self.subTest(case=name, first="prepare"), CaseSite(name) as site:
                with mock.patch.object(Runner, "prepare", side_effect=OSError("disk")), \
                        at("during the final check", lambda opened: delattr(opened, "call")):
                    result = self.refused(site.run(), TrustRefusal, "prepare fault")
                self.assertEqual({k: v for k, v in result.evidence.items() if k != "bound_run"},
                                 {"error": "OSError", "message": "disk"})
            for part, point, reason in (
                ("anchor", "after output STORE", "malformed anchor"),
                ("artifact", "after output STORE", "changed trusted artifact"),
                ("artifact", "before output STORE", UNAPPROVED),
            ):
                with self.subTest(case=name, part=part, point=point), CaseSite(name) as site:
                    def act(opened):
                        del opened.call
                        (site.anchor if part == "anchor" else site.executable).write_bytes(b"{}")
                    with at(point, act):
                        result = self.refused(site.run(), TrustRefusal, reason)
                    if part == "artifact":
                        self.assertNotEqual(
                            result.evidence["bound_run"]["final"]["installed_identity"], "intact")

    def test_a_refused_report(self):
        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                with mock.patch.object(real_count, "encode_report", return_value=None):
                    with at("during report encoding", count_call):
                        result = self.refused(site.run(), TrustRefusal, UNAPPROVED)
                    self.assertEqual(result.evidence["bound_run"]["replaced_result"]["schedule"],
                                     "completed")
                    self.refused(site.run(), ConfigurationRefusal, "report admission failed")

    def test_no_pair(self):
        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                site.anchor.write_bytes(b"{}")
                with at("before routing", lambda opened: delattr(opened, "call")):
                    result = self.refused(site.run(), TrustRefusal, "malformed anchor")
                bound = result.evidence["bound_run"]
                self.assertEqual((bound["pair"], bound["final"]["held_state"]), (None, "not-established"))
                self.assertEqual((len(site.launches), site.entries()), (0, 0))


SEALED_FIELDS = (
    "component", "command", "artifact_version", "interface_version", "schema", "schema_version",
    "artifact_path", "manifest_path", "executable_path", "manifest_sha256", "run_id",
    "call_manifest_sha256", "input_sha256", "timeout_ms", "work_directory",
)


class SealedRecords(Check):
    """T8.6 to T8.8."""

    def mismatch(self, site, field, launches):
        result = self.refused(site.run(), TrustRefusal, SEALED)
        attempt = result.evidence["bound_run"]["attempt"]
        self.assertEqual((result.evidence["field"], len(site.launches), site.entries()),
                         (field, launches, 1))
        self.assertEqual((attempt["prepare"], attempt["launch_observed"], attempt["execute_attempted"]),
                         ("sealed", "yes" if launches else "no", launches == 1))
        self.assertIsNotNone(attempt["allocated_run_id"])
        self.assertEqual(attempt["run_id"], attempt["allocated_run_id"] if launches else None)
        self.assertFalse(attempt["output_store_called"])

    def test_a_wrongly_sealed_invocation(self):
        real_prepare = Runner.prepare
        for name in NAMES:
            for command, limit, field in (("count", None, "command"), ("describe", 7999, "timeout_ms")):
                def prepare(runner, call, body, timeout, _digest):
                    call = call_like(call, command=command)
                    return real_prepare(runner, call, body, limit or timeout, call_digest(call))
                with self.subTest(case=name, field=field), CaseSite(name) as site, \
                        mock.patch.object(Runner, "prepare", prepare):
                    self.mismatch(site, field, 0)

    def test_a_call_that_was_wrong_from_the_opening(self):
        """AM-66-1. Until Assignment 66 it was refused only after prepare, as a sealed

        identity mismatch in ``command``. Now nothing is written before the refusal.
        """

        real_record = real_config.call_record
        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site, mock.patch.object(
                    real_config, "call_record",
                    lambda **fields: real_record(**{**fields, "command": "count"})):
                self.untouched(site, site.run, ConfigurationRefusal, "substituted call metadata")

    def test_a_changed_execution_record(self):
        real_execute = Runner.execute
        groups = [(name,) for name in SEALED_FIELDS]
        groups += [SEALED_FIELDS[number:] for number in range(0, len(SEALED_FIELDS) - 1, 3)]
        groups += [("command", "run_id"), ("component", "command")]
        for number, fields in enumerate(groups):
            wrong = {name: 7999 if name == "timeout_ms" else "x" for name in fields}
            if "command" in wrong:
                wrong["command"] = "count"

            def execute(runner, run_id):
                result = real_execute(runner, run_id)
                return types.SimpleNamespace(**{**dict(result._fields.items()), **wrong})
            for name in NAMES if number < 2 else (NAMES[number % 2],):
                with self.subTest(case=name, fields=fields), CaseSite(name) as site, \
                        mock.patch.object(Runner, "execute", execute):
                    self.mismatch(site, fields[0], 1)


class DirectQuestions(Check):
    """T8.9 and T8.10."""

    def test_malformed_bindings(self):
        for name in NAMES:
            case = case_of(name)
            for label, act in (
                ("nothing", lambda b: None), ("tuple", tuple),
                ("lookalike", lambda b: types.SimpleNamespace(**b._asdict())),
                ("no case", lambda b: b._replace(case=None)),
                ("text as case", lambda b: b._replace(case="describe")),
                ("made-up describe case", lambda b: b._replace(case=case._replace(result_size=1))),
                ("made-up count case", lambda b: b._replace(case=case_of("n4")._replace(partitions=9))),
            ):
                with self.subTest(case=name, binding=label), CaseSite(name) as site:
                    with mock.patch.object(real_count, "bind_run",
                                           lambda opened: act(real_trust.bind_run(opened))):
                        self.untouched(site, site.run, ConfigurationRefusal, CONTAINER)
                    opened = real_config.open_real_configuration(site.config())
                    result = real_trust.binding_refusal(act(real_trust.bind_run(opened)), opened)
                    self.refused(result, TrustRefusal, COUNT_WORD)
                    self.assertEqual(result.evidence, {"field": "binding"})

    def test_single_fields_of_a_good_binding(self):
        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                opened = real_config.open_real_configuration(site.config())
                good = real_trust.bind_run(opened)
                self.assertIsNone(real_trust.binding_problem(good, opened))
                for change, wanted in (
                    ({"request_sha256": "0" * 64}, (PIN, {})),
                    ({"ruleset_id": "p01.n1"}, (UNAPPROVED, {"field": "view"})),
                    ({"rules_sha256": "0" * 64}, (UNAPPROVED, {"field": "view"})),
                    ({"architecture_sha256": "0" * 64}, (UNAPPROVED, {"field": "view"})),
                    ({"call": None}, (UNAPPROVED, {"field": "binding"})),
                    ({"call": call_like(good.call, command="count")}, (UNAPPROVED, {"field": "binding"})),
                    ({"call_digest": None}, (UNAPPROVED, {"field": "binding"})),
                    ({"call_digest": "0" * 64}, (UNAPPROVED, {"field": "binding"})),
                    ({"case": case_of(other(name))}, (PIN, {"field": "case"})),
                ):
                    self.assertEqual(
                        real_trust.binding_problem(good._replace(**change), opened), wanted, change)

    def test_routing_and_plan_binding(self):
        row = {"stage_id": "P01.describe", "fixture_id": "real"}
        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                opened = real_config.open_real_configuration(site.config())
                admitted = real_count.admit_real_request(PLANS["D03"], opened)
                self.assertEqual(real_count.route_real_count(opened, row)[0], REQUEST[name])
                for body in (REQUEST[other(name)], bytearray(REQUEST[name]), memoryview(REQUEST[name]),
                             None, "x"):
                    opened.request_bytes = body
                    routed = self.refused(real_count.route_real_count(opened, row), TrustRefusal, PIN)
                    self.assertEqual(routed.evidence, {})
                    self.refused(real_count.bind_real_stage_plan(admitted, opened, "bound-describe"),
                                 ConfigurationRefusal, PIN)
                opened.request_bytes = REQUEST[name]
                made_up = opened.case._replace(result_size=1)
                opened.case = made_up
                routed = self.refused(real_count.route_real_count(opened, row), TrustRefusal, COUNT_WORD)
                self.assertEqual(routed.evidence, {"field": "case"})
                self.refused(real_count.bind_real_stage_plan(admitted, opened, "bound-describe"),
                             ConfigurationRefusal, CONTAINER)
                self.assertEqual(real_count.sealed_problem(None, opened, None), "input_sha256")
                self.assertEqual(real_trust.case_entry_problem(made_up, {}, 1, None), "ruleset_id")
                self.assertEqual(real_config.store_owner_problem(made_up, "x", None), "store owner")


def recover_as(name, root, seq, head, needed):
    doc = N4 if name in NAMES else count_doc(name)
    act = recover_describe if name in NAMES else recover_count
    return act(name, root, seq, head, doc.rules, doc.architecture, needed)


def need(bundle, instance, ruleset="p01.n4"):
    return {"ruleset_id": ruleset, "bundle": bundle, "instance_id": instance}


class Recovery(Check):
    """T9. No recovery changes a file, T9.8."""

    def test_own_store(self):
        """T9.1, T9.2, T9.6, and T9.7."""

        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                first = self.completed(site.run("D02"))
                last = site.run("D03")
                second = self.completed(last)
                root, head = site.section.as_posix(), last.evidence["head"]
                before = site.tree()
                wanted = [need(bundle, attempt[key]) for attempt in (first, second) for bundle, key in (
                    ("DescribeRequest", "input_instance_id"), ("DescribeResult", "output_instance_id"))]
                self.assertEqual(recover_as(name, root, 4, head, wanted), [REQUEST[name], RESULT[name]] * 2)
                self.assertEqual(recover_as(name, root, 4, head, wanted[::-1]),
                                 [RESULT[name], REQUEST[name]] * 2)
                self.assertEqual(recover_as(name, root, 4, head, []), [])

                def ask(case=name, seq=4, given=head, rules=N4.rules, architecture=N4.architecture,
                        needed=None, section=root, act=recover_describe):
                    return act(case, section, seq, given, rules, architecture,
                               [] if needed is None else needed)
                for bad in (None, "", "n4", "n6", FILES[name], name.upper(), 4, case_of(name)):
                    self.refused(ask(case=bad), ConfigurationRefusal, "unknown describe case")
                self.refused(ask(act=recover_count), ConfigurationRefusal, CONTAINER)
                for change in ({"rules": DOCS[6].rules}, {"architecture": DOCS[6].architecture},
                               {"rules": N4.architecture, "architecture": N4.rules}):
                    self.refused(ask(**change), ConfigurationRefusal, "ruleset-not-approved")
                for change in ({"rules": None}, {"rules": bytearray(N4.rules)}, {"architecture": "x"}):
                    self.refused(ask(**change), ConfigurationRefusal, "rule document rejected")
                for bad in ((), {}, [1], [{}], [{**wanted[0], "more": "x"}], [{**wanted[0], "bundle": None}]):
                    self.refused(ask(needed=bad), ConfigurationRefusal, "malformed trusted configuration")
                for bad in (need("CountRequest", "x"), need("CountResult", "x"),
                            need("DescribeResult", "x", "p01.n6")):
                    self.refused(ask(needed=[wanted[0], bad]), ConfigurationRefusal, CONTAINER)
                for bad in ("", None):
                    self.refused(ask(given=bad), TrustRefusal, "trusted head absent")
                for change in ({"seq": 2}, {"given": "0" * 64}):
                    self.refused(ask(**change), TrustRefusal, STALE)
                self.refused(ask(needed=[need("DescribeResult", "0" * 32)]), TrustRefusal)
                self.refused(ask(section="relative"), TrustRefusal, "unsafe-path")
                self.assertEqual(site.tree(), before)

    def test_foreign_stores(self):
        """T9.3, T9.4, and T9.6. Every pair with a describe case, with nothing requested."""

        for owner in SIX:
            with CaseSite(owner) as site:
                root = site.section.as_posix()
                foreign = [name for name in SIX if name != owner and {name, owner} & set(NAMES)]
                for name in foreign:
                    with self.subTest(owner=owner, case=name, state="empty"):
                        self.refused(recover_as(name, root, 0, "", []), TrustRefusal, "unsafe-path")
                head = self.completed(site.run())["output_head"]
                before = site.tree()
                for name in foreign:
                    with self.subTest(owner=owner, case=name, state="used"):
                        self.refused(recover_as(name, root, 2, head, []), TrustRefusal, "unsafe-path")
                self.assertEqual(recover_as(owner, root, 2, head, []), [])
                self.assertEqual(site.tree(), before)
                for name in foreign:
                    with self.subTest(owner=owner, under=name):
                        target = site.base / "moved" / FOLDERS[name]
                        shutil.copytree(site.section.parent, target)
                        copied = site.tree()
                        result = self.refused(recover_as(
                            name, (target / "section").as_posix(), 2, head, []), TrustRefusal, FOREIGN)
                        field = "size" if {owner, name} == set(NAMES) else "bundle"
                        self.assertEqual((result.evidence["entry"], result.evidence["field"]), (1, field))
                        self.assertEqual(site.tree(), copied)

    def test_an_empty_store(self):
        """T9.5. A renamed empty store gets the same answer. The two cannot be told apart."""

        for name in NAMES:
            with self.subTest(case=name), CaseSite(name) as site:
                target = site.base / "new" / FOLDERS[other(name)]
                target.parent.mkdir()
                self.refused(recover_as(name, site.section.as_posix(), 0, "", []),
                             TrustRefusal, "trusted head absent")
                shutil.move(str(site.section.parent), str(target))
                self.refused(recover_as(other(name), (target / "section").as_posix(), 0, "", []),
                             TrustRefusal, "trusted head absent")


if __name__ == "__main__":
    unittest.main()
