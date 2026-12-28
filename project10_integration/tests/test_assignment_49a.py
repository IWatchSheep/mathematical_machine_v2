"""Assignment 49A. The binding checks the actual view and request bytes. D49-01, D49A-01.

Every process is a stand-in. The approved executable is never launched. A passing
test is not a proof.
"""

import copy
import types
from unittest import mock

from project10_integration import (
    ConfigurationRefusal, TrustRefusal, real_config, real_count, real_pins as pins, real_trust,
)
from project10_integration.tests.count_helpers import (
    DOCS, NUMBERS, POINTS, CaseSite, at, digest,
)
from project10_integration.tests.real_helpers import store_seam
from project10_integration.tests.test_assignment_49 import (
    PIN, UNAPPROVED, Check, EveryPoint, case_of,
)

SLOTS = real_config.RealContainerView.__slots__


def other(n):
    return DOCS[4 if n != 4 else 12]


def put(name, value):
    """Change one field inside the view of the run. ``value`` gets the old value."""

    return lambda opened: setattr(opened.view, name, value(getattr(opened.view, name)))


def nested(opened):
    opened.view.index["sections"]["CountResult"]["owner"] = "P02"


def lookalike(opened):
    """The same values in an object of another type."""

    opened.view = types.SimpleNamespace(**{name: getattr(opened.view, name) for name in SLOTS})


def places(value, path=()):
    """Every place inside an index: ``(path, value)``."""

    yield path, value
    if type(value) is dict:
        for key, item in value.items():
            yield from places(item, path + (key,))
    elif type(value) is tuple:
        for number, item in enumerate(value):
            yield from places(item, path + (number,))


def changed_at(value, path, change):
    """A copy of the index with ``change`` applied at one place."""

    if not path:
        return change(value)
    if type(value) is dict:
        return {k: changed_at(v, path[1:], change) if k == path[0] else v for k, v in value.items()}
    return tuple(changed_at(v, path[1:], change) if i == path[0] else v for i, v in enumerate(value))


def wrong_values(value):
    """Changes of one value. Each differs in content, type, length, or order."""

    if type(value) is dict:
        yield lambda v: {**v, "extra": 1}
        yield lambda v: list(v.items())
        if value:
            yield lambda v: dict(list(v.items())[1:])
        if len(value) > 1:
            yield lambda v: dict(reversed(list(v.items())))
    elif type(value) is tuple:
        yield list
        yield lambda v: v + (None,)
    elif type(value) is bool:
        yield lambda v: not v
        yield int
    elif type(value) is int:
        yield lambda v: v + 1
        yield float
    else:
        yield lambda v: None
        yield lambda v: "%sx" % (v,)


class ChangedBinding(EveryPoint):
    """D49-01 and D49A-01 at every T13 point, for one case."""

    def view_fault(self, act):
        self.expect(act, "wrong container", UNAPPROVED, "view")

    def test_foreign_rule_bytes(self):
        self.view_fault(put("rule_bytes", lambda _old: other(self.n).rules))

    def test_rule_bytes_that_can_change(self):
        self.view_fault(put("rule_bytes", bytearray))

    def test_foreign_architecture_bytes(self):
        self.view_fault(put("architecture_bytes", lambda _old: other(self.n).architecture))

    def test_no_architecture_bytes(self):
        self.view_fault(put("architecture_bytes", lambda _old: None))

    def test_empty_index(self):
        self.view_fault(put("index", lambda _old: {}))

    def test_foreign_index(self):
        self.view_fault(put("index", lambda _old: other(self.n).view().index))

    def test_no_index(self):
        self.view_fault(put("index", lambda _old: None))

    def test_nested_index_change_in_place(self):
        self.view_fault(nested)

    def test_missing_field(self):
        self.view_fault(lambda opened: delattr(opened.view, "rule_bytes"))

    def test_no_view(self):
        self.view_fault(lambda opened: setattr(opened, "view", None))

    def test_lookalike_view(self):
        self.view_fault(lookalike)

    def test_malformed_request_bytes(self):
        for change in (lambda _old: None, lambda _old: "text", bytearray):
            self.expect(lambda opened: setattr(opened, "request_bytes", change(opened.request_bytes)),
                        PIN, PIN, None)

    def test_equivalent_views_complete(self):
        def rebuilt(opened):
            opened.view = DOCS[self.n].view()

        def copied(opened):
            opened.view.index = copy.deepcopy(opened.view.index)
        for act in (rebuilt, copied):
            for point in POINTS:
                with self.subTest(point=point, act=act.__name__), CaseSite(self.n) as site:
                    with at(point, act):
                        result = site.run("R03")
                    self.completed(result)
                    self.assertEqual((len(site.launches), site.entries()), (1, 2))
                    self.assertEqual(result.evidence["count_request_sha256"], digest(site.doc.request))

    def test_change_at_the_start_of_a_store(self):
        """STORE and its inspection use the private copy, so the commit stays verified."""

        for act in (put("rule_bytes", lambda _old: other(self.n).rules),
                    put("index", lambda _old: {}), nested):
            for side, launches, entries in (("input", 0, 1), ("output", 1, 2)):
                with self.subTest(side=side), CaseSite(self.n) as site:
                    held = []
                    real_open = real_count.open_real_configuration

                    def opening(config):
                        held.append(real_open(config))
                        return held[-1]

                    def stored(call, _kwargs):
                        act(held[-1])
                        return call()
                    with mock.patch.object(real_count, "open_real_configuration", opening), \
                            store_seam(side, stored):
                        result = self.refused(site.run("R03"), TrustRefusal, UNAPPROVED)
                    bound = result.evidence["bound_run"]
                    self.assertEqual(result.evidence["field"], "view")
                    self.assertEqual((len(site.launches), site.entries()), (launches, entries))
                    self.assertEqual(bound["pair"][0], entries)
                    self.assertEqual(bound["final"]["held_state"], "intact")
                    self.assertIsNotNone(bound["attempt"][side + "_instance_id"])
                    self.assertEqual(real_trust.read_anchor(site.anchor.as_posix()), bound["pair"])

    def test_an_earlier_failure_stays_first(self):
        foreign = other(self.n).rules

        def broken(site, part):
            def act(opened):
                opened.view.rule_bytes = foreign
                (site.anchor if part == "anchor" else site.executable).write_bytes(b"{}")
            return act
        for part, point, reason in (
            ("anchor", "after output STORE", "malformed anchor"),
            ("artifact", "after output STORE", "changed trusted artifact"),
            ("artifact", "before output STORE", "count case not approved"),
        ):
            with self.subTest(part=part, point=point), CaseSite(self.n) as site:
                with at(point, broken(site, part)):
                    result = self.refused(site.run("R03"), TrustRefusal, reason)
                final = result.evidence["bound_run"]["final"]
                if part == "artifact":
                    # The first refusal stays, and the later finding is recorded too.
                    self.assertNotEqual(final["installed_identity"], "intact")
        with self.subTest(part="no pair"), CaseSite(self.n) as site:
            site.anchor.write_bytes(b"{}")
            with at("before routing", put("rule_bytes", lambda _old: foreign)):
                result = self.refused(site.run("R03"), TrustRefusal, "malformed anchor")
            bound = result.evidence["bound_run"]
            self.assertIsNone(bound["pair"])
            self.assertEqual(bound["final"]["held_state"], "not-established")
            self.assertEqual((len(site.launches), site.entries()), (0, 0))

    def test_change_while_a_refused_report_is_encoded(self):
        """R49-3. The fault of the binding is returned, not the refused report."""

        for act, reason, field in (
            (put("architecture_bytes", lambda _old: other(self.n).architecture), UNAPPROVED, "view"),
            (nested, UNAPPROVED, "view"),
            (lambda opened: setattr(opened, "request_bytes", None), PIN, None),
        ):
            with self.subTest(reason=reason), CaseSite(self.n) as site:
                with mock.patch.object(real_count, "encode_report", return_value=None):
                    with at("during report encoding", act):
                        result = self.refused(site.run("R03"), TrustRefusal, reason)
                self.assertEqual(result.evidence.get("field"), field)
                self.assertEqual((len(site.launches), site.entries()), (1, 2))
                self.assertEqual(result.evidence["bound_run"]["replaced_result"]["schedule"], "completed")

    def test_every_single_change_of_the_view(self):
        """Every place of the index, every other field, and wrong types. No run."""

        with CaseSite(self.n) as site:
            opened = real_config.open_real_configuration(site.config())
        binding = real_trust.bind_run(opened)
        good = opened.view
        wanted = (UNAPPROVED, {"field": "view"})

        def view_with(**changes):
            view = DOCS[self.n].view()
            for name, value in changes.items():
                setattr(view, name, value)
            return view
        self.assertIsNone(real_trust.binding_problem(binding, opened))
        approved = good.index
        same = real_config._same_index
        self.assertTrue(same(approved, copy.deepcopy(approved)))
        count = 0
        for path, value in places(approved):
            for change in wrong_values(value):
                self.assertFalse(same(approved, changed_at(approved, path, change)), path)
                count += 1
        self.assertGreater(count, 500)
        # One place of each part of the index through the complete check.
        for key in approved:
            opened.view = view_with(index={**approved, key: None})
            self.assertEqual(real_trust.binding_problem(binding, opened), wanted, key)
        loop = {}
        loop["sections"] = loop
        for changes in (
            {"index": loop}, {"index": [approved]},
            # Equal for Python, but not the same order or type.
            {"index": dict(reversed(list(approved.items())))},
            {"index": changed_at(approved, ("columns", 0, "is_key"), int)}, {"ruleset_id": "p01.n2"}, {"ruleset_id": None},
            {"rules_sha256": good.architecture_sha256}, {"rules_sha256": good.rules_sha256.encode()},
            {"architecture_sha256": None}, {"rule_bytes": good.rule_bytes + b" "},
            {"rule_bytes": good.rule_bytes.decode()}, {"architecture_bytes": memoryview(good.architecture_bytes)},
            {"architecture_bytes": b""},
        ):
            opened.view = view_with(**changes)
            self.assertEqual(real_trust.binding_problem(binding, opened), wanted, list(changes))
        for view in ({}, "view", (), good.index, real_config.RealContainerView):
            opened.view = view
            self.assertEqual(real_trust.binding_problem(binding, opened), wanted, type(view))
        opened.view = good
        self.assertIsNone(real_trust.binding_problem(binding, opened))


class ChangedBindingN1(ChangedBinding, Check):
    n = 1


class ChangedBindingN4(ChangedBinding, Check):
    n = 4


class ChangedBindingN6(ChangedBinding, Check):
    n = 6


class ChangedBindingN12(ChangedBinding, Check):
    n = 12


class PrivateCopy(Check):
    def test_the_copy_shares_nothing_that_can_change(self):
        for n in NUMBERS:
            view = DOCS[n].view()
            private = real_config.approved_view(case_of(n), view)
            self.assertIsNot(private, view)
            self.assertEqual([getattr(private, name) for name in SLOTS],
                             [getattr(view, name) for name in SLOTS])
            view.index["sections"].clear()
            view.index["commands"]["count"].clear()
            self.assertIn("CountResult", private.index["sections"])
            self.assertTrue(private.index["commands"]["count"])
            self.assertIsNone(real_config.approved_view(case_of(n), view))

    def test_only_the_view_of_the_same_approved_case(self):
        for n in NUMBERS:
            view = DOCS[n].view()
            for m in NUMBERS:
                found = real_config.approved_view(case_of(m), view)
                self.assertEqual(found is not None, n == m)
            for case in (None, "n%d" % n, case_of(n)._replace(partitions=5)):
                self.assertIsNone(real_config.approved_view(case, view))
        self.refused(real_config.count_container_view(None, b"", b""),
                     ConfigurationRefusal, "wrong container")
        self.assertEqual(set(pins.CASE_NAMES), {"n%d" % n for n in NUMBERS})
