"""INFRA-03 acceptance suite. These are implementation tests.

The three design predicates in the Assignment 13A independent script
are not this suite. A predicate pass is not a store.
"""

import hashlib
import os
import shutil
import subprocess
import tempfile
import unittest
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
from machine_sorter import (
    check,
    generate,
    load,
    sort,
    store,
)
from machine_sorter.container import open_container
from machine_sorter.generate import registry_for
from machine_sorter.route import (
    ROUTE_STEPS,
    PresentSource,
    StageContext,
    assemble,
    route,
)
from machine_sorter.schemas import (
    CONTRIBUTORS_ID,
    CONTRIBUTORS_VERSION,
    LEDGER_ID,
    LEDGER_VERSION,
    contributor_schema,
    ledger_schema,
)
from machine_sorter.sort import STEPS, encode_tagged
from machine_sorter.store import TRUNCATION
from machine_sorter.support import compare, maybe
from machine_sorter.tests.builders import (
    DASH,
    approved,
    bundle_scalar,
    bundle_table,
    column,
    command,
    condition,
    edge,
    edge_map,
    fixture_context,
    foreign,
    invocation,
    key_part,
    literal,
    rat,
    relation,
    row_record,
    rules,
    scalar_record,
    section,
    step,
    table,
    writer,
    cell,
)
from machine_sorter.check import CHECKS

RUN = "a" * 32
OTHER = "b" * 32
SHA = "c" * 64
LEDGER_TEXT = (
    '{"format":"machine_exchange","format_version":"1.0.0","payload":'
    '{"bundle":"CountResult","command":"count","component":"P01",'
    '"instance_id":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",'
    '"path":"sections/project01.io/CountResult/aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.json",'
    '"ruleset_id":"project01.io",'
    '"ruleset_sha256":"ba65931fa77cdcc8dafc0205ca1d70ce3bb9e9d5365ebf683e6f744da3e052e7",'
    '"run_id":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","seq":1,'
    '"sha256":"570335c61ac92c21fc724ab50ab2ca7b597efe96c37271892b034a09d35eef97",'
    '"size":28,"type":"SectionRecord","writer_kind":"invocation"},'
    '"schema":"machine-sorter.ledger","schema_version":"1.0.0"}'
)
CONTRIBUTOR_TEXT = (
    '{"format":"machine_exchange","format_version":"1.0.0","payload":'
    '{"contributors":[{"contributor_index":1,"edge_id":"I-01",'
    '"from_run":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb","kind":"edge","seq":1,'
    '"to_stage":"stage-b","type":"Contributor"}],"type":"ContributorList"},'
    '"schema":"machine-sorter.contributors","schema_version":"1.0.0"}'
)


def lexical(path):
    return os.path.abspath(path).replace("\\", "/")


def read_bytes(path):
    with open(path, "rb") as handle:
        return handle.read()


def sound_key(row_id, group, index):
    return (
        key_part("row_id", row_id),
        key_part("group_index", group),
        key_part("sound_index", index),
    )


def pair(body):
    packed = approved(body)
    report = check(packed[0], packed[1])
    if type(report) is Rejection or not getattr(report, "passed", False):
        detail = getattr(report, "csv_bytes", b"")
        raise AssertionError(detail.decode("utf-8", "replace") or repr(report))
    return packed


def fixture(packed, command_name):
    return fixture_context(packed[2], command_name, SHA, "stage-a")


def sort_records(packed, bundle, records, context):
    container = open_container(*packed)
    encoded = encode_tagged(container, bundle, records)
    if type(encoded) is not bytes:
        return encoded
    return sort(encoded, context, *packed)


def bundle_bytes(packed, bundle, fields):
    container = open_container(*packed)
    encoded = encode_document(incoming(
        container.index["schema"], container.index["schema_version"],
        tagged(bundle, fields),
    ), registry_for(container.registry, bundle))
    return encoded


def count_rules():
    return rules(
        "project01.io", "1.0.0", "project01.schema", "1.0.0",
        commands=(command("count", "P01", "CountRequest", "CountResult"),),
        tables=(),
        bundles=(
            bundle_scalar("CountRequest", "n", "POS", "required"),
            bundle_scalar("CountResult", "value", "NAT", "required"),
        ),
        sections=(
            section("CountRequest", "P01", ("read",), "input", "count"),
            section("CountResult", "P01", ("read",), "output", "count"),
        ),
        writers=(
            writer("CountRequest", "in", "fixture"),
            writer("CountResult", "out", "invocation", "P01", "count"),
        ),
    )


def chain_rules():
    return rules(
        "project01.io", "1.0.0", "project01.schema", "1.0.0",
        commands=(command("chain", "P01", "ChainRequest", "ChainResult"),),
        tables=(table("Chain", "P01.T.Chain", ("chain_id",), ("P01",), ("P01",)),),
        columns=(
            column("Chain", "chain_id", 1, "ID", DASH, "required", True),
            column("Chain", "n", 2, "POS", DASH, "required", False),
            column(
                "Chain", "cuts", 3, "LIST", DASH, "optional", False,
                list_item_type="POS", constraints=("S.C.strictly-increasing",),
            ),
            column("Chain", "marks", 4, "LIST", DASH, "optional", False, list_item_type="INT"),
        ),
        bundles=(
            bundle_table("ChainRequest", "chains", "Chain", "required"),
            bundle_scalar("ChainResult", "value", "NAT", "required"),
        ),
        sections=(
            section("ChainRequest", "P01", ("read",), "input", "chain"),
            section("ChainResult", "P01", ("read",), "output", "chain"),
        ),
        writers=(
            writer("ChainRequest", "in", "fixture"),
            writer("ChainResult", "out", "invocation", "P01", "chain"),
        ),
    )


def sound_rules():
    return rules(
        "project02.io", "1.0.0", "project02.schema", "1.0.0",
        commands=(command("fit-rows", "P02", "SoundCheck", "SoundResult"),),
        tables=(
            table("Row", "P02.T.Row", ("row_id",), ("P02",), ("P02",)),
            table(
                "Sound", "P02.T.Sound",
                ("row_id", "group_index", "sound_index"), ("P02",), ("P02",),
            ),
        ),
        columns=(
            column("Row", "row_id", 1, "ID", DASH, "required", True),
            column(
                "Row", "phase", 2, "ENUM", DASH, "required", False,
                enum_values=("A", "B"),
            ),
            column("Sound", "row_id", 1, "ID", DASH, "required", True),
            column("Sound", "group_index", 2, "NAT", DASH, "required", True),
            column("Sound", "sound_index", 3, "NAT", DASH, "required", True),
            column("Sound", "start", 4, "TIME", "u", "required", False),
            column("Sound", "end", 5, "TIME", "u", "required", False),
            column("Sound", "attribute", 6, "TEXT", DASH, "optional", False),
        ),
        foreign_keys=(
            foreign("fk-sound-row", "Sound", ("row_id",), "Row", ("row_id",),
                    "required", "same-bundle"),
        ),
        relations=(relation("Sound", "start-lt-end", "start", "lt", "end"),),
        bundles=(
            bundle_table("SoundCheck", "rows", "Row", "optional"),
            bundle_table("SoundCheck", "sounds", "Sound", "optional"),
            bundle_scalar("SoundResult", "value", "NAT", "required"),
        ),
        sections=(
            section("SoundCheck", "P02", ("read",), "input", "fit-rows"),
            section("SoundResult", "P02", ("read",), "output", "fit-rows"),
        ),
        writers=(
            writer("SoundCheck", "in", "fixture"),
            writer("SoundResult", "out", "invocation", "P02", "fit-rows"),
        ),
    )


def fit_rows_rules():
    """E-S1 columns: phase, two sound keys, and modes."""

    body = sound_rules()
    body["commands"] = (command("fit-rows", "P02", "FitRowsRequest", "SoundResult"),)
    body["bundles"] = (
        bundle_table("FitRowsRequest", "rows", "Row", "required"),
        bundle_table("FitRowsRequest", "sounds", "Sound", "required"),
        bundle_scalar(
            "FitRowsRequest", "modes", "LIST", "required",
            list_item_type="TEXT",
        ),
        bundle_scalar("SoundResult", "value", "NAT", "required"),
    )
    body["sections"] = (
        section("FitRowsRequest", "P02", ("read",), "input", "fit-rows"),
        section("SoundResult", "P02", ("read",), "output", "fit-rows"),
    )
    body["writers"] = (
        writer("FitRowsRequest", "in", "fixture"),
        writer("SoundResult", "out", "invocation", "P02", "fit-rows"),
    )
    return body


def boundary_rules():
    return rules(
        "project02.io", "1.0.0", "project02.schema", "1.0.0",
        commands=(command("fit-set", "P02", "BoundaryRequest", "BoundaryResult"),),
        tables=(table("BoundarySet", "P02.T.BoundarySet", ("set_id",), ("P02",), ("P02",)),),
        columns=(
            column("BoundarySet", "set_id", 1, "ID", DASH, "required", True),
            column(
                "BoundarySet", "mode", 2, "ENUM", DASH, "required", False,
                enum_values=("given", "free"),
            ),
            column(
                "BoundarySet", "points", 3, "LIST", DASH, "optional", False,
                list_item_type="ID",
            ),
        ),
        bundles=(
            bundle_table("BoundaryRequest", "sets", "BoundarySet", "required"),
            bundle_scalar("BoundaryResult", "value", "NAT", "required"),
        ),
        sections=(
            section("BoundaryRequest", "P02", ("read",), "input", "fit-set"),
            section("BoundaryResult", "P02", ("read",), "output", "fit-set"),
        ),
        writers=(
            writer("BoundaryRequest", "in", "fixture"),
            writer("BoundaryResult", "out", "invocation", "P02", "fit-set"),
        ),
    )


def edge_table_rules():
    return rules(
        "project07.io", "1.0.0", "project07.schema", "1.0.0",
        commands=(command("walk", "P07", "PathRequest", "PathResult"),),
        tables=(
            table("Edge", "P07.T.Edge", ("edge_id",), ("P07",), ("P07",)),
            table("PathStep", "P07.T.PathStep", ("step_id",), ("P07",), ("P07",)),
        ),
        columns=(
            column("Edge", "edge_id", 1, "ID", DASH, "required", True),
            column("PathStep", "step_id", 1, "ID", DASH, "required", True),
            column("PathStep", "state", 2, "TEXT", DASH, "required", False),
        ),
        bundles=(
            bundle_table("PathRequest", "edges", "Edge", "optional"),
            bundle_table("PathRequest", "steps", "PathStep", "optional"),
            bundle_scalar("PathResult", "value", "NAT", "required"),
        ),
        sections=(
            section("PathRequest", "P07", ("read",), "input", "walk"),
            section("PathResult", "P07", ("read",), "output", "walk"),
        ),
        writers=(
            writer("PathRequest", "in", "fixture"),
            writer("PathResult", "out", "invocation", "P07", "walk"),
        ),
    )


def terminal_rules():
    return rules(
        "project04.io", "1.0.0", "project04.schema", "1.0.0",
        commands=(command("span", "P04", "SpanRequest", "SpanResult"),),
        tables=(table("TerminalSpan", "P04.T.TerminalSpan", ("span_id",), ("P04",), ("P04",)),),
        columns=(
            column("TerminalSpan", "span_id", 1, "ID", DASH, "required", True),
            column(
                "TerminalSpan", "status", 2, "ENUM", DASH, "required", False,
                enum_values=("valid", "off-grid"),
            ),
            column("TerminalSpan", "n1", 3, "NAT", DASH, "conditional", False),
        ),
        conditions=(condition("TerminalSpan", "n1", "status", ("valid",)),),
        bundles=(
            bundle_table("SpanRequest", "spans", "TerminalSpan", "required"),
            bundle_scalar("SpanResult", "value", "NAT", "required"),
        ),
        sections=(
            section("SpanRequest", "P04", ("read",), "input", "span"),
            section("SpanResult", "P04", ("read",), "output", "span"),
        ),
        writers=(
            writer("SpanRequest", "in", "fixture"),
            writer("SpanResult", "out", "invocation", "P04", "span"),
        ),
    )


def lattice_rules(maximum=None):
    return rules(
        "project03.io", "1.0.0", "project03.schema", "1.0.0",
        commands=(command("merge", "P03", "LatticeRequest", "LatticeResult"),),
        tables=(table("Lattice", "P03.T.Lattice", ("lattice_id",), ("P03",), ("P03",)),),
        columns=(
            column("Lattice", "lattice_id", 1, "ID", DASH, "required", True),
            column("Lattice", "width", 2, "RAT", "u", "required", False),
            column("Lattice", "offset", 3, "RAT", "u", "required", False),
        ),
        relations=(relation("Lattice", "offset-lt-width", "offset", "lt", "width"),),
        bundles=(
            bundle_table(
                "LatticeRequest", "lattices", "Lattice", "required", maximum=maximum,
            ),
            bundle_scalar("LatticeRequest", "lattice_a", "ID", "optional"),
            bundle_scalar("LatticeRequest", "lattice_b", "ID", "optional"),
            bundle_scalar("LatticeResult", "value", "NAT", "required"),
        ),
        sections=(
            section("LatticeRequest", "P03", ("read",), "input", "merge"),
            section("LatticeResult", "P03", ("read",), "output", "merge"),
        ),
        writers=(
            writer("LatticeRequest", "in", "fixture"),
            writer("LatticeResult", "out", "invocation", "P03", "merge"),
        ),
    )


def group_rules():
    return rules(
        "project02.io", "1.0.0", "project02.schema", "1.0.0",
        commands=(command("group", "P02", "GroupRequest", "GroupResult"),),
        tables=(
            table("Group", "P02.T.Group", ("row_id", "group_index"), ("P02",), ("P02",)),
            table(
                "Sound", "P02.T.Sound",
                ("row_id", "group_index", "sound_index"), ("P02",), ("P02",),
            ),
        ),
        columns=(
            column("Group", "row_id", 1, "ID", DASH, "required", True),
            column("Group", "group_index", 2, "NAT", DASH, "required", True),
            column("Sound", "row_id", 1, "ID", DASH, "required", True),
            column("Sound", "group_index", 2, "NAT", DASH, "required", True),
            column("Sound", "sound_index", 3, "NAT", DASH, "required", True),
            column("Sound", "start", 4, "TIME", "u", "optional", False),
        ),
        foreign_keys=(
            foreign(
                "fk-group", "Sound", ("row_id", "group_index"),
                "Group", ("row_id", "group_index"), "required", "same-bundle",
            ),
        ),
        bundles=(
            bundle_table("GroupRequest", "groups", "Group", "required"),
            bundle_table("GroupRequest", "sounds", "Sound", "required"),
            bundle_scalar("GroupResult", "value", "NAT", "required"),
        ),
        sections=(
            section("GroupRequest", "P02", ("read",), "input", "group"),
            section("GroupResult", "P02", ("read",), "output", "group"),
        ),
        writers=(
            writer("GroupRequest", "in", "fixture"),
            writer("GroupResult", "out", "invocation", "P02", "group"),
        ),
    )


def optional_table_rules():
    return rules(
        "project02.io", "1.0.0", "project02.schema", "1.0.0",
        commands=(command("optional", "P02", "OptionalRequest", "OptionalResult"),),
        tables=(table("Note", "P02.T.Note", ("note_id",), ("P02",), ("P02",)),),
        columns=(
            column("Note", "note_id", 1, "ID", DASH, "required", True),
            column("Note", "label", 2, "TEXT", DASH, "optional", False),
        ),
        bundles=(
            bundle_table("OptionalRequest", "notes", "Note", "optional"),
            bundle_scalar("OptionalResult", "value", "NAT", "required"),
        ),
        sections=(
            section("OptionalRequest", "P02", ("read",), "input", "optional"),
            section("OptionalResult", "P02", ("read",), "output", "optional"),
        ),
        writers=(
            writer("OptionalRequest", "in", "fixture"),
            writer("OptionalResult", "out", "invocation", "P02", "optional"),
        ),
    )


def constraint_rules(kind, constraint):
    return rules(
        "project02.io", "1.0.0", "project02.schema", "1.0.0",
        commands=(command("check", "P02", "ConstraintRequest", "ConstraintResult"),),
        tables=(table("Item", "P02.T.Item", ("item_id",), ("P02",), ("P02",)),),
        columns=(
            column("Item", "item_id", 1, "ID", DASH, "required", True),
            column(
                "Item", "value", 2, kind, DASH, "required", False,
                constraints=(constraint,),
                list_item_type="INT" if kind == "LIST" else "",
            ),
        ),
        bundles=(
            bundle_table("ConstraintRequest", "items", "Item", "required"),
            bundle_scalar("ConstraintResult", "value", "NAT", "required"),
        ),
        sections=(
            section("ConstraintRequest", "P02", ("read",), "input", "check"),
            section("ConstraintResult", "P02", ("read",), "output", "check"),
        ),
        writers=(
            writer("ConstraintRequest", "in", "fixture"),
            writer("ConstraintResult", "out", "invocation", "P02", "check"),
        ),
    )


def route_rules():
    """I-01 shape: phase A, then exactly one G fit, then one lattice."""

    return rules(
        "project02.io", "1.0.0", "project02.schema", "1.0.0",
        commands=(
            command("fit-rows", "P02", "FitRowsRequest", "FitRowsResult"),
            command("merge", "P03", "MergeRequest", "MergeResult"),
        ),
        tables=(
            table("Row", "P02.T.Row", ("row_id",), ("P02",), ("P03",)),
            table("Fit", "P02.T.Fit", ("row_id", "mode"), ("P02",), ("P03",)),
            table("Lattice", "P02.T.Lattice", ("lattice_id",), ("P02",), ("P03",)),
        ),
        columns=(
            column("Row", "row_id", 1, "ID", DASH, "required", True),
            column("Row", "phase", 2, "ENUM", DASH, "required", False, enum_values=("A", "B")),
            column("Fit", "row_id", 1, "ID", DASH, "required", True),
            column("Fit", "mode", 2, "ENUM", DASH, "required", True, enum_values=("G", "S")),
            column("Fit", "status", 3, "TEXT", DASH, "required", False),
            column("Fit", "lattice_id", 4, "ID", DASH, "required", False),
            column("Lattice", "lattice_id", 1, "ID", DASH, "required", True),
            column("Lattice", "width", 2, "RAT", "u", "required", False),
            column("Lattice", "offset", 3, "RAT", "u", "required", False),
        ),
        bundles=(
            bundle_scalar("FitRowsRequest", "n", "NAT", "optional"),
            bundle_table("FitRowsResult", "Row", "Row", "required"),
            bundle_table("FitRowsResult", "Fit", "Fit", "required"),
            bundle_table("FitRowsResult", "Lattice", "Lattice", "required"),
            bundle_scalar("MergeRequest", "lattice_a", "ID", "optional"),
            bundle_table("MergeRequest", "Lattice", "Lattice", "optional"),
            bundle_scalar("MergeResult", "value", "NAT", "required"),
        ),
        sections=(
            section("FitRowsRequest", "P02", ("read",), "input", "fit-rows"),
            section("FitRowsResult", "P02", ("read",), "output", "fit-rows"),
            section("MergeRequest", "P03", ("read",), "input", "merge"),
            section("MergeResult", "P03", ("read",), "output", "merge"),
        ),
        writers=(
            writer("FitRowsRequest", "in", "fixture"),
            writer("FitRowsResult", "out", "invocation", "P02", "fit-rows"),
            writer("MergeRequest", "in", "fixture"),
            writer("MergeRequest", "edge", "edge", edge_id="I-01"),
            writer("MergeResult", "out", "invocation", "P03", "merge"),
        ),
        edges=(edge("I-01", "project02.io", "FitRowsResult", "project02.io", "MergeRequest"),),
        edge_steps=(
            step("I-01", "main", 1, "start", table="Row"),
            step("I-01", "main", 2, "filter", column="Row.phase", values=(literal("A"),)),
            step("I-01", "main", 3, "expect", cardinality="exactly-one"),
            step(
                "I-01", "main", 4, "join", table="Fit",
                on_left=("Row.row_id",), on_right=("Fit.row_id",),
            ),
            step(
                "I-01", "main", 5, "filter", column="Fit.mode",
                values=(literal("G"),), cardinality="exactly-one",
            ),
            step(
                "I-01", "main", 6, "status", column="Fit.status",
                ok_values=(literal("fitted"),),
                blocked_values=(literal("unconstrained"),),
            ),
            step(
                "I-01", "main", 7, "join", table="Lattice",
                on_left=("Fit.lattice_id",), on_right=("Lattice.lattice_id",),
            ),
            step("I-01", "main", 8, "expect", cardinality="exactly-one"),
        ),
        edge_maps=(
            edge_map(
                "I-01", "main", "a", "Lattice.lattice_id", "scalar",
                "same-key", "lattice_a", to_field="MergeRequest.lattice_a",
            ),
            edge_map(
                "I-01", "main", "w", "Lattice.width", "cell", "from-columns",
                "lattice_a", to_table="Lattice", to_column="width",
                key_columns=("Lattice.lattice_id",),
            ),
            edge_map(
                "I-01", "main", "o", "Lattice.offset", "cell", "from-columns",
                "lattice_a", to_table="Lattice", to_column="offset",
                key_columns=("Lattice.lattice_id",),
            ),
        ),
    )


def producer_rows(mode="G", status="fitted", phase_b=True):
    rows = (
        tagged("Row", {"row_id": "row2", "phase": "A"}),
    )
    if phase_b:
        rows = rows + (tagged("Row", {"row_id": "row3", "phase": "B"}),)
    fits = (
        tagged("Fit", {
            "row_id": "row2", "mode": mode, "status": status, "lattice_id": "row2.G",
        }),
    )
    if mode == "G":
        fits = fits + (
            tagged("Fit", {
                "row_id": "row2", "mode": "S", "status": "fitted", "lattice_id": "row2.S",
            }),
        )
    if phase_b and mode == "G":
        fits = fits + (
            tagged("Fit", {
                "row_id": "row3", "mode": "G", "status": "fitted", "lattice_id": "row3.G",
            }),
            tagged("Fit", {
                "row_id": "row3", "mode": "S", "status": "fitted", "lattice_id": "row3.S",
            }),
        )
    lattices = (
        tagged("Lattice", {
            "lattice_id": "row2.G", "width": rat(2), "offset": rat(0),
        }),
    )
    return {"Row": rows, "Fit": fits, "Lattice": lattices}


class Fingerprints(unittest.TestCase):
    def test_canonical_ledger_and_contributors(self):
        self.assertEqual(len(LEDGER_TEXT.encode("utf-8")), 613)
        self.assertEqual(
            hashlib.sha256(LEDGER_TEXT.encode("utf-8")).hexdigest(),
            "689c06d5ec2ba772a6502a2b60e90ba3cb5988fd17477b0c9264543bda62504f",
        )
        self.assertEqual(len(CONTRIBUTOR_TEXT.encode("utf-8")), 323)
        self.assertEqual(
            hashlib.sha256(CONTRIBUTOR_TEXT.encode("utf-8")).hexdigest(),
            "34ad216f7952193f4c1a5732e6edcc7fb79d1ac92e598d17ead0ef62fb81af4d",
        )
        encoded = encode_document(incoming(
            LEDGER_ID, LEDGER_VERSION, tagged("SectionRecord", {
                "bundle": "CountResult",
                "command": "count",
                "component": "P01",
                "instance_id": "a" * 32,
                "path": "sections/project01.io/CountResult/" + ("a" * 32) + ".json",
                "ruleset_id": "project01.io",
                "ruleset_sha256": "ba65931fa77cdcc8dafc0205ca1d70ce3bb9e9d5365ebf683e6f744da3e052e7",
                "run_id": "a" * 32,
                "seq": 1,
                "sha256": "570335c61ac92c21fc724ab50ab2ca7b597efe96c37271892b034a09d35eef97",
                "size": 28,
                "writer_kind": "invocation",
            }),
        ), ledger_schema())
        self.assertEqual(encoded, LEDGER_TEXT.encode("utf-8"))
        contributors = encode_document(incoming(
            CONTRIBUTORS_ID, CONTRIBUTORS_VERSION, tagged("ContributorList", {
                "contributors": (tagged("Contributor", {
                    "contributor_index": 1,
                    "edge_id": "I-01",
                    "from_run": "b" * 32,
                    "kind": "edge",
                    "seq": 1,
                    "to_stage": "stage-b",
                }),),
            }),
        ), contributor_schema())
        self.assertEqual(contributors, CONTRIBUTOR_TEXT.encode("utf-8"))


class TypedOrder(unittest.TestCase):
    def test_predicates(self):
        self.assertLess(compare(2, 10, "INT"), 0)
        self.assertLess(compare(0, 2, "NAT"), 0)
        self.assertLess(compare(rat(1, 2), rat(3, 2), "RAT"), 0)
        self.assertEqual(compare(rat(2, 2), rat(1, 1), "RAT"), 0)
        self.assertLess(compare("a", "b", "TEXT"), 0)
        self.assertLess(compare("A", "a", "TEXT"), 0)
        self.assertLess(compare("row10", "row2", "ID"), 0)
        self.assertLess(compare(False, True, "BOOL"), 0)

    def test_integer_keys_sort_numerically_and_lists_do_not(self):
        packed = pair(chain_rules())
        first = sort_records(packed, "ChainRequest", (
            cell("late", "Chain.marks", (key_part("chain_id", "c2"),), (10, 2)),
            cell("n2", "Chain.n", (key_part("chain_id", "c2"),), 1),
            cell("early", "Chain.n", (key_part("chain_id", "c1"),), 6),
            cell("id2", "Chain.n", (key_part("chain_id", "c10"),), 1),
        ), fixture(packed, "chain"))
        second = sort_records(packed, "ChainRequest", (
            cell("id2", "Chain.n", (key_part("chain_id", "c10"),), 1),
            cell("early", "Chain.n", (key_part("chain_id", "c1"),), 6),
            cell("n2", "Chain.n", (key_part("chain_id", "c2"),), 1),
            cell("late", "Chain.marks", (key_part("chain_id", "c2"),), (10, 2)),
        ), fixture(packed, "chain"))
        self.assertTrue(first.accepted and second.accepted, first.rejections)
        self.assertEqual(first.document_bytes, second.document_bytes)
        chains = first.payload.get("chains")
        self.assertEqual(chains[0].get("chain_id"), "c1")
        self.assertEqual(chains[1].get("chain_id"), "c10")
        self.assertEqual(chains[2].get("marks"), (10, 2))


class AcceptanceExamples(unittest.TestCase):
    def test_es1_sound_order_and_modes(self):
        packed = pair(fit_rows_rules())
        records = (
            cell("s1", "Sound.start", sound_key("row2", 0, 1), rat(3, 2), "u"),
            cell("s0", "Sound.start", sound_key("row2", 0, 0), rat(0), "u"),
            cell("e1", "Sound.end", sound_key("row2", 0, 1), rat(2), "u"),
            cell("e0", "Sound.end", sound_key("row2", 0, 0), rat(3, 2), "u"),
            cell("phase", "Row.phase", (key_part("row_id", "row2"),), "A"),
            scalar_record("modes", "FitRowsRequest.modes", ("G", "S")),
        )
        outcome = sort_records(packed, "FitRowsRequest", records, fixture(packed, "fit-rows"))
        self.assertTrue(outcome.accepted, outcome.csv_bytes)
        sounds = outcome.payload.get("sounds")
        self.assertEqual(sounds[0].get("sound_index"), 0)
        self.assertEqual(sounds[1].get("sound_index"), 1)
        self.assertEqual(outcome.payload.get("modes"), ("G", "S"))

    def test_es2_chain_does_not_apply_project01_range(self):
        packed = pair(chain_rules())
        outcome = sort_records(packed, "ChainRequest", (
            cell("n", "Chain.n", (key_part("chain_id", "c1"),), 6),
            cell("cuts", "Chain.cuts", (key_part("chain_id", "c1"),), (2, 4)),
        ), fixture(packed, "chain"))
        self.assertTrue(outcome.accepted, outcome.csv_bytes)
        row = outcome.payload.get("chains")[0]
        self.assertEqual(row.get("n"), 6)
        self.assertEqual(row.get("cuts"), (2, 4))

    def test_es3_relation_and_cardinality(self):
        packed = pair(lattice_rules(maximum=2))
        good = sort_records(packed, "LatticeRequest", (
            cell("w2", "Lattice.width", (key_part("lattice_id", "row2.G"),), rat(2), "u"),
            cell("o2", "Lattice.offset", (key_part("lattice_id", "row2.G"),), rat(0), "u"),
            cell("w3", "Lattice.width", (key_part("lattice_id", "row3.G"),), rat(2), "u"),
            cell("o3", "Lattice.offset", (key_part("lattice_id", "row3.G"),), rat(0), "u"),
            scalar_record("a", "LatticeRequest.lattice_a", "row2.G"),
            scalar_record("b", "LatticeRequest.lattice_b", "row3.G"),
        ), fixture(packed, "merge"))
        self.assertTrue(good.accepted, good.csv_bytes)
        third = sort_records(packed, "LatticeRequest", (
            cell("w2", "Lattice.width", (key_part("lattice_id", "row2.G"),), rat(2), "u"),
            cell("o2", "Lattice.offset", (key_part("lattice_id", "row2.G"),), rat(0), "u"),
            cell("w3", "Lattice.width", (key_part("lattice_id", "row3.G"),), rat(2), "u"),
            cell("o3", "Lattice.offset", (key_part("lattice_id", "row3.G"),), rat(0), "u"),
            cell("w4", "Lattice.width", (key_part("lattice_id", "row4.G"),), rat(2), "u"),
            cell("o4", "Lattice.offset", (key_part("lattice_id", "row4.G"),), rat(0), "u"),
        ), fixture(packed, "merge"))
        self.assertFalse(third.accepted)
        self.assertIn("cardinality", [row.check for row in third.rejections])
        relation_fail = sort_records(packed, "LatticeRequest", (
            cell("w", "Lattice.width", (key_part("lattice_id", "row2.G"),), rat(2), "u"),
            cell("o", "Lattice.offset", (key_part("lattice_id", "row2.G"),), rat(2), "u"),
        ), fixture(packed, "merge"))
        self.assertEqual([row.check for row in relation_fail.rejections], ["relation"])

    def test_es4_all_key_rows(self):
        packed = pair(edge_table_rules())
        outcome = sort_records(packed, "PathRequest", (
            row_record("e1", "Edge", (key_part("edge_id", "e1"),)),
            cell("state", "PathStep.state", (key_part("step_id", "s1"),), "open"),
        ), fixture(packed, "walk"))
        self.assertTrue(outcome.accepted, outcome.csv_bytes)
        self.assertEqual(len(outcome.payload.get("edges")), 1)
        self.assertEqual(outcome.payload.get("steps")[0].get("state"), "open")

    def test_es5_condition(self):
        packed = pair(terminal_rules())
        outcome = sort_records(packed, "SpanRequest", (
            cell("status", "TerminalSpan.status", (key_part("span_id", "s1"),), "off-grid"),
            cell("n1", "TerminalSpan.n1", (key_part("span_id", "s1"),), 1),
        ), fixture(packed, "span"))
        self.assertFalse(outcome.accepted)
        self.assertEqual([row.check for row in outcome.rejections], ["condition"])
        self.assertIsNone(outcome.document_bytes)

    def test_es6_eight_ordered_rejections(self):
        packed = pair(sound_rules())
        records = (
            cell("row-a", "Row.phase", (key_part("row_id", "row2"),), "A"),
            cell("sound-1", "Sound.missing", sound_key("row2", 0, 0), 0),
            cell("sound-2", "Sound.sound_index", sound_key("row2", 0, 1), 1),
            cell("sound-3", "Sound.start", (key_part("row_id", "row2"),), rat(0), "u"),
            cell("sound-4", "Sound.start", sound_key("row2", 0, 2), "0", "u"),
            cell("sound-4e", "Sound.end", sound_key("row2", 0, 2), rat(1), "u"),
            cell("sound-5", "Sound.start", sound_key("row2", 0, 3), rat(0), "s"),
            cell("sound-5e", "Sound.end", sound_key("row2", 0, 3), rat(1), "u"),
            cell("sound-6", "Sound.start", sound_key("row2", 0, 4), rat(0), "u"),
            cell("sound-6b", "Sound.start", sound_key("row2", 0, 4), rat(1), "u"),
            cell("sound-6e", "Sound.end", sound_key("row2", 0, 4), rat(2), "u"),
            cell("sound-7", "Sound.start", sound_key("row2", 0, 5), rat(0), "u"),
            row_record("sound-7r", "Sound", sound_key("row2", 0, 5)),
            cell("sound-8", "Sound.start", sound_key("row9", 0, 0), rat(0), "u"),
            cell("sound-8e", "Sound.end", sound_key("row9", 0, 0), rat(1), "u"),
        )
        outcome = sort_records(packed, "SoundCheck", records, fixture(packed, "fit-rows"))
        found = [(row.record, row.check, row.step) for row in outcome.rejections]
        self.assertEqual(found, [
            ("sound-1", "unknown-tag", 3),
            ("sound-2", "key-tagged", 3),
            ("sound-3", "bad-key", 4),
            ("sound-4", "wrong-type", 5),
            ("sound-5", "wrong-unit", 6),
            ("sound-6", "conflict", 7),
            ("sound-7", "missing-required", 8),
            ("sound-8", "missing-reference", 9),
        ])
        self.assertIsNone(outcome.document_bytes)

    def test_es8_scalar(self):
        packed = pair(count_rules())
        outcome = sort_records(packed, "CountRequest", (
            scalar_record("n", "CountRequest.n", 6),
        ), fixture(packed, "count"))
        self.assertTrue(outcome.accepted, outcome.csv_bytes)
        self.assertEqual(outcome.payload.get("n"), 6)
        self.assertFalse(any(row[1] == "cell" for row in outcome.placements))

    def test_es9_whole_tuple_reference(self):
        packed = pair(group_rules())
        missing = sort_records(packed, "GroupRequest", (
            row_record("g1", "Group", (key_part("row_id", "R2"), key_part("group_index", 0))),
            row_record("g2", "Group", (key_part("row_id", "R3"), key_part("group_index", 1))),
            cell(
                "sound", "Sound.start",
                (key_part("row_id", "R2"), key_part("group_index", 1), key_part("sound_index", 0)),
                rat(0), "u",
            ),
        ), fixture(packed, "group"))
        self.assertEqual([row.check for row in missing.rejections], ["missing-reference"])
        matched = sort_records(packed, "GroupRequest", (
            row_record("g1", "Group", (key_part("row_id", "R2"), key_part("group_index", 0))),
            cell(
                "sound", "Sound.start",
                (key_part("row_id", "R2"), key_part("group_index", 0), key_part("sound_index", 0)),
                rat(0), "u",
            ),
        ), fixture(packed, "group"))
        self.assertTrue(matched.accepted, matched.csv_bytes)

    def test_es10_empty_list_is_a_value(self):
        packed = pair(boundary_rules())
        outcome = sort_records(packed, "BoundaryRequest", (
            cell("mode", "BoundarySet.mode", (key_part("set_id", "s0"),), "given"),
            cell("points", "BoundarySet.points", (key_part("set_id", "s0"),), ()),
        ), fixture(packed, "fit-set"))
        self.assertTrue(outcome.accepted, outcome.csv_bytes)
        self.assertEqual(outcome.payload.get("sets")[0].get("points"), ())

    def test_es11_optional_table(self):
        packed = pair(optional_table_rules())
        absent = sort_records(packed, "OptionalRequest", (), fixture(packed, "optional"))
        empty = sort_records(packed, "OptionalRequest", (
            {"record_id": "empty", "kind": "empty-table", "tag": "Note"},
        ), fixture(packed, "optional"))
        both = sort_records(packed, "OptionalRequest", (
            {"record_id": "empty", "kind": "empty-table", "tag": "Note"},
            row_record("row", "Note", (key_part("note_id", "n1"),)),
        ), fixture(packed, "optional"))
        self.assertTrue(absent.accepted, absent.csv_bytes)
        self.assertIsNone(maybe(absent.payload, "notes"))
        self.assertTrue(empty.accepted, empty.csv_bytes)
        self.assertEqual(empty.payload.get("notes"), ())
        self.assertFalse(both.accepted)
        self.assertEqual(both.rejections[0].check, "cardinality")


class StoreAndLedger(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = lexical(self.temp.name)
        self.packed = pair(count_rules())
        self.context = fixture(self.packed, "count")
        self.request = bundle_bytes(self.packed, "CountRequest", {"n": 6})
        self.assertIsInstance(self.request, bytes)
        self.context.fixture_document_sha256 = hashlib.sha256(self.request).hexdigest()

    def tearDown(self):
        self.temp.cleanup()

    def store_input(self, offered, packed=None, context=None, request=None):
        packed = packed or self.packed
        return store(
            "input",
            fixture_or_edge_bytes=request if request is not None else self.request,
            source_context=context or self.context,
            offered_bytes=offered,
            section_root=self.root,
            rule_bytes=packed[0],
            architecture_bytes=packed[1],
            rules_sha256=packed[2],
            architecture_sha256=packed[3],
        )

    def test_s01_payload_then_document(self):
        same = self.store_input(self.request)
        self.assertEqual(same.status, "accepted", same.status)
        document = decode_document(
            self.request, registry_for(open_container(*self.packed).registry, "CountRequest"),
        )
        proved = encode_document(incoming(
            document.schema, document.schema_version, document.payload,
            provenance("P01", "1.0.0", "1.0.0", [input_item("fixture", SHA)]),
        ), registry_for(open_container(*self.packed).registry, "CountRequest"))
        self.assertIsInstance(proved, bytes)
        self.assertNotEqual(proved, self.request)
        document_scope = self.store_input(proved)
        self.assertEqual(document_scope.status, "normalization-mismatch")
        self.assertEqual(document_scope.scope, "document")
        other = bundle_bytes(self.packed, "CountRequest", {"n": 7})
        payload_scope = self.store_input(other)
        self.assertEqual(payload_scope.status, "normalization-mismatch")
        self.assertEqual(payload_scope.scope, "payload")
        omitted = self.store_input(None)
        self.assertEqual(omitted.status, "accepted")
        self.assertNotEqual(same.seq, omitted.seq)

    def test_ss5_distinct_input_ids(self):
        first = self.store_input(None)
        second = self.store_input(None)
        self.assertEqual(first.status, "accepted")
        self.assertEqual(second.status, "accepted")
        self.assertEqual(second.seq, 2)
        one = decode_document(read_bytes(self._ledger(1)), ledger_schema())
        two = decode_document(read_bytes(self._ledger(2)), ledger_schema())
        self.assertNotEqual(one.payload.get("instance_id"), two.payload.get("instance_id"))
        self.assertEqual(
            two.payload.get("previous_entry_sha256"),
            hashlib.sha256(one.canonical).hexdigest(),
        )
        self.assertIsNone(maybe(one.payload, "previous_entry_sha256"))
        self.assertEqual(
            one.payload.get("fixture_sha256"),
            hashlib.sha256(self.request).hexdigest(),
        )

    def test_s02_lock_and_existing_destination(self):
        os.makedirs(self.root + "/ledger", exist_ok=True)
        with open(self.root + "/ledger/.lock", "wb") as handle:
            handle.write(b"")
        busy = self.store_input(None)
        self.assertEqual(busy.status, "ledger-busy")
        self.assertFalse(os.path.exists(self.root + "/sections"))
        os.remove(self.root + "/ledger/.lock")
        with mock.patch("machine_sorter.store.secrets.token_hex", side_effect=_token):
            first = self.store_input(None)
            second = self.store_input(None)
        self.assertEqual(first.status, "accepted")
        self.assertEqual(second.status, "section-exists")
        path = self._section("in-" + ("ab" * 16))
        before = read_bytes(path)
        self.assertEqual(before, self.request)

    def test_interruption_and_restart(self):
        with mock.patch("machine_sorter.store.secrets.token_hex", side_effect=_token):
            stored = self.store_input(None)
        self.assertEqual(stored.status, "accepted")
        path = self._section("in-" + ("ab" * 16))
        original = read_bytes(path)
        os.remove(self._ledger(1))
        unrecorded = load("project01.io", "CountRequest", "in-" + ("ab" * 16), self.root)
        self.assertEqual(unrecorded.status, "section-unrecorded")
        with mock.patch("machine_sorter.store.secrets.token_hex", side_effect=_token):
            again = self.store_input(None)
        self.assertEqual(again.status, "section-exists")
        self.assertEqual(read_bytes(path), original)
        os.remove(path)
        with mock.patch("machine_sorter.store.secrets.token_hex", side_effect=_token):
            restored = self.store_input(None)
        self.assertEqual(restored.status, "accepted")
        with open(path, "rb") as handle:
            body = bytearray(handle.read())
        body[0] ^= 1
        with open(path, "wb") as handle:
            handle.write(body)
        modified = load(
            "project01.io", "CountRequest", "in-" + ("ab" * 16), self.root,
            trusted_head=restored.head,
        )
        self.assertEqual(modified.status, "section-modified")
        self.assertIsNone(modified.document)

    def test_s03_chain_anchor_and_snapshot(self):
        ids = []
        for _ in range(3):
            outcome = self.store_input(None)
            self.assertEqual(outcome.status, "accepted")
            entry = decode_document(read_bytes(self._ledger(outcome.seq)), ledger_schema())
            ids.append(entry.payload.get("instance_id"))
        head = hashlib.sha256(read_bytes(self._ledger(3))).hexdigest()
        os.remove(self._ledger(3))
        surviving = load("project01.io", "CountRequest", ids[0], self.root)
        self.assertEqual(surviving.status, "chain-intact-unanchored")
        self.assertEqual(surviving.truncation, TRUNCATION)
        self.assertIsInstance(surviving.document, (bytes, Document))
        removed = load("project01.io", "CountRequest", ids[2], self.root)
        self.assertEqual(removed.status, "section-unrecorded")
        anchored = load("project01.io", "CountRequest", ids[0], self.root, trusted_head=head)
        self.assertEqual(anchored.status, "ledger-mismatch")
        self.assertIsNone(anchored.document)
        # Restore a contiguous pair and break the middle while a later name remains.
        self.store_input(None)
        # The ledger now has 1.json, 2.json, and a new 3.json if 3 was removed
        # and the next seq is 3. Delete 2 while 3 remains.
        if os.path.exists(self._ledger(2)) and os.path.exists(self._ledger(3)):
            os.remove(self._ledger(2))
            gap = load("project01.io", "CountRequest", ids[0], self.root)
            self.assertEqual(gap.status, "ledger-mismatch")

    def test_empty_ledger_ignored_name_and_lock_on_load(self):
        empty = load("project01.io", "CountRequest", "in-" + ("a" * 32), self.root)
        self.assertEqual(empty.status, "section-unrecorded")
        headed = load(
            "project01.io", "CountRequest", "in-" + ("a" * 32), self.root,
            trusted_head="d" * 64,
        )
        self.assertEqual(headed.status, "ledger-mismatch")
        stored = self.store_input(None)
        os.makedirs(self.root + "/ledger", exist_ok=True)
        with open(self.root + "/ledger/01.json", "wb") as handle:
            handle.write(b"not-a-sequence")
        loaded = load(
            "project01.io", "CountRequest",
            decode_document(read_bytes(self._ledger(1)), ledger_schema()).payload.get("instance_id"),
            self.root, trusted_head=stored.head,
        )
        self.assertEqual(loaded.status, "accepted")
        with open(self.root + "/ledger/.lock", "wb") as handle:
            handle.write(b"held")
        busy = load("project01.io", "CountRequest", "in-" + ("ab" * 16), self.root)
        self.assertEqual(busy.status, "ledger-busy")
        self.assertTrue(os.path.exists(self.root + "/ledger/.lock"))

    def test_changing_ledger_is_mismatch(self):
        self.store_input(None)
        real = __import__("machine_sorter.store", fromlist=["_capture"])._capture
        calls = {"n": 0}

        def differ(root):
            calls["n"] += 1
            found = real(root)
            if calls["n"] % 2 == 0:
                return None
            return found

        with mock.patch("machine_sorter.store._capture", side_effect=differ):
            outcome = load("project01.io", "CountRequest", "in-" + ("a" * 32), self.root)
        self.assertEqual(outcome.status, "ledger-mismatch")

    def test_unauthorized_writer_and_backslash_root(self):
        wrong = fixture_context(self.packed[2], "other", SHA, "stage-a")
        refused = self.store_input(None, context=wrong)
        if type(refused).__name__ == "SortOutcome":
            self.assertEqual(refused.rejections[0].check, "unauthorized-writer")
        else:
            self.assertEqual(refused.status, "unauthorized-writer")
        windows = store(
            "input",
            fixture_or_edge_bytes=self.request,
            source_context=self.context,
            offered_bytes=None,
            section_root=self.temp.name,
            rule_bytes=self.packed[0],
            architecture_bytes=self.packed[1],
            rules_sha256=self.packed[2],
            architecture_sha256=self.packed[3],
        )
        if "\\" in self.temp.name:
            self.assertEqual(windows.status, "unsafe-path")

    def _ledger(self, seq):
        return self.root + "/ledger/" + str(seq) + ".json"

    def _section(self, instance_id):
        return (
            self.root + "/sections/project01.io/CountRequest/" + instance_id + ".json"
        )


class PrecedenceAndMutation(unittest.TestCase):
    def test_exchange_rejection_is_unchanged(self):
        packed = pair(count_rules())
        found = sort(b"{", fixture(packed, "count"), *packed)
        self.assertIsInstance(found, Rejection)

    def test_ruleset_and_writer_precede_unknown_tag(self):
        packed = pair(count_rules())
        bad = sort(
            _tagged(packed, "CountRequest", (
                scalar_record("n", "CountRequest.missing", 6),
            )),
            fixture(packed, "count"),
            packed[0], packed[1], "0" * 64, packed[3],
        )
        self.assertEqual([row.check for row in bad.rejections], ["ruleset-not-approved"])
        writer_bad = sort(
            _tagged(packed, "CountResult", (
                scalar_record("v", "CountResult.value", 1),
            )),
            invocation(packed[2], "P03", "count", RUN),
            *packed,
        )
        self.assertEqual([row.check for row in writer_bad.rejections], ["unauthorized-writer"])

    def test_job_writer_fails_s_k11(self):
        body = count_rules()
        writers = (
            writer("CountRequest", "in", "fixture"),
            writer("CountResult", "out", "job", "P01", "count"),
        )
        body = dict(body)
        body["writers"] = writers
        packed = approved(body)
        report = check(packed[0], packed[1])
        self.assertFalse(report.passed)
        self.assertTrue(any(row.reason == "job" for row in report.rows))

    def test_mutations_change_one_result(self):
        packed = pair(sound_rules())
        baseline = sort_records(packed, "SoundCheck", (
            cell("sound-1", "Sound.missing", sound_key("row2", 0, 0), 0),
        ), fixture(packed, "fit-rows"))
        self.assertEqual(baseline.rejections[0].check, "unknown-tag")
        STEPS["step3"] = lambda state: None
        try:
            changed = sort_records(packed, "SoundCheck", (
                cell("sound-1", "Sound.missing", sound_key("row2", 0, 0), 0),
            ), fixture(packed, "fit-rows"))
        finally:
            del STEPS["step3"]
        self.assertNotEqual(
            [row.check for row in changed.rejections],
            [row.check for row in baseline.rejections],
        )
        job = dict(count_rules())
        job["writers"] = (
            writer("CountRequest", "in", "fixture"),
            writer("CountResult", "out", "job", "P01", "count"),
        )
        job_bytes = approved(job)
        CHECKS["S.K11"] = lambda rules, arch, book: None
        try:
            skipped = check(job_bytes[0], job_bytes[1])
        finally:
            del CHECKS["S.K11"]
        self.assertTrue(skipped.passed)
        self.assertFalse(check(job_bytes[0], job_bytes[1]).passed)

    def test_route_cardinality_mutation(self):
        packed = pair(route_rules())
        document = bundle_bytes(packed, "FitRowsResult", {
            "Row": (tagged("Row", {"row_id": "row3", "phase": "B"}),),
            "Fit": (tagged("Fit", {
                "row_id": "row3", "mode": "S", "status": "fitted", "lattice_id": "row3.S",
            }),),
            "Lattice": (tagged("Lattice", {
                "lattice_id": "row3.S", "width": rat(2), "offset": rat(0),
            }),),
        })
        context = fixture(packed, "fit-rows")
        context.kind = "edge"
        context.edge_id = "I-01"
        context.from_run = OTHER
        refused = route(document, "I-01", context, *packed, "P03")
        self.assertEqual(refused.outcome, "routing-error")
        self.assertEqual(refused.step, 3)
        ROUTE_STEPS["expect"] = lambda tuples, step, edge_id: None
        try:
            changed = route(document, "I-01", context, *packed, "P03")
        finally:
            del ROUTE_STEPS["expect"]
        self.assertNotEqual(getattr(changed, "outcome", ""), "routing-error")


class RouteAssembly(unittest.TestCase):
    def test_es7_phase_a_then_one_g_fit(self):
        packed = pair(route_rules())
        document = bundle_bytes(packed, "FitRowsResult", producer_rows())
        self.assertIsInstance(document, bytes)
        context = fixture(packed, "fit-rows")
        context.kind = "edge"
        context.edge_id = "I-01"
        context.from_run = OTHER
        outcome = route(document, "I-01", context, *packed, "P03")
        self.assertEqual(outcome.outcome, "routed", outcome.csv_bytes)
        scalars = [row for row in outcome.records if row["kind"] == "scalar"]
        self.assertEqual(scalars[0]["_value"], "row2.G")
        widths = [
            row for row in outcome.records
            if row["kind"] == "cell" and row["tag"] == "Lattice.width"
        ]
        self.assertEqual(widths[0]["_value"], rat(2))
        offsets = [
            row for row in outcome.records
            if row["kind"] == "cell" and row["tag"] == "Lattice.offset"
        ]
        self.assertEqual(offsets[0]["_value"], rat(0))

    def test_es7b_modes_s_only_fail_at_step_5(self):
        packed = pair(route_rules())
        document = bundle_bytes(packed, "FitRowsResult", producer_rows(mode="S"))
        context = fixture(packed, "fit-rows")
        context.kind = "edge"
        context.edge_id = "I-01"
        context.from_run = OTHER
        outcome = route(document, "I-01", context, *packed, "P03")
        self.assertEqual(outcome.outcome, "routing-error")
        self.assertEqual(outcome.step, 5)

    def test_unknown_status_before_blocked(self):
        packed = pair(route_rules())
        document = bundle_bytes(packed, "FitRowsResult", producer_rows(status="other"))
        context = fixture(packed, "fit-rows")
        context.kind = "edge"
        context.edge_id = "I-01"
        context.from_run = OTHER
        outcome = route(document, "I-01", context, *packed, "P03")
        self.assertEqual(outcome.outcome, "routing-error")
        self.assertEqual(outcome.step, 6)

    def test_assemble_waiting_hides_nothing_that_already_failed(self):
        packed = pair(route_rules())
        bad = bundle_bytes(packed, "FitRowsResult", producer_rows(mode="S"))
        context = fixture(packed, "fit-rows")
        context.kind = "edge"
        context.edge_id = "I-01"
        context.from_run = OTHER
        source = PresentSource("I-13", "edge", context, bad, edge_id="I-01")
        stage = StageContext("MergeRequest", "P03", "merge")
        outcome = assemble((source,), ("I-13", "I-14"), *packed, stage)
        self.assertEqual(outcome.outcome, "routing-error")

    def test_meta_round_trip_is_not_the_trusted_reader(self):
        packed = pair(count_rules())
        generated = generate(open_container(*packed).rules)
        self.assertIn("CountRequest", generated)
        document = bundle_bytes(packed, "CountRequest", {"n": 6})
        outcome = sort_records(packed, "CountRequest", (
            scalar_record("n", "CountRequest.n", 6),
        ), fixture(packed, "count"))
        self.assertEqual(outcome.document_bytes, document)
        trusted = open_container(*packed)
        self.assertEqual(type(trusted).__name__, "Container")
        self.assertNotEqual(trusted.rules.schema, "machine-sorter.meta")


class SchemaBoundary(unittest.TestCase):
    def test_sv8_schema_accepts_shape_and_sort_reports_the_rest(self):
        packed = pair(chain_rules())
        container = open_container(*packed)
        registry = registry_for(container.registry, "ChainRequest")
        duplicate = encode_document(incoming(
            container.index["schema"], container.index["schema_version"],
            tagged("ChainRequest", {"chains": (
                tagged("Chain", {"chain_id": "c1", "n": 6, "cuts": (2, 4)}),
                tagged("Chain", {"chain_id": "c1", "n": 7, "cuts": (1, 3)}),
            )}),
        ), registry)
        self.assertIsInstance(duplicate, bytes)
        outcome = sort_records(packed, "ChainRequest", (
            cell("a", "Chain.n", (key_part("chain_id", "c1"),), 6),
            cell("b", "Chain.n", (key_part("chain_id", "c1"),), 7),
            cell("c", "Chain.cuts", (key_part("chain_id", "c1"),), (2, 4)),
        ), fixture(packed, "chain"))
        self.assertFalse(outcome.accepted)
        self.assertIn(outcome.rejections[0].check, {"conflict", "duplicate"})
        wrong = encode_document(incoming(
            container.index["schema"], container.index["schema_version"],
            tagged("ChainRequest", {"chains": (
                tagged("Chain", {"chain_id": "c1", "n": "6", "cuts": (2, 4)}),
            )}),
        ), registry)
        self.assertIsInstance(wrong, Rejection)


def _tagged(packed, bundle, records):
    container = open_container(*packed)
    return encode_tagged(container, bundle, records)


def _token(nbytes=32):
    if nbytes == 16:
        return "ab" * 16
    return os.urandom(nbytes).hex()


class RunnerPublication(unittest.TestCase):
    def test_output_store_uses_the_accepted_runner(self):
        gcc = shutil.which("gcc")
        if gcc is None:
            self.skipTest("gcc is not available")
        packed = pair(rules(
            "fixture.io", "1.0.0", "fixture.schema", "1.0.0",
            commands=(command("ok", "fixture", "OkRequest", "OkResult"),),
            bundles=(
                bundle_scalar("OkRequest", "n", "NAT", "optional"),
                bundle_scalar("OkResult", "value", "TEXT", "required"),
            ),
            sections=(
                section("OkRequest", "fixture", ("read",), "input", "ok"),
                section("OkResult", "fixture", ("read",), "output", "ok"),
            ),
            writers=(
                writer("OkRequest", "in", "fixture"),
                writer("OkResult", "out", "invocation", "fixture", "ok"),
            ),
        ))
        container = open_container(*packed)
        input_bytes = b"{}"
        output = encode_document(incoming(
            container.index["schema"], container.index["schema_version"],
            tagged("OkResult", {"value": "ok"}),
            provenance(
                "fixture", "1.0.0", "1.0.0",
                [input_item("input.json", hashlib.sha256(input_bytes).hexdigest())],
            ),
        ), registry_for(container.registry, "OkResult"))
        self.assertIsInstance(output, bytes)
        from machine_runner import Runner, call_digest, call_record
        from machine_runner.demo import _lexical, _manifest
        source = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
            "machine_runner", "tests", "fixture_child.c",
        )
        temp = tempfile.TemporaryDirectory()
        try:
            root = _lexical(temp.name)
            name = "child.exe" if os.name == "nt" else "child"
            executable = os.path.join(temp.name, "artifact", name)
            os.makedirs(os.path.dirname(executable), exist_ok=True)
            compiled = subprocess.run(
                [gcc, "-O2", "-o", executable, source], capture_output=True,
            )
            if compiled.returncode != 0:
                self.skipTest("gcc failed to compile the runner fixture")
            with open(executable, "rb") as handle:
                image = handle.read()
            manifest = _manifest(name, image)
            manifest_path = os.path.join(temp.name, "manifest.json")
            with open(manifest_path, "wb") as handle:
                handle.write(manifest)
            body = os.path.join(temp.name, "body.bin")
            with open(body, "wb") as handle:
                handle.write(output)
            os.environ["MMV2_BODY"] = body
            os.environ["MMV2_MARKER"] = os.path.join(temp.name, "marker")
            call = call_record(
                approved_root=root,
                artifact_path=root + "/artifact",
                artifact_version="1.0.0",
                command="ok",
                component="fixture",
                executable_path=name,
                interface_version="1.0.0",
                manifest_path=root + "/manifest.json",
                manifest_sha256=hashlib.sha256(manifest).hexdigest(),
                schema="fixture.schema",
                schema_version="1.0.0",
            )
            runner = Runner([container.registry["OkResult"]], [root])
            prepared = runner.prepare(call, input_bytes, 5000, call_digest(call))
            self.assertIsNotNone(prepared.invocation, prepared.findings)
            result = runner.execute(prepared.run_id)
            self.assertEqual(result.status, "ok")
            self.assertEqual(result.output_sha256, hashlib.sha256(output).hexdigest())
            stored = store(
                "output",
                runner=runner,
                result=result,
                offered_bytes=output,
                expected_invocation=prepared.invocation,
                section_root=root,
                rule_bytes=packed[0],
                architecture_bytes=packed[1],
                rules_sha256=packed[2],
                architecture_sha256=packed[3],
            )
            self.assertEqual(stored.status, "accepted", stored.status)
            final = root + "/sections/fixture.io/OkResult/" + result.run_id + ".json"
            with open(final, "rb") as handle:
                self.assertEqual(handle.read(), output)
            refused = store(
                "output",
                runner=runner,
                result=result,
                offered_bytes=output + b" ",
                expected_invocation=prepared.invocation,
                section_root=root,
                rule_bytes=packed[0],
                architecture_bytes=packed[1],
                rules_sha256=packed[2],
                architecture_sha256=packed[3],
            )
            self.assertEqual(refused.status, "publication")
            self.assertFalse(refused.publication.accepted)
            with open(final, "rb") as handle:
                self.assertEqual(handle.read(), output)
        finally:
            os.environ.pop("MMV2_BODY", None)
            os.environ.pop("MMV2_MARKER", None)
            temp.cleanup()


if __name__ == "__main__":
    unittest.main()
