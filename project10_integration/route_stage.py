"""Route, assemble, and input STORE. C3. P10-D04. P10-D05. C4."""

import hashlib

from machine_exchange import Document, decode_document
from machine_sorter import assemble, route, store
from machine_sorter.generate import registry_for
from machine_sorter.route import PresentSource, RouteOutcome, StageContext
from machine_sorter.store import StoreOutcome
from machine_sorter.support import WriterContext, freeze

from project10_integration.records import TrustRefusal
from project10_integration.report import edge_items_for
from project10_integration.verify import (
    inspect_store_outcome,
    load_section,
    load_trusted_snapshot,
)


def _container_args(opened):
    return (
        opened.test_rule_bytes,
        opened.test_architecture_bytes,
        opened.test_rules_sha256,
        opened.test_architecture_sha256,
    )


class RuntimeContainer:
    def __init__(self, opened):
        self.rule_bytes = opened.test_rule_bytes
        self.architecture_bytes = opened.test_architecture_bytes
        self.rules_sha256 = opened.test_rules_sha256
        self.architecture_sha256 = opened.test_architecture_sha256
        self.index = {
            "ruleset_id": "p10-test",
        }
        self.ruleset_id = "p10-test"


def _sha256(data):
    return hashlib.sha256(data).hexdigest()


def _decode_payload(opened, bundle, body):
    decoded = decode_document(body, registry_for(opened.test_registries, bundle))
    if type(decoded) is not Document:
        return None
    return freeze(decoded.payload)


def _contributor_rows(present):
    rows = []
    for source in present:
        context = source.context
        rows.append({
            "kind": "edge" if context.kind == "edge" else "fixture",
            "edge_id": context.edge_id or None,
            "from_run": context.from_run or None,
            "to_stage": context.to_stage or None,
            "fixture_id": context.fixture_id or None,
        })
    return rows


def _input_expected(opened, stage, present, assembled_bytes, bundle):
    expected = {
        "bundle": bundle,
        "ruleset_id": "p10-test",
        "ruleset_sha256": opened.test_rules_sha256,
        "sha256": _sha256(assembled_bytes),
        "size": len(assembled_bytes),
        "component": stage["component"],
        "command": stage["command"],
        "stage": stage["stage_id"],
    }
    if len(present) == 1:
        context = present[0].context
        expected["writer_kind"] = context.kind
        if context.kind == "fixture":
            expected["fixture_sha256"] = context.fixture_document_sha256
    else:
        expected["writer_kind"] = "assembled"
        expected["contributors"] = _contributor_rows(present)
    return expected


def _call_store(callable_store, *args, **kwargs):
    try:
        return callable_store(*args, **kwargs)
    except Exception as error:
        return error


def verified_producer_bytes(opened, published_row, state):
    loaded = load_section(
        "p10-test",
        published_row["bundle"],
        published_row["instance_id"],
        state["section_root"],
        state["head"],
        opened.test_rule_bytes,
        opened.test_architecture_bytes,
        opened.test_rules_sha256,
        opened.test_architecture_sha256,
    )
    if type(loaded) is TrustRefusal:
        return loaded
    if type(loaded) is not bytes:
        return TrustRefusal("load decode failure", {"bundle": published_row["bundle"]})
    if _sha256(loaded) != published_row["sha256"]:
        return TrustRefusal("section-modified", {"bundle": published_row["bundle"]})
    return loaded


def route_contributions(opened, stage, requirements, recorded, fixtures,
                        published, state):
    outcomes = []
    contributions = []
    edges = []
    edge_items = []
    notes = []
    present = []
    rule_bytes, architecture_bytes, rules_sha, architecture_sha = _container_args(opened)
    command = stage["command"]
    caller = stage["component"]
    fixture_rows = [
        row for row in fixtures
        if row[0] == stage["fixture_id"]
    ]
    from project10_integration.registry import TEST_COMMANDS, TEST_FIELD_SOURCES
    request_bundle = TEST_COMMANDS[command][1]
    for field, kind, edge_id in TEST_FIELD_SOURCES[command]:
        if kind != "fixture":
            continue
        matches = [
            (digest, body)
            for fixture_id, digest, body, bundle in fixture_rows
            if bundle == request_bundle
        ]
        if not matches:
            continue
        if len(matches) != 1:
            return TrustRefusal("duplicate contributor", {
                "fixture_id": stage["fixture_id"], "bundle": request_bundle,
            })
        digest, body = matches[0]
        if _sha256(body) != digest:
            return TrustRefusal("fixture identity mismatch", {"digest": digest})
        context = WriterContext(
            "fixture", rules_sha, command=command,
            fixture_document_sha256=digest, to_stage=stage["stage_id"],
            fixture_id=stage["fixture_id"],
        )
        present.append(PresentSource(
            "fixture-" + field, "fixture", context, body,
        ))
        contributions.append({
            "fixture_id": stage["fixture_id"],
            "to_stage": stage["stage_id"],
            "contribution_id": "fixture-" + field,
            "source": "fixture",
            "outcome": "routed",
        })
        outcomes.append(("fixture", "routed", None))
    for requirement in requirements:
        producer_record = recorded[(requirement["fixture_id"], requirement["requires_stage"])]
        if producer_record["schedule"] != "completed":
            if requirement["mode"] == "optional" and producer_record["schedule"] == "blocked":
                notes.append({
                    "fixture_id": stage["fixture_id"],
                    "stage_id": stage["stage_id"],
                    "note_id": "opt-" + requirement["edge_id"],
                    "text": "optional input absent: blocked by " + requirement["requires_stage"],
                })
            continue
        published_row = published[(requirement["fixture_id"], requirement["requires_stage"])]
        loaded = verified_producer_bytes(opened, published_row, state)
        if type(loaded) is TrustRefusal:
            return loaded
        producer_bytes = loaded
        producer_run = published_row["run_id"]
        producer_bundle = published_row["bundle"]
        producer_payload = _decode_payload(opened, producer_bundle, producer_bytes)
        source_context = WriterContext(
            "edge", rules_sha, command=command,
            edge_id=requirement["edge_id"], from_run=producer_run,
            to_stage=stage["stage_id"], fixture_id=stage["fixture_id"],
        )
        outcome = route(
            producer_bytes, requirement["edge_id"], source_context,
            rule_bytes, architecture_bytes, rules_sha, architecture_sha, caller,
        )
        classified = "routing-error"
        reason = "route refused"
        identity_ok = (
            _sha256(producer_bytes) == published_row["sha256"]
            and producer_payload is not None
            and requirement["fixture_id"] == stage["fixture_id"]
        )
        if (
            type(outcome) is RouteOutcome
            and outcome.complete
            and identity_ok
        ):
            classified = "routed"
            reason = ""
        elif (
            type(outcome) is RouteOutcome
            and outcome.outcome == "blocked"
            and outcome.rejections
            and identity_ok
        ):
            classified = "blocked"
            reason = "mathematical absence"
        edge_row = {
            "fixture_id": stage["fixture_id"],
            "edge_id": requirement["edge_id"],
            "to_stage": stage["stage_id"],
            "from_run": producer_run,
            "outcome": classified,
        }
        if classified != "routed":
            edge_row["reason"] = reason
        edges.append(edge_row)
        edge_items.extend(edge_items_for(
            stage["fixture_id"], requirement["edge_id"], stage["stage_id"],
            classified, outcome,
            {
                "producer_bytes": producer_bytes,
                "producer_sha256": published_row["sha256"],
                "producer_run": producer_run,
                "producer_fixture": requirement["fixture_id"],
                "schema": "p10-test.schema",
                "schema_version": "1.0.0",
                "producer_payload": producer_payload or {},
            },
        ))
        contrib = {
            "fixture_id": stage["fixture_id"],
            "to_stage": stage["stage_id"],
            "contribution_id": requirement["edge_id"],
            "source": "edge",
            "edge_id": requirement["edge_id"],
            "from_run": producer_run,
            "outcome": classified,
        }
        if classified != "routed":
            contrib["reason"] = reason
        contributions.append(contrib)
        outcomes.append((requirement, classified, outcome))
        if classified == "blocked" and requirement["mode"] == "optional":
            notes.append({
                "fixture_id": stage["fixture_id"],
                "stage_id": stage["stage_id"],
                "note_id": "opt-" + requirement["edge_id"],
                "text": "optional input absent: blocked by " + requirement["requires_stage"],
            })
        if classified == "routed":
            edge_context = WriterContext(
                "edge", rules_sha, command=command,
                edge_id=requirement["edge_id"], from_run=producer_run,
                to_stage=stage["stage_id"], fixture_id=stage["fixture_id"],
            )
            present.append(PresentSource(
                requirement["edge_id"], "edge", edge_context, producer_bytes,
                edge_id=requirement["edge_id"],
            ))
    if any(item[1] == "routing-error" for item in outcomes if item[0] != "fixture"):
        return "routing-error", contributions, edges, edge_items, notes, present
    required_blocked = [
        item for item in outcomes
        if item[0] != "fixture" and item[0]["mode"] == "required" and item[1] == "blocked"
    ]
    if required_blocked:
        return "blocked", contributions, edges, edge_items, notes, present
    return "routed", contributions, edges, edge_items, notes, present


def build_input(opened, stage, present, state):
    rule_bytes, architecture_bytes, rules_sha, architecture_sha = _container_args(opened)
    from project10_integration.registry import TEST_COMMANDS
    bundle = TEST_COMMANDS[stage["command"]][1]
    required_ids = tuple(source.contributor_id for source in present)
    assembled = assemble(
        tuple(present), required_ids, rule_bytes, architecture_bytes,
        rules_sha, architecture_sha,
        StageContext(bundle, stage["component"], stage["command"]),
    )
    if type(assembled).__name__ != "SortOutcome" or assembled.accepted is not True:
        return "routing-error"
    refused = load_trusted_snapshot(
        state["section_root"], state["seq"], state["head"],
    )
    if type(refused) is TrustRefusal:
        return refused
    if len(present) == 1:
        context = present[0].context
        original = present[0].producer_bytes
        contributions = None
    else:
        contexts = tuple(source.context for source in present)
        context = WriterContext(
            "assembled", rules_sha, command=stage["command"],
            contributors=contexts, to_stage=stage["stage_id"],
            fixture_id=stage["fixture_id"],
        )
        original = present[0].producer_bytes
        contributions = tuple(
            (source.context, source.producer_bytes) for source in present
        )
    stored = _call_store(
        store,
        "input",
        fixture_or_edge_bytes=original,
        source_context=context,
        offered_bytes=assembled.document_bytes,
        section_root=state["section_root"],
        rule_bytes=rule_bytes,
        architecture_bytes=architecture_bytes,
        rules_sha256=rules_sha,
        architecture_sha256=architecture_sha,
        contributions=contributions,
    )
    inspected = inspect_store_outcome(
        stored, state["section_root"], state["seq"], state["head"],
        RuntimeContainer(opened), state["anchor_path"],
        _input_expected(opened, stage, present, assembled.document_bytes, bundle),
    )
    if type(inspected) is TrustRefusal:
        return inspected
    if type(inspected) is StoreOutcome:
        return "routing-error"
    body, seq, head, payload = inspected
    state["seq"] = seq
    state["head"] = head
    return body, payload
