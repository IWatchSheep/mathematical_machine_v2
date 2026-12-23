"""PROJECT-01 library wrapper.

Assignment 20A. Library adapter only. No argv, no file I/O, no
subprocess, no packaging, and no coordinator call. Mathematics is
imported from the accepted core. Data organization uses the accepted
exchange and sorter.

The commented contract is integration_design/PSEUDOCODE.md.
"""

from __future__ import annotations

import hashlib
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from machine_exchange import (
    BYTE_LIMIT,
    Document,
    RegistryFault,
    Rejection,
    Tagged,
    decode_document,
    encode_document,
    fault,
    fingerprint_of_bytes,
    incoming,
    input_item,
    provenance,
    rejection_package,
    tagged,
)
from machine_sorter import check, generate, sort, tag
from machine_sorter.container import read_rules
from machine_sorter.generate import registry_for
from machine_sorter.sort import SortOutcome
from machine_sorter.support import CheckReport, RejectionRow, WriterContext
from project01_ordered_units.core import (
    Chain,
    NoEqualPartition,
    boolean_join,
    boolean_meet,
    chain_from_composition,
    chain_from_cuts,
    describe,
    equal_partition,
    equal_partition_count,
    equal_partitions,
    partition_count,
    refines,
)

COMMANDS = (
    "describe",
    "equal-partitions",
    "refine",
    "join-meet",
    "count",
)
REQUEST_BUNDLES = {
    "describe": "DescribeRequest",
    "equal-partitions": "EqualPartitionsRequest",
    "refine": "RefineRequest",
    "join-meet": "JoinMeetRequest",
    "count": "CountRequest",
}
RESULT_BUNDLES = {
    "describe": "DescribeResult",
    "equal-partitions": "EqualPartitionsResult",
    "refine": "RefineResult",
    "join-meet": "JoinMeetResult",
    "count": "CountResult",
}
LOCAL_MARKER = "ffffffffffffffffffffffffffffffff"
COUNT_N_LIMIT = 333
CUT_LIMIT = 10000
RESULT_BYTE_LIMIT = BYTE_LIMIT
SCHEMA_ID = "project01.io"
SCHEMA_VERSION = "1.0.0"
INTERFACE_VERSION = "1.0.0"
ARTIFACT_VERSION = "1.0.0"
INFRASTRUCTURE_SORT_CHECKS = frozenset({
    "ruleset-not-approved",
    "unauthorized-writer",
})

# Approved four-pin inventory. ED-20-5; ED-20A-2.
# Nested MappingProxyType rows are the authority. Lookup remains public.
_APPROVED_PIN_ROWS = {
    "p01.n1": MappingProxyType({
        "declared_n": 1,
        "rules_sha256": "4ed8728253e2d95d960529ff6ec9609eef6b6a10b4fa34c7314fa95b5622c0a5",
        "architecture_sha256": "6311cb60b8ecfba1e202396ece63488d59e986d766d2847ef0890e704db8e4a0",
    }),
    "p01.n4": MappingProxyType({
        "declared_n": 4,
        "rules_sha256": "2b7ee82c12ffc1289688604322a89a351a590a1f0d282ee4a17fd5838d4e88f4",
        "architecture_sha256": "178e905e1bc63ca574950f48d5a4ad62d483d98ffc3a83969c227896b66e163b",
    }),
    "p01.n6": MappingProxyType({
        "declared_n": 6,
        "rules_sha256": "6421f9f09db02abd8263fbbbea59bb6f154723a800bf65a2d80c72af75b081ee",
        "architecture_sha256": "8106058f0463d4ee508afd5445529140019f4e4388bf6dbfe0a07679efefb1bb",
    }),
    "p01.n12": MappingProxyType({
        "declared_n": 12,
        "rules_sha256": "1873cb80940eb3e2cc09172bb66c32c2af65c6ff164a94df8bc1df5e0c1cb385",
        "architecture_sha256": "ae2852ce4854f695b8c2aa1612cb7122fe078fb48efb43f2e12dc3ae93142226",
    }),
}
APPROVED_PINS = MappingProxyType(_APPROVED_PIN_ROWS)


@dataclass(frozen=True)
class TrustedPin:
    """Explicit trusted container identity and bytes. ED-19B-5."""

    rule_set: str
    declared_n: int
    rules_bytes: bytes
    architecture_bytes: bytes
    rules_sha256: str
    architecture_sha256: str


@dataclass(frozen=True)
class NormalizationContext:
    """Trusted normalization context. ED-19B-9."""

    run_id: str


@dataclass(frozen=True)
class WrapperOutcome:
    """Typed library outcome. ED-20-1."""

    status: str
    result_bytes: bytes | None = None
    error_bytes: bytes | None = None
    csv_bytes: bytes | None = None


class _Faults(Exception):
    def __init__(self, items):
        self.items = items


def wrap(command, request_bytes, trusted_pin, normalization):
    """Admit one request and return a typed outcome. No file I/O."""

    try:
        if type(command) is not str or command not in COMMANDS:
            return _input_faults([
                fault("type-constraint", "/command", message="unknown command"),
            ])
        if type(trusted_pin) is not TrustedPin:
            return _internal_message("trusted pin is required")
        if not _pin_fields_ok(trusted_pin):
            return _internal_message("trusted pin fields are invalid")
        if type(normalization) is not NormalizationContext:
            return _internal_message("trusted normalization context is required")
        if not _normalization_ok(normalization):
            return _internal_message("normalization run_id is not 32 lowercase hex")
        if type(request_bytes) is not bytes:
            return _internal_message("request bytes are required")
        return _handle(command, request_bytes, trusted_pin, normalization)
    except (TypeError, ValueError, KeyError, AttributeError):
        # ED-20A-3: anticipated API exceptions become internal-failure.
        # BaseException is not caught.
        return _internal_message("wrapper boundary exception")


def count_within_limit(n, limit=COUNT_N_LIMIT):
    """Production count bound. Tests may pass a labeled test-only limit."""

    return type(n) is int and n <= limit


def cuts_within_limit(n, d, limit=CUT_LIMIT):
    """Divisor cut bound. Remainder is a size guard only."""

    if type(n) is not int or type(d) is not int or d < 1:
        return False
    if n % d != 0:
        return True
    return (n // d) - 1 <= limit


def conservative_result_bytes(command, payload, declared_n):
    """Finite expansion estimate for the four-pin pilot. ED-20A-4."""

    n = declared_n if type(declared_n) is int and declared_n >= 1 else 12
    if command == "count":
        return 1024 + 256
    if command == "describe":
        rows = _maybe(payload, "chains")
        if rows is None:
            rows = _maybe(payload, "compositions") or ()
        return 1024 + len(rows) * (256 + 256 + n * 192)
    if command == "equal-partitions":
        d = _maybe(payload, "d")
        if d is None:
            return 1024 + n * (256 + 256 + n * 192)
        if type(d) is int and d >= 1 and n % d == 0:
            return 1024 + 256 + 256 + n * 192
        return 1024 + 512
    if command == "refine":
        pairs = _maybe(payload, "pairs") or ()
        return 1024 + len(pairs) * 192
    if command == "join-meet":
        chains = _maybe(payload, "chains") or ()
        pairs = _maybe(payload, "pairs") or ()
        return 1024 + (len(chains) + (2 * len(pairs))) * 256 + len(pairs) * 256
    return 1024 + 256


def _pin_fields_ok(trusted_pin):
    """Exact TrustedPin field types. ED-20A-1. No coercion."""

    try:
        rule_set = trusted_pin.rule_set
        declared_n = trusted_pin.declared_n
        rules_bytes = trusted_pin.rules_bytes
        architecture_bytes = trusted_pin.architecture_bytes
        rules_sha256 = trusted_pin.rules_sha256
        architecture_sha256 = trusted_pin.architecture_sha256
    except AttributeError:
        return False
    if type(rule_set) is not str:
        return False
    if type(declared_n) is not int or declared_n < 1:
        return False
    if type(rules_bytes) is not bytes or type(architecture_bytes) is not bytes:
        return False
    if type(rules_sha256) is not str or type(architecture_sha256) is not str:
        return False
    return True


def _normalization_ok(normalization):
    """Exact NormalizationContext field types. ED-20A-1."""

    try:
        run_id = normalization.run_id
    except AttributeError:
        return False
    return _run_id_ok(run_id)


def _handle(command, request_bytes, trusted_pin, normalization):
    approved = APPROVED_PINS.get(trusted_pin.rule_set)
    if approved is None:
        return _internal_message("pin is not in the approved four-pin inventory")
    if trusted_pin.declared_n != approved["declared_n"]:
        return _internal_message("pin declared N does not match the inventory")
    rules_digest = hashlib.sha256(trusted_pin.rules_bytes).hexdigest()
    architecture_digest = hashlib.sha256(trusted_pin.architecture_bytes).hexdigest()
    if rules_digest != approved["rules_sha256"]:
        return _internal_message("rule bytes do not match the approved pin")
    if architecture_digest != approved["architecture_sha256"]:
        return _internal_message("architecture bytes do not match the approved pin")
    if trusted_pin.rules_sha256 != approved["rules_sha256"]:
        return _internal_message("trusted rule digest does not match the approved pin")
    if trusted_pin.architecture_sha256 != approved["architecture_sha256"]:
        return _internal_message("trusted architecture digest does not match the approved pin")

    report = check(trusted_pin.rules_bytes, trusted_pin.architecture_bytes)
    if type(report) is Rejection:
        return _internal_rejection(report)
    if type(report) is RegistryFault:
        return _internal_registry(report)
    if type(report) is not CheckReport or report.passed is not True:
        return _internal_message("CHECK failed")

    rules_document = read_rules(trusted_pin.rules_bytes)
    if type(rules_document) is not Document:
        return _from_admission(rules_document, internal=True)
    registries = generate(rules_document)
    request_bundle = REQUEST_BUNDLES[command]
    result_bundle = RESULT_BUNDLES[command]
    if not isinstance(registries, Mapping):
        return _internal_message("generate did not return a mapping")
    if request_bundle not in registries or result_bundle not in registries:
        return _internal_message("generated registry is missing a required bundle")
    request_registry = registry_for(registries, request_bundle)
    result_registry = registry_for(registries, result_bundle)

    decoded = decode_document(request_bytes, request_registry)
    if type(decoded) is Rejection:
        return _input_rejection(decoded)
    if type(decoded) is RegistryFault:
        return _internal_registry(decoded)
    if type(decoded) is not Document:
        return _internal_message("decode did not return a Document")
    if type(decoded.payload) is not Tagged:
        return _internal_message("decoded payload is not Tagged")

    admitted = decoded.payload
    if _sources_nonempty(admitted):
        return _input_faults([
            fault(
                "type-constraint",
                "/payload/sources",
                message="nonempty SourceRefs are unsupported in the no-source pilot",
            ),
        ])

    tagged_request = tag(
        request_bytes,
        trusted_pin.rules_bytes,
        trusted_pin.architecture_bytes,
        trusted_pin.rules_sha256,
        trusted_pin.architecture_sha256,
        request_bundle,
    )
    if type(tagged_request) is Rejection:
        return _input_rejection(tagged_request)
    if type(tagged_request) is RegistryFault:
        return _internal_registry(tagged_request)
    if type(tagged_request) is not bytes:
        return _internal_message("TAG did not return bytes")

    sorted_request = sort(
        tagged_request,
        WriterContext(
            "fixture",
            trusted_pin.rules_sha256,
            command=command,
            fixture_document_sha256=fingerprint_of_bytes(request_bytes),
            to_stage="P01." + command,
        ),
        trusted_pin.rules_bytes,
        trusted_pin.architecture_bytes,
        trusted_pin.rules_sha256,
        trusted_pin.architecture_sha256,
    )
    classified = _sort_request(sorted_request, request_bundle)
    if type(classified) is WrapperOutcome:
        return classified
    payload = classified
    try:
        _preflight(command, admitted, payload, approved["declared_n"])
    except _Faults as refused:
        return _input_faults(refused.items)
    except _Resource as refused:
        return _internal_message(refused.message)

    try:
        result_fields = _dispatch(command, payload, approved["declared_n"])
    except (TypeError, ValueError):
        return _internal_message("accepted core refused an already admitted request")
    return _encode_success(
        command,
        result_bundle,
        result_fields,
        request_bytes,
        result_registry,
        trusted_pin,
        normalization,
    )


class _Resource(Exception):
    def __init__(self, message):
        self.message = message


def _sort_request(sorted_request, request_bundle):
    """Classify request SORT. ED-20A-3."""

    if type(sorted_request) is Rejection:
        return _input_rejection(sorted_request)
    if type(sorted_request) is RegistryFault:
        return _internal_registry(sorted_request)
    if type(sorted_request) is not SortOutcome:
        return _internal_message("SORT did not return a SortOutcome")
    if type(sorted_request.accepted) is not bool:
        return _internal_message("SORT accepted flag is not an exact Boolean")
    if sorted_request.accepted is not True:
        return _sort_refusal(sorted_request)
    payload = sorted_request.payload
    if not _accepted_payload(payload, request_bundle):
        return _internal_message("SORT payload is not the accepted request bundle")
    return payload


def _accepted_payload(payload, bundle):
    """Exact Tagged payload of the expected bundle. ED-20A-3."""

    return type(payload) is Tagged and payload.type_name == bundle


def _preflight(command, admitted, payload, declared_n):
    faults = []
    _collect_malformed(command, admitted, payload, faults)
    if faults:
        raise _Faults(faults)
    if _sources_nonempty(payload):
        raise _Faults([
            fault(
                "type-constraint",
                "/payload/sources",
                message="nonempty SourceRefs are unsupported in the no-source pilot",
            ),
        ])
    scope = []
    _collect_scope(command, admitted, payload, declared_n, scope)
    if scope:
        raise _Faults(scope)
    _collect_resource(command, admitted, payload, declared_n)
    ids = []
    _collect_ids(command, admitted, payload, declared_n, ids)
    if ids:
        raise _Faults(ids)
    estimate = conservative_result_bytes(command, payload, declared_n)
    if estimate > RESULT_BYTE_LIMIT:
        raise _Resource("conservative result size exceeds the byte cap")


def _collect_malformed(command, admitted, payload, faults):
    if command == "count":
        n = _scalar(admitted, payload, "n")
        if type(n) is not int or n < 1:
            faults.append(fault("type-constraint", "/payload/n", message="n must be positive"))
        return
    if command == "equal-partitions":
        n = _scalar(admitted, payload, "n")
        if type(n) is not int or n < 1:
            faults.append(fault("type-constraint", "/payload/n", message="n must be positive"))
        if _present(admitted, "d") or _present(payload, "d"):
            d = _scalar(admitted, payload, "d")
            if type(d) is not int or d < 1:
                faults.append(fault("type-constraint", "/payload/d", message="d must be positive"))
        return
    if command == "describe":
        has_chains = _present(admitted, "chains")
        has_compositions = _present(admitted, "compositions")
        if has_chains == has_compositions:
            faults.append(fault(
                "type-constraint",
                "/payload",
                message="describe requires exactly one of chains or compositions",
            ))
            return
        if has_chains:
            rows = _rows(admitted, "chains")
            if not rows:
                faults.append(fault(
                    "type-constraint", "/payload/chains", message="chosen list must be nonempty",
                ))
                return
            _unique(rows, "chain_id", "/payload/chains", faults)
            for index, row in enumerate(rows):
                _chain_faults(row, "/payload/chains/" + str(index), faults)
        else:
            rows = _rows(admitted, "compositions")
            if not rows:
                faults.append(fault(
                    "type-constraint",
                    "/payload/compositions",
                    message="chosen list must be nonempty",
                ))
                return
            _unique(rows, "chain_id", "/payload/compositions", faults)
            for index, row in enumerate(rows):
                _composition_faults(row, "/payload/compositions/" + str(index), faults)
        return
    chains = _rows(admitted, "chains")
    pairs = _rows(admitted, "pairs")
    if not chains:
        faults.append(fault("type-constraint", "/payload/chains", message="chains must be nonempty"))
    if not pairs:
        faults.append(fault("type-constraint", "/payload/pairs", message="pairs must be nonempty"))
    _unique(chains, "chain_id", "/payload/chains", faults)
    _unique(pairs, "pair_id", "/payload/pairs", faults)
    index = {}
    for row_index, row in enumerate(chains):
        _chain_faults(row, "/payload/chains/" + str(row_index), faults)
        chain_id = _value(row, "chain_id")
        if type(chain_id) is str:
            index[chain_id] = row
    for row_index, pair in enumerate(pairs):
        location = "/payload/pairs/" + str(row_index)
        left = _value(pair, "a_chain_id")
        right = _value(pair, "b_chain_id")
        if left not in index or right not in index:
            faults.append(fault(
                "type-constraint", location, message="pair foreign key is missing",
            ))
            continue
        if _value(index[left], "n") != _value(index[right], "n"):
            faults.append(fault(
                "type-constraint", location, message="pair chains have different n",
            ))


def _collect_scope(command, admitted, payload, declared_n, faults):
    values = []
    if command in {"count", "equal-partitions"}:
        values.append(_scalar(admitted, payload, "n"))
    if command == "describe" and _present(admitted, "compositions"):
        for row in _rows(admitted, "compositions"):
            parts = _value(row, "parts") or ()
            if parts and all(type(part) is int and part >= 1 for part in parts):
                total = sum(parts)
                if len(str(total)) > 100:
                    continue
                values.append(total)
    for row in _rows(admitted, "chains"):
        values.append(_value(row, "n"))
    for value in values:
        if type(value) is int and value != declared_n:
            faults.append(fault(
                "type-constraint",
                "/payload",
                message="unsupported trusted-container scope",
            ))
            return


def _collect_resource(command, admitted, payload, declared_n):
    if command == "describe" and _present(admitted, "compositions"):
        for row in _rows(admitted, "compositions"):
            parts = _value(row, "parts") or ()
            if parts and all(type(part) is int and part >= 1 for part in parts):
                total = sum(parts)
                if len(str(total)) > 100:
                    raise _Resource("composition sum exceeds 100 digits")
    if command == "count":
        n = _scalar(admitted, payload, "n")
        if type(n) is int and not count_within_limit(n):
            raise _Resource("count n exceeds the representability bound")
    if command == "equal-partitions":
        n = _scalar(admitted, payload, "n")
        if _present(admitted, "d") or _present(payload, "d"):
            d = _scalar(admitted, payload, "d")
            if type(n) is int and type(d) is int and d >= 1 and n % d == 0:
                if not cuts_within_limit(n, d):
                    raise _Resource("equal-partition cut count exceeds the size guard")
        elif type(n) is int and not count_within_limit(n):
            raise _Resource("equal-partitions n exceeds the listing bound")


def _collect_ids(command, admitted, payload, declared_n, faults):
    if command == "equal-partitions":
        n = _scalar(admitted, payload, "n")
        if type(n) is not int:
            return
        if _present(admitted, "d") or _present(payload, "d"):
            d = _scalar(admitted, payload, "d")
            if type(d) is int and d >= 1 and n % d == 0:
                chain_id = "eq." + str(n) + "." + str(d)
                if len(chain_id) > 64:
                    faults.append(fault(
                        "type-constraint",
                        "/payload",
                        message="derived identifier exceeds 64 characters",
                    ))
        else:
            for divisor in range(1, n + 1):
                if n % divisor == 0:
                    chain_id = "eq." + str(n) + "." + str(divisor)
                    if len(chain_id) > 64:
                        faults.append(fault(
                            "type-constraint",
                            "/payload",
                            message="derived identifier exceeds 64 characters",
                        ))
                        return
    if command == "join-meet":
        existing = {_value(row, "chain_id") for row in _rows(admitted, "chains")}
        for index, pair in enumerate(_rows(admitted, "pairs")):
            pair_id = _value(pair, "pair_id")
            if type(pair_id) is not str:
                continue
            join_id = "join." + pair_id
            meet_id = "meet." + pair_id
            location = "/payload/pairs/" + str(index)
            if len(join_id) > 64 or len(meet_id) > 64:
                faults.append(fault(
                    "type-constraint",
                    location,
                    message="derived identifier exceeds 64 characters",
                ))
            if join_id in existing or meet_id in existing:
                faults.append(fault(
                    "type-constraint",
                    location,
                    message="derived identifier collides with an input chain_id",
                ))


def _dispatch(command, payload, declared_n):
    if command == "describe":
        return _describe(payload)
    if command == "equal-partitions":
        return _equal_partitions(payload)
    if command == "refine":
        return _refine(payload)
    if command == "join-meet":
        return _join_meet(payload)
    return _count(payload)


def _describe(payload):
    chains = []
    blocks = []
    properties = []
    if _present(payload, "chains"):
        # Deterministic traversal only. Canonical order remains accepted SORT.
        rows = sorted(_rows(payload, "chains"), key=lambda row: _value(row, "chain_id"))
        for row in rows:
            chain = chain_from_cuts(_value(row, "n"), list(_value(row, "cuts") or ()))
            _append_describe(chains, blocks, properties, _value(row, "chain_id"), chain)
    else:
        rows = sorted(_rows(payload, "compositions"), key=lambda row: _value(row, "chain_id"))
        for row in rows:
            chain = chain_from_composition(list(_value(row, "parts") or ()))
            _append_describe(chains, blocks, properties, _value(row, "chain_id"), chain)
    return {"chains": chains, "blocks": blocks, "properties": properties}


def _equal_partitions(payload):
    n = payload.get("n")
    chains = []
    blocks = []
    properties = []
    absences = []
    if _maybe(payload, "d") is None:
        produced = equal_partitions(n)
        for chain in produced:
            length = chain.N if not chain.cuts else chain.cuts[0]
            chain_id = "eq." + str(n) + "." + str(length)
            _append_describe(chains, blocks, properties, chain_id, chain)
    else:
        d = payload.get("d")
        result = equal_partition(n, d)
        if type(result) is NoEqualPartition:
            absences.append({
                "n": n,
                "d": d,
                "status": "no-equal-partition",
                "reason": "d does not divide n",
            })
        elif type(result) is Chain:
            _append_describe(chains, blocks, properties, "eq." + str(n) + "." + str(d), result)
        else:
            raise ValueError("equal_partition returned an unexpected record")
    return {
        "chains": chains,
        "blocks": blocks,
        "properties": properties,
        "absences": absences,
    }


def _refine(payload):
    index = {}
    for row in _rows(payload, "chains"):
        index[_value(row, "chain_id")] = chain_from_cuts(
            _value(row, "n"), list(_value(row, "cuts") or ()),
        )
    refinements = []
    for pair in sorted(_rows(payload, "pairs"), key=lambda row: _value(row, "pair_id")):
        left = index[_value(pair, "a_chain_id")]
        right = index[_value(pair, "b_chain_id")]
        refinements.append({
            "pair_id": _value(pair, "pair_id"),
            "a_refines_b": refines(left, right),
            "b_refines_a": refines(right, left),
        })
    return {"refinements": refinements}


def _join_meet(payload):
    index = {}
    chains = []
    for row in _rows(payload, "chains"):
        chain_id = _value(row, "chain_id")
        chain = chain_from_cuts(_value(row, "n"), list(_value(row, "cuts") or ()))
        index[chain_id] = chain
        chains.append({"chain_id": chain_id, "n": chain.N, "cuts": list(chain.cuts)})
    joinmeet = []
    for pair in sorted(_rows(payload, "pairs"), key=lambda row: _value(row, "pair_id")):
        pair_id = _value(pair, "pair_id")
        left = index[_value(pair, "a_chain_id")]
        right = index[_value(pair, "b_chain_id")]
        joined = boolean_join(left, right)
        met = boolean_meet(left, right)
        join_id = "join." + pair_id
        meet_id = "meet." + pair_id
        chains.append({"chain_id": join_id, "n": joined.N, "cuts": list(joined.cuts)})
        chains.append({"chain_id": meet_id, "n": met.N, "cuts": list(met.cuts)})
        joinmeet.append({"pair_id": pair_id, "join_id": join_id, "meet_id": meet_id})
    chains.sort(key=lambda row: row["chain_id"])
    return {"chains": chains, "joinmeet": joinmeet}


def _count(payload):
    n = payload.get("n")
    return {
        "counts": [{
            "n": n,
            "partitions": partition_count(n),
            "equal_partitions": equal_partition_count(n),
        }],
    }


def _append_describe(chains, blocks, properties, chain_id, chain):
    described, block_rows, classification = describe(chain)
    chains.append({
        "chain_id": chain_id,
        "n": described.N,
        "cuts": list(described.cuts),
    })
    for block in block_rows:
        blocks.append({
            "chain_id": chain_id,
            "block_index": block.index,
            "start": block.left_boundary,
            "length": block.length,
        })
    props = {
        "chain_id": chain_id,
        "block_count": classification.block_count,
        "is_equal": classification.is_equal,
        "composition": list(classification.composition),
    }
    if classification.is_equal:
        props["block_length"] = classification.block_length
    properties.append(props)


def _encode_success(
    command, bundle, fields, request_bytes, result_registry, trusted_pin, normalization,
):
    unprovenanced = encode_document(
        incoming(SCHEMA_ID, SCHEMA_VERSION, _typed_payload(bundle, fields)),
        result_registry,
    )
    if type(unprovenanced) is Rejection:
        return _internal_rejection(unprovenanced)
    if type(unprovenanced) is RegistryFault:
        return _internal_registry(unprovenanced)
    if type(unprovenanced) is not bytes:
        return _internal_message("result encode did not return bytes")

    tagged_result = tag(
        unprovenanced,
        trusted_pin.rules_bytes,
        trusted_pin.architecture_bytes,
        trusted_pin.rules_sha256,
        trusted_pin.architecture_sha256,
        bundle,
    )
    if type(tagged_result) is Rejection:
        return _internal_rejection(tagged_result)
    if type(tagged_result) is RegistryFault:
        return _internal_registry(tagged_result)
    if type(tagged_result) is not bytes:
        return _internal_message("result TAG did not return bytes")

    sorted_result = sort(
        tagged_result,
        WriterContext(
            "invocation",
            trusted_pin.rules_sha256,
            component="P01",
            command=command,
            run_id=normalization.run_id,
        ),
        trusted_pin.rules_bytes,
        trusted_pin.architecture_bytes,
        trusted_pin.rules_sha256,
        trusted_pin.architecture_sha256,
    )
    if type(sorted_result) is Rejection:
        return _internal_rejection(sorted_result)
    if type(sorted_result) is RegistryFault:
        return _internal_registry(sorted_result)
    if type(sorted_result) is not SortOutcome:
        return _internal_message("result SORT failed")
    if type(sorted_result.accepted) is not bool or sorted_result.accepted is not True:
        return _internal_message("result SORT failed")
    if not _accepted_payload(sorted_result.payload, bundle):
        return _internal_message("result SORT payload is not the accepted result bundle")

    encoded = encode_document(
        incoming(
            SCHEMA_ID,
            SCHEMA_VERSION,
            sorted_result.payload,
            provenance(
                "P01",
                INTERFACE_VERSION,
                ARTIFACT_VERSION,
                [input_item("input.json", fingerprint_of_bytes(request_bytes))],
            ),
        ),
        result_registry,
    )
    if type(encoded) is Rejection:
        return _internal_rejection(encoded)
    if type(encoded) is RegistryFault:
        return _internal_registry(encoded)
    if type(encoded) is not bytes:
        return _internal_message("canonical result encode did not return bytes")
    if len(encoded) > RESULT_BYTE_LIMIT:
        return _internal_message("result document exceeds the byte cap")
    return WrapperOutcome("success", result_bytes=encoded)


def _typed_payload(bundle, fields):
    body = {}
    table_types = {
        "chains": "Chain",
        "compositions": "Composition",
        "blocks": "Block",
        "properties": "ChainProperties",
        "counts": "Count",
        "pairs": "ChainPair",
        "refinements": "Refinement",
        "joinmeet": "JoinMeet",
        "absences": "EqualAbsence",
    }
    keys = {
        "Chain": ("chain_id",),
        "Composition": ("chain_id",),
        "Block": ("chain_id", "block_index"),
        "ChainProperties": ("chain_id",),
        "Count": ("n",),
        "ChainPair": ("pair_id",),
        "Refinement": ("pair_id",),
        "JoinMeet": ("pair_id",),
        "EqualAbsence": ("n", "d"),
    }
    for name, value in fields.items():
        if name in table_types:
            table = table_types[name]
            ordered = sorted(value, key=lambda row: tuple(row[column] for column in keys[table]))
            body[name] = [tagged(table, row) for row in ordered]
        else:
            body[name] = value
    return tagged(bundle, body)


def _sort_refusal(outcome):
    rejections = outcome.rejections
    if type(rejections) is not tuple:
        return _internal_message("SORT rejections are not a tuple")
    items = []
    for row in rejections:
        if type(row) is not RejectionRow:
            return _internal_message("SORT row is not an exact RejectionRow")
        if type(row.check) is not str:
            return _internal_message("SORT row check is not an exact str")
        if row.check in INFRASTRUCTURE_SORT_CHECKS:
            return _internal_message("trusted-context SORT failure")
        location = "/payload"
        table = row.table or ""
        key = row.key or ""
        column = row.column or ""
        if table:
            location += "/" + str(table)
        if key:
            location += "/" + str(key)
        if column:
            location += "/" + str(column)
        message = row.check or "SORT refused the request"
        reason = row.reason or ""
        if reason:
            message += ": " + str(reason)
        items.append(fault("type-constraint", location, message=message))
    if not items:
        items.append(fault(
            "type-constraint", "/payload", message="SORT refused the request",
        ))
    return _input_faults(items)


def _chain_faults(row, location, faults):
    n = _value(row, "n")
    cuts = _value(row, "cuts")
    if type(n) is not int or n < 1:
        faults.append(fault("type-constraint", location + "/n", message="n must be positive"))
        return
    if type(cuts) is not tuple and type(cuts) is not list:
        faults.append(fault("type-constraint", location + "/cuts", message="cuts must be a list"))
        return
    previous = 0
    seen = set()
    for cut in cuts:
        if type(cut) is not int or cut < 1 or cut > n - 1:
            faults.append(fault(
                "type-constraint", location + "/cuts", message="cut is out of range",
            ))
            return
        if cut in seen or cut <= previous:
            faults.append(fault(
                "type-constraint", location + "/cuts", message="cuts must be strictly increasing",
            ))
            return
        seen.add(cut)
        previous = cut


def _composition_faults(row, location, faults):
    parts = _value(row, "parts")
    if type(parts) is not tuple and type(parts) is not list or not parts:
        faults.append(fault(
            "type-constraint", location + "/parts", message="composition parts must be nonempty",
        ))
        return
    for part in parts:
        if type(part) is not int or part < 1:
            faults.append(fault(
                "type-constraint", location + "/parts", message="composition part must be positive",
            ))
            return


def _unique(rows, key, location, faults):
    seen = set()
    for row in rows:
        value = _value(row, key)
        if value in seen:
            faults.append(fault(
                "type-constraint", location, message="duplicate primary key",
            ))
            return
        seen.add(value)


def _sources_nonempty(payload):
    sources = _maybe(payload, "sources")
    return sources is not None and len(sources) > 0


def _present(payload, name):
    if payload is None:
        return False
    if type(payload) is dict:
        return name in payload
    try:
        payload.get(name)
        return True
    except (KeyError, AttributeError):
        return False


def _maybe(payload, name):
    if payload is None:
        return None
    if type(payload) is dict:
        return payload.get(name)
    try:
        return payload.get(name)
    except (KeyError, AttributeError):
        return None


def _value(row, name):
    if type(row) is dict:
        return row.get(name)
    try:
        return row.get(name)
    except (KeyError, AttributeError):
        return None


def _rows(payload, name):
    value = _maybe(payload, name)
    if value is None:
        return ()
    return tuple(value)


def _scalar(admitted, payload, name):
    if _present(payload, name):
        return _maybe(payload, name)
    return _maybe(admitted, name)


def _run_id_ok(run_id):
    if type(run_id) is not str or len(run_id) != 32:
        return False
    return all(character in "0123456789abcdef" for character in run_id)


def _input_faults(items):
    packed = rejection_package(items)
    return WrapperOutcome(
        "input-refusal",
        error_bytes=packed.error_bytes,
        csv_bytes=packed.csv_bytes,
    )


def _input_rejection(rejection):
    return WrapperOutcome(
        "input-refusal",
        error_bytes=rejection.error_bytes,
        csv_bytes=rejection.csv_bytes,
    )


def _internal_rejection(rejection):
    return WrapperOutcome(
        "internal-failure",
        error_bytes=rejection.error_bytes,
        csv_bytes=rejection.csv_bytes,
    )


def _internal_registry(registry_fault):
    return WrapperOutcome("internal-failure")


def _internal_message(message):
    packed = rejection_package([
        fault("type-constraint", "/wrapper", message=message),
    ])
    return WrapperOutcome(
        "internal-failure",
        error_bytes=packed.error_bytes,
        csv_bytes=packed.csv_bytes,
    )


def _from_admission(value, internal):
    if type(value) is Rejection:
        if internal:
            return _internal_rejection(value)
        return _input_rejection(value)
    if type(value) is RegistryFault:
        return _internal_registry(value)
    return _internal_message("admission did not return a Document")
