"""PROJECT-01 command-line adapter tests for Assignment 22B.

Expected witness bytes are the approved files. They are not regenerated
from CLI output. Subprocess tests, unit fault injections, real filesystem
cases, and platform skips are distinguished. A skip is not a pass.
A passing test is not a proof.
"""

from __future__ import annotations

import hashlib
import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from machine_exchange import BYTE_LIMIT, Document, RegistryFault, Rejection, Tagged
from machine_runner.paths import UNKNOWN
from machine_sorter.support import CheckReport
from project01_ordered_units.cli import (
    LAST_READ_COUNT,
    Bound,
    bounded_ordinary_read,
    run_command,
    write_outcome,
)
from project01_ordered_units.tests.test_wrapper import (
    WITNESS,
    WITNESS_CASES,
    encode_request,
)
from project01_ordered_units.wrapper import LOCAL_MARKER, WrapperOutcome

ROOT = Path(__file__).resolve().parents[2]
PYTHON = sys.executable


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def lexical(path: Path) -> str:
    return str(path.resolve()).replace("\\", "/")


def unresolved(path: Path) -> str:
    """Absolute spelling that keeps a symlink segment. Path.resolve() follows it."""

    return str(path.absolute()).replace("\\", "/")


def fingerprint_line(request: bytes) -> bytes:
    return ('"sha256":"' + sha256(request) + '"').encode("ascii")


class CliHarness(unittest.TestCase):
    def setUp(self):
        self._parents = []

    def tearDown(self):
        for parent in self._parents:
            shutil.rmtree(parent, ignore_errors=True)

    def fresh(self, run_id=None):
        parent = Path(tempfile.mkdtemp(prefix="p01cli"))
        self._parents.append(parent)
        if run_id is None:
            run_id = secrets.token_hex(16)
            if run_id == LOCAL_MARKER:
                run_id = "0" * 32
        run = parent / run_id
        run.mkdir()
        return run

    def place(self, run: Path, data: bytes) -> None:
        (run / "input.json").write_bytes(data)

    def argv(self, command: str, run: Path, input_name="input.json", output_name="output.json.partial"):
        return [
            "cli",
            command,
            "--input",
            lexical(run / input_name) if input_name == "input.json" else lexical(run / input_name),
            "--output",
            lexical(run / output_name) if output_name == "output.json.partial" else (
                lexical(run / output_name) if "/" not in output_name and "\\" not in output_name
                else output_name
            ),
        ]

    def invoke(self, command, run, request=None, argv=None, cwd=None):
        if request is not None:
            self.place(run, request)
        if argv is None:
            argv = self.argv(command, run)
        if cwd is None:
            cwd = str(run)
        return run_command(argv, cwd)

    def subprocess_invoke(self, command, run, request=None, extra_argv=None):
        if request is not None:
            self.place(run, request)
        args = extra_argv
        if args is None:
            args = [
                PYTHON,
                "-m",
                "project01_ordered_units.cli",
                command,
                "--input",
                lexical(run / "input.json"),
                "--output",
                lexical(run / "output.json.partial"),
            ]
        env = {**os.environ, "PYTHONPATH": str(ROOT)}
        return subprocess.run(
            args,
            cwd=str(run),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            check=False,
        )

    def assert_no_final(self, run: Path):
        self.assertFalse((run / "output.json").exists())

    def assert_nothing_trusted(self, run: Path):
        self.assertFalse((run / "output.json.partial").exists())
        self.assertFalse((run / "problems.csv").exists())
        self.assert_no_final(run)


class TestCliWitnesses(CliHarness):
    def test_eight_source_free_witnesses_subprocess_byte_exact(self):
        identities = json.loads((WITNESS / "IDENTITIES.json").read_text(encoding="utf-8"))
        self.assertEqual(
            sha256((WITNESS / "IDENTITIES.json").read_bytes()),
            "2fc609a6601b844a88b1c5342e29f34223fddb7e0f0438a247770ce8ce39d0fd",
        )
        self.assertEqual(len(WITNESS_CASES), 8)
        for stem, command, n in WITNESS_CASES:
            with self.subTest(stem=stem):
                run = self.fresh()
                request = (WITNESS / (stem + ".request.json")).read_bytes()
                expected = (WITNESS / (stem + ".result.json")).read_bytes()
                proc = self.subprocess_invoke(command, run, request)
                self.assertEqual(proc.returncode, 0, proc.stderr.decode("utf-8", "replace"))
                observed = (run / "output.json.partial").read_bytes()
                self.assertEqual(observed, expected, stem)
                self.assertIn(fingerprint_line(request), observed)
                self.assertNotIn(b'"sources"', observed)
                self.assertNotIn(LOCAL_MARKER.encode("ascii"), observed)
                self.assertFalse((run / "problems.csv").exists())
                self.assert_no_final(run)
                self.assertIn("containers", identities)
                self.assertEqual(
                    sha256(request),
                    {
                        "count_n6": "a57f3138a8b629f232350520482e23a793c7a1350c7801d9568e9c32160b3216",
                        "count_n1": "d7b0dd48ab1f6fe8dd9245c63759c07363e212ba682a54a93616e62c4a10d96c",
                        "describe_n4_cut2": "ff559ce8a147956712c21d3a9e711712eac970446f2a1fa918b76ec973bffaa5",
                        "describe_comp_31": "6396c17b16cb87884b75050d4068d15d2ed7cc8a49a2d149fb352b2392708840",
                        "equal_n6": "cd15fcb4a17d06ca44a44a722cb5769514b060e880a5bd868d2752c17267a96c",
                        "equal_n4_d3": "b5fc6554fa675eadd59f6f4557631e96db1c2dfa889189fb198b55fbd8fed00f",
                        "refine_n4": "8b6ee48159dd1aa100d10e5b2f7934730a50136ebffb8a78891e2876b102ff37",
                        "joinmeet_n12": "a6201859ae7aaac47ae706d94c011c4f2c9a03994546864181596a53ea9c6ec7",
                    }[stem],
                )

    def test_equal_n4_d3_is_equal_absence_exit_0(self):
        run = self.fresh()
        request = (WITNESS / "equal_n4_d3.request.json").read_bytes()
        expected = (WITNESS / "equal_n4_d3.result.json").read_bytes()
        code = self.invoke("equal-partitions", run, request)
        self.assertEqual(code, 0)
        self.assertEqual((run / "output.json.partial").read_bytes(), expected)
        self.assertIn(b"EqualAbsence", expected)
        self.assert_no_final(run)

    def test_noncanonical_accepted_spelling_keeps_raw_provenance(self):
        run = self.fresh()
        canonical = (WITNESS / "count_n6.request.json").read_bytes()
        raw = b"{\n  " + canonical[1:]
        self.assertNotEqual(raw, canonical)
        code = self.invoke("count", run, raw)
        self.assertEqual(code, 0)
        observed = (run / "output.json.partial").read_bytes()
        self.assertIn(fingerprint_line(raw), observed)
        self.assertNotIn(fingerprint_line(canonical), observed)
        self.assert_no_final(run)

    def test_native_cwd_spelling_used_only_for_identity(self):
        run = self.fresh()
        request = (WITNESS / "count_n1.request.json").read_bytes()
        expected = (WITNESS / "count_n1.result.json").read_bytes()
        native = str(run)
        code = self.invoke("count", run, request, cwd=native)
        self.assertEqual(code, 0)
        self.assertEqual((run / "output.json.partial").read_bytes(), expected)


class TestCliArgv(CliHarness):
    def test_malformed_argv_writes_nothing_and_exits_1(self):
        run = self.fresh()
        request = (WITNESS / "count_n6.request.json").read_bytes()
        self.place(run, request)
        cases = [
            ["cli", "count", "--input", lexical(run / "input.json")],
            [
                "cli", "count", "--input", lexical(run / "input.json"),
                "--output", lexical(run / "output.json.partial"), "extra",
            ],
            [
                "cli", "count", "--output", lexical(run / "output.json.partial"),
                "--input", lexical(run / "input.json"),
            ],
            [
                "cli", "count", "--in", lexical(run / "input.json"),
                "--output", lexical(run / "output.json.partial"),
            ],
        ]
        for argv in cases:
            with self.subTest(argv=argv):
                code = run_command(argv, str(run))
                self.assertEqual(code, 1)
                self.assert_nothing_trusted(run)

    def test_unknown_command_wraps_once_before_read(self):
        run = self.fresh()
        request = (WITNESS / "count_n6.request.json").read_bytes()
        self.place(run, request)
        with patch("project01_ordered_units.cli.wrap", wraps=__import__(
            "project01_ordered_units.wrapper", fromlist=["wrap"]
        ).wrap) as wrapped:
            code = self.invoke("describe-all", run)
        self.assertEqual(code, 2)
        self.assertEqual(wrapped.call_count, 1)
        self.assertTrue((run / "output.json.partial").is_file())
        self.assertTrue((run / "problems.csv").is_file())
        self.assertEqual((run / "input.json").read_bytes(), request)
        self.assert_no_final(run)

    def test_unknown_command_with_preexisting_csv_exits_1_wrap_0(self):
        run = self.fresh()
        self.place(run, (WITNESS / "count_n6.request.json").read_bytes())
        (run / "problems.csv").write_bytes(b"stale")
        with patch("project01_ordered_units.cli.wrap") as wrapped:
            code = self.invoke("describe-all", run)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()
        self.assertEqual((run / "problems.csv").read_bytes(), b"stale")
        self.assertFalse((run / "output.json.partial").exists())

    def test_invalid_run_id_and_local_marker(self):
        parent = Path(tempfile.mkdtemp(prefix="p01cli"))
        self._parents.append(parent)
        bad = parent / "not-a-run-id"
        bad.mkdir()
        self.place(bad, (WITNESS / "count_n6.request.json").read_bytes())
        self.assertEqual(self.invoke("count", bad), 1)
        self.assert_nothing_trusted(bad)
        marker = parent / LOCAL_MARKER
        marker.mkdir()
        self.place(marker, (WITNESS / "count_n6.request.json").read_bytes())
        self.assertEqual(self.invoke("count", marker), 1)
        self.assert_nothing_trusted(marker)

    def test_wrong_basenames_and_backslash_input(self):
        run = self.fresh()
        request = (WITNESS / "count_n6.request.json").read_bytes()
        self.place(run, request)
        (run / "request.json").write_bytes(request)
        argv_final = [
            "cli", "count", "--input", lexical(run / "input.json"),
            "--output", lexical(run / "output.json"),
        ]
        self.assertEqual(run_command(argv_final, str(run)), 1)
        argv_req = [
            "cli", "count", "--input", lexical(run / "request.json"),
            "--output", lexical(run / "output.json.partial"),
        ]
        self.assertEqual(run_command(argv_req, str(run)), 1)
        backslash = lexical(run / "input.json").replace("/", "\\")
        argv_bs = [
            "cli", "count", "--input", backslash,
            "--output", lexical(run / "output.json.partial"),
        ]
        self.assertEqual(run_command(argv_bs, str(run)), 1)
        self.assert_nothing_trusted(run)

    def test_missing_input_and_stale_names(self):
        run = self.fresh()
        self.assertEqual(self.invoke("count", run), 1)
        self.assert_nothing_trusted(run)
        self.place(run, (WITNESS / "count_n6.request.json").read_bytes())
        (run / "output.json.partial").write_bytes(b"stale-partial")
        self.assertEqual(self.invoke("count", run), 1)
        self.assertEqual((run / "output.json.partial").read_bytes(), b"stale-partial")
        (run / "output.json.partial").unlink()
        (run / "output.json").write_bytes(b"stale-final")
        self.assertEqual(self.invoke("count", run), 1)
        self.assertEqual((run / "output.json").read_bytes(), b"stale-final")
        (run / "output.json").unlink()
        (run / "problems.csv").write_bytes(b"stale-csv")
        self.assertEqual(self.invoke("count", run), 1)
        self.assertEqual((run / "problems.csv").read_bytes(), b"stale-csv")

    def test_parent_mismatch(self):
        run = self.fresh()
        other = self.fresh()
        request = (WITNESS / "count_n6.request.json").read_bytes()
        self.place(other, request)
        argv = [
            "cli", "count", "--input", lexical(other / "input.json"),
            "--output", lexical(run / "output.json.partial"),
        ]
        self.assertEqual(run_command(argv, str(run)), 1)
        self.assert_nothing_trusted(run)

    def test_hard_linked_input(self):
        run = self.fresh()
        request = (WITNESS / "count_n6.request.json").read_bytes()
        self.place(run, request)
        try:
            os.link(run / "input.json", run / "alias.json")
        except OSError as error:
            self.skipTest("hard link unavailable: " + str(error))
        self.assertEqual(self.invoke("count", run), 1)
        self.assert_nothing_trusted(run)

    def test_symlink_input_or_skip(self):
        run = self.fresh()
        target = run / "real.json"
        target.write_bytes((WITNESS / "count_n6.request.json").read_bytes())
        try:
            os.symlink(target, run / "input.json")
        except OSError as error:
            winerror = getattr(error, "winerror", None)
            self.skipTest("symlink unavailable: " + str(winerror or error))
        self.assertEqual(self.invoke("count", run), 1)
        self.assert_nothing_trusted(run)

    def test_dangling_partial_or_skip(self):
        run = self.fresh()
        self.place(run, (WITNESS / "count_n6.request.json").read_bytes())
        try:
            os.symlink(run / "missing-target", run / "output.json.partial")
        except OSError as error:
            winerror = getattr(error, "winerror", None)
            self.skipTest("symlink unavailable: " + str(winerror or error))
        self.assertEqual(self.invoke("count", run), 1)
        self.assertTrue((run / "output.json.partial").is_symlink())

    def test_linked_ancestor_or_skip(self):
        parent = Path(tempfile.mkdtemp(prefix="p01cli"))
        self._parents.append(parent)
        real = parent / "real"
        real.mkdir()
        run_id = secrets.token_hex(16)
        target = real / run_id
        target.mkdir()
        link = parent / "link"
        try:
            os.symlink(real, link, target_is_directory=True)
        except OSError as error:
            winerror = getattr(error, "winerror", None)
            self.skipTest("symlink unavailable: " + str(winerror or error))
        run = link / run_id
        self.place(target, (WITNESS / "count_n6.request.json").read_bytes())
        input_spell = unresolved(run / "input.json")
        output_spell = unresolved(run / "output.json.partial")
        cwd_spell = unresolved(run)
        self.assertIn("/link/", input_spell)
        self.assertIn("/link/", output_spell)
        self.assertIn("/link/", cwd_spell)
        argv = [
            "cli", "count", "--input", input_spell,
            "--output", output_spell,
        ]
        with patch("project01_ordered_units.cli.wrap") as wrapped:
            code = run_command(argv, cwd_spell)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()
        self.assertFalse((target / "output.json.partial").exists())
        self.assertFalse((target / "problems.csv").exists())
        self.assertFalse((target / "output.json").exists())

    def test_identity_unavailable_injection(self):
        run = self.fresh()
        request = (WITNESS / "count_n6.request.json").read_bytes()
        self.place(run, request)
        with patch("project01_ordered_units.cli.file_identity", return_value=UNKNOWN):
            code = self.invoke("count", run)
        self.assertEqual(code, 1)
        self.assert_nothing_trusted(run)

    def test_path_longer_than_max_path(self):
        run = self.fresh()
        self.place(run, (WITNESS / "count_n6.request.json").read_bytes())
        long_name = "a" * 180
        long_input = lexical(run) + "/" + long_name + "/input.json"
        argv = [
            "cli", "count", "--input", long_input,
            "--output", lexical(run / "output.json.partial"),
        ]
        self.assertEqual(run_command(argv, str(run)), 1)
        self.assert_nothing_trusted(run)

    def test_windows_case_alias_if_platform_folds(self):
        if os.name != "nt":
            self.skipTest("Windows case alias not executed on this host")
        run = self.fresh()
        request = (WITNESS / "count_n1.request.json").read_bytes()
        expected = (WITNESS / "count_n1.result.json").read_bytes()
        self.place(run, request)
        aliased = lexical(run)
        drive, rest = aliased[:1], aliased[1:]
        aliased = drive.swapcase() + rest
        argv = [
            "cli", "count", "--input", aliased + "/input.json",
            "--output", aliased + "/output.json.partial",
        ]
        code = run_command(argv, str(run))
        self.assertEqual(code, 0)
        self.assertEqual((run / "output.json.partial").read_bytes(), expected)


class TestCliAdmission(CliHarness):
    def _wrap_count(self, command, run, request):
        with patch("project01_ordered_units.cli.wrap", wraps=__import__(
            "project01_ordered_units.wrapper", fromlist=["wrap"]
        ).wrap) as wrapped:
            code = self.invoke(command, run, request)
        return code, wrapped.call_count

    def test_four_pins_and_composition_and_same_n(self):
        cases = [
            ("count", (WITNESS / "count_n1.request.json").read_bytes(), 0),
            ("describe", (WITNESS / "describe_n4_cut2.request.json").read_bytes(), 0),
            ("count", (WITNESS / "count_n6.request.json").read_bytes(), 0),
            ("join-meet", (WITNESS / "joinmeet_n12.request.json").read_bytes(), 0),
            ("describe", (WITNESS / "describe_comp_31.request.json").read_bytes(), 0),
            ("describe", encode_request(4, "DescribeRequest", {
                "chains": [
                    {"chain_id": "a", "n": 4, "cuts": []},
                    {"chain_id": "b", "n": 4, "cuts": []},
                ],
            }), 0),
        ]
        for command, request, expected in cases:
            with self.subTest(command=command, expected=expected):
                run = self.fresh()
                code, wraps = self._wrap_count(command, run, request)
                self.assertEqual(code, expected)
                self.assertEqual(wraps, 1)
                self.assert_no_final(run)

    def test_scope_and_malformed_refusals_exit_2(self):
        cases = [
            ("describe", encode_request(4, "DescribeRequest", {
                "chains": [
                    {"chain_id": "a", "n": 4, "cuts": []},
                    {"chain_id": "b", "n": 6, "cuts": []},
                ],
            })),
            ("describe", encode_request(4, "DescribeRequest", {"chains": []})),
            ("describe", encode_request(4, "DescribeRequest", {
                "chains": [{"chain_id": "a", "n": 4, "cuts": []}],
                "compositions": [{"chain_id": "b", "parts": [4]}],
            })),
            ("count", encode_request(1, "CountRequest", {"n": 8})),
            ("count", encode_request(1, "CountRequest", {"n": 333})),
            ("count", (
                b'{"format":"machine_exchange","format_version":"1.0.0",'
                b'"payload":{"n":0,"type":"CountRequest"},'
                b'"schema":"project01.io","schema_version":"1.0.0"}'
            )),
            ("join-meet", (WITNESS / "joinmeet_n12_src.request.json").read_bytes()),
        ]
        for command, request in cases:
            with self.subTest(command=command):
                run = self.fresh()
                with patch("project01_ordered_units.wrapper.chain_from_cuts") as cuts, patch(
                    "project01_ordered_units.wrapper.chain_from_composition"
                ) as comp, patch("project01_ordered_units.wrapper.partition_count") as counted:
                    code, wraps = self._wrap_count(command, run, request)
                    cuts.assert_not_called()
                    comp.assert_not_called()
                    counted.assert_not_called()
                self.assertEqual(code, 2)
                self.assertEqual(wraps, 1)
                self.assertTrue((run / "output.json.partial").is_file())
                self.assertTrue((run / "problems.csv").is_file())
                self.assert_no_final(run)

    def test_float_n_and_unknown_metadata_and_digest_field(self):
        run = self.fresh()
        raw = (
            b'{"format":"machine_exchange","format_version":"1.0.0",'
            b'"payload":{"n":6.0,"type":"CountRequest"},'
            b'"schema":"project01.io","schema_version":"1.0.0"}'
        )
        code, wraps = self._wrap_count("count", run, raw)
        self.assertEqual(code, 2)
        self.assertEqual(wraps, 1)
        run = self.fresh()
        raw = (
            b'{"format":"machine_exchange","format_version":"1.0.0",'
            b'"payload":{"n":6,"type":"CountRequest"},'
            b'"schema":"project01.io","schema_version":"1.0.0","extra":1}'
        )
        code, wraps = self._wrap_count("count", run, raw)
        self.assertEqual(code, 2)
        self.assertEqual(wraps, 1)
        run = self.fresh()
        raw = (
            b'{"format":"machine_exchange","format_version":"1.0.0",'
            b'"payload":{"n":6,"type":"CountRequest"},'
            b'"schema":"project01.io","schema_version":"1.0.0",'
            b'"rules_sha256":"ffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffffff"}'
        )
        code, wraps = self._wrap_count("count", run, raw)
        self.assertEqual(code, 2)
        self.assertEqual(wraps, 1)

    def test_overflow_composition_sum_exit_1(self):
        run = self.fresh()
        request = encode_request(1, "DescribeRequest", {
            "compositions": [{"chain_id": "c", "parts": [10**100 - 1, 1]}],
        })
        with patch("project01_ordered_units.wrapper.chain_from_composition") as comp:
            code, wraps = self._wrap_count("describe", run, request)
            comp.assert_not_called()
        self.assertEqual(code, 1)
        self.assertEqual(wraps, 1)
        error = (run / "output.json.partial").read_bytes()
        self.assertIn(b"composition sum exceeds 100 digits", error)
        self.assertFalse((run / "problems.csv").exists())
        self.assert_no_final(run)

    def test_d_zero_exit_2(self):
        run = self.fresh()
        request = (
            b'{"format":"machine_exchange","format_version":"1.0.0",'
            b'"payload":{"d":0,"n":4,"type":"EqualPartitionsRequest"},'
            b'"schema":"project01.io","schema_version":"1.0.0"}'
        )
        code, wraps = self._wrap_count("equal-partitions", run, request)
        self.assertEqual(code, 2)
        self.assertEqual(wraps, 1)

    def test_success_wraps_once(self):
        run = self.fresh()
        request = (WITNESS / "count_n6.request.json").read_bytes()
        code, wraps = self._wrap_count("count", run, request)
        self.assertEqual(code, 0)
        self.assertEqual(wraps, 1)


class TestCliReads(CliHarness):
    def test_exact_limit_preserves_original_bytes(self):
        run = self.fresh()
        data = b"x" * BYTE_LIMIT
        path = run / "input.json"
        path.write_bytes(data)
        observed = bounded_ordinary_read(lexical(path))
        self.assertEqual(observed, data)
        from project01_ordered_units import cli as cli_mod
        self.assertEqual(cli_mod.LAST_READ_COUNT, BYTE_LIMIT)

    def test_limit_plus_one_and_larger_file_read_cap(self):
        run = self.fresh()
        path = run / "input.json"
        path.write_bytes(b"y" * (BYTE_LIMIT + 1))
        observed = bounded_ordinary_read(lexical(path))
        self.assertEqual(len(observed), BYTE_LIMIT + 1)
        from project01_ordered_units import cli as cli_mod
        self.assertEqual(cli_mod.LAST_READ_COUNT, BYTE_LIMIT + 1)
        path.write_bytes(b"z" * (BYTE_LIMIT + 50))
        observed = bounded_ordinary_read(lexical(path))
        self.assertEqual(len(observed), BYTE_LIMIT + 1)
        self.assertEqual(cli_mod.LAST_READ_COUNT, BYTE_LIMIT + 1)

    def test_oversize_document_exit_2(self):
        run = self.fresh()
        request = b"{" + (b"a" * BYTE_LIMIT)
        self.assertGreaterEqual(len(request), BYTE_LIMIT + 1)
        code = self.invoke("count", run, request)
        self.assertEqual(code, 2)
        self.assertTrue((run / "problems.csv").is_file())
        self.assert_no_final(run)

    def test_short_reads_and_eof(self):
        run = self.fresh()
        path = run / "input.json"
        payload = b"abcdef"
        path.write_bytes(payload)
        real_read = os.read

        def short(fd, n):
            return real_read(fd, 1 if n > 1 else n)

        with patch("project01_ordered_units.cli.os.read", side_effect=short):
            observed = bounded_ordinary_read(lexical(path))
        self.assertEqual(observed, payload)
        from project01_ordered_units import cli as cli_mod
        self.assertEqual(cli_mod.LAST_READ_COUNT, len(payload))

    def test_read_close_failure_injection(self):
        run = self.fresh()
        path = run / "input.json"
        path.write_bytes((WITNESS / "count_n6.request.json").read_bytes())
        real_close = os.close

        def boom(fd):
            real_close(fd)
            raise OSError("close failed")

        with patch("project01_ordered_units.cli.os.close", side_effect=boom):
            observed = bounded_ordinary_read(lexical(path))
        self.assertIsNone(observed)

    def test_input_read_failure_exits_1_wrap_0(self):
        run = self.fresh()
        self.place(run, (WITNESS / "count_n6.request.json").read_bytes())
        with patch("project01_ordered_units.cli.bounded_ordinary_read", return_value=None), patch(
            "project01_ordered_units.cli.wrap"
        ) as wrapped:
            code = self.invoke("count", run)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()
        self.assertTrue((run / "output.json.partial").is_file())
        self.assertFalse((run / "problems.csv").exists())


class TestCliTrustFaults(CliHarness):
    def test_missing_pin_file_wrap_0(self):
        run = self.fresh()
        self.place(run, (WITNESS / "count_n6.request.json").read_bytes())
        with patch("project01_ordered_units.cli._read_trusted_file", return_value=None), patch(
            "project01_ordered_units.cli.wrap"
        ) as wrapped:
            code = self.invoke("count", run)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()

    def test_digest_mismatch_wrap_0(self):
        run = self.fresh()
        self.place(run, (WITNESS / "count_n6.request.json").read_bytes())
        with patch("project01_ordered_units.cli.hashlib.sha256") as hashed, patch(
            "project01_ordered_units.cli.wrap"
        ) as wrapped:
            hashed.return_value.hexdigest.return_value = "0" * 64
            code = self.invoke("count", run)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()

    def test_failed_bootstrap_and_nonbootstrap_check(self):
        run = self.fresh()
        self.place(run, (WITNESS / "count_n6.request.json").read_bytes())
        failed = CheckReport(False, (), b"")
        with patch("project01_ordered_units.cli.check", return_value=failed), patch(
            "project01_ordered_units.cli.wrap"
        ) as wrapped:
            code = self.invoke("count", run)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()

        calls = {"n": 0}
        real_check = __import__("machine_sorter", fromlist=["check"]).check

        def second_fails(rules, architecture):
            calls["n"] += 1
            if calls["n"] == 1:
                return real_check(rules, architecture)
            return CheckReport(False, (), b"")

        run = self.fresh()
        self.place(run, (WITNESS / "count_n6.request.json").read_bytes())
        with patch("project01_ordered_units.cli.check", side_effect=second_fails), patch(
            "project01_ordered_units.cli.wrap"
        ) as wrapped:
            code = self.invoke("count", run)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()

    def test_check_rejection_registryfault_and_unexpected_type(self):
        request = (WITNESS / "count_n6.request.json").read_bytes()
        rejection = __import__("machine_exchange", fromlist=["rejection_package", "fault"])
        packed = rejection.rejection_package([
            rejection.fault("type-constraint", "/cli", message="check rejected"),
        ])
        fault = object.__new__(RegistryFault)
        for label, value in (
            ("rejection", packed),
            ("registry", fault),
            ("other", "nope"),
        ):
            with self.subTest(label=label):
                run = self.fresh()
                self.place(run, request)
                with patch("project01_ordered_units.cli.check", return_value=value), patch(
                    "project01_ordered_units.cli.wrap"
                ) as wrapped:
                    code = self.invoke("count", run)
                self.assertEqual(code, 1)
                wrapped.assert_not_called()

    def test_missing_registry_and_registryfault_and_unexpected_decode(self):
        request = (WITNESS / "count_n6.request.json").read_bytes()
        run = self.fresh()
        self.place(run, request)
        with patch("project01_ordered_units.cli.registry_for", side_effect=KeyError("missing")), patch(
            "project01_ordered_units.cli.wrap"
        ) as wrapped:
            code = self.invoke("count", run)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()

        fault = object.__new__(RegistryFault)
        run = self.fresh()
        self.place(run, request)
        with patch("project01_ordered_units.cli.decode_document", return_value=fault), patch(
            "project01_ordered_units.cli.wrap"
        ) as wrapped:
            code = self.invoke("count", run)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()

        run = self.fresh()
        self.place(run, request)
        with patch("project01_ordered_units.cli.decode_document", return_value="nope"), patch(
            "project01_ordered_units.cli.wrap"
        ) as wrapped:
            code = self.invoke("count", run)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()

    def test_unexpected_document_payload(self):
        request = (WITNESS / "count_n6.request.json").read_bytes()
        run = self.fresh()
        self.place(run, request)

        class Fake:
            payload = "not-tagged"

        with patch("project01_ordered_units.cli.decode_document", return_value=Fake()), patch(
            "project01_ordered_units.cli.Document", Fake
        ), patch("project01_ordered_units.cli.wrap") as wrapped:
            # type(decoded) is not Document, so this is already unexpected class
            code = self.invoke("count", run)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()

    def test_genuine_rejection_wraps_once(self):
        run = self.fresh()
        request = b"{"
        code, wraps = TestCliAdmission._wrap_count(self, "count", run, request)
        self.assertEqual(code, 2)
        self.assertEqual(wraps, 1)


class TestCliWrites(CliHarness):
    def _bound(self, run: Path) -> Bound:
        from project01_ordered_units.cli import _path_contract
        self.place(run, (WITNESS / "count_n6.request.json").read_bytes())
        bound = _path_contract(
            lexical(run / "input.json"),
            lexical(run / "output.json.partial"),
            str(run),
        )
        self.assertIsNotNone(bound)
        return bound

    def test_success_write_failure_injection(self):
        run = self.fresh()
        bound = self._bound(run)
        with patch("project01_ordered_units.cli.create_exclusive", return_value="filesystem"):
            code = write_outcome(WrapperOutcome("success", result_bytes=b"abc"), bound)
        self.assertEqual(code, 1)
        self.assertFalse((run / "output.json").exists())

    def test_success_close_failure_from_create_exclusive(self):
        run = self.fresh()
        bound = self._bound(run)
        with patch("project01_ordered_units.cli.create_exclusive", side_effect=OSError("close")):
            code = write_outcome(WrapperOutcome("success", result_bytes=b"abc"), bound)
        self.assertEqual(code, 1)

    def test_refusal_error_write_failure_not_exit_2(self):
        run = self.fresh()
        bound = self._bound(run)
        with patch("project01_ordered_units.cli.create_exclusive", return_value="filesystem"):
            code = write_outcome(
                WrapperOutcome("input-refusal", error_bytes=b"err", csv_bytes=b"csv"),
                bound,
            )
        self.assertEqual(code, 1)
        self.assertFalse((run / "problems.csv").exists())

    def test_refusal_csv_write_failure_preserves_error(self):
        run = self.fresh()
        bound = self._bound(run)
        calls = {"n": 0}
        real = __import__("machine_runner.paths", fromlist=["create_exclusive"]).create_exclusive

        def second_fails(path, data):
            calls["n"] += 1
            if calls["n"] == 1:
                return real(path, data)
            return "filesystem"

        with patch("project01_ordered_units.cli.create_exclusive", side_effect=second_fails):
            code = write_outcome(
                WrapperOutcome("input-refusal", error_bytes=b"err-bytes", csv_bytes=b"csv-bytes"),
                bound,
            )
        self.assertEqual(code, 1)
        self.assertEqual((run / "output.json.partial").read_bytes(), b"err-bytes")
        self.assertFalse((run / "problems.csv").exists())

    def test_malformed_outcome_and_empty_bytes(self):
        run = self.fresh()
        bound = self._bound(run)
        code = write_outcome(WrapperOutcome("success", result_bytes=b""), bound)
        self.assertEqual(code, 1)
        run = self.fresh()
        bound = self._bound(run)
        code = write_outcome(WrapperOutcome("weird", result_bytes=b"abc"), bound)
        self.assertEqual(code, 1)
        run = self.fresh()
        bound = self._bound(run)
        code = write_outcome("not-an-outcome", bound)
        self.assertEqual(code, 1)

    def test_error_factory_failure_exits_1(self):
        run = self.fresh()
        bound = self._bound(run)
        from project01_ordered_units.cli import internal_failure
        with patch("project01_ordered_units.cli.rejection_package", side_effect=RuntimeError("factory")):
            code = internal_failure(bound, "input read failed")
        self.assertEqual(code, 1)
        self.assertFalse((run / "output.json.partial").exists())

    def test_internal_failure_without_error_bytes(self):
        run = self.fresh()
        bound = self._bound(run)
        code = write_outcome(WrapperOutcome("internal-failure"), bound)
        self.assertEqual(code, 1)
        self.assertFalse((run / "output.json.partial").exists())

    def test_stdout_is_not_the_result(self):
        run = self.fresh()
        request = (WITNESS / "count_n1.request.json").read_bytes()
        proc = self.subprocess_invoke("count", run, request)
        self.assertEqual(proc.returncode, 0)
        self.assertEqual(
            (run / "output.json.partial").read_bytes(),
            (WITNESS / "count_n1.result.json").read_bytes(),
        )
        self.assertNotEqual(proc.stdout, (run / "output.json.partial").read_bytes())
        self.assert_no_final(run)


class TestCliAssignment22A(CliHarness):
    def test_posix_literal_backslash_cwd_is_not_reinterpreted(self):
        if os.name == "nt":
            self.skipTest("POSIX directory-name backslash not executed on Windows")
        parent = Path(tempfile.mkdtemp(prefix="p01cli"))
        self._parents.append(parent)
        run_id = "0123456789abcdef0123456789abcdef"
        actual = parent / "actual\\nested" / run_id
        actual.mkdir(parents=True)
        target = parent / "actual" / "nested" / run_id
        target.mkdir(parents=True)
        request = (WITNESS / "count_n6.request.json").read_bytes()
        (target / "input.json").write_bytes(request)
        self.assertNotEqual(os.path.realpath(actual), os.path.realpath(target))
        proc = subprocess.run(
            [
                PYTHON,
                "-m",
                "project01_ordered_units.cli",
                "count",
                "--input",
                lexical(target / "input.json"),
                "--output",
                lexical(target / "output.json.partial"),
            ],
            cwd=str(actual),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env={**os.environ, "PYTHONPATH": str(ROOT)},
            check=False,
        )
        self.assertEqual(proc.returncode, 1, proc.stderr.decode("utf-8", "replace"))
        self.assert_nothing_trusted(target)
        self.assert_nothing_trusted(actual)

    def test_missing_decoded_payload_exits_1_wrap_0(self):
        run = self.fresh()
        request = (WITNESS / "count_n6.request.json").read_bytes()
        self.place(run, request)
        with patch("project01_ordered_units.cli.decode_document", return_value=object.__new__(Document)), patch(
            "project01_ordered_units.cli.wrap"
        ) as wrapped:
            code = self.invoke("count", run)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()
        self.assertTrue((run / "output.json.partial").is_file())
        self.assertFalse((run / "problems.csv").exists())
        self.assert_no_final(run)

    def test_missing_check_passed_exits_1_wrap_0(self):
        run = self.fresh()
        request = (WITNESS / "count_n6.request.json").read_bytes()
        self.place(run, request)
        with patch("project01_ordered_units.cli.check", return_value=object.__new__(CheckReport)), patch(
            "project01_ordered_units.cli.wrap"
        ) as wrapped:
            code = self.invoke("count", run)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()
        self.assertTrue((run / "output.json.partial").is_file())
        self.assertFalse((run / "problems.csv").exists())
        self.assert_no_final(run)

    def test_valid_check_and_decode_records_still_succeed(self):
        run = self.fresh()
        request = (WITNESS / "count_n6.request.json").read_bytes()
        expected = (WITNESS / "count_n6.result.json").read_bytes()
        code = self.invoke("count", run, request)
        self.assertEqual(code, 0)
        self.assertEqual((run / "output.json.partial").read_bytes(), expected)

    def test_neighboring_trusted_shape_faults_exit_1_wrap_0(self):
        request = (WITNESS / "count_n6.request.json").read_bytes()
        incomplete_report = object.__new__(CheckReport)
        object.__setattr__(incomplete_report, "passed", True)
        incomplete_tagged = object.__new__(Tagged)
        incomplete_document = object.__new__(Document)
        object.__setattr__(incomplete_document, "payload", incomplete_tagged)
        cases = [
            ("check-missing-rows", "check", incomplete_report),
            ("decode-incomplete-tagged", "decode_document", incomplete_document),
            ("decode-incomplete-rejection", "decode_document", object.__new__(Rejection)),
        ]
        for label, api, value in cases:
            with self.subTest(label=label):
                run = self.fresh()
                self.place(run, request)
                with patch("project01_ordered_units.cli." + api, return_value=value), patch(
                    "project01_ordered_units.cli.wrap"
                ) as wrapped:
                    code = self.invoke("count", run)
                self.assertEqual(code, 1)
                wrapped.assert_not_called()

        run = self.fresh()
        self.place(run, request)
        with patch("project01_ordered_units.cli.generate", return_value=["not-a-mapping"]), patch(
            "project01_ordered_units.cli.wrap"
        ) as wrapped:
            code = self.invoke("count", run)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()

        run = self.fresh()
        self.place(run, request)
        bad_pins = {
            name: dict(row) for name, row in __import__(
                "project01_ordered_units.wrapper", fromlist=["APPROVED_PINS"]
            ).APPROVED_PINS.items()
        }
        bad_pins["p01.n1"]["declared_n"] = True
        with patch("project01_ordered_units.cli.APPROVED_PINS", bad_pins), patch(
            "project01_ordered_units.cli.wrap"
        ) as wrapped:
            code = self.invoke("count", run)
        self.assertEqual(code, 1)
        wrapped.assert_not_called()

    def test_malformed_outcome_status_shapes_exit_1(self):
        cases = [
            WrapperOutcome([], result_bytes=b"bad"),
            object.__new__(WrapperOutcome),
            WrapperOutcome(type("Status", (str,), {})("success"), result_bytes=b"bad"),
            WrapperOutcome("success"),
            WrapperOutcome("success", result_bytes="not-bytes"),
            WrapperOutcome(1, result_bytes=b"bad"),
        ]
        for outcome in cases:
            with self.subTest(outcome=outcome):
                run = self.fresh()
                bound = TestCliWrites._bound(self, run)
                code = write_outcome(outcome, bound)
                self.assertEqual(code, 1)
                partial = run / "output.json.partial"
                if partial.exists():
                    self.assertNotEqual(partial.read_bytes(), b"bad")
                self.assertFalse((run / "output.json").exists())

        run = self.fresh()
        self.place(run, (WITNESS / "count_n6.request.json").read_bytes())
        with patch(
            "project01_ordered_units.cli.wrap",
            return_value=WrapperOutcome(type("Status", (str,), {})("success"), result_bytes=b"bad"),
        ):
            code = self.invoke("unknown", run)
        self.assertEqual(code, 1)
        partial = run / "output.json.partial"
        if partial.exists():
            self.assertNotEqual(partial.read_bytes(), b"bad")
        self.assertFalse((run / "output.json").exists())


class TestCliAssignment22B(CliHarness):
    def test_malformed_error_factory_record_exits_1_once(self):
        run = self.fresh()
        self.place(run, (WITNESS / "count_n6.request.json").read_bytes())
        with patch("project01_ordered_units.cli.wrap", return_value=None), patch(
            "project01_ordered_units.cli.rejection_package",
            return_value=object.__new__(Rejection),
        ) as factory:
            code = self.invoke("unknown", run)
        self.assertEqual(code, 1)
        self.assertEqual(factory.call_count, 1)
        self.assert_nothing_trusted(run)

    def test_inconsistent_declared_n_exits_1_wrap_0(self):
        request = (WITNESS / "count_n6.request.json").read_bytes()
        from project01_ordered_units.wrapper import APPROVED_PINS
        for rule_set, wrong_n in (
            ("p01.n1", 4),
            ("p01.n4", 1),
            ("p01.n6", 4),
            ("p01.n12", 6),
        ):
            with self.subTest(rule_set=rule_set):
                run = self.fresh()
                self.place(run, request)
                pins = {name: dict(row) for name, row in APPROVED_PINS.items()}
                pins[rule_set]["declared_n"] = wrong_n
                with patch("project01_ordered_units.cli.APPROVED_PINS", pins), patch(
                    "project01_ordered_units.cli.wrap"
                ) as wrapped:
                    code = self.invoke("count", run)
                self.assertEqual(code, 1)
                wrapped.assert_not_called()
                self.assertTrue((run / "output.json.partial").is_file())
                self.assertFalse((run / "problems.csv").exists())
                self.assert_no_final(run)

    def test_malformed_internal_outcome_does_not_write_trusted_bytes(self):
        run = self.fresh()
        self.place(run, (WITNESS / "count_n6.request.json").read_bytes())
        with patch(
            "project01_ordered_units.cli.wrap",
            return_value=WrapperOutcome(
                "internal-failure",
                result_bytes=b"incompatible",
                error_bytes=b"bad",
                csv_bytes="not bytes",
            ),
        ), patch(
            "project01_ordered_units.cli.rejection_package",
            wraps=__import__("project01_ordered_units.cli", fromlist=["rejection_package"]).rejection_package,
        ) as factory:
            code = self.invoke("unknown", run)
        self.assertEqual(code, 1)
        self.assertEqual(factory.call_count, 1)
        partial = run / "output.json.partial"
        if partial.exists():
            self.assertNotEqual(partial.read_bytes(), b"bad")
        self.assertFalse((run / "problems.csv").exists())
        self.assert_no_final(run)

    def test_valid_records_and_witness_bytes_still_succeed(self):
        run = self.fresh()
        request = (WITNESS / "count_n6.request.json").read_bytes()
        expected = (WITNESS / "count_n6.result.json").read_bytes()
        code = self.invoke("count", run, request)
        self.assertEqual(code, 0)
        self.assertEqual((run / "output.json.partial").read_bytes(), expected)
        self.assert_no_final(run)

    def test_valid_and_invalid_outcome_shapes_for_each_status(self):
        valid = [
            WrapperOutcome("success", result_bytes=b"ok-bytes"),
            WrapperOutcome("input-refusal", error_bytes=b"err-bytes", csv_bytes=b"csv-bytes"),
            WrapperOutcome("internal-failure"),
            WrapperOutcome("internal-failure", error_bytes=b"err-bytes"),
            WrapperOutcome("internal-failure", error_bytes=b"err-bytes", csv_bytes=b"csv-bytes"),
        ]
        expected_codes = [0, 2, 1, 1, 1]
        for outcome, expected in zip(valid, expected_codes):
            with self.subTest(valid=outcome.status, error=outcome.error_bytes, csv=outcome.csv_bytes):
                run = self.fresh()
                bound = TestCliWrites._bound(self, run)
                code = write_outcome(outcome, bound)
                self.assertEqual(code, expected)
                if outcome.status == "success":
                    self.assertEqual((run / "output.json.partial").read_bytes(), b"ok-bytes")
                elif outcome.status == "input-refusal":
                    self.assertEqual((run / "output.json.partial").read_bytes(), b"err-bytes")
                    self.assertEqual((run / "problems.csv").read_bytes(), b"csv-bytes")
                elif outcome.error_bytes is None:
                    self.assertFalse((run / "output.json.partial").exists())
                    self.assertFalse((run / "problems.csv").exists())
                else:
                    self.assertEqual((run / "output.json.partial").read_bytes(), b"err-bytes")
                    self.assertFalse((run / "problems.csv").exists())
                self.assert_no_final(run)

        invalid = [
            WrapperOutcome("success", result_bytes=b"ok-bytes", error_bytes=b"err-bytes"),
            WrapperOutcome("input-refusal", error_bytes=b"err-bytes"),
            WrapperOutcome("internal-failure", result_bytes=b"incompatible", error_bytes=b"bad"),
            WrapperOutcome("internal-failure", error_bytes=b""),
            WrapperOutcome("internal-failure", error_bytes=b"err-bytes", csv_bytes=b""),
            WrapperOutcome("internal-failure", csv_bytes="not bytes"),
        ]
        for outcome in invalid:
            with self.subTest(invalid=outcome):
                run = self.fresh()
                bound = TestCliWrites._bound(self, run)
                code = write_outcome(outcome, bound)
                self.assertEqual(code, 1)
                partial = run / "output.json.partial"
                if partial.exists():
                    written = partial.read_bytes()
                    self.assertNotEqual(written, b"ok-bytes")
                    self.assertNotEqual(written, b"bad")
                    self.assertNotEqual(written, b"err-bytes")
                self.assertFalse((run / "output.json").exists())

    def test_neighboring_factory_faults_exit_1_without_retry(self):
        incomplete = object.__new__(Rejection)
        object.__setattr__(incomplete, "faults", ())
        object.__setattr__(incomplete, "error_bytes", b"err-bytes")
        empty_csv = object.__new__(Rejection)
        object.__setattr__(empty_csv, "faults", ())
        object.__setattr__(empty_csv, "error_bytes", b"err-bytes")
        object.__setattr__(empty_csv, "csv_bytes", b"")
        wrong_type = object.__new__(Rejection)
        object.__setattr__(wrong_type, "faults", ())
        object.__setattr__(wrong_type, "error_bytes", "not-bytes")
        object.__setattr__(wrong_type, "csv_bytes", b"csv-bytes")
        cases = [incomplete, empty_csv, wrong_type, "not-a-rejection"]
        from project01_ordered_units.cli import internal_failure
        for packed in cases:
            with self.subTest(packed=packed):
                run = self.fresh()
                bound = TestCliWrites._bound(self, run)
                with patch("project01_ordered_units.cli.rejection_package", return_value=packed) as factory:
                    code = internal_failure(bound, "outcome shape invalid")
                self.assertEqual(code, 1)
                self.assertEqual(factory.call_count, 1)
                self.assert_nothing_trusted(run)

    def test_valid_factory_still_writes_canonical_error(self):
        run = self.fresh()
        bound = TestCliWrites._bound(self, run)
        from project01_ordered_units.cli import internal_failure
        code = internal_failure(bound, "outcome shape invalid")
        self.assertEqual(code, 1)
        self.assertTrue((run / "output.json.partial").is_file())
        self.assertFalse((run / "problems.csv").exists())
        self.assert_no_final(run)


if __name__ == "__main__":
    unittest.main()
