"""Deterministic schedule order and requirement effects. ED-12. ED-14."""

from project10_integration.registry import project_number


SCHEDULES = ("completed", "blocked", "not-run", "routing-error", "failed")
DEFECTS = ("not-run", "routing-error", "failed")


def requirement_effect(mode, producer_schedule):
    if mode == "required":
        if producer_schedule == "blocked":
            return "blocked"
        if producer_schedule in DEFECTS:
            return "not-run"
        if producer_schedule == "completed":
            return "proceed"
    if mode == "optional":
        if producer_schedule == "completed":
            return "proceed-with-input"
        if producer_schedule == "blocked":
            return "proceed-without-input"
        if producer_schedule in DEFECTS:
            return "not-run"
    return "not-run"


def apply_producer_defects(requirements, recorded):
    """Defect wins over absence. Called only after the consumer is available."""

    effects = []
    for requirement in requirements:
        producer = recorded.get(requirement["requires_stage"])
        schedule = None if producer is None else producer["schedule"]
        effects.append((requirement, requirement_effect(requirement["mode"], schedule)))
    not_run = [
        item for item in effects if item[1] == "not-run"
    ]
    if not_run:
        not_run.sort(key=lambda item: _cause_key(item[0], recorded))
        producer = not_run[0][0]["requires_stage"]
        return "not-run", producer, (), (), ()
    completed = []
    required_blocked = []
    optional_blocked = []
    for requirement, effect in effects:
        if effect in {"proceed", "proceed-with-input"}:
            completed.append(requirement)
        elif effect == "blocked":
            required_blocked.append(requirement)
        elif effect == "proceed-without-input":
            optional_blocked.append(requirement)
    return "proceed", None, completed, required_blocked, optional_blocked


def _cause_key(requirement, recorded):
    producer = recorded.get(requirement["requires_stage"], {})
    stage = producer.get("stage", {})
    return (
        stage.get("fixture_id", ""),
        project_number(stage.get("component", "")),
        stage.get("command", ""),
        requirement["requires_stage"],
    )


def schedule_order(plan, requirements):
    """Topological order. Ties: fixture_id, project number, command, stage_id."""

    stages = {(row["fixture_id"], row["stage_id"]): row for row in plan}
    incoming = {key: set() for key in stages}
    for requirement in requirements:
        consumer = (requirement["fixture_id"], requirement["stage_id"])
        producer = (requirement["fixture_id"], requirement["requires_stage"])
        if consumer in incoming and producer in stages:
            incoming[consumer].add(producer)
    ready = [key for key, deps in incoming.items() if not deps]
    ordered = []
    while ready:
        ready.sort(key=lambda key: (
            key[0],
            project_number(stages[key]["component"]),
            stages[key]["command"],
            key[1],
        ))
        current = ready.pop(0)
        ordered.append(stages[current])
        for key, deps in incoming.items():
            if current in deps:
                deps.remove(current)
                if not deps and key not in {
                    (row["fixture_id"], row["stage_id"]) for row in ordered
                } and key not in ready:
                    ready.append(key)
    if len(ordered) != len(stages):
        return None
    return ordered


def first_blocked(required_blocked, recorded):
    if not required_blocked:
        return None
    ordered = sorted(required_blocked, key=lambda item: _cause_key(item, recorded))
    return ordered[0]["requires_stage"]
