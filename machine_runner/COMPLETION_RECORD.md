# INFRA-02 completion record

**Status: accepted and published.** A passing test is not a proof. The Author approved the path-policy amendment and authorized Assignment 11 on 2026-12-17. ChatGPT gave independent technical acceptance on 2026-12-17. The Author accepted the implementation the same day and authorized its publication. RUN-01 and RUN-02 are closed. The publication commit adds this component, and its parent is `c7d63887af2b6ad21c2684f767e96224d0cd72c5`. This record does not authorize INFRA-03, a sorter, a command-line program, an executable, or PROJECT-02.

## 1. Identity

- Component: INFRA-02 process runner
- Interface version: `1` of this repository. This is not artifact `interface_version` `1.0.0` and not the exchange wire `format_version` `1.0.0`
- Directory: `machine_runner/`
- Date of this record: 2026-12-17

## 2. What was implemented

`core.py`, `paths.py`, and `process.py` follow the frozen `design/PSEUDOCODE.md` and `design/FLOWCHART.md`, including the Assignment 10A, 10B, and 11 notes. The map is `TRACEABILITY.md`. The Python names are `INTERFACE.md`.

The component checks a caller manifest, prepares one fresh working directory, runs one artifact process without a shell, seals the result, and publishes only a ledger row whose twenty-three comparisons match. It does not interpret a mathematical payload. The exact exchange is imported and was not modified.

## 3. Approved design

The five design documents were fingerprinted before this implementation and were not revised to match the program. The same digests match after it:

| File | Bytes | SHA-256 |
|---|---|---|
| `REQUIREMENTS.md` | 32666 | `504d77bcb22aaba64e0f41192af0b65b53663ceb84c2b3164911789adc9e6770` |
| `PSEUDOCODE.md` | 24166 | `91eea594b43fcac7030fa37f1e3ddc249a5241a93fa3643073b6c8dc3bebf4ae` |
| `FLOWCHART.md` | 7206 | `d1bb27a50fa912060dc6f65e0a42f654e03620d9fd316e568471c2fdd2f5ee37` |
| `CONSISTENCY.md` | 19223 | `5377f0c6f1c02ccea139ee0a0bca5902d22c7ef260657a742567d93b9939dfc2` |
| `EXPECTED_RESULTS.md` | 21695 | `b606a1cc8a789934eb5661b5faa8dc7fd198f2dc090d9f1dea8146c82dde4b80` |

The copy is `evidence/DESIGN_FINGERPRINTS.txt`. ChatGPT's original flowchart prefix and consistency prefix are unchanged.

The ten statuses, the twenty-three publication comparisons, the HMAC construction, and the existing verification vectors were not changed.

## 4. Interface

- Inputs: a call record, input bytes, a timeout, the call digest, and, for publication, a sealed result, offered bytes, a destination, and the expected invocation.
- Outputs: a prepared record, a sealed result, findings, error-document evidence, and a publication record of exactly twenty-three rows.
- Invariants: one execute attempt for one sealed invocation; only `ok` is publishable; the destination is unchanged unless replacement has been performed.
- Malformed caller input: `CallerFault` before a run identifier is allocated.
- A well-formed refusal: a sealed status other than `ok`, or a publication that is not accepted. Those are results, not caller faults.
- Files: `core.py`, `paths.py`, `process.py`, `__init__.py`.

## 5. Checks

The expected seals and both publication transcripts are in `design/EXPECTED_RESULTS.md`. The suite compares the program with those bytes. The program is not the oracle.

On 2026-12-17, CPython 3.15.2, Windows, from the repository root, using the project virtual environment:

- `python -m unittest machine_exchange.tests.test_exchange` — 37 tests in 4.080 seconds, OK. Failures: 0. Skips: 0. The process elapsed 4.374 seconds.
- `python -m machine_exchange.demo` — exit 0. The process elapsed 0.116 seconds.
- `python -m unittest project01_ordered_units.tests.test_project01` — 38 tests in 0.651 seconds, OK. Failures: 0. Skips: 0. The process elapsed 0.908 seconds.
- `python -m project01_ordered_units.demo` — exit 0. The process elapsed 0.122 seconds.
- `python project01_ordered_units/evidence/extended_check.py` — exit 0. Chains 511, pairs 87,381, and three targeted boundary rejections passed. The process elapsed 1.459 seconds.
- The two protected suites together are 75 tests, 0 failures, 0 skips.
- `python -m unittest machine_runner.tests.test_runner` — 30 tests in 2.636 seconds, OK, 3 skipped, 0 failed. `ResourceWarning` was treated as an error on this rerun. The three skips are recorded below and are not passes.
- `python -m machine_runner.demo` — exit 0. Status `ok`, exit code 0, output SHA-256 `35316971acceffa1cf244297a91affd5d30eccb31a46c4a959b7674dd41dda46`, publication accepted, 23 rows. The process elapsed 0.854 seconds.

`project01_ordered_units/` and `machine_exchange/` have an empty diff. HEAD remains `c7d63887af2b6ad21c2684f767e96224d0cd72c5`.

The child-process cases that ran on this Windows host are: a successful exit, exits 1 and 2 with accepted error documents, exit 9, missing output, invalid output, a success-schema document rejected as error evidence, a defined non-existence accepted as `ok`, extra provenance refused, timeout with the exit code omitted, stdout and stderr past the capture cap, a grandchild that was not alive after cleanup, input changed and input removed after exit, a pre-existing output left unchanged, a manifest byte changed after prepare, a hard-linked output, a hard-linked manifest, publication of the verified snapshot, an offered-byte mismatch, destination protection for the root, the artifact directory, the work directory, and the manifest, a cross-instance ledger refusal, and a forged seal.

### Corrections before this record

- The test child does not create a symbolic link. The compiler on this host did not provide `CreateSymbolicLinkA`. That case is a skip.
- Rewriting the executable image after a run met a Windows lock. The artifact-change test flips one manifest byte and restores it.
- A hard-linked manifest left the same file with more than one link when a later test rewrote that path. The test setup removes the manifest path before writing a new file.
- Several test reads left files open. Those reads were closed. The runner suite was then rerun with resource warnings as errors and passed. No production behavior was changed for that warning.

### Skips, not passes

- `fifo input was not executed; mkfifo is not available`
- `Linux signal termination was not executed on Windows`
- `symlink and junction refusal was not executed; creating a symbolic link failed`

### Checks not run at the Assignment 11 seal

- The Linux `setpgid` failure path was not forced.
- A Windows job-assignment failure was not forced.
- A publication read-back mismatch after replacement was not forced. An offered-byte mismatch was executed.
- `decide_status` covers a signal and a timeout as a mapping. It is not a live Linux signal.
- A second interpreter was not run. A Linux host was not run. The live Git remote was not queried.
- The sealed-archive witness check and the sealed-archive independent listing of that handover read the archive that contains this file. They are reported with the handover.

Assignment 11A, in section 8, is the later record of the Linux run and of the three failure branches.

## 6. Limits

- This component does not claim a proof, a sandbox, or control of a descendant that leaves the process group or breaks away from the job.
- A change to a file between the check and the use remains the disclosed limit of the design.
- The HMAC key of a live runner is not supplied by the caller. `seal_record` accepts a key so the fixed vectors can be checked. Those vectors are not a live runner key.
- The success registry is not part of the seal. Error documents use only `machine-exchange.error` `1.0.0`.
- Dependencies: the Python standard library, and the accepted INFRA-01 exact exchange at interface version `1`. The test child is compiled by `gcc` into a temporary directory. It is not a packaged executable of this repository.

## 7. Review

- Independent review of Assignment 11 withheld acceptance. Assignment 11A is the correction.
- Author's decision at that seal: the path amendment and the implementation were authorized. Acceptance was still open.
- Section 9 registers the acceptance that followed.

## 8. Assignment 11A

A passing test is not a proof. The Linux failure was investigated on this host before the correction.

The isolated descendant test passed here under CPython 3.14.4 before the change. A separate observation of the same process-group sequence showed why that pass is not confirmation:

- After the primary was reaped, the grandchild was still executing (`S`), in the primary's process group, and its parent was not the runner.
- `killpg` of `SIGKILL` succeeded.
- `waitpid` on that group then raised `ChildProcessError`. The grandchild had been terminated and was a zombie (`Z`).
- The zombie disappeared only when its parent reaped it.

`ChildProcessError` means this process has no child in the group to reap. It does not prove that every member has terminated, and it does not prove that a zombie has been reaped. `os.kill(pid, 0)` is true for a zombie, so the test oracle treats a zombie as still present. That oracle was kept.

Confirmed cleanup now waits until `killpg(pgid, 0)` reports that the group has no member, or until 5,000 milliseconds pass, or until the query fails. A remaining member, or an answer the operating system does not give, is `cleanup-incomplete`.

`os.fork` while another thread existed emitted `DeprecationWarning: This process is multi-threaded, use of fork() may lead to deadlocks in the child.` `subprocess.Popen(..., process_group=0)` did not. It puts the child in a new process group before `exec`, in the standard library's C path, and the parent still calls `setpgid`. An exec or `setpgid` failure is raised to the parent and is `start-failed`. The five frozen design documents were not edited.

On 2026-12-17, after the correction:

- Linux, CPython 3.14.4, GCC 15.2.0: `python -W error::DeprecationWarning -m unittest machine_runner.tests.test_runner` — 30 tests in 0.728 seconds, OK. Failures: 0. Skips: 0. Fifo input, Linux signal termination, and symlink refusal ran and passed. This is not CPython 3.13.5.
- Windows, CPython 3.15.2: the same runner command with `ResourceWarning` treated as an error — 30 tests in 2.208 seconds, OK, 3 skipped, 0 failed. The skips remain fifo input, Linux signal termination, and symlink creation.
- Windows protected tests: exchange 37 in 4.270 seconds, PROJECT-01 38 in 0.618 seconds, both demonstrations, and extended verification of 511 chains, 87,381 pairs, and three boundary rejections. All exited 0.
- Linux protected tests: the exchange and PROJECT-01 suites together, 75 tests in 4.377 seconds, OK.
- The runner demonstration on Windows exited 0 with status `ok`.

The three failure branches were then exercised. A passing test is still not a proof. The five frozen design documents were not edited. No design contradiction was found.

- Linux process-group establishment is live operating-system verification. A direct `Popen` with `process_group` set to another session leader raised `PermissionError`, errno `EPERM`. That leader's process group and session were its own pid. The test points the production `process_group=0` argument at such a leader and calls the real `Popen`. It does not raise the exception. `_run_posix` handles that `OSError` as `start-failed`. The fixture marker is absent, so `exec` did not happen. On Windows the test is skipped and is not a pass.
- Windows job assignment is simulated injection. A live nested-job refusal is not a reliable control on this Windows 10 host. The test forces `AssignProcessToJobObject` to return false. The production branch then calls `TerminateProcess` and does not call `ResumeThread`. The suspended process is not alive afterward, and the fixture marker is absent. On Linux the test is skipped and is not a pass.
- Publication read-back is simulated injection. After the real `os.replace`, the test writes different bytes. It is not a live concurrent writer. Publication is refused, `destination_unchanged` is false, the finding is `publication-evidence`, and all 23 rows still match. The destination keeps the changed bytes. An offered-byte mismatch remains a separate check, and that destination stays unchanged.

On 2026-12-17, after those tests:

- Linux, CPython 3.14.4, GCC 15.2.0: `python -W error::DeprecationWarning -m unittest machine_runner.tests.test_runner` — 33 tests in 1.117 seconds, process elapsed 1.582 seconds, OK. Failures: 0. Skips: 1. The skip is the simulated Windows job-assignment injection, which did not run. Fifo input, Linux signal termination, symlink refusal, the live process-group refusal, and the simulated publication read-back ran and passed. This is not CPython 3.13.5.
- Windows, CPython 3.15.2: the same runner command with `ResourceWarning` treated as an error — 33 tests in 2.969 seconds, process elapsed 3.265 seconds, OK, 4 skipped, 0 failed. The skips are fifo input, Linux signal termination, symlink creation, and the live Linux process-group refusal. The simulated job-assignment failure and the simulated publication read-back ran and passed.
- Windows protected tests: exchange 37 in 6.129 seconds, process elapsed 6.400 seconds; PROJECT-01 38 in 0.824 seconds, process elapsed 1.137 seconds; both demonstrations; extended verification, process elapsed 1.291 seconds, 511 chains, 87,381 pairs, and three boundary rejections. All exited 0. The runner demonstration exited 0 with status `ok` and output SHA-256 `35316971acceffa1cf244297a91affd5d30eccb31a46c4a959b7674dd41dda46`.
- Linux protected tests, same interpreter: exchange 37 in 5.698 seconds, PROJECT-01 38 in 0.880 seconds, both demonstrations, and the runner demonstration with the same output digest. All exited 0. The first extended-check invocation on the system interpreter failed with `ModuleNotFoundError` because that interpreter does not have the package installed. The documented command, with `PYTHONPATH` set to the repository root, then exited 0 in 1.105 seconds: 511 chains, 87,381 pairs, and three boundary rejections. That first failure was the invocation, not a mathematical result.

On this host, CPython 3.13.5 was not run, and the live Git remote was not queried. The sealed-archive witness check and the sealed-archive independent listing of that handover read the archive that contains this file. They are reported with the handover.

## 9. Assignment 12

ChatGPT gave independent technical acceptance on 2026-12-17 of the archive with 318 entries, 895,244 bytes, and SHA-256 `829b791c67aec373e98aed6c4a815626fd8001b6b2778aeab15597b6275a0c83`. The Author accepted the implementation the same day and authorized this publication. RUN-01 and RUN-02 are closed. The publication commit adds this component, and its parent is `c7d63887af2b6ad21c2684f767e96224d0cd72c5`. The commit SHA is reported with the handover. A file in this commit does not contain that commit's own SHA.

ChatGPT's independent execution was CPython 3.13.5 on Linux with GCC 14.2.0. PROJECT-01 was 38/38, INFRA-01 was 37/37, and INFRA-02 was 32 passed with one Windows-specific skip. The combined run was 108 tests, 107 passed, zero failures, and one skip. The three demonstrations, the extended verification, and both reference scripts passed. Native Windows execution was not independently repeated. The Windows job-assignment injection remains the evidence in section 8.

The five frozen design documents are unchanged. `evidence/DESIGN_FINGERPRINTS.txt` keeps their accepted digests. `evidence/ACCEPTED_FINGERPRINTS.txt` records the accepted implementation bytes. `evidence/PUBLISHED_FINGERPRINTS.txt` records the working-tree digest and the Git blob digest. Where those differ, the blob is the working-tree byte string with each CRLF reduced to LF. The fingerprint test accepts either byte string. It does not accept any other change.

This component is not a security sandbox. A passing test is not a proof. This record does not authorize INFRA-03, a sorter, a command-line program, an executable, or PROJECT-02.
