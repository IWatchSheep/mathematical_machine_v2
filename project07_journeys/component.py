"""PROJECT-07 command ``journey``: request tables -> core -> result tables. §G.5.7."""

from machine_component import Component, InputError, Link, Result, located, one_document
from machine_component.cli import load
from project07_journeys import INTERFACE_VERSION
from project07_journeys.core import StoryGraph, check_curve, check_spans, check_terminal, episode, journey, phases
from project07_journeys.verify import CHECKS

ARTIFACT_VERSION = "1.0.0"
RULES_SHA256 = "c9fd18d0cdb0a5f80aa2e3ee576c8d9fc1e98a3c307852fbe90870dcffd43f2d"
ARCHITECTURE_SHA256 = "642c2f43954dec4c1bbe7746d3d3881d2875b80242eff146ebc489f145986585"


PRODUCERS = {
    "GroupSpan": ("GroupSpan", "group_span"), "TerminalSpan": ("TerminalSpan", "terminal_span"),
    "Curve": ("Curve", "terminal_curve"), "Knot": ("Knot", "terminal_curve"),
}


def _supplied(request):
    """S0: the relations inside the routed rows, before anything is computed from them.

    Returns (spans by key, terminal row or None, knot columns or None).
    """

    rows, terminal = request.rows("group_spans"), (request.rows("terminal") or [None])[0]
    curve, knots = (request.rows("curve") or [None])[0], request.rows("knots")
    with located("/payload/group_spans"):
        scale = check_spans(rows)
    if terminal is not None:
        with located("/payload/terminal"):
            check_terminal(terminal, scale)
    given = [("GroupSpan", (row["row_id"], row["group_index"])) for row in rows]
    one_document(request, given + ([("TerminalSpan", (terminal["status"],))] if terminal else []), PRODUCERS)
    spans = {(row["row_id"], row["group_index"]): (row["phase"], row["start_abs"], row["end_abs"]) for row in rows}
    if curve is None:
        if knots:
            raise InputError("knots without their curve", "/payload/knots")
        return spans, terminal, None
    with located("/payload/curve/" + curve["curve_id"]):
        columns = check_curve(curve, knots, terminal)
    one_document(request, [("Curve", (curve["curve_id"],))] + [("Knot", (row["curve_id"], row["j"])) for row in knots], PRODUCERS)
    return spans, terminal, columns


def journeys(request):
    steps = request.rows("path")
    if [row["step_index"] for row in steps] != list(range(len(steps))):
        raise InputError("the step indices are not 0, 1, 2, ...", "/payload/path")
    path = [row["state"] for row in steps]
    with located("/payload/path"):
        graph = StoryGraph(
            frozenset(row["state"] for row in request.rows("states")),
            frozenset((row["from_state"], row["to_state"]) for row in request.rows("edges")),
        )
        status = journey(graph, path, {row["state"] for row in request.rows("goals")})
    spans, terminal, columns = _supplied(request)
    groups = {row["step"]: (row["row_id"], row["group_index"]) for row in request.rows("step_groups")}
    with located("/payload/step_groups"):
        found = phases(status, groups, spans)
    if status.status == "not-arrived":
        state = "not-arrived"
    elif status.status == "not-first-arrival":
        state = "journey-not-main"
    elif terminal is None:
        state = "no-terminal-supplied"
    else:
        state = "produced" if terminal["status"] == "valid" else "terminal-not-valid"
    fields = {
        "journey": [{
            "journey_id": "journey", "status": status.status, "first_arrival_index": status.first_arrival,
            "last_index": status.last, "episode_status": state,
        }],
        "phases": [{"step": p.step, "phase": p.phase, "start_abs": p.start_abs, "end_abs": p.end_abs} for p in found],
        "states": request.rows("states"), "edges": request.rows("edges"), "goals": request.rows("goals"),
    }
    links = [Link("Phase", (p.step,), "GroupSpan", groups[p.step], "group_span") for p in found]
    links += [Link("Phase", (p.step,), "StepGroup", (p.step,), "step_group") for p in found]
    links += [Link("Journey", ("journey",), "PathStep", (k,), "path") for k in range(len(path))]
    links += [Link("State", (row["state"],), "State", (row["state"],), default="graph") for row in fields["states"]]
    links += [Link("Edge", (row["from_state"], row["to_state"]), "Edge", (row["from_state"], row["to_state"]), default="graph") for row in fields["edges"]]
    links += [Link("Goal", (row["state"],), "Goal", (row["state"],), default="graph") for row in fields["goals"]]
    if status.status == "not-first-arrival":
        fields["prefix"] = [{"step_index": k, "state": path[k]} for k in range(status.first_arrival + 1)]
    if state == "produced":
        if columns is None:
            raise InputError("a valid terminal needs its curve and knots to form an episode", "/payload/curve")
        with located("/payload/terminal"):
            made = episode(found, terminal["finish_abs"], terminal["n1"], columns)
        fields["terminal_steps"] = [{"level": level, "knot_term": term, "knot_abs": index} for level, term, index in made.terminal_steps]
        fields["episode"] = [{
            "episode_id": "episode", "journey_id": "journey", "n2": made.n2, "n3": made.n3, "n1": made.n1,
            "skeleton_chain_id": "skeleton",
        }]
        fields["chains"] = [{"chain_id": "skeleton", "n": made.skeleton.N, "cuts": made.skeleton.cuts}]
        curve = (request.rows("curve")[0]["curve_id"],)
        links += [
            Link("Episode", ("episode",), "TerminalSpan", (terminal["status"],), "terminal_span"),
            Link("Episode", ("episode",), "Curve", curve, "terminal_curve"),
        ]
    return Result(fields, links)


RULES, ARCHITECTURE = load(__file__, "p07")
COMPONENT = Component(
    "P07", INTERFACE_VERSION, ARTIFACT_VERSION, RULES, ARCHITECTURE, RULES_SHA256,
    ARCHITECTURE_SHA256, {"journey": journeys}, CHECKS,
)
