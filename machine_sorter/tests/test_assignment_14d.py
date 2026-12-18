"""Assignment 14D. S.V10 meta-schema round trip.

The witnesses and the independent flowchart are the fixed files from
the Author-approved review. A passing test is not a proof.
"""

import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from machine_exchange import Document, Rational, Rejection, decode_document, rational, tagged
from machine_sorter import check, sort, tag
from machine_sorter.container import open_container, read_rules
from machine_sorter.meta import (
    MetaResult,
    canonical_rules_bytes,
    encode_projection,
    invert,
    meta_documents,
    meta_writer,
    project_rules,
    specification,
    sv10_round_trip,
    sv10_status,
)
from machine_sorter.schemas import rules_schema
from machine_sorter.support import freeze, maybe
from machine_sorter.tests.builders import (
    approved,
    bundle_scalar,
    command,
    edge,
    rules,
    section,
    step,
    writer,
)
from machine_sorter.tests.test_assignment_14a import (
    _class_rules,
    _fit_set_rules,
    _i04_rules,
    _mark_rules,
)
from machine_sorter.tests.test_sorter import (
    boundary_rules,
    chain_rules,
    count_rules,
    edge_table_rules,
    fit_rows_rules,
    group_rules,
    lattice_rules,
    optional_table_rules,
    pair,
    route_rules,
    sound_rules,
    terminal_rules,
)


ROOT = Path(__file__).resolve().parents[2]
AMENDMENT = ROOT / "machine_sorter" / "design" / "amendments" / "ed-25"
WITNESSES = AMENDMENT / "witnesses"
DESIGN = ROOT / "machine_sorter" / "design"

FROZEN = {
    "REQUIREMENTS.md": (60022, "b54839bd2621b6fcc9dec3030a922a44bca03dba3f9a75b85e837af106f7ead5"),
    "PSEUDOCODE.md": (40031, "e920b0be040f6c9493cf1cdf15565061a37e0df5f07a7ac2381be41cb25a69d0"),
    "FLOWCHART.md": (6327, "2de712fdf4186f07bc441f8ecc7ac9779c0bf7c0f7114005531eed739f5a6211"),
    "CONSISTENCY.md": (9334, "17244fa488c74177918a042f96267180648a5235bbb9e7bc8a4973384394dc42"),
    "EXPECTED_RESULTS.md": (24889, "d6e198bd2665622090941969910769ed7bd16abb220c609f8a5dbf4dc8fca7e6"),
}

SOURCE_WITNESSES = {
    "route-rules": (6121, "ff52d4543d5b7cdaf9aed0cc456b2cde5df0edab7ffdd7423b752c4c5e91b246"),
    "route-architecture": (6166, "046773d2adce2be7f1a12eaee89cb9c86136a27cc8647d976b2da5d8f243e6f2"),
    "count-rules": (1128, "2afb7924e40cb754e89c7af6421aeac4330f011b87717cc4633b7efa34b6661f"),
    "count-architecture": (1148, "4cc817ccdc2ad9b7f1ed548b334aed2bcb8c154dd56304446f1fb9d0ce9b95f4"),
}

# Accepted working-tree bytes, then the Git blob after CRLF is reduced to LF.
# Assignment 15. No other byte string is either identity.
PROPOSAL = {
    "REQUIREMENTS.md": (
        (9854, "d2de0e29959ff3621e9dd56c92584795e8476bee3d0cd8469bba7edadc6126ec"),
        (9733, "9a209f92b5fb037bff75caf097366f7b5a0ed06746611cf78310b49d78c963da"),
    ),
    "PSEUDOCODE.md": (
        (5085, "5bfde7de95da840efce06ed7e391d51e124a7821235467e59e1a8d79da88999e"),
        (4962, "58bfcc2721c4ddc56c431597027667151ffb85ca1c9bfccd37a3bb1233af10c1"),
    ),
    "EXPECTED_RESULTS.md": (
        (4081, "6b1df851a0a422d013826a27b1cc02ab382324c43d26c83417cb15b444bbf4f8"),
        (4019, "0835f090f0db6f63225249036ea14ab8e2e5db4dd9b65d2344ef828c7b8ea94d"),
    ),
    "CONSISTENCY.md": (
        (1396, "506187a14d231bad9f1ec83bfb97a38209e25508a79dc49bce60f682728b268c"),
        (1381, "5212527401409c51be9340f966a4ca1a19bb6a8576151796906b2261a4887a2a"),
    ),
    "FLOWCHART_COMPARISON.md": (
        (1966, "6936584ab43eb05e5e67aa6d67853394fbf25095e11a5ba0136e844c97524aa6"),
        (1925, "594c2a1779a89446821c0af7aaad049a3c607cf88e53b400e35ac012c9ba576a"),
    ),
}

FIXED_FILES = {
    "INDEPENDENT_FLOWCHART.md": (2378, "f0b0ed9afb2f33b4ca16308d5b22cafe0795ea6fe600c94797181407a39498e6"),
    "witnesses/mixed_literal_witness.py": (4023, "5ccb0bf8342a6cb0a28ae56a90295378f14ddce26649f86f8d66be3153643714"),
    "witnesses/MIXED_RULES.json": (4412, "997aa22a8100208169aff64e5afc45e4b499c564edf6fba51090032ef31a873e"),
    "witnesses/MIXED_ARCHITECTURE.json": (4388, "741536c875b9c6ad9574ea30ea4025e40dcd30a10290f007709959aadee107f8"),
    "witnesses/WITNESS_RESULTS.txt": (1095, "34a96eafdd34790084969172b3db74626696c51f7bbf0f1ae442c3050aedb1eb"),
}


def _meta():
    return meta_documents()


def _clone(value):
    if type(value) is dict:
        return {key: _clone(item) for key, item in value.items()}
    if type(value) is tuple:
        return tuple(_clone(item) for item in value)
    return value


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _file_digest(path):
    data = path.read_bytes()
    return len(data), _digest(data)


def _mixed(name):
    return (WITNESSES / name).read_bytes()


def _fixture_io():
    return rules(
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
    )


def _bodies():
    return (
        ("count", count_rules()),
        ("chain", chain_rules()),
        ("sound", sound_rules()),
        ("fit-rows", fit_rows_rules()),
        ("boundary", boundary_rules()),
        ("edge-table", edge_table_rules()),
        ("terminal", terminal_rules()),
        ("lattice", lattice_rules()),
        ("lattice-max-2", lattice_rules(maximum=2)),
        ("group", group_rules()),
        ("optional-table", optional_table_rules()),
        ("route", route_rules()),
        ("fixture-io", _fixture_io()),
        ("i04", _i04_rules()),
        ("fit-set", _fit_set_rules()),
        ("class", _class_rules()),
        ("mark", _mark_rules()),
    )


def _replace(rows, predicate, **changes):
    found = []
    for row in rows:
        if predicate(row):
            copied = dict(row)
            copied.update(changes)
            found.append(copied)
        else:
            found.append(row)
    return tuple(found)


def _drop(rows, predicate):
    return tuple(row for row in rows if not predicate(row))


def _renumber(rows):
    ordered = sorted(rows, key=lambda row: row["source_ordinal"])
    numbered = []
    for index, row in enumerate(ordered, start=1):
        copied = dict(row)
        copied["source_ordinal"] = index
        numbered.append(copied)
    return tuple(numbered)


class PreservedInputs(unittest.TestCase):
    def test_five_frozen_design_documents_are_unchanged(self):
        for name, expected in FROZEN.items():
            self.assertEqual(_file_digest(DESIGN / name), expected, name)

    def test_original_ed25_proposal_bytes_are_one_of_two_identities(self):
        evidence = (
            ROOT / "machine_sorter" / "evidence" / "ED25_PROPOSAL_FINGERPRINTS.txt"
        ).read_text(encoding="utf-8")
        for name, (accepted, published) in PROPOSAL.items():
            self.assertIn(accepted[1], evidence, name)
            self.assertIn(published[1], evidence, name)
            payload = (AMENDMENT / name).read_bytes()
            self.assertEqual(payload.count(b"\r"), payload.count(b"\r\n"), name)
            reduced = payload.replace(b"\r\n", b"\n")
            self.assertNotIn(b"\r", reduced, name)
            identities = {accepted, published}
            self.assertIn((len(payload), _digest(payload)), identities, name)
            self.assertEqual((len(reduced), _digest(reduced)), published, name)
            if b"\r\n" in payload:
                self.assertEqual((len(payload), _digest(payload)), accepted, name)
                self.assertEqual(len(payload) - len(reduced), payload.count(b"\r\n"), name)
                partial = payload.replace(b"\r\n", b"\n", 1)
                self.assertNotIn((len(partial), _digest(partial)), identities, name)
            else:
                restored = payload.replace(b"\n", b"\r\n")
                self.assertEqual((len(restored), _digest(restored)), accepted, name)
            mutated = bytearray(payload)
            for index, byte in enumerate(mutated):
                if byte not in (10, 13):
                    mutated[index] = byte ^ 1
                    break
            changed = bytes(mutated)
            self.assertNotIn((len(changed), _digest(changed)), identities, name)
            self.assertNotEqual(payload, changed)

    def test_frozen_and_fixed_files_have_no_second_newline_identity(self):
        pinned = [(DESIGN / name, expected) for name, expected in FROZEN.items()]
        pinned.extend((AMENDMENT / name, expected) for name, expected in FIXED_FILES.items())
        for path, expected in pinned:
            data = path.read_bytes()
            self.assertEqual((len(data), _digest(data)), expected, path.name)
            self.assertEqual(data.replace(b"\r\n", b"\n"), data, path.name)

    def test_fixed_review_files_match_the_supplied_archive(self):
        for name, expected in FIXED_FILES.items():
            self.assertEqual(_file_digest(AMENDMENT / name), expected, name)

    def test_four_source_witnesses_keep_the_ed25_digests(self):
        route = pair(route_rules())
        count = pair(count_rules())
        found = {
            "route-rules": route[0],
            "route-architecture": route[1],
            "count-rules": count[0],
            "count-architecture": count[1],
        }
        for name, data in found.items():
            self.assertEqual((len(data), _digest(data)), SOURCE_WITNESSES[name], name)

    def test_witness_generator_reproduces_the_stored_bytes(self):
        script = WITNESSES / "mixed_literal_witness.py"
        env = os.environ.copy()
        env["PYTHONPATH"] = str(ROOT)
        with tempfile.TemporaryDirectory() as temp:
            completed = subprocess.run(
                [sys.executable, str(script), temp],
                cwd=str(ROOT), env=env, capture_output=True, check=False,
            )
            self.assertEqual(completed.returncode, 0, completed.stderr.decode("utf-8", "replace"))
            for name in ("MIXED_RULES.json", "MIXED_ARCHITECTURE.json"):
                self.assertEqual((Path(temp) / name).read_bytes(), (WITNESSES / name).read_bytes())


class MetaOwnership(unittest.TestCase):
    def test_meta_document_is_check_valid_and_not_a_public_operation(self):
        import machine_sorter
        self.assertNotIn("meta", machine_sorter.__all__)
        packed = _meta()
        report = check(packed[0], packed[1])
        self.assertTrue(report.passed, getattr(report, "csv_bytes", b""))
        rules = read_rules(packed[0])
        arch = read_rules(packed[1])
        self.assertIsInstance(rules, Document)
        self.assertEqual(rules.payload.get("schema"), "machine-sorter.meta")
        self.assertEqual(rules.payload.get("schema_version"), "1.0.0")
        self.assertEqual(rules.payload.get("ruleset_id"), "machine-sorter.meta")
        self.assertEqual(
            rules.payload.get("description"),
            "S.V10 meta projection. Cross-check schema only. No mathematical result.",
        )
        self.assertIsNone(maybe(arch.payload, "description"))
        commands = rules.payload.get("commands")
        self.assertEqual(len(commands), 1)
        command_row = commands[0]
        self.assertEqual(command_row.get("command"), "cross-check")
        self.assertEqual(command_row.get("component"), "META")
        self.assertEqual(command_row.get("request_bundle"), "MetaRuleset")
        self.assertEqual(command_row.get("result_bundle"), "MetaCheckResult")
        self.assertNotEqual(
            command_row.get("request_bundle"), command_row.get("result_bundle"),
        )
        sections = {row.get("bundle"): row for row in rules.payload.get("sections")}
        self.assertEqual(sections["MetaRuleset"].get("role"), "input")
        self.assertEqual(sections["MetaCheckResult"].get("role"), "output")
        writers = rules.payload.get("writers")
        by_bundle = {}
        for row in writers:
            by_bundle.setdefault(row.get("bundle"), []).append(row)
        self.assertEqual(
            [(row.get("writer_id"), row.get("kind")) for row in by_bundle["MetaRuleset"]],
            [("fixture", "fixture")],
        )
        self.assertEqual(
            [(row.get("writer_id"), row.get("kind")) for row in by_bundle["MetaCheckResult"]],
            [("out", "invocation")],
        )
        complete = [
            row for row in rules.payload.get("bundles")
            if row.get("bundle") == "MetaCheckResult" and row.get("field") == "complete"
        ]
        self.assertEqual(len(complete), 1)
        self.assertEqual(complete[0].get("scalar_type"), "BOOL")
        self.assertEqual(complete[0].get("presence"), "required")
        status = sv10_status()
        self.assertTrue(status["complete"])
        self.assertEqual(status["schema_id"], "machine-sorter.rules")
        self.assertIn("machine-sorter.rules", status["reason"])
        self.assertIn("machine-sorter.meta", status["reason"])

    def test_kind_enum_keeps_job_and_meta_collection_has_no_source_ordinal(self):
        packed = _meta()
        rules = read_rules(packed[0]).payload
        kind = [
            row for row in rules.get("columns")
            if row.get("table") == "SectionWriter" and row.get("column") == "kind"
        ]
        self.assertEqual(len(kind), 1)
        bootstrap = {
            obj.name: obj for obj in rules_schema()[0].types
        }["SectionWriter"]
        expected = tuple(
            field.type.values for field in bootstrap.fields if field.name == "kind"
        )[0]
        self.assertEqual(expected, ("invocation", "fixture", "edge", "job"))
        self.assertEqual(tuple(kind[0].get("enum_values")), expected)
        meta_columns = [
            row.get("column") for row in rules.get("columns")
            if row.get("table") == "MetaCollection"
        ]
        self.assertEqual(meta_columns, ["collection_id", "presence"])
        self.assertIn(
            "source_ordinal",
            [row.get("column") for row in rules.get("columns") if row.get("table") == "EdgeStep"],
        )
        self.assertIn(
            "source_ordinal",
            [
                row.get("column") for row in rules.get("columns")
                if row.get("table") == "EdgeStepLiteral"
            ],
        )

    def test_generated_registry_rejects_bootstrap_envelopes(self):
        packed = _meta()
        container = open_container(*packed)
        registry = container.registry["MetaRuleset"]
        self.assertEqual(registry.schema_id, "machine-sorter.meta")
        self.assertNotEqual(registry.schema_id, "machine-sorter.rules")
        route = pair(route_rules())
        self.assertIsInstance(decode_document(route[0], (registry,)), Rejection)
        self.assertIsInstance(decode_document(packed[0], (registry,)), Rejection)
        self.assertIsInstance(read_rules(packed[0]), Document)

    def test_job_survives_projection_and_check_still_rejects_it(self):
        body = count_rules()
        writers = []
        for item in body["writers"]:
            fields = dict(item.fields)
            if fields["writer_id"] == "in":
                fields["kind"] = "job"
            writers.append(tagged("SectionWriter", fields))
        body["writers"] = tuple(writers)
        packed = approved(body)
        self.assertIsInstance(read_rules(packed[0]), Document)
        report = check(*packed[:2])
        self.assertFalse(report.passed)
        projected = project_rules(packed[0])
        self.assertTrue(projected.accepted, projected.code)
        kinds = [row["kind"] for row in projected.payload["SectionWriter"]]
        self.assertIn("job", kinds)
        self.assertTrue(sv10_round_trip(packed[0], *_meta()).accepted)
        arch = project_rules(packed[1])
        self.assertIn("job", [row["kind"] for row in arch.payload["ArchSectionWriter"]])


class RoundTrip(unittest.TestCase):
    def test_fixed_sources_and_the_meta_document_itself(self):
        meta = _meta()
        documents = {
            "count-rules": pair(count_rules())[0],
            "count-architecture": pair(count_rules())[1],
            "route-rules": pair(route_rules())[0],
            "route-architecture": pair(route_rules())[1],
            "mixed-rules": _mixed("MIXED_RULES.json"),
            "mixed-architecture": _mixed("MIXED_ARCHITECTURE.json"),
            "meta-rules": meta[0],
            "meta-architecture": meta[1],
        }
        for name, document in documents.items():
            result = sv10_round_trip(document, *meta)
            self.assertIsInstance(result, MetaResult, name)
            self.assertTrue(result.accepted, (name, result.code))

    def test_corpus_of_check_valid_rule_documents(self):
        meta = _meta()
        seen = []
        for name, body in _bodies():
            packed = pair(body)
            for side, document in (("rules", packed[0]), ("architecture", packed[1])):
                label = name + "-" + side
                result = sv10_round_trip(document, *meta)
                self.assertTrue(getattr(result, "accepted", False), (label, getattr(result, "code", result)))
                seen.append((label, _digest(document)))
        names = [item[0] for item in seen]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(len(seen), 34)
        self.assertIn("route-rules", names)
        self.assertIn("count-architecture", names)
        self.assertIn("lattice-max-2-rules", names)
        self.assertIn("fixture-io-architecture", names)

    def test_mixed_witness_shape_zero_false_rational_and_empty_slot(self):
        meta = _meta()
        rules = project_rules(_mixed("MIXED_RULES.json"))
        arch = project_rules(_mixed("MIXED_ARCHITECTURE.json"))
        self.assertTrue(rules.accepted and arch.accepted)
        self.assertEqual(rules.payload["ruleset_id"], "meta.witness")
        self.assertEqual(rules.payload["version"], "1.0.0")
        self.assertIn("description", rules.payload)
        self.assertNotIn("description", arch.payload)
        marks = {
            row["collection_id"]: row["presence"] for row in rules.payload["MetaCollection"]
        }
        self.assertEqual(marks["relations"], "empty")
        self.assertEqual(marks["foreign_keys"], "absent")
        self.assertEqual(marks["conditions"], "absent")
        self.assertEqual(marks["field_conditions"], "absent")
        arch_marks = {
            row["collection_id"]: row["presence"] for row in arch.payload["MetaCollection"]
        }
        self.assertEqual(arch_marks["arch_relations"], "empty")
        self.assertEqual(arch_marks["relations"], "absent")
        parents = rules.payload["EdgeStep"]
        self.assertEqual(
            sorted(row["source_ordinal"] for row in parents), list(range(1, 8)),
        )
        children = rules.payload["EdgeStepLiteral"]
        self.assertEqual(len(children), 9)
        self.assertEqual(len(arch.payload["ArchEdgeStepLiteral"]), 9)
        found = [
            (
                row["step"], row["slot"], row["ordinal"], row["literal_kind"],
                row.get(row["literal_kind"]),
            )
            for row in sorted(children, key=lambda item: item["source_ordinal"])
        ]
        two = rational(2, 3)
        half = rational(-1, 2)
        self.assertEqual(found, [
            (2, "values", 1, "int", 0),
            (2, "values", 2, "int", -2),
            (3, "values", 1, "rat", two),
            (3, "values", 2, "rat", half),
            (4, "values", 1, "text", "é"),
            (4, "values", 2, "text", "zero"),
            (5, "ok_values", 1, "bool", False),
            (5, "blocked_values", 1, "bool", True),
            (6, "ok_values", 1, "bool", False),
        ])
        self.assertIs(type(found[0][4]), int)
        self.assertIs(type(found[2][4]), Rational)
        self.assertIs(found[6][4], False)
        by_step = {row["step"]: row for row in parents}
        self.assertEqual(by_step[1]["values_presence"], "absent")
        self.assertEqual(by_step[6]["blocked_values_presence"], "empty")
        self.assertEqual(by_step[6]["ok_values_presence"], "nonempty")
        self.assertFalse(any(
            row["step"] == 6 and row["slot"] == "blocked_values" for row in children
        ))
        encoded = encode_projection(rules.payload, *meta)
        tagged_bytes = tag(encoded, *meta, "MetaRuleset")
        outcome = sort(tagged_bytes, meta_writer(meta[2]), *meta)
        self.assertTrue(outcome.accepted, outcome.csv_bytes)
        frozen = freeze(outcome.payload)
        step_five = [
            row["slot"] for row in frozen["EdgeStepLiteral"] if row["step"] == 5
        ]
        self.assertEqual(step_five, ["blocked_values", "ok_values"])
        rebuilt = invert(outcome.payload)
        self.assertTrue(rebuilt.accepted, rebuilt.code)
        self.assertEqual(rebuilt.payload["relations"], ())
        self.assertNotIn("foreign_keys", rebuilt.payload)
        self.assertIn("description", rebuilt.payload)
        arch_outcome_payload = project_rules(_mixed("MIXED_ARCHITECTURE.json")).payload
        arch_rebuilt = invert(self._sorted_payload(arch_outcome_payload, meta))
        self.assertTrue(arch_rebuilt.accepted, arch_rebuilt.code)
        self.assertEqual(arch_rebuilt.payload["arch_relations"], ())
        self.assertNotIn("description", arch_rebuilt.payload)
        self.assertNotIn("relations", arch_rebuilt.payload)

    def _sorted_payload(self, payload, meta):
        encoded = encode_projection(payload, *meta)
        tagged_bytes = tag(encoded, *meta, "MetaRuleset")
        outcome = sort(tagged_bytes, meta_writer(meta[2]), *meta)
        self.assertTrue(outcome.accepted, outcome.csv_bytes)
        return outcome.payload

    def test_shuffle_keeps_the_sorted_document(self):
        meta = _meta()
        projected = project_rules(pair(route_rules())[0])
        self.assertTrue(projected.accepted)
        original = self._sorted_document(projected.payload, meta)
        shuffled = _clone(projected.payload)
        for name in specification().order:
            shuffled[name] = tuple(reversed(shuffled[name]))
        self.assertNotEqual(
            [row["source_ordinal"] for row in projected.payload["EdgeStep"]],
            [row["source_ordinal"] for row in shuffled["EdgeStep"]],
        )
        self.assertEqual(self._sorted_document(shuffled, meta), original)

    def _sorted_document(self, payload, meta):
        encoded = encode_projection(payload, *meta)
        tagged_bytes = tag(encoded, *meta, "MetaRuleset")
        outcome = sort(tagged_bytes, meta_writer(meta[2]), *meta)
        self.assertTrue(outcome.accepted, outcome.csv_bytes)
        return outcome.document_bytes

    def test_changing_fitted_changes_the_rebuilt_payload(self):
        meta = _meta()
        source = pair(route_rules())[0]
        projected = project_rules(source)
        payload = _clone(projected.payload)
        matched = False
        for row in payload["EdgeStepLiteral"]:
            if row.get("text") == "fitted":
                row["text"] = "other"
                matched = True
        self.assertTrue(matched)
        rebuilt = invert(payload)
        self.assertTrue(rebuilt.accepted, rebuilt.code)
        self.assertNotEqual(
            canonical_rules_bytes(rebuilt.payload),
            canonical_rules_bytes(read_rules(source).payload),
        )
        texts = []
        for row in freeze(rebuilt.payload["edge_steps"]):
            for slot in ("values", "ok_values", "blocked_values"):
                for item in row.get(slot, ()):
                    if "text" in item:
                        texts.append(item["text"])
        self.assertIn("other", texts)
        self.assertNotIn("fitted", texts)

    def test_omitting_zero_or_false_changes_the_payload(self):
        meta = _meta()
        source = _mixed("MIXED_RULES.json")
        original = canonical_rules_bytes(read_rules(source).payload)
        without_zero = _clone(project_rules(source).payload)
        without_zero["EdgeStepLiteral"] = _renumber(_drop(
            without_zero["EdgeStepLiteral"],
            lambda row: row["step"] == 2 and row["ordinal"] == 1,
        ))
        kept = []
        for row in without_zero["EdgeStepLiteral"]:
            copied = dict(row)
            if copied["step"] == 2 and copied["ordinal"] == 2:
                copied["ordinal"] = 1
            kept.append(copied)
        without_zero["EdgeStepLiteral"] = tuple(kept)
        rebuilt = invert(without_zero)
        self.assertTrue(rebuilt.accepted, rebuilt.code)
        self.assertNotEqual(canonical_rules_bytes(rebuilt.payload), original)
        without_false = _clone(project_rules(source).payload)
        without_false["EdgeStep"] = _replace(
            without_false["EdgeStep"],
            lambda row: row["step"] == 5,
            ok_values_presence="absent",
        )
        without_false["EdgeStepLiteral"] = _renumber(_drop(
            without_false["EdgeStepLiteral"],
            lambda row: row["step"] == 5 and row["slot"] == "ok_values",
        ))
        rebuilt = invert(without_false)
        self.assertTrue(rebuilt.accepted, rebuilt.code)
        self.assertNotEqual(canonical_rules_bytes(rebuilt.payload), original)


class Refusals(unittest.TestCase):
    def _route(self):
        result = project_rules(pair(route_rules())[0])
        self.assertTrue(result.accepted, result.code)
        return _clone(result.payload)

    def _assert_code(self, payload, code):
        result = invert(payload)
        self.assertFalse(result.accepted)
        self.assertEqual(result.code, code)

    def test_literal_presence_ordinal_parent_and_variant(self):
        missing = self._route()
        missing["EdgeStepLiteral"] = _drop(
            missing["EdgeStepLiteral"],
            lambda row: row["step"] == 2 and row["slot"] == "values",
        )
        self._assert_code(missing, "literal-presence")
        absent = self._route()
        absent["EdgeStep"] = _replace(
            absent["EdgeStep"],
            lambda row: row["step"] == 2,
            values_presence="absent",
        )
        self._assert_code(absent, "literal-presence")
        empty = self._route()
        empty["EdgeStep"] = _replace(
            empty["EdgeStep"],
            lambda row: row["step"] == 2,
            values_presence="empty",
        )
        self._assert_code(empty, "literal-presence")
        both = self._route()
        both["EdgeStepLiteral"] = _replace(
            both["EdgeStepLiteral"],
            lambda row: row.get("text") == "A",
            int=1,
        )
        self._assert_code(both, "literal-variant")
        bare = self._route()
        rows = []
        for row in bare["EdgeStepLiteral"]:
            if row.get("text") == "A":
                copied = dict(row)
                del copied["text"]
                rows.append(copied)
            else:
                rows.append(row)
        bare["EdgeStepLiteral"] = tuple(rows)
        self._assert_code(bare, "literal-variant")
        extra = self._route()
        extra["EdgeStepLiteral"] = _replace(
            extra["EdgeStepLiteral"],
            lambda row: row.get("text") == "fitted",
            int=0,
        )
        self._assert_code(extra, "literal-variant")
        unknown = self._route()
        unknown["EdgeStepLiteral"] = _replace(
            unknown["EdgeStepLiteral"],
            lambda row: row.get("text") == "A",
            slot="nope",
        )
        self._assert_code(unknown, "literal-variant")
        mixed = _clone(project_rules(_mixed("MIXED_RULES.json")).payload)
        mixed["EdgeStepLiteral"] = _replace(
            mixed["EdgeStepLiteral"],
            lambda row: row["step"] == 3 and row["ordinal"] == 1,
            literal_kind="text",
        )
        self._assert_code(mixed, "literal-variant")
        gap = _clone(project_rules(_mixed("MIXED_RULES.json")).payload)
        gap["EdgeStepLiteral"] = _replace(
            gap["EdgeStepLiteral"],
            lambda row: row["step"] == 2 and row["ordinal"] == 2,
            ordinal=3,
        )
        self._assert_code(gap, "literal-ordinal")
        repeated = _clone(project_rules(_mixed("MIXED_RULES.json")).payload)
        repeated["EdgeStepLiteral"] = _replace(
            repeated["EdgeStepLiteral"],
            lambda row: row["step"] == 2 and row["ordinal"] == 2,
            ordinal=1,
        )
        self._assert_code(repeated, "literal-ordinal")
        orphan = self._route()
        orphan["EdgeStepLiteral"] = _replace(
            orphan["EdgeStepLiteral"],
            lambda row: row.get("text") == "A",
            edge_id="MISSING",
        )
        self._assert_code(orphan, "literal-parent")

    def test_duplicate_key_ordinal_and_catalogue(self):
        duplicated = self._route()
        extra = dict(duplicated["Command"][0])
        extra["source_ordinal"] = len(duplicated["Command"]) + 1
        duplicated["Command"] = duplicated["Command"] + (extra,)
        self._assert_code(duplicated, "duplicate-key")
        gap = self._route()
        last = dict(gap["Command"][-1])
        last["source_ordinal"] = last["source_ordinal"] + 1
        gap["Command"] = gap["Command"][:-1] + (last,)
        self._assert_code(gap, "ordinal")
        missing = self._route()
        missing["MetaCollection"] = missing["MetaCollection"][:-1]
        self._assert_code(missing, "collection-identity")
        repeated = self._route()
        rows = list(repeated["MetaCollection"])
        rows[1] = dict(rows[0])
        repeated["MetaCollection"] = tuple(rows)
        self._assert_code(repeated, "collection-identity")
        unknown = self._route()
        rows = list(unknown["MetaCollection"])
        rows[0] = dict(rows[0])
        rows[0]["collection_id"] = "nope"
        unknown["MetaCollection"] = tuple(rows)
        self._assert_code(unknown, "collection-identity")

    def test_edge_step_placed_only_in_the_architecture_table_is_data_loss(self):
        count = _clone(project_rules(pair(count_rules())[0]).payload)
        route = self._route()
        moved = dict(route["EdgeStep"][0])
        moved["ruleset_id"] = count["ruleset_id"]
        moved["version"] = count["version"]
        moved["source_ordinal"] = 1
        count["ArchEdgeStep"] = (moved,)
        self._assert_code(count, "data-loss")

    def test_invalid_source_documents_are_refused_rather_than_round_tripped(self):
        body = count_rules()
        body["commands"] = body["commands"] + body["commands"]
        packed = approved(body)
        projected = project_rules(packed[0])
        self.assertEqual(projected.code, "duplicate-key")
        self.assertFalse(getattr(sv10_round_trip(packed[0], *_meta()), "accepted", False))
        bad = count_rules()
        bad["edges"] = (edge("W-01", "project01.io", "CountResult", "project01.io", "CountRequest"),)
        bad["edge_steps"] = (step(
            "W-01", "main", 1, "filter",
            values=(tagged("Literal", {"int": 1, "text": "no"}),),
        ),)
        packed = approved(bad)
        projected = project_rules(packed[0])
        self.assertEqual(projected.code, "literal-variant")
        self.assertFalse(getattr(sv10_round_trip(packed[0], *_meta()), "accepted", False))


class RouteProjection(unittest.TestCase):
    def test_i01_literal_slots_match_the_ed25_table(self):
        projected = project_rules(pair(route_rules())[0])
        self.assertTrue(projected.accepted, projected.code)
        steps = {
            row["step"]: row for row in projected.payload["EdgeStep"]
            if row["edge_id"] == "I-01" and row["pipeline"] == "main"
        }
        children = [
            row for row in projected.payload["EdgeStepLiteral"]
            if row["edge_id"] == "I-01" and row["pipeline"] == "main"
        ]
        for number in (1, 3, 4, 7, 8):
            for slot in ("values", "ok_values", "blocked_values"):
                self.assertEqual(steps[number][slot + "_presence"], "absent", (number, slot))
        self.assertEqual(steps[2]["values_presence"], "nonempty")
        self.assertEqual(steps[5]["values_presence"], "nonempty")
        self.assertEqual(steps[6]["ok_values_presence"], "nonempty")
        self.assertEqual(steps[6]["blocked_values_presence"], "nonempty")
        found = {
            (row["step"], row["slot"], row["ordinal"]): row.get("text")
            for row in children
        }
        self.assertEqual(found[(2, "values", 1)], "A")
        self.assertEqual(found[(5, "values", 1)], "G")
        self.assertEqual(found[(6, "ok_values", 1)], "fitted")
        self.assertEqual(found[(6, "blocked_values", 1)], "unconstrained")
        self.assertEqual(len(children), 4)
