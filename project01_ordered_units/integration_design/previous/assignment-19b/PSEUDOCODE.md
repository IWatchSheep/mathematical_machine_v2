# PROJECT-01 integration pseudocode

**Status: Assignment 19B design revision.** This is not Python. A later implementation adds no mathematical branch that is not written here. The accepted core pseudocode remains [`../design/PSEUDOCODE.md`](../design/PSEUDOCODE.md).

Each step cites a governing passage or is marked **Engineering decision**. The requirements are [`REQUIREMENTS.md`](REQUIREMENTS.md). The fixed values are [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md). The checked containers are [`CONTAINER.md`](CONTAINER.md).

The next implementation gate, after design approval and a separate authorization, is the library wrapper only. Sections 1 through 9 specify that library. Section 10 is the later command-line mapping. Section 11 is the later coordinator binding.

## 1. Library wrapper

```
wrap (command, request_bytes, trusted_pin, normalization):
    # ED-19B-2; ED-19B-5; ED-19B-9
    # no argv, no file I/O, no runner call
    if command is not one of describe, equal-partitions, refine, join-meet, count:
        return unsupported-command rejection
        # later CLI maps this to exit 2
    if trusted_pin is not an explicit selected container:
        return pin failure
        # later CLI maps this to exit 1
        # do not infer the pin from a request-supplied rule digest
    if normalization is not a trusted context:
        return normalization failure
    return handle(command, request_bytes, trusted_pin, normalization)
```

The library returns canonical result bytes, or a rejection that carries error bytes and, for an input refusal, problems CSV bytes. It does not write those bytes.

## 2. Trusted container, decode, TAG, and SORT

```
handle (command, bytes, trusted_pin, normalization):
    # F-5; F-17; INFRA-03; ED-19A-2; ED-19B-5; ED-19B-8
    n_declared ← declared N of trusted_pin
        # first real invocation: p01.n6
        # four-pin pilot: n_declared is 1, 4, 6, or 12
    verify rules SHA-256 and architecture SHA-256 against trusted_pin
    if either digest fails:
        return pin failure
    report ← check(rule bytes, architecture bytes)
    if report is Rejection or report is not CheckReport or report.passed is false:
        return pin or CHECK failure
    registries ← generate(checked rules)
    request_registry ← registry_for(registries, request bundle of command)
    result_registry ← registry_for(registries, result bundle of command)
        # generate returns a mapping of Schema values
    decoded ← decode_document(bytes, request_registry)
        # INFRA-01; P01.E2
    if decoded is Rejection:
        return decoded
    if decoded is RegistryFault:
        return decoded
    if type(decoded) is not Document:
        return infrastructure refusal
    tagged_request ← tag(bytes, rules, architecture, pins, request bundle)
    if tagged_request is Rejection:
        return tagged_request
    if type(tagged_request) is not bytes:
        return infrastructure refusal
    sorted_request ← sort(tagged_request, fixture writer context, rules, architecture, pins)
    if sorted_request is Rejection or RegistryFault:
        return sorted_request
    if sorted_request is not SortOutcome or sorted_request.accepted is false:
        return convert SORT rows to exchange rejection
        # SORT rows are not Fault objects; ED-19B-6
    payload ← sorted request payload
    if request n or any Chain.n ≠ n_declared:
        reject unsupported trusted-container scope
        # SORT unit tags do not compare n values
    if sources is present and sources is nonempty:
        reject unsupported, no-source pilot
        # ED-19B-4; SORT is not X.V1–X.V4 verification
        # joinmeet_n12_src is a structural SORT specimen, not a wrapper success
    return dispatch(command, payload, bytes, result_registry, trusted_pin, normalization)
```

INFRA-01 already rejects floats, Booleans in integer fields, JSON null, duplicate keys, unknown fields, oversize documents, depth over 32, and integers over 100 digits. Those are P01.E2. The core is not called.

## 3. Shared row checks

```
require unique keys (rows, key):
    # G.1.1; G.1.5
    if two rows share a primary key:
        reject P01.E1

require chain row (row):
    # G.5.1 A; Definition 1.1
    if n < 1: reject P01.E1
    if n ≠ n_declared: reject unsupported trusted-container scope
    if cuts is not strictly increasing: reject P01.E1
    if any cut is outside 1 .. n-1: reject P01.E1
    if any cut is repeated: reject P01.E1
    return chain_from_cuts(n, cuts)
        # accepted core; wrapper does not rebuild the chain

require composition row (row):
    # G.5.1 A; Bijection 2.1; ED-19-5; ED-19B-7
    if parts is empty: reject P01.E1
    if any part < 1: reject P01.E1
    sum ← sum of parts
    if sum has more than 100 digits: representability refusal
    if sum ≠ n_declared: reject unsupported trusted-container scope
    chain ← chain_from_composition(parts)
    return chain
```

A core rejection after these checks is a wrapper defect, because the wire checks should already have refused malformed mathematics.

```
reject P01.E1 (location, message):
    # ED-19B-6
    item ← fault("type-constraint", location, message=message)
    return rejection_package([item])
        # wire kind schema; category InputError
        # do not pass "schema" as the fault class
```

## 4. describe

```
describe (payload):
    # G.5.1 describe; ED-19-5
    has_chains ← chains is present
    has_compositions ← compositions is present
    if has_chains = has_compositions:
        reject P01.E1
        # presence XOR; a present empty list still counts as present
    if the chosen list is empty:
        reject P01.E1
    chains_out ← empty list
    if has_chains:
        require unique keys(chains, chain_id)
        for each chain row in primary-key order:
            chain ← require chain row(row)
            append describe_rows(row.chain_id, chain)
    else:
        require unique keys(compositions, chain_id)
        for each composition row in primary-key order:
            chain ← require composition row(row)
            append describe_rows(row.chain_id, chain)
    return DescribeResult(chains, blocks, properties)
        # sources omitted; ED-19B-4 no-source pilot

describe_rows (chain_id, chain):
    # OP.DESCRIBE; P01.V1–V4
    blocks, classification ← describe(chain)[1], describe(chain)[2]
        # accepted describe returns (chain, blocks, classification)
    emit Chain(chain_id, chain.N, chain.cuts)
    for each block:
        emit Block(chain_id, block.index, block.left_boundary, block.length)
    emit ChainProperties(
        chain_id,
        classification.block_count,
        classification.is_equal,
        classification.block_length only when is_equal,
        classification.composition)
```

Unequal blocks are a successful classification, not an error (section C).

## 5. equal-partitions

```
equal-partitions (payload):
    # G.5.1 equal-partitions; Bijection 3.1; ED-19A-3; ED-19B-7
    n ← payload.n
    if n < 1: reject P01.E1
    if n ≠ n_declared: reject unsupported trusted-container scope
    if d is absent:
        if n > 333: representability refusal
            # operational bound; not absence
            # unreachable under the four production pins
        chains ← equal_partitions(n)
            # accepted core; one chain per positive divisor, divisors ascending
        for each divisor d in that same order:
            chain_id ← "eq." + decimal(n) + "." + decimal(d)
            if length(chain_id) > 64: reject unsupported
            emit describe_rows(chain_id, chain of that divisor)
        absences ← empty
    else:
        if d < 1: reject P01.E1
        remainder ← n modulo d
            # size guard only; not a second mathematical algorithm
        if remainder ≠ 0:
            result ← equal_partition(n, d)
                # accepted core returns NoEqualPartition immediately
            if result is not NoEqualPartition:
                wrapper defect
            emit EqualAbsence(n, d, no-equal-partition, "d does not divide n")
            chains, blocks, properties ← empty
        else:
            chain_id ← "eq." + decimal(n) + "." + decimal(d)
            if length(chain_id) > 64: reject unsupported
            cuts_needed ← (n divided by d) - 1
            if cuts_needed > 10000: representability refusal
                # conservative size guard; equal_partition is not called
            if estimated result bytes exceed 1048576: representability refusal
            result ← equal_partition(n, d)
            if result is NoEqualPartition:
                wrapper defect
            emit describe_rows(chain_id, result)
            absences ← empty
    return EqualPartitionsResult sorted by primary key
```

A nondivisor remains sparse EqualAbsence. A resource refusal is not written as absence.

## 6. refine

```
refine (payload):
    # G.5.1 refine; Definition 3.2; P01.V5
    require unique keys(chains, chain_id)
    require unique keys(pairs, pair_id)
    if chains is empty or pairs is empty: reject P01.E1
    index ← map chain_id to require chain row
    for each pair in pair_id order:
        if a_chain_id or b_chain_id is missing: reject P01.E1
        if index[a].N ≠ index[b].N: reject P01.E1
        emit Refinement(
            pair_id,
            refines(index[a], index[b]),
            refines(index[b], index[a]))
            # accepted refines; false is a result, not an error
            # do not copy ChainPair SourceRefs onto Refinement as pair links
    return RefineResult
        # sources omitted; ED-19B-4
```

## 7. join-meet

```
join-meet (payload):
    # G.5.1 join-meet; Definition 3.2; P01.V7; ED-19-3; ED-19-6
    # Boolean join and meet, not equal_partition_join
    require unique keys(chains, chain_id)
    require unique keys(pairs, pair_id)
    if chains is empty or pairs is empty: reject P01.E1
    index ← map chain_id to require chain row
    emit every input Chain row
        # no-source pilot: copied rows carry no SourceRef
    for each pair in pair_id order:
        if a_chain_id or b_chain_id is missing: reject P01.E1
        if the two chains have different n: reject P01.E1
        join_id ← "join." + pair_id
        meet_id ← "meet." + pair_id
        if length(join_id) > 64 or length(meet_id) > 64: reject unsupported
        if join_id or meet_id collides with an input chain_id: reject P01.E1
        join_chain ← boolean_join(index[a], index[b])
        meet_chain ← boolean_meet(index[a], index[b])
        emit Chain(join_id, n, join_chain.cuts)
        emit Chain(meet_id, n, meet_chain.cuts)
        emit JoinMeet(pair_id, join_id, meet_id)
    return JoinMeetResult with chains sorted by chain_id
        # sources omitted; ED-19B-4
```

## 8. count

```
count (payload):
    # G.5.1 count; Bijection 2.1; Bijection 3.1; P01.V8; ED-19A-3; ED-19B-7
    # first real coordinator command: P01.count
    n ← payload.n
    if n < 1: reject P01.E1
    if n ≠ n_declared: reject unsupported trusted-container scope
    if n > 333: representability refusal
        # 2^(n-1) would exceed 100 digits; core is not called
        # unreachable under the four production pins
    partitions ← partition_count(n)
    equal_partitions ← equal_partition_count(n)
        # accepted core; no listing of 2^(n-1) chains
    emit Count(n, partitions, equal_partitions)
        # rule-set table name Count; bundle CountResult; F-2
        # n carries unit(N); partitions and equal_partitions are dimensionless
    return CountResult(counts)
```

The worked example is `n = 6`, partitions 32, equal_partitions 4 (G.4.4 worked example 1). Container `p01.n6`.

## 9. Encode success

```
encode success (bundle, payload, request_bytes, result_registry, trusted_pin, normalization):
    # G.4.3; E-D.5; INFRA-02 provenance check; ED-19-8; ED-19B-9
    omit sources
        # no-source pilot; empty sources are omitted
    tagged_result ← tag(canonical result without provenance, rules, architecture, pins, bundle)
    if tagged_result is Rejection:
        return tagged_result as internal encode refusal
    if type(tagged_result) is not bytes:
        return infrastructure refusal
    sorted_result ← sort(
        tagged_result,
        invocation writer P01 command normalization.run_id,
        ...)
        # library: normalization.run_id is the local marker
        #   ffffffffffffffffffffffffffffffff
        # that marker is not a runner run_id
    if sorted_result is not SortOutcome or sorted_result.accepted is false:
        return internal refusal
    provenance ← producer P01, interface_version 1.0.0, artifact_version 1.0.0,
                 inputs [("input.json", fingerprint_of_bytes(request_bytes))]
    encoded ← encode_document(
        incoming(project01.io, 1.0.0, sorted payload, provenance),
        result_registry)
        # constructors: incoming, tagged, provenance; not Incoming(...)
    if encoded is Rejection:
        return encoded as internal encode refusal
        # includes byte-size and digit-size Rejection
    if encoded is RegistryFault:
        return encoded
    if type(encoded) is not bytes:
        return infrastructure refusal
    return encoded
```

## 10. Later command-line mapping

```
# Not executed by this assignment. Not the next implementation gate.
run command (argv, cwd):
    # G.4.3; INFRA-02 execute contract; E-B.1; ED-19B-3; ED-19B-10
    # cwd is the fresh runner directory. It is not a search path.
    # --output is the runner partial path output.json.partial
    if argv after the executable is not exactly five tokens:
        command, --input, input-path, --output, output-path:
        write nothing trusted
        exit 1
    if command is not one of describe, equal-partitions, refine, join-meet, count:
        write error document to output-path
        write problems.csv in cwd
        exit 2
    run_id ← basename of cwd
    if run_id is not 32 lowercase hex digits:
        write nothing trusted
        exit 1
        # runner-chosen run_id; not the library local marker
    trusted_pin ← independently pinned container for the request n
        # explicit selection; not inferred from a request digest
    bytes ← read input-path as ordinary bytes
    if the read fails:
        exit 1, error document if possible
    outcome ← wrap(command, bytes, trusted_pin, invocation context with run_id)
    if outcome is result bytes:
        write those bytes to output-path
        if the write fails: exit 1
        exit 0
    if outcome is input rejection:
        write error bytes to output-path
        write problems.csv
        if either write fails: do not claim exit 2; exit 1
        exit 2
    write error document to output-path if possible
    exit 1
```

The accepted runner supplies no extra arguments. STORE still uses the coordinator sealed invocation.

## 11. Coordinator binding, later gate

```
# Not executed by this assignment.
# See COORDINATOR_EXTENSION.md.
# Configuration alone cannot activate real mode.
# Until a separately reviewed extension and packaging:
#   P01.count remains not-run / not-integrated
#   T01 is unchanged
#   I-20 remains pending
```

The coordinator never calls the core in-process (PROJECT-10 INTERFACE; E-B).

## 12. What this pseudocode does not do

It does not change `core.py`. It does not implement I-20. It does not fabricate rows for unavailable projects. It does not treat T01 as a real CountResult. It does not claim checkpoint A or §F.8. It does not edit the frozen sorter. It does not truncate identifiers. It does not authenticate SourceRefs in this pilot. It does not write wrapper Python.
