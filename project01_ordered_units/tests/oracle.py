"""Independent constructions for PROJECT-01.

This module does not import the component. The composition recurrence
does not read cut subsets. The divisor list does not filter compositions.
Both constructions are the ones fixed in design/EXPECTED_RESULTS.md
section 1. The empty sequence is only the composition of 0.
"""

import itertools


def compositions(n: int) -> tuple[tuple[int, ...], ...]:
    """Compositions of n in recurrence order.

    The compositions of 0 are the single empty sequence. For n ≥ 1,
    they are (c) followed by a composition of n - c, for each first
    part c from 1 through n.
    """

    if n == 0:
        return ((),)
    found: list[tuple[int, ...]] = []
    for first in range(1, n + 1):
        for rest in compositions(n - first):
            found.append((first,) + rest)
    return tuple(found)


def compositions_by_length(n: int) -> set[tuple[int, ...]]:
    """Ordered positive sequences of every length that sum to n.

    This is the length-and-sum enumeration. It is a different
    construction from the recurrence. Set equality is the requirement.
    """

    found: set[tuple[int, ...]] = set()
    for length in range(1, n + 1):
        for candidate in itertools.product(range(1, n - length + 2), repeat=length):
            if sum(candidate) == n:
                found.add(candidate)
    return found


def cut_subsets(n: int) -> tuple[tuple[int, ...], ...]:
    """Every subset of {1, ..., n-1}, each tuple strictly increasing."""

    positions = range(1, n)
    found: list[tuple[int, ...]] = []
    for size in range(n):
        found.extend(itertools.combinations(positions, size))
    return tuple(found)


def cuts_of_composition(parts: tuple[int, ...]) -> tuple[int, ...]:
    """Proper partial sums. The last part is not a cut."""

    running = 0
    found: list[int] = []
    for part in parts[:-1]:
        running = running + part
        found.append(running)
    return tuple(found)


def composition_of_cuts(n: int, stored: tuple[int, ...]) -> tuple[int, ...]:
    """Successive differences of 0, the cuts, and n."""

    bounds = (0,) + tuple(stored) + (n,)
    return tuple(bounds[index] - bounds[index - 1] for index in range(1, len(bounds)))


def divisors(n: int) -> tuple[int, ...]:
    """Positive divisors by exact division, ascending."""

    return tuple(d for d in range(1, n + 1) if n % d == 0)


def k_d(n: int, d: int) -> tuple[int, ...]:
    """{d, 2d, ...} ∩ {1, ..., n-1}. The formula in Bijection 3.1."""

    return tuple(range(d, n, d))


def composition_lines() -> tuple[str, ...]:
    """Lines N|p1,p2,... for N = 1 through 8, recurrence order."""

    lines: list[str] = []
    for n in range(1, 9):
        for parts in compositions(n):
            lines.append(f"{n}|" + ",".join(str(part) for part in parts))
    return tuple(lines)


def equal_lines() -> tuple[str, ...]:
    """Lines N|d|cuts|parts. An empty cut set is written as '-'."""

    lines: list[str] = []
    for n in range(1, 9):
        for d in divisors(n):
            cut_text = ",".join(str(cut) for cut in k_d(n, d)) or "-"
            parts = (d,) * (n // d)
            part_text = ",".join(str(part) for part in parts)
            lines.append(f"{n}|{d}|{cut_text}|{part_text}")
    return tuple(lines)


def listing_text(lines: tuple[str, ...]) -> str:
    """UTF-8 listing text: lines separated by newline, ending with newline."""

    return "\n".join(lines) + "\n"
