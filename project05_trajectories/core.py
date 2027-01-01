"""PROJECT-05 core: polygon and staircase trajectories (Stage D).

Governing text: README 06 §4, §5; 02 Def 16, Props 13-14; 02a K6, K6a; 03
Prop 5.4; 03a L1; §F.3 PROJECT-05; §G.5.5. Step names S1..S6 are those of
design/PSEUDOCODE.md. The polygon and the staircase are both kept (A5); the
study leaves open which one better formalizes the words "low to high".
"""

from dataclasses import dataclass
from fractions import Fraction

from project01_ordered_units import all_segmented_chains, block_lengths, chain_from_composition

CLASSES = ("affine", "convex", "concave", "mixed")
REPRESENTATIONS = ("polygon", "staircase")
CENSUS_LIMIT = 16
SAMPLE_LIMIT = 2000


def composition(parts):
    """A checked composition (c_1, ..., c_J) through PROJECT-01. S1."""

    return block_lengths(chain_from_composition(list(parts)))


def knots(parts):
    """(j, C_j, j/J) for j = 0..J. 02 Definition 16. S2."""

    found, column = [(0, 0, Fraction(0))], 0
    for j, part in enumerate(parts, 1):
        column += part
        found.append((j, column, Fraction(j, len(parts))))
    return tuple(found)


def polygon(parts):
    """P05.OP.POLYGON — linear between knots, at every column line 0..N. S3."""

    heights = [Fraction(0)]
    for j, part in enumerate(parts):
        heights += [Fraction(j, len(parts)) + Fraction(step, part * len(parts)) for step in range(1, part + 1)]
    return tuple(heights)


def staircase(parts):
    """P05.OP.STAIRCASE — the level held until the transition ends. 02a K6a. S3."""

    heights = [Fraction(0)]
    for j, part in enumerate(parts):
        heights += [Fraction(j, len(parts))] * (part - 1) + [Fraction(j + 1, len(parts))]
    return tuple(heights)


def second_differences(heights):
    """y_(k+1) - 2 y_k + y_(k-1) for k = 1..N-1. S4."""

    return tuple(c - 2 * b + a for a, b, c in zip(heights, heights[1:], heights[2:]))


def classify(heights):
    """P05.OP.CLASSIFY — one exclusive class of a sampled sequence. E-7. S4."""

    turns = second_differences(heights)
    if all(turn == 0 for turn in turns):
        return "affine"
    if all(turn >= 0 for turn in turns):
        return "convex"
    if all(turn <= 0 for turn in turns):
        return "concave"
    return "mixed"


@dataclass(frozen=True)
class Trajectory:
    parts: tuple
    knots: tuple
    samples: dict
    turns: dict
    shapes: dict


def trajectory(parts):
    """Both representations of one terminal composition. S1-S4."""

    parts = composition(parts)
    if sum(parts) > SAMPLE_LIMIT:
        raise ValueError("more than %d columns; unsupported size" % SAMPLE_LIMIT)
    samples = {"polygon": polygon(parts), "staircase": staircase(parts)}
    return Trajectory(
        parts, knots(parts), samples,
        {name: second_differences(heights) for name, heights in samples.items()},
        {name: classify(heights) for name, heights in samples.items()},
    )


def refine(parts, factor):
    """P05.OP.REFINE — Row 1 subdivided by ``factor``: every c_j times it. F1. S5."""

    if type(factor) is not int or factor < 1:
        raise ValueError("a refinement factor is a positive integer")
    return tuple(part * factor for part in composition(parts))


def census(n):
    """P05.OP.CENSUS — the polygon class of every composition of n. S6."""

    if type(n) is not int or n < 1:
        raise ValueError("n is a positive integer")
    if n > CENSUS_LIMIT:
        raise ValueError("a census enumerates 2^(n-1) compositions; n above %d is an unsupported size" % CENSUS_LIMIT)
    counts = dict.fromkeys(CLASSES, 0)
    for chain in all_segmented_chains(n):
        counts[classify(polygon(block_lengths(chain)))] += 1
    return counts
