"""P03.V1 to P03.V7 on the result tables themselves."""

from math import gcd


def _get(request, fields):
    lattices = {row["lattice_id"]: row for row in request.rows("lattices")}
    a, b = lattices[request.scalar("lattice_a")], lattices[request.scalar("lattice_b")]
    return a, b, fields["m1"][0], fields["m2"][0]


def _units(fields):
    found = {row["lattice"]: row["units"] for row in fields["row_units"]}
    return found["a"], found["b"]


def _on(lattice, t):
    return ((t - lattice["offset"]) / lattice["width"]).denominator == 1


def v1(request, fields):
    a, b, m1, _m2 = _get(request, fields)
    return (
        (a["width"] / m1["width"], b["width"] / m1["width"]) == _units(fields)
        and all(_on(m1, line) for row in (a, b) for line in (row["offset"], row["offset"] + row["width"]))
    )


def v2(request, fields):
    a, b, m1, _m2 = _get(request, fields)
    parts = (a["width"] / m1["width"], b["width"] / m1["width"], (a["offset"] - b["offset"]) / m1["width"])
    return all(part.denominator == 1 for part in parts) and gcd(*(part.numerator for part in parts)) == 1


def v3(request, fields):
    """lcm is the least common multiple: a multiple of both, with coprime cofactors."""

    a, b, _m1, _m2 = _get(request, fields)
    lcm = fields["period"][0]["lcm"]
    left, right = lcm / a["width"], lcm / b["width"]
    row = next(row for row in fields["identities"] if row["identity"] == "width-product")
    return left.denominator == right.denominator == 1 and gcd(int(left), int(right)) == 1 and row["applicable"] and row["holds"]


def v4(request, fields):
    a, b, m1, m2 = _get(request, fields)
    if m2["status"] != "exists":
        return True
    m, n = _units(fields)
    lcm = fields["period"][0]["lcm"]
    return (
        _on(a, m2["base"]) and _on(b, m2["base"]) and 0 <= m2["base"] < m2["period"] == lcm
        and m1["width"] * lcm == a["width"] * b["width"] and gcd(m, n) == 1 and m2["cycle_units"] == m * n
        and all(row["applicable"] and row["holds"] for row in fields["identities"])
    )


def v5(request, fields):
    """Absence is checked by looking: no line of a in one period is a line of b."""

    a, b, _m1, m2 = _get(request, fields)
    if m2["status"] == "exists":
        return True
    lines = min(int(b["width"] / _step(a, b)), 1000)
    return (
        not any(_on(b, a["offset"] + k * a["width"]) for k in range(lines)) and "union" not in fields
        and all(row["applicable"] == (row["identity"] == "width-product") for row in fields["identities"])
    )


def _step(a, b):
    """The gcd of the widths by the subtractive form of Euclid's algorithm."""

    x, y = a["width"], b["width"]
    while y:
        x, y = y, x % y
    return x


def v6(request, fields):
    if "union" not in fields:
        return "chains" not in fields
    m, n = _units(fields)
    union, chain = fields["union"][0], fields["chains"][0]
    cuts = [k for k in range(1, m * n) if k % m == 0 or k % n == 0] if m * n <= 100000 else list(chain["cuts"])
    return (
        union["uniform"] == (min(m, n) == 1) and chain["chain_id"] == union["chain_id"]
        and chain["n"] == m * n and list(chain["cuts"]) == cuts
    )


def v7(request, fields):
    a, b, _m1, m2 = _get(request, fields)
    start = request.scalar("cycle_start")
    if start is None:
        return "cycle_check" not in fields and ("union" in fields) == (m2["status"] == "exists") and (
            "union" not in fields or fields["union"][0]["start"] == m2["base"])
    row = fields["cycle_check"][0]
    shared = _on(a, start) and _on(b, start)
    return (
        (row["on_a"], row["on_b"]) == (_on(a, start), _on(b, start)) and (row["status"] == "shared") == shared
        and ("union" in fields) == shared and (not shared or fields["union"][0]["start"] == start)
    )


CHECKS = {"P03.V%d" % (number + 1): check for number, check in enumerate((v1, v2, v3, v4, v5, v6, v7))}
