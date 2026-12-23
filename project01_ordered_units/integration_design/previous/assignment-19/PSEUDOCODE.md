# PROJECT-01 integration pseudocode

**Status: Assignment 19 design. Awaiting ChatGPT's independent flowchart.** This is not Python. A later implementation adds no mathematical branch that is not written here. The accepted core pseudocode remains [`../design/PSEUDOCODE.md`](../design/PSEUDOCODE.md).

Each step cites a governing passage or is marked **Engineering decision**. The requirements are [`REQUIREMENTS.md`](REQUIREMENTS.md). The fixed values are [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md).

## 1. Process start

```
run command (argv, cwd):
    # G.4.3; INFRA-02 execute contract; E-B.1
    # cwd is the fresh runner directory. It is not a search path.
    if argv is not exactly: command, --input, input-path, --output, output-path:
        write nothing trusted
        exit 1
    if command is not one of describe, equal-partitions, refine, join-meet, count:
        write error document and problems CSV
        exit 2
    bytes ← read input-path as ordinary bytes
    return handle(command, bytes, output-path)
```

**Engineering decision.** Argument order follows the accepted runner. The historical G.4.3 line is the same four tokens.

## 2. Decode

```
handle (command, bytes, output-path):
    registry ← generate(checked PROJECT-01 rules) then registry_for(bundle of command)
        # INFRA-03; G.4.4
    decoded ← decode_document(bytes, registry)
        # INFRA-01; P01.E2
    if decoded is Rejection:
        write decoded.error_bytes to the error path required by the runner
        write decoded.csv_bytes as the problems CSV
        exit 2
    if decoded is RegistryFault:
        exit 1
    payload ← decoded.payload
    return dispatch(command, payload, bytes, output-path)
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
    if cuts is not strictly increasing: reject P01.E1
    if any cut is outside 1 .. n-1: reject P01.E1
    if any cut is repeated: reject P01.E1
    return chain_from_cuts(n, cuts)
        # accepted core; wrapper does not rebuild the chain

require composition row (row):
    # G.5.1 A; Bijection 2.1; ED-19-5
    if parts is empty: reject P01.E1
    if any part < 1: reject P01.E1
    return chain_from_composition(parts)
        # N is the sum of parts
```

A core rejection after these checks is exit 1, because the wire checks should already have refused malformed mathematics.

## 4. describe

```
describe (payload):
    # G.5.1 describe; ED-19-5
    has_chains ← chains present and non-empty
    has_compositions ← compositions present and non-empty
    if has_chains = has_compositions:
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
    return DescribeResult(chains, blocks, properties, sources)
        # sources copied or empty; G.1.4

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
    # G.5.1 equal-partitions; Bijection 3.1
    n ← payload.n
    if n < 1: reject P01.E1
    if d is absent:
        chains ← equal_partitions(n)
            # accepted core; one chain per positive divisor, divisors ascending
        for each divisor d in that same order:
            chain_id ← "eq." + decimal(n) + "." + decimal(d)
                # ED-19-6
            emit describe_rows(chain_id, chain of that divisor)
        absences ← empty
    else:
        if d < 1: reject P01.E1
        result ← equal_partition(n, d)
        if result is NoEqualPartition:
            # F.2.3; E-C; G.1.6; ED-19-9
            # not P01.E1, despite the historical G.5.1 F phrase
            emit EqualAbsence(n, d, no-equal-partition, "d does not divide n")
            chains, blocks, properties ← empty
        else:
            emit describe_rows("eq." + decimal(n) + "." + decimal(d), result)
            absences ← empty
    return EqualPartitionsResult sorted by primary key
```

## 6. refine

```
refine (payload):
    # G.5.1 refine; Definition 3.2; P01.V5
    require unique keys(chains, chain_id)
    require unique keys(pairs, pair_id)
    index ← map chain_id to require chain row
    for each pair in pair_id order:
        if a_chain_id or b_chain_id is missing: reject P01.E1
        if index[a].N ≠ index[b].N: reject P01.E1
        emit Refinement(
            pair_id,
            refines(index[a], index[b]),
            refines(index[b], index[a]))
            # accepted refines; false is a result, not an error
    return RefineResult
```

## 7. join-meet

```
join-meet (payload):
    # G.5.1 join-meet; Definition 3.2; P01.V7; ED-19-3
    # Boolean join and meet, not equal_partition_join
    require unique keys(chains, chain_id)
    require unique keys(pairs, pair_id)
    index ← map chain_id to require chain row
    emit every input Chain row
    for each pair in pair_id order:
        if a_chain_id or b_chain_id is missing: reject P01.E1
        if the two chains have different n: reject P01.E1
        join_id ← "join." + pair_id
        meet_id ← "meet." + pair_id
        if join_id or meet_id collides with an input chain_id: reject P01.E1
        join_chain ← boolean_join(index[a], index[b])
        meet_chain ← boolean_meet(index[a], index[b])
        emit Chain(join_id, n, join_chain.cuts)
        emit Chain(meet_id, n, meet_chain.cuts)
        emit JoinMeet(pair_id, join_id, meet_id)
    return JoinMeetResult with chains sorted by chain_id
```

## 8. count

```
count (payload):
    # G.5.1 count; Bijection 2.1; Bijection 3.1; P01.V8
    # first real coordinator command: P01.count
    n ← payload.n
    if n < 1: reject P01.E1
    partitions ← partition_count(n)
    equal_partitions ← equal_partition_count(n)
        # accepted core; no listing of 2^(n-1) chains
    emit Count(n, partitions, equal_partitions)
        # rule-set table name Count; bundle CountResult; F-2
    return CountResult(counts, sources)
```

The worked example is `n = 6`, partitions 32, equal_partitions 4 (G.4.4 worked example 1).

## 9. Encode success

```
write success (bundle, payload, request_bytes, output-path):
    # G.4.3; E-D.5; INFRA-02 provenance check; ED-19-8
    provenance ← producer P01, interface_version 1.0.0, artifact_version 1.0.0,
                 inputs [("input.json", fingerprint_of_bytes(request_bytes))]
    encoded ← encode_document(Incoming(project01.io, 1.0.0, payload, provenance), registry)
    if encoded is Rejection because the canonical document exceeds 1048576 bytes:
        exit 1
        # ED limit; core domain unchanged
    write encoded to output-path
        # the runner's partial path
    exit 0
```

## 10. Coordinator binding, later gate

```
# Not executed by this assignment.
# PROJECT-10 real mode, after packaging and integration authorization:
#   availability of P01.count becomes a real artifact binding
#   run_machine prepares CountRequest through INFRA-03 store input
#   Runner.prepare / execute / publish invoke the artifact
#   store output publishes CountResult
#   the report records the actual run_id
# Until then:
#   P01.count remains not-run / not-integrated
#   T01 is unchanged
#   I-20 remains pending
```

The coordinator never calls the core in-process (PROJECT-10 INTERFACE; E-B).

## 11. What this pseudocode does not do

It does not change `core.py`. It does not implement I-20. It does not fabricate rows for unavailable projects. It does not treat T01 as a real CountResult. It does not claim checkpoint A or §F.8.
