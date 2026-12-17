# PROJECT-01 pseudocode

**Status: design revised after ChatGPT's independent flowchart. Awaiting the Author's design approval.** This is the mathematical core. It is not Python. A later implementation adds no branch that is not written here. The flowchart's mathematics is unchanged. The three engineering clarifications from that review are in sections 2, 4, and 5.

Each operation cites a governing passage or is marked **Engineering decision**. The requirements are [`REQUIREMENTS.md`](REQUIREMENTS.md). The fixed expected values are [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md).

Names of operations are an **Engineering decision**. The mathematics is the cited passage.

## 1. Values the core stores

**Engineering decision (Q4; flowchart F1).** A chain is an immutable record:

- `N`, an exact integer, at least 1;
- `cuts`, a strictly increasing tuple of exact integers, each in `1 .. N-1`.

Immutability does not make an arbitrary pair `(N, cuts)` a chain. Definition 1.1 admits only a subset of `{1, ..., N-1}`. The only way to create a record is `validated chain` below. No operation assigns a new `N` or a new `cuts`. No constructor mutates the list, tuple, or set it was given.

A block is a record `index`, `left_boundary`, `length`. `index` starts at 0. That index origin is an **Engineering decision**. The boundaries are the endpoints in the proof of 05 Bijection 2.1: `0`, then the cuts, then `N`.

A classification is a record:

- `is_equal`;
- `block_count`, always present;
- `block_length`, present only when `is_equal` is true;
- `composition`, the ordered parts.

An absence `NoEqualPartition` carries `N` and the requested `block_length`. It is not an exception (Q4; F.2.3).

An undefined join `UndefinedEqualJoin` carries one of `LEFT_NOT_EQUAL`, `RIGHT_NOT_EQUAL`, or `BOTH_NOT_EQUAL`. Those three codes are an **Engineering decision**. The mathematics is that the operation's domain is a pair of equal partitions (05a P2; Q4).

Exception text is not part of the contract. Acceptance matches `TypeError` or `ValueError`, and for the two result records it matches the fields above.

## 2. Shared checks

```
exact integer? (value):
    # Engineering decision, Q4 and F.2.2.
    # A Boolean is not an integer input. In the intended language a Boolean
    # is a subclass of integer, so a subclass test would accept it.
    if value is a Boolean:
        return no
    if value is an exact integer:
        return yes
    return no

require exact integer (value, role):
    if exact integer? (value) is no:
        raise TypeError
            # role names N, a cut, a part, or a requested block length
    return value

require positive integer (value, role):
    value = require exact integer (value, role)
    if value < 1:
        raise ValueError
            # N ≤ 0, or a part or block length that is not positive. Section C.
    return value

chain invariants hold? (N, cuts):
    # Definition 1.1. Engineering decision: one check, used at every
    # public construction and again when an operation receives a record.
    if exact integer? (N) is no or N < 1:
        return no
    if cuts is not a tuple:
        return no
    previous = 0
    for cut in cuts:
        if exact integer? (cut) is no:
            return no
        if cut ≤ previous or cut ≥ N:
            return no
                # not strictly increasing, or outside 1 .. N-1.
                # N = 1 with cut 1 fails here. An empty tuple does not.
        previous = cut
    return yes

validated chain (N, cuts):
    # The only creation of a chain record. Flowchart F1.
    if chain invariants hold? (N, cuts) is no:
        raise TypeError
            # Invalid construction. Public parsers raise their own
            # TypeError or ValueError before this call, so an out-of-range
            # cut presented to chain from cuts remains a ValueError.
    return a new immutable chain record with this N and this cuts tuple

require chain (value):
    # Flowchart F4: wrong type and invalid construction are both rejected
    # before the same-N test. One check here covers every binary operation.
    if value is not a chain record from section 1:
        raise TypeError
    if chain invariants hold? (value.N, value.cuts) is no:
        raise TypeError
    return value

require same N (left, right):
    # Definition 3.2 is stated for one N. Q4.
    # Call this only after both sides have passed require chain.
    if left.N ≠ right.N:
        raise ValueError
```

A binary operation checks the left operand, then the right operand, then the sizes. A malformed left operand is reported before a malformed right operand. Either is reported before `ValueError` for different `N`. That order is an **Engineering decision**. It matches flowchart F4.

## 3. Cut collection

```
read cuts (N, cuts):
    # Definition 1.1. Containers: Engineering decision, Q4.
    if cuts is a set:
        raw = the members of cuts
        duplicate check = no
            # a set has unique members
    else if cuts is a list or a tuple:
        raw = the elements of cuts, in order
        duplicate check = yes
    else:
        raise TypeError
            # rejects dict, range, frozenset, a bare integer, and every other container

    seen = empty set
    for item in raw:
        item = require exact integer (item, "cut")
        if duplicate check and item is in seen:
            raise ValueError
                # a repeated cut is not dropped. Q4.
        add item to seen
        if item < 1 or item > N - 1:
            raise ValueError
                # includes 0 and N. Section C.

    ordered = sort the members of seen into increasing order
    return ordered as a tuple
```

The range test uses `N` already known to be a positive integer. An empty set, list, or tuple has an empty `seen`. That is the valid chain of one block (Q4).

## 4. Construct from cuts

```
chain from cuts (N, cuts):
    # Definition 1.1. Section C input.
    N = require positive integer (N, "N")
    ordered = read cuts (N, cuts)
    return validated chain (N, ordered)
```

## 5. Construct from a composition

```
chain from composition (parts, N = OMITTED):
    # 05 Bijection 2.1. The cuts are the proper partial sums.
    # Containers: Engineering decision, Q4.
    # OMITTED is a marker that no caller value equals. It is not null.
    # Flowchart F1: omission is not the same event as a supplied invalid value.
    if parts is a list or a tuple:
        raw = the elements of parts, in order
    else:
        raise TypeError
            # a set is rejected because order matters and equal parts must both remain

    if the length of raw is 0:
        raise ValueError
            # () and [] are not a composition of a positive integer. Q4.

    checked = empty list
    for part in raw:
        append require positive integer (part, "part") to checked

    total = 0
    for part in checked:
        total = total + part

    if N is OMITTED:
        N = total
            # The parameter was not supplied. The sum is a positive integer
            # because every part is. Null was not supplied.
    else:
        N = require positive integer (N, "N")
            # A supplied null, Boolean, float, or other non-integer
            # raises TypeError here. A supplied integer less than 1
            # raises ValueError. These are not the omitted case.
        if total ≠ N:
            raise ValueError
                # the parts do not sum to the stated N. Section C; Q4.

    # Proper partial sums. The last part is not turned into a cut.
    running = 0
    cuts = empty list
    for i from 0 through (length of checked) - 2:
        running = running + checked[i]
        append running to cuts
        # running is in 1 .. N-1 because every part is ≥ 1,
        # the parts sum to N, and the last part is still ahead.

    return validated chain (N, cuts as a tuple)
```

Check parts before the explicit `N`, so a bad part is reported as a part error. This order is an **Engineering decision**. The two mathematical failures stay distinct either way. A supplied invalid `N` is never read as omission.

## 6. Blocks and the composition

```
blocks (chain):
    # 05 Bijection 2.1: differences of 0, the cuts, and N.
    # §G.5.1 P01.V1 and P01.V2.
    chain = require chain (chain)
    bounds = the tuple (0) followed by chain.cuts followed by (chain.N)
    result = empty list
    for i from 1 through (length of bounds) - 1:
        left = bounds[i - 1]
        length = bounds[i] - left
            # length ≥ 1 because the stored cuts are strictly increasing
            # and lie strictly between 0 and N
        append Block(index = i - 1, left_boundary = left, length = length)
    return result as a tuple

block lengths (chain):
    # Section C output: ordered consecutive block lengths.
    parts = empty list
    for block in blocks(chain):
        append block.length to parts
    return parts as a tuple
```

The units of a block are `left_boundary + 1` through `left_boundary + length` (Definition 1.1). The core returns the boundaries and the length. It does not return a second copy of the unit numbers.

## 7. Classification

```
classify (chain):
    # 05 Bijection 3.1. §G.5.1 P01.V4:
    # equal exactly when every length equals the first, and then that
    # length divides N because (length) × (block count) = N.
    parts = block lengths (chain)
    block length candidate = parts[0]
    equal = yes
    for part in parts:
        if part ≠ block length candidate:
            equal = no
            stop the loop
    count = length of parts
    if equal is yes:
        return Classification(
            is_equal = yes,
            block_length = block length candidate,
            block_count = count,
            composition = parts)
    return Classification(
        is_equal = no,
        block_length = absent,
        block_count = count,
        composition = parts)
```

An unequal chain is this record with `is_equal = no`. It is not an exception (section C; F.2.3).

## 8. One equal partition

```
equal partition (N, d):
    # 05 Bijection 3.1: K_d = {d, 2d, ...} ∩ {1, ..., N-1}, for d a positive divisor.
    # A positive d that does not divide N is an absence, not TypeError. Q4; F.2.3.
    N = require positive integer (N, "N")
    d = require positive integer (d, "block length")
    if N modulo d ≠ 0:
        return NoEqualPartition(N, d)
    cuts = empty list
    m = d
    while m < N:
        append m to cuts
        m = m + d
    # If d = N the loop does not run. The cut set is empty and the composition is (N).
    # If d = 1 the cuts are 1, 2, ..., N-1.
    return validated chain (N, cuts as a tuple)
```

## 9. Divisors, enumeration, and counts

```
positive divisors (N):
    # τ(N) by exact division. The divisor list is not obtained by filtering compositions.
    # 05 Bijection 3.1; section C verification.
    N = require positive integer (N, "N")
    found = empty list
    for d from 1 through N:
        if N modulo d = 0:
            append d to found
    return found as a tuple
        # ascending. That order is an Engineering decision.
        # The mathematical object is the set of positive divisors.

equal partitions (N):
    # Q3: the predicate's companion enumeration, one chain per divisor.
    result = empty list
    for d in positive divisors(N):
        chain = equal partition(N, d)
            # d divides N, so this call returns a chain, not an absence
        append chain to result
    return result as a tuple

partition count (N):
    # 05 Bijection 2.1: there are 2^(N-1) segmented chains.
    # Exact doubling. No floating-point power.
    N = require positive integer (N, "N")
    result = 1
    repeat (N - 1) times:
        result = result × 2
    return result

equal partition count (N):
    # 05 Bijection 3.1: τ(N).
    return the length of positive divisors(N)

all segmented chains (N):
    # The set is every subset of {1, ..., N-1}. Bijection 2.1.
    # Listing order below is an Engineering decision.
    # Acceptance compares sets with the composition oracle. It does not
    # require this order to equal the oracle's order.
    N = require positive integer (N, "N")
    positions = the list 1, 2, ..., N-1
    total = partition count(N)
    result = empty list
    for mask from 0 through total - 1:
        cuts = empty list
        for i from 0 through N - 2:
            if bit i of mask is set:
                append positions[i] to cuts
                    # bit 0 corresponds to cut 1
        append validated chain (N, cuts as a tuple) to result
    return result as a tuple
```

`partition count` does not build the set. The count is defined for every integer \(N \ge 1\). Building `all segmented chains` for a large \(N\) may exhaust memory. That is an environmental limit, not a restriction of the domain, and this design adds no cutoff.

## 10. Refinement

```
refines (finer, coarser):
    # 05 Definition 3.2: (N, K) refines (N, K') when K' ⊆ K.
    # 05a P2: more cuts means finer.
    finer = require chain (finer)
    coarser = require chain (coarser)
    require same N (finer, coarser)
    for cut in coarser.cuts:
        if cut is not a member of finer.cuts:
            return no
                # "does not refine" is this Boolean, for equal N only. Q4.
    return yes
```

Membership may be a scan of the increasing tuple. The result depends only on the set.

## 11. Boolean join and Boolean meet

```
merge increasing (left cuts, right cuts, keep):
    # keep = "union" or "intersection".
    # Both inputs are strictly increasing. Engineering helper for Definition 3.2.
    i = 0
    j = 0
    out = empty list
    while i < length of left cuts and j < length of right cuts:
        if left cuts[i] = right cuts[j]:
            append left cuts[i] to out
            i = i + 1
            j = j + 1
        else if left cuts[i] < right cuts[j]:
            if keep = "union":
                append left cuts[i] to out
            i = i + 1
        else:
            if keep = "union":
                append right cuts[j] to out
            j = j + 1
    if keep = "union":
        while i < length of left cuts:
            append left cuts[i] to out
            i = i + 1
        while j < length of right cuts:
            append right cuts[j] to out
            j = j + 1
    return out as a tuple

boolean join (left, right):
    # Definition 3.2: the coarsest common refinement is the union. Q2.
    left = require chain (left)
    right = require chain (right)
    require same N (left, right)
    return validated chain (left.N, merge increasing(left.cuts, right.cuts, "union"))

boolean meet (left, right):
    # Definition 3.2: the finest common coarsening is the intersection. Q2.
    left = require chain (left)
    right = require chain (right)
    require same N (left, right)
    return validated chain (left.N, merge increasing(left.cuts, right.cuts, "intersection"))
```

On two equal partitions of the same \(N\), `boolean meet` returns \(K_{\operatorname{lcm}(d, d')}\). That identity is required in [`REQUIREMENTS.md`](REQUIREMENTS.md) section 3. This function does not test it and does not replace the intersection with a second formula.

## 12. Equal-partition join

```
euclid (x, y):
    # Greatest common divisor of two positive integers.
    # Standard Euclidean algorithm. 05a P2 uses the gcd; it does not choose a library.
    while y ≠ 0:
        remainder = x modulo y
        x = y
        y = remainder
    return x

equal partition join (left, right):
    # 05a P2: inside the equal partitions, the join has block length gcd(d, d').
    # Q2: this is not Boolean union.
    # Q4: a chain that is not equal is outside the domain and yields a result.
    left = require chain (left)
    right = require chain (right)
    require same N (left, right)
    left class = classify(left)
    right class = classify(right)
    if left class.is_equal is no and right class.is_equal is no:
        return UndefinedEqualJoin(BOTH_NOT_EQUAL)
    if left class.is_equal is no:
        return UndefinedEqualJoin(LEFT_NOT_EQUAL)
    if right class.is_equal is no:
        return UndefinedEqualJoin(RIGHT_NOT_EQUAL)
    g = euclid(left class.block_length, right class.block_length)
    return equal partition(left.N, g)
        # g divides both block lengths, and each divides N, so g divides N.
        # The call therefore returns a chain, not NoEqualPartition.
        # The chain's block count equals lcm(left count, right count).
        # That equality is the second sentence of P2. It is checked on the
        # result. It is not a second construction inside this function.
```

This operation does not call `boolean join`.

## 13. Reading a chain back

```
describe (chain):
    # Engineering decision: one reading of the three views already defined.
    # 05 Bijection 2.1 and Bijection 3.1. No new mathematics.
    chain = require chain (chain)
    return chain, blocks(chain), classify(chain)
```

## 14. What this file does not do

- It does not read or write files, and it does not assign chain identifiers.
- It does not raise `UnsupportedInput`.
- It does not name boundary union, M1, or M2.
- It does not classify primes, shapes, or coprime pairs.
- It does not accept a float, a Boolean, or an empty composition by repairing it.
- It does not treat a failed refinement of two equal-sized chains as an exception.
- It does not treat a missing \(K_d\) as an exception.
- It does not substitute Boolean union when the equal-partition join is undefined.
- It does not create a chain record except through `validated chain`.
- It does not treat a supplied null as an omitted `N`.

No mathematical branch was left open. A future mismatch between this file and ChatGPT's flowchart goes to the consistency record and is resolved from the passages cited above, not by changing a theorem.
