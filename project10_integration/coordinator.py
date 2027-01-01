"""PROJECT-10 run_machine. No mathematical operation. ED-3. ED-8."""

import hashlib
import json
import os

from machine_exchange import Document, decode_document
from machine_sorter.generate import registry_for
from machine_sorter.support import freeze

from project10_integration.config import decode_exact, open_configuration, sha256
from project10_integration.invoke import invoke_stage
from project10_integration.records import (
    ConfigurationRefusal,
    InputRejection,
    MachineRun,
    TrustRefusal,
)
from project10_integration.verify import admit_anchor_evidence, admit_anchor_location
from project10_integration.registry import (
    TEST_COMMANDS,
    TEST_EDGE_POLICY,
    TEST_FIELD_SOURCES,
    real_unavailability,
)
from project10_integration.report import encode_report, payload_of
from project10_integration.route_stage import build_input, route_contributions
from project10_integration.schedule import (
    apply_producer_defects,
    first_blocked,
    schedule_order,
)
from project10_integration.verify import load_trusted_snapshot, read_anchor


def reject_input(reason):
    return InputRejection(reason)


def _rows(payload, name):
    value = payload.get(name) if hasattr(payload, "get") else None
    if value is None:
        try:
            value = payload[name]
        except Exception:
            return ()
    return tuple(freeze(item) for item in value)


def admit_request(request_bytes, opened):
    decoded = decode_exact(request_bytes, opened.request_registry)
    if type(decoded) is ConfigurationRefusal:
        return decoded
    if type(decoded) is not Document:
        return reject_input("malformed MachineRequest")
    payload = payload_of(decoded)
    expected_edges = opened.config["inventory_sha256"]
    if opened.config["mode"] == "fixture":
        expected_edges = opened.test_rules_sha256
    if payload.get("edges") != expected_edges:
        return reject_input("edge rule set not approved")
    documents = opened.config.get("fixture_documents", {})
    identified = []
    for row in _rows(payload, "fixtures"):
        digest = row.get("document_sha256")
        body = documents.get(digest)
        if body is None or sha256(body) != digest:
            return reject_input("fixture identity mismatch")
        bundle = None
        if opened.config["mode"] == "fixture":
            for name, registry_schema in opened.test_registries.items():
                decoded_fixture = decode_document(
                    body, registry_for(opened.test_registries, name),
                )
                if type(decoded_fixture) is Document:
                    bundle = name
                    break
            if bundle is None:
                return reject_input("malformed fixture")
        identified.append((row.get("fixture_id"), digest, body, bundle))
    return decoded, identified


def _inventory_commands(opened):
    commands = {}
    if opened.config["mode"] == "real":
        inventory = opened.inventory
        for row in inventory.get("positions", []) + inventory.get("later_commands", []):
            commands[(row["component"], row["command"])] = row
        edges = {row["edge_id"]: row for row in inventory.get("carrying_edges", [])}
        return commands, edges
    commands = {}
    for command, (component, request, result) in TEST_COMMANDS.items():
        commands[(component, command)] = {
            "component": component,
            "command": command,
            "request_bundle": request,
            "result_bundle": result,
            "stage_id": command,
        }
    edges = {}
    payload = payload_of(opened.test_rules)
    for row in _rows(payload, "edges"):
        edges[row["edge_id"]] = row
    return commands, edges


def bind_stage_plan(opened, payload, fixtures, decision=None):
    """Bind the plan. ``decision`` is the normalized real availability, if any.

    With a decision, the availability table is not read here. P01.count is then
    source-free and pinned, and every other real stage is unavailable, so no
    contributor is missing. Without one, the accepted lookup is unchanged.
    """

    plan = list(_rows(payload, "plan"))
    requirements = list(_rows(payload, "requirements"))
    if not plan:
        return reject_input("empty StagePlan")
    plan_keys = [(row["fixture_id"], row["stage_id"]) for row in plan]
    if len(plan_keys) != len(set(plan_keys)):
        return reject_input("duplicate key")
    req_keys = [
        (row["fixture_id"], row["stage_id"], row["requires_stage"], row["edge_id"])
        for row in requirements
    ]
    if len(req_keys) != len(set(req_keys)):
        return reject_input("duplicate key")
    commands, edges = _inventory_commands(opened)
    stages = {(row["fixture_id"], row["stage_id"]): row for row in plan}
    for row in plan:
        if (row["component"], row["command"]) not in commands:
            return reject_input("unknown command")
        if opened.config["mode"] == "real":
            planned = commands[(row["component"], row["command"])]
            if row["stage_id"] != planned.get("stage_id", row["stage_id"]):
                return reject_input("stage identity mismatch")
        if opened.config["mode"] == "fixture" and row["command"] not in TEST_COMMANDS:
            return reject_input("fixture scope")
        if opened.config["mode"] == "fixture":
            component = TEST_COMMANDS[row["command"]][0]
            if row["component"] != component:
                return reject_input("fixture scope")
    carrying = {}
    for row in requirements:
        consumer = (row["fixture_id"], row["stage_id"])
        producer = (row["fixture_id"], row["requires_stage"])
        if consumer not in stages:
            return reject_input("missing consumer stage")
        if producer not in stages:
            return reject_input("missing producer stage")
        if row["edge_id"] not in edges:
            return reject_input("unknown edge")
        edge = edges[row["edge_id"]]
        producer_stage = stages[producer]
        consumer_stage = stages[consumer]
        if opened.config["mode"] == "real":
            if (
                producer_stage["component"] != edge["producer_component"]
                or producer_stage["command"] != edge["producer_command"]
            ):
                return reject_input("producer endpoint mismatch")
            if (
                consumer_stage["component"] != edge["consumer_component"]
                or consumer_stage["command"] != edge["consumer_command"]
            ):
                return reject_input("edge consumer mismatch")
            if row["mode"] != edge["mode"]:
                return reject_input("downgraded or mismatched mode")
        else:
            from_bundle = edge.get("from_bundle")
            to_bundle = edge.get("to_bundle")
            producer_result = TEST_COMMANDS[producer_stage["command"]][2]
            consumer_request = TEST_COMMANDS[consumer_stage["command"]][1]
            if producer_result != from_bundle:
                return reject_input("producer endpoint mismatch")
            if consumer_request != to_bundle:
                return reject_input("edge consumer mismatch")
            if row["mode"] != TEST_EDGE_POLICY[row["edge_id"]]:
                return reject_input("downgraded or mismatched mode")
        key = (row["fixture_id"], row["edge_id"], row["stage_id"])
        if key in carrying:
            return reject_input("duplicate carrying edge")
        carrying[key] = row
    fixture_bundles = {}
    fixture_counts = {}
    seen_refs = set()
    for fixture_id, digest, body, bundle in fixtures:
        ref = (fixture_id, digest)
        if ref in seen_refs:
            return reject_input("duplicate contributor")
        seen_refs.add(ref)
        key = (fixture_id, bundle)
        fixture_counts[key] = fixture_counts.get(key, 0) + 1
        if fixture_counts[key] > 1:
            return reject_input("duplicate contributor")
        fixture_bundles.setdefault(fixture_id, set()).add(bundle)
    availability = opened.config["availability"]
    for row in plan:
        available = False
        if decision is None:
            command_key = (row["component"], row["command"], opened.config["mode"])
            state = availability.get(command_key) or availability.get(
                (row["component"], row["command"])
            )
            available = (
                (opened.config["mode"] == "real" and state == "integrated")
                or (opened.config["mode"] == "fixture" and state == "fixture-only")
            )
        applicable = []
        if opened.config["mode"] == "real":
            for edge in opened.inventory.get("carrying_edges", []):
                if (
                    edge["consumer_component"] == row["component"]
                    and edge["consumer_command"] == row["command"]
                ):
                    applicable.append(edge["edge_id"])
        else:
            request_bundle = TEST_COMMANDS[row["command"]][1]
            for edge_id, edge in edges.items():
                if edge.get("to_bundle") == request_bundle:
                    applicable.append(edge_id)
        present_edges = {
            item["edge_id"] for item in requirements
            if item["fixture_id"] == row["fixture_id"] and item["stage_id"] == row["stage_id"]
        }
        for edge_id in applicable:
            if edge_id not in present_edges:
                return reject_input("missing contributor")
        if available and opened.config["mode"] == "fixture":
            call_fields = opened.config.get("calls", {}).get(
                (row["component"], row["command"])
            )
            if call_fields is not None and (
                call_fields.get("component") != row["component"]
                or call_fields.get("command") != row["command"]
                or call_fields.get("schema") != "p10-test.schema"
            ):
                return reject_input("substituted call metadata")
            for field, kind, edge_id in TEST_FIELD_SOURCES[row["command"]]:
                if kind == "fixture":
                    request_bundle = TEST_COMMANDS[row["command"]][1]
                    if request_bundle not in fixture_bundles.get(row["fixture_id"], set()):
                        return reject_input("missing contributor")
                    if fixture_counts.get((row["fixture_id"], request_bundle), 0) != 1:
                        return reject_input("duplicate contributor")
                elif kind == "edge" and edge_id not in present_edges:
                    policy = TEST_EDGE_POLICY[edge_id]
                    if policy == "required":
                        return reject_input("missing contributor")
        if opened.config["mode"] == "real" and available:
            return reject_input("missing contributor")
    order = schedule_order(plan, requirements)
    if order is None:
        return reject_input("plan violates dependency graph")
    return plan, requirements, order, stages


def _availability(opened, stage):
    availability = opened.config["availability"]
    state = availability.get(
        (stage["component"], stage["command"], opened.config["mode"])
    ) or availability.get((stage["component"], stage["command"]))
    if opened.config["mode"] == "real" and state != "integrated":
        return "not-run", real_unavailability(stage["component"])
    if opened.config["mode"] == "fixture" and state == "unavailable":
        return "not-run", "unavailable"
    if opened.config["mode"] == "fixture" and state != "fixture-only":
        return "not-run", "no fixture process registered"
    return "proceed", None


def _real_dispatch(config):
    """The normalized decision for real mode, or None for the accepted path."""

    if type(config) is not dict or "availability" not in config:
        return None
    mode = config.get("mode")
    if type(mode) is not str or mode != "real":
        return None
    from project10_integration.real_config import normalize_real_availability
    return normalize_real_availability(config["availability"])


def run_machine(request_bytes, config):
    decision = _real_dispatch(config)
    if type(decision) is ConfigurationRefusal:
        return decision
    # None is fixture mode, and unbound is a real run without an operation.
    if decision not in (None, "unbound"):
        from project10_integration.real_count import run_bound
        return run_bound(request_bytes, config, decision)
    opened = open_configuration(config)
    if type(opened) is ConfigurationRefusal:
        return opened
    admitted = admit_request(request_bytes, opened)
    if type(admitted) in {ConfigurationRefusal, InputRejection}:
        return admitted
    decoded, fixtures = admitted
    payload = payload_of(decoded)
    bound = bind_stage_plan(opened, payload, fixtures)
    if type(bound) is InputRejection:
        return bound
    plan, requirements, order, stages = bound
    located = admit_anchor_evidence(config["anchor_path"], config["section_root"])
    if located is not None:
        return located
    trusted = read_anchor(config["anchor_path"])
    if trusted is None:
        return TrustRefusal("malformed anchor", {"path": config["anchor_path"]})
    held_present = os.path.lexists(config["anchor_path"].replace("\\", "/").replace("/", os.sep))
    seq, head = trusted
    if "trusted_seq" in config:
        config_seq = config["trusted_seq"]
        config_head = config.get("trusted_head")
        if config_head is None:
            config_head = ""
        if (
            type(config_seq) is not int
            or isinstance(config_seq, bool)
            or config_seq < 0
            or type(config_head) is not str
        ):
            return TrustRefusal("conflicting independently held records", {
                "trusted_seq": config_seq, "trusted_head": config_head,
            })
        if held_present:
            if (config_seq, config_head) != trusted:
                return TrustRefusal("conflicting independently held records", {
                    "held": trusted,
                    "trusted_seq": config_seq,
                    "trusted_head": config_head,
                })
            seq, head = trusted
        elif config_seq != 0 or config_head != "":
            return TrustRefusal("missing independently held anchor", {
                "trusted_seq": config_seq,
                "trusted_head": config_head,
                "path": config["anchor_path"],
            })
        else:
            seq, head = config_seq, config_head
    snapshot = load_trusted_snapshot(config["section_root"], seq, head)
    if type(snapshot) is TrustRefusal:
        return snapshot
    state = {
        "section_root": config["section_root"],
        "anchor_path": config["anchor_path"],
        "seq": seq,
        "head": head,
        "attempts": [],
    }
    recorded = {}
    published = {}
    report_stages = []
    contributions = []
    edges = []
    edge_items = []
    notes = []
    optional_absence = False
    launches = 0
    by_stage = {}
    for row in requirements:
        by_stage.setdefault((row["fixture_id"], row["stage_id"]), []).append(row)
    for stage in order:
        stage_reqs = by_stage.get((stage["fixture_id"], stage["stage_id"]), [])
        gate, reason = _availability(opened, stage)
        record = {
            "fixture_id": stage["fixture_id"],
            "stage_id": stage["stage_id"],
            "stage": stage,
        }
        if gate == "not-run":
            record.update({"schedule": "not-run", "reason": reason})
            recorded[(stage["fixture_id"], stage["stage_id"])] = record
            report_stages.append(record)
            continue
        recorded_schedules = {
            key[1]: {"schedule": value["schedule"], "stage": value["stage"]}
            for key, value in recorded.items()
            if key[0] == stage["fixture_id"]
        }
        effect, blocked_by, completed, required_blocked, optional_blocked = (
            apply_producer_defects(stage_reqs, recorded_schedules)
        )
        if effect == "not-run":
            producer = recorded.get((stage["fixture_id"], blocked_by), {})
            producer_reason = producer.get("reason", "")
            reason = "prerequisite defect"
            if producer.get("schedule") == "not-run" and producer_reason in {
                "unavailable", "not-integrated", "no fixture process registered",
            }:
                reason = "prerequisite unavailable"
            record.update({
                "schedule": "not-run",
                "reason": reason,
                "blocked_by": blocked_by,
            })
            recorded[(stage["fixture_id"], stage["stage_id"])] = record
            report_stages.append(record)
            continue
        routed = route_contributions(
            opened, stage, stage_reqs, recorded, fixtures, published, state,
        )
        if type(routed) is TrustRefusal:
            return routed
        status, contribs, edge_rows, items, stage_notes, present = routed
        contributions.extend(contribs)
        edges.extend(edge_rows)
        edge_items.extend(items)
        notes.extend(stage_notes)
        if stage_notes:
            optional_absence = True
        if status == "routing-error":
            record.update({"schedule": "routing-error", "reason": "routing defect"})
            recorded[(stage["fixture_id"], stage["stage_id"])] = record
            report_stages.append(record)
            continue
        if status == "blocked" or required_blocked:
            producer = first_blocked(required_blocked, recorded_schedules)
            if producer is None and status == "blocked":
                blocked_edges = [
                    row for row in edge_rows if row["outcome"] == "blocked"
                ]
                producer = None
                for requirement in stage_reqs:
                    if requirement["edge_id"] in {
                        row["edge_id"] for row in blocked_edges
                    }:
                        producer = requirement["requires_stage"]
                        break
            record.update({
                "schedule": "blocked",
                "reason": "mathematical absence",
                "blocked_by": producer or stage["stage_id"],
            })
            recorded[(stage["fixture_id"], stage["stage_id"])] = record
            report_stages.append(record)
            continue
        built = build_input(opened, stage, present, state)
        if type(built) is TrustRefusal:
            return built
        if built == "routing-error":
            record.update({"schedule": "routing-error", "reason": "assemble refused"})
            recorded[(stage["fixture_id"], stage["stage_id"])] = record
            report_stages.append(record)
            continue
        input_bytes, _payload = built
        invoked = invoke_stage(
            opened, stage, input_bytes, state, edges, published, fixtures,
        )
        if type(invoked) in {TrustRefusal, ConfigurationRefusal}:
            return invoked
        launches += 1 if invoked.get("run_id") or invoked.get("schedule") != "not-run" else 0
        record.update(invoked)
        if invoked.get("schedule") == "completed":
            published[(stage["fixture_id"], stage["stage_id"])] = {
                "bytes": invoked["bytes"],
                "sha256": invoked["sha256"],
                "run_id": invoked["run_id"],
                "instance_id": invoked["instance_id"],
                "bundle": invoked["bundle"],
            }
        recorded[(stage["fixture_id"], stage["stage_id"])] = record
        report_stages.append({
            key: value for key, value in record.items()
            if key not in {"bytes", "sha256", "instance_id", "bundle", "stage"}
        })
    located = admit_anchor_evidence(config["anchor_path"], config["section_root"])
    if located is not None:
        return located
    snapshot = load_trusted_snapshot(
        config["section_root"], state["seq"], state["head"],
    )
    if type(snapshot) is TrustRefusal:
        return snapshot
    held = read_anchor(config["anchor_path"])
    if held is None:
        return TrustRefusal("malformed anchor", {"path": config["anchor_path"]})
    genesis = state["seq"] in (0, None) and not state["head"]
    if genesis:
        if held != (0, ""):
            return TrustRefusal("stale truncated or unanchored store", {
                "held": held, "seq": state["seq"], "head": state["head"],
            })
    elif held != (state["seq"], state["head"]):
        return TrustRefusal("stale truncated or unanchored store", {
            "held": held, "seq": state["seq"], "head": state["head"],
        })
    located = admit_anchor_evidence(config["anchor_path"], config["section_root"])
    if located is not None:
        return located
    encoded = encode_report(
        opened, report_stages, contributions, edges, edge_items, notes,
        optional_absence,
    )
    if type(encoded) is not tuple:
        return ConfigurationRefusal("report admission failed")
    report_bytes, report, status, counts = encoded
    evidence = {
        "interface_version": "1",
        "mode": config["mode"],
        "head": state["head"],
        "seq": state["seq"],
        "attempts": state["attempts"],
        "launches": launches,
        "status": status,
        "counts": counts,
    }
    return MachineRun(report_bytes, report, evidence)
