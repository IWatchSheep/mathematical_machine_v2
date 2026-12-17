# Assignment 10 — independent consistency review
Decision: initial architecture agrees; design incomplete. No production authorization.

## Agreements
E-A.4/E-E.1–5: whole artifact verification, exact path/version/digest, no executable discovery. E-B: fresh directory, stale guard, output validation. E-C: only validated exit zero is success; mathematical nonexistence is not a crash. G.4.2/G.4.4.13: sealed invocation/result, in-process HMAC, ledger, 23 comparisons and CSV, replace publication. Section-store no-overwrite policy stays separate. No mathematical change.

## Proposed engineering decisions (not recovered historical text)
1. Ten statuses: ok, artifact-refused, stale-output, start-failed, timeout, abnormal-termination, input-error, internal-error, missing-output, invalid-output. Distinguish findings from status; invalid-output includes schema/provenance failures. Define precedence, filesystem failures and killed-process classification. Every allocated invocation reaches one terminal recorded outcome; optional exit code omitted when unavailable, never fabricated. Prepare refusal with no invocation is separate evidence. No second launch after any attempt, including timeout with no output. Track all allocated IDs, not merely successful ledger entries.
2. Propose 23 publication comparisons below. Define typed expected and actual values from independently trusted invocation/ledger and verified bytes, never compare a field with itself. A refusal must preserve destination and record CSV evidence (including unavailable values explicitly). Define schema, order, escaping and exact match semantics. The list is a V2 engineering proposal, not historical reconstruction.
3. HMAC-SHA256, 32 random bytes per runner instance within process; domain separation for invocation/result; canonical serialization of all record fields except seal, including optional-field omission, record version and identity. Explicit record digest excludes itself and seal; result seal covers digest. Constant-time tag comparison; ledger equality required. Define deterministic test vectors using test-only key, never persist live keys. No security sandbox claim.
4. Safe paths: approved absolute roots, relative manifest entries with portable slash-separated nonempty segments, reject dot/dotdot, absolute/drive/UNC paths, backslashes, alternate streams, reserved Windows names, trailing dot/space and case collisions. Reject symlinks, junctions/reparse points, hard-linked regular files, special files and linked ancestors within approved scope; directory link counts are not file hard-link checks. Fail closed on unsupported checks. Distinguish traversed directories from listed regular files. No resolution-before-link-check shortcut. Recheck before use; disclose concurrent hostile mutation/TOCTOU limits. Define destination root and prevent publication onto protected artifact/input/evidence paths. Existing ordinary person-named destination may be replaced.
5. Bind input bytes, timeout, command, exact paths and expected schemas to invocation or immutable ledger context. Rehash input before launch and before acceptance; check full expected provenance input list, not merely existence of one matching pair. Validate manifest duplicates/unknowns/types, exact canonical encoding and bounds; recompute call manifest digest instead of trusting supplied spelling. Define command allowlist and argv without shell, absolute executable path, environment policy, bounded stdout/stderr, timeout limits and cleanup. On Windows/Linux specify descendant policy: supported process-tree cleanup or explicit limitation and refusal of unsupported launch mode; never assume onedir eliminates children. No trust after timeout.
6. Actual pseudocode checks success schema before handling exit 1/2, so valid error documents with their own schema cannot be retained. Branch by exit class first, validate error schema independently, never accept a success document as error evidence. Exit 1 missing error is allowed, exit 2 missing/malformed error is a reporting failure. Specify whether canonical input is required (currently intentionally delegated to child). Handle read/write/rename/hash exceptions as controlled findings, not successful output. Reject final output created unexpectedly during run, and links in output path. Bind published bytes to validated snapshot, not a later unchecked reread.

## Proposed 23 comparisons
Ordered fields (expected source → actual):
1 run_id (expected invocation → result)
2 component (invocation → result)
3 interface_version (invocation → result)
4 artifact_version (invocation → result)
5 command (invocation → result)
6 call_manifest_sha256 (invocation → result)
7 manifest_sha256 (invocation → result)
8 input_sha256 (invocation → result)
9 schema (invocation → result)
10 schema_version (invocation → result)
11 invocation_seal (ledger → expected invocation)
12 result_seal (recomputed → result)
13 record_sha256 (recomputed → result)
14 status (ok → result)
15 exit_code (0 → result)
16 verification_completed (true → result)
17 recording_completed (true → result)
18 output_sha256 (ledger → SHA256 bytes to write)
19 output_schema (invocation → decoded output)
20 output_schema_version (invocation → decoded output)
21 output_producer (component/interface/artifact tuple from invocation → provenance)
22 output_inputs (exact expected name/digest tuple → provenance)
23 canonical_output (true → canonical byte equality)
Additionally compare complete result and invocation against ledger and verify safe destination. If Grok proposes better 23 fields, explain coverage and tradeoffs. Not an authorization to implement.


## Revision recorded in Assignment 10A

The findings above are ChatGPT's. This section records how the revised requirements, pseudocode, and expected results close them. It does not delete the findings. The original file bytes are also kept in `previous/chatgpt-assignment-10/CONSISTENCY.md`, SHA-256 `bb6e4383f82ff6d05011db2cd9bca200f39ea159ebe6f13ca5ea262ae8e68d18`.

1. **Ten statuses.** Closed by adopting the proposed spellings: `ok`, `artifact-refused`, `stale-output`, `start-failed`, `timeout`, `abnormal-termination`, `input-error`, `internal-error`, `missing-output`, `invalid-output`. Findings stay a separate vocabulary. A sealed invocation receives exactly one of these on its first execute. Prepare that does not seal an invocation has findings and no status. An exit code is omitted when the process has none. It is never a fabricated integer. A second execute does not launch, including after a timeout that left no partial file. Every allocated identifier is remembered.

   One mapping is narrower than a new status name. A changed input after prepare is `stale-output` with finding `input-changed`. The proposed set has no eleventh spelling, and the sealed directory no longer holds the sealed question. That is the same family as a pre-existing output.

2. **Twenty-three comparisons.** Closed by adopting the proposed fields, sources, and order. Expected and actual are taken from the sources in the requirements table, including the rule values `ok`, `0`, and `true`, so a field is not compared with a copy of itself. A refusal writes the CSV, including an empty spelling and reason `unavailable` when a value is omitted, and does not change the destination. Match is exact spelling equality. The CSV header is `field,expected,actual,match,reason`, with ordinary quotation when a field contains a comma or a quotation mark. Fields 19 through 22 use the validated snapshot. Fields 18 and 23 decide whether the offered bytes are that snapshot. The safe destination remains a further gate, as the original flowchart draws it.

3. **HMAC-SHA256.** Closed. The key is 32 random bytes for one runner instance and is not persisted. The domain prefix is `MMV2-INFRA-02`, a zero byte, `invocation` or `result`, and a zero byte. `record_sha256` excludes itself and the seal. The seal covers the canonical record that includes `record_sha256`. Tag comparison reads all 32 bytes. The expected results give test-only vectors, including a timeout record that omits `exit_code` and `output_sha256`. Those vectors are not a live key.

4. **Safe paths.** Closed by the proposed lexical rules and the no-follow inventory: dot segments, backslash, drive and UNC forms, reserved Windows names, trailing dot or space, case collision, symlinks, junctions, hard-linked regular files, special files, and linked ancestors. Directory link counts are not file hard-link checks. An unsupported check fails closed. Nested ordinary directories are accepted. The check is repeated before use. Concurrent mutation remains the disclosed limit in E-E.6. Publication cannot target the artifact folder or the work directory. An ordinary person-named destination may still be replaced.

5. **Binding, cleanup, and environment.** Closed, with two alternatives stated against the proposal.

   The invocation binds the input digest, timeout, command, schema, and the exact artifact, manifest, executable, and work-directory paths. The input is rehashed before launch and before acceptance. Provenance inputs must equal the one sealed pair, not merely contain it. The manifest must be canonical, bounded, and free of duplicate paths and unknown fields. The call digest is recomputed.

   The command check is the §G.1.2 ID grammar, not a catalogue of project commands. A catalogue would put mathematical command tables into a component that has none. The ID grammar still rejects a shell metacharacter string, and the process is started with an argument vector and no shell. The executable path is the absolute path from the call record.

   The child inherits the parent environment. A scrubbed environment was the other candidate. It was not adopted, because the README lists no allowed variables and a scrubber would change the child without a governing list. Inheritance is not a sandbox, which E-E.6 already says.

   Standard streams are capped at 1,048,576 bytes. Truncation is recorded and is not itself the result. The timeout is a caller integer of milliseconds from 1 through 86,400,000.

   Process-tree cleanup is required on Linux and on Windows. The earlier guess that a folder build removes the need to kill descendants is withdrawn. The historical onefile child is the reason. Linux uses a new process group and SIGKILL. Windows uses a job object. If that control cannot be created, the runner does not launch. After a timeout, no output is trusted. Cleanup is recorded as completed or incomplete. Leftover files are kept and unread. Deleting them would remove the failure evidence.

6. **Exit class before success schema.** Closed. Execute branches on the exit code before it asks the exchange component whether the bytes are a success document. Exit 2 with an accepted `machine-exchange.error` document is `input-error`. Exit 2 with a success-schema document, a rejected document, or no document is `invalid-output`. Exit 1 with no document is `internal-error`. A present file is not read as success evidence for exit 1 or 2. The input is not required to be canonical before launch, because E-C assigns malformed input to the program. Read, write, rename, and hash failures are `filesystem` findings and are not `ok`. A link or an unexpected final output is not read. Publication writes the sealed snapshot, not a later reread of the work directory.

The original flowchart's gates remain in force. The added diagram in `FLOWCHART.md` names the ten outcomes under those gates. No production Python is authorized.

## Revision recorded in Assignment 10B

ChatGPT accepted the ten statuses, the twenty-three comparisons and their order, the HMAC-SHA256 construction, the omitted exit code, the identifier grammar, the inherited environment, and the process-group and job-object architecture. Those decisions are unchanged. The closures below are the five operational findings. The original review and the Assignment 10A closure remain above. The original file bytes remain the prefix, SHA-256 `bb6e4383f82ff6d05011db2cd9bca200f39ea159ebe6f13ca5ea262ae8e68d18`.

### R-01 — Post-execution input verification

`judge success` and `judge error report` now call `accept bound input` before they read a partial file. The file is opened only as an ordinary single-link file and then rehashed. A changed or removed `input.json` is status `invalid-output` and finding `input-changed`. The partial file is not read and not renamed. The recorded exit code is the integer the process returned.

`stale-output` remains the pre-launch status for the same finding. It was not reused after the process has ended, because that gate means the runner did not launch. `invalid-output` is the accepted status for a finished exit whose files cannot be accepted. An eleventh status was not added.

The timeout path and the cleanup-incomplete path already trust no file, so they do not consult this check to choose a different status.

### R-02 — Process lifecycle

Both streams are drained concurrently with the wait. After 1,048,576 bytes the collector keeps reading and discards the rest. The deadline is the process wait. A read cannot postpone the kill, and it cannot extend `timeout_ms`. The clock starts when the child is allowed to run.

Linux calls `setpgid` before `exec`. A failure does not exec. Windows creates the job, creates the process suspended, assigns it, and only then resumes it. A failed assignment terminates the process without resuming it. Both failures are `start-failed`.

Descendant cleanup runs after every termination, including exit 0. The primary wait status is saved before that cleanup. If the tree is not confirmed ended within 5,000 milliseconds, and the deadline did not expire, the status is `abnormal-termination` with finding `cleanup-incomplete`, and no output is read. That decision is before any acceptance. If the deadline did expire, the status stays `timeout` and the same finding does not replace it.

A Linux signal on the primary omits `exit_code`. The number is not stored and is not stored as 128 plus the signal. The timeout kill is the same omission under status `timeout`.

`invalid-output` was the other candidate for cleanup-incomplete. It was not used, because that status means a file was judged and refused. Cleanup-incomplete does not judge the file.

The disclosed limit is unchanged. A descendant that leaves the process group, or breaks away from the job, is outside this control. This is not a security sandbox.

### R-03 — Publication ledger

Publication now requires the presented invocation and the presented result to be the rows in this instance's ledger, with equal canonical bytes and equal seals. Recomputing the seals and matching the twenty-three rows do not satisfy that precondition. The comparison count stays twenty-three. A failure is finding `ledger-mismatch`, the destination is unchanged, and the twenty-three rows are still evidence. A result built to pass the twenty-three rows is not published unless it is the ledger row.

Adding a twenty-fourth comparison was the other way to spell the check. It was not used, because the accepted list is closed and the ledger test is a precondition rather than another column.

### R-04 — Safe destination boundaries

Containment compares leading path segments. It does not ask whether one string begins with another. `/approved` does not contain `/approved-evil/out.json`, and `C:/approved` does not contain `C:/approved-evil/out.json`.

The artifact manifest is protected by path identity, including when it is a sibling of the artifact directory. The artifact directory and the work directory, and every path inside them, are also refused.

Linux identity is exact Unicode code points. Windows identity and Windows containment of the root prefix use ASCII case folding, `A`–`Z` only, because a culture-specific fold is not stable across machines. Every other scalar must match. On Windows, `C:/Approved/Artifact/out.json` is the same path as `C:/approved/artifact/out.json`. On Linux, `/approved/Artifact/out.json` is not `/approved/artifact/out.json`. Artifact inventory spellings stay exact on both platforms.

The expected results record the positive path `/approved/public/out.json` and the negative paths.

### R-05 — Ordinary-file validation

`open ordinary` is required before reading the manifest, the input, a successful output, or an error-evidence file, and before exec and before publication replacement. A hard-linked regular file, a symbolic link, a reparse point, and a special file are refused and not opened. The same check applies when the destination already exists and when the temporary publication file has been created. These checks are not limited to the artifact inventory.

An inventory miss remains a verification finding. A failure at the moment of exec is `artifact-refused` and does not start the process. A failure of the output or error file after a completed exit is `invalid-output`. A failure of the destination before `os.replace` leaves the destination unchanged.

No production Python is authorized.

## Revision recorded in Assignment 11

The Author approved the path-policy amendment and authorized implementation. The ten statuses, the twenty-three comparisons, the HMAC construction, and the vectors in sections 1 through 3 of the expected results are unchanged. The Assignment 10B bytes are preserved under `previous/assignment-10b/`. The original review bytes remain the prefix of this file.

### Manifest parent

The Assignment 10B rule said the manifest's parent must lie strictly inside an approved root. The sealed vector uses root `/approved` and manifest `/approved/manifest.json`, so the parent is the root. Strict containment would refuse that vector. The amendment allows the parent to equal an approved root or to lie inside one. The manifest file itself stays strictly inside the root. A publication destination stays strictly inside the root, so a destination equal to `/approved` is refused. The artifact directory and the work directory stay strictly inside. That split removes the conflict with the vector. It does not widen publication.

### Aliases

Lexical segment identity remains required. On Windows it is not sufficient for an existing file, because a second spelling can name the same file. The runner compares file identity without following a link: device and inode on Linux, volume serial and file index on Windows. Equal identity refuses the destination. If the identity query fails, the path is refused. A segment containing `~` is refused before a short name can be resolved. A backslash is refused on both relative and absolute paths and is not rewritten as `/`.

### One segment grammar

Reserved device names, trailing dots and spaces, and embedded `~` or `:` apply to every segment. `AUX` and `C:/approved/AUX/out.json` are both refused. `CON.txt` is refused because the name before the dot is reserved. The absolute form adds only the root prefix: `/` on Linux, a drive letter and `/` on Windows.

No production behavior was taken from a historical runner. The implementation that follows this frozen text is a separate step.
