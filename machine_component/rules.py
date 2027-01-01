"""Rule documents from one readable table declaration per project.

A declaration is a text file. Each project keeps it beside the two generated
documents, so a person can compare its rows with README §G.5 directly.

    ruleset p02 1.0.0 project02.io 1.0.0
    component P02
    command fit-rows FitRowsRequest FitRowsResult
    table Row P02.T.Row one row = one temporary row
      row_id | ID | - | R | PK
      phase  | ENUM(A,B) | - | R
    fk Group.row_id -> Row
    fk Fit.lattice_id -> Lattice optional
    when Fit.lattice_id : status = fitted
    relation Lattice : offset lt width
    bundle FitRowsRequest
      rows  | Row | R | 1..
      modes | LIST(ID) unique nonempty | - | R

A type may be followed by constraints of the closed S.C catalogue. ``-`` is the
dimensionless unit. The rule document and the architecture document of the
accepted sorter are both written from this file, so S.K9 cannot find a
transcription error here. Each project's tests compare the declaration with the
quoted governing passages instead.
"""

import csv
import hashlib
import io
import re

from machine_exchange import encode_document, incoming, tagged
from machine_sorter.schemas import DASH, RULES_ID, RULES_VERSION, rules_schema

CONSTRAINTS = {
    "nonneg": "S.C.nonneg", "nonzero": "S.C.nonzero", "increasing": "S.C.strictly-increasing",
    "unique": "S.C.unique-elements", "nonempty": "S.C.nonempty-list",
}
PRESENCE = {"R": "required", "O": "optional", "C": "conditional"}
WORD = r"[A-Za-z0-9][A-Za-z0-9_.-]*"
ARCHITECTURE = (
    "commands", "tables", "columns", "foreign_keys", "conditions", "relations",
    "bundles", "sections", "writers",
)


class RulesFault(ValueError):
    """A declaration line that cannot be read. It names the line."""


def _type(text):
    words = text.split()
    if not words:
        raise RulesFault("a type is missing")
    found = re.fullmatch(r"([A-Z]+)(?:\((.*)\))?", words[0])
    if found is None or any(word not in CONSTRAINTS for word in words[1:]):
        raise RulesFault("type " + text)
    name, inner = found.groups()
    row = {"constraints": tuple(CONSTRAINTS[word] for word in words[1:])}
    if name == "ENUM" and inner:
        row["enum_values"] = tuple(inner.split(","))
    elif name == "LIST" and inner:
        row["list_item_type"] = inner
    elif inner is not None or name in ("ENUM", "LIST"):
        raise RulesFault("type " + text)
    row["column_type"] = name
    return row


def _unit(text):
    return DASH if text == "-" else text


def parse(text):
    """Read one declaration into the rows of the accepted rule language."""

    head, body, here, kind = {}, {name: [] for name in ARCHITECTURE}, None, None
    for number, line in enumerate(text.splitlines(), 1):
        line = line.split("#", 1)[0].rstrip()
        if not line:
            continue
        try:
            if line[0] == " ":
                if here is None:
                    raise RulesFault("a row outside a table or a bundle")
                cells = [cell.strip() for cell in line.split("|")]
                (_column if kind == "table" else _field)(body, here, cells)
                continue
            word, rest = line.split(" ", 1)
            here = kind = None
            if word == "ruleset":
                head["ruleset_id"], head["version"], head["schema"], head["schema_version"] = rest.split()
            elif word == "component":
                head["component"] = rest.strip()
            elif word == "command":
                name, request, result = rest.split()
                body["commands"].append({
                    "command": name, "component": head["component"],
                    "request_bundle": request, "result_bundle": result,
                })
            elif word == "table":
                name, architecture, statement = rest.split(" ", 2)
                here, kind = {
                    "table": name, "architecture_id": architecture, "row_statement": statement.strip(),
                    "key_columns": [], "producers": [], "consumers": [],
                }, "table"
                body["tables"].append(here)
            elif word == "bundle":
                here, kind = {"bundle": rest.strip()}, "bundle"
            elif word == "fk":
                _foreign(body, rest)
            elif word == "when":
                _condition(body, rest)
            elif word == "relation":
                _relation(body, rest)
            else:
                raise RulesFault("unknown word " + word)
        except (ValueError, KeyError) as fault:
            raise RulesFault("line %d: %s" % (number, fault)) from fault
    _finish(body)
    return head, body


def _column(body, table, cells):
    name, kind, unit, presence = cells[:4]
    key = cells[4:] == ["PK"]
    if cells[4:] and not key:
        raise RulesFault("the fifth cell is PK or absent")
    row = {
        "table": table["table"], "column": name, "unit": _unit(unit),
        "position": sum(1 for item in body["columns"] if item["table"] == table["table"]),
        "presence": PRESENCE[presence], "is_key": key,
        "architecture_id": table["architecture_id"] + "." + name,
    }
    row.update(_type(kind))
    body["columns"].append(row)
    if key:
        table["key_columns"].append(name)


def _field(body, bundle, cells):
    name, kind = cells[0], cells[1]
    row = {"bundle": bundle["bundle"], "field": name}
    if any(table["table"] == kind for table in body["tables"]):
        row.update(field_kind="table", table=kind, presence=PRESENCE[cells[2]])
        low, high = cells[3].split("..") if len(cells) > 3 else ("0", "")
        row["min_rows"] = int(low)
        if high:
            row["max_rows"] = int(high)
    else:
        typed = _type(kind)
        row.update(field_kind="scalar", scalar_type=typed["column_type"],
                   scalar_unit=_unit(cells[2]), presence=PRESENCE[cells[3]])
        if "list_item_type" in typed:
            row["scalar_list_item_type"] = typed["list_item_type"]
        if "enum_values" in typed:
            row["scalar_enum_values"] = typed["enum_values"]
        if typed["constraints"]:
            raise RulesFault("a scalar field has no constraint in this rule language")
    body["bundles"].append(row)


def _foreign(body, rest):
    found = re.fullmatch(r"(\w+)\.([\w,]+) -> (\w+)( optional)?", rest.strip())
    if found is None:
        raise RulesFault("foreign key " + rest)
    table, columns, target, optional = found.groups()
    keys = next(row["key_columns"] for row in body["tables"] if row["table"] == target)
    body["foreign_keys"].append({
        "fk_id": "fk%d" % (len(body["foreign_keys"]) + 1), "table": table,
        "columns": tuple(columns.split(",")), "target_table": target,
        "target_columns": tuple(keys), "scope": "same-bundle",
        "presence": "optional" if optional else "required",
    })


def _condition(body, rest):
    found = re.fullmatch(r"(\w+)\.([\w,]+) : (\w+) = (\S+)", rest.strip())
    if found is None:
        raise RulesFault("condition " + rest)
    table, columns, controller, values = found.groups()
    for column in columns.split(","):
        body["conditions"].append({
            "table": table, "column": column, "when_column": controller,
            "when_values": tuple(values.split(",")),
        })


def _relation(body, rest):
    found = re.fullmatch(r"(\w+) : (\w+) (lt|le) (\w+)", rest.strip())
    if found is None:
        raise RulesFault("relation " + rest)
    table, left, op, right = found.groups()
    body["relations"].append({
        "table": table, "relation_id": "r%d" % (len(body["relations"]) + 1),
        "left": left, "op": op, "right": right,
    })


def _finish(body):
    """Sections, writers, producers, and consumers follow from the commands."""

    for row in body["commands"]:
        for bundle, role in ((row["request_bundle"], "input"), (row["result_bundle"], "output")):
            body["sections"].append({
                "bundle": bundle, "owner": row["component"], "operations": (row["command"],),
                "role": role, "command": row["command"],
            })
            writer = {"bundle": bundle, "command": row["command"]}
            if role == "output":
                writer.update(writer_id=row["command"] + ".run", kind="invocation", component=row["component"])
            else:
                writer.update(writer_id=row["command"] + ".request", kind="fixture")
            body["writers"].append(writer)
            for table in body["tables"]:
                if any(f["bundle"] == bundle and f.get("table") == table["table"] for f in body["bundles"]):
                    table["producers" if role == "output" else "consumers"].append(row["component"] + "." + row["command"])
    for row in body["tables"]:
        for name in ("key_columns", "producers", "consumers"):
            row[name] = tuple(row[name])


TYPES = {
    "commands": "Command", "tables": "TableRule", "columns": "ColumnRule",
    "foreign_keys": "ForeignKeyRule", "conditions": "ConditionRule", "relations": "RelationRule",
    "bundles": "BundleRule", "sections": "SectionRule", "writers": "SectionWriter",
    "edges": "Edge", "edge_steps": "EdgeStep", "edge_maps": "EdgeMap",
}


def document(head, body, prefix="", suffix=""):
    """Encode rows as one document of the accepted rule language."""

    fields = {
        "ruleset_id": head["ruleset_id"] + suffix, "version": head["version"],
        "schema": head["schema"], "schema_version": head["schema_version"],
    }
    for name, rows in body.items():
        fields[prefix + name] = [tagged(TYPES[name], row) for row in rows]
    data = encode_document(
        incoming(RULES_ID, RULES_VERSION, tagged("Rules", fields)), rules_schema(),
    )
    if type(data) is not bytes:
        raise RulesFault("the rule language refused the document: %r" % (getattr(data, "faults", data),))
    return data


def build(text):
    """Return the rule document, the architecture document, and the column CSV."""

    head, body = parse(text)
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(("architecture_id", "column", "type", "item_type", "unit", "presence", "key", "enum_values", "constraints"))
    for row in body["columns"]:
        writer.writerow((
            row["architecture_id"].rsplit(".", 1)[0], row["column"], row["column_type"],
            row.get("list_item_type", ""), row["unit"], row["presence"],
            "PK" if row["is_key"] else "", " ".join(row.get("enum_values", ())),
            " ".join(row["constraints"]),
        ))
    return document(head, body), document(head, body, "arch_", ".architecture"), out.getvalue().encode("utf-8")


def digest(data):
    return hashlib.sha256(data).hexdigest()
