"""Assignments 65 and 66. The call record and the time limit are compared at every check.

Test groups C1 to C4 of p01_count_call_binding_design/TEST_PLAN.md, and groups G1
to G3 of p01_call_protection_design/TEST_PLAN.md. No test
launches the approved executable, and none is a proof. Every process is a
recorder.
"""

import types
import unittest
from unittest import mock

from machine_runner import CallerFault, Runner, call_digest, call_record
from machine_runner import core as runner_core

from project10_integration import (
    ConfigurationRefusal, MachineRun, TrustRefusal, real_config, real_count, real_pins as pins,
)
from project10_integration.tests.count_helpers import POINTS, at
from project10_integration.tests.describe_helpers import (
    UNEXPECTED_STARTS, call_like, guarded_process,
)
from project10_integration.tests.operation_helpers import ALL, CaseSite, command_of, scopes_of

# Assignment 66 gives every operation the same protection, so all ten cases are asked.
CASES = ALL
FIELDS = (
    "approved_root", "artifact_path", "artifact_version", "command", "component",
    "executable_path", "interface_version", "manifest_path", "manifest_sha256",
    "schema", "schema_version",
)
OPENING = "substituted call metadata"
CONTAINER = "wrong container"


def setUpModule():
    guard = mock.patch.object(runner_core, "run_process", guarded_process)
    guard.start()
    unittest.addModuleCleanup(guard.stop)


def tearDownModule():
    if UNEXPECTED_STARTS:
        raise AssertionError("process starts without a recorder: %r" % UNEXPECTED_STARTS)


class Text(str):
    pass


class Fields(dict):
    pass


def unapproved(name):
    return command_of(name) + " case not approved"


def wrong(field, fields, section):
    """A legal value of the field that is not the approved one."""

    return {
        "approved_root": section, "artifact_path": fields["artifact_path"] + "x",
        "artifact_version": "9.9.9", "component": "P02",
        "command": "describe" if fields["command"] != "describe" else "count",
        "executable_path": "_internal/part00.bin", "interface_version": "9.9.9",
        "manifest_path": fields["manifest_path"] + "x", "manifest_sha256": "0" * 64,
        "schema": "other", "schema_version": "9.9.9",
    }[field]


def inside(change):
    """A change inside the one record that the run and the configuration share."""

    return lambda opened: change(opened.call._fields)


def setter(name, value):
    return lambda opened: setattr(opened, name, value(opened))


def swapped(opened):
    opened.call = call_like(opened.call, command=wrong("command", opened.call._fields, ""))


def swapped_with_digest(opened):
    swapped(opened)
    opened.digest = call_digest(opened.call)


def lost_fields(call):
    object.__delattr__(call, "_fields")


def no_mapping(call):
    object.__setattr__(call, "_fields", None)


def subclass(call):
    object.__setattr__(call, "_fields", Fields(call._fields))


# label: (what happens to the opened run, field of the refusal)
FAULTS = {
    "exchanged": (swapped, "call"),
    "exchanged with its digest": (swapped_with_digest, "call"),
    "no call": (setter("call", lambda _o: None), "call"),
    "deleted call": (lambda opened: delattr(opened, "call"), "call"),
    "lookalike": (setter("call", lambda o: types.SimpleNamespace(
        _fields=dict(o.call._fields), **o.call._fields)), "call"),
    "other digest": (setter("digest", lambda _o: "0" * 64), "digest"),
    "no digest": (setter("digest", lambda _o: None), "digest"),
    "deleted digest": (lambda opened: delattr(opened, "digest"), "digest"),
    "digest of another type": (setter("digest", lambda o: Text(o.digest)), "digest"),
    "shared command changed": (
        inside(lambda f: f.update(command=wrong("command", f, ""))), "binding"),
    "shared field lost": (inside(lambda f: f.pop("command")), "binding"),
    "shared field none": (inside(lambda f: f.update(command=None)), "binding"),
    "shared extra field": (inside(lambda f: f.update(note="x")), "binding"),
    "shared fields lost": (lambda opened: lost_fields(opened.call), "binding"),
    "time limit in the configuration": (
        lambda opened: opened.config.update(timeout_ms=7999), "timeout_ms"),
    "time limit deleted from the configuration": (
        lambda opened: opened.config.pop("timeout_ms"), "timeout_ms"),
    "time limit of another type": (
        lambda opened: opened.config.update(timeout_ms=8000.0), "timeout_ms"),
    "configuration exchanged": (setter("config", lambda _o: None), "timeout_ms"),
    "held time limit": (setter("timeout_ms", lambda _o: 7999), "timeout_ms"),
    "held time limit deleted": (lambda opened: delattr(opened, "timeout_ms"), "timeout_ms"),
    "shared text subclass": (inside(lambda f: f.update(schema=Text(f["schema"]))), "binding"),
}


class Check(unittest.TestCase):
    def refused(self, result, kind, reason):
        self.assertIs(type(result), kind, repr(result) + repr(getattr(result, "evidence", "")))
        self.assertEqual(result.reason, reason)
        return result

    def untouched(self, site, act, reason):
        before, launches = site.tree(), len(site.launches)
        self.refused(act(), ConfigurationRefusal, reason)
        self.assertEqual((site.tree(), len(site.launches)), (before, launches))


class Opening(Check):
    """C1. A record that is wrong from the opening leaves nothing behind."""

    def factories(self, site):
        """label: a faulty record factory, given the correct fields."""

        section = site.section.as_posix()

        def with_value(field, value):
            return lambda fields: call_record(**{**fields, field: value(fields)})

        def spoiled(change):
            def made(fields):
                call = call_record(**fields)
                change(call)
                return call
            return made

        def raising(_fields):
            raise CallerFault("x")
        found = {"none": lambda _f: None, "dict": dict, "CallerFault": raising,
                 "lookalike": lambda f: types.SimpleNamespace(_fields=dict(f), **f),
                 "fields lost": spoiled(lost_fields), "no mapping": spoiled(no_mapping),
                 "dict subclass": spoiled(subclass),
                 "extra field": spoiled(lambda c: c._fields.update(note="x")),
                 "text subclass": spoiled(lambda c: c._fields.update(schema=Text(c.schema)))}
        for field in FIELDS:
            found["wrong " + field] = with_value(field, lambda f, n=field: wrong(n, f, section))
            found["missing " + field] = spoiled(lambda c, n=field: c._fields.pop(n))
            found["none in " + field] = spoiled(lambda c, n=field: c._fields.update({n: None}))
            found["bytes in " + field] = spoiled(
                lambda c, n=field: c._fields.update({n: c._fields[n].encode()}))
        return found

    def test_every_wrong_record(self):
        for name in CASES:
            with CaseSite(name) as site:
                for label, make in self.factories(site).items():
                    with self.subTest(case=name, fault=label), mock.patch.object(
                            real_config, "call_record", lambda **fields: make(fields)):
                        self.untouched(site, site.run, OPENING)

    def test_a_programming_error_is_not_hidden(self):
        for name in CASES:
            with self.subTest(case=name), CaseSite(name) as site, mock.patch.object(
                    real_config, "call_record", side_effect=KeyError("x")):
                with self.assertRaises(KeyError):
                    site.run()

    def test_a_record_lost_before_the_run_is_bound(self):
        for name in CASES:
            for label, (act, _field) in FAULTS.items():
                real_bind = real_count.bind_run

                def bind(opened):
                    act(opened)
                    return real_bind(opened)
                with self.subTest(case=name, fault=label), CaseSite(name) as site, \
                        mock.patch.object(real_count, "bind_run", bind):
                    self.untouched(site, site.run, CONTAINER)

    def test_another_root_with_a_correct_digest(self):
        """The bound record agrees with itself, and only the work root tells."""

        for name in CASES:
            real_bind = real_count.bind_run
            with self.subTest(case=name), CaseSite(name) as site:
                def bind(opened):
                    old, new = opened.call.approved_root, site.section.as_posix()
                    opened.call = call_like(opened.call, **{
                        field: opened.call._fields[field].replace(old, new, 1)
                        for field in ("approved_root", "artifact_path", "manifest_path")})
                    opened.digest = call_digest(opened.call)
                    return real_bind(opened)
                with mock.patch.object(real_count, "bind_run", bind):
                    self.untouched(site, site.run, CONTAINER)


class DuringTheRun:
    """C2 and C3. One fault at each of the eleven points of a run, for one case."""

    name = None

    def scope(self, name, number):
        return scopes_of(name)[number % 2]

    def test_every_fault_at_every_point(self):
        name, turn = self.name, CASES.index(self.name)
        for number, (label, (act, field)) in enumerate(FAULTS.items()):
            for step, (point, (launches, entries)) in enumerate(POINTS.items()):
                # Every fault meets every point in half of the cases.
                if (turn + number + step) % 2:
                    continue
                with self.subTest(fault=label, point=point), CaseSite(name) as site:
                    with at(point, act):
                        result = site.run(self.scope(name, turn // 2 + step))
                    self.judge(site, name, result, point, field, launches, entries)

    def judge(self, site, name, result, point, field, launches, entries):
        self.assertEqual([argv[0] for argv, _body, _time in site.argv],
                         [command_of(name)] * launches)
        if point == "before plan binding":
            self.refused(result, ConfigurationRefusal, CONTAINER)
            self.assertEqual((site.files(), site.runs()), ({}, []))
            return
        self.refused(result, TrustRefusal, unapproved(name))
        bound = result.evidence["bound_run"]
        self.assertEqual(result.evidence["field"], field)
        self.assertEqual((site.entries(), bound["pair"][0]), (entries, entries))
        # The final check has already passed at the last two points.
        late = point in ("during the final check", "during report encoding")
        self.assertEqual(bound["final"], {
            "installed_identity": "not-checked" if field == "binding" and not late else "intact",
            "held_state": "intact"})
        self.assertEqual(bound["attempt"]["launch_observed"], "yes" if launches else "no")

    def test_equal_copies_complete(self):
        def equal(opened):
            opened.call = call_like(opened.call)
            opened.digest = "".join(list(opened.digest))
        for number, point in enumerate(POINTS):
            with self.subTest(point=point), CaseSite(self.name) as site, at(point, equal):
                result = site.run(self.scope(self.name, number))
                self.assertIs(type(result), MachineRun, repr(result))
                self.assertEqual((len(site.launches), site.entries()), (1, 2))


class InsideTheInstalledCheck:
    """C3a and C4. The record is changed directly after the runner has verified it.

    Verification 1 is that of the opening, 2 that before prepare, 3 the final one.
    """

    name = None

    def run_with(self, site, when, act, damage=False):
        count, folders = [0], []
        verify, members = Runner.verify_artifact, real_config._membership

        def verifying(runner, call):
            count[0] += 1
            if damage and count[0] == when:
                site.executable.write_bytes(b"damaged")
            found = verify(runner, call)
            if count[0] == when:
                act(call)
            return found

        def reading(root):
            folders.append(root)
            return members(root)
        with mock.patch.object(Runner, "verify_artifact", verifying), \
                mock.patch.object(real_config, "_membership", reading):
            result = site.run()
        self.assertLessEqual(set(folders), {site.version.as_posix()})
        return result

    CHANGES = {
        **{"missing " + n: lambda c, n=n: c._fields.pop(n) for n in FIELDS},
        **{"none in " + n: lambda c, n=n: c._fields.update({n: None}) for n in FIELDS},
        **{"wrong " + n: lambda c, n=n: c._fields.update({n: wrong(n, c._fields, "C:/x")})
           for n in FIELDS},
        "extra field": lambda c: c._fields.update(note="x"),
        "fields lost": lost_fields, "no mapping": no_mapping, "dict subclass": subclass,
    }

    def test_every_change_at_every_verification(self):
        name, turn = self.name, CASES.index(self.name)
        for number, (label, act) in enumerate(self.CHANGES.items()):
            for when in (1, 2, 3):
                if (turn + number + when) % 2:
                    continue
                with self.subTest(change=label, verification=when), CaseSite(name) as site:
                    before = site.tree()
                    result = self.run_with(site, when, act)
                    if when == 1:
                        self.refused(result, ConfigurationRefusal, OPENING)
                        self.assertEqual((site.tree(), site.launches), (before, []))
                        continue
                    self.refused(result, TrustRefusal, unapproved(name))
                    self.assertEqual(result.evidence["field"], "binding")
                    self.assertEqual((len(site.launches), site.entries()),
                                     ((0, 1), (1, 2))[when - 2])
                    if when == 3:
                        self.assertEqual(
                            result.evidence["bound_run"]["final"]["installed_identity"],
                            "not-checked")

    def test_damage_comes_first(self):
        act = self.CHANGES["missing artifact_path"]
        for when in (1, 2, 3):
            with self.subTest(verification=when), CaseSite(self.name) as site:
                result = self.run_with(site, when, act, damage=True)
                if when == 1:
                    self.refused(result, ConfigurationRefusal, "artifact not approved")
                else:
                    self.refused(result, TrustRefusal, "changed trusted artifact")


def _each_case():
    """One class for each case, so that the slow groups can run beside each other."""

    for base in (DuringTheRun, InsideTheInstalledCheck):
        for name in CASES:
            title = base.__name__ + "_" + name
            globals()[title] = type(title, (base, Check), {"name": name, "__module__": __name__})


_each_case()


class RunnerRecords(Check):
    """G2 and G3. What the runner holds is never the record that the run trusts."""

    def test_the_runner_never_gets_the_trusted_record(self):
        for name in CASES:
            opened, given = [], []
            real_open = real_count.open_real_configuration

            def opening(config):
                # Nothing seen by the spy is thrown away, also not at the opening. D66-03.
                opened.append(real_open(config))
                return opened[-1]
            verify, prepare = Runner.verify_artifact, Runner.prepare

            def verifying(runner, call):
                given.append(call)
                return verify(runner, call)

            def preparing(runner, call, *rest):
                given.append(call)
                return prepare(runner, call, *rest)
            with self.subTest(case=name), CaseSite(name) as site, \
                    mock.patch.object(real_count, "open_real_configuration", opening), \
                    mock.patch.object(Runner, "verify_artifact", verifying), \
                    mock.patch.object(Runner, "prepare", preparing):
                self.assertIs(type(site.run()), MachineRun)
                self.assertEqual(len(given), 4)
                records = given + [opened[0].call]
                for number, one in enumerate(records):
                    self.assertEqual(one._fields, opened[0].call._fields)
                    for two in records[number + 1:]:
                        self.assertIsNot(one, two)
                        self.assertIsNot(one._fields, two._fields)

    def judged(self, name, site, result, launches):
        """The process that was requested had the approved command and program."""

        self.refused(result, TrustRefusal, unapproved(name))
        self.assertEqual(result.evidence["field"], "binding")
        self.assertEqual([argv[0] for argv, _body, _time in site.argv],
                         [command_of(name)] * launches)
        self.assertEqual(site.launches, [site.executable.as_posix()] * launches)

    def test_the_trusted_record_changes_before_the_runner_uses_it(self):
        """The former limit L1. No wrong command is requested."""

        for name in CASES:
            for method, launches in (("prepare", 0), ("execute", 1)):
                real, held = getattr(Runner, method), []
                real_open = real_count.open_real_configuration

                def opening(config):
                    held.append(real_open(config))
                    return held[-1]

                def late(runner, *arguments):
                    fields = held[-1].call._fields
                    fields.update(command=wrong("command", fields, ""),
                                  executable_path="_internal/part00.bin")
                    return real(runner, *arguments)
                with self.subTest(case=name, method=method), CaseSite(name) as site, \
                        mock.patch.object(real_count, "open_real_configuration", opening), \
                        mock.patch.object(Runner, method, late):
                    self.judged(name, site, site.run(), launches)

    def test_the_trusted_record_changes_while_the_runner_works(self):
        """The former limit L4. The record is emptied inside each of its reads."""

        for name in CASES:
            for when in range(1, 5):
                held, count = [], [0]
                real_open, ordinary = real_count.open_real_configuration, runner_core.read_ordinary

                def opening(config):
                    held.append(real_open(config))
                    return held[-1]

                def reading(*arguments):
                    found = ordinary(*arguments)
                    count[0] += bool(held)
                    if held and count[0] == when:
                        held[-1].call._fields.clear()
                    return found
                with self.subTest(case=name, read=when), CaseSite(name) as site, \
                        mock.patch.object(real_count, "open_real_configuration", opening), \
                        mock.patch.object(runner_core, "read_ordinary", reading):
                    result = site.run()
                    self.assertGreaterEqual(count[0], when)
                    self.judged(name, site, result, 0 if when < 3 else 1)

    def test_the_record_of_the_runner_is_checked_before_a_process(self):
        for name in CASES:
            prepare = Runner.prepare

            def spoiling(runner, call, *rest):
                prepared = prepare(runner, call, *rest)
                call._fields["command"] = wrong("command", call._fields, "")
                return prepared
            with self.subTest(case=name), CaseSite(name) as site, \
                    mock.patch.object(Runner, "prepare", spoiling):
                result = site.run()
                self.judged(name, site, result, 0)
                # Refused by the first check after prepare, before the run id is accepted.
                attempt = result.evidence["bound_run"]["attempt"]
                self.assertEqual((attempt["prepare"], attempt["run_id"]), ("sealed", None))


class TimeLimit(Check):
    """G1. One number for the invocation, the comparison, and the evidence."""

    def test_the_admitted_number_is_used_everywhere(self):
        for name in CASES:
            for limit in (1, 8000, 86400000):
                with self.subTest(case=name, limit=limit), CaseSite(name) as site:
                    result = site.run(timeout_ms=limit)
                    self.assertIs(type(result), MachineRun, repr(result))
                    self.assertEqual((site.argv[0][2], result.evidence["timeout_ms"]),
                                     (limit, limit))

    def test_a_change_after_the_last_check_is_not_reported(self):
        """Limit L2. The evidence names the number that was used."""

        for name in CASES:
            real, count = real_count.run_refusal, [0]

            def last(state, opened, *rest):
                found = real(state, opened, *rest)
                count[0] += 1
                if count[0] == 9:
                    opened.config["timeout_ms"] = 7999
                    opened.digest = "0" * 64
                return found
            with self.subTest(case=name), CaseSite(name) as site, \
                    mock.patch.object(real_count, "run_refusal", last):
                result = site.run()
                self.assertEqual(count[0], 9)
                self.assertEqual(result.evidence["timeout_ms"], 8000)
                self.assertNotEqual(result.evidence["call_digest"], "0" * 64)


class Constants(Check):
    def test_the_expected_record_is_the_opened_one(self):
        for name in CASES:
            with self.subTest(case=name), CaseSite(name) as site:
                opened = real_config.open_real_configuration(site.config())
                self.assertEqual(opened.call._fields["command"], command_of(name))
                self.assertEqual(set(opened.call._fields), set(FIELDS))
                self.assertEqual(opened.call.manifest_sha256, pins.MANIFEST_SHA256)


if __name__ == "__main__":
    unittest.main()
