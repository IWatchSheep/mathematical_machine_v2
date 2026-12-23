# PROJECT-01 integration pseudocode

**Status: Assignment 20A correction of the Assignment 20 implementation reading.** This is not Python. The library wrapper adds no mathematical branch that is not written here. The accepted core pseudocode remains [`../design/PSEUDOCODE.md`](../design/PSEUDOCODE.md). The Assignment 19B original is [`previous/assignment-19b/PSEUDOCODE.md`](previous/assignment-19b/PSEUDOCODE.md). The Assignment 20 original is [`previous/assignment-20/PSEUDOCODE.md`](previous/assignment-20/PSEUDOCODE.md).

Each step cites a governing passage or is marked **Engineering decision**. The requirements are [`REQUIREMENTS.md`](REQUIREMENTS.md). The fixed values are [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md). The checked containers are [`CONTAINER.md`](CONTAINER.md).

ChatGPT's Assignment 19B acceptance requires a complete preflight pass over the whole request before any mathematical core call. Requirements §7 governs the earlier branch shorthand. The composition-sum overflow guard is the documented exception to that ordering.

Assignment 20 implements sections 1 through 9 only. Section 10 is the later command-line mapping. Section 11 is the later coordinator binding.

## 1. Library wrapper and typed outcome

```
# ED-19B-2; ED-20-1
# WrapperOutcome fields, all exact:
#   status: "success" | "input-refusal" | "internal-failure"
#   result_bytes: canonical result bytes, or absent
#   error_bytes: canonical error document, or absent
#   csv_bytes: problems CSV, or absent
# success: result_bytes present; error_bytes and csv_bytes absent
# input-refusal: error_bytes and csv_bytes present; result_bytes absent
# internal-failure: result_bytes absent; error_bytes present when an
#   error document can be built; csv_bytes present only when a Rejection
#   already carries CSV. RegistryFault has neither document.

wrap (command, request_bytes, trusted_pin, normalization):
    # no argv, no file I/O, no runner call
    if type(command) is not str or command is not one of
            describe, equal-partitions, refine, join-meet, count:
        return input-refusal of unknown command
        # later CLI maps this to exit 2
    if trusted_pin is not an explicit TrustedPin:
        return internal-failure pin failure
        # later CLI maps this to exit 1
        # do not infer the pin from a request-supplied rule digest
    if any TrustedPin field is missing or has the wrong exact type:
        return internal-failure pin failure
        # ED-20A-1; no coercion; Boolean and float declared_n are refused
        # rules_bytes and architecture_bytes are exact bytes, not bytearray
    if normalization is not a trusted NormalizationContext:
        return internal-failure normalization failure
    if normalization.run_id is missing or is not an exact 32-lowercase-hex str:
        return internal-failure normalization failure
    return handle(command, request_bytes, trusted_pin, normalization)
```

`TrustedPin` fields: `rule_set`, `declared_n`, `rules_bytes`, `architecture_bytes`, `rules_sha256`, `architecture_sha256`.

`NormalizationContext` field: `run_id`. The library local marker is `ffffffffffffffffffffffffffffffff`. That token is not a runner `run_id`.

## 2. Four-pin inventory, CHECK, decode, TAG, and SORT

```
handle (command, bytes, trusted_pin, normalization):
    # F-5; F-17; INFRA-03; ED-19A-2; ED-19B-5; ED-19B-8; ED-20-5
    if trusted_pin.rule_set is not one of p01.n1, p01.n4, p01.n6, p01.n12:
        return internal-failure pin failure
        # a caller-created fifth container is not admitted
        # a test-only pin is not a production pin
        # ED-20A-2: APPROVED_PINS is a read-only mapping of read-only rows
    approved ← inventory row of trusted_pin.rule_set
    if trusted_pin.declared_n ≠ approved.declared_n:
        return internal-failure pin failure
    if SHA-256(trusted_pin.rules_bytes) ≠ approved.rules_sha256:
        return internal-failure pin failure
    if SHA-256(trusted_pin.architecture_bytes) ≠ approved.architecture_sha256:
        return internal-failure pin failure
    if trusted_pin.rules_sha256 ≠ approved.rules_sha256:
        return internal-failure pin failure
    if trusted_pin.architecture_sha256 ≠ approved.architecture_sha256:
        return internal-failure pin failure
    n_declared ← approved.declared_n
        # first real invocation: p01.n6
        # four-pin pilot: n_declared is 1, 4, 6, or 12
    report ← check(rule bytes, architecture bytes)
    if report is Rejection or report is not CheckReport or report.passed is false:
        return internal-failure CHECK failure
    rules_document ← read_rules(rule bytes)
    if type(rules_document) is not Document:
        return internal-failure
    registries ← generate(rules_document)
    if registries is not a mapping, or a required bundle is absent:
        return internal-failure
        # ED-20A-3
    request_registry ← registry_for(registries, request bundle of command)
    result_registry ← registry_for(registries, result bundle of command)
        # generate returns a mapping of Schema values
    decoded ← decode_document(bytes, request_registry)
        # INFRA-01; P01.E2
    if decoded is Rejection:
        return input-refusal of that Rejection
    if decoded is RegistryFault:
        return internal-failure of that RegistryFault
    if type(decoded) is not Document:
        return internal-failure
        # no field reads before this exact type check
    if type(decoded.payload) is not Tagged:
        return internal-failure
    tagged_request ← tag(bytes, rules, architecture, pins, request bundle)
    if tagged_request is Rejection:
        return input-refusal of that Rejection
    if tagged_request is RegistryFault:
        return internal-failure
    if type(tagged_request) is not bytes:
        return internal-failure
    sorted_request ← sort(tagged_request, fixture writer context, rules, architecture, pins)
    if sorted_request is Rejection:
        return input-refusal of that Rejection
    if sorted_request is RegistryFault:
        return internal-failure
    if type(sorted_request) is not SortOutcome:
        return internal-failure
        # unexpected SORT type is infrastructure failure
        # no field reads before this exact type check
    if sorted_request.accepted is not an exact Boolean:
        return internal-failure
    if sorted_request.accepted is false:
        if any SORT row is not an exact RejectionRow:
            return internal-failure
        if any row.check is ruleset-not-approved or unauthorized-writer:
            return internal-failure trusted-context failure
            # ED-20A-3; not an input refusal
        return convert remaining SORT rows to input-refusal
        # SORT rows are not Fault objects; ED-19B-6; ED-20-2
    payload ← sorted request payload
    if type(payload) is not Tagged or payload.type is not the request bundle:
        return internal-failure
    return preflight_then_dispatch(
        command, payload, bytes, result_registry, trusted_pin, normalization)
```

INFRA-01 already rejects floats, Booleans in integer fields, JSON null, duplicate keys, unknown fields, oversize documents, depth over 32, and integers over 100 digits. Those are P01.E2. The core is not called.

The fixture writer uses `fingerprint_of_bytes` of the original request bytes. Empty `sources` on input may normalize away. Output omits `sources`.

## 3. Complete preflight, then dispatch

```
preflight_then_dispatch (command, payload, request_bytes, result_registry, trusted_pin, normalization):
    # Requirements §7; ChatGPT 19B implementation reading; ED-20-3
    # This is one complete pass. No core call occurs in this pass.
    collect every malformed mathematical fault of the whole request
        # n < 1, d < 1, cut range, duplicate cut, empty composition,
        # part < 1, describe presence XOR, empty chosen list,
        # empty chains or pairs, missing foreign key, duplicate key,
        # pair of different n
    if any malformed fault exists:
        return input-refusal of those faults
        # a malformed later row never permits a prior partial computation
    if sources is present and sources is nonempty:
        return input-refusal unsupported, no-source pilot
        # ED-19B-4; SORT is not X.V1–X.V4 verification
        # joinmeet_n12_src is a structural SORT specimen, not a wrapper success
        # empty sources may normalize away; the check uses the admitted request
    if any request n or any Chain.n ≠ n_declared:
        return input-refusal unsupported trusted-container scope
        # SORT unit tags do not compare n values
    if command is describe and the request uses compositions:
        for each composition row:
            sum ← sum of parts
            if sum has more than 100 digits:
                return internal-failure representability refusal
                # ED-20-4 exception to the general ordering
                # this guard runs after malformed parts are refused
                # and does not call the core
            if sum ≠ n_declared:
                return input-refusal unsupported trusted-container scope
    apply operational bounds for a supported pinned n
        # count n > 333: internal-failure; unreachable under four pins
        # equal-partitions d absent and n > 333: internal-failure
        # equal-partitions d present and d divides n:
        #     cuts_needed ← n/d - 1
        #     if cuts_needed > 10000: internal-failure
        #     remainder is a size guard only
        # a nondivisor is not a resource refusal
    apply derived-ID length and collision checks
        # length > 64: input-refusal, not truncated
        # join/meet collision with an input chain_id: P01.E1
    apply the conservative result-size guard
        # ED-20A-4; replaces the Assignment 20 formula
        # envelope 1024
        # Chain 256; Block 192; ChainProperties 256
        # Refinement 192; JoinMeet 256; EqualAbsence 512; Count 256
        # describe: 1024 + C × (256 + 256 + n × 192)
        # equal-partitions omitted d: 1024 + n × (256 + 256 + n × 192)
        # equal-partitions divisor: 1024 + 256 + 256 + n × 192
        # equal-partitions nondivisor: 1024 + 512
        # refine: 1024 + P × 192
        # join-meet: 1024 + (C + 2P) × 256 + P × 256
        # count: 1024 + 256
        # if estimated bytes > 1048576: internal-failure
        # with n ≤ 12 and BYTE_LIMIT input the expansion is finite
        # the bound may over-refuse; the exact cap is enforced later by accepted encode
    return dispatch(command, payload, request_bytes, result_registry, trusted_pin, normalization)
        # only now may the accepted core be called
```

A core rejection after these checks is a wrapper defect, because the wire checks should already have refused malformed mathematics.

```
reject P01.E1 (location, message):
    # ED-19B-6
    item ← fault("type-constraint", location, message=message)
    return rejection_package([item])
        # wire kind schema; category InputError
        # do not pass "schema" as the fault class

convert SORT rows (outcome):
    # ED-20-2
    # exact SortOutcome already checked
    for each RejectionRow in outcome.rejections, in listed order:
        location ← "/payload"
        if row.table is nonempty: location ← location + "/" + row.table
        if row.key is nonempty: location ← location + "/" + row.key
        if row.column is nonempty: location ← location + "/" + row.column
        message ← row.check
        if row.reason is nonempty: message ← message + ": " + row.reason
        emit fault("type-constraint", location, message=message)
    if no row was emitted:
        emit fault("type-constraint", "/payload", message="SORT refused the request")
    return rejection_package(those faults)
```

## 4. Shared row helpers after preflight

```
chain from admitted row (row):
    # G.5.1 A; Definition 1.1
    # preflight already refused malformed cuts and n
    return chain_from_cuts(row.n, row.cuts)
        # accepted core; wrapper does not rebuild the chain

chain from admitted composition (row):
    # G.5.1 A; Bijection 2.1
    # preflight already refused empty parts, part < 1, overflow, and pin mismatch
    return chain_from_composition(row.parts)
```

## 5. describe

```
describe (payload):
    # G.5.1 describe; ED-19-5
    # preflight already required presence XOR and a nonempty chosen list
    chains_out ← empty list
    if chains is present:
        for each chain row in primary-key order:
            chain ← chain from admitted row(row)
            append describe_rows(row.chain_id, chain)
    else:
        for each composition row in primary-key order:
            chain ← chain from admitted composition(row)
            append describe_rows(row.chain_id, chain)
    return DescribeResult(chains, blocks, properties)
        # sources omitted; ED-19B-4 no-source pilot

describe_rows (chain_id, chain):
    # OP.DESCRIBE; P01.V1–V4
    chain, blocks, classification ← describe(chain)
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

## 6. equal-partitions

```
equal-partitions (payload):
    # G.5.1 equal-partitions; Bijection 3.1; ED-19A-3; ED-19B-7
    # preflight already checked n, d, pin, ID, cut bound, and size
    n ← payload.n
    if d is absent:
        chains ← equal_partitions(n)
            # accepted core; one chain per positive divisor, divisors ascending
        for each returned chain, in that same order:
            d ← n / block length of that chain
                # the accepted chain already exists; this names the ID
            chain_id ← "eq." + decimal(n) + "." + decimal(d)
            emit describe_rows(chain_id, chain)
        absences ← empty
    else:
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
            result ← equal_partition(n, d)
            if result is NoEqualPartition:
                wrapper defect
            emit describe_rows("eq." + decimal(n) + "." + decimal(d), result)
            absences ← empty
    return EqualPartitionsResult sorted by primary key
```

A nondivisor remains sparse EqualAbsence. A resource refusal is not written as absence. `equal_partition` is not called until the divisor size guard and derived ID have passed.

## 7. refine

```
refine (payload):
    # G.5.1 refine; Definition 3.2; P01.V5
    # preflight already required unique keys, nonempty lists, foreign keys, and same n
    index ← map chain_id to chain from admitted row
    for each pair in pair_id order:
        emit Refinement(
            pair_id,
            refines(index[a], index[b]),
            refines(index[b], index[a]))
            # accepted refines; false is a result, not an error
            # do not copy ChainPair SourceRefs onto Refinement as pair links
    return RefineResult
        # sources omitted; ED-19B-4
```

## 8. join-meet

```
join-meet (payload):
    # G.5.1 join-meet; Definition 3.2; P01.V7; ED-19-3; ED-19-6
    # Boolean join and meet, not equal_partition_join
    # preflight already required unique keys, foreign keys, same n, ID length, and collision
    index ← map chain_id to chain from admitted row
    emit every input Chain row
        # no-source pilot: copied rows carry no SourceRef
    for each pair in pair_id order:
        join_id ← "join." + pair_id
        meet_id ← "meet." + pair_id
        join_chain ← boolean_join(index[a], index[b])
        meet_chain ← boolean_meet(index[a], index[b])
        emit Chain(join_id, n, join_chain.cuts)
        emit Chain(meet_id, n, meet_chain.cuts)
        emit JoinMeet(pair_id, join_id, meet_id)
    return JoinMeetResult with chains sorted by chain_id
        # sources omitted; ED-19B-4
```

## 9. count

```
count (payload):
    # G.5.1 count; Bijection 2.1; Bijection 3.1; P01.V8; ED-19A-3; ED-19B-7
    # first real coordinator command: P01.count
    # preflight already checked n, pin, and n ≤ 333
    n ← payload.n
    partitions ← partition_count(n)
    equal_partitions ← equal_partition_count(n)
        # accepted core; no listing of 2^(n-1) chains
    emit Count(n, partitions, equal_partitions)
        # rule-set table name Count; bundle CountResult; F-2
        # n carries unit(N); partitions and equal_partitions are dimensionless
    return CountResult(counts)
```

The worked example is `n = 6`, partitions 32, equal_partitions 4 (G.4.4 worked example 1). Container `p01.n6`.

## 10. Encode success

```
encode success (bundle, payload, request_bytes, result_registry, trusted_pin, normalization):
    # G.4.3; E-D.5; INFRA-02 provenance check; ED-19-8; ED-19B-9; ED-20-1
    omit sources
        # no-source pilot; empty sources are omitted
    tagged_result ← tag(canonical result without provenance, rules, architecture, pins, bundle)
    if tagged_result is Rejection:
        return internal-failure of that Rejection
        # result-encode Rejection is not an input Rejection
    if tagged_result is RegistryFault:
        return internal-failure
    if type(tagged_result) is not bytes:
        return internal-failure
    sorted_result ← sort(
        tagged_result,
        invocation writer P01 command normalization.run_id,
        ...)
        # library: normalization.run_id is the local marker
        #   ffffffffffffffffffffffffffffffff
        # that marker is not a runner run_id
    if type(sorted_result) is not SortOutcome or sorted_result.accepted is not true:
        return internal-failure
    if type(sorted_result.payload) is not Tagged
            or sorted_result.payload.type is not the result bundle:
        return internal-failure
    provenance ← producer P01, interface_version 1.0.0, artifact_version 1.0.0,
                 inputs [("input.json", fingerprint_of_bytes(request_bytes))]
    encoded ← encode_document(
        incoming(project01.io, 1.0.0, sorted payload, provenance),
        result_registry)
        # constructors: incoming, tagged, provenance; not Incoming(...)
    if encoded is Rejection:
        return internal-failure of that Rejection
        # includes byte-size and digit-size Rejection
        # truncated output is not trusted
    if encoded is RegistryFault:
        return internal-failure
    if type(encoded) is not bytes:
        return internal-failure
    if length(encoded) > 1048576:
        return internal-failure
    return success of encoded
```

## 11. Later command-line mapping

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
    if outcome.status is success:
        write outcome.result_bytes to output-path
        if the write fails: exit 1
        exit 0
    if outcome.status is input-refusal:
        write outcome.error_bytes to output-path
        write outcome.csv_bytes as problems.csv
        if either write fails: do not claim exit 2; exit 1
        exit 2
    write outcome.error_bytes to output-path if possible
    exit 1
```

The accepted runner supplies no extra arguments. STORE still uses the coordinator sealed invocation.

## 12. Coordinator binding, later gate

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

## 13. What this pseudocode does not do

It does not change `core.py`. It does not implement I-20. It does not fabricate rows for unavailable projects. It does not treat T01 as a real CountResult. It does not claim checkpoint A or §F.8. It does not edit the frozen sorter. It does not truncate identifiers. It does not authenticate SourceRefs in this pilot. It does not write a command-line program. It does not admit a test-only pin through the production adapter.
