"""The stages of a fixture, and the edges between planned stages. README §G.5.10 A.

A plan is a pure function of the fixture documents and the edge rules, so the
machine recomputes it and refuses a request whose requirements are others.
"""

from project10_full_machine.registry import COUNTABLE

PAIR_STAGES = (("P09", "project"), ("P09", "losses"))


class PlanFault(ValueError):
    """The fixture or the machine request is malformed. Exit 2."""


def stages_of(fields):
    """The (component, command) pairs one fixture supplies enough data for."""

    setting = fields["setting"][0]
    found = [("P02", "fit-rows"), ("P02", "skeleton")]
    phases = sorted(row["phase"] for row in fields["rows"])
    joined = phases == ["A", "B"]
    if joined:
        found += [("P03", "merge"), ("P06", "arithmetic")]
    piece = joined and bool(fields.get("piece"))
    if piece:
        found.append(("P04", "row1"))
        if setting.get("composition"):
            found.append(("P05", "trajectory"))
        if fields.get("path"):
            found.append(("P07", "journey"))
            if fields.get("valuation"):
                found.append(("P08", "outcome"))
            if setting.get("composition"):
                found.append(("P09", "project"))
    if fields.get("items"):
        found.append(("P08", "catalogue"))
    n = setting.get("correspond_n")
    if n is not None:
        if n not in COUNTABLE:
            raise PlanFault("PROJECT-01 accepts only n = 1, 4, 6, 12; correspond_n is %d" % n)
        if not piece:
            raise PlanFault("correspond_n needs a piece with a terminal count")
        found += [("P01", "count"), ("P05", "census"), ("P09", "correspond")]
    return found


def stage_rows(fixture_id, stages):
    return [
        {"fixture_id": fixture_id, "stage_id": "%s.%s" % stage, "component": stage[0], "command": stage[1]}
        for stage in stages
    ]


def requirements(plan, pairs, registry):
    """Every carrying edge between planned stages. A missing required producer is a fault."""

    planned = {(row["fixture_id"], row["stage_id"]) for row in plan}
    sides = {row["pair_id"]: (row["fixture_a"], row["fixture_b"]) for row in pairs}
    found = []
    for row in plan:
        request, _result = registry.bundles(row["component"], row["command"])
        for edge in registry.edges:
            if edge.edge_id == "fixture" or (edge.consumer, edge.to_bundle) != (row["component"], request):
                continue
            producer = "%s.%s" % (edge.producer, registry.command_of(edge.producer, edge.from_bundle, "result"))
            for source in sides.get(row["fixture_id"], (row["fixture_id"],)):
                if (source, producer) in planned:
                    found.append({
                        "fixture_id": row["fixture_id"], "stage_id": row["stage_id"], "requires_fixture": source,
                        "requires_stage": producer, "edge_id": edge.edge_id, "mode": "optional" if edge.optional else "required",
                    })
                elif not edge.optional:
                    raise PlanFault("%s of %s needs %s of %s, which is not planned" % (row["stage_id"], row["fixture_id"], producer, source))
    return found


def order(plan, needed):
    """Topological order; ties by fixture, component, command. OP.SCHEDULE."""

    waiting = {(row["fixture_id"], row["stage_id"]): set() for row in plan}
    for row in needed:
        waiting[row["fixture_id"], row["stage_id"]].add((row["requires_fixture"], row["requires_stage"]))
    found = []
    while waiting:
        ready = sorted(key for key, needs in waiting.items() if not needs & set(waiting))
        if not ready:
            raise PlanFault("the plan has a cycle")
        found += ready
        for key in ready:
            del waiting[key]
    return found
