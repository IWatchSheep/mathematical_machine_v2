# Verification procedure

**Status: procedure.** The checks below are the acceptance checks named in the active plan. Their expected values are fixed in `project01_ordered_units/design/EXPECTED_RESULTS.md`. The PROJECT-01 suite is `project01_ordered_units/tests/`. A check that has not been run is not a pass. ChatGPT and the Author accepted the mathematical core on 2026-12-17. A passing test remains not a proof.

Original README §B applies to every review archive, including documentation-only revisions: verify archive integrity, run the independent regression testing that the stage requires, and record the environment, commands, passes, failures, skips, and incomplete checks. Required verification that is incomplete blocks final acceptance. The PROJECT-01 implementation suite has been run. The result is in `project01_ordered_units/evidence/VERIFICATION_RECORD.md`. The acceptance rerun is `project01_ordered_units/evidence/ACCEPTANCE_SUITE.txt`. ChatGPT's independent mathematical check is review evidence. It is not a module of the component. A pass of that check is one part of the review. The Author's acceptance is recorded in the completion record.

## What acceptance requires

For each component, before it is called complete:

- The source that was reviewed is the source that was run.
- Expected results come from a second construction, not from calling the same function twice.
- The record names the interpreter, the command, the expected result, the actual result, and every failure.
- Small exhaustive cases are used where the active plan asks for them.
- Counterexamples required by the plan are present and are well-formed mathematical results, not crashes.
- Limitations are written down.
- ChatGPT reviews the source and the evidence. The Author accepts the component.
- The implementation is compared with the approved pseudocode and flowchart. A deviation fails acceptance even when a numerical check passes.
- Required verification that was not done blocks acceptance.

A passing test does not prove an untested empirical claim about music, emotion, or narrative, and it does not prove a general theorem beyond the finite cases that were checked. The finite counts for PROJECT-01 are mathematical statements about every positive integer `N`. Exhaustive checks for `N = 1 .. 8` support the implementation. They are not, by themselves, the proof. The proof remains the one given in the study.

## Record each run

Each evidence note records:

- project id and interface version;
- date;
- interpreter and version (`sys.version`);
- the exact command;
- the working directory;
- expected result;
- actual result;
- failures, skips, and checks that were not run;
- the git commit, once a commit exists. Until then, the SHA-256 of the files that were present.

Failed runs are kept. They are not replaced by a later success without leaving the failure in the record.

## PROJECT-01 checks

These checks are specified in the design. The Author approved that design on 2026-12-17. The suite that runs them is `project01_ordered_units/tests/`. The recorded run is `project01_ordered_units/evidence/VERIFICATION_RECORD.md`.

These are the checks in the active plan's PROJECT-01 row.

1. For each `N` from 1 through 8, enumerate every subset of `{1, ..., N-1}` on one side, and enumerate every composition of `N` on the other by a generator that does not consult cut subsets. Compare the two sets through the cut-set bijection. The counts are `2^(N-1)` on both sides, and every pair round-trips.
2. For each such `N`, list every equal partition and compare it with the positive divisors of `N`. The count is `tau(N)`. Each block length divides `N`, the parts are equal and positive, and they sum to `N`.
3. `N = 1` yields exactly one segmented chain: empty cut set, composition `(1)`.
4. Unequal compositions in that range are accepted and are not classified as equal.
5. Reject non-positive `N`, cuts outside `1 .. N-1`, and malformed compositions, including an empty composition. Record each rejected class separately from a mathematical result.
6. Check the refinement relation on the same range, including pairs where neither chain refines the other, and pairs whose chain sizes differ.
7. Check Boolean union and intersection on arbitrary cut sets of equal `N`, and check the equal-partition join only on pairs of equal partitions of equal `N`, against the divisor rule in the mathematical reference. Keep those operations distinct in the assertions. An unequal chain is outside the equal-partition join.

The cut-subset side lists the subsets of `{1, ..., N-1}`.

The independent composition side does not start from those subsets. It generates ordered positive integer compositions directly. For `n = 0` the recurrence has one sequence, the empty sequence, and that sequence is only the base of the recurrence. For `n ≥ 1`, the compositions are `(c)` followed by a composition of `n - c`, for each first part `c` from 1 through `n`. The component under test is not imported. An empty sequence is not a composition of any `n ≥ 1`.

The independent divisor side tests `d` from 1 through `N` by exact division. It does not filter the composition list to discover the divisors.

## Setup-phase reading check

An early throwaway session built compositions from cut subsets. That construction is not the independent oracle above.

On 2026-12-16 a second throwaway session used the direct recurrence, imported no project module, and wrote no file. For each `N` from 1 through 8 the composition count was `2^(N-1)`, no empty sequence appeared, every part was a positive integer, the parts summed to `N`, and each positive divisor's equal composition was in the list. The session printed `ALL_OK`. Counts: `N = 1` through `8` gave 1, 2, 4, 8, 16, 32, 64, and 128 compositions, and 1, 2, 2, 3, 2, 4, 2, and 4 divisors.

That session supports the corrected oracle. It is not a test suite, and it is not acceptance of an implementation.

## Review

The reviewer recomputes at least one small case by hand, reruns the recorded command when code exists, and compares both the mathematical claim and the observed output. Disagreement stops acceptance until it is explained in the record.

## Current procedure for a review archive

This is the procedure in use on 2026-12-27. It carries out the rules above for the whole repository.

1. Extract the files from Git objects into a separate folder, and check every file against its recorded SHA-256. For a proposal that is not committed, lay the exact bytes Git would store over that folder.
2. Run every suite there with the standard library only, no bytecode files, and `ResourceWarning` and `DeprecationWarning` as errors.
3. Run the complete test discovery. It may be split into parts that run at the same time only when the parts together equal the full discovery.
4. Run the four demonstrations, the PROJECT-01 extended check, the independent meta audit, and the independent review scripts.
5. Recheck the accepted executable, its manifest, the protected files, and the native evidence by size and SHA-256. The executable is not started.
6. Record the environment, the commands, passes, failures, skips, and the checks that were not run.

| Complete discovery at the accepted checkpoint | Tests | Passed | Skipped | Failed |
|---|---|---|---|---|
| Windows 11, CPython 3.15.2 | 474 | 460 | 14 | 0 |
| Linux, ChatGPT | 474 | 469 | 5 | 0 |

A skip is not a pass. A changed number needs an explanation. The regression does not run the approved executable. A native launch needs its own authorization.

## Environment checked for the setup, 2026-12-16

Checked on 2026-12-16 with the project virtual environment. This is the historical setup environment. Each later run records its own:

| Check | Result |
|---|---|
| `sys.version` | `3.15.2 (tags/v3.15.2:5e58eaa, Oct 25 2026, 17:27:03) [MSC v.1951 64 bit (AMD64)]` |
| `platform.platform()` | `Windows-10-10.0.19045-SP0` |
| `platform.machine()` | `AMD64` |
| `platform.python_implementation()` | `CPython` |
| `platform.python_compiler()` | `MSC v.1951 64 bit (AMD64)` |
| Windows `ver` | Microsoft Windows Version 10.0.19045.7943 |
| `pip list` | `pip` 26.2.2 only |

The virtual environment is `.venv` in this project, already created by the Author. No third-party mathematical library is installed. `pip` is present because the environment was created with it. It is not a dependency of the machine.

## Committed bytes

Commit `8929d52f3692a9f23b22ecc32fa18d39d8fdd529` stores text as LF. Thirty of its files were accepted on disk as CRLF. Thirteen were already LF, including `FLOWCHART.md`, `CONSISTENCY.md`, and `EXPECTED_RESULTS.md`. Both byte strings are recorded in `project01_ordered_units/evidence/PUBLISHED_FINGERPRINTS.txt`. The accepted working-tree digests remain in `ACCEPTED_FINGERPRINTS.txt` and `DESIGN_FINGERPRINTS.txt`.

A check of those files passes only when the bytes on disk are one of the two recorded strings. When the strings differ, each must be the other with CRLF reduced to LF. A third encoding, including a CRLF copy of the supplied LF flowchart, fails. The suite reads `project01_ordered_units/evidence/independent_check.py` and does not read `review/`. `.gitattributes` tells Git to store text as LF and to check it out as LF. Assignment 06A proposed it. It is not in commit `8929d52f3692a9f23b22ecc32fa18d39d8fdd529`. It is published in the next commit, `5840e1a9927460993178adb9d2cbfa02b7cfff4b`, and in every commit after it.

A fingerprint list describes the commit it was made for. How to read an older list is in [`PUBLICATION_STATUS.md`](PUBLICATION_STATUS.md).
