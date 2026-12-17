"""PROJECT-01 mathematical core.

Translation of the approved pseudocode in design/PSEUDOCODE.md.
The observable logic follows design/FLOWCHART.md nodes F1 through F4.
This module adds no mathematical branch.

Interface version 1 of this repository. That label is an engineering
decision. It is not the historical command-line version 1.0.0 or 1.1.0.

Governing passages: 05 Definition 1.1, Bijection 2.1, Bijection 3.1,
Definition 3.2, Proposition 3.3, and 05a P2. Container and exception
choices are engineering decisions recorded as Q4.
"""

from dataclasses import dataclass

# Engineering decision: this repository's first PROJECT-01 interface.
# Distinct from any historical command-line version.
INTERFACE_VERSION = "1"

LEFT_NOT_EQUAL = "LEFT_NOT_EQUAL"
RIGHT_NOT_EQUAL = "RIGHT_NOT_EQUAL"
BOTH_NOT_EQUAL = "BOTH_NOT_EQUAL"
_JOIN_CODES = (LEFT_NOT_EQUAL, RIGHT_NOT_EQUAL, BOTH_NOT_EQUAL)


class _Omitted:
    """Marker that no caller value is. Omission is not the null value.

    Flowchart F1: a missing explicit N is a different event from a
    supplied invalid N. Comparison uses identity, so a supplied null,
    Boolean, or float cannot pass as omission.
    """

    def __repr__(self) -> str:
        return "OMITTED"


OMITTED = _Omitted()


def exact_integer(value: object) -> bool:
    """Return whether value is an exact integer input.

    Engineering decision, Q4 and F.2.2. The mathematical input is the
    integer type itself. A Boolean subclasses int, and any other
    subclass would also pass isinstance and could replace comparisons.
    Flowchart F1 rejects every value whose type is not int.
    The stored cut tuple and the chain record use the same boundary:
    type(cuts) is tuple, and type(value) is Chain.
    """

    if isinstance(value, bool):
        return False
    return type(value) is int


def require_exact_integer(value: object, role: str) -> int:
    """Raise TypeError unless value is an exact integer.

    role names N, a cut, a part, or a requested block length.
    Exception text is not part of the contract.
    """

    if not exact_integer(value):
        raise TypeError(f"{role} must be an exact integer")
    return value


def require_positive_integer(value: object, role: str) -> int:
    """Raise unless value is an exact integer at least 1.

    N ≤ 0, or a part or block length that is not positive, is
    ValueError. Section C. A Boolean or float is TypeError.
    """

    number = require_exact_integer(value, role)
    if number < 1:
        raise ValueError(f"{role} must be a positive integer")
    return number


def chain_invariants_hold(n: object, cuts: object) -> bool:
    """Definition 1.1. True only for a real segmented chain.

    Engineering decision: one check, used at every public construction
    and again when an operation receives a record. Immutability of a
    record is not a substitute for this test. Flowchart F1.
    The cut tuple is the tuple type itself. A subclass can replace
    iteration or containment and disagree with the stored elements.
    """

    if not exact_integer(n) or n < 1:
        return False
    if type(cuts) is not tuple:
        return False
    previous = 0
    for cut in cuts:
        if not exact_integer(cut):
            return False
        if cut <= previous or cut >= n:
            return False
        previous = cut
    return True


class Chain:
    """Immutable segmented chain (N, K). Definition 1.1.

    The only successful creation path is validated_chain. Calling
    Chain(...) raises TypeError, including when the pair would have
    been valid. A record whose fields fail the invariants is not a
    chain, even if it was built by bypassing validated_chain.
    """

    __slots__ = ("N", "cuts")

    def __init__(self, N: object, cuts: object) -> None:
        raise TypeError("use validated_chain")

    def __setattr__(self, name: str, value: object) -> None:
        raise AttributeError("a chain record cannot be changed")

    def __delattr__(self, name: str) -> None:
        raise AttributeError("a chain record cannot be changed")

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Chain):
            return NotImplemented
        return self.N == other.N and self.cuts == other.cuts

    def __hash__(self) -> int:
        return hash((self.N, self.cuts))

    def __repr__(self) -> str:
        return f"Chain(N={self.N!r}, cuts={self.cuts!r})"


def validated_chain(n: object, cuts: object) -> Chain:
    """Create the one chain record. Flowchart F1 node J.

    Invalid construction raises TypeError. Public parsers raise their
    own TypeError or ValueError before this call, so an out-of-range
    cut presented to chain_from_cuts remains a ValueError.
    The stored cuts are a new tuple. This function does not mutate
    the sequence it was given.
    """

    if type(cuts) is not tuple or not chain_invariants_hold(n, cuts):
        raise TypeError("invalid chain construction")
    record = object.__new__(Chain)
    object.__setattr__(record, "N", n)
    object.__setattr__(record, "cuts", tuple(cuts))
    return record


def require_chain(value: object) -> Chain:
    """Flowchart F4: reject a non-chain or a forged record.

    Wrong type and invalid construction are both TypeError, before
    any same-N test. A missing field is the same rejection.
    Engineering decision: a chain record is an instance whose type
    is Chain, the type validated_chain constructs. A subclass can
    replace a later read of N or cuts after this check returns.
    """

    if type(value) is not Chain:
        raise TypeError("expected a chain record")
    try:
        n = value.N
        stored = value.cuts
    except AttributeError:
        raise TypeError("invalid chain construction") from None
    if not chain_invariants_hold(n, stored):
        raise TypeError("invalid chain construction")
    return value


def require_same_n(left: Chain, right: Chain) -> None:
    """Definition 3.2 is stated for one N. Q4.

    Call this only after both sides have passed require_chain.
    Different N is ValueError, not the Boolean "does not refine".
    """

    if left.N != right.N:
        raise ValueError("the chains have different N")


def _require_binary(left: object, right: object) -> tuple[Chain, Chain]:
    """Check the left operand, then the right, then the sizes.

    Engineering decision. A malformed left operand is reported before
    a malformed right operand. Either is reported before ValueError
    for different N. Flowchart F4 nodes B then C.
    """

    left_chain = require_chain(left)
    right_chain = require_chain(right)
    require_same_n(left_chain, right_chain)
    return left_chain, right_chain


# F1 — Construction and inverse maps (05 Definition 1.1, Bijection 2.1)
# Nodes A–B choose cuts or composition. Nodes C–E and F–I validate.
# Node J is validated_chain. Nodes K–M are blocks and block_lengths.


def read_cuts(n: int, cuts: object) -> tuple[int, ...]:
    """Read a cut collection for a known positive integer N.

    Definition 1.1. Containers are an engineering decision, Q4:
    set, list, or tuple. A set has unique members. A repeated cut in
    a list or tuple is ValueError and is not dropped. This function
    sorts a copy. It does not mutate the collection it was given.
    """

    if isinstance(cuts, set):
        raw = list(cuts)
        duplicate_check = False
    elif isinstance(cuts, (list, tuple)):
        raw = list(cuts)
        duplicate_check = True
    else:
        raise TypeError("a cut collection must be a set, list, or tuple")

    seen: set[int] = set()
    for item in raw:
        number = require_exact_integer(item, "cut")
        if duplicate_check and number in seen:
            raise ValueError("a repeated cut is not a cut set")
        seen.add(number)
        if number < 1 or number > n - 1:
            raise ValueError("a cut must lie in 1 .. N-1")
    return tuple(sorted(seen))


def chain_from_cuts(n: object, cuts: object) -> Chain:
    """Construct (N, K) from N and a cut collection.

    Definition 1.1. Section C input. Flowchart F1, the cuts branch.
    An empty set, list, or tuple is the one-block chain.
    """

    number = require_positive_integer(n, "N")
    ordered = read_cuts(number, cuts)
    return validated_chain(number, ordered)


def chain_from_composition(parts: object, n: object = OMITTED) -> Chain:
    """Construct (N, K) from a composition, with optional explicit N.

    05 Bijection 2.1. The cuts are the proper partial sums. The last
    part is not turned into a cut. Containers: list or tuple, Q4.
    A set is rejected because order matters and equal parts must both
    remain. Parts are checked before an explicit N, so a bad part is
    reported as a part error. Engineering decision.
    """

    if isinstance(parts, (list, tuple)):
        raw = list(parts)
    else:
        raise TypeError("a composition must be a list or tuple")
    if len(raw) == 0:
        raise ValueError("an empty sequence is not a composition of a positive integer")

    checked: list[int] = []
    for part in raw:
        checked.append(require_positive_integer(part, "part"))

    total = 0
    for part in checked:
        total = total + part

    if n is OMITTED:
        number = total
    else:
        number = require_positive_integer(n, "N")
        if total != number:
            raise ValueError("the parts do not sum to the stated N")

    running = 0
    cuts: list[int] = []
    for index in range(len(checked) - 1):
        running = running + checked[index]
        cuts.append(running)
    return validated_chain(number, tuple(cuts))


@dataclass(frozen=True, slots=True)
class Block:
    """One block: zero-based index, left boundary, and positive length.

    The index origin is an engineering decision. The boundaries are
    the endpoints in the proof of 05 Bijection 2.1: 0, the cuts, and N.
    Units of a block are left_boundary + 1 through left_boundary + length
    (Definition 1.1). This record does not copy those unit numbers.
    """

    index: int
    left_boundary: int
    length: int


def blocks(chain: object) -> tuple[Block, ...]:
    """Differences of 0, the cuts, and N. Bijection 2.1.

    §G.5.1 P01.V1 and P01.V2. Flowchart F1 nodes K–M.
    """

    record = require_chain(chain)
    bounds = (0,) + record.cuts + (record.N,)
    result: list[Block] = []
    for index in range(1, len(bounds)):
        left = bounds[index - 1]
        length = bounds[index] - left
        result.append(Block(index=index - 1, left_boundary=left, length=length))
    return tuple(result)


def block_lengths(chain: object) -> tuple[int, ...]:
    """Ordered consecutive block lengths. Section C output."""

    parts: list[int] = []
    for block in blocks(chain):
        parts.append(block.length)
    return tuple(parts)


def cuts(chain: object) -> tuple[int, ...]:
    """Return the stored increasing cut tuple. Flowchart F1."""

    return require_chain(chain).cuts


# F2 — Classification and equal partition (05 Bijection 3.1)


@dataclass(frozen=True, slots=True)
class Classification:
    """Equal or not. Block count is always present.

    block_length is present only when is_equal is true. Engineering
    decision: the absent length is None. None is not a block length.
    An unequal chain is this record. It is not an exception.
    """

    is_equal: bool
    block_count: int
    composition: tuple[int, ...]
    block_length: int | None = None


def classify(chain: object) -> Classification:
    """05 Bijection 3.1. §G.5.1 P01.V4.

    Equal exactly when every length equals the first. That length
    then divides N, because length times block count equals N.
    Flowchart F2 nodes A–E.
    """

    parts = block_lengths(chain)
    candidate = parts[0]
    equal = True
    for part in parts:
        if part != candidate:
            equal = False
            break
    count = len(parts)
    if equal:
        return Classification(
            is_equal=True,
            block_length=candidate,
            block_count=count,
            composition=parts,
        )
    return Classification(
        is_equal=False,
        block_length=None,
        block_count=count,
        composition=parts,
    )


@dataclass(frozen=True, slots=True)
class NoEqualPartition:
    """Absence of K_d. Not an exception. Q4 and flowchart F2 node J.

    A positive block length that does not divide N. Carries N and the
    requested block length.
    """

    N: int
    block_length: int


def equal_partition(n: object, d: object) -> Chain | NoEqualPartition:
    """K_d = {d, 2d, ...} ∩ {1, ..., N-1}, when d divides N.

    05 Bijection 3.1. A positive d that does not divide N is an
    absence, not TypeError. Flowchart F2 nodes F–L. If d = N the cut
    set is empty and the composition is (N). If d = 1 the cuts are
    1, 2, ..., N-1.
    """

    number = require_positive_integer(n, "N")
    width = require_positive_integer(d, "block length")
    if number % width != 0:
        return NoEqualPartition(number, width)
    found: list[int] = []
    multiple = width
    while multiple < number:
        found.append(multiple)
        multiple = multiple + width
    return validated_chain(number, tuple(found))


# F3 — Enumeration and counting (05 Bijection 2.1 and Bijection 3.1)


def positive_divisors(n: object) -> tuple[int, ...]:
    """Positive divisors of N by exact division, ascending.

    The divisor list is not obtained by filtering compositions.
    05 Bijection 3.1. Ascending order is an engineering decision.
    The mathematical object is the set of positive divisors.
    """

    number = require_positive_integer(n, "N")
    found: list[int] = []
    for divisor in range(1, number + 1):
        if number % divisor == 0:
            found.append(divisor)
    return tuple(found)


def equal_partitions(n: object) -> tuple[Chain, ...]:
    """One equal partition for each positive divisor. Q3.

    Divisors are ascending, so the chains follow that order.
    """

    result = []
    for divisor in positive_divisors(n):
        chain = equal_partition(n, divisor)
        # divisor divides N, so this call returns a chain, not an absence.
        result.append(chain)
    return tuple(result)


def partition_count(n: object) -> int:
    """2^(N-1), by exact doubling. 05 Bijection 2.1.

    No floating-point power. This does not build the set. The count
    is defined for every integer N ≥ 1. Flowchart F3, the all-count
    branch.
    """

    number = require_positive_integer(n, "N")
    result = 1
    for _ in range(number - 1):
        result = result * 2
    return result


def equal_partition_count(n: object) -> int:
    """τ(N). 05 Bijection 3.1. The length of the positive divisors."""

    return len(positive_divisors(n))


def all_segmented_chains(n: object) -> tuple[Chain, ...]:
    """Every subset of {1, ..., N-1}. Bijection 2.1.

    Listing order is an engineering decision: mask bit 0 is cut 1.
    Acceptance compares sets with the composition oracle. It does not
    require this order to equal the oracle's order. Building this
    tuple for a large N may exhaust memory. That is an environmental
    limit, not a restriction of the domain. This function adds no cutoff.
    Flowchart F3 nodes E–F.
    """

    number = require_positive_integer(n, "N")
    positions = list(range(1, number))
    total = partition_count(number)
    result: list[Chain] = []
    for mask in range(total):
        found: list[int] = []
        for index in range(number - 1):
            if mask & (1 << index):
                found.append(positions[index])
        result.append(validated_chain(number, tuple(found)))
    return tuple(result)


# F4 — Binary operations (05 Definition 3.2, Proposition 3.3, 05a P2)


def refines(finer: object, coarser: object) -> bool:
    """(N, K) refines (N, K') when K' ⊆ K. Definition 3.2.

    05a P2: more cuts means finer. The first argument is the candidate
    finer chain. "Does not refine" is False, for equal N only.
    Membership is a scan of the increasing tuple. Flowchart F4 nodes E–F.
    """

    finer_chain, coarser_chain = _require_binary(finer, coarser)
    for cut in coarser_chain.cuts:
        if cut not in finer_chain.cuts:
            return False
    return True


def merge_increasing(
    left_cuts: tuple[int, ...],
    right_cuts: tuple[int, ...],
    keep: str,
) -> tuple[int, ...]:
    """Merge two strictly increasing cut tuples.

    Engineering helper for Definition 3.2. keep is "union" or
    "intersection". Both inputs are already strictly increasing.
    """

    i = 0
    j = 0
    out: list[int] = []
    left_length = len(left_cuts)
    right_length = len(right_cuts)
    while i < left_length and j < right_length:
        if left_cuts[i] == right_cuts[j]:
            out.append(left_cuts[i])
            i = i + 1
            j = j + 1
        elif left_cuts[i] < right_cuts[j]:
            if keep == "union":
                out.append(left_cuts[i])
            i = i + 1
        else:
            if keep == "union":
                out.append(right_cuts[j])
            j = j + 1
    if keep == "union":
        while i < left_length:
            out.append(left_cuts[i])
            i = i + 1
        while j < right_length:
            out.append(right_cuts[j])
            j = j + 1
    return tuple(out)


def boolean_join(left: object, right: object) -> Chain:
    """Coarsest common refinement: the union of the cut sets.

    Definition 3.2. Q2. This is not the equal-partition join.
    Flowchart F4 nodes G and R.
    """

    left_chain, right_chain = _require_binary(left, right)
    merged = merge_increasing(left_chain.cuts, right_chain.cuts, "union")
    return validated_chain(left_chain.N, merged)


def boolean_meet(left: object, right: object) -> Chain:
    """Finest common coarsening: the intersection of the cut sets.

    Definition 3.2. Q2. On two equal partitions of the same N this
    returns K_lcm(d, d'). This function does not test that identity
    and does not replace the intersection with a second formula.
    Flowchart F4 nodes H and R.
    """

    left_chain, right_chain = _require_binary(left, right)
    merged = merge_increasing(left_chain.cuts, right_chain.cuts, "intersection")
    return validated_chain(left_chain.N, merged)


def euclid(x: int, y: int) -> int:
    """Greatest common divisor of two positive integers.

    The Euclidean algorithm. 05a P2 uses the gcd. It does not choose
    a library. Flowchart F4 node L.
    """

    while y != 0:
        remainder = x % y
        x = y
        y = remainder
    return x


@dataclass(frozen=True, slots=True)
class UndefinedEqualJoin:
    """The equal-partition join is outside its domain. Not an exception.

    code is LEFT_NOT_EQUAL, RIGHT_NOT_EQUAL, or BOTH_NOT_EQUAL.
    Those three codes are an engineering decision. The mathematics is
    that the domain is a pair of equal partitions (05a P2; Q4).
    """

    code: str

    def __post_init__(self) -> None:
        if self.code not in _JOIN_CODES:
            raise ValueError("unknown equal-partition join code")


def equal_partition_join(
    left: object, right: object
) -> Chain | UndefinedEqualJoin:
    """Join inside the equal partitions. Block length gcd(d, d').

    05a P2. Q2: this is not Boolean union. A chain that is not equal
    yields UndefinedEqualJoin. The block-count identity with
    lcm(N/d, N/d') is the second sentence of P2. It is checked on the
    result. It is not a second construction inside this function.
    This operation does not call boolean_join.
    Flowchart F4 nodes I–M.
    """

    left_chain, right_chain = _require_binary(left, right)
    left_class = classify(left_chain)
    right_class = classify(right_chain)
    if left_class.is_equal is False and right_class.is_equal is False:
        return UndefinedEqualJoin(BOTH_NOT_EQUAL)
    if left_class.is_equal is False:
        return UndefinedEqualJoin(LEFT_NOT_EQUAL)
    if right_class.is_equal is False:
        return UndefinedEqualJoin(RIGHT_NOT_EQUAL)
    # Both classifications are equal, so each block length is present.
    # width divides N, so equal_partition returns a chain, not an absence.
    width = euclid(left_class.block_length, right_class.block_length)
    return equal_partition(left_chain.N, width)


def describe(chain: object) -> tuple[Chain, tuple[Block, ...], Classification]:
    """One reading of the three views already defined.

    Engineering decision. 05 Bijection 2.1 and Bijection 3.1.
    No new mathematics. Returns the chain, its blocks, and its
    classification. Flowchart F1, the describe sentence.
    """

    record = require_chain(chain)
    return record, blocks(record), classify(record)
