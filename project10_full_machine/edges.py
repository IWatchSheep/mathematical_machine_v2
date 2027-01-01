"""The edge rule set: reading it, and checking it before anything uses it.

README §G.4.4.4 and check S.K8, across containers. The accepted sorter checks
routes inside one container; here the producer and the consumer are two.
"""

import re
from dataclasses import dataclass

from machine_sorter.schemas import DASH

CARDINALITIES = {
    "exactly-one": (1, 1), "zero-or-one": (0, 1), "one-or-more": (1, None), "zero-or-more": (0, None),
}
FIT_MODE = "$fit_mode"


class EdgeFault(ValueError):
    """The edge rule set is wrong. It is trusted configuration, so nothing runs."""


@dataclass(frozen=True)
class Step:
    op: str
    table: str = ""
    column: str = ""
    left: tuple = ()
    right: tuple = ()
    values: tuple = ()
    blocked: tuple = ()
    cardinality: str = ""


@dataclass(frozen=True)
class Item:
    """One copied column. ``unit`` is False where one of the two columns is dimensionless."""

    to: str
    table: str = ""
    column: str = ""
    literal: str | None = None
    unit: bool = True


@dataclass(frozen=True)
class Map:
    """One destination field filled from each tuple. ``table`` "" means a scalar."""

    field: str
    table: str
    key: str
    role: str
    items: tuple


@dataclass(frozen=True)
class Edge:
    edge_id: str
    producer: str
    from_bundle: str
    consumer: str
    to_bundle: str
    assumptions: tuple
    optional: bool
    pipelines: tuple


@dataclass(frozen=True)
class Lineage:
    """In E's producer document, T's source with this role is F's producer document."""

    edge_id: str
    table: str
    role: str
    source_edge: str


def _column(text):
    table, dot, column = text.partition(".")
    if not dot or not table or not column:
        raise EdgeFault("not a Table.column: " + text)
    return table, column


def _item(word, source):
    found = re.fullmatch(r"([A-Za-z0-9_]+)(?:(=|~)(.+))?", word)
    if found is None:
        raise EdgeFault("item " + word)
    to, mark, value = found.groups()
    if mark is None:
        return Item(to, source, to)
    if value[0] == "'" and value[-1] == "'":
        return Item(to, literal=value[1:-1])
    return Item(to, *_column(value), unit=mark == "=")


def _step(words):
    op, rest = words[0], words[1:]
    if op == "start" and len(rest) == 1:
        return Step("start", table=rest[0])
    if op == "expect" and len(rest) == 1 and rest[0] in CARDINALITIES:
        return Step("expect", cardinality=rest[0])
    if op == "filter" and len(rest) == 3 and rest[1] == "=":
        return Step("filter", *_column(rest[0]), values=tuple(rest[2].split(",")))
    if op == "join" and len(rest) == 5 and rest[1] == "on" and rest[3] == "=":
        left, right = (tuple(_column(c) for c in side.split(",")) for side in (rest[2], rest[4]))
        return Step("join", table=rest[0], left=left, right=right)
    if op == "status" and len(rest) == 5 and rest[1] == "ok" and rest[3] == "blocked":
        return Step("status", *_column(rest[0]), values=tuple(rest[2].split(",")), blocked=tuple(rest[4].split(",")))
    raise EdgeFault("step " + " ".join(words))


def _map(words):
    if words[0] == "scalar" and len(words) == 4 and words[2] in ("=", "~"):
        table, column = _column(words[3])
        return Map(words[1], "", "", "", (Item("", table, column, unit=words[2] == "="),))
    if words[0] == "rows" and len(words) >= 8 and (words[3], words[5], words[7]) == ("key", "role", ":"):
        if words[4] not in ("same", "fixture", "built"):
            raise EdgeFault("key mode " + words[4])
        return Map(words[1], words[2], words[4], words[6], tuple(_item(word, words[2]) for word in words[8:]))
    raise EdgeFault("map " + " ".join(words))


def parse(text):
    """Return (edges, lineages). Edges keep the order of the file."""

    edges, lineages, head, pipelines = [], [], None, None
    for number, line in enumerate(text.splitlines(), 1):
        words = line.split("#", 1)[0].split()
        if not words:
            continue
        try:
            if words[0] == "edge":
                found = re.fullmatch(r"edge (\S+) (\S+) (\S+) -> (\S+) (\S+)(?: assume (\S+))?( optional)?", " ".join(words))
                if found is None:
                    raise EdgeFault("edge line")
                *head, assumed, optional = found.groups()
                pipelines = []
                edges.append((head, tuple(assumed.split(",")) if assumed else (), optional is not None, pipelines))
            elif words[0] == "pipeline" and len(words) == 2 and pipelines is not None:
                pipelines.append((words[1], [], []))
            elif words[0] == "lineage" and len(words) == 5:
                lineages.append(Lineage(*words[1:]))
            elif words[0] in ("rows", "scalar"):
                pipelines[-1][2].append(_map(words))
            else:
                if pipelines[-1][2]:
                    raise EdgeFault("a step after a map")
                pipelines[-1][1].append(_step(words))
        except (EdgeFault, TypeError, IndexError) as fault:
            raise EdgeFault("edge rules, line %d: %s" % (number, fault)) from fault
    return tuple(
        Edge(*head, assumed, optional, tuple((name, tuple(steps), tuple(maps)) for name, steps, maps in found))
        for head, assumed, optional, found in edges
    ), tuple(lineages)


class Shape:
    """The tables, columns, and fields of one container that edges may name."""

    def __init__(self, container):
        self.columns = {}
        for row in container.index["columns"]:
            self.columns.setdefault(row["table"], {})[row["column"]] = row
        self.keys = {row["table"]: tuple(row["key_columns"]) for row in container.index["tables"]}
        self.fields = {}
        for row in container.index["bundles"]:
            self.fields.setdefault(row["bundle"], {})[row["field"]] = row

    def tables(self, bundle):
        return {row.get("table") for row in self.fields[bundle].values()} - {None}


def _kind(row, scalar=False):
    names = ("scalar_type", "scalar_list_item_type", "scalar_unit") if scalar else ("column_type", "list_item_type", "unit")
    return tuple(row.get(name) for name in names)


def _fits(source, target, item):
    """Type and unit agree; an ENUM member may become an ID. §G.4.4.4, S.K8."""

    (a, a_item, a_unit), (b, b_item, b_unit) = source, target
    same_type = (a, a_item) == (b, b_item) or (a, b) in (("ENUM", "ID"), ("NAT", "INT"), ("POS", "NAT"), ("POS", "INT"))
    same_unit = a_unit == b_unit if item.unit else a_unit != b_unit and DASH in (a_unit, b_unit)
    return same_type and same_unit


def check(edges, lineages, shape_of):
    """S.K8 for every edge. ``shape_of``: component -> Shape."""

    problems, seen = [], set()
    for edge in edges:
        name = "%s -> %s.%s" % (edge.edge_id, edge.consumer, edge.to_bundle)
        if (edge.edge_id, edge.producer, edge.consumer, edge.to_bundle) in seen:
            problems.append(name + ": declared twice")
        seen.add((edge.edge_id, edge.producer, edge.consumer, edge.to_bundle))
        source, target = shape_of(edge.producer), shape_of(edge.consumer)
        if edge.from_bundle not in source.fields or edge.to_bundle not in target.fields:
            problems.append(name + ": unknown bundle")
            continue
        for pipeline, steps, maps in edge.pipelines:
            problems += ["%s, %s: %s" % (name, pipeline, fault) for fault in _pipeline(edge, steps, maps, source, target)]
    named = {edge.edge_id: edge for edge in edges}
    for line in lineages:
        if line.edge_id not in named or line.source_edge not in named:
            problems.append("lineage %s: unknown edge" % line.edge_id)
        elif named[line.edge_id].from_bundle not in shape_of(named[line.edge_id].producer).fields:
            continue
        elif line.table not in shape_of(named[line.edge_id].producer).tables(named[line.edge_id].from_bundle):
            problems.append("lineage %s: unknown table" % line.edge_id)
    problems += _coverage(edges, shape_of)
    return problems


def _pipeline(edge, steps, maps, source, target):
    known = source.tables(edge.from_bundle)
    found, here, last = [], [], ""
    if not steps or steps[0].op != "start" or any(step.op == "start" for step in steps[1:]):
        return ["a pipeline has one start, first"]

    def column(table, name):
        if table not in here or name not in source.columns.get(table, {}):
            found.append("unknown %s.%s" % (table, name))
            return None
        return source.columns[table][name]

    for step in steps:
        if step.op in ("start", "join"):
            if step.table not in known or step.table in here:
                found.append("table %s" % step.table)
                continue
            left = [column(*side) for side in step.left]
            here.append(step.table)
            right = [column(*side) for side in step.right]
            if len(left) != len(right) or any(a and b and _kind(a) != _kind(b) for a, b in zip(left, right)):
                found.append("join columns differ")
            last = ""
        elif step.op == "expect":
            last = step.cardinality
        else:
            row = column(step.table, step.column)
            values = step.values + step.blocked
            if row and values != (FIT_MODE,) and not set(values) <= set(row.get("enum_values") or ()):
                found.append("values of %s.%s" % (step.table, step.column))
            if step.op == "status" and row and (
                set(step.values) & set(step.blocked) or set(values) != set(row["enum_values"])
            ):
                found.append("status lists of %s.%s do not split its values" % (step.table, step.column))
    for made in maps:
        if not last:
            found.append("a map without an expect")
        field = target.fields[edge.to_bundle].get(made.field)
        if field is None:
            found.append("unknown field " + made.field)
            continue
        if not made.table:
            row, item = column(made.items[0].table, made.items[0].column), made.items[0]
            if field.get("table") or last not in ("exactly-one", "zero-or-one"):
                found.append("scalar " + made.field)
            elif row and not _fits(_kind(row), _kind(field, True), item):
                found.append("type or unit of scalar " + made.field)
            continue
        columns = target.columns.get(field.get("table"), {})
        keys, own = target.keys.get(field.get("table"), ()), source.keys.get(made.table, ())
        if made.table not in here:
            found.append("table %s is not in the tuples" % made.table)
            continue
        wanted = {"same": own, "fixture": ("fixture_id", *own), "built": keys}[made.key]
        if wanted != keys:
            found.append("the key of %s" % made.field)
        pairs = [] if made.key == "built" else [(Item(name, made.table, name), name) for name in own]
        for item, name in pairs + [(item, item.to) for item in made.items]:
            if name not in columns:
                found.append("unknown destination %s.%s" % (made.field, name))
            elif item.literal is not None:
                goal = columns[name]
                if goal["column_type"] == "ENUM" and item.literal not in goal["enum_values"] or goal["column_type"] not in ("ID", "ENUM"):
                    found.append("literal " + item.literal)
            else:
                row = column(item.table, item.column)
                if row and not _fits(_kind(row), _kind(columns[name]), item):
                    found.append("type or unit of %s.%s" % (made.field, name))
        written = [name for _item_, name in pairs] + [item.to for item in made.items]
        if len(set(written)) != len(written) or made.key == "built" and not set(keys) <= set(written):
            found.append("the columns written to %s" % made.field)
    return found


def _coverage(edges, shape_of):
    """Every required field and column of a fed request has a contributor."""

    found, requests = [], {}
    for edge in edges:
        requests.setdefault((edge.consumer, edge.to_bundle), []).append(edge)
    for (consumer, bundle), feeding in requests.items():
        target, filled = shape_of(consumer), {}
        if bundle not in target.fields:
            continue
        for edge in feeding:
            for _name, _steps, maps in edge.pipelines:
                for made in maps:
                    columns = filled.setdefault(made.field, set())
                    columns.update(item.to for item in made.items)
        for field, row in target.fields[bundle].items():
            if row["presence"] == "required" and field not in filled and field != "sources":
                found.append("%s.%s: nothing fills %s" % (consumer, bundle, field))
            if row.get("table") and field in filled:
                needed = {
                    name for name, column in target.columns[row["table"]].items()
                    if column["presence"] == "required" and not column.get("is_key")
                }
                if needed - filled[field]:
                    found.append("%s.%s.%s: nothing fills %s" % (consumer, bundle, field, sorted(needed - filled[field])))
    return found
