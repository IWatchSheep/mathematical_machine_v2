# PROJECT-01 completion record

**Status: mathematical core accepted and published.** A passing test is not a proof. The Author approved the design and authorized the implementation on 2026-12-17. ChatGPT gave independent technical acceptance of Assignment 04A and of the mathematical core on 2026-12-17. The Author accepted the mathematical core the same day. The published commit is `8929d52f3692a9f23b22ecc32fa18d39d8fdd529`. Assignment 06A proposes a verification correction. This record does not authorize that correction as a commit.

## 1. Identity

- Project id: PROJECT-01
- Interface version: `1` of this repository. This is not historical command-line 1.0.0 or 1.1.0
- Component directory: `project01_ordered_units/`
- Date of this record: 2026-12-17

## 2. Mathematics

- Governing sections: 06 §§1 and 8; 05 Definition 1.1, Bijection 2.1, Bijection 3.1, Definition 3.2, Proposition 3.3; 05a P2. Section C and F.2.3. Q4 for containers and exceptions.
- Definitions used: segmented chain, refinement, Boolean join, Boolean meet.
- Theorems the checks rely on: Bijection 2.1, Bijection 3.1, Proposition 3.3, and 05a P2. The finite checks do not replace those proofs.
- Assumptions required: `N` is an integer at least 1. Cuts lie in `1 .. N-1`. Compositions are ordered positive integers.
- Engineering decisions, each labeled: Python names; interface version `1`; absent block length stored as `None`; `OMITTED` distinguished by identity; `validated_chain` is the only successful `Chain` constructor; the three undefined-join codes; `merge_increasing` and `euclid` as the helpers named in the pseudocode; mask bit 0 means cut 1; ascending divisors. Assignment 04A: an exact integer has type `int`, stored cuts have type `tuple`, and a chain record has type `Chain`. Input collections may be subclasses and are copied once. That decision does not amend the design documents.
- Ambiguities left open: none in this core. The design closed the non-divisor absence and the single meet. No study sentence marked "I guess" was turned into a behavior.

## 3. Approved design

- Requirements extract: `design/REQUIREMENTS.md`
- Pseudocode, and the Author's design approval: `design/PSEUDOCODE.md`. Approved by the Author on 2026-12-17, together with the other four design documents
- Flowchart, and the README passages it was built from: `design/FLOWCHART.md`, ChatGPT's text, from 05 §§1–3 and 6, 05a P2, section C, and section F.3. The bytes were not changed
- Consistency comparison of README, pseudocode, and flowchart: `design/CONSISTENCY.md`
- Expected results fixed before the Python was written: `design/EXPECTED_RESULTS.md`. They were not revised to match the program
- Step-10 confirmation that the code follows that design: the implementer translated the pseudocode and followed flowchart nodes F1 through F4, as mapped in `TRACEABILITY.md`. This confirmation is not ChatGPT's independent comparison. That comparison is still open

Fingerprints recorded before implementation, and unchanged after it:

| File | SHA-256 |
|---|---|
| `REQUIREMENTS.md` | `348bc7bc78fb1926c5a752a12e9907afc4df51816e9909836eaec37e3ab47ac0` |
| `PSEUDOCODE.md` | `1b570566296598276929c38b17c62dfb07a01a2c07ac9bb2cf566eae49145a90` |
| `FLOWCHART.md` | `66ddfd6a6aa37aedd200da13dd7e756822826438ab6c64c1e0b556bc565826aa` |
| `CONSISTENCY.md` | `1bbe292371564c2639a4155ca07f744f231519cb2ab5978ceccd4d798d540f02` |
| `EXPECTED_RESULTS.md` | `4538cdd44dbce821d983b378ecc26fdfad8fb7f71d6e6cc54efe2ef0b8d205ad` |

## 4. Interface

- Inputs: positive integer `N` and a cut collection, or a positive composition, optionally with explicit `N`. Binary operations take two chains.
- Outputs: chain, blocks, composition, classification, equal partitions, counts, refinement, Boolean join, Boolean meet, equal-partition join.
- Invariants: those in `design/REQUIREMENTS.md` section 4.
- Malformed inputs and how they are reported: `TypeError` or `ValueError`, as in `design/REQUIREMENTS.md` section 5. Exception text is not the contract.
- Well-formed results that say "no" or "not equal": unequal classification; `NoEqualPartition`; `UndefinedEqualJoin`; refinement `False` for chains of equal `N`.
- Files that implement the interface: `core.py`, exported by `__init__.py`. The description is `INTERFACE.md`.

## 5. Checks

- Independent oracle: `tests/oracle.py`. It does not import `core.py`. It uses the composition recurrence, the length-and-sum enumeration, cut subsets, and exact division.
- Cases: every composition and every cut subset for `N = 1` through `8`; all 20 equal partitions; refinement; Boolean join and meet on all 21,845 ordered pairs in that range; the equal-partition join; the meet identity and the divisor lattice for all 509 ordered divisor pairs, `N = 1` through `30`; the worked `[12]` joins; omitted `N` against a supplied invalid `N`; forged and malformed operands; an `int` subclass rejected for `N`, a cut, a part, and a block length, including a forged record that carries one; the reported comparison-override counterexample `BadInt(0)`; a tuple subclass rejected as stored cuts, including a forged record; a `Chain` subclass rejected before a later read of `N`; input-container subclasses copied rather than stored; input preservation and immutability. `partition_count(60)` is `2^59`.
- Interpreter and version: CPython 3.15.2, 64-bit, Windows. The text is `evidence/ENVIRONMENT.txt`.
- Exact command, from the repository root:

```
python -m unittest -v project01_ordered_units.tests.test_project01
python -m project01_ordered_units.demo
python project01_ordered_units/evidence/independent_check.py CHATGPT_REVIEW.zip
```

- Expected results: the fixed tables, the two published listing digests, and the counts 255, 20, 509, and 21,845.
- Actual results: 37 tests, exit code 0, after the Assignment 04A correction. The log is `evidence/TEST_RUN.txt`. The demonstration exit code is 0. The log is `evidence/DEMO_RUN.txt`. The separate script printed the two published digests, 509 divisor pairs, and 21,845 Boolean pairs, and its exit code was 0. That log is `evidence/INDEPENDENT_CHECK.txt`.
- Failures kept in the record: two. Before `exact_integer` required type `int`, that check accepted a subclass of `int`. That single-test run exited 1. The log is `evidence/SUBCLASS_REJECTION_BEFORE.txt`. Before stored cuts required type `tuple` and a chain record required type `Chain`, the boundary run accepted `Chain(N=4, cuts=(0,))`, accepted a forged tuple subclass, and returned a block of length 0. That run exited 1. The log is `evidence/RECORD_BOUNDARY_BEFORE.txt`. Neither log was replaced by the later success. The reported `BadInt(0)` comparison override was already rejected by the integer-type check; the regression test reproduces that script.
- Acceptance rerun: `python -m unittest -v project01_ordered_units.tests.test_project01` on CPython 3.15.2. 37 tests, exit code 0, 0.442 seconds. The log is `evidence/ACCEPTANCE_SUITE.txt`. Failures: none. Skips: none.
- Extended check: `python project01_ordered_units/evidence/extended_check.py` on CPython 3.15.2, with `PYTHONPATH` set to the repository root. Exit code 0, 1.011 seconds. Observed `chains 511 pairs 87381` and `3 targeted boundary rejections passed`. The log is `evidence/EXTENDED_CHECK_RUN.txt`. The script and ChatGPT's result note are `evidence/extended_check.py` and `evidence/REVIEW_RESULTS.txt`. Failures: none. Skips: none.
- Checks not run at acceptance: a commit-pinned rerun, because no commit existed yet; `all_segmented_chains` for `N` above 9 was not added; any test imported from the original Mathematical Machine. The original machine was not run and was not copied. The extended script does build every chain for `N = 9`. The publication commit and the blob reconstruction are in section 8.

The preserved script does not import the component. Its pass is not this suite's pass.

## 6. Limits

- What this component does not claim: a proof of Bijection 2.1 or 3.1 beyond the study; a result for music, narrative, or the Riemann hypothesis; a command-line contract; PROJECT-02. The finite counts support the implementation. They are not a substitute for the proofs.
- Dependencies and their interface versions: none. The standard library only.

## 7. Review

- Independent technical acceptance: ChatGPT, 2026-12-17, of the archive with 69 entries, 139,352 bytes, and SHA-256 `6d23fba4102096825735758522f6d7668809a9103a63e33e3038d8cf9c78b8af`. Assignment 04A is accepted. The three input-validation corrections are accepted. The mathematical algorithms and the five design documents were unchanged in that review.
- ChatGPT's reported execution, CPython 3.13.5, Linux: 37/37 source tests in 0.533 seconds; demonstration passed; 255 compositions; 20 equal partitions; 509 divisor pairs; 21,845 Boolean pairs; both listing digests matched; 511 extended chain checks; 87,381 extended binary-operation pairs; 3 targeted subclass checks. Failures: zero. Skips: zero. The local extended run agrees on 511 chains, 87,381 pairs, and the three rejections. The record is `evidence/EXTENDED_CHECK.md`.
- Author's decision: the Author explicitly accepted the PROJECT-01 mathematical core on 2026-12-17, after ChatGPT's technical acceptance.
- Accepted fingerprints: `evidence/ACCEPTED_FINGERPRINTS.txt`. `core.py` and the five design documents are the accepted bytes.
- Published commit: `8929d52f3692a9f23b22ecc32fa18d39d8fdd529`. The file list is `docs/PUBLICATION_PROPOSAL.md`. A further commit is not authorized by this record.

## 8. Publication and reproducible checks

The Author authorized the first commit and the push. ChatGPT verified that commit from the supplied Git objects. A directory built only from those objects ran 37 tests: 34 passed, 1 failed, and 2 errored. The failure is `test_approved_design_bytes`. The errors are `test_flowchart_matches_the_supplied_text` and `test_independent_script_matches_the_supplied_text`. The demonstration and the extended check passed on that source: 511 chains, 87,381 pairs, and three boundary rejections.

The mathematics and `core.py` are unchanged. The five design documents are unchanged. Their accepted working-tree digests remain `evidence/ACCEPTED_FINGERPRINTS.txt` and `evidence/DESIGN_FINGERPRINTS.txt`. The published blob digests are `evidence/PUBLISHED_FINGERPRINTS.txt`. For 13 paths the two byte strings are equal. For 30 paths the blob is the accepted byte string with each CRLF reduced to LF.

Assignment 06A keeps both digests. A file matches only when its bytes are one of those two strings, and when the two strings differ they must be that CRLF reduction. The supplied flowchart remains the LF byte string `66ddfd6a6aa37aedd200da13dd7e756822826438ab6c64c1e0b556bc565826aa`. Converting that file to CRLF produces `e782a87b96ed5dc8c31e00cadb8f74c7fef4d032a911167536223b74fba6ba68`, which is not accepted. The supplied independent script is `evidence/independent_check.py`, SHA-256 `497884fa039b9fe17640254fb7b43b312f25a56915c5f8522d0fb37a8765a915`. The checks do not read `review/`.

Engineering decision: `.gitattributes` stores text as LF and checks it out as LF. That rule is not in commit `8929d52f3692a9f23b22ecc32fa18d39d8fdd529`. This correction is proposed. It is not a second commit.
