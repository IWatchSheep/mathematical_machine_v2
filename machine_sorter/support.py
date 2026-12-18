"""Shared records for the sorter. No mathematical operation lives here."""

import csv
import io

from machine_exchange import Rational, Tagged

from machine_sorter.schemas import (
    INTEGER_TYPES,
    RATIONAL_TYPES,
    TEXT_TYPES,
)

EMPTY_ID = ""


class WriterContext:
    """Trusted writer argument. It is not read from a SourceRef."""

    __slots__ = (
        "kind", "component", "command", "run_id", "ruleset_sha256",
        "fixture_document_sha256", "edge_id", "from_run", "to_stage",
        "fixture_id", "contributors",
    )

    def __init__(self, kind, ruleset_sha256, component="", command="",
                 run_id="", fixture_document_sha256="", edge_id="",
                 from_run="", to_stage="", fixture_id="", contributors=()):
        self.kind = kind
        self.ruleset_sha256 = ruleset_sha256
        self.component = component
        self.command = command
        self.run_id = run_id
        self.fixture_document_sha256 = fixture_document_sha256
        self.edge_id = edge_id
        self.from_run = from_run
        self.to_stage = to_stage
        self.fixture_id = fixture_id
        self.contributors = tuple(contributors)


class RejectionRow:
    """One sorter rejection. The CSV columns are the pseudocode's row."""

    __slots__ = (
        "step", "check", "record", "table", "key", "column",
        "rule_id", "expected", "actual", "reason", "scope",
    )

    def __init__(self, check, step=0, record="", table="", key="", column="",
                 rule_id="", expected="", actual="", reason="", scope=""):
        self.step = step
        self.check = check
        self.record = record
        self.table = table
        self.key = key
        self.column = column
        self.rule_id = rule_id
        self.expected = expected
        self.actual = actual
        self.reason = reason
        self.scope = scope


class CheckReport:
    __slots__ = ("passed", "rows", "csv_bytes")

    def __init__(self, passed, rows, csv_bytes):
        self.passed = passed
        self.rows = rows
        self.csv_bytes = csv_bytes


class Container:
    __slots__ = (
        "rules", "architecture", "registry", "rules_sha256",
        "architecture_sha256", "index",
    )

    def __init__(self, rules, architecture, registry, rules_sha256,
                 architecture_sha256, index):
        self.rules = rules
        self.architecture = architecture
        self.registry = registry
        self.rules_sha256 = rules_sha256
        self.architecture_sha256 = architecture_sha256
        self.index = index


def field_map(node):
    if type(node) is not Tagged:
        raise TypeError("expected a tagged object")
    return {key: value for key, value in node.fields}


def maybe(node, name):
    try:
        return node.get(name)
    except KeyError:
        return None


def freeze(value):
    if type(value) is Tagged:
        return {key: freeze(item) for key, item in value.fields}
    if type(value) is tuple:
        return tuple(freeze(item) for item in value)
    return value


def rows_of(payload, name):
    value = maybe(payload, name)
    if value is None:
        return ()
    return tuple(freeze(item) for item in value)


def compare(left, right, kind):
    """Typed order. Returns -1, 0, or 1. ED-7."""

    if kind in INTEGER_TYPES:
        if type(left) is not int or type(right) is not int:
            raise TypeError("an integer comparison needs integers")
        if type(left) is bool or type(right) is bool:
            raise TypeError("a boolean is not an integer")
        return (left > right) - (left < right)
    if kind in RATIONAL_TYPES:
        return _rat_cmp(left, right)
    if kind == "BOOL":
        if type(left) is not bool or type(right) is not bool:
            raise TypeError("a boolean comparison needs booleans")
        return (left > right) - (left < right)
    if kind in TEXT_TYPES:
        if type(left) is not str or type(right) is not str:
            raise TypeError("a text comparison needs strings")
        if left < right:
            return -1
        if left > right:
            return 1
        return 0
    raise TypeError("this kind has no column order")


def _rat_cmp(left, right):
    if type(left) is not Rational or type(right) is not Rational:
        raise TypeError("a rational comparison needs rationals")
    one = left.numerator * right.denominator
    two = right.numerator * left.denominator
    return (one > two) - (one < two)


def same_value(left, right):
    if type(left) is not type(right):
        return False
    if type(left) is Rational:
        return left == right
    if type(left) is tuple:
        return len(left) == len(right) and all(
            same_value(a, b) for a, b in zip(left, right)
        )
    return left == right


def order_rejections(rows):
    def key(row):
        record = row.record
        return (
            row.step,
            record == EMPTY_ID,
            record,
            row.check,
            row.table,
            row.key,
            row.column,
        )
    return tuple(sorted(rows, key=key))


def rejection_csv(rows):
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow((
        "step", "check", "record", "table", "key", "column",
        "rule_id", "expected", "actual", "reason",
    ))
    for row in rows:
        writer.writerow((
            row.step, row.check, row.record, row.table, row.key, row.column,
            row.rule_id, row.expected, row.actual, row.reason,
        ))
    return buffer.getvalue().encode("utf-8")


def key_spelling(parts):
    chunks = []
    for column, kind, value in parts:
        chunks.append(column + "=" + _spell(kind, value))
    return ",".join(chunks)


def _spell(kind, value):
    if kind in INTEGER_TYPES:
        return str(value)
    if kind in RATIONAL_TYPES:
        if value.denominator == 1:
            return str(value.numerator)
        return str(value.numerator) + "/" + str(value.denominator)
    if kind == "BOOL":
        return "true" if value else "false"
    return value
