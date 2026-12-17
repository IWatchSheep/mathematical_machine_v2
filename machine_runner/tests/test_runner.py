"""Acceptance tests for the process runner.

Expected digests, seals, and both publication transcripts come from
design/EXPECTED_RESULTS.md. A passing test is not a proof.
"""

import errno
import hashlib
import json
import os
import shutil
import stat
import subprocess
import tempfile
import time
import unittest

from machine_exchange import (
    decode_document,
    encode_document,
    fault,
    incoming,
    input_item,
    list_of,
    object_of,
    object_type,
    provenance,
    rational,
    rejection_package,
    scalar,
    schema,
    tagged,
)
from machine_exchange.tests import oracle
from machine_runner import (
    INTERFACE_VERSION,
    CallerFault,
    Result,
    Runner,
    call_digest,
    call_record,
    comparison_rows,
    decide_status,
    seal_record,
)
from machine_runner.paths import (
    directory_allowed,
    inside_root,
    lexical_absolute,
    lexical_relative,
    same_identity,
    segment_ok,
)
from machine_runner.process import Outcome

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DESIGN = os.path.join(ROOT, "machine_runner", "design", "EXPECTED_RESULTS.md")
KEY = bytes(range(32))
RUN = "0123456789abcdef0123456789abcdef"
CALL_JSON = (
    '{"approved_root":"/approved","artifact_path":"/approved/artifact",'
    '"artifact_version":"1.0.0","command":"run","component":"fixture",'
    '"executable_path":"run","interface_version":"1.0.0",'
    '"manifest_path":"/approved/manifest.json",'
    '"manifest_sha256":"fb5ab9c8510a16407a7cc7ff96f657a6ca5c7e7c2400768c761d14224f8abfe7",'
    '"schema":"witness-sample.io","schema_version":"1.0.0"}'
)
INVOCATION = {
    "artifact_path": "/approved/artifact",
    "artifact_version": "1.0.0",
    "call_manifest_sha256": "377941ddc2c8c6ca68b4bd3034505c1916a8276792e3dd239784b11f18dfaa2f",
    "command": "run",
    "component": "fixture",
    "executable_path": "run",
    "input_sha256": "9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3",
    "interface_version": "1.0.0",
    "manifest_path": "/approved/manifest.json",
    "manifest_sha256": "fb5ab9c8510a16407a7cc7ff96f657a6ca5c7e7c2400768c761d14224f8abfe7",
    "record_version": "1",
    "run_id": RUN,
    "schema": "witness-sample.io",
    "schema_version": "1.0.0",
    "timeout_ms": 1000,
    "work_directory": "/approved/work/" + RUN,
}
OUTPUT = (
    '{"format":"machine_exchange","format_version":"1.0.0","payload":'
    '{"n":2,"q":"3/2","type":"Sample"},"provenance":{"inputs":'
    '[{"name":"input.json","sha256":'
    '"9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3"}],'
    '"producer":{"artifact_version":"1.0.0","component":"fixture",'
    '"interface_version":"1.0.0"}},"schema":"witness-sample.io",'
    '"schema_version":"1.0.0"}'
).encode("utf-8")
OUTPUT_SHA = "35316971acceffa1cf244297a91affd5d30eccb31a46c4a959b7674dd41dda46"
FLAT = (
    '{"artifact_version":"1.0.0","build_recipe":"fixture","bundled":[],'
    '"component":"fixture","files":[{"path":"run","sha256":'
    '"acba25512100f80b56fc3ccd14c65be55d94800cda77585c5f41a887e398f9be",'
    '"size":3}],"interface_version":"1.0.0","packaging_tool_version":"none",'
    '"python_version":"fixture","source_commit":'
    '"0000000000000000000000000000000000000000000000000000000000000000",'
    '"verification_results":"fixture"}'
).encode("utf-8")


def _sample_registry():
    integer = scalar("INT")
    ratio = scalar("RAT")
    sample = object_type("Sample", [
        __import__("machine_exchange").field("n", "required", integer),
        __import__("machine_exchange").field("q", "required", ratio),
    ])
    return [schema("witness-sample.io", "1.0.0", "Sample", [sample])]


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _assert_accepted_or_published(test, payload, accepted, published):
    """Accept the accepted working-tree bytes or the published LF blob.

    Assignment 12. When the digests differ, each byte string is the other
    with CRLF reduced to LF or restored. Any other byte string fails.
    This comparison does not change the runner.
    """

    digest = _sha(payload)
    test.assertIn(digest, {accepted, published})
    if accepted == published:
        test.assertNotIn(b"\r", payload)
        test.assertEqual(digest, accepted)
        return
    if b"\r" in payload:
        test.assertEqual(payload.count(b"\r"), payload.count(b"\r\n"))
        normalized = payload.replace(b"\r\n", b"\n")
        test.assertNotIn(b"\r", normalized)
        test.assertEqual(_sha(payload), accepted)
        test.assertEqual(_sha(normalized), published)
        return
    restored = payload.replace(b"\n", b"\r\n")
    test.assertEqual(digest, published)
    test.assertEqual(_sha(restored), accepted)


def _kinds(findings):
    return {item.kind for item in findings}


def _lexical(path):
    return os.path.abspath(path).replace("\\", "/")


def _fences(text):
    blocks = []
    parts = text.split("```")
    for index in range(1, len(parts), 2):
        body = parts[index]
        if body.startswith("\n") or body.startswith("\r\n"):
            body = body.split("\n", 1)[1]
        blocks.append(body.replace("\r\n", "\n").replace("\r", "\n"))
    return blocks


def _manifest(files, **updates):
    obj = {
        "artifact_version": "1.0.0",
        "build_recipe": "fixture",
        "bundled": [],
        "component": "fixture",
        "files": files,
        "interface_version": "1.0.0",
        "packaging_tool_version": "none",
        "python_version": "fixture",
        "source_commit": "0" * 64,
        "verification_results": "fixture",
    }
    obj.update(updates)
    return json.dumps(
        obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")


def _file_row(path, data):
    return {"path": path, "sha256": _sha(data), "size": len(data)}


class Vectors(unittest.TestCase):
    def test_interface_version(self):
        self.assertEqual(INTERFACE_VERSION, "1")

    def test_call_invocation_and_result_seals(self):
        self.assertEqual(len(CALL_JSON.encode("utf-8")), 364)
        self.assertEqual(
            _sha(CALL_JSON.encode("utf-8")),
            "377941ddc2c8c6ca68b4bd3034505c1916a8276792e3dd239784b11f18dfaa2f",
        )
        invocation = seal_record(KEY, "invocation", INVOCATION)
        self.assertEqual(
            invocation.record_sha256,
            "ce866ca84596a31e0aecf44f96c2d32ad09e0ea12d8fa4864cb1d7332f941091",
        )
        self.assertEqual(
            invocation.seal,
            "59d37017ab0b0647bc2b2ba9dd973b01ec9e4a4c9113bbaa56a55565be192e6e",
        )
        ok = dict(INVOCATION)
        ok.update(
            status="ok", verification_completed=True, recording_completed=True,
            exit_code=0, output_sha256=OUTPUT_SHA,
        )
        result = seal_record(KEY, "result", ok)
        self.assertEqual(
            result.record_sha256,
            "4782406364da7abad43ce5c465795a0593cad0a5bc3730e0952a84cb79d5bfd9",
        )
        self.assertEqual(
            result.seal,
            "30dba8217acb5a6023b4ed920655162df72c4bb9c8f3d49b7623e58a47b51a30",
        )
        timeout = dict(INVOCATION)
        timeout.update(
            status="timeout", verification_completed=False,
            recording_completed=True,
        )
        timed = seal_record(KEY, "result", timeout)
        self.assertFalse(hasattr(timed, "exit_code"))
        self.assertFalse(hasattr(timed, "output_sha256"))
        self.assertEqual(
            timed.record_sha256,
            "3ede60541c680a2ec1715b3a8a2095dbccaa7279601e2a67e97e0bcdd29a07cf",
        )
        self.assertEqual(
            timed.seal,
            "4393e5fc8241c2677f6e4b1aee2eff3780f9793613cf096bb9d108f2ea7a3397",
        )

    def test_both_publication_transcripts(self):
        text = _read(DESIGN, binary=False).split("## 3. Publication evidence", 1)[1]
        text = text.split("## 4.", 1)[0]
        blocks = [block for block in _fences(text) if block.startswith("field,")]
        self.assertEqual(len(blocks), 2)
        invocation = seal_record(KEY, "invocation", INVOCATION)
        ok = dict(INVOCATION)
        ok.update(
            status="ok", verification_completed=True, recording_completed=True,
            exit_code=0, output_sha256=OUTPUT_SHA,
        )
        result = seal_record(KEY, "result", ok)
        registry = _sample_registry()
        matched = comparison_rows(
            KEY, invocation, result, result, OUTPUT, OUTPUT, registry,
        )
        offered = comparison_rows(
            KEY, invocation, result, result, b"x", OUTPUT, registry,
        )
        self.assertEqual(len(matched), 23)
        self.assertEqual(len(offered), 23)
        from machine_runner import comparison_csv
        self.assertEqual(comparison_csv(matched), blocks[0] if blocks[0].endswith("\n") else blocks[0] + "\n")
        self.assertEqual(comparison_csv(offered), blocks[1] if blocks[1].endswith("\n") else blocks[1] + "\n")
        self.assertEqual(_sha(OUTPUT), OUTPUT_SHA)
        self.assertEqual(len(OUTPUT), 366)
        self.assertEqual(_sha(b"x"), "2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881")

    def test_flat_manifest_and_input_digests(self):
        self.assertEqual(len(FLAT), 401)
        self.assertEqual(
            _sha(FLAT),
            "fb5ab9c8510a16407a7cc7ff96f657a6ca5c7e7c2400768c761d14224f8abfe7",
        )
        self.assertEqual(_sha(b"run"), "acba25512100f80b56fc3ccd14c65be55d94800cda77585c5f41a887e398f9be")
        self.assertEqual(
            _sha(oracle.W1.encode("utf-8")),
            "9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3",
        )

    def test_design_fingerprints_are_unchanged(self):
        recorded = _read(
            os.path.join(ROOT, "machine_runner", "evidence", "DESIGN_FINGERPRINTS.txt"),
            binary=False,
        )
        accepted_text = _read(
            os.path.join(ROOT, "machine_runner", "evidence", "ACCEPTED_FINGERPRINTS.txt"),
            binary=False,
        )
        published_text = _read(
            os.path.join(ROOT, "machine_runner", "evidence", "PUBLISHED_FINGERPRINTS.txt"),
            binary=False,
        )
        published_rows = {}
        for line in published_text.splitlines():
            parts = line.split()
            if len(parts) == 4 and len(parts[0]) == 64 and len(parts[1]) == 64:
                published_rows[parts[3]] = (parts[0], parts[1], parts[2])
        locked = {
            "machine_runner/design/REQUIREMENTS.md": (
                "504d77bcb22aaba64e0f41192af0b65b53663ceb84c2b3164911789adc9e6770",
                "ac8064289a1b7f8b2d5104146e817a21f24a7a90356050536f1666286cf097b0",
            ),
            "machine_runner/design/PSEUDOCODE.md": (
                "91eea594b43fcac7030fa37f1e3ddc249a5241a93fa3643073b6c8dc3bebf4ae",
                "d00e4387c8ca86132cc6a64c5ac91f803ac311beaf9a7afafc1f1ab5dec00751",
            ),
            "machine_runner/design/FLOWCHART.md": (
                "d1bb27a50fa912060dc6f65e0a42f654e03620d9fd316e568471c2fdd2f5ee37",
                "d1bb27a50fa912060dc6f65e0a42f654e03620d9fd316e568471c2fdd2f5ee37",
            ),
            "machine_runner/design/CONSISTENCY.md": (
                "5377f0c6f1c02ccea139ee0a0bca5902d22c7ef260657a742567d93b9939dfc2",
                "5377f0c6f1c02ccea139ee0a0bca5902d22c7ef260657a742567d93b9939dfc2",
            ),
            "machine_runner/design/EXPECTED_RESULTS.md": (
                "b606a1cc8a789934eb5661b5faa8dc7fd198f2dc090d9f1dea8146c82dde4b80",
                "224b6847a32ce749aed15a351c825ec52968f80379b727100e353870eeff02fb",
            ),
            "machine_runner/core.py": (
                "be3d5e10addace7ea20b9b59f730656003e847afeeef044ab9c5f6a574d09e4b",
                "f9a18c79e5a080e1a5ab039435f6c04f99108358d160045eb436038592a6b3b1",
            ),
            "machine_runner/paths.py": (
                "a2bf59f50046002f0a62132cfd76b7a27d1258b3ff15045a18802ef20c2f69f1",
                "a49b00515ed07bf378ec6ef9cc8a67718e602b15d137f3b95fc2c70dc5b20d25",
            ),
            "machine_runner/process.py": (
                "9c4267e3c4cd8cb5bbf642e9388011b4ae8bb26a4088d782383cdd3136d308b6",
                "3eab07437534cbfdbb46e5d5c933c7c090ee9b97e281747b607ebf413759e2a4",
            ),
        }
        for path, (accepted, published) in locked.items():
            self.assertIn(accepted, recorded if path.endswith(".md") and "/design/" in path and "/previous/" not in path else accepted_text)
            self.assertIn(accepted, accepted_text)
            self.assertEqual(published_rows[path], (
                accepted,
                published,
                "identical" if accepted == published else "crlf_to_lf",
            ))
            _assert_accepted_or_published(
                self, _read(os.path.join(ROOT, *path.split("/"))), accepted, published,
            )
        for line in accepted_text.splitlines():
            parts = line.split()
            if len(parts) != 2 or len(parts[0]) != 64:
                continue
            accepted, path = parts
            working, published, relation = published_rows[path]
            self.assertEqual(working, accepted)
            self.assertEqual(
                relation,
                "identical" if accepted == published else "crlf_to_lf",
            )
            _assert_accepted_or_published(
                self, _read(os.path.join(ROOT, *path.split("/"))), accepted, published,
            )

    def test_classifier_omits_a_signal_and_a_timeout(self):
        self.assertEqual(
            decide_status(Outcome(False, True, True, None, False, False, False)),
            ("timeout", None),
        )
        self.assertEqual(
            decide_status(Outcome(False, False, True, None, False, False, False)),
            ("abnormal-termination", None),
        )
        self.assertEqual(
            decide_status(Outcome(False, False, False, 9, False, False, False)),
            ("abnormal-termination", 9),
        )
        self.assertEqual(
            decide_status(Outcome(False, False, False, 0, True, False, False)),
            ("abnormal-termination", 0),
        )
        self.assertEqual(
            decide_status(Outcome(False, False, False, 0, False, False, False)),
            (None, 0),
        )


class Paths(unittest.TestCase):
    def test_segment_rules_do_not_depend_on_a_prefix(self):
        self.assertFalse(segment_ok("AUX"))
        self.assertFalse(segment_ok("CON.txt"))
        self.assertFalse(segment_ok("com1"))
        self.assertTrue(segment_ok("notes.txt"))
        self.assertFalse(segment_ok("MANIFE~1.JSON"))
        self.assertIsNone(lexical_relative("AUX"))
        self.assertIsNone(lexical_relative("CON.txt"))
        self.assertIsNone(lexical_relative("a\\b"))
        self.assertIsNone(lexical_relative("../escape"))
        self.assertEqual(lexical_relative("notes.txt"), ("notes.txt",))
        absolute = "C:/approved/AUX/out.json"
        self.assertIsNone(lexical_absolute(absolute))
        self.assertIsNone(lexical_absolute("C:/work/CON.txt"))
        self.assertIsNone(lexical_absolute("C:/approved/MANIFE~1.JSON"))
        self.assertIsNone(lexical_absolute("C:\\approved\\out.json"))

    def test_containment_is_by_segment(self):
        if os.name == "nt":
            root = "C:/approved"
            evil = "C:/approved-evil/out.json"
            nested = "C:/approved/public/out.json"
            folded = "C:/Approved/public/out.json"
            artifact = "C:/approved/artifact"
            case_artifact = "C:/Approved/Artifact/out.json"
        else:
            root = "/approved"
            evil = "/approved-evil/out.json"
            nested = "/approved/public/out.json"
            folded = "/approved/Artifact/out.json"
            artifact = "/approved/artifact"
            case_artifact = "/approved/Artifact/out.json"
        self.assertTrue(inside_root(nested, root))
        self.assertFalse(inside_root(evil, root))
        self.assertFalse(inside_root(root, root))
        self.assertTrue(directory_allowed(root, (root,)))
        self.assertTrue(directory_allowed(root + "/tree", (root,)))
        self.assertFalse(directory_allowed(root + "-evil", (root,)))
        self.assertFalse(inside_root(root + "/manifest.json", root) is False)
        self.assertTrue(inside_root(root + "/manifest.json", root))
        if os.name == "nt":
            self.assertTrue(inside_root(folded, root))
            self.assertTrue(same_identity(case_artifact, artifact + "/out.json"))
        else:
            self.assertFalse(same_identity(folded, "/approved/artifact/out.json"))
            self.assertFalse(inside_root(case_artifact, artifact))
            self.assertTrue(lexical_absolute(case_artifact))

    def test_manifest_parent_may_equal_the_root(self):
        root = "C:/approved" if os.name == "nt" else "/approved"
        manifest = root + "/manifest.json"
        self.assertTrue(directory_allowed(root, (root,)))
        self.assertTrue(inside_root(manifest, root))
        self.assertFalse(inside_root(root, root))
        self.assertFalse(inside_root(root + "-evil/manifest.json", root))


class Records(unittest.TestCase):
    def test_caller_faults_allocate_nothing(self):
        registry = _sample_registry()
        root = "C:/approved" if os.name == "nt" else "/approved"
        runner = Runner(registry, [root])
        with self.assertRaises(CallerFault):
            runner.prepare(object(), b"", 1, "ab" * 32)
        with self.assertRaises(CallerFault):
            call_record(
                approved_root=root, artifact_path=root + "/artifact",
                artifact_version="1.0.0", command="-c", component="fixture",
                executable_path="run", interface_version="1.0.0",
                manifest_path=root + "/manifest.json",
                manifest_sha256="ab" * 32, schema="witness-sample.io",
                schema_version="1.0.0",
            )
        call = call_record(
            approved_root=root, artifact_path=root + "/artifact",
            artifact_version="1.0.0", command="run", component="fixture",
            executable_path="run", interface_version="1.0.0",
            manifest_path=root + "/manifest.json",
            manifest_sha256="ab" * 32, schema="witness-sample.io",
            schema_version="1.0.0",
        )
        digest = call_digest(call)
        with self.assertRaises(CallerFault):
            runner.prepare(call, b"x", True, digest)
        with self.assertRaises(CallerFault):
            runner.prepare(call, b"x", 0, digest)
        with self.assertRaises(CallerFault):
            runner.prepare(call, b"x", 1, "a" * 63)
        with self.assertRaises(CallerFault):
            runner.prepare(call, b"x", 1, "ab" * 32)

        class Roots(list):
            pass

        with self.assertRaises(CallerFault):
            Runner(registry, Roots([root]))


def _write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data)


def _read(path, binary=True):
    if binary:
        with open(path, "rb") as handle:
            return handle.read()
    with open(path, encoding="utf-8") as handle:
        return handle.read()


class Artifact(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = _lexical(self.temp.name)
        self.registry = _sample_registry()
        self.runner = Runner(self.registry, [self.root])
        self.payload = b"run"

    def tearDown(self):
        self.temp.cleanup()

    def _place(self, name, data, manifest_bytes=None, executable="run"):
        artifact = os.path.join(self.temp.name, "artifact")
        os.makedirs(artifact, exist_ok=True)
        target = os.path.join(artifact, *name.split("/"))
        _write(target, data)
        if manifest_bytes is None:
            manifest_bytes = _manifest([_file_row(name, data)])
        manifest = os.path.join(self.temp.name, "manifest.json")
        with open(manifest, "wb") as handle:
            handle.write(manifest_bytes)
        call = call_record(
            approved_root=self.root,
            artifact_path=self.root + "/artifact",
            artifact_version="1.0.0",
            command="run",
            component="fixture",
            executable_path=executable,
            interface_version="1.0.0",
            manifest_path=self.root + "/manifest.json",
            manifest_sha256=_sha(manifest_bytes),
            schema="witness-sample.io",
            schema_version="1.0.0",
        )
        return call

    def test_unchanged_fixture_seals_and_a_second_prepare_is_distinct(self):
        call = self._place("run", self.payload)
        digest = call_digest(call)
        first = self.runner.prepare(call, oracle.W1.encode("utf-8"), 1000, digest)
        second = self.runner.prepare(call, oracle.W1.encode("utf-8"), 1000, digest)
        self.assertEqual(first.findings, ())
        self.assertIsNotNone(first.invocation)
        self.assertNotEqual(first.run_id, second.run_id)
        self.assertTrue(os.path.isdir(os.path.join(self.temp.name, first.run_id)))
        self.assertTrue(os.path.isdir(os.path.join(self.temp.name, second.run_id)))

    def test_manifest_byte_is_not_parsed_as_verified(self):
        call = self._place("run", self.payload)
        path = os.path.join(self.temp.name, "manifest.json")
        with open(path, "rb") as handle:
            raw = bytearray(handle.read())
        raw[-1] ^= 1
        with open(path, "wb") as handle:
            handle.write(raw)
        prepared = self.runner.prepare(call, b"x", 1000, call_digest(call))
        self.assertIsNone(prepared.invocation)
        self.assertEqual(_kinds(prepared.findings), {"manifest-digest-mismatch"})
        self.assertFalse(os.path.isdir(os.path.join(self.temp.name, prepared.run_id)))

    def test_missing_modified_unexpected_and_version_findings(self):
        _write(os.path.join(self.temp.name, "artifact", "run"), b"xxx")
        listed = _manifest([_file_row("run", self.payload)])
        with open(os.path.join(self.temp.name, "manifest.json"), "wb") as handle:
            handle.write(listed)
        call = call_record(
            approved_root=self.root, artifact_path=self.root + "/artifact",
            artifact_version="1.0.0", command="run", component="fixture",
            executable_path="run", interface_version="1.0.0",
            manifest_path=self.root + "/manifest.json",
            manifest_sha256=_sha(listed), schema="witness-sample.io",
            schema_version="1.0.0",
        )
        prepared = self.runner.prepare(call, b"x", 1000, call_digest(call))
        self.assertIn("modified-file", _kinds(prepared.findings))
        self.assertNotIn("missing-exe", _kinds(prepared.findings))
        os.remove(os.path.join(self.temp.name, "artifact", "run"))
        missing = _manifest([_file_row("run", self.payload)])
        with open(os.path.join(self.temp.name, "manifest.json"), "wb") as handle:
            handle.write(missing)
        call = call_record(
            approved_root=self.root, artifact_path=self.root + "/artifact",
            artifact_version="1.0.0", command="run", component="fixture",
            executable_path="run", interface_version="1.0.0",
            manifest_path=self.root + "/manifest.json",
            manifest_sha256=_sha(missing), schema="witness-sample.io",
            schema_version="1.0.0",
        )
        prepared = self.runner.prepare(call, b"x", 1000, call_digest(call))
        self.assertTrue({"missing-file", "missing-exe"} <= _kinds(prepared.findings))
        _write(os.path.join(self.temp.name, "artifact", "extra"), b"qqq")
        _write(os.path.join(self.temp.name, "artifact", "run"), self.payload)
        present = _manifest([_file_row("run", self.payload)])
        with open(os.path.join(self.temp.name, "manifest.json"), "wb") as handle:
            handle.write(present)
        call = call_record(
            approved_root=self.root, artifact_path=self.root + "/artifact",
            artifact_version="1.0.0", command="run", component="fixture",
            executable_path="run", interface_version="1.0.0",
            manifest_path=self.root + "/manifest.json",
            manifest_sha256=_sha(present), schema="witness-sample.io",
            schema_version="1.0.0",
        )
        prepared = self.runner.prepare(call, b"x", 1000, call_digest(call))
        self.assertIn("unexpected-file", _kinds(prepared.findings))

    def test_version_component_and_record_failures(self):
        bad = _manifest([_file_row("run", self.payload)], artifact_version="1.0.1")
        _write(os.path.join(self.temp.name, "artifact", "run"), self.payload)
        with open(os.path.join(self.temp.name, "manifest.json"), "wb") as handle:
            handle.write(bad)
        call = call_record(
            approved_root=self.root, artifact_path=self.root + "/artifact",
            artifact_version="1.0.0", command="run", component="fixture",
            executable_path="run", interface_version="1.0.0",
            manifest_path=self.root + "/manifest.json",
            manifest_sha256=_sha(bad), schema="witness-sample.io",
            schema_version="1.0.0",
        )
        prepared = self.runner.prepare(call, b"x", 1000, call_digest(call))
        self.assertIn("wrong-artifact-version", _kinds(prepared.findings))
        shifted = _manifest(
            [_file_row("run", self.payload)], interface_version="9.9.9",
        )
        with open(os.path.join(self.temp.name, "manifest.json"), "wb") as handle:
            handle.write(shifted)
        call = call_record(
            approved_root=self.root, artifact_path=self.root + "/artifact",
            artifact_version="1.0.0", command="run", component="fixture",
            executable_path="run", interface_version="1.0.0",
            manifest_path=self.root + "/manifest.json",
            manifest_sha256=_sha(shifted), schema="witness-sample.io",
            schema_version="1.0.0",
        )
        prepared = self.runner.prepare(call, b"x", 1000, call_digest(call))
        self.assertIn("interface-version-mismatch", _kinds(prepared.findings))
        boolean = _manifest([{"path": "run", "sha256": _sha(self.payload), "size": True}])
        with open(os.path.join(self.temp.name, "manifest.json"), "wb") as handle:
            handle.write(boolean)
        call = call_record(
            approved_root=self.root, artifact_path=self.root + "/artifact",
            artifact_version="1.0.0", command="run", component="fixture",
            executable_path="run", interface_version="1.0.0",
            manifest_path=self.root + "/manifest.json",
            manifest_sha256=_sha(boolean), schema="witness-sample.io",
            schema_version="1.0.0",
        )
        prepared = self.runner.prepare(call, b"x", 1000, call_digest(call))
        self.assertIn("manifest-record", _kinds(prepared.findings))

    def test_duplicate_case_and_escape_paths(self):
        row = _file_row("run", self.payload)
        duplicate = _manifest([row, dict(row)])
        _write(os.path.join(self.temp.name, "artifact", "run"), self.payload)
        with open(os.path.join(self.temp.name, "manifest.json"), "wb") as handle:
            handle.write(duplicate)
        call = call_record(
            approved_root=self.root, artifact_path=self.root + "/artifact",
            artifact_version="1.0.0", command="run", component="fixture",
            executable_path="run", interface_version="1.0.0",
            manifest_path=self.root + "/manifest.json",
            manifest_sha256=_sha(duplicate), schema="witness-sample.io",
            schema_version="1.0.0",
        )
        prepared = self.runner.prepare(call, b"x", 1000, call_digest(call))
        self.assertIn("duplicate-path", _kinds(prepared.findings))
        escaped = _manifest([
            {"path": "../escape", "sha256": _sha(b"no"), "size": 2},
        ])
        with open(os.path.join(self.temp.name, "manifest.json"), "wb") as handle:
            handle.write(escaped)
        call = call_record(
            approved_root=self.root, artifact_path=self.root + "/artifact",
            artifact_version="1.0.0", command="run", component="fixture",
            executable_path="run", interface_version="1.0.0",
            manifest_path=self.root + "/manifest.json",
            manifest_sha256=_sha(escaped), schema="witness-sample.io",
            schema_version="1.0.0",
        )
        prepared = self.runner.prepare(call, b"x", 1000, call_digest(call))
        self.assertIn("unsafe-path", _kinds(prepared.findings))
        self.assertFalse(os.path.exists(os.path.join(self.temp.name, "..", "escape")))

    def test_nested_directory_is_not_a_file_row(self):
        nested = _manifest([_file_row("nested/run", self.payload)])
        self.assertEqual(
            _sha(nested),
            "6d35ee8215fa5d99e0c7a63793fbafb98e760000e8721b867d618af510afdf2d",
        )
        _write(os.path.join(self.temp.name, "artifact", "nested", "run"), self.payload)
        with open(os.path.join(self.temp.name, "manifest.json"), "wb") as handle:
            handle.write(nested)
        call = call_record(
            approved_root=self.root, artifact_path=self.root + "/artifact",
            artifact_version="1.0.0", command="run", component="fixture",
            executable_path="nested/run", interface_version="1.0.0",
            manifest_path=self.root + "/manifest.json",
            manifest_sha256=_sha(nested), schema="witness-sample.io",
            schema_version="1.0.0",
        )
        prepared = self.runner.prepare(call, b"x", 1000, call_digest(call))
        self.assertEqual(prepared.findings, ())

    def test_manifest_hard_link_is_not_opened(self):
        call = self._place("run", self.payload)
        alias = os.path.join(self.temp.name, "alias.json")
        os.link(os.path.join(self.temp.name, "manifest.json"), alias)
        linked = call_record(
            approved_root=self.root, artifact_path=self.root + "/artifact",
            artifact_version="1.0.0", command="run", component="fixture",
            executable_path="run", interface_version="1.0.0",
            manifest_path=self.root + "/alias.json",
            manifest_sha256=_sha(FLAT), schema="witness-sample.io",
            schema_version="1.0.0",
        )
        prepared = self.runner.prepare(linked, b"x", 1000, call_digest(linked))
        self.assertIn("hard-link", _kinds(prepared.findings))
        self.assertIsNone(prepared.invocation)

    def test_input_changed_before_launch_does_not_start(self):
        call = self._place("run", self.payload)
        prepared = self.runner.prepare(call, b"input", 1000, call_digest(call))
        path = os.path.join(self.temp.name, prepared.run_id, "input.json")
        with open(path, "wb") as handle:
            handle.write(b"other")
        marker = os.path.join(self.temp.name, "marker")
        os.environ["MMV2_MARKER"] = marker
        try:
            result = self.runner.execute(prepared.run_id)
        finally:
            os.environ.pop("MMV2_MARKER", None)
        self.assertEqual(result.status, "stale-output")
        self.assertFalse(hasattr(result, "exit_code"))
        self.assertIn("input-changed", _kinds(self.runner.findings(prepared.run_id)))
        self.assertFalse(os.path.exists(marker))
        with self.assertRaises(CallerFault):
            self.runner.execute(prepared.run_id)


def _error_bytes():
    return rejection_package((fault(
        "invalid-json", "/payload", message="The input is not one JSON object.",
    ),)).error_bytes


def _output(registry, payload_n, inputs, component="fixture", version="1.0.0"):
    encoded = encode_document(incoming(
        "witness-sample.io", version,
        tagged("Sample", {"n": payload_n, "q": rational(3, 2)}),
        provenance(
            component, "1.0.0", "1.0.0",
            [input_item(name, digest) for name, digest in inputs],
        ),
    ), registry)
    if type(encoded) is not bytes:
        raise AssertionError("fixture output was not accepted")
    return encoded


class Process(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gcc = shutil.which("gcc")
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = _lexical(cls.temp.name)
        cls.exe_name = "child.exe"
        cls.exe = os.path.join(cls.temp.name, "artifact", cls.exe_name)
        if cls.gcc is None:
            return
        os.makedirs(os.path.dirname(cls.exe), exist_ok=True)
        source = os.path.join(os.path.dirname(__file__), "fixture_child.c")
        completed = subprocess.run(
            [cls.gcc, "-O2", "-o", cls.exe, source],
            capture_output=True,
        )
        cls.compile_error = completed.returncode != 0
        if cls.compile_error:
            cls.compile_stderr = completed.stderr.decode("utf-8", "replace")

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def setUp(self):
        if self.gcc is None:
            self.skipTest("child-process tests were not executed; gcc is not available")
        if getattr(self, "compile_error", False):
            self.skipTest("child-process tests were not executed; gcc failed")
        self.registry = _sample_registry()
        self.runner = Runner(self.registry, [self.root])
        with open(self.exe, "rb") as handle:
            data = handle.read()
        manifest = _manifest([_file_row(self.exe_name, data)])
        manifest_path = os.path.join(self.temp.name, "manifest.json")
        if os.path.lexists(manifest_path):
            os.remove(manifest_path)
        with open(manifest_path, "wb") as handle:
            handle.write(manifest)
        self.manifest = manifest
        self.call = call_record(
            approved_root=self.root,
            artifact_path=self.root + "/artifact",
            artifact_version="1.0.0",
            command="ok",
            component="fixture",
            executable_path=self.exe_name,
            interface_version="1.0.0",
            manifest_path=self.root + "/manifest.json",
            manifest_sha256=_sha(manifest),
            schema="witness-sample.io",
            schema_version="1.0.0",
        )
        self.body = os.path.join(self.temp.name, "body.bin")
        self.marker = os.path.join(self.temp.name, "marker")
        if os.path.exists(self.marker):
            os.remove(self.marker)

    def _prepare(self, command, body, timeout=5000):
        with open(self.body, "wb") as handle:
            handle.write(body)
        os.environ["MMV2_BODY"] = self.body
        os.environ["MMV2_MARKER"] = self.marker
        call = call_record(
            approved_root=self.root,
            artifact_path=self.root + "/artifact",
            artifact_version="1.0.0",
            command=command,
            component="fixture",
            executable_path=self.exe_name,
            interface_version="1.0.0",
            manifest_path=self.root + "/manifest.json",
            manifest_sha256=_sha(self.manifest),
            schema="witness-sample.io",
            schema_version="1.0.0",
        )
        return self.runner.prepare(
            call, oracle.W1.encode("utf-8"), timeout, call_digest(call),
        )

    def _run(self, command, body, timeout=5000):
        prepared = self._prepare(command, body, timeout)
        self.assertIsNotNone(prepared.invocation, _kinds(prepared.findings))
        result = self.runner.execute(prepared.run_id)
        return prepared, result

    def tearDown(self):
        os.environ.pop("MMV2_BODY", None)
        os.environ.pop("MMV2_MARKER", None)
        os.environ.pop("MMV2_PIDFILE", None)

    def test_success_exit_codes_and_second_execute(self):
        prepared, result = self._run("ok", OUTPUT)
        self.assertEqual(result.status, "ok")
        self.assertEqual(result.exit_code, 0)
        self.assertEqual(result.output_sha256, OUTPUT_SHA)
        self.assertTrue(result.verification_completed)
        final = os.path.join(self.temp.name, prepared.run_id, "output.json")
        self.assertEqual(_read(final), OUTPUT)
        seal = result.seal
        with self.assertRaises(CallerFault):
            self.runner.execute(prepared.run_id)
        self.assertEqual(result.seal, seal)

    def test_exit_classes(self):
        _prepared, result = self._run("nine", b"")
        self.assertEqual(result.status, "abnormal-termination")
        self.assertEqual(result.exit_code, 9)
        _prepared, result = self._run("missing", b"")
        self.assertEqual(result.status, "missing-output")
        self.assertEqual(result.exit_code, 0)
        _prepared, result = self._run("junk", b"")
        self.assertEqual(result.status, "invalid-output")
        self.assertEqual(result.exit_code, 0)
        _prepared, result = self._run("err", _error_bytes())
        self.assertEqual(result.status, "input-error")
        self.assertEqual(result.exit_code, 2)
        self.assertEqual(self.runner.evidence(_prepared.run_id), _error_bytes())
        _prepared, result = self._run("errmiss", b"")
        self.assertEqual(result.status, "invalid-output")
        self.assertEqual(result.exit_code, 2)
        _prepared, result = self._run("intern", b"")
        self.assertEqual(result.status, "internal-error")
        self.assertEqual(result.exit_code, 1)
        self.assertIsNone(self.runner.evidence(_prepared.run_id))
        _prepared, result = self._run("internfile", _error_bytes())
        self.assertEqual(result.status, "internal-error")
        self.assertEqual(self.runner.evidence(_prepared.run_id), _error_bytes())
        _prepared, result = self._run("err", OUTPUT)
        self.assertEqual(result.status, "invalid-output")
        self.assertIn("error-report-rejected", _kinds(self.runner.findings(_prepared.run_id)))

    def test_nonexistence_and_provenance(self):
        other = _output(self.registry, 0, [(
            "input.json",
            "9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3",
        )])
        _prepared, result = self._run("ok", other)
        self.assertEqual(result.status, "ok")
        self.assertNotEqual(result.output_sha256, OUTPUT_SHA)
        extra = _output(self.registry, 2, [
            ("input.json", "9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3"),
            ("other.json", "ab" * 32),
        ])
        prepared, result = self._run("ok", extra)
        self.assertEqual(result.status, "invalid-output")
        self.assertEqual(result.exit_code, 0)
        self.assertIn("provenance-mismatch", _kinds(self.runner.findings(prepared.run_id)))
        self.assertFalse(os.path.exists(os.path.join(
            self.temp.name, prepared.run_id, "output.json",
        )))

    def test_timeout_flood_and_descendant(self):
        prepared, result = self._run("hang", b"", timeout=300)
        self.assertEqual(result.status, "timeout")
        self.assertFalse(hasattr(result, "exit_code"))
        self.assertFalse(os.path.exists(os.path.join(
            self.temp.name, prepared.run_id, "output.json",
        )))
        prepared, result = self._run("flood", OUTPUT, timeout=10000)
        self.assertEqual(result.status, "ok")
        self.assertIn("capture-truncated", _kinds(self.runner.findings(prepared.run_id)))
        pidfile = os.path.join(self.temp.name, "grand.pid")
        os.environ["MMV2_PIDFILE"] = pidfile
        prepared, result = self._run("spawn", OUTPUT, timeout=5000)
        self.assertEqual(result.status, "ok", _kinds(self.runner.findings(prepared.run_id)))
        text = _read(pidfile).decode("ascii").strip()
        self.assertFalse(_alive(int(text)))

    def test_changed_input_after_exit_is_invalid_output(self):
        prepared, result = self._run("mutate", OUTPUT)
        self.assertEqual(result.status, "invalid-output")
        self.assertEqual(result.exit_code, 0)
        self.assertIn("input-changed", _kinds(self.runner.findings(prepared.run_id)))
        self.assertFalse(os.path.exists(os.path.join(
            self.temp.name, prepared.run_id, "output.json",
        )))
        prepared, result = self._run("remove", OUTPUT)
        self.assertEqual(result.status, "invalid-output")
        self.assertIn("input-changed", _kinds(self.runner.findings(prepared.run_id)))

    def test_stale_output_and_artifact_change_do_not_launch(self):
        prepared = self._prepare("ok", OUTPUT)
        final = os.path.join(self.temp.name, prepared.run_id, "output.json")
        with open(final, "wb") as handle:
            handle.write(b"old")
        result = self.runner.execute(prepared.run_id)
        self.assertEqual(result.status, "stale-output")
        self.assertFalse(os.path.exists(self.marker))
        self.assertEqual(_read(final), b"old")
        prepared = self._prepare("ok", OUTPUT)
        manifest_path = os.path.join(self.temp.name, "manifest.json")
        with open(manifest_path, "rb") as handle:
            original = handle.read()
        with open(manifest_path, "wb") as handle:
            handle.write(original[:-1] + bytes([original[-1] ^ 1]))
        try:
            if os.path.exists(self.marker):
                os.remove(self.marker)
            result = self.runner.execute(prepared.run_id)
            self.assertEqual(result.status, "artifact-refused")
            self.assertFalse(os.path.exists(self.marker))
            self.assertIn(
                "manifest-digest-mismatch",
                _kinds(self.runner.findings(prepared.run_id)),
            )
        finally:
            with open(manifest_path, "wb") as handle:
                handle.write(original)

    def test_hard_linked_output_is_not_read(self):
        prepared, result = self._run("hardout", OUTPUT)
        self.assertEqual(result.status, "invalid-output")
        self.assertIn("hard-link", _kinds(self.runner.findings(prepared.run_id)))

    def test_linux_signal_termination_is_platform_specific(self):
        if os.name != "posix":
            self.skipTest("Linux signal termination was not executed on Windows")
        _prepared, result = self._run("sig", b"")
        self.assertEqual(result.status, "abnormal-termination")
        self.assertFalse(hasattr(result, "exit_code"))

    def test_fifo_input_is_platform_specific(self):
        if not hasattr(os, "mkfifo"):
            self.skipTest("fifo input was not executed; mkfifo is not available")
        prepared = self._prepare("ok", OUTPUT)
        path = os.path.join(self.temp.name, prepared.run_id, "input.json")
        os.remove(path)
        os.mkfifo(path)
        result = self.runner.execute(prepared.run_id)
        self.assertEqual(result.status, "stale-output")
        self.assertIn("special-file", _kinds(self.runner.findings(prepared.run_id)))

    def test_symlink_artifact_is_refused_when_creation_is_allowed(self):
        link = os.path.join(self.temp.name, "artifact", "linked.exe")
        try:
            os.symlink(self.exe, link)
        except OSError:
            self.skipTest(
                "symlink and junction refusal was not executed; "
                "creating a symbolic link failed"
            )
        try:
            prepared = self._prepare("ok", OUTPUT)
            self.assertIsNone(prepared.invocation)
            self.assertIn("link-entry", _kinds(prepared.findings))
            self.assertFalse(os.path.exists(self.marker))
        finally:
            if os.path.lexists(link):
                os.remove(link)

    def test_publication_writes_only_a_matching_ledger_row(self):
        prepared, result = self._run("ok", OUTPUT)
        public = os.path.join(self.temp.name, "public")
        os.makedirs(public, exist_ok=True)
        destination = self.root + "/public/out.json"
        published = self.runner.publish(
            result, OUTPUT, destination, prepared.invocation,
        )
        self.assertTrue(published.accepted)
        self.assertEqual(len(published.rows), 23)
        self.assertTrue(all(item.match for item in published.rows))
        self.assertFalse(published.destination_unchanged)
        self.assertEqual(_read(os.path.join(public, "out.json")), OUTPUT)
        other = os.path.join(public, "other.json")
        refused = self.runner.publish(
            result, b"x", self.root + "/public/other.json", prepared.invocation,
        )
        self.assertFalse(refused.accepted)
        self.assertTrue(refused.destination_unchanged)
        self.assertFalse(os.path.exists(other))
        self.assertEqual(len(refused.rows), 23)
        by_name = {item.field: item for item in refused.rows}
        self.assertFalse(by_name["output_sha256"].match)
        self.assertFalse(by_name["canonical_output"].match)
        self.assertTrue(by_name["output_schema"].match)
        self.assertEqual(by_name["output_schema"].actual, "witness-sample.io")
        root_dest = self.runner.publish(result, OUTPUT, self.root, prepared.invocation)
        self.assertFalse(root_dest.accepted)
        artifact_dest = self.runner.publish(
            result, OUTPUT, self.root + "/artifact/replaced.json", prepared.invocation,
        )
        self.assertFalse(artifact_dest.accepted)
        self.assertFalse(os.path.exists(os.path.join(
            self.temp.name, "artifact", "replaced.json",
        )))
        work_dest = self.runner.publish(
            result, OUTPUT,
            prepared.invocation.work_directory + "/output.json",
            prepared.invocation,
        )
        self.assertFalse(work_dest.accepted)
        manifest_dest = self.runner.publish(
            result, OUTPUT, self.root + "/manifest.json", prepared.invocation,
        )
        self.assertFalse(manifest_dest.accepted)
        self.assertEqual(
            _read(os.path.join(self.temp.name, "manifest.json")),
            self.manifest,
        )
        other_runner = Runner(self.registry, [self.root])
        crossed = other_runner.publish(
            result, OUTPUT, self.root + "/public/cross.json", prepared.invocation,
        )
        self.assertFalse(crossed.accepted)
        self.assertIn("ledger-mismatch", _kinds(crossed.findings))
        self.assertEqual(len(crossed.rows), 23)
        self.assertFalse(os.path.exists(os.path.join(public, "cross.json")))
        forged = seal_record(bytes(reversed(range(32))), "result", {
            key: result._fields[key]
            for key in result._fields
            if key not in ("seal", "record_sha256")
        })
        forged_pub = self.runner.publish(
            forged, OUTPUT, self.root + "/public/forged.json", prepared.invocation,
        )
        self.assertFalse(forged_pub.accepted)
        self.assertIn("ledger-mismatch", _kinds(forged_pub.findings))
        self.assertFalse(os.path.exists(os.path.join(public, "forged.json")))
        with self.assertRaises(CallerFault):
            self.runner.publish(object(), OUTPUT, destination, prepared.invocation)

    def test_publication_hard_link_is_not_replaced(self):
        prepared, result = self._run("ok", OUTPUT)
        alias = os.path.join(self.temp.name, "public-alias.json")
        os.makedirs(os.path.dirname(alias), exist_ok=True)
        os.link(os.path.join(self.temp.name, "manifest.json"), alias)
        before = _read(alias)
        published = self.runner.publish(
            result, OUTPUT, self.root + "/public-alias.json", prepared.invocation,
        )
        self.assertFalse(published.accepted)
        self.assertEqual(_read(alias), before)

    def test_linux_process_group_establishment_failure_is_live(self):
        """The kernel refuses setpgid into another session before exec.

        The test selects that session. It does not raise the exception.
        This is live operating-system verification of the production
        OSError path, not a simulated status.
        """

        if os.name != "posix":
            self.skipTest(
                "Linux process-group establishment failure was not "
                "executed on Windows"
            )
        if not os.path.exists("/bin/sleep"):
            self.skipTest(
                "Linux process-group establishment failure was not "
                "executed; /bin/sleep is not available"
            )
        import machine_runner.process as process_mod

        leader = subprocess.Popen(["/bin/sleep", "30"], start_new_session=True)
        real_popen = process_mod.subprocess.Popen
        seen = []

        def popen(argv, **kwargs):
            if kwargs.get("process_group") == 0:
                kwargs["process_group"] = leader.pid
            try:
                return real_popen(argv, **kwargs)
            except OSError as exc:
                seen.append(exc)
                raise

        process_mod.subprocess.Popen = popen
        try:
            prepared, result = self._run("ok", OUTPUT)
        finally:
            process_mod.subprocess.Popen = real_popen
            leader.kill()
            leader.wait()
        self.assertEqual(len(seen), 1)
        self.assertIsInstance(seen[0], PermissionError)
        self.assertEqual(seen[0].errno, errno.EPERM)
        self.assertEqual(result.status, "start-failed")
        self.assertFalse(hasattr(result, "exit_code"))
        self.assertFalse(result.verification_completed)
        self.assertIn("start-failed", _kinds(self.runner.findings(prepared.run_id)))
        self.assertFalse(os.path.exists(self.marker))
        self.assertFalse(os.path.exists(os.path.join(
            self.temp.name, prepared.run_id, "output.json",
        )))

    def test_windows_job_assignment_failure_is_simulated(self):
        """AssignProcessToJobObject is forced to fail before ResumeThread.

        This is simulated injection. It is not a live nested-job refusal.
        The production branch must terminate the suspended process and
        must not resume it.
        """

        if os.name != "nt":
            self.skipTest(
                "Windows job-assignment failure was not executed on "
                "Linux; the simulated injection did not run"
            )
        import ctypes

        class _Bound:
            def __init__(self, real, invoke):
                object.__setattr__(self, "_real", real)
                object.__setattr__(self, "_invoke", invoke)

            def __setattr__(self, name, value):
                setattr(self._real, name, value)

            def __getattr__(self, name):
                return getattr(self._real, name)

            def __call__(self, *args, **kwargs):
                return self._invoke(self._real, *args, **kwargs)

        class _Kernel:
            def __init__(self, real):
                object.__setattr__(self, "_real", real)
                object.__setattr__(self, "_cache", {})
                object.__setattr__(self, "assign_calls", 0)
                object.__setattr__(self, "resume_calls", 0)
                object.__setattr__(self, "pids", [])

            def __getattr__(self, name):
                cached = self._cache.get(name)
                if cached is not None:
                    return cached
                real = getattr(self._real, name)
                if name == "AssignProcessToJobObject":
                    def invoke(_real, *args, **kwargs):
                        self.assign_calls += 1
                        return 0
                    bound = _Bound(real, invoke)
                elif name == "ResumeThread":
                    def invoke(real, *args, **kwargs):
                        self.resume_calls += 1
                        return real(*args, **kwargs)
                    bound = _Bound(real, invoke)
                elif name == "CreateProcessW":
                    def invoke(real, *args, **kwargs):
                        created = real(*args, **kwargs)
                        target = getattr(args[-1], "_obj", None)
                        if created and target is not None:
                            self.pids.append(int(target.dwProcessId))
                        return created
                    bound = _Bound(real, invoke)
                else:
                    bound = real
                self._cache[name] = bound
                return bound

        holder = []
        original = ctypes.WinDLL

        def windll(name, *args, **kwargs):
            real = original(name, *args, **kwargs)
            if name == "kernel32":
                wrapped = _Kernel(real)
                holder.append(wrapped)
                return wrapped
            return real

        ctypes.WinDLL = windll
        try:
            prepared, result = self._run("ok", OUTPUT)
        finally:
            ctypes.WinDLL = original
        self.assertEqual(len(holder), 1)
        kernel = holder[0]
        self.assertEqual(kernel.assign_calls, 1)
        self.assertEqual(kernel.resume_calls, 0)
        self.assertEqual(len(kernel.pids), 1)
        pid = kernel.pids[0]
        self.assertGreater(pid, 0)
        try:
            self.assertEqual(result.status, "start-failed")
            self.assertFalse(hasattr(result, "exit_code"))
            self.assertFalse(result.verification_completed)
            self.assertIn(
                "start-failed", _kinds(self.runner.findings(prepared.run_id)),
            )
            self.assertFalse(os.path.exists(self.marker))
            self.assertFalse(os.path.exists(os.path.join(
                self.temp.name, prepared.run_id, "output.json",
            )))
            deadline = time.monotonic() + 1
            while _alive(pid) and time.monotonic() < deadline:
                time.sleep(0.01)
            self.assertFalse(_alive(pid))
        finally:
            if _alive(pid):
                _terminate(pid)

    def test_publication_read_back_mismatch_is_simulated(self):
        """Bytes changed after os.replace are publication-evidence.

        The test writes those bytes after the real replacement. This is
        simulated injection, not a live concurrent writer. The twenty-three
        rows were already matches. The destination is not unchanged.
        """

        import machine_runner.core as core

        prepared, result = self._run("ok", OUTPUT)
        public = os.path.join(self.temp.name, "public-readback")
        os.makedirs(public)
        destination = self.root + "/public-readback/out.json"
        real_replace = core.os.replace

        def replace(src, dst):
            real_replace(src, dst)
            with open(dst, "wb") as handle:
                handle.write(b"changed-after-replace")

        core.os.replace = replace
        try:
            published = self.runner.publish(
                result, OUTPUT, destination, prepared.invocation,
            )
        finally:
            core.os.replace = real_replace
        self.assertFalse(published.accepted)
        self.assertFalse(published.destination_unchanged)
        self.assertEqual(_kinds(published.findings), {"publication-evidence"})
        self.assertEqual(len(published.rows), 23)
        self.assertTrue(all(item.match for item in published.rows))
        self.assertEqual(
            _read(os.path.join(public, "out.json")),
            b"changed-after-replace",
        )


def _terminate(pid):
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel32.OpenProcess.restype = wintypes.HANDLE
    kernel32.TerminateProcess.argtypes = [wintypes.HANDLE, wintypes.UINT]
    kernel32.TerminateProcess.restype = wintypes.BOOL
    kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
    handle = kernel32.OpenProcess(0x0001, False, pid)
    if handle:
        kernel32.TerminateProcess(handle, 1)
        kernel32.CloseHandle(handle)


def _alive(pid):
    """True when the pid still exists, including a zombie that has not been reaped."""

    if os.name == "nt":
        import ctypes
        from ctypes import wintypes
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        kernel32.OpenProcess.restype = wintypes.HANDLE
        kernel32.GetExitCodeProcess.argtypes = [
            wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD),
        ]
        kernel32.GetExitCodeProcess.restype = wintypes.BOOL
        kernel32.CloseHandle.argtypes = [wintypes.HANDLE]
        handle = kernel32.OpenProcess(0x1000, False, pid)
        if not handle:
            return False
        code = wintypes.DWORD()
        kernel32.GetExitCodeProcess(handle, ctypes.byref(code))
        kernel32.CloseHandle(handle)
        return int(code.value) == 259
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


if __name__ == "__main__":
    unittest.main()
