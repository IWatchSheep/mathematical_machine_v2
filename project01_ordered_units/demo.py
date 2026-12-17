"""Standalone demonstration of the fixed PROJECT-01 examples.

This is not a command-line program. It has no options and it reads no
requested N. It prints the N = 4 table and the worked joins on [12]
from design/EXPECTED_RESULTS.md, and it stops if a printed row does
not match that table.

Run, from the repository root:

    python -m project01_ordered_units.demo
"""

from project01_ordered_units.core import (
    block_lengths,
    boolean_join,
    boolean_meet,
    chain_from_composition,
    classify,
    equal_partition,
    equal_partition_join,
    refines,
)


def _show(title: str, chain: object) -> None:
    kind = classify(chain)
    length = kind.block_length if kind.is_equal else "absent"
    print(
        f"{title}: cuts={chain.cuts} parts={kind.composition} "
        f"equal={kind.is_equal} block_length={length} count={kind.block_count}"
    )


def main() -> None:
    print("PROJECT-01 demonstration")
    print("N = 4, recurrence order from the expected-results table")
    rows = (
        ((1, 1, 1, 1), (1, 2, 3), True, 1),
        ((1, 1, 2), (1, 2), False, None),
        ((1, 2, 1), (1, 3), False, None),
        ((1, 3), (1,), False, None),
        ((2, 1, 1), (2, 3), False, None),
        ((2, 2), (2,), True, 2),
        ((3, 1), (3,), False, None),
        ((4,), (), True, 4),
    )
    for parts, expected_cuts, expected_equal, expected_length in rows:
        chain = chain_from_composition(parts)
        kind = classify(chain)
        if chain.cuts != expected_cuts or kind.is_equal is not expected_equal:
            raise SystemExit(f"N=4 row does not match the expected table: {parts}")
        if kind.block_length != expected_length or block_lengths(chain) != parts:
            raise SystemExit(f"N=4 classification does not match: {parts}")
        _show(str(parts), chain)

    ones = chain_from_composition((1, 1, 1, 1))
    halves = chain_from_composition((2, 2))
    left = chain_from_composition((1, 3))
    right = chain_from_composition((3, 1))
    whole = chain_from_composition((4,))
    print(
        "refinement: (1,1,1,1) refines (2,2):",
        refines(ones, halves),
        "; the reverse:",
        refines(halves, ones),
    )
    if refines(ones, halves) is not True or refines(halves, ones) is not False:
        raise SystemExit("refinement direction on N=4 does not match")
    if refines(left, right) is not False or refines(right, left) is not False:
        raise SystemExit("incomparable N=4 chains were reported as refinement")
    print("neither (1,3) nor (3,1) refines the other")
    for chain in (
        ones,
        halves,
        left,
        right,
        whole,
        chain_from_composition((1, 1, 2)),
        chain_from_composition((1, 2, 1)),
        chain_from_composition((2, 1, 1)),
    ):
        if refines(chain, whole) is not True:
            raise SystemExit("a chain of N=4 does not refine (4)")
        if chain.cuts != () and refines(whole, chain) is not False:
            raise SystemExit("(4) refines a chain other than itself")
    print("(4) is refined by every N=4 chain, and it refines only itself")

    print("joins on [12]")
    width4 = equal_partition(12, 4)
    width3 = equal_partition(12, 3)
    width2 = equal_partition(12, 2)
    width6 = equal_partition(12, 6)
    joined = boolean_join(width4, width3)
    met = boolean_meet(width4, width3)
    equal_joined = equal_partition_join(width4, width3)
    if joined.cuts != (3, 4, 6, 8, 9) or block_lengths(joined) != (3, 1, 2, 2, 1, 3):
        raise SystemExit("Boolean join of widths 4 and 3 does not match")
    if classify(joined).is_equal:
        raise SystemExit("Boolean join of widths 4 and 3 is not an equal partition")
    if met.cuts != () or block_lengths(met) != (12,):
        raise SystemExit("Boolean meet of widths 4 and 3 does not match")
    if block_lengths(equal_joined) != (1,) * 12:
        raise SystemExit("equal-partition join of widths 4 and 3 does not match")
    _show("K_4", width4)
    _show("K_3", width3)
    _show("Boolean join", joined)
    _show("Boolean meet", met)
    _show("equal-partition join", equal_joined)

    if block_lengths(boolean_join(width2, width4)) != (2,) * 6:
        raise SystemExit("Boolean join of widths 2 and 4 does not match")
    if block_lengths(boolean_meet(width2, width4)) != (4, 4, 4):
        raise SystemExit("Boolean meet of widths 2 and 4 does not match")
    if block_lengths(equal_partition_join(width4, width6)) != (2,) * 6:
        raise SystemExit("equal-partition join of widths 4 and 6 does not match")
    print("widths 2 and 4, and widths 4 and 6, match the expected table")
    print("demonstration agrees with the fixed examples")


if __name__ == "__main__":
    main()
