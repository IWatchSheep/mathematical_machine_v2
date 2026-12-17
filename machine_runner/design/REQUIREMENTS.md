# Process runner requirements

**Status: frozen for Assignment 11.** The Author approved the path-policy amendment and authorized implementation on 2026-12-17. The Assignment 10B text is preserved in [`previous/assignment-10b/`](previous/assignment-10b/). This file states what the process runner must do. No operation below was taken from an implementation. The fingerprints of the five frozen documents are recorded in `machine_runner/evidence/DESIGN_FINGERPRINTS.txt` after this text was finished. Those fingerprints are not written into this sentence.

The governing text is the original Mathematical Machine README, 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. The passages are quoted in [`../../reference/INFRA_02_GOVERNING_PASSAGES.md`](../../reference/INFRA_02_GOVERNING_PASSAGES.md). Where §G and §F differ, §G governs.

This component is supporting engineering. It contains no mathematics of the ten projects (E-G.1). It is not an eleventh project (§F.0).

ChatGPT's original flowchart and consistency review are preserved byte-for-byte in [`previous/chatgpt-assignment-10/`](previous/chatgpt-assignment-10/). [`FLOWCHART.md`](FLOWCHART.md) begins with that flowchart. The Assignment 10A, 10B, and 11 revisions are recorded after it. [`CONSISTENCY.md`](CONSISTENCY.md) begins with that review. The closures of Assignments 10A, 10B, and 11 are recorded after it.

The ten status spellings, the twenty-three comparison names, the HMAC construction, and the safe-path rules are engineering decisions. The README fixes the cardinalities and does not list the members. They are not mathematical statements, and they are not recovered from historical source.

## 1. Where this component sits

**Governing requirement (§F.0; E-G.1; E-18; §G.2; §G.4.4).** The order is the accepted exact exchange, then this runner, then the sorter and section store, then a PROJECT-01 command-line program and executable, then PROJECT-02. This design does not change the exchange component or PROJECT-01.

**Engineering decision.** The design files live in `machine_runner/design/`. The directory name is the name in §F.2.5. No Python package is created by this proposal. The interface version of this component in this repository is `1`. That is not the historical §G.2 row `1.0.0 / bundled`, and it is not a wire `format_version`.

## 2. Responsibility

The public operations named by the README are `prepare`, `execute`, and `publish` (§G.5.10, §G.4.4.13). `verify_artifact` is the engineering name of the check E-E.2 requires before every execution.

The runner binds one question, runs one process, records one terminal status, and publishes only an intact `ok` result. Exit 0 includes a defined mathematical non-existence (E-C). The runner does not classify that payload. PROJECT-10 may later call it `blocked`. A separate process is not a security sandbox (E-E.6).

## 3. Boundaries

| Concern | Owner | This design |
|---|---|---|
| Documents, canonical bytes, fingerprints, error objects | Exact exchange | Used, not redefined |
| Manifest, isolation, timeout, status, publication | Process runner | Specified here |
| Section store and `os.link` no-overwrite | INFRA-03 | Not specified |
| Schedule statuses and `MachineReport` | PROJECT-10 | Not specified |
| Mathematical results | The owning project | Not specified |
| Packaging and backup locations | A later executable stage | Not specified |

## 4. Ten execution statuses

**Engineering decision, adopted from ChatGPT's Assignment 10 review.** The closed status set has these ten spellings, and no others:

| Status | When it is the terminal outcome |
|---|---|
| `ok` | Exit 0, descendant cleanup completed, the sealed input still matches, a fresh ordinary single-link output file, and schema, exactness, and provenance all match |
| `artifact-refused` | A sealed invocation cannot launch because artifact verification fails |
| `stale-output` | The work directory no longer matches the sealed question, or an output name exists before launch |
| `start-failed` | The process was not started, including an unsupported cleanup mode |
| `timeout` | The wait expired or the runner killed the process for that wait |
| `abnormal-termination` | The process ended without an exit code, or with an exit code other than 0, 1, or 2 |
| `input-error` | Exit 2 and the exchange accepts the file as an error document |
| `internal-error` | Exit 1 and either no file exists or the exchange accepts an error document |
| `missing-output` | Exit 0 and the temporary output file is absent |
| `invalid-output` | An output or error file is not acceptable for its exit class, or the sealed input can no longer be accepted |

Only `ok` with an intact sealed row is publishable (§G.4.2). Findings are not statuses. A run may record several findings and exactly one status.

**Prepare without a sealed invocation** records findings and does not use this ENUM. That `run_id` is consumed. `execute` of it is a caller fault.

**One attempt.** The first `execute` of a sealed invocation marks it attempted before any check and seals exactly one result. A second `execute` is a caller fault and does not launch. A timeout with no partial file is included. A retry is a new `prepare`.

### Status precedence

The first matching gate is the status. Later gates are not consulted.

1. Artifact verification finds any problem: `artifact-refused`. No launch. The executable is included: immediately before exec it must be an ordinary single-link file, or this gate refuses and does not start it.
2. The work directory is unsafe, `input.json` is absent, is not an ordinary single-link file, or is not the sealed bytes, or `output.json` or `output.json.partial` exists: `stale-output`. No launch. A changed or removed input uses finding kind `input-changed`. A link, hard link, or special file uses that finding.
3. Containment cannot be established before the child runs, or the operating system does not start the process: `start-failed`. On Linux the child must join a new process group before `exec`. On Windows the process is created suspended and assigned to the job before it is resumed. A failure discards the process without letting it run.
4. The wait expires: `timeout`. The runner then kills the process group or the job. No output is trusted. The exit code is omitted, including when Linux reports the timeout kill as a signal. `cleanup-incomplete` may be recorded beside this status and does not replace it.
5. The deadline did not expire, and descendant cleanup does not finish within 5,000 milliseconds: `abnormal-termination`, finding `cleanup-incomplete`. No output is read. This gate is decided before any file is trusted. An integer exit code already observed for the primary process is recorded. A Linux signal status omits the exit code.
6. The primary ended by a Linux signal: `abnormal-termination`. The exit code is omitted. The signal number is not stored, and it is not stored as 128 plus that number.
7. The integer is not 0, 1, or 2: `abnormal-termination`. The integer is recorded.
8. The exit is 0, 1, or 2, and the post-execution input check fails: `invalid-output`. The output or error file is not read and not renamed. Absence or a different digest is `input-changed`. A link, hard link, special file, or unsafe path is that finding. The exit code is recorded.
9. Exit 2. Branch on the exit class before any success-schema check. The error file is opened only when it is an ordinary single-link file. An accepted `machine-exchange.error` document is `input-error`. A missing file, a rejected file, a success-schema document, or a file that fails the ordinary-file check is `invalid-output`.
10. Exit 1. No file is `internal-error`. An ordinary single-link file that the exchange accepts as an error document is `internal-error` and is retained as evidence only. Any other file is `invalid-output`.
11. Exit 0. A partial path that is not an ordinary single-link file, or an `output.json` that this runner did not rename into place, is `invalid-output` and is not read. An absent partial file is `missing-output`. A file that fails schema, canonical bytes, or the exact provenance list is `invalid-output`. Otherwise `ok`.

Filesystem exceptions are findings of kind `filesystem`. They never become `ok`. Before launch they take the status of gate 2 or 3. After a completed exit they take `invalid-output` when a file was being judged, and they do not invent an exit code.

## 5. Records

**Governing requirement (§G.4.2, §G.1.2, §G.1.6).** Rows are `ApprovedArtifact`, `ArtifactFile`, `Invocation`, `Result`, `Finding`, and `PublicationCheck`. A `run_id` is 32 lowercase hex digits. A digest is 64 lowercase hex digits. An optional value is omitted. JSON `null` is never stored.

**Engineering decision.** `record_version` is the string `1` on every sealed invocation and result. A sealed invocation also holds component, both versions, command, schema, schema version, both manifest digests, `input_sha256`, `timeout_ms`, `artifact_path`, `manifest_path`, `executable_path`, and `work_directory`. A result repeats those fields and adds `status`, `verification_completed`, `recording_completed`, and `record_sha256`. `verification_completed` is true only for status `ok`. `recording_completed` is true once that terminal result is sealed. `exit_code` and `output_sha256` are present only when the runner has them. The seal is stored beside the record and is not part of `record_sha256`.

**Record validation.**

- Every required slot is present and well typed before the row is used. An incomplete or unknown-field caller record is a caller fault. No `run_id` is allocated.
- A constructor copies a caller list into an immutable tuple, including nested lists. A list left in a slot that already claims to be stored is a caller fault.
- A Boolean is not an integer. It is rejected before a size, a timeout, or an exit code is read.
- Digest and `run_id` spellings are checked before any file hash and before a long digit string is converted.
- A stored digest is never trusted in place of bytes. The runner recomputes SHA-256.
- The call-record digest is recomputed from the call fields. A supplied digest that differs is a caller fault before allocation.
- A sealed row has no mutation operation. Allocated identifiers, sealed invocations, and sealed results are all remembered. A new identifier that collides with any of them is a caller fault.
- Finding row numbers for one `run_id` start at 1 and have no gap. Publication-check rows are numbered 1 through 23 in the comparison order.
- `command` and `component` match the §G.1.2 ID grammar and are at most 64 characters. This is the whole command check. A catalogue of project commands belongs to a later component. Compared with an allowlist of mathematical commands, the ID grammar does not import those tables into a component that contains no mathematics.
- A version is `X.Y.Z` with each part `0` or a decimal integer without a leading zero, and each part has at most nine digits.
- `timeout_ms` is an integer from 1 through 86,400,000. The README states no duration. The unit and the upper bound are supported limits.
- A present `exit_code` is an integer from 0 through 4,294,967,295. A signal death has no exit code, so the field is omitted. No sentinel is stored.
- `status` is one of the ten spellings. The two completion flags are Booleans.

**Finding kinds**, an engineering vocabulary, distinct from the ten statuses: `manifest-digest-mismatch`, `manifest-record`, `wrong-artifact-version`, `interface-version-mismatch`, `missing-file`, `modified-file`, `unexpected-file`, `missing-exe`, `link-entry`, `hard-link`, `special-file`, `unsafe-path`, `case-collision`, `duplicate-path`, `stale-output`, `input-changed`, `start-failed`, `timeout`, `abnormal-termination`, `missing-output`, `invalid-output`, `incompatible-schema-version`, `provenance-mismatch`, `error-report-rejected`, `unexpected-final`, `filesystem`, `capture-truncated`, `publication-evidence`, `cleanup-incomplete`, `ledger-mismatch`.

`ledger-mismatch` means the presented invocation or result is not the ledger row. `source` is `artifact`, `run`, or `publication`.

## 6. Safe paths and links

**Engineering decision, adopted from the Assignment 10 review.** The README names these rules and does not state them (§G.4.4.13).

Lexical checks happen before the filesystem is consulted, and a link is not resolved in order to make the path look safe.

- A relative path and an absolute path use the same segment rules. A segment is nonempty, is not `.` or `..`, does not end in a dot or a space, and does not contain a backslash, a colon, or `~`. A backslash is rejected. It is not rewritten into `/`.
- Windows reserved names are rejected on every segment of a relative path and of an absolute path, ignoring case: `CON`, `PRN`, `AUX`, `NUL`, `COM1` through `COM9`, and `LPT1` through `LPT9`. The name before the first dot is what is tested, so `CON.txt` is reserved and `notes.txt` is not.
- A relative path uses `/` only. A leading slash, a drive prefix, and a UNC prefix are rejected.
- An absolute path keeps the caller's `/` separators. On Linux it begins with `/`. On Windows it is a drive letter, `:`, and `/`. UNC paths, `\\?\` paths, and `\\.\` paths are rejected. The drive prefix is not a segment.
- A segment containing `~` is an ambiguous short-name spelling. It is refused. It is not resolved to a long name.
- Each path is at most 200 Unicode scalars and at most 40 segments. Each segment is at most 80 scalars.
- The caller supplies one or more approved absolute roots. The artifact folder, the work directory, the manifest file, and a publish destination must each lie strictly inside one approved root by segment containment. The manifest's parent directory may be the same path as an approved root, or it may lie strictly inside one. The runner does not search for an executable (E-E.1).

The walk uses directory-entry identity and does not follow links.

- A symbolic link or a Windows junction or other reparse point is `link-entry`. It is not opened and not hashed.
- A regular file with a link count greater than one is `hard-link`. Directory link counts are not this test.
- A fifo, socket, or device is `special-file`. It is not opened.
- An ancestor that is a link or is not a directory is `unsafe-path`.
- If the operating system cannot answer the link question, the check fails closed.
- Directories are traversed. They are not file rows. Ordinary nested directories are accepted.
- Two manifest paths that differ only by case are `case-collision`. A directory entry whose name is not the exact listed spelling is not that file: the listed path is missing and the on-disk name is unexpected.
- The same checks are applied immediately before every open, exec, and replace. They are not limited to the artifact inventory. The files are the manifest, the executable, `input.json`, a successful output, an error-evidence file, and the publication destination. A concurrent change between the check and the use is a disclosed limit (E-E.6). It is not a sandbox.

**Segment containment.** A path is inside a root only when both have passed the lexical rules, the root has at least one segment, the path has strictly more segments than the root, and those root segments are the leading segments of the path. The comparison is segment by segment. It is not a test that one string begins with the other. `/approved` contains `/approved/public/out.json`. It does not contain `/approved-evil/out.json`. `C:/approved` does not contain `C:/approved-evil/out.json`.

**Case and path identity.** Linux compares segments by exact Unicode code point, both for containment and for deciding that two paths are the same path. Windows uses ASCII case-insensitive comparison for those two questions: `A` through `Z` match `a` through `z`, and every other scalar must be the same code point. That is not a culture-specific case fold. On Windows, `C:/approved/artifact/out.json` and `C:/Approved/Artifact/out.json` are the same path. On Linux, `/approved/Artifact/out.json` is not `/approved/artifact/out.json`. Artifact inventory names stay exact spellings on both platforms. A directory entry whose spelling differs from the listed path is not that file. Containment does not make `Run` satisfy a listing `run`.

**Ordinary file before use.** Before the runner reads a manifest, an input, a successful output, or an error-evidence file, and before it execs an executable, the entry must be an ordinary file with link count one. A symbolic link, junction, or other reparse point is `link-entry` and is not opened. A regular file with link count greater than one is `hard-link` and is not opened. A fifo, socket, or device is `special-file` and is not opened. An ancestor that fails the directory check is `unsafe-path`. An unsupported query fails closed. The artifact inventory uses this rule, and so does every later open.

**Filesystem identity.** Lexical identity is required. It is not the only check when a path already exists. The runner asks the operating system for the file identity of an existing path without following a link. On Linux that identity is the device and inode from `lstat`. On Windows it is the volume serial number and the file index from a handle opened without following a reparse point. If two existing paths have the same identity, they are the same file even when their spellings differ. A publication destination with that identity equal to the manifest, or equal to a file inside the artifact directory or the work directory, is refused. If the operating system cannot answer the identity question, the check fails closed and the path is refused. An absent path has no identity to compare. Its lexical checks still apply. A short-name spelling is refused before any identity query.

**Publication destination.** The destination must lie strictly inside one approved root by segment containment. A destination that is the approved root itself is refused. The manifest file stays strictly inside a root as well. The destination must not be the same path as the artifact manifest. The manifest is the sibling in the E-A.2 layout, so forbidding the artifact folder does not by itself protect that sibling. It must not be the artifact directory, a path inside it, the work directory, or a path inside the work directory. On Windows the same-path rule includes a difference of ASCII case. An existing destination is replaced only when it is an ordinary single-link file. A link, a dangling link, a hard link, a reparse point, or a special file is not replaced, and the destination bytes stay as they were. The temporary name `.<run_id>.publish-partial` is one filename segment. It is not the segment `.` or `..`. It is created only when no entry of any kind is already there, without following a link, and it must be an ordinary single-link file before `os.replace`. An existing ordinary person-named file that passes these rules may be replaced (§G.4.4.13).

## 7. Manifest contract

**Governing requirement (E-A.4, E-E.1, E-E.2, E-E.5, E-E.7).** The call record names the exact manifest path, the artifact version, and the manifest digest. The runner hashes the manifest bytes. On a mismatch it records `manifest-digest-mismatch` and does not parse those bytes as a verified manifest.

**Engineering decision.** When the digest matches, the bytes must be the canonical UTF-8 JSON of the E-A.4 object: sorted keys, no insignificant whitespace, no duplicate keys, no floats, no nulls, and no unknown fields. The file is at most 1,048,576 bytes. A failure is `manifest-record`. The manifest file is the sibling in the E-A.2 layout. It is not a row in its own file list.

The file list has unique exact paths. Each row has `path`, `size`, and `sha256`. Size is a nonnegative integer and not a Boolean. Bundled components are pairs of an ID and a version. They are not extra processes (E-E.7).

Inventory order is lexicographic by the relative `/` path, by Unicode code point. Within one path the finding order is link, hard link, special file, then size or digest. After the walk, missing listed paths are reported in the same path order, then `missing-exe` if the executable path is absent or is not an ordinary single-link file. A present file with the wrong size or digest is `modified-file` only. All of these findings are kept. Any one of them refuses the launch. The same check verifies a backup copy (E-E.4). The runner does not rebuild an executable (E-G.2). The README's "I guess" about packaging reproducibility stays a guess.

## 8. Prepare and execute

`prepare` checks the caller record, recomputes the call digest, allocates one `run_id` from 16 random bytes, verifies the artifact, and reads the manifest only after the ordinary-file check. It creates an empty work directory named by that identifier, creates `input.json` without following a link, and hashes the bytes it wrote. It then checks that `input.json` is an ordinary single-link file. It seals the invocation only when that check passes. A failure before the seal stores findings and does not seal. The input is not required to be canonical. Exit 2 belongs to the program (E-C).

The runner rehashes `input.json` before launch. It rehashes it again after descendant cleanup has completed and before it accepts an output or an error document. The second check opens the file only as an ordinary single-link file. If the process removes `input.json`, or replaces its bytes, the status is `invalid-output`, the finding is `input-changed`, the exit code is the integer the process returned, and the partial file is not read and not renamed. If the process replaces `input.json` with a link, a hard link, or a special file, the status is `invalid-output`, the finding is that object's kind, and the partial file is not opened. The timeout path and the cleanup-incomplete path do not accept a file, so they do not use this check to choose a different status.

`execute` launches only when gates 1 through 3 pass. The arguments are the absolute executable path, the command, `--input`, the absolute input path, `--output`, and the absolute partial path. There is no shell. The working directory is the fresh directory (E-B.1). Standard output and standard error are not the result.

**Environment.** The child inherits the parent environment. Compared with a scrubbed environment, inheritance does not invent a variable list the README does not contain. This is not a secret scrubber and not a sandbox (E-E.6).

**Process lifecycle, Windows and Linux.** The historical onefile trial left a surviving child after a timeout (§F.0 step 5). A folder build can still start children. The Assignment 10 guess that descendant cleanup is unnecessary is withdrawn. The containment is a process group or a job object. A child that starts its own session, or a Windows process that breaks out of the job, is outside that control. The runner does not claim to contain it (E-E.6).

- Both streams are drained at the same time as each other and at the same time as the wait. Each keeps at most 1,048,576 bytes and keeps reading after that, discarding the rest, so a full pipe cannot stall the child. The deadline is the process wait. A read does not extend `timeout_ms` and does not postpone the kill. The clock starts when the child is allowed to run, which is after containment. Truncation records `capture-truncated` and does not by itself change the status taken from the output file.
- Linux: after `fork` and before `exec`, the child calls `setpgid`. If that call fails, the child does not exec. The parent also calls `setpgid`. A failed exec is reported on a pipe the parent reads, and the status is `start-failed`, with no exit code and no trusted output. The child is not left in the parent's process group.
- Windows: the job is created with kill-on-job-close, and breakaway is not enabled. The process is created suspended, with both pipes. It is assigned to the job before its primary thread is resumed. Collectors start before that resume. If the job cannot be created, the process cannot be created, or the assignment fails, the suspended process is terminated without being resumed and the status is `start-failed`.
- After every termination, including a normal exit, the runner signals the remaining process group or terminates the job and waits at most 5,000 milliseconds. The primary process is reaped first, and that wait status is kept. Cleanup does not replace an already reaped integer exit with the signal used on the descendants.
- When the deadline expires, the status is `timeout`, the exit code is omitted, and no output is trusted (E-C). A Linux signal caused by that kill is not an exit code and is not 128 plus the signal number. `cleanup-incomplete` on this path does not replace `timeout`.
- When the deadline did not expire and a descendant remains after 5,000 milliseconds, or the runner cannot confirm that the tree has ended, the finding is `cleanup-incomplete` and the status is `abnormal-termination`. No output is read. This is decided before any file is trusted.
- When cleanup completes and the primary's own wait status is a Linux signal, the status is `abnormal-termination` and the exit code is omitted. The signal number is not converted into an integer.
- Leftover files stay in the work directory. They are not read on a failure path and they are not deleted. Deleting them would remove the evidence of the failure.

The temporary file is renamed to `output.json` only after exit 0 has passed validation (E-B.2). Every other outcome leaves the partial file unrenamed and untrusted. A pre-existing output is never read.

Error evidence uses schema `machine-exchange.error` version `1.0.0` only. A document whose schema is the success schema is not error evidence. Exit 1 with no file is the "if possible" case (E-C). Exit 2 without an accepted error document is a reporting failure, status `invalid-output`.

Provenance must equal the invocation: the producer component and both versions, and the input list exactly `input.json` with the sealed input digest, in that one-row order. An extra input is `provenance-mismatch` and status `invalid-output`. One matching row among others is not enough.

## 9. Seal

**Engineering decision, adopted from the Assignment 10 review.** The README says HMAC, per process, over the verified bytes of one run (§G.4.4.13). It does not state the hash or the byte layout.

- The algorithm is HMAC-SHA256. The key is 32 bytes from the operating system's random source, one key per runner instance, never written out, and never used after the instance ends.
- The message is the ASCII bytes `MMV2-INFRA-02`, one zero byte, the domain `invocation` or `result`, one zero byte, and the canonical UTF-8 JSON of the record including `record_sha256` and excluding `seal`.
- `record_sha256` is SHA-256 of the canonical JSON of the same record with both `record_sha256` and `seal` omitted. Optional fields are omitted rather than null.
- The stored seal is 64 lowercase hex digits. Comparison decodes both tags and compares all 32 bytes without returning at the first difference.
- A seal from another instance does not verify. The ledger row and the presented row must be the same canonical bytes.
- The test vector key in the expected results is not a key the runner generates and it is not stored.

## 10. Twenty-three comparisons and publication

**Engineering decision, adopted from the Assignment 10 review.** The comparisons are ordered. Expected and actual come from different sources. A field is never compared with a copy of itself.

| # | Field | Expected | Actual |
|---|---|---|---|
| 1 | `run_id` | sealed invocation | result |
| 2 | `component` | sealed invocation | result |
| 3 | `interface_version` | sealed invocation | result |
| 4 | `artifact_version` | sealed invocation | result |
| 5 | `command` | sealed invocation | result |
| 6 | `call_manifest_sha256` | sealed invocation | result |
| 7 | `manifest_sha256` | sealed invocation | result |
| 8 | `input_sha256` | sealed invocation | result |
| 9 | `schema` | sealed invocation | result |
| 10 | `schema_version` | sealed invocation | result |
| 11 | `invocation_seal` | recomputed with this key | seal on the expected invocation |
| 12 | `result_seal` | recomputed with this key | seal on the result |
| 13 | `record_sha256` | recomputed | `record_sha256` on the result |
| 14 | `status` | the rule `ok` | result status |
| 15 | `exit_code` | the rule `0` | result exit code |
| 16 | `verification_completed` | the rule `true` | result flag |
| 17 | `recording_completed` | the rule `true` | result flag |
| 18 | `output_sha256` | digest stored from the validated snapshot | SHA-256 of the bytes offered for writing |
| 19 | `output_schema` | invocation schema | schema of the validated snapshot |
| 20 | `output_schema_version` | invocation schema version | schema version of the snapshot |
| 21 | `output_producer` | component, interface version, artifact version | provenance producer, in that order |
| 22 | `output_inputs` | the one sealed input pair | provenance inputs, in order |
| 23 | `canonical_output` | the rule `true` | whether the offered bytes equal the snapshot |

Fields 19 through 22 read the snapshot taken at validation. They do not parse the offered bytes again. Fields 18 and 23 decide whether the offer is that snapshot.

Spellings are exact. Booleans are `true` and `false`. Integers are decimal without a sign or a leading zero. Lists use canonical JSON. An omitted value is an empty CSV field, never the word `null`. `match` is `true` only when both spellings exist and are equal. The reason is `match`, `mismatch`, or `unavailable`.

The CSV header is `field,expected,actual,match,reason`. Fields that contain a comma or a quotation mark are quoted, and an internal quotation mark is doubled. The twenty-three data rows follow the table order. This CSV is evidence. It is written for a refusal as well as for a success.

**Ledger precondition.** The presented invocation must be a member of this runner instance's invocation ledger, and the presented result must be a member of this instance's result ledger, for the same `run_id`. Membership is equality of the stored seal and equality of the canonical record bytes, including `record_sha256` and excluding `seal`. Recomputing the seals does not establish membership. The twenty-three comparisons do not establish membership. Those checks still run, and they still produce exactly twenty-three rows. If membership fails, the finding is `ledger-mismatch`, the destination is not written, and the rows remain evidence. A presented result that makes every comparison match is not published unless it is the ledger row. Fields 1 through 10 take their expected spellings from the ledger invocation when this instance has one, not from a presented copy that differs from that row. Field 11 still recomputes the seal with this key and compares it with the seal stored on that ledger invocation. Field 12 still recomputes the result seal and compares it with the seal stored on the ledger result.

The destination is not written unless membership holds, every row has `match` `true`, and the destination then passes segment containment, manifest identity, and the ordinary-file rule. A refusal before `os.replace` leaves the destination byte-for-byte unchanged.

When those gates pass, the runner writes the snapshot to a new temporary file in the destination directory, named `.<run_id>.publish-partial`, and then `os.replace` onto the destination. The temporary file is created without following a link and is checked as an ordinary single-link file before the replacement. Replacement of an ordinary person-named file is the publication contract. It is not the section store. The sibling artifact manifest is not a legal destination.

If the failure happens before `os.replace`, the destination is unchanged. If `os.replace` returns and a following read does not equal the snapshot, the finding is `publication-evidence`. That report does not claim the destination was unchanged. Downstream use is still refused.

## 11. What this design does not do

It does not implement the runner, change the accepted exchange or PROJECT-01, design INFRA-03, or package an executable. It does not copy a historical runner. It does not treat these engineering names as sentences of the README.
