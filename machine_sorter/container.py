"""Trusted container. Every use rederives the rules. ED-19."""

import hashlib

from machine_exchange import Document, canonical_bytes, decode_document

from machine_sorter.check import check_rules
from machine_sorter.generate import generate
from machine_sorter.schemas import rules_schema
from machine_sorter.support import Container, RejectionRow, rejection_csv, rows_of


def read_rules(data):
    """S.OP.READ. The bootstrap registry is hand-written."""

    return decode_document(data, rules_schema())


def digest_of(document):
    return hashlib.sha256(canonical_bytes(document)).hexdigest()


def index_rules(document):
    payload = document.payload
    commands = {}
    for row in rows_of(payload, "commands"):
        commands[row["command"]] = row
    edges = {}
    for row in rows_of(payload, "edges"):
        edges[row["edge_id"]] = row
    sections = {}
    for row in rows_of(payload, "sections"):
        sections[row["bundle"]] = row
    return {
        "ruleset_id": payload.get("ruleset_id"),
        "version": payload.get("version"),
        "schema": payload.get("schema"),
        "schema_version": payload.get("schema_version"),
        "commands": commands,
        "tables": rows_of(payload, "tables"),
        "columns": rows_of(payload, "columns"),
        "foreign_keys": rows_of(payload, "foreign_keys"),
        "conditions": rows_of(payload, "conditions"),
        "relations": rows_of(payload, "relations"),
        "bundles": rows_of(payload, "bundles"),
        "field_conditions": rows_of(payload, "field_conditions"),
        "edges": edges,
        "edge_steps": rows_of(payload, "edge_steps"),
        "edge_maps": rows_of(payload, "edge_maps"),
        "sections": sections,
        "writer_rows": rows_of(payload, "writers"),
    }


def open_container(rule_bytes, architecture_bytes, rules_sha256,
                   architecture_sha256):
    rules = read_rules(rule_bytes)
    if type(rules) is not Document:
        return rules
    architecture = read_rules(architecture_bytes)
    if type(architecture) is not Document:
        return architecture
    if (
        digest_of(rules) != rules_sha256
        or digest_of(architecture) != architecture_sha256
    ):
        row = RejectionRow("ruleset-not-approved", step=1)
        return _Stopped((row,), rejection_csv((row,)))
    report = check_rules(rules, architecture)
    if not report.passed:
        return report
    registry = generate(rules)
    return Container(
        rules, architecture, registry, rules_sha256, architecture_sha256,
        index_rules(rules),
    )


class _Stopped:
    """A refusal that is not an exchange rejection and not a check report."""

    __slots__ = ("rejections", "csv_bytes", "passed", "accepted")

    def __init__(self, rejections, csv_bytes):
        self.rejections = rejections
        self.csv_bytes = csv_bytes
        self.passed = False
        self.accepted = False
