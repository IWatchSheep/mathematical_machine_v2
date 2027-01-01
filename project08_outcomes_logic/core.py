"""PROJECT-08 core: outcomes and catalogue logic.

Governing text: README 06 §7; 04 Def 6.0; 04a M4-M6; 05 §11; 05a P5; §F.3
PROJECT-08; §G.5.8. Step names S1..S4 are those of design/PSEUDOCODE.md.
Valence is supplied and never inferred. An implication that is valid here is
consistent with this catalogue only; it is not a general truth.
"""

from dataclasses import dataclass

NOT_MAIN = "the path reaches the goal earlier and goes on, so it is not a main journey"


@dataclass(frozen=True)
class Outcome:
    evaluation: str
    outcome: str | None = None
    training_match: bool | None = None
    reason: str | None = None


EPISODE_STATUSES = {
    "main-journey": ("produced", "terminal-not-valid", "no-terminal-supplied"),
    "not-first-arrival": ("journey-not-main",), "not-arrived": ("not-arrived",),
}


def check_journey(status, first_arrival_index, last_index, episode_status):
    """S0 — the two statuses and the two indices of one Journey row. 04a M1; §G.5.7 B."""

    if episode_status not in EPISODE_STATUSES[status]:
        raise ValueError("the two statuses of the journey contradict each other")
    right = {
        "main-journey": first_arrival_index == last_index, "not-arrived": first_arrival_index is None,
        "not-first-arrival": first_arrival_index is not None and first_arrival_index < last_index,
    }[status]
    if not right:
        raise ValueError("the arrival indices contradict the status " + status)
    if episode_status == "produced" and last_index < 2:
        raise ValueError("an episode has at least one step in each phase")


def polygon_class(parts):
    """S0 — the class of the polygon of a composition. 02a K6: its slopes are 1/(J c_j).

    Equal parts: affine. Parts that never grow: slopes that never fall, convex.
    Parts that never shrink: concave. Anything else: mixed.
    """

    if len(set(parts)) == 1:
        return "affine"
    steps = list(zip(parts, parts[1:]))
    return "convex" if all(a >= b for a, b in steps) else "concave" if all(a <= b for a, b in steps) else "mixed"


def outcome(journey_status, composition, valence, reference):
    """P08.OP.OUTCOME — three outcomes, and one case with no evaluation. S1, S2.

    ``composition`` is the terminal one, or None when there is no episode.
    """

    if journey_status not in ("main-journey", "not-first-arrival", "not-arrived"):
        raise ValueError("unknown journey status")
    if journey_status != "main-journey" and valence is not None:
        raise ValueError("a valence is defined only for a completed journey")
    if reference is not None and composition is None:
        raise ValueError("a training match needs the terminal curve of a completed episode")
    if journey_status == "not-first-arrival":
        return Outcome("not-evaluated", reason=NOT_MAIN)
    if journey_status == "not-arrived":
        return Outcome("evaluated", "incomplete")
    if valence not in ("success", "disappointment"):
        raise ValueError("a completed journey needs a supplied valence; it is never inferred")
    match = None if reference is None else all(part == reference for part in composition)
    return Outcome("evaluated", valence, match)


@dataclass(frozen=True)
class Implication:
    valid: bool
    vacuous: bool
    counterexample: str | None


def check_complements(items, complements):
    """Every item has exactly one of each complementary pair. 05a P5. S3."""

    for name, attributes in items.items():
        for left, right in complements:
            if (left in attributes) == (right in attributes):
                raise ValueError("item %s does not have exactly one of %s and %s" % (name, left, right))


def shared(items):
    """I(C): what every item has. 05 Definition 11.1. S4."""

    return tuple(sorted(set.intersection(*(set(attributes) for attributes in items.values()))))


def implication(items, premise, conclusion):
    """P08.OP.CATALOGUE — X => Y in this catalogue, with the first counterexample. S4."""

    having = [name for name in sorted(items) if set(premise) <= set(items[name])]
    failing = [name for name in having if not set(conclusion) <= set(items[name])]
    return Implication(not failing, not having, failing[0] if failing else None)
