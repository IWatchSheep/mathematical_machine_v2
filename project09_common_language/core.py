"""PROJECT-09 core: one chain, several readings, and what a reading forgets.

Governing text: README 06 §8, §9; 05 Bijections 2.1-7.1, Prop 13.1; 05a
P6-P8; §F.3 PROJECT-09; §G.5.9. Step names S0..S7 are those of
design/PSEUDOCODE.md. A shared chain makes two fixtures equal as chains only.
Nothing here says that a story is a piece of music or that either is a number.
"""

from dataclasses import dataclass
from fractions import Fraction

from project01_ordered_units import Chain, block_lengths, chain_from_composition

READINGS = ("row1-columns", "arithmetic", "story-steps", "boundary-union")
SKELETON_PROPERTIES = ("n", "block-order", "block-lengths", "equality", "cuts")
PROPERTIES = SKELETON_PROPERTIES + (
    "w1", "durations", "sound-attributes", "heights", "offsets", "fit-mode",
    "states", "graph", "goal", "valence",
)
ENUMERATION_LIMIT = 16


@dataclass(frozen=True)
class Reading:
    """One completed episode as supplied upstream. P09 recomputes none of it."""

    fixture_id: str
    composition: tuple
    parts: tuple
    skeleton: Chain
    phases: tuple
    union: object = None

    def __post_init__(self):
        if sum(self.parts) != self.skeleton.N or block_lengths(self.skeleton) != self.parts:
            raise ValueError("the episode and its skeleton chain disagree: different n or different blocks")
        if not self.phases or set(self.phases) != {"A", "B"}:
            raise ValueError("a completed episode has steps in both phases")


def project(reading):
    """P09.OP.PROJECT — name -> (chain, unit). S1-S4."""

    n2, n3, n1 = reading.parts
    steps = [reading.phases.count("A"), reading.phases.count("B")]
    found = {
        "row1-columns": (reading.skeleton, "cols1"),
        "arithmetic": (chain_from_composition([n2, n3, n1]), "unit(n)"),
        "story-steps": (chain_from_composition(steps), "step"),
    }
    if reading.union is not None:
        found["boundary-union"] = (reading.union[1], "cols1")
    return found


def skeleton_values(reading):
    """The five properties that the skeleton chain itself has. 06 §9."""

    parts, chain = reading.parts, reading.skeleton
    return dict(zip(SKELETON_PROPERTIES, (chain.N, parts, tuple(sorted(parts)), len(set(parts)) == 1, chain.cuts)))


def differences(a, b):
    """The supplied properties in which two readings differ. 05 Prop 13.1. S5.

    The boundary union is compared only when both fixtures supply one. A missing
    union says nothing about equality, so ``not_compared`` names it.
    """

    left, right = skeleton_values(a), skeleton_values(b)
    found = [name for name in SKELETON_PROPERTIES if left[name] != right[name]]
    found += [name for name, x, y in (("heights", a.composition, b.composition), ("story-steps", a.phases, b.phases)) if x != y]
    if a.union is not None and b.union is not None and a.union != b.union:
        found.append("boundary-union")
    return tuple(found)


def not_compared(a, b):
    """The properties of the losses table, and the union, that these rows cannot compare. S5."""

    found = tuple(name for name in PROPERTIES if name not in SKELETON_PROPERTIES and name != "heights")
    return found + (() if a.union is not None and b.union is not None else ("boundary-union",))


def polygon_class(parts):
    """S0 — the class that a composition has as a polygon; its slopes are 1/(J c_j). 02a K6."""

    if len(set(parts)) == 1:
        return "affine"
    steps = list(zip(parts, parts[1:]))
    return "convex" if all(a >= b for a, b in steps) else "concave" if all(a <= b for a, b in steps) else "mixed"


def enumerated_compositions(n):
    """The number of compositions of n, by listing them. P09's own count. S6."""

    if type(n) is not int or n < 1:
        raise ValueError("n is a positive integer")
    if n > ENUMERATION_LIMIT:
        raise ValueError("an enumeration of 2^(n-1) compositions; n above %d is an unsupported size" % ENUMERATION_LIMIT)

    def listed(rest):
        if rest == 0:
            yield ()
        for first in range(1, rest + 1):
            for tail in listed(rest - first):
                yield (first,) + tail

    return sum(1 for _composition in listed(n))


@dataclass(frozen=True)
class FullObject:
    """Everything one fixture has in the losses table of 06 §9."""

    reading: Reading
    width: Fraction
    offset: Fraction
    fit_mode: str
    durations: tuple
    attributes: tuple
    states: frozenset
    graph: frozenset
    goal: frozenset
    valence: str

    def values(self):
        return dict(skeleton_values(self.reading), **dict(zip(PROPERTIES[5:], (
            self.width, self.durations, self.attributes, self.reading.composition,
            self.offset, self.fit_mode, self.states, self.graph, self.goal, self.valence,
        ))))


def losses(a, b):
    """P09.OP.LOSSES — property -> (full values differ, forgotten). S7.

    The projection is the skeleton chain. A property is forgotten when the full
    objects differ in it although their projections are equal.
    """

    same = a.reading.skeleton == b.reading.skeleton
    left, right = a.values(), b.values()
    return {name: (left[name] != right[name], same and left[name] != right[name]) for name in PROPERTIES}
