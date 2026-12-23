"""MachineReport construction and admission. P10-D02. ED-17. ED-20."""

import hashlib

from machine_exchange import Document, encode_document, incoming, tagged
from machine_sorter import sort, tag
from machine_sorter.support import WriterContext, freeze

from project10_integration.config import decode_exact
from project10_integration.records import ConfigurationRefusal

ASSUMPTIONS = (
    ("A1", "G-fit is primary"),
    ("A2", "Row 1 = M1 (or an M4 refinement)"),
    ("A3", "Rows meet: Row 2 then Row 3"),
    ("A4", "Finish line t* = b₃, terminal starts there"),
    ("A5", "Height model H₂: polygon and staircase both computed"),
    ("A6", "Outcome and valence are supplied, never inferred"),
)

LIMITATIONS = (
    ("L1", "abstract model only"),
    ("L2", "no audio"),
    ("L3", "no narrative meaning"),
    ("L4", "no Riemann-hypothesis claim"),
    ("L5", "fixture mode is not real integration"),
    ("L6", "coordinator acceptance is not F.8"),
)

CHECKS = ("X.V1", "X.V2", "X.V3", "X.V4", "version", "units", "assumptions")

# Fixture-graph applicability. Local result bundles have no sources table.
# Copied-value checks apply only after a routed map. Fixture mode does not
# infer real G.6 units or assumptions.
EDGE_TABLES = {
    "E-AB": ("Token", "token_id"),
    "E-BC": ("Mark", "mark_id"),
    "E-AC": ("Token", "token_id"),
    "E-AE": ("Token", "token_id"),
    "E-DE": ("Chip", "chip_id"),
    "E-AO": ("Token", "token_id"),
}
EDGE_MAPS = {
    "E-AB": (("Token", "value"), ("Token", "status")),
    "E-BC": (("Mark", "token_id"), ("Mark", "value")),
    "E-AC": (("Token", "value"), ("Token", "status")),
    "E-AE": (("Token", "value"), ("Token", "status")),
    "E-DE": (("Chip", "value"), ("Chip", "status")),
    "E-AO": (("Token", "value"), ("Token", "status")),
}


def payload_of(document):
    return freeze(document.payload)


def machine_status(stages, optional_absence):
    counts = {name: 0 for name in (
        "completed", "blocked", "not-run", "routing-error", "failed",
    )}
    for stage in stages:
        counts[stage["schedule"]] += 1
    if counts["routing-error"] or counts["failed"] or counts["not-run"]:
        status = "incomplete"
    elif counts["blocked"] or optional_absence:
        status = "complete-with-nonexistence"
    else:
        status = "complete"
    return status, counts


def _stage_row(stage):
    row = {
        "fixture_id": stage["fixture_id"],
        "stage_id": stage["stage_id"],
        "schedule": stage["schedule"],
    }
    if stage["schedule"] in {"completed", "failed"}:
        row["run_id"] = stage["run_id"]
        row["execution"] = stage["execution"]
        row["publication"] = stage["publication"]
    if stage["schedule"] in {"blocked", "not-run", "routing-error", "failed"}:
        row["reason"] = stage["reason"]
    if stage.get("blocked_by"):
        row["blocked_by"] = stage["blocked_by"]
    return tagged("Stage", row)


def encode_report(opened, stages, contributions, edges, edge_items, notes,
                  optional_absence):
    status, counts = machine_status(stages, optional_absence)
    payload = tagged("MachineReport", {
        "stages": tuple(_stage_row(stage) for stage in stages),
        "contributions": tuple(tagged("Contribution", row) for row in contributions),
        "edges": tuple(tagged("EdgeCheck", row) for row in edges),
        "edge_items": tuple(tagged("EdgeCheckItem", row) for row in edge_items),
        "notes": tuple(tagged("StageNote", row) for row in notes),
        "status": (tagged("MachineStatus", {
            "status_id": "machine",
            "status": status,
            "completed": counts["completed"],
            "blocked": counts["blocked"],
            "not_run": counts["not-run"],
            "routing_error": counts["routing-error"],
            "failed": counts["failed"],
        }),),
        "assumptions": tuple(
            tagged("Assumption", {"assumption_id": key, "statement": text})
            for key, text in ASSUMPTIONS
        ),
        "limitations": tuple(
            tagged("Limitation", {"limitation_id": key, "statement": text})
            for key, text in LIMITATIONS
        ),
    })
    encoded = encode_document(
        incoming("p10.coordinator.schema", "1.0.0", payload),
        opened.report_registry,
    )
    if type(encoded) is not bytes:
        return encoded
    decoded = decode_exact(encoded, opened.report_registry)
    if type(decoded) is ConfigurationRefusal:
        return decoded
    if type(decoded) is not Document:
        return decoded
    tagged_bytes = tag(
        encoded,
        opened.rule_bytes,
        opened.architecture_bytes,
        opened.rules_sha256,
        opened.architecture_sha256,
        "MachineReport",
    )
    if type(tagged_bytes) is not bytes:
        return ConfigurationRefusal("report admission failed")
    writer = WriterContext(
        "invocation", opened.rules_sha256,
        component="P10", command="machine", run_id="0" * 32,
    )
    sorted_outcome = sort(
        tagged_bytes, writer,
        opened.rule_bytes, opened.architecture_bytes,
        opened.rules_sha256, opened.architecture_sha256,
    )
    if (
        type(sorted_outcome).__name__ != "SortOutcome"
        or sorted_outcome.accepted is not True
        or type(sorted_outcome.document_bytes) is not bytes
    ):
        return ConfigurationRefusal("report admission failed")
    sorted_bytes = sorted_outcome.document_bytes
    admitted = decode_exact(sorted_bytes, opened.report_registry)
    if type(admitted) is ConfigurationRefusal:
        return admitted
    if type(admitted) is not Document:
        return admitted
    return sorted_bytes, admitted, status, counts


def _rows(payload, table):
    field = {
        "Token": "token",
        "Mark": "mark",
        "Chip": "chip",
        "Outcome": "outcome",
    }.get(table)
    if field is None:
        return ()
    value = payload.get(field) if hasattr(payload, "get") else None
    if value is None:
        return ()
    return tuple(freeze(item) for item in value)


def _document_meta(document_bytes):
    try:
        import json
        parsed = json.loads(document_bytes.decode("utf-8"))
    except (UnicodeError, ValueError):
        return None
    if type(parsed) is not dict:
        return None
    return parsed.get("schema"), parsed.get("schema_version"), parsed.get("payload")


def evaluate_edge_checks(edge_id, classified, route_outcome, producer_bytes,
                         producer_sha256, producer_run, fixture_id,
                         producer_fixture, rules_schema, rules_version,
                         producer_payload):
    """Independently establish each applicable fixture-graph check."""

    results = {}
    digest_ok = (
        type(producer_bytes) is bytes
        and hashlib.sha256(producer_bytes).hexdigest() == producer_sha256
    )
    run_ok = type(producer_run) is str and len(producer_run) == 32
    fixture_ok = fixture_id == producer_fixture
    table, key_column = EDGE_TABLES.get(edge_id, (None, None))
    rows = _rows(producer_payload or {}, table) if table else ()
    unique_key = False
    key_kind_ok = False
    if len(rows) == 1 and key_column:
        key_value = rows[0].get(key_column)
        unique_key = type(key_value) is str and key_value != ""
        key_kind_ok = unique_key
    sources = ()
    records = ()
    complete = False
    blocked = False
    if type(route_outcome).__name__ == "RouteOutcome":
        sources = tuple(route_outcome.sources or ())
        records = tuple(route_outcome.records or ())
        complete = bool(route_outcome.complete)
        blocked = route_outcome.outcome == "blocked"
    source_identity_ok = True
    if sources:
        for source in sources:
            item = freeze(source) if not hasattr(source, "get") else source
            if hasattr(source, "get"):
                item = freeze(source)
            sha = item.get("source_document_sha256")
            run = item.get("source_run")
            if sha != producer_sha256 or run != producer_run:
                source_identity_ok = False
    if classified == "routed" and complete and digest_ok and run_ok and source_identity_ok:
        results["X.V1"] = (True, "source-sha-and-run")
    elif classified == "blocked" and blocked and digest_ok and run_ok:
        results["X.V1"] = (True, "producer-identity-verified")
    elif classified == "routing-error":
        results["X.V1"] = (False, "producer-identity-failed")
    else:
        results["X.V1"] = (False, "not-performed")

    if classified in {"routed", "blocked"} and unique_key and fixture_ok:
        results["X.V2"] = (True, "source-table-and-key")
    elif classified == "routing-error":
        results["X.V2"] = (False, "source-key-failed")
    else:
        results["X.V2"] = (False, "not-performed")

    if classified == "routed" and complete and records and rows:
        copied_ok = True
        source_row = rows[0]
        copied = {}
        for rec in records:
            item = freeze(rec)
            column = item.get("_column") or str(item.get("tag") or "").split(".")[-1]
            if column:
                copied[column] = item.get("_value", item.get(column))
        for _table, column in EDGE_MAPS.get(edge_id, ()):
            if copied.get(column) != source_row.get(column):
                copied_ok = False
        results["X.V3"] = (
            copied_ok,
            "copied-value-equality" if copied_ok else "copied-value-mismatch",
        )
    elif classified == "blocked":
        results["X.V3"] = (False, "not-performed")
    elif classified == "routing-error":
        results["X.V3"] = (False, "copied-value-unverified")
    else:
        results["X.V3"] = (False, "not-performed")

    if classified == "routed" and complete and key_kind_ok:
        keypart_ok = True
        if sources:
            for source in sources:
                item = freeze(source)
                keys = item.get("source_key") or ()
                if not keys:
                    keypart_ok = False
                for part in keys:
                    piece = freeze(part)
                    if type(piece.get("text")) is not str or not piece.get("column"):
                        keypart_ok = False
        results["X.V4"] = (
            keypart_ok,
            "keypart-kinds" if keypart_ok else "keypart-mismatch",
        )
    elif classified == "blocked":
        results["X.V4"] = (False, "not-performed")
    elif classified == "routing-error":
        results["X.V4"] = (False, "keypart-unverified")
    else:
        results["X.V4"] = (False, "not-performed")

    meta = _document_meta(producer_bytes) if type(producer_bytes) is bytes else None
    version_ok = (
        meta is not None
        and meta[0] == rules_schema
        and meta[1] == rules_version
    )
    if classified in {"routed", "blocked"} and version_ok:
        results["version"] = (True, "fixture-schema-version")
    elif classified == "routing-error":
        results["version"] = (False, "version-mismatch")
    else:
        results["version"] = (False, "not-performed")

    if classified == "routed" and complete:
        results["units"] = (True, "fixture-units-dash-no-conversion")
    else:
        results["units"] = (False, "not-performed")

    if classified in {"routed", "blocked"}:
        results["assumptions"] = (
            True, "fixture mode; real assumptions not inferred",
        )
    else:
        results["assumptions"] = (False, "not-performed")
    return results


def edge_items_for(fixture_id, edge_id, to_stage, outcome, route_outcome,
                   evidence=None):
    rows = []
    evidence = evidence or {}
    checks = evaluate_edge_checks(
        edge_id, outcome, route_outcome,
        evidence.get("producer_bytes"),
        evidence.get("producer_sha256"),
        evidence.get("producer_run"),
        fixture_id,
        evidence.get("producer_fixture", fixture_id),
        evidence.get("schema", "p10-test.schema"),
        evidence.get("schema_version", "1.0.0"),
        evidence.get("producer_payload"),
    )
    for check in CHECKS:
        passed, detail = checks[check]
        if outcome == "blocked" and check in {"X.V3", "X.V4", "units"}:
            passed, detail = False, "not-performed"
        rows.append({
            "fixture_id": fixture_id,
            "edge_id": edge_id,
            "to_stage": to_stage,
            "check": check,
            "passed": passed,
            "detail": detail,
        })
    return rows
