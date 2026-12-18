"""Assignment 14A acceptance fixtures.

These tests own the probes from the independent review and the
examples Assignment 14 had not executed. They do not replace
``test_sorter.py``.
"""

import hashlib
import importlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from threading import Event, Thread
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

from machine_exchange import (
    Document,
    Rejection,
    decode_document,
    encode_document,
    incoming,
    input_item,
    provenance,
    tagged,
)
from machine_sorter import assemble, check, generate, load, route, store
from machine_sorter.container import open_container
from machine_sorter.route import PresentSource, StageContext, verify_sources
from machine_sorter.schemas import ledger_schema
from machine_sorter.support import WriterContext, maybe
from machine_sorter.tests import builders
from machine_sorter.tests.builders import (
    DASH,
    approved,
    bundle_scalar,
    bundle_table,
    cell,
    column,
    command,
    condition,
    edge,
    edge_map,
    foreign,
    key_part,
    literal,
    rat,
    relation,
    rules,
    section,
    step,
    table,
    writer,
)
from machine_sorter.tests.test_sorter import (
    SHA,
    _tagged,
    _token,
    bundle_bytes,
    fixture,
    lexical,
    pair,
    producer_rows,
    route_rules,
)


def _ledger_case():
    """A fresh input-store fixture. Imported inside the call so this module does not collect those tests twice."""

    from machine_sorter.tests.test_sorter import StoreAndLedger
    case = StoreAndLedger()
    case.setUp()
    return case


_FIT_ROWS_CHILD = r"""
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int write_body(const char *output) {
    const char *path = getenv("MMV2_BODY");
    FILE *input;
    FILE *out;
    char buffer[8192];
    size_t count;
    if (output == NULL || path == NULL) {
        return 9;
    }
    input = fopen(path, "rb");
    if (input == NULL) {
        return 9;
    }
    out = fopen(output, "wb");
    if (out == NULL) {
        fclose(input);
        return 9;
    }
    while ((count = fread(buffer, 1, sizeof buffer, input)) > 0) {
        if (fwrite(buffer, 1, count, out) != count) {
            fclose(input);
            fclose(out);
            return 9;
        }
    }
    fclose(input);
    if (fclose(out) != 0) {
        return 9;
    }
    return 0;
}

static const char *flag_value(int argc, char **argv, const char *flag) {
    int index;
    for (index = 2; index < argc - 1; index += 1) {
        if (strcmp(argv[index], flag) == 0) {
            return argv[index + 1];
        }
    }
    return NULL;
}

int main(int argc, char **argv) {
    const char *command = argc > 1 ? argv[1] : "";
    if (strcmp(command, "fit-rows") == 0) {
        return write_body(flag_value(argc, argv, "--output"));
    }
    return 9;
}
"""


def _p02_manifest(name, data):
    """The runner fixture image, named as the P02 fit-rows artifact."""

    document = {
        "artifact_version": "1.0.0",
        "build_recipe": "fixture",
        "bundled": [],
        "component": "P02",
        "files": [{
            "path": name,
            "sha256": hashlib.sha256(data).hexdigest(),
            "size": len(data),
        }],
        "interface_version": "1.0.0",
        "packaging_tool_version": "none",
        "python_version": "fixture",
        "source_commit": "0" * 64,
        "verification_results": "fixture",
    }
    return json.dumps(
        document, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")


def _failed(body):
    packed = approved(body)
    report = check(packed[0], packed[1])
    if type(report) is Rejection:
        raise AssertionError(report)
    return {row.check for row in report.rows if row.actual == "fail"}


def _sounds():
    """§G.7.1 fixture M. Twelve sounds. Six groups are their outer spans."""

    rows = (
        ("row2", 0, 0, rat(0), rat(3, 2)),
        ("row2", 0, 1, rat(3, 2), rat(2)),
        ("row2", 1, 0, rat(2), rat(7, 2)),
        ("row2", 1, 1, rat(7, 2), rat(4)),
        ("row3", 0, 0, rat(4), rat(5)),
        ("row3", 0, 1, rat(5), rat(11, 2)),
        ("row3", 1, 0, rat(11, 2), rat(13, 2)),
        ("row3", 1, 1, rat(13, 2), rat(7)),
        ("row3", 2, 0, rat(7), rat(8)),
        ("row3", 2, 1, rat(8), rat(17, 2)),
        ("row3", 3, 0, rat(17, 2), rat(19, 2)),
        ("row3", 3, 1, rat(19, 2), rat(10)),
    )
    sounds = tuple(
        tagged("Sound", {
            "row_id": row_id,
            "group_index": group,
            "sound_index": index,
            "start": start,
            "end": end,
        })
        for row_id, group, index, start, end in rows
    )
    groups = {}
    for row_id, group, _index, start, end in rows:
        span = groups.setdefault((row_id, group), [start, end])
        if start.numerator * span[0].denominator < span[0].numerator * start.denominator:
            span[0] = start
        if end.numerator * span[1].denominator > span[1].numerator * end.denominator:
            span[1] = end
    group_rows = tuple(
        tagged("Group", {
            "row_id": row_id,
            "group_index": group,
            "span_start": span[0],
            "span_end": span[1],
        })
        for (row_id, group), span in groups.items()
    )
    return sounds, group_rows


def _i04_rules():
    return rules(
        "project02.io", "1.0.0", "project02.schema", "1.0.0",
        commands=(
            command("fit-rows", "P02", "FitRowsRequest", "FitRowsResult"),
            command("row1", "P04", "Row1Request", "Row1Result"),
        ),
        tables=(
            table("Row", "P02.T.Row", ("row_id",), ("P02",), ("P04",)),
            table(
                "Sound", "P02.T.Sound",
                ("row_id", "group_index", "sound_index"), ("P02",), ("P04",),
            ),
            table("Group", "P02.T.Group", ("row_id", "group_index"), ("P02",), ("P04",)),
        ),
        columns=(
            column("Row", "row_id", 1, "ID", DASH, "required", True),
            column("Row", "phase", 2, "ENUM", DASH, "required", False, enum_values=("A", "B")),
            column("Sound", "row_id", 1, "ID", DASH, "required", True),
            column("Sound", "group_index", 2, "NAT", DASH, "required", True),
            column("Sound", "sound_index", 3, "NAT", DASH, "required", True),
            column("Sound", "start", 4, "TIME", "u", "required", False),
            column("Sound", "end", 5, "TIME", "u", "required", False),
            column("Sound", "attribute", 6, "TEXT", DASH, "optional", False),
            column("Group", "row_id", 1, "ID", DASH, "required", True),
            column("Group", "group_index", 2, "NAT", DASH, "required", True),
            column("Group", "span_start", 3, "TIME", "u", "required", False),
            column("Group", "span_end", 4, "TIME", "u", "required", False),
        ),
        bundles=(
            bundle_scalar("FitRowsRequest", "n", "NAT", "optional"),
            bundle_table("FitRowsResult", "rows", "Row", "required"),
            bundle_table("FitRowsResult", "sounds", "Sound", "required"),
            bundle_table("FitRowsResult", "groups", "Group", "required"),
            bundle_table("Row1Request", "rows", "Row", "optional"),
            bundle_table("Row1Request", "sounds", "Sound", "optional"),
            bundle_table("Row1Request", "groups", "Group", "optional"),
            bundle_scalar("Row1Result", "value", "NAT", "required"),
        ),
        sections=(
            section("FitRowsRequest", "P02", ("read",), "input", "fit-rows"),
            section("FitRowsResult", "P02", ("read",), "output", "fit-rows"),
            section("Row1Request", "P04", ("read",), "input", "row1"),
            section("Row1Result", "P04", ("read",), "output", "row1"),
        ),
        writers=(
            writer("FitRowsRequest", "in", "fixture"),
            writer("FitRowsResult", "out", "invocation", "P02", "fit-rows"),
            writer("Row1Request", "in", "fixture"),
            writer("Row1Request", "edge", "edge", edge_id="I-04"),
            writer("Row1Result", "out", "invocation", "P04", "row1"),
        ),
        edges=(edge("I-04", "project02.io", "FitRowsResult", "project02.io", "Row1Request"),),
        edge_steps=(
            step("I-04", "rows", 1, "start", table="Row"),
            step("I-04", "rows", 2, "expect", cardinality="one-or-more"),
            step("I-04", "sounds", 1, "start", table="Sound"),
            step("I-04", "sounds", 2, "expect", cardinality="one-or-more"),
            step("I-04", "groups", 1, "start", table="Group"),
            step("I-04", "groups", 2, "expect", cardinality="one-or-more"),
        ),
        edge_maps=(
            edge_map(
                "I-04", "rows", "phase", "Row.phase", "cell", "same-key", "row",
                to_table="Row", to_column="phase",
            ),
            edge_map(
                "I-04", "sounds", "start", "Sound.start", "cell", "same-key", "sound",
                to_table="Sound", to_column="start",
            ),
            edge_map(
                "I-04", "sounds", "end", "Sound.end", "cell", "same-key", "sound",
                to_table="Sound", to_column="end",
            ),
            edge_map(
                "I-04", "sounds", "attribute", "Sound.attribute", "cell", "same-key",
                "sound", to_table="Sound", to_column="attribute",
            ),
            edge_map(
                "I-04", "groups", "span-start", "Group.span_start", "cell", "same-key",
                "group", to_table="Group", to_column="span_start",
            ),
            edge_map(
                "I-04", "groups", "span-end", "Group.span_end", "cell", "same-key",
                "group", to_table="Group", to_column="span_end",
            ),
        ),
    )


def _fit_set_rules():
    """E-S7c. The pipeline starts at Fit, then reaches status."""

    return rules(
        "project02.io", "1.0.0", "project02.schema", "1.0.0",
        commands=(
            command("fit-set", "P02", "FitSetRequest", "FitSetResult"),
            command("take", "P03", "TakeRequest", "TakeResult"),
        ),
        tables=(
            table("Fit", "P02.T.Fit", ("set_id",), ("P02",), ("P03",)),
            table("Lattice", "P02.T.Lattice", ("lattice_id",), ("P02",), ("P03",)),
        ),
        columns=(
            column("Fit", "set_id", 1, "ID", DASH, "required", True),
            column("Fit", "status", 2, "TEXT", DASH, "required", False),
            column("Fit", "lattice_id", 3, "ID", DASH, "optional", False),
            column("Lattice", "lattice_id", 1, "ID", DASH, "required", True),
            column("Lattice", "width", 2, "RAT", "u", "optional", False),
        ),
        bundles=(
            bundle_scalar("FitSetRequest", "n", "NAT", "optional"),
            bundle_table("FitSetResult", "fits", "Fit", "required"),
            bundle_table("FitSetResult", "lattices", "Lattice", "optional"),
            bundle_scalar("TakeRequest", "n", "NAT", "optional"),
            bundle_scalar("TakeResult", "value", "NAT", "required"),
        ),
        sections=(
            section("FitSetRequest", "P02", ("read",), "input", "fit-set"),
            section("FitSetResult", "P02", ("read",), "output", "fit-set"),
            section("TakeRequest", "P03", ("read",), "input", "take"),
            section("TakeResult", "P03", ("read",), "output", "take"),
        ),
        writers=(
            writer("FitSetRequest", "in", "fixture"),
            writer("FitSetResult", "out", "invocation", "P02", "fit-set"),
            writer("TakeRequest", "in", "fixture"),
            writer("TakeRequest", "edge", "edge", edge_id="I-set"),
            writer("TakeResult", "out", "invocation", "P03", "take"),
        ),
        edges=(edge("I-set", "project02.io", "FitSetResult", "project02.io", "TakeRequest"),),
        edge_steps=(
            step("I-set", "main", 1, "start", table="Fit"),
            step(
                "I-set", "main", 2, "filter", column="Fit.set_id",
                values=(literal("s0"),),
            ),
            step("I-set", "main", 3, "expect", cardinality="exactly-one"),
            step(
                "I-set", "main", 4, "status", column="Fit.status",
                ok_values=(literal("fitted"),),
                blocked_values=(literal("unconstrained"),),
            ),
            step(
                "I-set", "main", 5, "join", table="Lattice",
                on_left=("Fit.lattice_id",), on_right=("Lattice.lattice_id",),
            ),
            step("I-set", "main", 6, "expect", cardinality="zero-or-one"),
        ),
        edge_maps=(
            edge_map(
                "I-set", "main", "w", "Lattice.width", "cell", "from-columns", "width",
                to_table="Lattice", to_column="width",
                key_columns=("Lattice.lattice_id",),
            ),
        ),
    )


def _class_rules():
    return rules(
        "project09.io", "1.0.0", "project09.schema", "1.0.0",
        commands=(command("correspond", "P09", "CorrespondRequest", "CorrespondResult"),),
        tables=(table("Class", "P09.T.Class", ("class_id",), ("P09",), ("P09",)),),
        columns=(
            column("Class", "class_id", 1, "ID", DASH, "required", True),
            column("Class", "label", 2, "TEXT", DASH, "required", False),
        ),
        bundles=(
            bundle_table("CorrespondRequest", "classes", "Class", "optional"),
            bundle_scalar("CorrespondResult", "value", "NAT", "required"),
        ),
        sections=(
            section("CorrespondRequest", "P09", ("read",), "input", "correspond"),
            section("CorrespondResult", "P09", ("read",), "output", "correspond"),
        ),
        writers=(
            writer("CorrespondRequest", "in", "fixture"),
            writer("CorrespondResult", "out", "invocation", "P09", "correspond"),
        ),
    )


def _mark_rules():
    return rules(
        "project09.io", "1.0.0", "project09.schema", "1.0.0",
        commands=(command("correspond", "P09", "MarkRequest", "MarkResult"),),
        tables=(table("Mark", "P09.T.Mark", ("width",), ("P09",), ("P09",)),),
        columns=(
            column("Mark", "width", 1, "RAT", "u", "required", True),
            column("Mark", "note", 2, "TEXT", DASH, "required", False),
        ),
        bundles=(
            bundle_table("MarkRequest", "marks", "Mark", "optional"),
            bundle_scalar("MarkResult", "value", "NAT", "required"),
        ),
        sections=(
            section("MarkRequest", "P09", ("read",), "input", "correspond"),
            section("MarkResult", "P09", ("read",), "output", "correspond"),
        ),
        writers=(
            writer("MarkRequest", "in", "fixture"),
            writer("MarkResult", "out", "invocation", "P09", "correspond"),
        ),
    )


def _distinct_keys(records, tag):
    found = []
    for record in records:
        if record.get("tag") == tag:
            key = record.get("key")
            if key not in found:
                found.append(key)
    return found


class IndependentProbes(unittest.TestCase):
    def test_linked_sections_write_nothing_outside(self):
        case = _ledger_case()
        try:
            with tempfile.TemporaryDirectory() as outside:
                try:
                    Path(case.root, "sections").symlink_to(outside, target_is_directory=True)
                except OSError as exc:
                    self.skipTest("symlink privilege is not available: " + str(exc))
                outcome = case.store_input(None)
                written = list(Path(outside).rglob("*"))
                self.assertEqual(written, [])
                self.assertIn(outcome.status, {"unsafe-path", "link-entry"})
        finally:
            case.tearDown()

    def test_linked_ledger_writes_nothing(self):
        case = _ledger_case()
        try:
            with tempfile.TemporaryDirectory() as outside:
                try:
                    Path(case.root, "ledger").symlink_to(outside, target_is_directory=True)
                except OSError as exc:
                    self.skipTest("symlink privilege is not available: " + str(exc))
                outcome = case.store_input(None)
                self.assertEqual(list(Path(outside).rglob("*")), [])
                self.assertIn(outcome.status, {"unsafe-path", "link-entry"})
                self.assertFalse(Path(case.root, "sections").exists())
        finally:
            case.tearDown()

    def test_forged_fixture_hash_stores_nothing(self):
        case = _ledger_case()
        try:
            case.context.fixture_document_sha256 = SHA
            outcome = case.store_input(None)
            self.assertEqual(outcome.status, "not-accepted")
            self.assertEqual(list(Path(case.root).rglob("*.json")), [])
        finally:
            case.tearDown()

    def test_bad_rules_are_not_an_accepted_load(self):
        case = _ledger_case()
        try:
            stored = case.store_input(None)
            self.assertEqual(stored.status, "accepted")
            path = next(Path(case.root, "sections").rglob("*.json"))
            outcome = load(
                "project01.io", "CountRequest", path.stem, case.root, stored.head,
                rule_bytes=b"bad", architecture_bytes=case.packed[1],
                rules_sha256=case.packed[2], architecture_sha256=case.packed[3],
            )
            self.assertNotEqual(getattr(outcome, "status", None), "accepted")
            self.assertEqual(type(outcome).__name__, "Rejection")
        finally:
            case.tearDown()

    def test_removed_file_keeps_its_ledger_identity(self):
        case = _ledger_case()
        try:
            with mock.patch("machine_sorter.store.secrets.token_hex", side_effect=_token):
                first = case.store_input(None)
                path = Path(case._section("in-" + ("ab" * 16)))
                path.unlink()
                second = case.store_input(None)
            self.assertEqual(first.status, "accepted")
            self.assertEqual(second.status, "section-exists")
            self.assertEqual(len(list(Path(case.root, "ledger").glob("*.json"))), 1)
            self.assertFalse(path.exists())
        finally:
            case.tearDown()

    def test_hard_link_load_is_refused(self):
        case = _ledger_case()
        try:
            stored = case.store_input(None)
            self.assertEqual(stored.status, "accepted")
            path = next(Path(case.root, "sections").rglob("*.json"))
            os.link(path, Path(case.root, "extra"))
            outcome = load(
                "project01.io", "CountRequest", path.stem, case.root,
            )
            self.assertEqual(outcome.status, "hard-link")
            self.assertIsNone(outcome.document)
        finally:
            case.tearDown()

    def test_second_store_is_ledger_busy_while_the_lock_is_held(self):
        case = _ledger_case()
        try:
            sorter_store = importlib.import_module("machine_sorter.store")
            original = sorter_store.verify_ledger_snapshot
            entered, release = Event(), Event()
            results = []

            def pause(root):
                entered.set()
                if not release.wait(10):
                    raise RuntimeError("test synchronization timeout")
                return original(root)

            with mock.patch.object(
                sorter_store, "verify_ledger_snapshot", side_effect=pause,
            ):
                thread = Thread(
                    target=lambda: results.append(case.store_input(None).status),
                )
                thread.start()
                try:
                    self.assertTrue(entered.wait(10))
                    other = case.store_input(None)
                    count = len(list(Path(case.root, "sections").rglob("*.json")))
                finally:
                    release.set()
                    thread.join(10)
            self.assertEqual(other.status, "ledger-busy")
            self.assertEqual(count, 0)
            self.assertEqual(results, ["accepted"])
        finally:
            case.tearDown()

    def test_assembled_contributor_file_matches_the_digest(self):
        case = _ledger_case()
        try:
            inner = fixture(case.packed, "count")
            inner.fixture_document_sha256 = hashlib.sha256(case.request).hexdigest()
            assembled = WriterContext(
                "assembled", case.packed[2], contributors=(inner,),
            )
            stored = case.store_input(None, context=assembled)
            self.assertEqual(stored.status, "accepted", getattr(stored, "status", stored))
            entry = decode_document(
                Path(case._ledger(1)).read_bytes(), ledger_schema(),
            )
            digest = entry.payload.get("contributors_sha256")
            sibling = Path(case.root, "ledger", "1.contributors.json")
            self.assertTrue(sibling.is_file())
            body = sibling.read_bytes()
            self.assertEqual(hashlib.sha256(body).hexdigest(), digest)
            loaded = load("project01.io", "CountRequest", entry.payload.get("instance_id"), case.root)
            self.assertEqual(loaded.status, "chain-intact-unanchored")
        finally:
            case.tearDown()


class CollectionAndAssembly(unittest.TestCase):
    def test_es7c_unconstrained_fit_set_is_blocked(self):
        packed = pair(_fit_set_rules())
        document = bundle_bytes(packed, "FitSetResult", {
            "fits": (tagged("Fit", {"set_id": "s0", "status": "unconstrained"}),),
        })
        context = fixture(packed, "fit-set")
        context.kind = "edge"
        context.edge_id = "I-set"
        context.from_run = "b" * 32
        outcome = route(document, "I-set", context, *packed, "P03")
        self.assertEqual(outcome.outcome, "blocked", outcome.csv_bytes)
        self.assertEqual(outcome.step, 4)

    def test_es7d_fixture_m_routes_two_twelve_and_six(self):
        packed = pair(_i04_rules())
        sounds, groups = _sounds()
        document = bundle_bytes(packed, "FitRowsResult", {
            "rows": (
                tagged("Row", {"row_id": "row2", "phase": "A"}),
                tagged("Row", {"row_id": "row3", "phase": "B"}),
            ),
            "sounds": sounds,
            "groups": groups,
        })
        self.assertIsInstance(document, bytes)
        context = fixture(packed, "row1")
        context.kind = "edge"
        context.edge_id = "I-04"
        context.from_run = "b" * 32
        outcome = route(document, "I-04", context, *packed, "P04")
        self.assertEqual(outcome.outcome, "routed", outcome.csv_bytes)
        self.assertEqual(len(_distinct_keys(outcome.records, "Row.phase")), 2)
        self.assertEqual(len(_distinct_keys(outcome.records, "Sound.start")), 12)
        self.assertEqual(len(_distinct_keys(outcome.records, "Group.span_start")), 6)
        self.assertEqual(outcome.problems, ("attribute",) * 12)
        self.assertFalse(outcome.identity_only)
        bare = bundle_bytes(packed, "FitRowsResult", {
            "rows": (tagged("Row", {"row_id": "row2", "phase": "A"}),),
            "sounds": sounds[:1],
            "groups": (),
        })
        missing = route(bare, "I-04", context, *packed, "P04")
        self.assertEqual(missing.outcome, "routing-error")
        self.assertEqual(missing.rejections[0].reason, "one-or-more")

    def test_es7e_waiting_success_and_conflicts(self):
        packed = pair(_class_rules())
        context = fixture(packed, "correspond")
        stage = StageContext("CorrespondRequest", "P09", "correspond")

        def source(name, records):
            data = _tagged(packed, "CorrespondRequest", records)
            ctx = WriterContext(
                "fixture", context.ruleset_sha256, command=context.command,
                fixture_document_sha256=hashlib.sha256(data).hexdigest(),
                to_stage=context.to_stage,
            )
            return PresentSource(name, "fixture", ctx, data)

        one = source("I-20", (
            cell("a", "Class.label", (key_part("class_id", "a"),), "one"),
        ))
        two = source("I-13", (
            cell("b", "Class.label", (key_part("class_id", "b"),), "two"),
        ))
        waiting = assemble((one, two), ("I-20", "I-13", "I-14"), *packed, stage)
        self.assertEqual(waiting.outcome, "waiting")
        three = source("I-14", (
            cell("c", "Class.label", (key_part("class_id", "c"),), "three"),
        ))
        done = assemble((one, two, three), ("I-20", "I-13", "I-14"), *packed, stage)
        self.assertTrue(done.accepted, done.csv_bytes)
        self.assertEqual(len(done.payload.get("classes")), 3)
        clash = source("I-14", (
            cell("a2", "Class.label", (key_part("class_id", "a"),), "one"),
        ))
        conflict = assemble((one, clash), ("I-20", "I-14"), *packed, stage)
        self.assertEqual(conflict.outcome, "contribution-conflict")
        empty_bytes = _tagged(
            packed, "CorrespondRequest", (
                {"record_id": "empty", "kind": "empty-table", "tag": "Class"},
            ),
        )
        empty_context = WriterContext(
            "fixture", context.ruleset_sha256, command=context.command,
            fixture_document_sha256=hashlib.sha256(empty_bytes).hexdigest(),
            to_stage=context.to_stage,
        )
        empty = PresentSource("I-20", "fixture", empty_context, empty_bytes)
        both = assemble((empty, two), ("I-20", "I-13"), *packed, stage)
        self.assertEqual(both.outcome, "contribution-conflict")

    def test_rational_keys_conflict_only_when_equal(self):
        packed = pair(_mark_rules())
        context = fixture(packed, "correspond")
        stage = StageContext("MarkRequest", "P09", "correspond")
        def marked(name, width):
            data = _tagged(packed, "MarkRequest", (
                cell("m" if name == "I-13" else "n", "Mark.note",
                     (key_part("width", width),), "same"),
            ))
            ctx = WriterContext(
                "fixture", context.ruleset_sha256, command=context.command,
                fixture_document_sha256=hashlib.sha256(data).hexdigest(),
                to_stage=context.to_stage,
            )
            return PresentSource(name, "fixture", ctx, data)

        left = marked("I-13", rat(1, 2))
        right = marked("I-14", rat(1, 2))
        same = assemble((left, right), ("I-13", "I-14"), *packed, stage)
        self.assertEqual(same.outcome, "contribution-conflict")
        other = marked("I-14", rat(1, 3))
        distinct = assemble((left, other), ("I-13", "I-14"), *packed, stage)
        self.assertTrue(distinct.accepted, distinct.csv_bytes)

    def test_verify_sources_distinguishes_problems_from_missing_bytes(self):
        packed = pair(route_rules())
        document = bundle_bytes(packed, "FitRowsResult", producer_rows())
        context = fixture(packed, "merge")
        context.kind = "edge"
        context.edge_id = "I-01"
        context.from_run = "b" * 32
        outcome = route(document, "I-01", context, *packed, "P03")
        self.assertEqual(outcome.outcome, "routed")
        self.assertFalse(outcome.problems)
        self.assertFalse(outcome.identity_only)
        container = open_container(*packed)
        producer = decode_document(
            document, (container.registry["FitRowsResult"],),
        )
        problems, identity_only, complete = verify_sources(
            producer, outcome.sources, container.index["edge_maps"],
            b"", container, outcome.records,
        )
        self.assertEqual(problems, ())
        self.assertTrue(identity_only)
        self.assertFalse(complete)


class CheckerFailures(unittest.TestCase):
    def test_s_k1_duplicate_table(self):
        body = _class_rules()
        body["tables"] = body["tables"] + (
            table("Class", "P09.T.Class", ("class_id",), ("P09",), ("P09",)),
        )
        self.assertIn("S.K1", _failed(body))

    def test_s_k2_offset_column(self):
        body = _class_rules()
        body["columns"] = body["columns"] + (
            column("Class", "shift", 3, "OFFSET", DASH, "optional", False),
        )
        self.assertIn("S.K2", _failed(body))

    def test_s_k3_bool_key(self):
        body = _class_rules()
        body["tables"] = (
            table("Class", "P09.T.Class", ("flag",), ("P09",), ("P09",)),
        )
        body["columns"] = (
            column("Class", "flag", 1, "BOOL", DASH, "required", True),
            column("Class", "label", 2, "TEXT", DASH, "required", False),
        )
        self.assertIn("S.K3", _failed(body))

    def test_s_k4_target_columns_differ(self):
        body = _class_rules()
        body["tables"] = body["tables"] + (
            table("Other", "P09.T.Other", ("class_id", "label"), ("P09",), ("P09",)),
        )
        body["columns"] = body["columns"] + (
            column("Other", "class_id", 1, "ID", DASH, "required", True),
            column("Other", "label", 2, "TEXT", DASH, "required", True),
        )
        body["foreign_keys"] = (
            foreign("fk", "Class", ("class_id",), "Other", ("class_id",),
                    "required", "same-bundle"),
        )
        self.assertIn("S.K4", _failed(body))

    def test_s_k5_controller_is_not_enum(self):
        body = _class_rules()
        body["columns"] = (
            column("Class", "class_id", 1, "ID", DASH, "required", True),
            column("Class", "label", 2, "TEXT", DASH, "conditional", False),
        )
        body["conditions"] = (
            condition("Class", "label", "class_id", ("a",)),
        )
        self.assertIn("S.K5", _failed(body))

    def test_s_k6_minimum_above_maximum(self):
        body = _class_rules()
        body["bundles"] = (
            bundle_table("CorrespondRequest", "classes", "Class", "optional", 3, 1),
            bundle_scalar("CorrespondResult", "value", "NAT", "required"),
        )
        self.assertIn("S.K6", _failed(body))

    def test_s_k7_relation_on_text(self):
        body = _class_rules()
        body["relations"] = (
            relation("Class", "order", "class_id", "lt", "label"),
        )
        self.assertIn("S.K7", _failed(body))

    def test_s_k8_table_twice_in_one_pipeline(self):
        body = route_rules()
        body["edge_steps"] = body["edge_steps"] + (
            step("I-01", "main", 9, "start", table="Row"),
        )
        self.assertIn("S.K8", _failed(body))

    def test_s_k9_architecture_disagrees(self):
        body = _class_rules()
        rule_bytes = builders._encode(body)
        arch = {
            "ruleset_id": body["ruleset_id"],
            "version": body["version"],
            "schema": body["schema"],
            "schema_version": body["schema_version"],
        }
        for left, right in builders._ARCH.items():
            if left in body:
                arch[right] = body[left]
        arch["arch_tables"] = (
            table("Class", "P09.T.Other", ("class_id",), ("P09",), ("P09",)),
        )
        report = check(rule_bytes, builders._encode(arch))
        failed = {row.check for row in report.rows if row.actual == "fail"}
        self.assertIn("S.K9", failed)

    def test_s_k10_duplicate_command(self):
        body = _class_rules()
        body["commands"] = body["commands"] + (
            command("correspond", "P09", "CorrespondRequest", "CorrespondResult"),
        )
        self.assertIn("S.K10", _failed(body))


class MetaCrossCheck(unittest.TestCase):
    def test_sv10_trusted_reader_is_not_the_generated_registry(self):
        packed = pair(_class_rules())
        container = open_container(*packed)
        self.assertEqual(container.rules.schema, "machine-sorter.rules")
        self.assertNotEqual(container.rules.schema, "machine-sorter.meta")
        generated = generate(container.rules)
        self.assertIn("CorrespondRequest", generated)
        for registry in generated.values():
            self.assertEqual(registry.schema_id, "project09.schema")
            self.assertNotEqual(registry.schema_id, "machine-sorter.rules")
            self.assertNotEqual(registry.schema_id, "machine-sorter.meta")
        refused = decode_document(packed[0], (generated["CorrespondRequest"],))
        self.assertIsInstance(refused, Rejection)
        from machine_sorter.meta import sv10_status
        status = sv10_status()
        self.assertTrue(status["complete"])
        self.assertEqual(status["schema_id"], "machine-sorter.rules")
        self.assertEqual(status["unrepresentable"], (
            ("EdgeStep", "values", "list-of-Literal"),
            ("EdgeStep", "ok_values", "list-of-Literal"),
            ("EdgeStep", "blocked_values", "list-of-Literal"),
        ))


class FitRowsPublication(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        gcc = shutil.which("gcc")
        if gcc is None:
            raise unittest.SkipTest("gcc is not available")
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = lexical(cls.temp.name)
        source = os.path.join(cls.temp.name, "fit_rows_child.c")
        with open(source, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(_FIT_ROWS_CHILD)
        name = "child.exe" if os.name == "nt" else "child"
        executable = os.path.join(cls.temp.name, "artifact", name)
        os.makedirs(os.path.dirname(executable), exist_ok=True)
        compiled = subprocess.run(
            [gcc, "-O2", "-o", executable, source], capture_output=True,
        )
        if compiled.returncode != 0:
            cls.temp.cleanup()
            raise unittest.SkipTest("gcc failed to compile the runner fixture")
        with open(executable, "rb") as handle:
            image = handle.read()
        manifest = _p02_manifest(name, image)
        manifest_path = os.path.join(cls.temp.name, "manifest.json")
        with open(manifest_path, "wb") as handle:
            handle.write(manifest)
        cls.manifest = manifest
        cls.executable_name = name
        cls.packed = pair(route_rules())
        cls.container = open_container(*cls.packed)

    @classmethod
    def tearDownClass(cls):
        temp = getattr(cls, "temp", None)
        if temp is not None:
            temp.cleanup()

    def _publish(self, payload, marker):
        from machine_runner import Runner, call_digest, call_record
        output = encode_document(incoming(
            self.container.index["schema"], self.container.index["schema_version"],
            tagged("FitRowsResult", payload),
            provenance(
                "P02", "1.0.0", "1.0.0",
                [input_item("input.json", hashlib.sha256(b"{}").hexdigest())],
            ),
        ), (self.container.registry["FitRowsResult"],))
        self.assertIsInstance(output, bytes)
        body = os.path.join(self.temp.name, marker + ".bin")
        with open(body, "wb") as handle:
            handle.write(output)
        os.environ["MMV2_BODY"] = body
        os.environ["MMV2_MARKER"] = os.path.join(self.temp.name, marker)
        call = call_record(
            approved_root=self.root,
            artifact_path=self.root + "/artifact",
            artifact_version="1.0.0",
            command="fit-rows",
            component="P02",
            executable_path=self.executable_name,
            interface_version="1.0.0",
            manifest_path=self.root + "/manifest.json",
            manifest_sha256=hashlib.sha256(self.manifest).hexdigest(),
            schema="project02.schema",
            schema_version="1.0.0",
        )
        runner = Runner([self.container.registry["FitRowsResult"]], [self.root])
        prepared = runner.prepare(call, b"{}", 5000, call_digest(call))
        self.assertIsNotNone(prepared.invocation, prepared.findings)
        result = runner.execute(prepared.run_id)
        self.assertEqual(result.status, "ok", result.status)
        return runner, prepared.invocation, result, output

    def _store(self, runner, invocation, result, output):
        return store(
            "output",
            runner=runner,
            result=result,
            offered_bytes=output,
            expected_invocation=invocation,
            section_root=self.root,
            rule_bytes=self.packed[0],
            architecture_bytes=self.packed[1],
            rules_sha256=self.packed[2],
            architecture_sha256=self.packed[3],
        )

    def test_es12_through_es21_fit_rows_sections(self):
        try:
            payload = producer_rows()
            payload["sources"] = (
                tagged("SourceRef", {
                    "ref_id": "fixture-m",
                    "derived_table": "Lattice",
                    "derived_key": (tagged("KeyPart", {"column": "lattice_id", "text": "row2.G"}),),
                    "role": "lattice_a",
                    "origin": "fixture",
                    "source_document_sha256": "a" * 64,
                    "source_table": "Lattice",
                    "source_key": (tagged("KeyPart", {"column": "lattice_id", "text": "row2.G"}),),
                }),
            )
            runner, invocation, result, output = self._publish(payload, "run-one")
            stored = self._store(runner, invocation, result, output)
            self.assertEqual(stored.status, "accepted", getattr(stored, "csv_bytes", stored))
            final = (
                self.root + "/sections/project02.io/FitRowsResult/"
                + result.run_id + ".json"
            )
            with open(final, "rb") as handle:
                first_bytes = handle.read()
            self.assertEqual(first_bytes, output)
            self.assertIn(b"fixture-m", first_bytes)
            entry = decode_document(
                Path(self.root, "ledger", "1.json").read_bytes(), ledger_schema(),
            )
            self.assertEqual(entry.payload.get("component"), "P02")
            self.assertEqual(entry.payload.get("command"), "fit-rows")
            self.assertEqual(entry.payload.get("run_id"), result.run_id)
            self.assertEqual(entry.payload.get("writer_kind"), "invocation")
            before_ledger = Path(self.root, "ledger", "1.json").read_bytes()
            routed = route(
                first_bytes, "I-01", self._edge(), *self.packed, "P03",
            )
            self.assertEqual(routed.outcome, "routed", routed.csv_bytes)
            with open(final, "rb") as handle:
                self.assertEqual(handle.read(), first_bytes)
            self.assertEqual(Path(self.root, "ledger", "1.json").read_bytes(), before_ledger)
            denied = store(
                "output",
                runner=runner,
                result=SimpleNamespace(
                    component="P03", command="fit-rows", run_id=result.run_id,
                    output_sha256=result.output_sha256,
                ),
                offered_bytes=output,
                expected_invocation=SimpleNamespace(
                    component="P03", command="fit-rows", run_id=result.run_id,
                ),
                section_root=self.root,
                rule_bytes=self.packed[0],
                architecture_bytes=self.packed[1],
                rules_sha256=self.packed[2],
                architecture_sha256=self.packed[3],
            )
            self.assertEqual(denied.status, "unauthorized-writer")
            wrong_command = store(
                "output",
                runner=runner,
                result=SimpleNamespace(
                    component="P02", command="fit-set", run_id="c" * 32,
                    output_sha256=result.output_sha256,
                ),
                offered_bytes=output,
                expected_invocation=SimpleNamespace(
                    component="P02", command="fit-set", run_id="c" * 32,
                ),
                section_root=self.root,
                rule_bytes=self.packed[0],
                architecture_bytes=self.packed[1],
                rules_sha256=self.packed[2],
                architecture_sha256=self.packed[3],
            )
            self.assertEqual(wrong_command.status, "unauthorized-writer")
            self.assertEqual(len(list(Path(self.root, "sections").rglob("*.json"))), 1)
            _runner2, invocation2, result2, output2 = self._publish(producer_rows(), "run-two")
            second = self._store(_runner2, invocation2, result2, output2)
            self.assertEqual(second.status, "accepted", getattr(second, "csv_bytes", second))
            other = (
                self.root + "/sections/project02.io/FitRowsResult/"
                + result2.run_id + ".json"
            )
            self.assertNotEqual(result.run_id, result2.run_id)
            with open(final, "rb") as handle:
                self.assertEqual(handle.read(), first_bytes)
            with open(other, "rb") as handle:
                self.assertEqual(handle.read(), output2)
            anchored = load(
                "project02.io", "FitRowsResult", result2.run_id, self.root,
                trusted_head=second.head,
            )
            self.assertEqual(anchored.status, "accepted")
            repository = os.path.dirname(os.path.dirname(os.path.dirname(
                os.path.abspath(__file__),
            )))
            fresh = subprocess.run(
                [sys.executable, "-c",
                 "from machine_sorter import load\n"
                 "outcome = load(%r, %r, %r, %r, trusted_head=%r)\n"
                 "assert outcome.status == 'accepted', outcome.status\n"
                 "assert outcome.document is not None\n" % (
                     "project02.io", "FitRowsResult", result2.run_id,
                     self.root, second.head,
                 )],
                cwd=repository,
                env={**os.environ, "PYTHONPATH": repository},
                capture_output=True,
            )
            self.assertEqual(fresh.returncode, 0, fresh.stderr)
            original = Path(self.root, "ledger", "2.json").read_bytes()
            broken = bytearray(original)
            broken[20] ^= 1
            Path(self.root, "ledger", "2.json").write_bytes(broken)
            mismatch = load(
                "project02.io", "FitRowsResult", result.run_id, self.root,
                trusted_head=second.head,
            )
            self.assertEqual(mismatch.status, "ledger-mismatch")
            self.assertIsNone(mismatch.document)
            Path(self.root, "ledger", "2.json").write_bytes(original)
        finally:
            os.environ.pop("MMV2_BODY", None)
            os.environ.pop("MMV2_MARKER", None)

    def _edge(self):
        context = fixture(self.packed, "merge")
        context.kind = "edge"
        context.edge_id = "I-01"
        context.from_run = "b" * 32
        return context


if __name__ == "__main__":
    unittest.main()
