"""Real-mode P01.count binding for n = 1, 4, 6, and 12.

Approved Assignment 37C design, extended by p01_count_extension_design.

The coordinator schedules, the runner executes, the sorter stores, and the
accepted executable does the mathematics. Nothing here computes a count.
"""

from machine_exchange import Document, decode_document
from machine_runner.paths import ORDINARY, read_ordinary
from machine_sorter import sort, store, tag
from machine_sorter.support import WriterContext

from project10_integration import real_pins as pins
from project10_integration.config import refuse_configuration, sha256
from project10_integration.coordinator import (
    _rows,
    admit_request,
    bind_stage_plan,
    reject_input,
)
from project10_integration.real_config import (
    approved_view,
    container_arguments,
    installed_problem,
    open_real_configuration,
    real_availability,
)
from project10_integration.real_trust import (
    RunState,
    admit_case_ledger,
    bind_run,
    binding_problem,
    binding_refusal,
    case_refusal,
    exception_evidence,
    finding_rows,
    held_state,
    new_attempt,
    store_transaction,
)
from project10_integration.records import (
    ConfigurationRefusal,
    InputRejection,
    MachineRun,
    TrustRefusal,
)
from project10_integration.report import encode_report, payload_of
from project10_integration.verify import READ_LIMIT, admit_anchor_evidence, refuse_trust

_REFUSED = (InputRejection, ConfigurationRefusal)

# In this module the accepted name means the general procedure, which requires the
# case. The legacy n = 6 procedure of real_trust is not reachable by it. ED-48-9.
admit_real_ledger = admit_case_ledger


def plan_problem(rows):
    """Plan identity beyond the pinned request digest. None when it is exact."""

    if any(row["fixture_id"] != pins.FIXTURE_ID for row in rows):
        return "foreign fixture_id"
    counts = [
        row for row in rows
        if (row["component"], row["command"]) == (pins.COMPONENT, pins.COMMAND)
    ]
    if len(counts) > 1:
        return "duplicate logical P01.count"
    if len(counts) != 1 or counts[0]["stage_id"] != pins.STAGE_ID:
        return "unauthorized command or pin"
    return None


def admit_real_request(request_bytes, opened):
    """``(payload, fixtures, scope)`` or the refusal, unchanged. ED-37C-1."""

    result = admit_request(request_bytes, opened.base)
    if type(result) in _REFUSED:
        return result
    decoded, fixtures = result
    if fixtures:
        return reject_input("real source-free request is not a fixture")
    scope = pins.PLAN_SCOPES.get(sha256(request_bytes))
    if scope is None:
        return reject_input("bound request identity not approved")
    payload = payload_of(decoded)
    problem = plan_problem(_rows(payload, "plan"))
    if problem is not None:
        return reject_input(problem)
    return payload, fixtures, scope


def bind_real_stage_plan(admitted, opened, decision):
    """Accepted plan binding with the one availability decision. ED-37B-2."""

    payload, fixtures, _scope = admitted
    if not pins.is_approved(opened.case):
        return refuse_configuration("wrong container")
    if sha256(opened.request_bytes) != opened.case.request_sha256:
        return refuse_configuration("count request pin mismatch")
    if fixtures:
        return reject_input("fixture cannot replace real request")
    return bind_stage_plan(opened.base, payload, fixtures, decision)


def route_real_count(opened, stage):
    """``(sorted bytes, writer)``, None for a routing defect, or TrustRefusal."""

    refused = case_refusal(opened.case)
    if refused is not None:
        return refused
    case = opened.case
    request_bytes = opened.request_bytes
    if sha256(request_bytes) != case.request_sha256:
        return refuse_trust("count request pin mismatch", {})
    decoded = decode_document(request_bytes, opened.request_registry)
    if type(decoded) is not Document:
        return None
    payload = payload_of(decoded)
    if payload.get("n") != case.n or payload.get("sources"):
        return None
    container = container_arguments(opened.view)
    tagged_bytes = tag(request_bytes, bundle=pins.REQUEST_BUNDLE, **container)
    if type(tagged_bytes) is not bytes:
        return None
    # ED-37-5. The approved container writer in-count, not a coordinator fixture.
    writer = WriterContext(
        "fixture", case.rules_sha256, command=pins.COMMAND,
        fixture_document_sha256=case.request_sha256,
        to_stage=stage["stage_id"], fixture_id=stage["fixture_id"],
    )
    outcome = sort(tagged_bytes, writer, **container)
    if (
        type(outcome).__name__ != "SortOutcome"
        or outcome.accepted is not True
        or outcome.document_bytes != request_bytes
    ):
        return None
    return outcome.document_bytes, writer


def _expected(binding, bundle, run_id):
    """Expected STORE identity, from a verified run binding only.

    ``contributors`` is omitted on purpose.

    Its presence, even with None, makes the inspector read a sibling file.
    Absence is proved by the exact-entry rule.
    """

    case = binding.case
    is_input = bundle == pins.REQUEST_BUNDLE
    expected = {
        "bundle": bundle,
        "ruleset_id": case.ruleset_id,
        "ruleset_sha256": case.rules_sha256,
        "size": case.request_size if is_input else case.result_size,
        "sha256": case.request_sha256 if is_input else case.result_sha256,
        "writer_kind": "fixture" if is_input else "invocation",
        "component": pins.COMPONENT,
        "command": pins.COMMAND,
        "fixture_sha256": case.request_sha256 if is_input else None,
        "run_id": run_id,
    }
    if is_input:
        expected["stage"] = pins.STAGE_ID
    else:
        expected["instance_id"] = run_id
    return expected


def _failed(run_id, execution, reason):
    return {
        "schedule": "failed", "run_id": run_id, "execution": execution,
        "publication": "refused", "reason": reason,
    }


def observed_launch(status):
    """What a returned status proves about a launch. ED-37B-6."""

    if status in ("artifact-refused", "stale-output"):
        return "no"
    if status == "start-failed":
        return "not-proven"
    return "yes"


def sealed_problem(record, opened, run_id):
    """First sealed field that differs from the trusted call, or None."""

    if not pins.is_approved(opened.case):
        return "input_sha256"
    call = opened.call
    exact = {
        name: getattr(call, name) for name in (
            "component", "command", "artifact_version", "interface_version",
            "schema", "schema_version", "artifact_path", "manifest_path",
            "executable_path", "manifest_sha256",
        )
    }
    exact.update({
        "run_id": run_id,
        "call_manifest_sha256": opened.digest,
        "input_sha256": opened.case.request_sha256,
        "timeout_ms": opened.config["timeout_ms"],
        "work_directory": call.approved_root + "/" + run_id,
    })
    for name, value in exact.items():
        if getattr(record, name, None) != value:
            return name
    return None


def output_problem(offered, output_sha256, opened):
    """First output defect in the approved order, or None. N05 through N10.

    ``opened`` holds the result registry and the case. ED-48A-5.
    """

    if type(offered) is not bytes:
        return "output unreadable"
    if sha256(offered) != output_sha256:
        return "output digest mismatch"
    decoded = decode_document(offered, opened.result_registry)
    if type(decoded) is not Document:
        return "output decode failure"
    case = opened.case
    if not _provenance_exact(case, decoded):
        return "output provenance mismatch"
    counts = tuple(payload_of(decoded).get("counts") or ())
    if len(counts) != 1 or any(
        type(counts[0].get(name)) is not int or counts[0].get(name) != value
        for name, value in (
            ("n", case.n), ("partitions", case.partitions),
            ("equal_partitions", case.equal_partitions),
        )
    ):
        return "count row mismatch"
    if len(offered) != case.result_size or sha256(offered) != case.result_sha256:
        return "output witness mismatch"
    return None


def _provenance_exact(case, decoded):
    if not pins.is_approved(case):
        return False
    provenance = decoded.provenance
    if provenance is None:
        return False
    inputs = tuple(provenance.inputs)
    return (
        provenance.component == pins.COMPONENT
        and provenance.artifact_version == pins.ARTIFACT_VERSION
        and provenance.interface_version == pins.COMPONENT_INTERFACE_VERSION
        and [(item.name, item.sha256) for item in inputs]
        == [(pins.INPUT_NAME, case.request_sha256)]
    )


def invoke_real_count(opened, state, loaded, attempt):
    """Verify, prepare, execute once, compare, and STORE the output. ED-15."""

    runner = opened.runner
    findings = runner.verify_artifact(opened.call)
    attempt["artifact_findings"] = finding_rows(findings)
    if len(findings) != 0:
        return refuse_trust("changed trusted artifact", {
            "findings": attempt["artifact_findings"],
        })
    refused = binding_refusal(state.binding, opened)
    if refused is not None:
        return refused
    try:
        prepared = runner.prepare(
            opened.call, loaded, opened.config["timeout_ms"], opened.digest,
        )
    except Exception as error:
        attempt["prepare"] = "raised"
        return refuse_trust("prepare fault", exception_evidence(error))
    run_id = prepared.run_id
    attempt["allocated_run_id"] = run_id
    attempt["prepare_findings"] = finding_rows(prepared.findings)
    invocation = prepared.invocation
    if invocation is None:
        attempt["prepare"] = "refused"
        return {"schedule": "not-run", "reason": "prepare-refused"}
    attempt["prepare"] = "sealed"
    refused = binding_refusal(state.binding, opened)
    if refused is not None:
        return refused
    problem = sealed_problem(invocation, opened, run_id)
    if problem is not None:
        return refuse_trust("sealed identity mismatch", {"field": problem})
    attempt["run_id"] = run_id
    refused = binding_refusal(state.binding, opened)
    if refused is not None:
        return refused
    # Set immediately before the call. If execute raises, nothing proves that a
    # process did or did not start. ED-37C-3.
    attempt["execute_attempted"] = True
    attempt["launch_observed"] = "not-proven"
    try:
        result = runner.execute(run_id)
    except Exception as error:
        return refuse_trust("execute fault", exception_evidence(error))
    attempt["execution"] = result.status
    attempt["launch_observed"] = observed_launch(result.status)
    attempt["exit_code"] = getattr(result, "exit_code", None)
    attempt["output_sha256"] = getattr(result, "output_sha256", None)
    attempt["runner_findings"] = finding_rows(runner.findings(run_id))
    error_document = runner.evidence(run_id)
    if error_document is not None:
        attempt["error_document_sha256"] = sha256(error_document)
    refused = binding_refusal(state.binding, opened)
    if refused is not None:
        return refused
    problem = sealed_problem(result, opened, run_id)
    if problem is not None:
        return refuse_trust("sealed identity mismatch", {"field": problem})
    if result.status != "ok":
        return _failed(run_id, result.status, "publication not attempted")
    kind, offered = read_ordinary(invocation.work_directory + "/output.json", READ_LIMIT)
    if kind != ORDINARY or offered is None or len(offered) > READ_LIMIT:
        offered = None
    problem = output_problem(offered, result.output_sha256, opened)
    if problem is not None:
        return _failed(run_id, "ok", problem)
    refused = binding_refusal(state.binding, opened)
    if refused is not None:
        return refused
    # A private copy, so that a later change of opened.view cannot reach STORE or
    # its inspection. D49-01.
    view = approved_view(state.binding.case, opened.view)
    # STORE publishes the original bytes through the accepted runner.
    stored = store_transaction(
        state.binding.case,
        lambda: store(
            "output", runner=runner, result=result, offered_bytes=offered,
            expected_invocation=invocation, section_root=state.section_root,
            **container_arguments(view),
        ),
        state, view, pins.RESULT_BUNDLE,
        _expected(state.binding, pins.RESULT_BUNDLE, run_id), offered, run_id, attempt, "output",
    )
    if type(stored) is TrustRefusal:
        return stored
    if type(stored) is not bytes:
        return _failed(run_id, "ok", stored.status)
    return {
        "schedule": "completed", "run_id": run_id, "execution": "ok",
        "publication": "accepted",
    }


def run_count_stage(opened, state, stage, attempt):
    """Route, input STORE, invoke, output STORE. A stage result or TrustRefusal."""

    refused = binding_refusal(state.binding, opened)
    if refused is not None:
        return refused
    routed = route_real_count(opened, stage)
    if type(routed) is TrustRefusal:
        return routed
    if routed is None:
        return {"schedule": "routing-error", "reason": "routing defect"}
    sorted_bytes, writer = routed
    refused = binding_refusal(state.binding, opened)
    if refused is not None:
        return refused
    # What was just checked is what STORE gets, as a private copy. D49-01.
    view = approved_view(state.binding.case, opened.view)
    request_bytes = opened.request_bytes
    stored = store_transaction(
        state.binding.case,
        lambda: store(
            "input", fixture_or_edge_bytes=request_bytes, source_context=writer,
            offered_bytes=sorted_bytes, section_root=state.section_root,
            **container_arguments(view),
        ),
        state, view, pins.REQUEST_BUNDLE,
        _expected(state.binding, pins.REQUEST_BUNDLE, None), request_bytes, None, attempt,
        "input",
    )
    if type(stored) is TrustRefusal:
        return stored
    if type(stored) is not bytes:
        return {"schedule": "routing-error", "reason": stored.status}
    return invoke_real_count(opened, state, stored, attempt)


def _final_check(opened, state):
    """Read-only final integrity. ``(record, first failure or None)``. ED-37B-7."""

    problem = installed_problem(opened.runner, opened.call)
    broken = None
    final = {"installed_identity": "intact" if problem is None else problem}
    if problem is not None:
        broken = refuse_trust("changed trusted artifact", {"installed_identity": problem})
    if state.pair is None:
        # No pair exists, so none is taken from the anchor, the ledger, or the
        # configuration, and the ledger is not loaded. ED-37C-2.
        refused = admit_anchor_evidence(state.anchor_path, state.section_root)
        final["held_state"] = "not-established"
        final["anchor_evidence"] = "admitted" if refused is None else refused.reason
        return final, broken
    held = held_state(state.section_root, state.anchor_path, state.pair)
    final["held_state"] = "intact"
    if type(held) is TrustRefusal:
        final["held_state"] = held.reason
        broken = broken or held
    return final, broken


def _replaced(broken, outcome, bound_run):
    """A trust failure found at the end takes the place of the stage result."""

    bound_run["replaced_result"] = {
        "schedule": outcome["schedule"], "reason": outcome.get("reason"),
    }
    return TrustRefusal(broken.reason, {**broken.evidence, "bound_run": bound_run})


def finish_bound_run(opened, state, outcome, stages, attempt, request_bytes, scope):
    """Every path after plan binding ends here. ED-37B-7, ED-37C-2."""

    final, broken = _final_check(opened, state)
    bound_run = {
        "attempt": attempt, "pair": state.pair, "final": final, "replaced_result": None,
    }
    if type(outcome) is TrustRefusal:
        # First reason and every original evidence key are kept.
        return TrustRefusal(outcome.reason, {**outcome.evidence, "bound_run": bound_run})
    if state.pair is None:
        return TrustRefusal("trusted pair not established", {"bound_run": bound_run})
    # An installed or held-state failure stays ahead of a case fault. BC-48A-1.
    broken = broken or binding_refusal(state.binding, opened)
    if broken is not None:
        return _replaced(broken, outcome, bound_run)
    encoded = encode_report(opened.base, stages, [], [], [], [], False)
    # Again after encoding. No report leaves a run that lost its case. R49-3.
    broken = binding_refusal(state.binding, opened)
    if broken is not None:
        return _replaced(broken, outcome, bound_run)
    if type(encoded) is not tuple:
        return ConfigurationRefusal("report admission failed")
    report_bytes, report, status, counts = encoded
    return MachineRun(report_bytes, report, {
        "interface_version": "1",
        "mode": "real",
        "plan_scope": scope,
        "request_sha256": sha256(request_bytes),
        "availability": "bound",
        "manifest_sha256": pins.MANIFEST_SHA256,
        "call_digest": opened.digest,
        "count_request_sha256": state.binding.request_sha256,
        "timeout_ms": opened.config["timeout_ms"],
        "seq": state.pair[0],
        "head": state.pair[1],
        "status": status,
        "counts": counts,
        "attempts": [attempt],
        "launches": 1 if attempt["launch_observed"] == "yes" else 0,
    })


def run_bound(request_bytes, config, decision):
    """The bound path of run_machine. ``decision`` is already ``bound``.

    One coordinator at a time may use a work root, section root, and anchor.
    Concurrent use is not verified. ED-38A-4.
    """

    opened = open_real_configuration(config)
    if type(opened) is ConfigurationRefusal:
        return opened
    binding = bind_run(opened)
    admitted = admit_real_request(request_bytes, opened)
    if type(admitted) in _REFUSED:
        return admitted
    problem = binding_problem(binding, opened)
    if problem is not None:
        # Before admission. R49-1.
        return refuse_configuration(
            problem[0] if problem[0] == "count request pin mismatch" else "wrong container"
        )
    bound = bind_real_stage_plan(admitted, opened, decision)
    if type(bound) in _REFUSED:
        return bound
    plan, _requirements, order, _stages = bound
    row = next(item for item in plan if item["stage_id"] == pins.STAGE_ID)
    attempt = new_attempt(row)
    state = RunState(config["section_root"], config["anchor_path"], binding)
    scope = admitted[2]
    supplied = None
    if "trusted_seq" in config:
        supplied = (config["trusted_seq"], config["trusted_head"])
    held = admit_real_ledger(binding.case, state.section_root, state.anchor_path, supplied)
    if type(held) is TrustRefusal:
        return finish_bound_run(opened, state, held, [], attempt, request_bytes, scope)
    state.pair = held
    stages = []
    outcome = None
    for stage in order:
        identity = {"fixture_id": stage["fixture_id"], "stage_id": stage["stage_id"]}
        gate, reason = real_availability(stage, decision)
        if gate == "not-run":
            stages.append({**identity, "schedule": "not-run", "reason": reason})
            continue
        outcome = run_count_stage(opened, state, stage, attempt)
        if type(outcome) is TrustRefusal:
            break
        stages.append({**identity, **outcome})
    return finish_bound_run(opened, state, outcome, stages, attempt, request_bytes, scope)
