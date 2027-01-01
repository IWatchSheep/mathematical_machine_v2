"""Helpers for component tests. Not part of an executable."""

import json
from fractions import Fraction
from unittest import mock

from machine_component.adapter import Component, handle
from machine_exchange import encode_document, incoming, rational, tagged
from machine_sorter.generate import registry_for


def request_bytes(component, command, fields):
    """Encode plain rows as one request document of this component."""

    container = component.open()
    bundle = container.index["commands"][command]["request_bundle"]
    tables = {row["field"]: row.get("table") for row in container.index["bundles"] if row["bundle"] == bundle}
    body = {}
    for name, value in fields.items():
        if name == "sources":
            body[name] = [tagged("SourceRef", dict(
                row, derived_key=[tagged("KeyPart", part) for part in row["derived_key"]],
                source_key=[tagged("KeyPart", part) for part in row["source_key"]],
            )) for row in value]
        elif tables.get(name) is None:
            body[name] = wire(value)
        else:
            body[name] = [tagged(tables[name], {k: wire(v) for k, v in row.items() if v is not None}) for row in value]
    data = encode_document(
        incoming(container.index["schema"], container.index["schema_version"], tagged(bundle, body)),
        registry_for(container.registry, bundle),
    )
    if type(data) is not bytes:
        raise ValueError([(f.location, f.message) for f in data.faults])
    return data


def wire(value):
    if type(value) is Fraction:
        return rational(value.numerator, value.denominator)
    if type(value) in (list, tuple):
        return [wire(item) for item in value]
    return value


def run(component, command, fields):
    """Run one request in this process. ``fields`` may already be bytes."""

    data = fields if type(fields) is bytes else request_bytes(component, command, fields)
    return handle(component, command, data)


def rows(outcome, field):
    """One table of a successful result as plain dictionaries, JSON spelling."""

    if outcome.status != "success":
        raise AssertionError(outcome.status + ": " + outcome.message)
    value = json.loads(outcome.result)["payload"].get(field)
    if type(value) is not list:
        return value
    return [{k: v for k, v in row.items() if k != "type"} if type(row) is dict else row for row in value]


def problems(outcome):
    """The located messages of a refusal."""

    return [(e["location"], e["message"]) for e in json.loads(outcome.error)["payload"]["errors"]]


def answer(component, command, fields):
    """The sorted request and the result rows of one operation, before encoding."""

    from machine_component.adapter import Request, admit
    from machine_sorter.support import WriterContext

    container = component.open()
    data = request_bytes(component, command, fields)
    payload, refused = admit(container, container.index["commands"][command]["request_bundle"], data, WriterContext(
        "fixture", component.rules_sha256, command=command, fixture_document_sha256="0" * 64,
        to_stage=component.component + "." + command,
    ))
    if payload is None:
        raise AssertionError(refused)
    request = Request(payload)
    return request, component.operations[command](request).fields


def undetected(component, command, fields, changes):
    """The verification IDs that accept a wrong result, or refuse the right one.

    ``changes``: (ID, function that damages a copy of the result rows). A check
    that raises on damaged rows has detected them: the adapter reports exit 1.
    """

    request, good = answer(component, command, fields)
    found = [name for name, holds in component.checks.items() if holds(request, good) is not True]
    for name, damage in changes:
        wrong = {key: [dict(row) for row in value] if type(value) is list else value for key, value in good.items()}
        damage(wrong)
        if wrong == good:
            raise AssertionError(name + ": the damage changed nothing")
        try:
            if component.checks[name](request, wrong) is True:
                found.append(name)
        except (ArithmeticError, LookupError, StopIteration, TypeError, ValueError):
            pass
    return found


def undeclared(stem, module_file, additions=()):
    """Columns of a project's own tables that README §G.5 does not name.

    Compares the declaration with the quoted section, not with the generated
    documents. ``additions`` are the ``Table.column`` names the design adds.
    """

    import re
    from pathlib import Path
    from machine_component.rules import parse

    folder, number = Path(module_file).resolve().parents[1], stem[1:]
    text = (folder.parent / "reference" / ("PROJECT_%s_GOVERNING_PASSAGES.md" % number)).read_text(encoding="utf-8")
    section = text.split("## Section G.5.%d," % int(number), 1)[1].split("\n````\n\n", 1)[0]
    _head, body = parse((folder / "rules" / (stem + ".tables.txt")).read_text(encoding="utf-8"))
    missing = []
    for table in body["tables"]:
        if not table["architecture_id"].startswith("P%s.T." % number):
            continue
        parts = re.split("`%s`" % re.escape(table["architecture_id"]), section)
        if len(parts) < 2:
            missing.append(table["table"])
            continue
        chunks = [re.split(r"\n- `P\d\d\.T\.|\n\*\*[A-G]\. ", part)[0] for part in parts[1:]]
        for column in body["columns"]:
            if column["table"] == table["table"] and not any("`%s`" % column["column"] in chunk for chunk in chunks):
                missing.append(table["table"] + "." + column["column"])
    return sorted(set(missing) ^ set(additions))


def _others(value, column):
    """Small wrong values of the same kind for one cell."""

    if type(value) is bool:
        return [not value]
    if type(value) is int:
        return [value + 1, value - 1]
    if type(value) is Fraction:
        return [value + Fraction(1, 7), value - Fraction(1, 7), value + 1]
    if type(value) in (list, tuple):
        found = [list(value[:-1]), list(value) + list(value[-1:])]
        return found + [[*value[:k], other, *value[k + 1:]] for k in range(len(value)) for other in _others(value[k], None)]
    if column and column.get("enum_values"):
        return [name for name in column["enum_values"] if name != value]
    return [value + "x"]


def sweep(component, command, fields):
    """Change one supplied cell, or drop one row or cell, at a time. README §F.6, D77-01.

    Returns (accepted, broken). ``accepted``: the "field.column" and "field -row"
    places where some single change still gives a result. Each must be a free
    datum, and the test that calls this lists them by hand with the reason.
    ``broken``: changes that ended as an internal failure; there must be none.
    """

    container = component.open()
    bundle = container.index["commands"][command]["request_bundle"]
    tables = {row["field"]: row.get("table") for row in container.index["bundles"] if row["bundle"] == bundle}
    columns = {(row["table"], row["column"]): row for row in container.index["columns"]}
    accepted, broken = set(), []

    def attempt(place, change):
        try:
            data = request_bytes(component, command, change)
        except ValueError:
            return
        out = handle(component, command, data)
        if out.status == "success":
            accepted.add(place)
        elif out.status != "input-refusal":
            broken.append((place, out.message))

    # The trusted container is opened once; it is the same for every attempt.
    with mock.patch.object(Component, "open", lambda _self: container):
        for name, value in fields.items():
            if name == "sources":
                continue
            if tables[name] is None:
                for other in _others(value, None):
                    attempt(name, dict(fields, **{name: other}))
                continue
            for k, row in enumerate(value):
                attempt(name + " -row", dict(fields, **{name: value[:k] + value[k + 1:]}))
                for column, cell in row.items():
                    if cell is None:
                        continue
                    changes = [dict(row, **{column: other}) for other in _others(cell, columns[tables[name], column])]
                    changes.append({key: item for key, item in row.items() if key != column})
                    for change in changes:
                        attempt(name + "." + column, dict(fields, **{name: [*value[:k], change, *value[k + 1:]]}))
    return accepted, broken
