# Process runner pseudocode

**Status: frozen for Assignment 11.** The Author approved the path-policy amendment and authorized implementation on 2026-12-17. The Assignment 10B text is preserved in [`previous/assignment-10b/`](previous/assignment-10b/). This is not a change to the ten statuses, the twenty-three comparisons, or the HMAC construction. A later implementation adds no branch that is not written here.

Each step cites a governing passage or is marked **Engineering decision**. The requirements are [`REQUIREMENTS.md`](REQUIREMENTS.md). The fixed values are [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md). ChatGPT's flowchart is not the source of these steps. The revision of that flowchart is recorded after the original diagrams.

## 1. Caller records

```
caller fault (reason):
    # Incomplete, unknown, ill-typed, or list-valued stored slot.
    # No run_id is allocated. No process starts.
    stop

copy list (items):
    # Engineering decision. A caller list becomes a tuple of tuples.
    return a new immutable tuple

require digest (text):
    # §G.1.2. Exactly 64 lowercase hex digits, before any file is hashed.
    otherwise caller fault

require run id (text):
    # Exactly 32 lowercase hex digits.
    otherwise caller fault

require version (text):
    # Engineering decision. X.Y.Z, each part 0 or an integer with no leading zero.
    otherwise caller fault

require timeout (value):
    # Engineering decision. An integer, not a Boolean, from 1 through 86400000.
    otherwise caller fault
```

A Boolean is rejected before it is used as an integer.

## 2. Runner instance

```
new runner ():
    # §G.4.4.13. One key for this instance. It is not written and not reused.
    key ← 32 bytes from the operating-system random source
    if the source cannot provide them: caller fault
    allocated, invocations, results, snapshots, findings ← empty
    return this runner
```

## 3. Canonical record and seal

```
canonical (record without seal and without record_sha256):
    # Engineering decision. UTF-8 JSON, sorted keys, no insignificant whitespace.
    # Absent optional fields are omitted. JSON null is not written. §G.1.6.
    return those bytes

seal record (domain, record without seal):
    body ← record without record_sha256 and without seal
    record_sha256 ← SHA-256(canonical(body))
    signed ← body plus record_sha256
    message ← ASCII "MMV2-INFRA-02", 0x00, domain, 0x00, canonical(signed)
    # domain is "invocation" or "result".
    tag ← HMAC-SHA256(key, message)
    return signed plus seal = lowercase hex(tag)

tags equal (left, right):
    # Compare all 32 decoded bytes. Do not stop at the first difference.
    accumulator ← 0
    for i in 0 .. 31:
        accumulator ← accumulator bitwise-or (left[i] xor right[i])
    return accumulator = 0
```

The test-only key in the expected results is not this key.

## 4. Safe path

```
segment ok (segment):
    # The same rules for a relative path and an absolute path.
    reject empty, ".", "..", a trailing dot, a trailing space
    reject "\", ":", or "~" inside the segment
    stem ← the text before the first dot, compared ignoring case
    reject stem in CON, PRN, AUX, NUL, COM1..COM9, LPT1..LPT9
    reject a segment longer than 80 scalars
    return accepted

lexical relative (path):
    # Engineering decision for the unnamed safe-path rule. §G.4.4.13.
    reject empty, "\", a leading "/", a drive prefix, a UNC prefix
    split on "/" and require segment ok on every segment
    reject more than 40 segments or a path over 200 scalars
    return the segments

lexical absolute (path):
    # Do not rewrite "\" into "/". Reject it.
    reject "\", UNC, "\\?\", "\\.\", an empty path
    on Linux require a leading "/"
    on Windows require one drive letter, ":", and "/"
    split the remainder on "/" and require segment ok on every segment
    reject more than 40 segments or a path over 200 scalars
    return the normalized path and its segments

inside root (path, root):
    # Engineering decision. Segment containment, not a string prefix.
    # "/approved" does not contain "/approved-evil".
    path_segments ← lexical absolute(path)
    root_segments ← lexical absolute(root)
    if either check failed: return false
    if path_segments has no more segments than root_segments: return false
    leading ← the first len(root_segments) segments of path_segments
    on Linux: equal when each segment is the same Unicode code point
    on Windows: equal when A-Z and a-z match ignoring case and every other
        scalar is the same code point
    return leading equals root_segments

same identity (left, right):
    # The same segment comparison, and the same number of segments.
    # Windows: "C:/approved/artifact" is "C:/Approved/Artifact".
    # Linux: "/approved/Artifact" is not "/approved/artifact".
    return that comparison

directory allowed (directory, roots):
    # Assignment 11. The manifest parent may equal a root or lie inside one.
    # A file or a publication destination still uses inside root, which is strict.
    for root in roots:
        if same identity(directory, root) or inside root(directory, root):
            return true
    return false

file identity (path):
    # Do not follow a link. Fail closed when the operating system cannot answer.
    if no entry exists: return none
    if the entry is a link or the query fails: return unknown
    on Linux: return the lstat device and inode
    on Windows: return the volume serial and file index
        from a handle opened without following a reparse point

inspect entry (entry):
    if the platform cannot say whether it is a link: fail closed as link-entry
    if it is a symlink, junction, or reparse point: link-entry
    if it is a fifo, socket, or device: special-file
    if it is a regular file and its link count is greater than 1: hard-link
    # A directory link count is not a hard-link finding.
    return ordinary file or ordinary directory

walk ancestors (path):
    for each ancestor from the root down to the parent:
        inspect that entry without following
        if it is a link or not a directory: unsafe-path and stop

open ordinary (path):
    # Before every manifest, input, executable, success output,
    # error-evidence file, and publication target. Not only the inventory.
    if walk ancestors(path) fails: return that finding and do not open
    if no entry exists at path: return absent
    kind ← inspect entry(path) without following
    if kind is an ordinary directory: return unsafe-path and do not open
    if kind is not an ordinary file: return kind and do not open
    return ordinary file

protected destination (destination, invocation, roots):
    if destination is not inside one root in roots: return unsafe-path
    if same identity(destination, invocation.manifest_path): return unsafe-path
    if same identity(destination, the artifact directory)
            or destination is inside that directory:
        return unsafe-path
    if same identity(destination, invocation.work_directory)
            or destination is inside that directory:
        return unsafe-path
    destination_id ← file identity(destination)
    if destination_id is unknown: return unsafe-path
    if destination_id is not none:
        if destination_id equals file identity(invocation.manifest_path):
            return unsafe-path
        if destination_id equals the identity of an existing file inside
                the artifact directory or the work directory:
            return unsafe-path
    return allowed
```

`open ordinary` is the check immediately before open, exec, and replace. A filename segment that begins with `.` is not the segment `.`. The publication temporary name is one such segment.

## 5. Verify the artifact

```
verify artifact (call):
    # E-E.1, E-E.2, E-A.4. Do not search for an executable by name.
    findings ← empty
    if the manifest path or the artifact path fails the safe-path rules:
        add unsafe-path or link-entry
        return findings
    if the manifest file is not inside one approved root:
        add unsafe-path
        return findings
    if directory allowed(the manifest parent, approved roots) is false:
        add unsafe-path
        return findings
    if the artifact directory is not inside one approved root:
        add unsafe-path
        return findings
    opened ← open ordinary(manifest path)
    if opened is not an ordinary file:
        add that finding
        return findings without reading or hashing
    bytes ← read the manifest file
    if SHA-256(bytes) ≠ call.manifest_sha256:
        add manifest-digest-mismatch
        return findings
    if bytes are not canonical JSON of the E-A.4 object, or exceed 1048576 bytes:
        add manifest-record
        return findings
    if a file path is duplicated or two paths differ only by case:
        add duplicate-path or case-collision
    if artifact version differs: add wrong-artifact-version
    if component differs: add manifest-record
    if interface version differs: add interface-version-mismatch
    listed ← the manifest paths
    seen ← empty
    for each entry in the folder, in lexicographic path order, not following links:
        kind ← inspect entry
        if kind is a refusal: add that kind once
        else if the path is not listed: add unexpected-file
        else if size or recomputed SHA-256 differs: add modified-file
        seen ← seen plus path
    for path in listed, in lexicographic order:
        if path is not in seen: add missing-file
    if the executable path is not an ordinary matching listed file:
        add missing-exe
    return findings
```

Any finding refuses the launch. Backup verification is this same operation (E-E.4).

## 6. Prepare

```
prepare (call, input_bytes, timeout_ms):
    require a complete call, a recomputed call digest equal to the supplied digest,
        and a legal timeout
        otherwise caller fault
    run_id ← 32 lowercase hex digits of 16 random bytes          # §G.1.2
    if run_id is already allocated: caller fault
    remember run_id
    problems ← verify artifact(call)
    if problems is not empty:
        store problems
        return run_id, problems, no invocation
    directory ← a new empty directory under an approved root, named run_id
    if it cannot be created or is not empty or is unsafe:
        store filesystem or stale-output
        return run_id, those findings, no invocation
    create directory/input.json only if no entry exists, without following a link
    write input_bytes to that new file
    if open ordinary(directory/input.json) is not an ordinary file:
        store that finding
        return run_id, those findings, no invocation
    input_sha256 ← SHA-256(input_bytes)
    invocation ← seal record("invocation", {
        record_version "1", run_id, component, both versions, command,
        schema, schema_version, both manifest digests, input_sha256,
        timeout_ms, artifact_path, manifest_path, executable_path,
        work_directory
    })
    # §G.4.2: sealed before running. The input is not schema-checked. E-C.
    invocations[run_id] ← invocation
    return run_id, invocation
```

## 7. Execute

```
execute (run_id):
    if run_id has no sealed invocation, or it was already attempted: caller fault
    mark attempted
    invocation ← invocations[run_id]
    problems ← verify artifact again                         # E-E.2
    if problems is not empty:
        return finish(artifact-refused, problems, no exit code)
    if the work directory is unsafe:
        return finish(stale-output, finding unsafe-path, no exit code)
    input_kind ← open ordinary(input.json)
    if input_kind is absent:
        return finish(stale-output, finding input-changed, no exit code)
    if input_kind is not an ordinary file:
        return finish(stale-output, that finding, no exit code)
    if SHA-256(input.json) ≠ invocation.input_sha256:
        return finish(stale-output, finding input-changed, no exit code)
    if any entry exists at output.json or output.json.partial, including a link:
        return finish(stale-output, no read, no exit code)  # E-B.2
    if open ordinary(the absolute executable) is not an ordinary file:
        return finish(artifact-refused, that finding, no exit code)
    # Containment before the child can run. Engineering decision. E-E.6.
    # Create both pipes first. A descendant that leaves the group, or breaks
    # away from the job, is outside this control. This is not a sandbox.
    # On Linux only:
        fork
        in the child, before exec: setpgid(0, 0)
        if setpgid fails: do not exec; tell the parent; exit
        parent also calls setpgid(child, child)
    # On Windows only:
        create a job with kill-on-job-close and without breakaway
        if the job cannot be created: return finish(start-failed, no exit code)
        create the process suspended, with both pipes, and without breakaway
        if creation fails: return finish(start-failed, no exit code)
        assign the suspended process to the job
        if assignment fails:
            terminate the suspended process without resuming it
            return finish(start-failed, no exit code)
    start both stream collectors before exec or resume
    if Linux: exec the absolute executable
        if exec fails: tell the parent on the error pipe and do not become
            an artifact exit code
    if Windows: resume the primary thread
        if resume fails:
            terminate the job without leaving the process runnable
            return finish(start-failed, no exit code)
    if the operating system does not start it, or the error pipe reports
            that exec did not happen:
        return finish(start-failed, no exit code)
    # arguments, no shell: program, command, --input, input path,
    #     --output, partial path                          # §G.4.3, E-B.2
    # working directory = work_directory                  # E-B.1
    # environment = the parent environment                # Engineering decision. E-E.6.
    # Collectors run together with the wait. Each keeps the first 1048576
    # bytes and continues reading, discarding the rest.
    # The deadline is the wait. A read does not extend it or delay the kill.
    # The clock starts when the child is resumed or exec is reached.
    if a stream exceeds 1048576 bytes: record capture-truncated
    wait up to timeout_ms for the primary process
    if the wait expires:
        kill the process group or the job
        keep draining, discarding bytes past the cap, for at most 5000 ms
        record cleanup-completed or cleanup-incomplete
        trust no file                                       # E-C
        return finish(timeout, no exit code)
    primary ← the reaped wait status
    # Descendant cleanup after every termination, including a normal exit.
    # Do not replace primary with the signal used on the descendants.
    signal the process group or terminate the job
    wait at most 5000 milliseconds for descendants
    if any remain, or the end of the tree cannot be confirmed:
        record cleanup-incomplete
        trust no file
        if primary is a Linux signal: omit the exit code
        else record primary's integer exit code
        return finish(abnormal-termination)
    record cleanup-completed
    if primary is a Linux signal:
        # Not 128 plus the signal number.
        trust no file
        return finish(abnormal-termination, no exit code)
    code ← primary's integer exit code
    if code is not 0 and not 1 and not 2:
        trust no file
        return finish(abnormal-termination, exit code = code)

    # Exit class before any success-schema test.
    if code = 2:
        return judge error report(required = true)
    if code = 1:
        return judge error report(required = false)
    return judge success()

accept bound input():
    # R-01. After cleanup has completed, before any output is accepted.
    kind ← open ordinary(input.json)
    if kind is absent:
        return input-changed
    if kind is not an ordinary file:
        return kind
    if SHA-256(input.json) ≠ invocation.input_sha256:
        return input-changed
    return accepted

judge error report(required):
    input_finding ← accept bound input()
    if input_finding is not accepted:
        do not read the partial file
        return finish(invalid-output, input_finding, exit code)
    if output.json appeared:
        do not follow
        return finish(invalid-output, unexpected-final, exit code)
    partial_kind ← open ordinary(partial path)
    if partial_kind is not absent and partial_kind is not an ordinary file:
        do not read it
        return finish(invalid-output, partial_kind, exit code)
    if partial_kind is absent:
        if required: return finish(invalid-output, error-report-rejected, exit code)
        return finish(internal-error, no trusted bytes, exit code)   # E-C "if possible"
    ask the exchange component to read the bytes as machine-exchange.error 1.0.0
    if it accepts them:
        retain the bytes as evidence only
        status ← input-error if required else internal-error
        return finish(status, exit code)
    return finish(invalid-output, error-report-rejected, exit code)
    # A success-schema document is this rejection. It is not error evidence.

judge success():
    input_finding ← accept bound input()
    if input_finding is not accepted:
        do not read the partial file
        return finish(invalid-output, input_finding, exit code 0)
    if output.json already exists:
        do not read it
        return finish(invalid-output, unexpected-final, exit code 0)
    partial_kind ← open ordinary(partial path)
    if partial_kind is not absent and partial_kind is not an ordinary file:
        do not read it
        return finish(invalid-output, partial_kind, exit code 0)
    if partial_kind is absent:
        return finish(missing-output, exit code 0)
    bytes ← read the partial file
    if the read fails: return finish(invalid-output, filesystem, exit code 0)
    document ← ask the exchange component to read bytes
    if it rejects them, or the bytes are not the canonical spelling:
        return finish(invalid-output, exit code 0)
    if schema or schema_version differs from the invocation:
        return finish(invalid-output, incompatible-schema-version, exit code 0)
    expected inputs ← exactly ((name "input.json", sha256 invocation.input_sha256))
    if producer component or either version differs, or inputs ≠ expected inputs:
        return finish(invalid-output, provenance-mismatch, exit code 0)  # E-B.3, E-D.5
    # Exit 0 includes mathematical non-existence. Do not inspect the payload. E-C.
    if any entry exists at output.json: do not rename
        return finish(invalid-output, unexpected-final, exit code 0)
    rename partial to output.json without following a link
    if the rename fails: return finish(invalid-output, filesystem, exit code 0)
    snapshot ← bytes
    return finish(ok, output_sha256 = SHA-256(snapshot),
                  verification_completed true, exit code 0)

finish(status, exit code or omitted, output digest or omitted):
    result ← seal record("result", invocation fields plus
        status, recording_completed true,
        verification_completed = (status = ok),
        exit_code if present, output_sha256 if present)
    # §G.4.2: sealed after verification and recording.
    results[run_id] ← result
    if status = ok: snapshots[run_id] ← snapshot
    return result
```

## 8. Publish

```
publish (result, offered_bytes, destination, expected_invocation):
    # §G.4.4.13 and §G.4.2.
    # Ledger membership is a precondition. Recomputed seals and the 23
    # comparisons do not replace it. The row count stays 23.
    ledger_invocation ← invocations[expected_invocation.run_id] if present
    ledger_result ← results[expected_invocation.run_id] if present
    member ← ledger_invocation exists and ledger_result exists
        and canonical bytes of expected_invocation, including record_sha256
            and excluding seal, equal the ledger invocation
        and the stored seals are equal
        and canonical bytes of result, including record_sha256
            and excluding seal, equal the ledger result
        and the stored seals are equal
    rows ← the 23 comparisons in REQUIREMENTS §10
    # Expected spellings for fields 1–10 come from the ledger invocation
    # when it exists. Field 11 compares a recomputed seal with the ledger
    # invocation's seal. Field 12 compares a recomputed seal with the
    # ledger result's seal. Compare tags with tags equal.
    # Fields 19–22 use the stored snapshot. Fields 18 and 23 use offered_bytes.
    # An omitted value is an empty spelling and reason unavailable.
    store the 23 rows as PublicationCheck evidence
    if member is false:
        do not write destination
        add ledger-mismatch
        return refused, rows, destination unchanged
    if any match is not true:
        do not write destination
        return refused, rows, destination unchanged
    if protected destination(destination, ledger_invocation, approved roots)
            is not allowed:
        do not write destination
        add unsafe-path
        return refused, rows, destination unchanged
    if open ordinary(destination) is not absent
            and is not an ordinary file:
        do not write destination
        add that finding
        return refused, rows, destination unchanged
    temp ← destination directory plus "/." + run_id + ".publish-partial"
    if any entry exists at temp,
            or protected destination(temp, ledger_invocation, approved roots)
            is not allowed:
        do not write destination
        return refused, rows, destination unchanged
    create temp without following a link
    write offered_bytes to temp
    if that write fails or open ordinary(temp) is not an ordinary file:
        do not replace
        return refused, rows, destination unchanged
    os.replace(temp, destination)                 # may replace an ordinary file
    if open ordinary(destination) is not an ordinary file:
        add publication-evidence
        return refused, rows
    read the destination back
    if the read differs from the snapshot:
        add publication-evidence
        # Do not claim the destination is unchanged.
        return refused, rows
    return accepted, rows
```

A refusal before `os.replace` leaves the destination unchanged. The section store's no-overwrite link is not this operation.

## 9. What a later implementation must not add

- An eleventh status, or a spelling outside the ten.
- A twenty-fourth comparison, or a comparison of a field with itself.
- A sentinel exit code.
- A second launch of an attempted invocation.
- A read of a pre-existing output, a link target, a fifo, a reparse point, or a hard-linked file.
- Resolving a short name, or rewriting a backslash into a slash.
- Acceptance of an output or an error document without the post-execution input check.
- Trust of an output when descendant cleanup is incomplete.
- A publication that writes before ledger membership and every comparison match.
- A twenty-fourth comparison used in place of the ledger precondition.
- String-prefix containment, or replacement of the artifact manifest.
- A parse of offered publication bytes as a new document.
- Any mathematical reading of the payload.
