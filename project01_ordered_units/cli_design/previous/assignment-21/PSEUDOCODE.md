# PROJECT-01 command-line pseudocode

**Status: Assignment 21 design only.** This is not Python. A later command-line implementation, if authorized, adds no mathematical branch that is not written here. The accepted core pseudocode remains [`../design/PSEUDOCODE.md`](../design/PSEUDOCODE.md). The accepted library contract remains [`../integration_design/PSEUDOCODE.md`](../integration_design/PSEUDOCODE.md). Integration pseudocode §11 is the earlier later-CLI sketch. This file is the command-line design that reconciles that sketch with the accepted runner and exchange APIs.

Each step cites a governing passage or is marked **Engineering decision**. The requirements are [`REQUIREMENTS.md`](REQUIREMENTS.md). The fixed values are [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md).

## 1. Process entry

```
# G.4.3; E-B.1; E-C; INFRA-02 execute contract; ED-19B-3; ED-21-2; ED-21-5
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

    run_id ← final segment of cwd
        # split only to read the runner-chosen name
        # a backslash in an argv path is still refused later
    if run_id is not 32 lowercase hex digits:
        write nothing trusted
        exit 1
    if run_id is ffffffffffffffffffffffffffffffff:
        write nothing trusted
        exit 1
        # ED-19B-9: the library local marker is not a runner run_id

    if path contract fails (input_path, output_path, cwd):
        write nothing trusted
        exit 1
        # ED-21-3; §2

    if command is not one of describe, equal-partitions, refine, join-meet, count:
        outcome ← wrap(command, empty bytes, unused pin, unused normalization)
        # wrap refuses an unknown command before it reads the pin
        write outcome.error_bytes to output_path
        write outcome.csv_bytes as problems.csv in the working directory
        if either write fails: exit 1
        exit 2

    bytes ← bounded ordinary read of input_path
    if the read fails:
        write an internal error document to output_path if possible
        exit 1

    pins ← load and verify the four trusted pin files
    if any pin file is missing, or a digest differs from the approved inventory
            or from the independently expected hash:
        write an internal error document to output_path if possible
        exit 1
        # ED-19B-5; ED-21-6; request metadata is not authority

    trusted_pin ← select pin (command, bytes, pins)
        # §3; decode first; then unique n; then wrap once
    outcome ← wrap(command, bytes, trusted_pin, NormalizationContext(run_id))
        # accepted wrapper; one call; no core call in this adapter
    return write outcome (outcome, output_path, cwd)
```

The accepted runner supplies no extra arguments. STORE still uses the coordinator sealed invocation. The child does not call the runner, the coordinator, or STORE.

## 2. Path contract

```
# INFRA-02 path policy; G.4.3; ED-21-3
path contract (input_path, output_path, cwd):
    if lexical_absolute(input_path) fails or lexical_absolute(output_path) fails:
        refuse
        # a backslash is refused and is not rewritten
    if basename(input_path) is not input.json:
        refuse
    if basename(output_path) is not output.json.partial:
        refuse
        # output.json is the runner publication name, not a child write path
    if directory identity of parent(input_path) is not the working directory:
        refuse
    if directory identity of parent(output_path) is not the working directory:
        refuse
        # Windows aliases do not bypass this comparison
    if walk_ancestors of either path reports a link or an unsupported check:
        refuse
    if open_ordinary(input_path) is not ordinary:
        refuse
    if output.json.partial exists, or output.json exists, or problems.csv exists:
        refuse
        # stale or colliding names; exclusive create later still fails closed
    accept
```

## 3. Pin selection after exact admission

```
# INFRA-01 decode_document; ED-19B-5; ED-21-6
# Generated request registries of p01.n1, p01.n4, p01.n6 and p01.n12
# have the same project01.io 1.0.0 field types. Decode does not compare
# a row n with unit(N). The wrapper pin check remains required.

select pin (command, bytes, pins):
    bootstrap ← pins[p01.n1]
    report ← check(bootstrap.rules_bytes, bootstrap.architecture_bytes)
    if CHECK fails:
        return internal failure
        # the caller maps this to exit 1; wrap is not called
    registries ← generate(read_rules(bootstrap.rules_bytes))
    request_registry ← registry_for(registries, request bundle of command)
    decoded ← decode_document(bytes, request_registry)
    if decoded is Rejection or RegistryFault:
        return bootstrap
        # wrap repeats admission and classifies the refusal
    if decoded is not Document:
        return internal failure

    values ← n values of command from decoded payload
        # count, equal-partitions: scalar n
        # describe chains, refine, join-meet: every Chain n
        # describe compositions: every sum of parts
        # a composition sum of more than 100 digits is omitted from values
    if values is exactly one integer n and pins contains declared N = n:
        return pins[p01.nN]
    return bootstrap
        # mixed n, unpinned n, missing usable n, or overflowed composition sum
        # wrap applies malformed, no-source, scope, and resource precedence
```

The adapter does not try the other three pins. It does not read a rule digest from the request. It does not call the core.

`p01.n1` is the bootstrap registry only. A CountRequest with `n = 6` selects `p01.n6` after decode, then `wrap` runs under `p01.n6`.

## 4. Bounded read

```
# INFRA-01 BYTE_LIMIT 1048576; ED-21-4
bounded ordinary read (path):
    if open_ordinary(path) is not ordinary:
        fail
    read at most 1048577 bytes without following a link
    if the filesystem read fails:
        fail
    return the bytes
    # a document longer than 1048576 bytes is later an exchange refusal
```

## 5. Write the wrapper outcome

```
# E-C; G.1.6; G.4.3; ED-19B-10; ED-21-7
write outcome (outcome, output_path, cwd):
    if outcome.status is success:
        exclusive-create output_path with outcome.result_bytes
        if the write fails: exit 1
        exit 0
        # includes EqualAbsence for a positive nondivisor
    if outcome.status is input-refusal:
        exclusive-create output_path with outcome.error_bytes
        exclusive-create cwd/problems.csv with outcome.csv_bytes
        if either write fails: do not claim exit 2; exit 1
        exit 2
    exclusive-create output_path with outcome.error_bytes if those bytes exist
        and the partial path is still a safe absent ordinary name
    exit 1
```

Exclusive create uses the accepted no-follow create. The child does not rename the partial file. The runner publishes `output.json` after verification.

## 6. What this pseudocode does not do

It does not change `core.py` or `wrapper.py`. It does not implement I-20. It does not fabricate rows for unavailable projects. It does not treat T01 as a real CountResult. It does not claim checkpoint A or §F.8. It does not edit the frozen sorter. It does not authenticate SourceRefs. It does not write a command-line program. It does not package an executable. It does not bind PROJECT-10 real mode.
