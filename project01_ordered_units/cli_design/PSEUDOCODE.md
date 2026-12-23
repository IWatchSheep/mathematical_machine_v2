# PROJECT-01 command-line pseudocode

**Status: Assignment 21A design corrections.** This is not Python. A later command-line implementation, if authorized, adds no mathematical branch that is not written here. The accepted core pseudocode remains [`../design/PSEUDOCODE.md`](../design/PSEUDOCODE.md). The accepted library contract remains [`../integration_design/PSEUDOCODE.md`](../integration_design/PSEUDOCODE.md). Integration pseudocode §11 is the earlier later-CLI sketch. This file is the command-line design that reconciles that sketch with the accepted runner and exchange APIs.

Each step cites a governing passage or is marked **Engineering decision**. The requirements are [`REQUIREMENTS.md`](REQUIREMENTS.md). The fixed values are [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md).

## 1. Process entry

```
# G.4.3; E-B.1; E-C; INFRA-02 execute contract; ED-19B-3; ED-21-2; ED-21-5; ED-21A-3; ED-21A-4
run command (argv, cwd):
    # argv[0] is the executable. The five tokens after it are the contract.
    if length(argv) is not 6:
        write nothing trusted
        exit 1
    command ← argv[1]
    if argv[2] is not --input or argv[4] is not --output:
        write nothing trusted
        exit 1
    input_path ← argv[3]
    output_path ← argv[5]
    # extra tokens, missing tokens, or swapped flags are malformed argv
    # argv spellings are not rewritten

    run_id ← final segment of cwd
        # split only to read the runner-chosen name
        # a backslash in an argv path is still refused later
    if run_id is not 32 lowercase hex digits:
        write nothing trusted
        exit 1
    if run_id is ffffffffffffffffffffffffffffffff:
        write nothing trusted
        exit 1
        # ED-21-2; D21-04: deliberate pilot restriction
        # G.1.2 RUN admits this spelling; the accepted runner may allocate it
        # a basename is not proof of runner ownership

    bound ← path contract (input_path, output_path, cwd)
    if bound fails:
        write nothing trusted
        exit 1
        # ED-21-3; ED-21A-2; §2

    if command is not one of describe, equal-partitions, refine, join-meet, count:
        outcome ← wrap(command, empty bytes, unused pin, unused normalization)
        # wrap refuses an unknown command before it reads the pin
        return write outcome (outcome, bound)
        # common writer; wrap count 1; no input read

    bytes ← bounded ordinary read of input_path
    if the read fails:
        return internal failure (bound, "input read failed")
        # wrap count 0

    pins ← load, hash, and CHECK the four trusted pin files
    if any pin file is missing, a digest differs, or CHECK is not
            exactly CheckReport with passed True:
        return internal failure (bound, "trusted pin inventory failed")
        # ED-19B-5; ED-21-6; ED-21A-3; wrap count 0

    selected ← select pin (command, bytes, pins)
        # §3
    if selected is internal failure:
        return internal failure (bound, "bootstrap admission failed")
        # wrap count 0
    if selected is not a trusted pin:
        return internal failure (bound, "bootstrap admission failed")

    outcome ← wrap(command, bytes, selected, NormalizationContext(run_id))
        # accepted wrapper; one call; no core call in this adapter
    return write outcome (outcome, bound)
```

The accepted runner supplies no extra arguments. STORE still uses the coordinator sealed invocation. The child does not call `Runner.execute`, `Runner.publish`, the coordinator, or STORE.

## 2. Path contract

```
# INFRA-02 path policy; G.4.3; ED-21-3; ED-21A-2
path contract (input_path, output_path, cwd):
    if lexical_absolute(input_path) fails or lexical_absolute(output_path) fails:
        refuse
        # a backslash is refused and is not rewritten
    if basename(input_path) is not input.json:
        refuse
    if basename(output_path) is not output.json.partial:
        refuse
        # output.json is the runner execute promotion name, not a child write path

    cwd_spell ← OS cwd spelling
    if cwd_spell contains a platform separator:
        replace only that OS spelling's separators with /
        # argv paths are not rewritten
    if lexical_absolute(cwd_spell) fails:
        refuse

    input_parent ← parent_path(input_path)
    output_parent ← parent_path(output_path)
    if input_parent or output_parent is missing:
        refuse
    if inspect of cwd_spell, input_parent, or output_parent is not directory:
        refuse
        # link, reparse, non-directory, absent, or UNKNOWN fails closed
    cwd_id ← file_identity(cwd_spell)
    in_id ← file_identity(input_parent)
    out_id ← file_identity(output_parent)
    if any of those identities is None or UNKNOWN:
        refuse
    if cwd_id, in_id, and out_id are not the same physical tuple:
        refuse
        # same_identity is lexical only; Windows case aliases do not bypass this
    if walk_ancestors of either argv path reports a link or an unsupported check:
        refuse
    if open_ordinary(input_path) is not ordinary:
        refuse
        # hard link, link, directory, special file, or absent

    csv_path ← input_parent + "/problems.csv"
    final_path ← input_parent + "/output.json"
    if lexical_absolute(csv_path) fails or lexical_absolute(final_path) fails:
        refuse
        # generated paths use the verified parent and forward slashes
        # they are not formed from unchecked native cwd concatenation
    if any entry exists at output_path, final_path, or csv_path:
        refuse
        # dangling link, hard link, or unknown stat is not absent
    accept bound (input_path, output_path, input_parent, csv_path, final_path)
```

The runner-controlled fresh directory is assumed not to be mutated concurrently by an untrusted writer. Rechecks at the read and write boundaries do not claim race-proof sandboxing.

## 3. Pin selection after exact admission

```
# INFRA-01 decode_document; ED-19B-5; ED-21-6; ED-21A-3
# Generated request registries of p01.n1, p01.n4, p01.n6 and p01.n12
# have the same project01.io 1.0.0 structure, including nested descriptors.
# Decode does not compare a row n with unit(N). The wrapper pin check remains required.

select pin (command, bytes, pins):
    bootstrap ← pins[p01.n1]
    rules ← read_rules(bootstrap.rules_bytes)
    if rules is not exactly Document:
        return internal failure
    registries ← generate(rules)
    if registries is not a mapping:
        return internal failure
    request_registry ← registry_for(registries, request bundle of command)
    if request_registry is not a one-schema registry:
        return internal failure
        # missing bundle or unexpected shape; wrap is not called

    decoded ← decode_document(bytes, request_registry)
    if decoded is exactly Rejection:
        return bootstrap
        # wrap repeats admission and classifies the refusal
    if decoded is RegistryFault or decoded is not exactly Document:
        return internal failure
        # RegistryFault is a caller-registry failure, not a malformed request
        # do not wrap and do not claim a second admission yields the same outcome

    payload ← decoded.payload
    if payload is not exactly Tagged:
        return internal failure
    if payload.type_name is not the request bundle of command:
        return internal failure

    values ← distinct integer N set of command from payload
        # count, equal-partitions: scalar n
        # describe chains, refine, join-meet: every Chain n
        # describe compositions: every sum of parts
        # describe uses chains or compositions, not both as a pin key if mixed
        # a composition sum of more than 100 digits is omitted from values
        # fields are not coerced
    if values is exactly one integer n and pins contains declared N = n:
        return pins[p01.nN]
    return bootstrap
        # mixed n, unpinned n, empty list, missing usable n, or overflowed composition sum
        # wrap applies malformed, no-source, scope, and resource precedence
```

The adapter does not try the other three pins. It does not read a rule digest from the request. It does not call the core.

`p01.n1` is the bootstrap registry only. A CountRequest with `n = 6` selects `p01.n6` after decode, then `wrap` runs under `p01.n6`. Two describe chains with the same `n = 4` are one distinct `N`.

## 4. Bounded read

```
# INFRA-01 BYTE_LIMIT 1048576; ED-21-4; ED-21A-1
# read_ordinary(path, limit) is not this bound.

bounded ordinary read (path):
    if open_ordinary(path) is not ordinary:
        fail
        # recheck at the actual read boundary
    open the ordinary file without following a link
    bytes ← empty
    while length(bytes) < 1048577:
        chunk ← read remaining bytes up to 1048577 - length(bytes)
        if the filesystem read fails:
            close; fail
        if EOF:
            break
        append chunk
        # stop at EOF or at the cap; no other input read
    if close fails:
        fail
    return bytes
    # original bytes are preserved
    # length 1048576 may proceed to exchange admission
    # length 1048577 is later an exchange byte-limit refusal
    # a longer file is not truncated and then treated as success
```

## 5. Write the wrapper outcome

```
# E-C; G.1.6; G.4.3; ED-19B-10; ED-21-7; ED-21A-4
write outcome (outcome, bound):
    if outcome is not exactly WrapperOutcome:
        return internal failure (bound, "outcome shape invalid")
    if outcome.status is not success, input-refusal, or internal-failure:
        return internal failure (bound, "outcome shape invalid")
    if outcome.status is success:
        if outcome.result_bytes is not bytes
                or outcome.error_bytes is present
                or outcome.csv_bytes is present:
            return internal failure (bound, "outcome shape invalid")
        recheck bound directory and absent partial name
        created ← create_exclusive(partial, outcome.result_bytes)
        if created is not None, or the write is incomplete, or close fails:
            preserve any evidence already created
            do not overwrite
            exit 1
        exit 0
        # includes EqualAbsence for a positive nondivisor
        # child exit 0 is not runner ok
    if outcome.status is input-refusal:
        if outcome.error_bytes is not bytes or outcome.csv_bytes is not bytes
                or outcome.result_bytes is present:
            return internal failure (bound, "outcome shape invalid")
        recheck bound directory and absent partial and csv names
        created ← create_exclusive(partial, outcome.error_bytes)
        if created is not None, or the write is incomplete, or close fails:
            preserve evidence; do not overwrite; exit 1
        created ← create_exclusive(csv_path, outcome.csv_bytes)
        if created is not None, or the write is incomplete, or close fails:
            preserve the error document; do not claim exit 2; exit 1
        exit 2
    # internal-failure
    if outcome.error_bytes is bytes:
        recheck bound directory and absent partial name
        if the partial name is still absent and safe:
            create_exclusive(partial, outcome.error_bytes)
            # a failed report write does not change exit 1
    exit 1

internal failure (bound, message):
    packed ← rejection_package([fault("type-constraint", "/cli", message=message)])
    if packed is not exactly Rejection:
        exit 1
    return write outcome (WrapperOutcome(internal-failure, error_bytes, csv_bytes), bound)
    # never fault("registry", ...)
    # message is stable safe text; no raw exception string
```

Exclusive create uses the accepted no-follow create. `create_exclusive` returns `None` on success and a finding string otherwise. The child does not rename the partial file. After a verified child exit 0, `Runner.execute` promotes `output.json.partial` to `output.json` in the run directory. `Runner.publish` is a later separate destination write.

## 6. What this pseudocode does not do

It does not change `core.py` or `wrapper.py`. It does not implement I-20. It does not fabricate rows for unavailable projects. It does not treat T01 as a real CountResult. It does not claim checkpoint A or §F.8. It does not edit the frozen sorter. It does not authenticate SourceRefs. It does not write a command-line program. It does not package an executable. It does not bind PROJECT-10 real mode. It does not modify accepted `paths.py`.
