"""S.OP.CHECK. A passing check is required before a rule-set SHA is offered."""

import re

from machine_sorter.schemas import (
    COLUMN_TYPES,
    CONSTRAINTS,
    DASH,
    FIXED_UNITS,
    INTEGER_TYPES,
    LIST_CONSTRAINTS,
    NUMERIC_CONSTRAINTS,
    PRESENCE,
    RATIONAL_TYPES,
    RELATIONS,
    SCOPES,
    TEXT_TYPES,
)
from machine_sorter.support import CheckReport, RejectionRow, rejection_csv, rows_of

_UNIT_NAT = re.compile(r"^nat\([A-Za-z0-9][A-Za-z0-9_.-]{0,63}\)$")
_UNIT_COLS = re.compile(r"^cols\([A-Za-z0-9][A-Za-z0-9_.-]{0,63}\)$")
_UNIT_N = re.compile(r"^unit\([1-9][0-9]*\)$")
_RESERVED = frozenset({"KeyPart", "SourceRef", "sources"})
_KEY_FORBIDDEN = frozenset({"BOOL", "LIST", "KEY"})
_RATIONAL_RELATION = frozenset({"RAT", "TIME", "WIDTH", "HEIGHT"})

# Named so a mutation test can remove one check. S.V9.
CHECKS = {}


def _unit_ok(unit):
    if type(unit) is not str:
        return False
    if unit in FIXED_UNITS:
        return True
    return (
        _UNIT_NAT.fullmatch(unit) is not None
        or _UNIT_COLS.fullmatch(unit) is not None
        or _UNIT_N.fullmatch(unit) is not None
    )


def _signature(row, names):
    found = []
    for name in names:
        value = row.get(name, None)
        if type(value) is tuple:
            value = tuple(value)
        found.append(value)
    return tuple(found)


def check_rules(rule_document, architecture_document):
    rules = rule_document.payload
    arch = architecture_document.payload
    book = []

    def run(name, function):
        current = CHECKS.get(name, function)
        current(rules, arch, book)

    run("S.K1", _k1)
    run("S.K2", _k2)
    run("S.K3", _k3)
    run("S.K4", _k4)
    run("S.K5", _k5)
    run("S.K6", _k6)
    run("S.K7", _k7)
    run("S.K8", _k8)
    run("S.K9", _k9)
    run("S.K10", _k10)
    run("S.K11", _k11)
    failed = [row for row in book if row.actual == "fail"]
    rows = tuple(failed if failed else book)
    passed = not failed
    return CheckReport(passed, rows, rejection_csv(rows))


def _fact(book, check, ok, reason="", table="", key="", column="", rule_id="",
          expected="", actual_text=""):
    book.append(RejectionRow(
        check, step=int(check[3:]), record=rule_id, table=table, key=key,
        column=column, rule_id=rule_id, expected=expected,
        actual="pass" if ok else "fail",
        reason="" if ok else reason or actual_text,
    ))


def _k1(rules, arch, book):
    del arch
    tables = rows_of(rules, "tables")
    bundles = rows_of(rules, "bundles")
    names = {row["table"] for row in tables}
    bundle_names = {row["bundle"] for row in bundles}
    seen = set()
    ok = True
    for row in tables:
        if row["table"] in seen:
            ok = False
            _fact(book, "S.K1", False, "duplicate", table=row["table"])
        seen.add(row["table"])
        if row["table"] in bundle_names or row["table"] in _RESERVED:
            ok = False
            _fact(book, "S.K1", False, "name-collision", table=row["table"])
    for row in bundles:
        if row["field"] in _RESERVED:
            ok = False
            _fact(book, "S.K1", False, "name-collision", table=row["bundle"],
                  column=row["field"])
    groups = (
        ("commands", ("command",)),
        ("columns", ("table", "column")),
        ("foreign_keys", ("fk_id",)),
        ("conditions", ("table", "column")),
        ("relations", ("table", "relation_id")),
        ("bundles", ("bundle", "field")),
        ("field_conditions", ("bundle", "field")),
        ("edges", ("edge_id",)),
        ("edge_steps", ("edge_id", "pipeline", "step")),
        ("edge_maps", ("edge_id", "pipeline", "item")),
        ("sections", ("bundle",)),
        ("writers", ("bundle", "writer_id")),
    )
    parents = {
        "columns": names,
        "conditions": names,
        "relations": names,
        "foreign_keys": names,
    }
    for list_name, key_names in groups:
        found = set()
        for row in rows_of(rules, list_name):
            key = tuple(row.get(name) for name in key_names)
            if key in found:
                ok = False
                _fact(book, "S.K1", False, "duplicate", table=list_name,
                      rule_id=str(key[0] if key else ""))
            found.add(key)
            parent = parents.get(list_name)
            if parent is not None and row.get("table") not in parent:
                ok = False
                _fact(book, "S.K1", False, "orphan", table=row.get("table", ""))
    if ok:
        _fact(book, "S.K1", True)


def _k2(rules, arch, book):
    del arch
    ok = True
    for row in rows_of(rules, "columns"):
        kind = row["column_type"]
        if kind == "OFFSET" or kind not in COLUMN_TYPES:
            ok = False
            _fact(book, "S.K2", False, "type", table=row["table"],
                  column=row["column"])
            continue
        item = row.get("list_item_type")
        if kind == "LIST":
            if item not in COLUMN_TYPES or item in {"LIST", "KEY", "ENUM"}:
                ok = False
                _fact(book, "S.K2", False, "list-item", table=row["table"],
                      column=row["column"])
        elif item is not None:
            ok = False
            _fact(book, "S.K2", False, "list-item", table=row["table"],
                  column=row["column"])
        if not _unit_ok(row["unit"]):
            ok = False
            _fact(book, "S.K2", False, "unit", table=row["table"],
                  column=row["column"])
        if row["presence"] not in PRESENCE:
            ok = False
            _fact(book, "S.K2", False, "presence", table=row["table"],
                  column=row["column"])
        for constraint in row.get("constraints", ()):
            if constraint not in CONSTRAINTS:
                ok = False
                _fact(book, "S.K2", False, "constraint", table=row["table"],
                      column=row["column"], expected=constraint)
            elif constraint in NUMERIC_CONSTRAINTS and kind not in (
                INTEGER_TYPES | RATIONAL_TYPES
            ):
                ok = False
                _fact(book, "S.K2", False, "constraint", table=row["table"],
                      column=row["column"])
            elif constraint in LIST_CONSTRAINTS and kind != "LIST":
                ok = False
                _fact(book, "S.K2", False, "constraint", table=row["table"],
                      column=row["column"])
        if kind == "ENUM" and not row.get("enum_values"):
            ok = False
            _fact(book, "S.K2", False, "enum", table=row["table"],
                  column=row["column"])
    if ok:
        _fact(book, "S.K2", True)


def _k3(rules, arch, book):
    del arch
    columns = rows_of(rules, "columns")
    by_table = {}
    for row in columns:
        by_table.setdefault(row["table"], []).append(row)
    ok = True
    for table in rows_of(rules, "tables"):
        keys = table["key_columns"]
        if not keys:
            ok = False
            _fact(book, "S.K3", False, "empty-key", table=table["table"])
            continue
        present = {row["column"]: row for row in by_table.get(table["table"], [])}
        for name in keys:
            row = present.get(name)
            if row is None or row["presence"] != "required" or not row["is_key"]:
                ok = False
                _fact(book, "S.K3", False, "key", table=table["table"], column=name)
            elif row["column_type"] in _KEY_FORBIDDEN or row["column_type"] == "LIST":
                ok = False
                _fact(book, "S.K3", False, "key-type", table=table["table"],
                      column=name)
        for row in present.values():
            marked = bool(row["is_key"])
            if marked != (row["column"] in keys):
                ok = False
                _fact(book, "S.K3", False, "is-key", table=table["table"],
                      column=row["column"])
            if row["column_type"] in _KEY_FORBIDDEN and marked:
                ok = False
                _fact(book, "S.K3", False, "key-type", table=table["table"],
                      column=row["column"])
    if ok:
        _fact(book, "S.K3", True)


def _k4(rules, arch, book):
    del arch
    tables = {row["table"]: row for row in rows_of(rules, "tables")}
    columns = {}
    for row in rows_of(rules, "columns"):
        columns[(row["table"], row["column"])] = row
    ok = True
    for row in rows_of(rules, "foreign_keys"):
        target = tables.get(row["target_table"])
        good = (
            row["presence"] in {"required", "optional"}
            and row["scope"] in SCOPES
            and target is not None
            and tuple(row["target_columns"]) == tuple(target["key_columns"])
        )
        if not good:
            ok = False
            _fact(book, "S.K4", False, "foreign-key", table=row["table"],
                  rule_id=row["fk_id"])
            continue
        for name in row["columns"]:
            if (row["table"], name) not in columns:
                ok = False
                _fact(book, "S.K4", False, "foreign-key", table=row["table"],
                      column=name, rule_id=row["fk_id"])
        pairs = list(zip(row["columns"], row["target_columns"]))
        if len(pairs) != len(row["columns"]):
            ok = False
        for left, right in pairs:
            one = columns.get((row["table"], left))
            two = columns.get((row["target_table"], right))
            if one is None or two is None or one["column_type"] != two["column_type"] or one["unit"] != two["unit"]:
                ok = False
                _fact(book, "S.K4", False, "foreign-key", table=row["table"],
                      column=left, rule_id=row["fk_id"])
    if ok:
        _fact(book, "S.K4", True)


def _k5(rules, arch, book):
    del arch
    columns = {(row["table"], row["column"]): row for row in rows_of(rules, "columns")}
    edges = []
    ok = True
    for row in rows_of(rules, "conditions"):
        controlled = columns.get((row["table"], row["column"]))
        controller = columns.get((row["table"], row["when_column"]))
        if controlled is None or controller is None:
            ok = False
            _fact(book, "S.K5", False, "condition", table=row["table"],
                  column=row["column"])
            continue
        if controlled["presence"] != "conditional":
            ok = False
            _fact(book, "S.K5", False, "condition", table=row["table"],
                  column=row["column"])
        if controller["column_type"] not in {"ENUM", "BOOL"}:
            ok = False
            _fact(book, "S.K5", False, "condition", table=row["table"],
                  column=row["when_column"])
        allowed = set(controller.get("enum_values", ()))
        if controller["column_type"] == "BOOL":
            allowed = {"true", "false"}
        if not row["when_values"] or any(value not in allowed for value in row["when_values"]):
            ok = False
            _fact(book, "S.K5", False, "bad-controller-value", table=row["table"],
                  column=row["column"])
        edges.append((row["when_column"], row["column"], row["table"]))
    if _cycle(edges):
        ok = False
        _fact(book, "S.K5", False, "cycle")
    conditional = [
        row for row in rows_of(rules, "columns") if row["presence"] == "conditional"
    ]
    covered = {(row["table"], row["column"]) for row in rows_of(rules, "conditions")}
    for row in conditional:
        if (row["table"], row["column"]) not in covered:
            ok = False
            _fact(book, "S.K5", False, "condition", table=row["table"],
                  column=row["column"])
    if ok:
        _fact(book, "S.K5", True)


def _cycle(edges):
    graph = {}
    for left, right, table in edges:
        graph.setdefault((table, left), set()).add((table, right))
    seen = set()
    stack = set()

    def visit(node):
        if node in stack:
            return True
        if node in seen:
            return False
        stack.add(node)
        for nxt in graph.get(node, ()):
            if visit(nxt):
                return True
        stack.remove(node)
        seen.add(node)
        return False

    return any(visit(node) for node in graph)


def _k6(rules, arch, book):
    del arch
    columns = {(row["table"], row["column"]): row for row in rows_of(rules, "columns")}
    tables = {row["table"]: row for row in rows_of(rules, "tables")}
    ok = True
    seen_table = {}
    for row in rows_of(rules, "bundles"):
        kind = row["field_kind"]
        if kind == "table":
            if row.get("table") not in tables or row.get("scalar_type") is not None:
                ok = False
                _fact(book, "S.K6", False, "bundle", table=row["bundle"],
                      column=row["field"])
            else:
                prior = seen_table.get((row["bundle"], row["table"]))
                if prior is not None:
                    ok = False
                    _fact(book, "S.K6", False, "bundle", table=row["bundle"],
                          column=row["field"])
                seen_table[(row["bundle"], row["table"])] = row["field"]
        elif kind == "scalar":
            scalar_type = row.get("scalar_type")
            if scalar_type not in COLUMN_TYPES or scalar_type in {"KEY"}:
                ok = False
                _fact(book, "S.K6", False, "scalar", table=row["bundle"],
                      column=row["field"])
            if not _unit_ok(row.get("scalar_unit", DASH)):
                ok = False
                _fact(book, "S.K6", False, "unit", table=row["bundle"],
                      column=row["field"])
            if scalar_type == "LIST":
                item = row.get("scalar_list_item_type")
                if item not in COLUMN_TYPES or item in {"LIST", "KEY", "ENUM"}:
                    ok = False
                    _fact(book, "S.K6", False, "list-item", table=row["bundle"],
                          column=row["field"])
            if scalar_type == "ENUM" and not row.get("scalar_enum_values"):
                ok = False
                _fact(book, "S.K6", False, "enum", table=row["bundle"],
                      column=row["field"])
        else:
            ok = False
            _fact(book, "S.K6", False, "bundle", table=row["bundle"],
                  column=row["field"])
        if row["presence"] not in PRESENCE:
            ok = False
            _fact(book, "S.K6", False, "presence", table=row["bundle"],
                  column=row["field"])
        if "min_rows" in row and "max_rows" in row and row["min_rows"] > row["max_rows"]:
            ok = False
            _fact(book, "S.K6", False, "cardinality", table=row["bundle"],
                  column=row["field"])
    field_rows = {(row["bundle"], row["field"]): row for row in rows_of(rules, "bundles")}
    for row in rows_of(rules, "field_conditions"):
        host = field_rows.get((row["bundle"], row["field"]))
        if host is None or host["presence"] != "conditional":
            ok = False
            _fact(book, "S.K6", False, "not-conditional-field", table=row["bundle"],
                  column=row["field"])
            continue
        controller = _controller(rules, row, field_rows, columns)
        if controller is None:
            ok = False
            _fact(book, "S.K6", False, "unknown-controller", table=row["bundle"],
                  column=row["field"])
            continue
        if controller.get("singleton") is False:
            ok = False
            _fact(book, "S.K6", False, "controller-not-singleton",
                  table=row["bundle"], column=row["field"])
        if controller["type"] not in {"ENUM", "BOOL"}:
            ok = False
            _fact(book, "S.K6", False, "bad-controller-type", table=row["bundle"],
                  column=row["field"])
        if any(value not in controller["values"] for value in row["when_values"]):
            ok = False
            _fact(book, "S.K6", False, "bad-controller-value", table=row["bundle"],
                  column=row["field"])
    conditional_fields = [
        row for row in rows_of(rules, "bundles") if row["presence"] == "conditional"
    ]
    covered = {(row["bundle"], row["field"]) for row in rows_of(rules, "field_conditions")}
    for row in conditional_fields:
        if (row["bundle"], row["field"]) not in covered:
            ok = False
            _fact(book, "S.K6", False, "missing-field-condition", table=row["bundle"],
                  column=row["field"])
    graph = []
    for row in rows_of(rules, "field_conditions"):
        graph.append((row["when_field"], row["field"], row["bundle"]))
    if _cycle(graph):
        ok = False
        _fact(book, "S.K6", False, "field-condition-cycle")
    if ok:
        _fact(book, "S.K6", True)


def _controller(rules, condition, field_rows, columns):
    host = field_rows.get((condition["bundle"], condition["when_field"]))
    if host is None:
        return None
    if host["field_kind"] == "scalar":
        values = set(host.get("scalar_enum_values", ()))
        if host.get("scalar_type") == "BOOL":
            values = {"true", "false"}
        return {"type": host.get("scalar_type"), "values": values, "singleton": True}
    if host["field_kind"] != "table":
        return None
    column_name = condition.get("when_column")
    column = columns.get((host.get("table"), column_name))
    if column is None:
        return None
    maximum = host.get("max_rows")
    values = set(column.get("enum_values", ()))
    if column["column_type"] == "BOOL":
        values = {"true", "false"}
    return {
        "type": column["column_type"],
        "values": values,
        "singleton": maximum == 1,
    }


def _k7(rules, arch, book):
    del arch
    columns = {(row["table"], row["column"]): row for row in rows_of(rules, "columns")}
    ok = True
    for row in rows_of(rules, "relations"):
        left = columns.get((row["table"], row["left"]))
        right = columns.get((row["table"], row["right"]))
        good = (
            left is not None and right is not None
            and left["column_type"] in _RATIONAL_RELATION
            and left["column_type"] == right["column_type"]
            and left["unit"] == right["unit"]
            and row["op"] in RELATIONS
        )
        if not good:
            ok = False
            _fact(book, "S.K7", False, "relation", table=row["table"],
                  rule_id=row["relation_id"])
    if ok:
        _fact(book, "S.K7", True)


def _k8(rules, arch, book):
    del arch
    ok = True
    bundles = {}
    for row in rows_of(rules, "bundles"):
        bundles.setdefault(row["bundle"], []).append(row)
    columns = {(row["table"], row["column"]): row for row in rows_of(rules, "columns")}
    commands = rows_of(rules, "commands")
    edges = rows_of(rules, "edges")
    steps = rows_of(rules, "edge_steps")
    maps = rows_of(rules, "edge_maps")
    graph = []
    for edge in edges:
        producers = [
            row for row in bundles.get(edge["from_bundle"], [])
            if row["field_kind"] == "table"
        ]
        if edge["from_ruleset"] == rules.get("ruleset_id") and not producers and edge["from_bundle"] not in bundles:
            ok = False
            _fact(book, "S.K8", False, "producer", rule_id=edge["edge_id"])
        producer_command = _command_for_result(commands, edge["from_bundle"])
        consumer_command = _command_for_request(commands, edge["to_bundle"])
        if producer_command is not None and consumer_command is not None:
            graph.append((
                (edge["from_ruleset"], producer_command),
                (edge["to_ruleset"], consumer_command),
                edge["edge_id"],
            ))
        pipeline_steps = {}
        for step in steps:
            if step["edge_id"] == edge["edge_id"]:
                pipeline_steps.setdefault(step["pipeline"], []).append(step)
        for pipeline, group in pipeline_steps.items():
            ordered = sorted(group, key=lambda item: item["step"])
            seen_tables = []
            for step in ordered:
                if step["op"] in {"start", "join"}:
                    table = step.get("table")
                    if table in seen_tables:
                        ok = False
                        _fact(book, "S.K8", False, "pipeline", rule_id=edge["edge_id"],
                              table=table or "")
                    if table is not None:
                        seen_tables.append(table)
                if step["op"] == "status":
                    ok_values = _literal_texts(step.get("ok_values", ()))
                    blocked = _literal_texts(step.get("blocked_values", ()))
                    if set(ok_values) & set(blocked):
                        ok = False
                        _fact(book, "S.K8", False, "status", rule_id=edge["edge_id"])
            last_expect = None
            for step in ordered:
                if step["op"] == "expect" or step.get("cardinality"):
                    last_expect = step.get("cardinality")
            for item in maps:
                if item["edge_id"] != edge["edge_id"] or item["pipeline"] != pipeline:
                    continue
                if item["to_kind"] == "scalar" and last_expect not in {
                    "exactly-one", "zero-or-one",
                }:
                    ok = False
                    _fact(book, "S.K8", False, "cardinality", rule_id=edge["edge_id"],
                          column=item.get("to_field", ""))
                if item["to_kind"] == "cell" and last_expect is None:
                    ok = False
                    _fact(book, "S.K8", False, "cardinality", rule_id=edge["edge_id"])
                _map_types(item, columns, book)
    if _command_cycle(graph):
        ok = False
        _fact(book, "S.K8", False, "cycle")
    if ok:
        _fact(book, "S.K8", True)


def _literal_texts(values):
    found = []
    for value in values:
        if type(value) is dict and "text" in value:
            found.append(value["text"])
    return found


def _map_types(item, columns, book):
    ref = item["from_ref"]
    if "." not in ref:
        return
    table, column = ref.split(".", 1)
    source = columns.get((table, column))
    if source is None:
        return
    if item["to_kind"] == "cell":
        target = columns.get((item.get("to_table"), item.get("to_column")))
        if target is not None and (
            source["column_type"] != target["column_type"]
            or source["unit"] != target["unit"]
        ):
            _fact(book, "S.K8", False, "map", table=table, column=column,
                  rule_id=item["edge_id"])


def _command_for_result(commands, bundle):
    for row in commands:
        if row["result_bundle"] == bundle:
            return row["command"]
    return None


def _command_for_request(commands, bundle):
    for row in commands:
        if row["request_bundle"] == bundle:
            return row["command"]
    return None


def _command_cycle(edges):
    graph = {}
    for left, right, _edge in edges:
        graph.setdefault(left, set()).add(right)
    seen = set()
    stack = set()

    def visit(node):
        if node in stack:
            return True
        if node in seen:
            return False
        stack.add(node)
        for nxt in graph.get(node, ()):
            if visit(nxt):
                return True
        stack.remove(node)
        seen.add(node)
        return False

    return any(visit(node) for node in list(graph))


def _k9(rules, arch, book):
    pairs = (
        ("commands", "arch_commands", ("component", "command", "request_bundle", "result_bundle"), "command-mismatch"),
        ("tables", "arch_tables", ("architecture_id", "row_statement", "key_columns", "producers", "consumers"), "table-mismatch"),
        ("columns", "arch_columns", ("architecture_id", "column", "position", "column_type", "list_item_type", "unit", "presence", "is_key", "enum_values", "constraints"), "column-mismatch"),
        ("foreign_keys", "arch_foreign_keys", ("fk_id", "table", "columns", "target_table", "target_columns", "presence", "scope"), "foreign-key-mismatch"),
        ("conditions", "arch_conditions", ("table", "column", "when_column", "when_values"), "condition-mismatch"),
        ("relations", "arch_relations", ("table", "relation_id", "left", "op", "right"), "relation-mismatch"),
        ("bundles", "arch_bundles", ("bundle", "field", "field_kind", "table", "presence", "min_rows", "max_rows"), "bundle-mismatch"),
        ("field_conditions", "arch_field_conditions", ("bundle", "field", "when_field", "when_column", "when_values"), "field-condition-mismatch"),
        ("sections", "arch_sections", ("bundle", "owner", "operations", "role", "command"), "section-mismatch"),
        ("writers", "arch_writers", ("bundle", "writer_id", "kind", "component", "command", "edge_id"), "writer-mismatch"),
        ("edges", "arch_edges", ("edge_id", "from_ruleset", "from_bundle", "to_ruleset", "to_bundle"), "edge-mismatch"),
        ("edge_steps", "arch_edge_steps", ("edge_id", "pipeline", "step", "op", "table", "column", "cardinality"), "step-mismatch"),
        ("edge_maps", "arch_edge_maps", ("edge_id", "pipeline", "item", "from_ref", "to_kind", "to_table", "to_column", "to_field", "to_key", "role"), "map-mismatch"),
    )
    ok = True
    for rule_name, arch_name, columns, code in pairs:
        left = [_signature(row, columns) for row in rows_of(rules, rule_name)]
        right = [_signature(row, columns) for row in rows_of(arch, arch_name)]
        if sorted(left, key=repr) != sorted(right, key=repr):
            ok = False
            _fact(book, "S.K9" if rule_name != "field_conditions" else "S.K10",
                  False, code, table=rule_name)
    if ok:
        _fact(book, "S.K9", True)


def _k10(rules, arch, book):
    ok = True
    seen = set()
    for row in rows_of(arch, "arch_commands"):
        identity = (row["component"], row["command"])
        if identity in seen or not row.get("request_bundle") or not row.get("result_bundle"):
            ok = False
            _fact(book, "S.K10", False, "command", rule_id=row.get("command", ""))
        seen.add(identity)
    # Field-condition mismatches are recorded by S.K9's comparison under
    # the code field-condition-mismatch, which S.K10 names.
    if ok:
        _fact(book, "S.K10", True)
    del rules


def _k11(rules, arch, book):
    del arch
    bundles = {}
    for row in rows_of(rules, "bundles"):
        bundles.setdefault(row["bundle"], []).append(row)
    sections = {row["bundle"]: row for row in rows_of(rules, "sections")}
    writers = {}
    for row in rows_of(rules, "writers"):
        writers.setdefault(row["bundle"], []).append(row)
    commands = {row["command"]: row for row in rows_of(rules, "commands")}
    edges = {row["edge_id"]: row for row in rows_of(rules, "edges")}
    ok = True
    for bundle in bundles:
        section = sections.get(bundle)
        if section is None:
            ok = False
            _fact(book, "S.K11", False, "section", table=bundle)
            continue
        if section["command"] not in commands:
            ok = False
            _fact(book, "S.K11", False, "command", table=bundle,
                  rule_id=section["command"])
        group = writers.get(bundle, [])
        if section["role"] == "output":
            if len(group) != 1 or group[0]["kind"] != "invocation":
                ok = False
                reason = "job" if any(row["kind"] == "job" for row in group) else "writer"
                _fact(book, "S.K11", False, reason, table=bundle)
            elif (
                group[0].get("component") != section["owner"]
                or group[0].get("command") != section["command"]
                or commands.get(section["command"], {}).get("component") != section["owner"]
            ):
                ok = False
                _fact(book, "S.K11", False, "writer", table=bundle)
            command = commands.get(section["command"])
            if command is not None and command["result_bundle"] != bundle:
                ok = False
                _fact(book, "S.K11", False, "result", table=bundle)
        elif section["role"] == "input":
            command = commands.get(section["command"])
            if command is not None and command["request_bundle"] != bundle:
                ok = False
                _fact(book, "S.K11", False, "request", table=bundle)
            for row in group:
                if row["kind"] == "fixture":
                    continue
                if row["kind"] == "edge":
                    edge = edges.get(row.get("edge_id"))
                    if edge is None or edge["to_bundle"] != bundle:
                        ok = False
                        _fact(book, "S.K11", False, "edge", table=bundle,
                              rule_id=row.get("edge_id", ""))
                    continue
                ok = False
                _fact(book, "S.K11", False, "job" if row["kind"] == "job" else "writer",
                      table=bundle)
        else:
            ok = False
            _fact(book, "S.K11", False, "role", table=bundle)
    if ok:
        _fact(book, "S.K11", True)
