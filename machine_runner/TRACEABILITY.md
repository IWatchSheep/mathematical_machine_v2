# INFRA-02 traceability

**Status: reading aid for the implementation.** The frozen specification is [`design/FLOWCHART.md`](design/FLOWCHART.md), [`design/PSEUDOCODE.md`](design/PSEUDOCODE.md), and [`design/REQUIREMENTS.md`](design/REQUIREMENTS.md). Those files were not rewritten after the fingerprints in [`evidence/DESIGN_FINGERPRINTS.txt`](evidence/DESIGN_FINGERPRINTS.txt). This file is not a second specification.

`FLOWCHART.md` begins with ChatGPT's original diagrams. The Assignment 10A, 10B, and 11 notes follow those diagrams. The tables below name the Python that follows them.

## Original execution diagram

| Node | Chart | Python |
|---|---|---|
| A | Trusted call, component, and job | `call_record`, then `Runner.prepare` |
| B | Approved path, version, and manifest digest | `Runner._verify` before a seal |
| C | Entire artifact inventory and every SHA-256 | `_list_tree`, then `_hash_file` for an ordinary file |
| D | Missing, changed, extra, or unsafe path | the finding rows in `_verify`. Any finding returns `Prepared.invocation is None` |
| E | Bind invocation identity and input hashes | `seal_record` with domain `invocation` |
| F | Refuse and record failure | findings stored by `prepare` or `_finish`. No publication |
| G | Fresh working directory | `approved_root + "/" + run_id`, then `os.mkdir` |
| H | Output absent before launch | `execute` checks `output.json` and `output.json.partial` before `run_process` |
| I | Launch the artifact as a separate process | `run_process`. No shell |
| J | Timeout, killed, or abnormal exit | `decide_status` |
| K | Reliability failure; trust no output | `_finish` without a snapshot |
| L | Exit code | `decide_status`, then the exit 2, exit 1, and exit 0 branches in `execute` |
| M | Handled failure and error evidence | the error registry inside `execute`. Evidence is stored and is not a success document |
| N | Fresh completed output | ordinary `output.json.partial`, and no `output.json` the runner did not write |
| O | Schema, exactness, and provenance | `decode_document` on the caller success registry |
| P | Valid and bound to the invocation | the provenance comparison in `execute` |
| Q | Verified bytes, digest, and sealed result | `_finish` with status `ok` |

## Original publication diagram

| Node | Chart | Python |
|---|---|---|
| A | Result, expected invocation, and destination | `Runner.publish` |
| B | Seal, ledger, and invocation | `_same_member` against this instance |
| C | Verification and recording complete | rows 14 through 17 inside `comparison_rows` |
| D | Output digest and all 23 columns | `comparison_rows` |
| E | Safe destination and no links | `_protected`, then `open_ordinary` |
| F | Refuse without changing the destination | `_publication` with `destination_unchanged` true |
| G | Unique same-directory temporary file | `create_exclusive` on `.<run_id>.publish-partial` |
| H | Replace the destination | `os.replace` |
| I | Publication evidence | `Publication`, including the CSV |

## Assignment 10A — ten outcomes

| Gate | Python |
|---|---|
| Caller fault before allocation | `CallerFault` from `call_record`, `Runner.__init__`, and the checks at the start of `prepare` |
| Artifact refusal | `_verify` during `prepare`, and again at the start of `execute` |
| Stale output before launch | the work-directory and pre-launch file checks in `execute` |
| Start failure | `run_process` when containment or process creation fails. A failed exec is `start-failed` |
| Timeout | `decide_status` when `timed_out` is set. The exit code is omitted |
| Abnormal termination | `decide_status` for a signal, an exit outside `{0, 1, 2}`, or incomplete cleanup |
| Input error | exit 2 and an accepted `machine-exchange.error` `1.0.0` document |
| Internal error | exit 1. A missing file and an accepted error document are both this status. Evidence is kept only for the accepted document |
| Missing output | exit 0 and no partial file |
| Invalid output | every other exit 0 or exit 2 file failure, including a changed input after exit |
| OK | rename of the partial file, then `_finish` with the snapshot |

## Assignment 10B — operational checks

| Check | Python |
|---|---|
| Post-execution input rehash | `execute`, after cleanup and before the partial file is read. A difference is `invalid-output` and `input-changed` |
| Concurrent stream drain | `_drain` in `process.py`. Bytes after 1,048,576 are discarded. The wait deadline is not extended |
| Suspended Windows job assignment | `_run_windows`: create suspended, assign, drain, then `ResumeThread` |
| Linux process group before exec | `_run_posix`: `subprocess.Popen(..., process_group=0)` performs `setpgid(0, 0)` before `exec`, then the parent calls `setpgid` |
| Descendant cleanup after every termination | `_posix_cleanup` confirms the group is empty. `waitpid` `ChildProcessError` is not that confirmation. The Windows job poll includes exit 0 |
| Linux signal omits the exit code | `decide_status` when `signaled` is set and the wait did not time out |
| Cleanup incomplete before output is trusted | `decide_status` returns `abnormal-termination` before `execute` reads a file. On the timeout path the status stays `timeout` |
| Ledger membership before the 23 rows | `publish` computes the rows, then returns `ledger-mismatch` without writing when membership fails |
| Segment containment of the sibling manifest | `inside_root` for the manifest file. `directory_allowed` for its parent |
| Ordinary file before every open | `open_ordinary` and `read_ordinary` |

## Assignment 11 — path amendment

| Rule | Python |
|---|---|
| Manifest parent may be a root | `directory_allowed` |
| Manifest file and publication destination stay strictly inside | `inside_root` |
| Same segment grammar for relative and absolute paths | `segment_ok`, used by `lexical_relative` and `lexical_absolute` |
| No backslash rewrite and no short-name resolution | `lexical_absolute` returns `None` when a path contains `\` or `~` |
| Filesystem identity, or refuse | `file_identity`. `UNKNOWN` is a refusal. An absent path has no identity |
| Windows identity without following a reparse point | `_windows_identity` |
| Linux identity without following a link | `os.lstat` device and inode in `_query_identity` |

`decide_status` is the pure mapping used by `execute`. It is not a substitute for a live signal. The live signal path is `_run_posix`.

## Assignment 11A — failure branches

| Branch | Python | How the test reaches it |
|---|---|---|
| Linux process group cannot be established | `_run_posix` `except OSError` around `Popen` | Live operating-system verification. The test points `process_group` at another session. The kernel returns `EPERM` before `exec`. The test does not raise that exception |
| Windows job assignment fails | `_run_windows` when `AssignProcessToJobObject` is false: `TerminateProcess`, no `ResumeThread` | Simulated injection. A live nested-job refusal is not a reliable control on this Windows 10 host. The false return is injected. The termination branch is the production branch |
| Publication read-back differs after replacement | `publish` after `os.replace`, `read_ordinary` against the snapshot | Simulated injection. The test changes the destination bytes after the real `os.replace`. It is not a live concurrent writer. `destination_unchanged` is false. The 23 rows stay matches |
