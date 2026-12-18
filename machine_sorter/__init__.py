"""INFRA-03 universal sorter and section store.

Interface version 1 of this repository. The frozen design in design/
is the contract. This package does not perform a mathematical
operation, convert a unit, guess a missing value, or overwrite a
conflicting record.

No command-line program and no executable packaging live here.
The exact exchange and the process runner are used and not modified.
"""

from machine_exchange import Document, Rejection, decode_document

from machine_sorter.container import digest_of, open_container, read_rules
from machine_sorter.generate import generate
from machine_sorter.route import RouteOutcome, assemble, route
from machine_sorter.schemas import tagged_schema
from machine_sorter.sort import (
    SortOutcome,
    encode_tagged,
    payload_bytes,
    sort_tagged,
    tag_payload,
)
from machine_sorter.store import StoreOutcome, load, store_input, store_output
from machine_sorter.support import WriterContext, freeze

INTERFACE_VERSION = "1"

__all__ = (
    "INTERFACE_VERSION",
    "WriterContext",
    "assemble",
    "check",
    "generate",
    "load",
    "read_rules",
    "route",
    "sort",
    "store",
    "tag",
)


def check(rule_bytes, architecture_bytes):
    """S.OP.CHECK. Exchange rejections are returned unchanged."""

    rules = read_rules(rule_bytes)
    if type(rules) is not Document:
        return rules
    architecture = read_rules(architecture_bytes)
    if type(architecture) is not Document:
        return architecture
    from machine_sorter.check import check_rules
    return check_rules(rules, architecture)


def tag(document_bytes, rule_bytes, architecture_bytes, rules_sha256,
        architecture_sha256, bundle):
    """S.OP.TAG."""

    container = open_container(
        rule_bytes, architecture_bytes, rules_sha256, architecture_sha256,
    )
    if type(container).__name__ != "Container":
        return container
    registry = (container.registry[bundle],)
    document = decode_document(document_bytes, registry)
    if type(document) is not Document:
        return document
    records, sources = tag_payload(document, container, bundle)
    return encode_tagged(container, bundle, records, sources)


def sort(tagged_bytes, writer_context, rule_bytes, architecture_bytes,
         rules_sha256, architecture_sha256):
    """S.OP.SORT. An exchange rejection is returned unchanged."""

    container = open_container(
        rule_bytes, architecture_bytes, rules_sha256, architecture_sha256,
    )
    if type(container).__name__ != "Container":
        return container
    decoded = decode_document(tagged_bytes, tagged_schema())
    if type(decoded) is Rejection or type(decoded).__name__ != "Document":
        return decoded
    return sort_tagged(freeze(decoded.payload), writer_context, container)


def store(role, **kwargs):
    """S.OP.STORE. ``role`` is ``input`` or ``output``."""

    if role == "output":
        return store_output(**kwargs)
    if role == "input":
        return store_input(**kwargs)
    raise TypeError("store role is input or output")


def normalize(document_bytes, rule_bytes, architecture_bytes, rules_sha256,
              architecture_sha256, bundle, writer_context):
    """S.V2 payload normalization through TAG and SORT."""

    container = open_container(
        rule_bytes, architecture_bytes, rules_sha256, architecture_sha256,
    )
    if type(container).__name__ != "Container":
        return container
    registry = (container.registry[bundle],)
    document = decode_document(document_bytes, registry)
    if type(document) is not Document:
        return document
    records, sources = tag_payload(document, container, bundle)
    encoded = encode_tagged(container, bundle, records, sources)
    if type(encoded) is not bytes:
        return encoded
    tagged_document = decode_document(encoded, tagged_schema())
    if type(tagged_document) is not Document:
        return tagged_document
    return sort_tagged(freeze(tagged_document.payload), writer_context, container)
