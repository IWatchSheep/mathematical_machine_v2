# PROJECT-01 interface

**Status: interface version 1 of this repository.** The Author approved the design on 2026-12-17. ChatGPT gave independent technical acceptance of this mathematical core on 2026-12-17, and the Author accepted it the same day. The core is published as commit `8929d52f3692a9f23b22ecc32fa18d39d8fdd529`. This version is not the historical command-line version 1.0.0 or 1.1.0. This file does not authorize a further commit.

The contract is the approved design in [`design/`](design/). This file names the Python spelling. Exception text is not part of the contract. Acceptance matches `TypeError` or `ValueError`, and it matches the fields of the two result records.

Import from `project01_ordered_units`. The standard library is the only dependency. There is no command-line program.

## Records

| Record | Fields | Meaning |
|---|---|---|
| `Chain` | `N`, `cuts` | Segmented chain `(N, K)`. `cuts` is a strictly increasing tuple. The record is immutable |
| `Block` | `index`, `left_boundary`, `length` | One block. `index` starts at 0. Units are `left_boundary + 1` through `left_boundary + length`. Those unit numbers are not stored |
| `Classification` | `is_equal`, `block_count`, `composition`, `block_length` | Equal or not. `block_count` and `composition` are always present. `block_length` is an integer only when `is_equal` is true. Engineering decision: the absent length is `None` |
| `NoEqualPartition` | `N`, `block_length` | No equal partition of that positive block length. Not an exception |
| `UndefinedEqualJoin` | `code` | The equal-partition join is outside its domain. `code` is `LEFT_NOT_EQUAL`, `RIGHT_NOT_EQUAL`, or `BOTH_NOT_EQUAL` |

`validated_chain(N, cuts)` is the only successful way to create a `Chain`. Calling `Chain(...)` raises `TypeError`. An invalid pair, including `N = 1` with cut `1`, raises `TypeError` and returns no chain. Public parsers raise `ValueError` for an out-of-range cut before that constructor runs.

`OMITTED` is the marker for a composition whose `N` was not supplied. It is not `None`. No other value is that marker.

## Operations

| Python name | Arguments | Returns |
|---|---|---|
| `chain_from_cuts` | `N`, cut collection | `Chain` |
| `chain_from_composition` | parts, optional `N` | `Chain` |
| `blocks` | chain | tuple of `Block` |
| `block_lengths` | chain | composition tuple |
| `cuts` | chain | stored increasing cut tuple |
| `classify` | chain | `Classification` |
| `equal_partition` | `N`, block length `d` | `Chain`, or `NoEqualPartition` |
| `positive_divisors` | `N` | ascending positive divisors |
| `equal_partitions` | `N` | one chain per positive divisor, divisors ascending |
| `partition_count` | `N` | `2^(N-1)`, by exact doubling |
| `equal_partition_count` | `N` | `τ(N)` |
| `all_segmented_chains` | `N` | every subset of `{1, ..., N-1}`. Mask bit 0 is cut 1 |
| `refines` | finer, coarser | `True` or `False` |
| `boolean_join` | left, right | union of the cut sets |
| `boolean_meet` | left, right | intersection of the cut sets |
| `equal_partition_join` | left, right | `Chain` of block length `gcd`, or `UndefinedEqualJoin` |
| `describe` | chain | `(chain, blocks, classification)` |

`merge_increasing` and `euclid` are the engineering helpers named in the pseudocode. They are not extra mathematical operations. `equal_partition_join` does not call `boolean_join`.

A binary operation checks the left operand, then the right, then the sizes.

## Containers and rejection

| Input | Accepted | Rejected |
|---|---|---|
| `N`, a cut, a part, a block length | exact `int`. The type must be `int` | `TypeError` for `bool`, a subclass of `int`, `float`, `str`, `None`, and every other non-integer. A supplied `None` is not omission |
| `N`, a part, or a block length below 1 | | `ValueError` |
| Stored cuts | a builtin `tuple` of those integers | a subclass of `tuple` is `TypeError`, including one placed on a record after construction |
| Chain record passed to an operation | an instance whose type is `Chain` | a subclass of `Chain` is `TypeError` |
| Cut collection | `set`, `list`, or `tuple` of integers. A subclass of those containers is copied once and is not stored | `TypeError` for `dict`, `range`, `frozenset`, a bare integer, and every other container |
| Cut outside `1 .. N-1`, or a repeated cut in a list or tuple | | `ValueError`. A duplicate is not dropped |
| Composition | nonempty `list` or `tuple` of positive integers | `TypeError` for a set, frozenset, or bare integer. `ValueError` for `()` or `[]`, a part below 1, or parts that do not sum to an explicit `N` |
| Two chains of different `N` in refinement, Boolean join, Boolean meet, or the equal-partition join | | `ValueError` |
| A non-chain, or a forged chain, in those operations or in `blocks`, `classify`, `cuts`, or `describe` | | `TypeError` |

An empty cut collection is the valid one-block chain. An unequal composition is a valid chain whose classification is false. A positive block length that does not divide `N` is `NoEqualPartition`. An equal-partition join of a chain that is not equal is `UndefinedEqualJoin`, not Boolean union.

Engineering decision, Q4 and flowchart F1, recorded with Assignment 04A. An exact integer is a value whose type is `int`. The stored cut tuple is a value whose type is `tuple`. A chain record is an instance whose type is `Chain`. A subclass can replace comparisons, iteration, containment, or a later attribute read, so those three checks do not use `isinstance`. A caller may pass a subclass of `set`, `list`, or `tuple` as an input collection. That collection is copied once into a builtin sequence, the copied integers are validated, and the stored cuts are a builtin tuple. This decision does not amend the five design documents.

Constructors do not modify the list, tuple, or set they receive.

## Outside this interface

No command line, executable, chain identifier, file format, or shared infrastructure. No PROJECT-02 type and no musical names for the joins. `partition_count` is defined for every integer `N ≥ 1`. Building `all_segmented_chains` for a large `N` may exhaust memory. That limit is environmental. The function adds no cutoff.

## Checks

From the repository root, with the project virtual environment:

```
python -m unittest -v project01_ordered_units.tests.test_project01
python -m project01_ordered_units.demo
python project01_ordered_units/evidence/independent_check.py CHATGPT_REVIEW.zip
```

The third command is the preserved mathematical script. It does not import this package. A pass of that script is not implementation acceptance. The recorded run is [`evidence/VERIFICATION_RECORD.md`](evidence/VERIFICATION_RECORD.md).
