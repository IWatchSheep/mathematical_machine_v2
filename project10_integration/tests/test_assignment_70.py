"""Assignment 70. The corrections of D66-01 to D66-03, D68-01, D68-02, and O68-01.

Test groups S1 to S6 of p10_correction_design/TEST_PLAN.md. No test launches the
approved executable, and none is a proof.
"""

import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from machine_runner import Runner, call_digest
from machine_runner import core as runner_core

from project10_integration import (
    command, real_config, real_count, real_pins as pins, real_trust, verification,
)
from project10_integration.records import ConfigurationRefusal, InputRejection, MachineRun, TrustRefusal
from project10_integration.tests.describe_helpers import UNEXPECTED_STARTS, guarded_process
from project10_integration.tests.operation_helpers import (
    ALL, CaseSite, case_keys, case_of, command_of, scopes_of,
)
from project10_integration.tests.test_assignment_68 import REQUESTS, CommandSite
from project10_integration.tests.helpers import ROOT

# Another approved case of the same operation, where there is one.
SIBLING = {"n1": "n4", "n4": "n6", "n6": "n12", "n12": "n1", "n4_cut2": "comp_31",
           "comp_31": "n4_cut2", "equal_n6": "equal_n4_d3", "equal_n4_d3": "equal_n6"}


def setUpModule():
    guard = mock.patch.object(runner_core, "run_process", guarded_process)
    guard.start()
    unittest.addModuleCleanup(guard.stop)


def tearDownModule():
    if UNEXPECTED_STARTS:
        raise AssertionError("process starts without a recorder: %r" % UNEXPECTED_STARTS)


def become(opened, other):
    """The opened run taken over by another approved case, with all that belongs to it."""

    case = case_of(other)
    keys = case_keys(other)
    opened.case = case
    opened.view = real_config.count_container_view(
        case, keys[case.rule_key], keys[case.architecture_key])
    opened.request_bytes = command.request_files()[other].read_bytes()


class EachCase:
    """A mixin. One class for each case, so that they can run beside each other."""

    name = None

    def refused(self, result, kind, reason, site, entries=0, launches=0):
        self.assertIs(type(result), kind, getattr(result, "reason", None))
        if reason is not None:
            self.assertEqual(result.reason, reason)
        self.assertEqual((site.entries(), len(site.launches)), (entries, launches))


class Identity(EachCase):
    """S1. D66-01."""

    def exchanged(self, act, at, scope):
        """A run in which ``act`` changes the opened run and the configuration together."""

        with CaseSite(self.name) as site:
            if at == "bind_run":
                real = real_count.bind_run

                def replaced(opened):
                    act(opened, opened.config)
                    return real(opened)
            else:
                real = real_count.open_real_configuration

                def replaced(config):
                    opened = real(config)
                    act(opened, config)
                    return opened
            before = site.files()
            with mock.patch.object(real_count, at, replaced):
                result = site.run(scope, timeout_ms=8000)
            return site, result, site.files() == before

    def test_the_time_limit(self):
        def limit(value):
            def act(opened, config):
                opened.timeout_ms = config["timeout_ms"] = value
            return act

        def gone(opened, config):
            del opened.timeout_ms, config["timeout_ms"]
        acts = [limit(value) for value in (7999, 8001, "8000", True, 8000.0, None)] + [gone]
        for number, act in enumerate(acts):
            for at in ("bind_run", "open_real_configuration"):
                scope = scopes_of(self.name)[number % 2]
                with self.subTest(act=number, at=at, scope=scope):
                    site, result, same = self.exchanged(act, at, scope)
                    self.refused(result, ConfigurationRefusal, "wrong container", site)
                    self.assertTrue(same)

    def test_an_exact_copy_is_no_exchange(self):
        def act(opened, config):
            opened.timeout_ms = config["timeout_ms"] = int("8000")
            config["section_root"] = "".join(list(config["section_root"]))
        for scope in scopes_of(self.name):
            site, result, _same = self.exchanged(act, "bind_run", scope)
            self.assertIs(type(result), MachineRun)
            self.assertEqual(result.evidence["timeout_ms"], 8000)
            self.assertEqual([args[2] for args in site.argv], [8000])

    def test_the_places(self):
        other = (Path(tempfile.gettempdir()) / "other-place").as_posix()
        for change in ({"section_root": other}, {"anchor_path": other}, {"work_root": other},
                       {"trusted_seq": 1, "trusted_head": "0" * 64}):
            with self.subTest(change=sorted(change)):
                site, result, same = self.exchanged(
                    lambda opened, config: config.update(change), "bind_run", scopes_of(self.name)[1])
                self.refused(result, ConfigurationRefusal, "wrong container", site)
                self.assertTrue(same)

    def test_another_case(self):
        others = [SIBLING[self.name]] if self.name in SIBLING else []
        others.append("refine_n4" if command_of(self.name) != "refine" else "n4")
        for other in others:
            same_operation = command_of(other) == command_of(self.name)
            for at in ("bind_run", "open_real_configuration"):
                with self.subTest(other=other, at=at):
                    site, result, same = self.exchanged(
                        lambda opened, _config: become(opened, other), at, scopes_of(self.name)[1])
                    kind, reason = ConfigurationRefusal, "operation selection mismatch"
                    if same_operation:
                        reason = pins.operation_of(case_of(self.name)).reason_pin
                    elif at == "bind_run":
                        # The accepted check of the request comes first.
                        kind, reason = InputRejection, "bound request identity not approved"
                    self.refused(result, kind, reason, site)
                    self.assertTrue(same)


class LateChanges(EachCase):
    """S2. D66-02."""

    def acts(self):
        other = case_of(SIBLING.get(self.name, "n4" if self.name != "n4" else "n1"))

        def held(change):
            def act(state):
                state._binding = change(state._binding)
            return act
        return {
            "request digest": held(lambda b: b._replace(request_sha256="0" * 64)),
            "case": held(lambda b: b._replace(case=other)),
            "case and digest": held(lambda b: b._replace(case=other, request_sha256=other.request_sha256)),
            "no case": held(lambda b: b._replace(case=None)),
            "no binding": held(lambda b: None),
            "foreign binding": held(lambda b: object()),
            "limit": held(lambda b: b._replace(timeout_ms=7999)),
            "digest": held(lambda b: b._replace(call_digest="0" * 64)),
        }

    def run_with(self, number, act, before, scope):
        """``act`` directly before or directly after the binding check ``number``."""

        calls, attempts = [], []
        real, new = real_count.run_refusal, real_count.new_attempt

        def checking(state, opened, *rest):
            calls.append(1)
            if before and len(calls) == number:
                act(state)
            found = real(state, opened, *rest)
            if not before and len(calls) == number:
                act(state)
                if number == 9:
                    state.pair = (0, "")
                    attempts[0].clear()
            return found

        def attempting(row):
            attempts.append(new(row))
            return attempts[-1]
        with CaseSite(self.name) as site, mock.patch.object(real_count, "run_refusal", checking), \
                mock.patch.object(real_count, "new_attempt", attempting):
            result = site.run(scope)
            if type(result) is MachineRun:
                # The digest covers the work root, which is another one in every site.
                approved = call_digest(real_config.private_call(
                    pins.operation_of(case_of(self.name)), site.work.as_posix()))
                self.assertEqual(result.evidence["call_digest"], approved)
                held = json.loads(site.anchor.read_bytes())
                self.assertEqual((held["seq"], held["head"]), (2, result.evidence["head"]))
            return site.entries(), len(site.launches), result, len(calls)

    def plain(self, evidence):
        """Without what is new in every run."""

        [attempt] = evidence["attempts"]
        random = ("run_id", "allocated_run_id", "input_instance_id", "output_instance_id",
                  "input_head", "output_head")
        claims = {k: {**v, "head": len(v["head"])} for k, v in attempt.items() if k.endswith("_claim")}
        return ({k: v for k, v in evidence.items() if k not in ("head", "call_digest", "attempts")},
                {**{k: (len(v) if k in random else v) for k, v in attempt.items()}, **claims})

    def test_after_the_last_check(self):
        for scope in scopes_of(self.name):
            entries, launches, usual, checks = self.run_with(99, None, True, scope)
            self.assertEqual((entries, launches, checks), (2, 1, 9))
            for title, act in self.acts().items():
                with self.subTest(act=title, scope=scope):
                    entries, launches, result, checks = self.run_with(9, act, False, scope)
                    self.assertEqual((type(result), entries, launches, checks), (MachineRun, 2, 1, 9))
                    self.assertEqual(self.plain(result.evidence), self.plain(usual.evidence))
                    self.assertEqual(
                        result.evidence[pins.operation_of(case_of(self.name)).evidence_key],
                        case_of(self.name).request_sha256)
                    run = result.evidence["attempts"][0]["run_id"].encode()
                    old = usual.evidence["attempts"][0]["run_id"].encode()
                    self.assertEqual(result.report_bytes, usual.report_bytes.replace(old, run))

    def test_before_a_check_and_between_two(self):
        acts = list(self.acts().items())
        for number in range(1, 10):
            for step, before in enumerate((True, False)):
                if number == 9 and not before:
                    continue
                # The removal of the whole binding every time, and two others in turn.
                chosen = {acts[(number + step + more) % len(acts)][0] for more in (0, 3)} | {"no binding"}
                for title, act in ((title, act) for title, act in acts if title in chosen):
                    with self.subTest(check=number, before=before, act=title):
                        _entries, launches, result, _checks = self.run_with(
                            number, act, before, scopes_of(self.name)[number % 2])
                        self.assertIs(type(result), TrustRefusal)
                        # The fifth check stands directly before the one process.
                        self.assertEqual(launches, int((number, not before) >= (5, True)))


class OpeningRecords(EachCase):
    """S3. D66-03."""

    def opening(self, spoil, findings=(), damage=False):
        made, real_call, verify = [], real_config.private_call, Runner.verify_artifact

        def making(*arguments):
            made.append(real_call(*arguments))
            return made[-1]

        def verifying(runner, call):
            self.assertIsNot(call, made[0])
            self.assertIsNot(call._fields, made[0]._fields)
            found = verify(runner, call)
            if spoil is not None:
                spoil(made[0] if spoil is not self.runners else call)
            if spoil is self.runners:
                call._fields["command"] = "other"
            return tuple(found) + tuple(findings)
        with CaseSite(self.name) as site, mock.patch.object(real_config, "private_call", making), \
                mock.patch.object(Runner, "verify_artifact", verifying):
            if damage:
                (site.executable.parent / "extra.bin").write_bytes(b"x")
            result = site.run()
            self.assertEqual((site.entries(), site.launches) if spoil or damage else None,
                             (0, []) if spoil or damage else None)
            return result

    @staticmethod
    def runners(_call):
        """A mark: the record that the runner has is spoiled."""

    def test_the_kept_record_is_not_the_one_of_the_runner(self):
        self.assertIs(type(self.opening(None)), MachineRun)

    def test_first_reasons(self):
        acts = {
            "kept emptied": lambda call: call._fields.clear(),
            "kept command": lambda call: call._fields.update(command="other"),
            "runner's": self.runners,
        }
        for title, spoil in acts.items():
            with self.subTest(act=title):
                result = self.opening(spoil)
                self.assertEqual((type(result), result.reason),
                                 (ConfigurationRefusal, "substituted call metadata"))
                # A finding of the runner stays the first reason.
                result = self.opening(spoil, findings=("a finding",))
                self.assertEqual((type(result), result.reason),
                                 (ConfigurationRefusal, "artifact not approved"))

    def test_each_record_is_compared_before_it_is_used(self):
        real = real_config.private_call
        for number in (1, 2):
            made = []

            def making(*arguments):
                made.append(real(*arguments))
                if len(made) == number:
                    made[-1]._fields["manifest_sha256"] = "0" * 64
                return made[-1]
            with self.subTest(record=number), CaseSite(self.name) as site, \
                    mock.patch.object(real_config, "private_call", making), \
                    mock.patch.object(Runner, "verify_artifact", side_effect=AssertionError("used")):
                self.refused(site.run(), ConfigurationRefusal, "substituted call metadata", site)


class HeldValues(unittest.TestCase):
    """S2. The state compares each held value by itself, also when the opened run agrees."""

    def test_each_value(self):
        for name in ("n4", "comp_31", "equal_n6"):
            with CaseSite(name) as site:
                opened = real_config.open_real_configuration(site.config())
                binding = real_trust.bind_run(opened)
                state = real_trust.RunState(site.section.as_posix(), site.anchor.as_posix(), binding)
                self.assertTrue(state.unchanged)
                for change in ({"request_sha256": "0" * 64}, {"case": case_of(SIBLING[name])},
                               {"timeout_ms": binding.timeout_ms + 1}, {"call_digest": "0" * 64}):
                    with self.subTest(case=name, change=sorted(change)):
                        state._binding = binding._replace(**change)
                        self.assertFalse(state.unchanged)
                for other in (None, tuple(binding), object()):
                    state._binding = other
                    self.assertFalse(state.unchanged)
                state._binding = binding
                self.assertTrue(state.unchanged)


class IdentityValues(unittest.TestCase):
    """S1. Each comparison with the admitted identity by itself."""

    def test_each_value(self):
        for name in ("n4", "comp_31", "equal_n6"):
            with CaseSite(name) as site:
                config = site.config()
                identity = real_trust.admitted_identity(config)
                opened = real_config.open_real_configuration(config)
                binding = real_trust.bind_run(opened)
                problem, pin = real_trust.identity_problem, pins.operation_of(case_of(name)).reason_pin
                self.assertIsNone(problem(identity, binding, config))
                for change, reason in (
                        ({"case": case_of(SIBLING[name])}, pin), ({"request_sha256": "0" * 64}, pin),
                        ({"timeout_ms": binding.timeout_ms + 1}, "wrong container"),
                        ({"timeout_ms": float(binding.timeout_ms)}, "wrong container"),
                        ({"call_digest": "0" * 64}, "wrong container")):
                    with self.subTest(case=name, change=sorted(change)):
                        self.assertEqual(problem(identity, binding._replace(**change), config), reason)
                for change in ({"timeout_ms": 1}, {"section_root": "x"}, {"anchor_path": "x"},
                               {"work_root": "x"}, {"trusted_seq": 1, "trusted_head": "x"}):
                    self.assertEqual(problem(identity, binding, {**config, **change}), "wrong container")
                self.assertEqual(problem(None, binding, config), "wrong container")

    def test_no_identity_from_a_refused_configuration(self):
        with CaseSite("n4") as site:
            for config in (None, {}, {**site.config(), "more": 1}, site.config(timeout_ms="1")):
                self.assertIsNone(real_trust.admitted_identity(config))


class KeptRecord(unittest.TestCase):
    """S3. The accepted order of reasons when several things are wrong at once."""

    def test_a_changed_record_comes_before_the_version_folder(self):
        made, real_call, verify = [], real_config.private_call, Runner.verify_artifact

        def making(*arguments):
            made.append(real_call(*arguments))
            return made[-1]

        def verifying(runner, call):
            made[0]._fields.clear()
            return verify(runner, call)
        for both in (True, False):
            made.clear()
            with self.subTest(record=both), CaseSite("n4") as site, \
                    mock.patch.object(real_config, "private_call", making), \
                    mock.patch.object(real_config, "version_folder_problem", return_value="membership"):
                with mock.patch.object(Runner, "verify_artifact", verifying if both else verify):
                    result = site.run()
                self.assertEqual(result.reason, "substituted call metadata" if both else "artifact not approved")


def _each_case():
    for base in (Identity, LateChanges, OpeningRecords):
        for name in ALL:
            title = base.__name__ + "_" + name
            globals()[title] = type(title, (base, unittest.TestCase),
                                    {"name": name, "__module__": __name__})


_each_case()


def link_folder(target, link):
    if os.name == "nt":
        import _winapi
        _winapi.CreateJunction(str(target), str(link))
    else:
        os.symlink(target, link, target_is_directory=True)


class Folders(unittest.TestCase):
    """S4. D68-01."""

    def nothing_written(self, place, folder, request=True, document=None):
        if request and not (folder / "input.json").exists():
            (folder / "input.json").write_bytes(REQUESTS["R03"])
        place.config.write_bytes(json.dumps(place.document if document is None else document).encode())
        before = place.site.tree()
        self.assertEqual(place.run(folder=folder, document=document), 1)
        # The configuration was written again by the helper, with the same bytes.
        tree = place.site.tree()
        self.assertEqual(set(tree), set(before))
        self.assertEqual({k: v[2] for k, v in tree.items()}, {k: v[2] for k, v in before.items()})
        self.assertEqual(place.site.launches, [])
        self.assertIn("Nothing was written", place.errors)

    def test_protected_places(self):
        def reserved(place):
            folder = place.site.base / "reserved"
            folder.mkdir()
            place.document["reserved_roots"] = [folder.as_posix()]
            return folder
        places = {
            "program folder": lambda p: p.site.executable.parent,
            "version folder": lambda p: p.site.executable.parent.parent,
            "work root": lambda p: p.site.work,
            "section root": lambda p: p.site.section,
            "store folder": lambda p: p.site.section.parent,
            "reserved root": reserved,
            "configuration": lambda p: p.config.parent,
            "around everything": lambda p: p.site.base,
        }
        for title, find in places.items():
            for below in (False, True):
                for request in (False, True):
                    if title == "around everything" and below:
                        continue
                    with self.subTest(place=title, below=below, request=request), CommandSite("n4") as place:
                        folder = find(place)
                        if below:
                            folder = folder / "request-below"
                            folder.mkdir()
                        self.nothing_written(place, folder, request)

    def test_every_case_and_the_program_folder(self):
        for name in ALL:
            with self.subTest(case=name), CommandSite(name) as place:
                self.nothing_written(place, place.site.executable.parent, False)

    def test_a_configuration_below_the_request(self):
        with CommandSite("n4") as place:
            nested = place.folder / "nested"
            nested.mkdir()
            place.config = nested / "operator.json"
            self.nothing_written(place, place.folder)

    def test_links_and_spellings(self):
        with CommandSite("n4") as place:
            link = place.site.base / "linked"
            link_folder(place.folder, link)
            self.nothing_written(place, link)
        with CommandSite("n4") as place:
            link = place.site.base / "linked"
            link_folder(place.site.executable.parent, link)
            self.nothing_written(place, link, False)
        if os.name == "nt":
            with CommandSite("n4") as place:
                folder = place.site.executable.parent
                self.nothing_written(place, folder.parent / folder.name.upper(), False)

    def test_places_that_cannot_be_judged(self):
        with CommandSite("n4") as place:
            link = place.site.base / "linked"
            link_folder(place.site.section, link)
            self.nothing_written(place, place.folder, True, {**place.document, "section_root": link.as_posix()})
        for change in ({"anchor_path": "x"}, {"reserved_roots": ["../x"]}, {"work_root": ""}):
            with self.subTest(change=change), CommandSite("n4") as place:
                self.nothing_written(place, place.folder, True, {**place.document, **change})

    def test_marks_of_a_store_or_a_program(self):
        """Without a case the configuration does not name the program."""

        with CommandSite(None) as place:
            self.nothing_written(place, place.site.executable.parent, False)
            below = place.site.executable.parent.parent / "request"
            below.mkdir()
            self.nothing_written(place, below)
        for mark in ("ledger", "sections"):
            with self.subTest(mark=mark), CommandSite("n4") as place:
                store = place.site.base / "another"
                (store / mark).mkdir(parents=True)
                (store / "request").mkdir()
                self.nothing_written(place, store / "request")

    def test_the_source_of_the_program(self):
        """Asked without a run. Nothing is created in the repository."""

        with CommandSite("n4") as place:
            place.config.write_bytes(b"{}")
            for part in ("", "/machine_runner", "/project10_integration", "/project10_integration/tests"):
                self.assertEqual(
                    command.unsafe_folder(Path(ROOT).as_posix() + part, place.config.as_posix(), place.document),
                    "it is not separate from a protected place")
            self.assertIsNone(command.unsafe_folder(
                place.folder.as_posix(), place.config.as_posix(), place.document))

    def test_a_folder_with_something_in_it(self):
        for name in ("notes.txt", "output.json", "evidence.json"):
            with self.subTest(name=name), CommandSite("n4") as place:
                (place.folder / name).write_bytes(b"mine")
                self.nothing_written(place, place.folder)

    def test_a_safe_folder(self):
        with CommandSite("n4") as place:
            self.assertEqual(place.run(), 2)
            self.assertEqual(place.names(), ["output.json", "problems.csv"])
        with CommandSite("n4") as place:
            self.assertEqual(place.run(REQUESTS["R03"]), 0, place.errors)
            self.assertEqual(place.names(), ["evidence.json", "input.json", "output.json"])

    def during(self, act):
        """``act`` happens while the coordinator runs."""

        place = CommandSite("n4")
        self.addCleanup(place.site.close)
        real = command.run_machine

        def running(*arguments):
            result = real(*arguments)
            act(place)
            return result
        with mock.patch.object(command, "run_machine", running):
            self.assertEqual(place.run(REQUESTS["R03"]), 1)
        # The store keeps what was accepted. Only the answer could not be given.
        self.assertEqual((place.site.entries(), len(place.site.launches)), (2, 1))
        return place

    def test_a_name_that_appears_is_not_replaced(self):
        for name in ("output.json", "output.json.partial", "evidence.json"):
            with self.subTest(name=name):
                place = self.during(lambda p: (p.folder / name).write_bytes(b"mine"))
                self.assertEqual((place.folder / name).read_bytes(), b"mine")
                if name != "output.json":
                    self.assertNotIn("output.json", place.names())

    def test_a_folder_that_is_exchanged(self):
        def exchange(place):
            place.folder.rename(place.site.base / "moved")
            place.folder.mkdir()
        place = self.during(exchange)
        self.assertEqual(place.names(), [])
        self.assertEqual([p.name for p in (place.site.base / "moved").iterdir()], ["input.json"])

    def test_the_last_step_never_replaces(self):
        """Also the way that is used outside Windows, and when the name appears last."""

        with tempfile.TemporaryDirectory() as temp:
            one, two = Path(temp) / "one", Path(temp) / "two"
            one.write_bytes(b"new")
            command._link_name(str(one), str(two))
            self.assertEqual((two.read_bytes(), one.exists()), (b"new", False))
            one.write_bytes(b"newer")
            with self.assertRaises(OSError):
                command._link_name(str(one), str(two))
            self.assertEqual(two.read_bytes(), b"new")
        with CommandSite("n4") as place:
            folder = command._Folder(place.folder.as_posix())
            final, real = place.folder / "output.json", os.path.lexists

            def appearing(path):
                """The name is free when it is asked for, and taken a moment later."""

                found = real(path)
                if Path(path) == final and not found:
                    final.write_bytes(b"mine")
                return found
            with mock.patch.object(command.os.path, "lexists", appearing):
                self.assertFalse(folder.publish(b"new"))
            self.assertEqual(place.names(), ["output.json", "output.json.partial"])
            self.assertEqual((place.folder / "output.json").read_bytes(), b"mine")


HEAD = "import unittest\nclass A(unittest.TestCase):\n"


class Outcomes(unittest.TestCase):
    """S5. D68-02."""

    def run_small(self, body):
        with tempfile.TemporaryDirectory() as temp, mock.patch.object(verification, "ROOT", Path(temp)), \
                mock.patch.object(sys, "path", [temp] + sys.path), mock.patch.dict(sys.modules):
            sys.modules.pop("small", None)
            sys.modules.pop("small.test_one", None)
            folder = Path(temp) / "small"
            folder.mkdir()
            (folder / "__init__.py").write_text("", encoding="utf-8")
            (folder / "test_one.py").write_text(body, encoding="utf-8")
            return verification.run_tests(("small",), 2)

    def check(self, body, state, outcomes, **numbers):
        tests = self.run_small(body)
        self.assertEqual(verification._state(tests), state, tests)
        self.assertEqual({k.rpartition(".")[2]: v for k, v in tests.outcomes.items()}, outcomes)
        self.assertEqual(tests.discovered, len(outcomes))
        self.assertEqual(tests.passed, list(outcomes.values()).count("passed"))
        for name, number in numbers.items():
            self.assertEqual(getattr(tests, name), number, name)
        return tests

    def test_expected_failures(self):
        tests = self.check(HEAD + "    @unittest.expectedFailure\n    def test_x(self): self.fail('known')\n",
                           "pending", {"test_x": "expected-failure"}, failed=0, skipped=0)
        self.assertEqual(len(tests.expected_failures), 1)
        self.check(HEAD + "    @unittest.expectedFailure\n    def test_x(self): pass\n",
                   "failed", {"test_x": "unexpected-success"}, failed=1)

    def test_a_process_that_ends_badly_after_its_answer(self):
        for code in (7, 1, 3):
            # Registered by the test itself. Whoever only imports the module is not touched.
            body = HEAD + ("    def test_x(self):\n        import atexit, os\n"
                           "        atexit.register(lambda: os._exit(%d))\n" % code)
            tests = self.check(body, "failed", {"test_x": "not-run"}, passed=0, ran=0)
            self.assertIn("ended with %d" % code, tests.failures[0][1])

    def test_a_process_that_ends_early(self):
        for code in (0, 9):
            self.check(HEAD + "    def test_a(self): pass\n"
                       "    def test_b(self): import os; os._exit(%d)\n" % code,
                       "failed", {"test_a": "not-run", "test_b": "not-run"}, ran=0)

    def test_skips(self):
        why = "    def test_a(self): pass\n"
        self.check(HEAD + why + "    def test_b(self): self.skipTest('why')\n", "pending",
                   {"test_a": "passed", "test_b": "skipped"}, skipped=1)
        for body in (HEAD.replace("class", "@unittest.skip('why')\nclass") + why,
                     HEAD + "    @classmethod\n    def setUpClass(cls): raise unittest.SkipTest('why')\n" + why,
                     "import unittest\ndef setUpModule(): raise unittest.SkipTest('why')\n" + HEAD + why):
            tests = self.check(body, "pending", {"test_a": "skipped"}, skipped=1, failed=0)
            self.assertEqual(tests.skips[0][1], "why")
        self.check(HEAD + "    def test_a(self):\n        for n in (1, 2):\n"
                   "            with self.subTest(n=n):\n                if n == 2: self.skipTest('why')\n",
                   "pending", {"test_a": "skipped"}, passed=0)

    def test_failures(self):
        self.check(HEAD + "    def test_a(self):\n        for n in (1, 2):\n"
                   "            with self.subTest(n=n): self.assertEqual(n, 1)\n"
                   "    def test_b(self): raise KeyError\n    def test_c(self): pass\n",
                   "failed", {"test_a": "failed", "test_b": "failed", "test_c": "passed"}, failed=2)
        for broken in ("    @classmethod\n    def setUpClass(cls): raise KeyError\n",):
            tests = self.check(HEAD + broken + "    def test_a(self): pass\n", "failed",
                               {"test_a": "not-run"}, ran=0)
            self.assertEqual(tests.not_run, ["small.test_one.A.test_a"])
        # The tests passed, and the class did not end well.
        self.check(HEAD + "    @classmethod\n    def tearDownClass(cls): raise KeyError\n"
                   "    def test_a(self): pass\n", "failed", {"test_a": "passed"})

    def test_output_of_a_test_is_not_the_answer(self):
        self.check(HEAD + "    def test_a(self):\n        import os; print('{}', flush=True); os.write(1, b'{}')\n",
                   "passed", {"test_a": "passed"}, ran=1)

    def test_answers_that_are_not_exact(self):
        ids = ["m.A.a", "m.A.b"]
        rows = [["m.A.a", "passed", ""], ["m.A.b", "passed", ""]]
        good = {"tests": rows, "started": ids, "others": []}

        def asked(answer, code=0):
            text = answer if type(answer) is str else json.dumps(answer)
            return verification.class_outcomes(ids, code, text, "")
        found, started, problems = asked(good)
        self.assertEqual((found, started, problems), ({name: ("passed", "") for name in ids}, 2, []))
        bad = ["", "{", "[]", "[" * 100000, {**good, "more": 1}, {"tests": rows}, {**good, "tests": {}},
               {**good, "tests": [["m.A.a", "passed"]]}, {**good, "tests": [["m.A.a", "fine", ""], rows[1]]},
               {**good, "tests": [["m.A.a", "not-run", ""], rows[1]]}, {**good, "tests": rows + rows[:1]},
               {**good, "tests": rows[:1]}, {**good, "started": ids + ids[:1]}, {**good, "started": [1, 2]},
               {**good, "started": ids[:1]}, {**good, "others": [["x", "passed"]]},
               {"tests": rows + [["m.A.c", "passed", ""]], "started": ids + ["m.A.c"], "others": []}]
        for number, answer in enumerate(bad):
            with self.subTest(number=number):
                found, started, problems = asked(answer)
                self.assertEqual(({row[0] for row in found.values()}, started, len(problems)),
                                 ({"not-run"}, 0, 1))
        for code in (1, 7, -9):
            self.assertEqual({row[0] for row in asked(good, code)[0].values()}, {"not-run"})
        # A test that is missing without a reason did not run.
        found, _started, problems = asked({"tests": rows[:1], "started": ids[:1], "others": []})
        self.assertEqual((found["m.A.b"][0], problems), ("not-run", []))


def record_of(**changes):
    values = dict(discovered=2, ran=2, passed=2, skipped=0, failed=0, skips=[], failures=[],
                  expected_failures=[], unexpected_successes=[], not_run=[],
                  outcomes={"a": "passed", "b": "passed"})
    return verification.TestRecord(**{**values, **changes})


class Gates(unittest.TestCase):
    """S6. O68-01."""

    def test_only_passes_pass(self):
        state = verification._state
        self.assertEqual(state(record_of()), "passed")
        self.assertEqual(state(record_of(), ("gate",)), "pending")
        self.assertEqual(state(record_of(passed=1, skipped=1, skips=[("b", "why")])), "pending")
        self.assertEqual(state(record_of(passed=1, expected_failures=[("b", "")])), "pending")
        for change in ({"passed": 1}, {"failures": [("x", "")]}, {"not_run": ["b"]}, {"failed": 1, "passed": 1},
                       {"unexpected_successes": [("b", "")]}, {"discovered": 0, "passed": 0}):
            self.assertEqual(state(record_of(**change)), "failed", change)

    def test_a_skip_is_named_in_the_gate(self):
        tests = record_of(passed=1, skipped=1, skips=[("b", "why")])
        with mock.patch.object(verification, "run_tests", return_value=tests):
            record = verification.verify_component("P01")
        self.assertEqual((record.state, record.pending), ("pending", ("b: skipped, why",)))

    def test_the_record(self):
        with mock.patch.object(verification, "run_tests", return_value=record_of()):
            for record in (verification.verify_integrated(), verification.verify_complete()):
                self.assertEqual(record.state, "pending")
                self.assertEqual(record.tests.outcomes, {"a": "passed", "b": "passed"})
                self.assertEqual([row["record"] for row in record.evidence],
                                 ["native_39", "native_50", "native_63", "native_69", "native_72"])
                self.assertEqual(sum(sum(row["launches"].values()) for row in record.evidence), 36)
                self.assertTrue(any("names no producer" in gap for gap in record.gaps))
                files = record.source["files"]
                self.assertIn("project10_integration/tests/test_assignment_70.py", files)
                self.assertIn("machine_runner/core.py", files)
                self.assertFalse([name for name in files if "__pycache__" in name])
                self.assertEqual(len(record.source["sha256"]), 64)

    def test_source_that_changes_during_the_tests(self):
        real, seen = verification.source_identity, []

        def identity():
            seen.append(1)
            found = real()
            return {**found, "sha256": str(len(seen))}
        with mock.patch.object(verification, "run_tests", return_value=record_of()), \
                mock.patch.object(verification, "source_identity", identity):
            self.assertEqual(verification.verify_component("P01").state, "failed")

    def evidence(self, act=None):
        """A small record of one launch, in a folder of its own."""

        case = case_of("n4")
        body = (Path(ROOT) / "project10_integration" / "p01_count_extension_design" / "data"
                / "count_n4.result.json").read_bytes()
        with tempfile.TemporaryDirectory() as temp:
            folder = Path(temp) / "review" / "small"
            folder.mkdir(parents=True)
            (folder / "output.json").write_bytes(body)
            (folder / "ED6.json").write_bytes(b"{}")
            digest = verification._tree_digest({
                "output.json": case.result_sha256,
                "ED6.json": hashlib.sha256(b"{}").hexdigest()})
            if act is not None:
                act(folder)
            table = (("small", digest, None, True, (("n4", 1),)),)
            with mock.patch.object(verification, "EVIDENCE", table), \
                    mock.patch.object(verification, "ROOT", Path(temp)):
                return verification.native_evidence()

    def test_recorded_evidence(self):
        for act, state in (
                (None, "verified"), (shutil.rmtree, "absent"),
                (lambda f: (f / "ED6.json").write_bytes(b"{ }"), "changed"),
                (lambda f: (f / "output.json").unlink(), "changed"),
                (lambda f: (f / "more.txt").write_bytes(b""), "changed")):
            [row] = self.evidence(act)
            self.assertEqual(row["state"], state)
            with mock.patch.object(verification, "native_evidence", return_value=(row,)), \
                    mock.patch.object(verification, "run_tests", return_value=record_of()):
                record = verification.verify_integrated()
            self.assertEqual(record.state, "failed" if state == "changed" else "pending")
            self.assertEqual(any("not on this computer" in gap for gap in record.gaps), state == "absent")
            self.assertIn("no recorded native run was made with the present source", record.gaps)

    def test_nothing_is_started(self):
        with mock.patch.object(verification.subprocess, "run", side_effect=AssertionError("started")):
            verification.native_evidence()
            verification.source_identity()


if __name__ == "__main__":
    unittest.main()
