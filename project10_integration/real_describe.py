"""Comparison of describe tables with the constants of the case. D61-03. ED-61A-4.

Nothing here calculates a cut, a length, or a composition. What is found comes from
the accepted ``payload_of``: a table is a tuple, and a row is a dict of column to
value. Decoding has already proved the row type of each table.
"""

from project10_integration import real_pins as pins


def row_differs(found, wanted):
    """True unless ``found`` has exactly the wanted columns and exact values.

    Columns are compared by name, not by position. An absent, added, or exchanged
    column differs, so an absent or added ``block_length`` differs too.
    """

    if type(found) is not dict or any(type(column) is not str for column in found):
        return True
    names = [column for column, _value in wanted]
    # A constant that names a column twice is wrong. It never matches.
    if len(set(names)) != len(names) or set(found) != set(names):
        return True
    return any(not pins.exact_same(found[column], value) for column, value in wanted)


def rows_differ(found, wanted):
    """True unless both tables have the same rows in the same order."""

    if type(found) is not tuple or len(found) != len(wanted):
        return True
    return any(map(row_differs, found, wanted))


def describe_request_problem(case, payload):
    """True unless the payload is exactly the one request table of the case.

    ``chains`` and ``compositions`` together, or any ``sources``, are refused.
    """

    if type(payload) is not dict or set(payload) != {case.request_field}:
        return True
    return rows_differ(payload[case.request_field], case.request_rows)


def table_request_problem(case, payload):
    """True unless the payload is exactly the request of the case. ED-67-4.

    A request of these operations has plain numbers, tables, or both. A field that
    the case does not name, ``sources`` included, is refused.
    """

    if type(payload) is not dict or set(payload) != {name for name, _value in case.request}:
        return True
    return any(
        rows_differ(payload[name], value) if type(value) is tuple
        else not pins.exact_same(payload[name], value)
        for name, value in case.request
    )


def table_result_problem(case, payload):
    """The reason of the first wrong table, in the order of the case, or None. ED-67-4.

    A row of ``absences`` says that no such partition exists. It is an expected
    answer. An empty table must be there and be empty.
    """

    tables = payload if type(payload) is dict else {}
    for name, wanted in case.result:
        if rows_differ(tables.get(name), wanted):
            return " ".join((case.command, name, "mismatch"))
    return None


def describe_result_problem(case, payload):
    """The reason of the first wrong table, or None. ED-61-12.

    An absent or malformed table gives its own reason. ``is_equal`` false is an
    expected value of an unequal case. It is never a failure.
    """

    tables = payload if type(payload) is dict else {}
    for name, wanted, reason in (
        ("chains", case.chains, "describe chain mismatch"),
        ("blocks", case.blocks, "describe block mismatch"),
        ("properties", case.properties, "describe properties mismatch"),
    ):
        if rows_differ(tables.get(name), wanted):
            return reason
    return None
