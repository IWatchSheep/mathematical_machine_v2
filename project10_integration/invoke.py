"""Prepare, execute, and output STORE. C4. ED-15. P10-D03."""

import hashlib

from machine_exchange import Document, decode_document, encode_document
from machine_runner import CallerFault, call_digest, call_record
from machine_runner.paths import read_ordinary
from machine_sorter import store
from machine_sorter.generate import registry_for
from machine_sorter.store import StoreOutcome
from machine_sorter.support import freeze

from project10_integration.records import ConfigurationRefusal, TrustRefusal
from project10_integration.route_stage import RuntimeContainer, _container_args
from project10_integration.verify import (
    READ_LIMIT,
    inspect_store_outcome,
    load_trusted_snapshot,
)

# Result bundles have no sources table. Copied-value checks use rule maps.
LOCAL_COMMANDS = {"emit_a", "emit_d", "join_c", "pair_e", "opt_o"}
COPIED_COMMANDS = {
    "take_b": (("token", "token_id"), ("token", "value")),
}


def _os(path):
    import os
    if os.name == "nt":
        return path.replace("/", "\\")
    return path


def _call_store(callable_store, *args, **kwargs):
    try:
        return callable_store(*args, **kwargs)
    except Exception as error:
        return error


def _payload_rows(payload, field):
    value = payload.get(field) if hasattr(payload, "get") else None
    if value is None:
        return ()
    return tuple(freeze(item) for item in value)


def _sources(payload):
    if payload is None:
        return None
    if "sources" not in payload:
        return None
    value = payload.get("sources")
    if value is None:
        return ()
    return tuple(freeze(item) for item in value)


def verify_input_sources(opened, stage, input_bytes, published, fixtures):
    from project10_integration.registry import TEST_COMMANDS
    bundle = TEST_COMMANDS[stage["command"]][1]
    decoded = decode_document(
        input_bytes, registry_for(opened.test_registries, bundle),
    )
    if type(decoded) is not Document:
        return False, "input decode failure"
    payload = freeze(decoded.payload)
    sources = _sources(payload)
    command = stage["command"]
    if command in {"emit_a", "emit_d"}:
        if sources:
            return False, "unexpected fixture SourceRef"
        return True, "local-fixture-input"
    if sources is None:
        if command in {"take_b", "join_c", "pair_e"}:
            return False, "missing input SourceRef"
        if command == "opt_o":
            return True, "optional-token-absent"
        return True, "no-applicable-sources"
    producers = {
        row["run_id"]: row
        for key, row in published.items()
        if key[0] == stage["fixture_id"]
    }
    fixture_digests = {
        digest for fixture_id, digest, body, _bundle in fixtures
        if fixture_id == stage["fixture_id"]
    }
    for source in sources:
        origin = source.get("origin")
        digest = source.get("source_document_sha256")
        run = source.get("source_run")
        table = source.get("source_table")
        keys = source.get("source_key") or ()
        if origin == "fixture":
            if digest not in fixture_digests:
                return False, "fixture SourceRef digest mismatch"
            continue
        if origin != "upstream":
            return False, "unapproved source origin"
        producer = producers.get(run)
        if producer is None or producer["sha256"] != digest:
            return False, "SourceRef identity mismatch"
        producer_payload = freeze(
            decode_document(
                producer["bytes"],
                registry_for(opened.test_registries, producer["bundle"]),
            ).payload
        ) if True else None
        field = {"Token": "token", "Mark": "mark", "Chip": "chip"}.get(table)
        rows = _payload_rows(producer_payload, field) if field else ()
        if len(rows) != 1:
            return False, "SourceRef row missing"
        if not keys:
            return False, "SourceRef key missing"
        key_ok = True
        for part in keys:
            piece = freeze(part)
            column = piece.get("column")
            text = piece.get("text")
            if str(rows[0].get(column)) != str(text) and rows[0].get(column) != text:
                # INT keys are not used; ID keys are text.
                if rows[0].get(column) != text:
                    key_ok = False
        if not key_ok:
            return False, "SourceRef key mismatch"
        derived = source.get("derived_table") or ""
        column = derived.split(".")[-1] if "." in derived else ""
        if column:
            request_field = {
                "Token": "token", "Mark": "mark", "Chip": "chip",
            }.get(derived.split(".")[0])
            request_rows = _payload_rows(payload, request_field) if request_field else ()
            if request_rows and request_rows[0].get(column) != rows[0].get(column):
                if column != "token_id" or request_rows[0].get(column) != rows[0].get(column):
                    if request_rows[0].get(column) != rows[0].get(column):
                        return False, "copied input value mismatch"
    return True, "input-sources-verified"


def verify_output_provenance(opened, stage, decoded, loaded_input):
    from project10_integration.registry import TEST_COMMANDS
    result_bundle = TEST_COMMANDS[stage["command"]][2]
    registry = registry_for(opened.test_registries, result_bundle)
    # Result bundles in the frozen test-only rules have no sources table.
    output_payload = freeze(decoded.payload)
    output_sources = _sources(output_payload)
    if output_sources is not None:
        return False, "forged output SourceRef"
    command = stage["command"]
    if command in LOCAL_COMMANDS:
        return True, "local-output-no-applicable-sourcerefs"
    if command in COPIED_COMMANDS:
        if type(loaded_input) is not Document:
            return False, "input decode failure"
        input_payload = freeze(loaded_input.payload)
        input_tokens = _payload_rows(input_payload, "token")
        marks = _payload_rows(output_payload, "mark")
        if len(input_tokens) != 1 or len(marks) != 1:
            return False, "copied output row missing"
        if (
            marks[0].get("token_id") != input_tokens[0].get("token_id")
            or marks[0].get("value") != input_tokens[0].get("value")
        ):
            return False, "copied output value mismatch"
        input_sources = _sources(input_payload)
        if not input_sources:
            return False, "missing input SourceRef"
        return True, "copied-output-values-verified"
    return False, "unclassified output provenance"


def invoke_stage(opened, stage, input_bytes, state, edges, published, fixtures):
    config = opened.config
    key = (stage["component"], stage["command"])
    call_fields = config["calls"].get(key)
    if call_fields is None:
        return {
            "schedule": "not-run",
            "reason": "no fixture process registered",
        }
    if (
        call_fields.get("component") != stage["component"]
        or call_fields.get("command") != stage["command"]
        or config.get("mode") != "fixture"
    ):
        return ConfigurationRefusal("substituted call metadata")
    availability = config["availability"].get(
        (stage["component"], stage["command"], config["mode"])
    ) or config["availability"].get((stage["component"], stage["command"]))
    if availability != "fixture-only":
        return ConfigurationRefusal("substituted call metadata")
    if call_fields.get("schema") != "p10-test.schema":
        return ConfigurationRefusal("substituted call metadata")
    try:
        call = call_record(**call_fields)
    except CallerFault as fault:
        return TrustRefusal("configuration call fault", {"message": str(fault)})
    digest = call_digest(call)
    runners = config.get("runners") or {}
    runner = runners.get(key, config["runner"])
    findings = runner.verify_artifact(call)
    state.setdefault("attempts", []).append({
        "stage_id": stage["stage_id"],
        "fixture_id": stage["fixture_id"],
        "findings": tuple(
            (item.number, item.kind, item.source, item.path) for item in findings
        ),
    })
    try:
        prepared = runner.prepare(call, input_bytes, config["timeout_ms"], digest)
    except CallerFault as fault:
        return TrustRefusal("prepare fault", {"message": str(fault)})
    if prepared.invocation is None:
        state["attempts"][-1]["run_id"] = prepared.run_id
        state["attempts"][-1]["prepare"] = "refused"
        return {
            "schedule": "not-run",
            "reason": "prepare-refused",
        }
    for edge in edges:
        if (
            edge["outcome"] == "routed"
            and edge["to_stage"] == stage["stage_id"]
            and edge["fixture_id"] == stage["fixture_id"]
        ):
            edge["to_run"] = prepared.run_id
    result = runner.execute(prepared.run_id)
    if result.status != "ok":
        return {
            "schedule": "failed",
            "run_id": prepared.run_id,
            "execution": result.status,
            "publication": "refused",
            "reason": "publication not attempted",
        }
    offered_path = prepared.invocation.work_directory + "/output.json"
    read_kind, offered = read_ordinary(offered_path.replace("\\", "/"), READ_LIMIT)
    if read_kind != "ordinary" or offered is None or len(offered) > READ_LIMIT:
        return {
            "schedule": "failed",
            "run_id": prepared.run_id,
            "execution": "ok",
            "publication": "refused",
            "reason": "output unreadable",
        }
    if hashlib.sha256(offered).hexdigest() != result.output_sha256:
        return {
            "schedule": "failed",
            "run_id": prepared.run_id,
            "execution": "ok",
            "publication": "refused",
            "reason": "output digest mismatch",
        }
    rule_bytes, architecture_bytes, rules_sha, architecture_sha = _container_args(opened)
    from project10_integration.registry import TEST_COMMANDS
    bundle = TEST_COMMANDS[stage["command"]][2]
    registry = registry_for(opened.test_registries, bundle)
    decoded = decode_document(offered, registry)
    if type(decoded) is not Document:
        return {
            "schedule": "failed",
            "run_id": prepared.run_id,
            "execution": "ok",
            "publication": "refused",
            "reason": "output decode failure",
        }
    loaded_input = decode_document(
        input_bytes, registry_for(opened.test_registries, TEST_COMMANDS[stage["command"]][1]),
    )
    sources_ok, source_detail = verify_input_sources(
        opened, stage, input_bytes, published, fixtures,
    )
    if not sources_ok:
        return {
            "schedule": "failed",
            "run_id": prepared.run_id,
            "execution": "ok",
            "publication": "refused",
            "reason": source_detail,
        }
    output_ok, output_detail = verify_output_provenance(
        opened, stage, decoded, loaded_input,
    )
    if not output_ok:
        return {
            "schedule": "failed",
            "run_id": prepared.run_id,
            "execution": "ok",
            "publication": "refused",
            "reason": output_detail,
        }
    refused = load_trusted_snapshot(
        state["section_root"], state["seq"], state["head"],
    )
    if type(refused) is TrustRefusal:
        return refused
    stored = _call_store(
        store,
        "output",
        runner=runner,
        result=result,
        offered_bytes=offered,
        expected_invocation=prepared.invocation,
        section_root=state["section_root"],
        rule_bytes=rule_bytes,
        architecture_bytes=architecture_bytes,
        rules_sha256=rules_sha,
        architecture_sha256=architecture_sha,
    )
    canonical = encode_document(decoded, registry)
    if type(canonical) is not bytes:
        return {
            "schedule": "failed",
            "run_id": prepared.run_id,
            "execution": "ok",
            "publication": "refused",
            "reason": "output decode failure",
        }
    canonical_sha = hashlib.sha256(canonical).hexdigest()
    canonical_size = len(canonical)
    expected = {
        "bundle": bundle,
        "ruleset_id": "p10-test",
        "ruleset_sha256": rules_sha,
        "sha256": canonical_sha,
        "size": canonical_size,
        "writer_kind": "invocation",
        "component": stage["component"],
        "command": stage["command"],
        "run_id": prepared.run_id,
        "stage": stage["stage_id"],
    }
    inspected = inspect_store_outcome(
        stored, state["section_root"], state["seq"], state["head"],
        RuntimeContainer(opened), state["anchor_path"],
        expected,
    )
    if type(inspected) is TrustRefusal:
        return inspected
    if type(inspected) is StoreOutcome:
        return {
            "schedule": "failed",
            "run_id": prepared.run_id,
            "execution": "ok",
            "publication": "refused",
            "reason": inspected.status,
        }
    body, seq, head, payload = inspected
    state["seq"] = seq
    state["head"] = head
    return {
        "schedule": "completed",
        "run_id": prepared.run_id,
        "execution": "ok",
        "publication": "accepted",
        "bytes": body,
        "sha256": hashlib.sha256(body).hexdigest(),
        "instance_id": payload.get("instance_id"),
        "bundle": bundle,
    }
