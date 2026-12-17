# PROJECT-01 verification record

**Date:** 2026-12-17  
**Project:** PROJECT-01, interface version 1 of this repository  
**Working directory:** the repository root  
**Interpreter:** the project virtual environment

## Environment

`evidence/ENVIRONMENT.txt`

| Item | Observed |
|---|---|
| `sys.version` | `3.15.2 (tags/v3.15.2:5e58eaa, Oct 25 2026, 17:27:03) [MSC v.1951 64 bit (AMD64)]` |
| `platform.platform()` | `Windows-10-10.0.19045-SP0` |
| `platform.machine()` | `AMD64` |
| `platform.python_implementation()` | `CPython` |
| `platform.python_compiler()` | `MSC v.1951 64 bit (AMD64)` |

The published commit is `8929d52f3692a9f23b22ecc32fa18d39d8fdd529`. Before that commit, the source identity was the SHA-256 manifest in the review archive.

## Design fingerprints

Recorded before implementation and checked again by `TestDesignPreservation`. The five design files were not edited. `FLOWCHART.md` is the supplied flowchart. Its digest is the LF byte string below. The supplied independent script is `independent_check.py` in this evidence directory.

| File | SHA-256 |
|---|---|
| `design/REQUIREMENTS.md` | `348bc7bc78fb1926c5a752a12e9907afc4df51816e9909836eaec37e3ab47ac0` |
| `design/PSEUDOCODE.md` | `1b570566296598276929c38b17c62dfb07a01a2c07ac9bb2cf566eae49145a90` |
| `design/FLOWCHART.md` | `66ddfd6a6aa37aedd200da13dd7e756822826438ab6c64c1e0b556bc565826aa` |
| `design/CONSISTENCY.md` | `1bbe292371564c2639a4155ca07f744f231519cb2ab5978ceccd4d798d540f02` |
| `design/EXPECTED_RESULTS.md` | `4538cdd44dbce821d983b378ecc26fdfad8fb7f71d6e6cc54efe2ef0b8d205ad` |

## Implementation suite

Command:

```
python -m unittest -v project01_ordered_units.tests.test_project01
```

Exit code: 0.  
Expected: the fixed results in `design/EXPECTED_RESULTS.md`, including 255 compositions, 20 equal partitions, round-trips, refinement direction, Boolean join and meet, the equal-partition join, the equal-partition meet identity, rejection of invalid construction, omitted `N` distinct from a supplied invalid `N`, malformed binary operands, input preservation, immutability, rejection of an `int` subclass, rejection of the comparison-override counterexample, rejection of a tuple subclass as stored cuts, and rejection of a `Chain` subclass.  
Observed: 37 tests, all ok, in 0.412 seconds. The log is `TEST_RUN.txt`.  
Failures in this run: none.  
Skips: none inside the suite.

Assignment 04A kept two earlier failures. Before `exact_integer` required type `int`, the subclass test was run alone. `exact_integer` returned true for a subclass of `int`. Exit code 1. That log is `SUBCLASS_REJECTION_BEFORE.txt`. Before stored cuts required type `tuple` and a chain record required type `Chain`, four boundary tests were run. The comparison-override counterexample was already rejected. A tuple subclass was accepted as `Chain(N=4, cuts=(0,))`, a forged tuple subclass produced block lengths `(4,)` and refinement `True`, and a `Chain` subclass produced a block of length 0. Exit code 1, six failures. That log is `RECORD_BOUNDARY_BEFORE.txt`. The correction is those three type checks. Caller collections are still copied once. The mathematical algorithms were not rewritten. The complete suite above is the run after that correction.

The oracle module does not import the core. The component's mask order is checked against the published `N = 4` order and against bit 0 meaning cut 1. Set equality, not listing order, is the requirement against the composition oracle.

| `N` | Compositions | `τ(N)` | Observed |
|---|---|---|---|
| 1 | 1 | 1 | match |
| 2 | 2 | 2 | match |
| 3 | 4 | 2 | match |
| 4 | 8 | 3 | match |
| 5 | 16 | 2 | match |
| 6 | 32 | 4 | match |
| 7 | 64 | 2 | match |
| 8 | 128 | 4 | match |
| Sum | 255 | 20 | match |

Composition listing SHA-256 `de09f5f9341c9b138a5732d54b77bd9bfd24be93a122aa06d63c91855c4188ad`.  
Equal-partition listing SHA-256 `f00a9f6de1db98852416d0b99c7c69802d3e9b5089ea31aac90f6ac57a633704`.  
Both were recomputed by the oracle and matched the lines in `EXPECTED_RESULTS.md`.

Boolean cut-set pairs for `N = 1` through `8`: 21,845, each join and meet compared with union and intersection.  
Ordered divisor pairs for `N = 1` through `30`: 509. Inclusion, the lcm meet, and the gcd block count all matched.  
`partition_count(60) = 2^59`.

## Demonstration

Command:

```
python -m project01_ordered_units.demo
```

Exit code: 0.  
Expected: the `N = 4` table and the `[12]` joins in `EXPECTED_RESULTS.md`.  
Observed: those rows. The log is `DEMO_RUN.txt`.  
This demonstration is not a command-line program. It has no options.

## Preserved independent script

Command:

```
python review/independent_check.py CHATGPT_REVIEW.zip
```

That command is the run recorded above. The same bytes are now `independent_check.py` in this evidence directory, SHA-256 `497884fa039b9fe17640254fb7b43b312f25a56915c5f8522d0fb37a8765a915`. Current checks use that tracked file. This script does not import `project01_ordered_units`. It reads `EXPECTED_RESULTS.md` from the zip and rebuilds the listings, the divisor pairs, and the Boolean pairs on its own.

It was run on the final design archive before this handover was built:

- Archive SHA-256 `a1d474795429b8c0a83669b453458d0155828fd08910ac1284983daabce89ba4`
- Size 76,862 bytes
- Exit code 0

Observed output, also stored in `INDEPENDENT_CHECK.txt`:

```
255 de09f5f9341c9b138a5732d54b77bd9bfd24be93a122aa06d63c91855c4188ad
20 f00a9f6de1db98852416d0b99c7c69802d3e9b5089ea31aac90f6ac57a633704
3.15.2 (tags/v3.15.2:5e58eaa, Oct 25 2026, 17:27:03) [MSC v.1951 64 bit (AMD64)] pairs 509 Boolean pairs 21845
```

The handover archive contains the same `EXPECTED_RESULTS.md` bytes. Assignment 04A does not change that file. The script was run on this handover archive after the archive was built. Exit code 0. The output is the three lines above, also stored in `INDEPENDENT_CHECK.txt`. A pass of this script is not a pass of the implementation suite.

## Not run at the Assignment 04A handover

These items were open when that archive was built. Assignment 05 records ChatGPT's review of the correction and the Author's acceptance. The extended script remained absent.

- ChatGPT's review of the Assignment 04A correction. Closed by the acceptance in the completion record.
- ChatGPT's additional check for `N = 1` through `9` (511 chains and 87,381 ordered pairs). That script is not in this repository and was not rerun here.
- The Author's acceptance of the implementation. Closed by the Author's acceptance on 2026-12-17.
- A rerun pinned to a git commit. No commit existed at the Assignment 04A handover. The published commit is recorded below.
- `all_segmented_chains` for any `N` above 8. `partition_count` was checked at `N = 60` without building the set.
- Tests or source from the original Mathematical Machine.
- PROJECT-02.
- Executable or command-line packaging.

The subclass failure is kept in `SUBCLASS_REJECTION_BEFORE.txt`. The tuple and chain-record failure is kept in `RECORD_BOUNDARY_BEFORE.txt`. No mathematical failure was set aside. The checks above are the ones that were run.

## Assignment 05 acceptance rerun

Command:

```
python -m unittest -v project01_ordered_units.tests.test_project01
```

Environment: the same CPython 3.15.2 recorded in `ENVIRONMENT.txt`.  
Exit code: 0.  
Observed: 37 tests, all ok, in 0.442 seconds. The log is `ACCEPTANCE_SUITE.txt`.  
Failures: none.  
Skips: none.

`core.py` and the five design documents were not edited. Their SHA-256 values are in `ACCEPTED_FINGERPRINTS.txt`, and they match the accepted archive `6d23fba4102096825735758522f6d7668809a9103a63e33e3038d8cf9c78b8af`.

ChatGPT reported a Linux CPython 3.13.5 run of the same suite: 37/37 in 0.533 seconds, plus the preserved script's 255, 20, 509, and 21,845 counts, 511 extended chains, 87,381 extended pairs, and 3 subclass checks. The local suite agrees on 37/37.

## Extended check

The supplied archive's two files are `extended_check.py` and `REVIEW_RESULTS.txt`. Command:

```
python project01_ordered_units/evidence/extended_check.py
```

`PYTHONPATH` was the repository root. Interpreter: CPython 3.15.2.  
Exit code: 0. Elapsed time: 1.011 seconds.  
Observed:

```
chains 511 pairs 87381
3 targeted boundary rejections passed
```

Failures: none. Skips: none. The log is `EXTENDED_CHECK_RUN.txt`. The narrative is `EXTENDED_CHECK.md`. ChatGPT's Linux note reports the same two lines. `core.py` remained the accepted digest.

## Not run in Assignment 05

- A commit-pinned rerun. No commit existed during Assignment 05. Section "Publication reproducibility" records the later commit.
- The demonstration was not required again by this assignment and was not rerun. Its earlier exit code 0 remains `DEMO_RUN.txt`.
- PROJECT-02, an executable, and a command-line program.
- `all_segmented_chains` for any `N` above 9. The extended script covers `N = 1` through `9`.

## Publication reproducibility

Commit `8929d52f3692a9f23b22ecc32fa18d39d8fdd529` was checked by building a directory from its blobs and from `git archive`. Neither directory contains `review/`.

Raw blobs, which are the LF objects in the commit: 37 tests, 34 passed, 1 failure, 2 errors. `test_approved_design_bytes` observed `3a5cdfbc59e0bf1b0355acf83035875629f9ee32ff9754523972a3ec0ad0d141` for `REQUIREMENTS.md` and required the accepted CRLF digest `348bc7bc78fb1926c5a752a12e9907afc4df51816e9909836eaec37e3ab47ac0`. The flowchart and independent-script tests raised `FileNotFoundError` for the gitignored paths.

`git archive` on this Windows checkout, where `core.autocrlf` is true, smudged LF files to CRLF. The same three tests failed. `FLOWCHART.md` was observed as `e782a87b96ed5dc8c31e00cadb8f74c7fef4d032a911167536223b74fba6ba68` instead of the supplied LF digest. That CRLF string is rejected by the corrected check.

The corrected suite accepts only the accepted working-tree digest or the published blob digest, and it requires the CRLF-to-LF relation when they differ. It reads `PUBLISHED_FINGERPRINTS.txt` and `independent_check.py` from this directory. `.gitattributes` proposes LF checkout. The correction is not part of the published commit. `core.py` and the five design documents were not edited for it.
