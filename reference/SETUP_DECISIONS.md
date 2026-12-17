# Setup decisions

**Status: accepted by ChatGPT on 2026-12-16 as the technical setup.** No setup question remains open for the Author. This acceptance is not the Author's approval of the PROJECT-01 design, of Python, of a commit, or of a push. Assignment 03 is the authorization to write the design documents.

The questions are those in the setup report. The eight additions to the design method were approved in the same review and are the permanent text in `docs/DEVELOPMENT.md`.

## Q1. Source boundary

**Approved.** Use the combined governing list. Correction 05a P2 and the final mathematical summary govern earlier wording.

The list is:

- 06 §§1 and 8, for notation and the order convention;
- 05 Definition 1.1, because §§2–3 are stated on the unit chain defined there;
- 05 §§2–3: Bijection 2.1, Bijection 3.1, Definition 3.2, and Proposition 3.3;
- 05a P2, where it corrects the order language of Proposition 3.3 and of 05 §12.

Section C names 06 §§1, 8 and 05 §§2–3. Section F.3 names 05 §§1–3 and 05a P2. The combined list is that union. Correspondences in 06 §8 that section C assigns to later projects stay with those projects. The verbatim passages are in [`PROJECT_01_GOVERNING_PASSAGES.md`](PROJECT_01_GOVERNING_PASSAGES.md).

## Q2. Joins in the first slice

**Approved.** PROJECT-01 includes:

- Boolean join: union of cut sets;
- Boolean meet: intersection of cut sets;
- the equal-partition join: greatest common divisor of the block lengths, equivalently least common multiple of the block counts.

These are distinct. The musical names boundary union, M1, and M2 belong to PROJECT-03.

## Q3. Equal-partition classification

**Approved.** Provide both the predicate and the enumeration of the `tau(N)` equal partitions.

## Q4. Containers, emptiness, duplicates, sizes, and domains

**Approved in principle.** The exception distinction stands: malformed input is an exception; a well-formed mathematical outcome is a result. The following specification is the detail ChatGPT asked for. It is an engineering specification where it chooses containers and exception types, and it follows the statements where it states a domain.

### Permitted containers

| Role | Permitted | Rejected |
|---|---|---|
| `N` | `int`, value at least 1 | `bool`, `float`, `str`, and every other non-`int`. `bool` is rejected even though it subclasses `int` |
| Cut collection | `set` of `int`, or `tuple` or `list` of `int` | `dict`, `range`, a bare `int`, a set of compositions, and any other container |
| Composition | `tuple` or `list` of `int` | `set` and `frozenset`, because order is part of the composition and a set would collapse equal parts such as `(2, 2)`. Also a bare `int` |

A cut value and a composition part are `int`, with `bool` rejected.

### Empty compositions

`()` and `[]` are malformed. They are not a composition of any positive integer. The composition of 1 is `(1)`.

A recurrence that lists compositions may use the empty sequence as the composition of 0, and only as that base. That empty sequence is not an input or an output of the component.

### Empty cut set

An empty `set`, `tuple`, or `list` of cuts is the valid segmented chain of one block of length `N`. For `N = 1` it is the only valid cut set.

### Duplicate cuts

A `list` or `tuple` of cuts that repeats a value is malformed, including when the value lies in range. The duplicate is not dropped.

A `set` has unique members, so it cannot present a duplicate. It is well-formed when every member lies in `1 .. N-1`.

Equal part values are not duplicate cuts. `(1, 1)` is a valid composition of 2.

### Incompatible chain sizes

`refines`, Boolean join, Boolean meet, and the equal-partition join require two segmented chains of the same `N`.

Different values of `N` are outside those operations. The call is rejected with `ValueError`. It is not reported as "does not refine." Definition 3.2 states refinement for chains of one `N`.

"Does not refine" is reserved for two chains of equal `N` whose cut sets fail the inclusion test.

A composition supplied with an explicit `N` is malformed when the parts do not sum to that `N`. A part less than 1 is malformed. A cut outside `1 .. N-1` is malformed. Cut `0` and cut `N` are out of range.

### Domain of the equal-partition operations

- Classification is defined for every segmented chain with integer `N ≥ 1`. It is true exactly when `K = K_d` for a positive divisor `d` of `N`.
- Enumeration is defined for every integer `N ≥ 1` and returns one equal partition for each positive divisor.
- `K_d` is defined only when `d` is a positive divisor of `N`. A positive integer `d` that does not divide `N` means no such equal partition exists. That absence is a result. A `d` that is not a positive integer is malformed input.
- The equal-partition join is defined only when both chains are equal partitions of the same `N`. The block length of the result is the greatest common divisor of the two block lengths. The block count of that same result is the least common multiple of the two block counts.
- If either chain is not equal, the equal-partition join is undefined. That is a domain result, not `TypeError` and not Boolean union used in its place.
- If the chain sizes differ, the failure is the incompatible-size rejection above.

### Which exceptions

| Situation | Report |
|---|---|
| Wrong container or a `bool` | `TypeError` |
| `N ≤ 0`, cut out of range, duplicate cut in a sequence, empty composition, non-positive part, composition sum different from the stated `N`, two chains of different `N` | `ValueError` |
| Unequal partition | Ordinary chain whose classification is false |
| Positive `d` that does not divide `N` | Result: no equal partition of that block length |
| Equal-partition join of a chain that is not equal | Result: the operation is undefined |

## Q5. Shape of the first code slice

**Approved.** Mathematical core first. No executable, no command-line program, and no shared infrastructure in that slice.

## Q6. Dependencies

**Approved.** The standard library only.

## Q7. Directory name

**Approved.** `project01_ordered_units/`. Assignment 03 created `project01_ordered_units/design/` for the design documents. The Python package files are not created by that assignment.

## Q8. Backups

**Approved in principle.** This repository does not use the two permanent designations of the original machine. New backup destinations require the Author's decision. None has been named. No artifact backup is created by this revision.

## Q9. Sample script

**Approved.** `main.py` is absent.

## Q10. Private paths

**Approved.** Documents proposed for commit do not carry unnecessary private local paths. Paths that identify this computer stay in the local review record. That record is gitignored, is included in the review archive so identity can be checked, and is not part of the proposed commit.

## Design package

The five-document package is unchanged:

`REQUIREMENTS.md`, `PSEUDOCODE.md`, `FLOWCHART.md`, `CONSISTENCY.md`, `EXPECTED_RESULTS.md`.

Assignment 03 wrote `REQUIREMENTS.md`, `PSEUDOCODE.md`, and `EXPECTED_RESULTS.md`. ChatGPT then supplied `FLOWCHART.md` and `CONSISTENCY.md`. The Author approved that package on 2026-12-17. The five files are unchanged. The implementation follows them. ChatGPT and the Author accepted that mathematical core on 2026-12-17.
