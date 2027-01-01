"""P05.V1 to P05.V5 on the result tables themselves."""

from fractions import Fraction
from itertools import groupby


def _samples(fields):
    found = {}
    for row in sorted(fields.get("samples", ()), key=lambda row: row["k"]):
        found.setdefault((row["curve_id"], row["representation"]), []).append(row["height"])
    return found


def _shapes(fields):
    return {(row["curve_id"], row["representation"]): row["class"] for row in fields.get("shapes", ())}


def _constant(values):
    return len(set(values)) == 1


def v1(request, fields):
    """Each representation from its own law at every line, not from its builder."""

    samples, good = _samples(fields), True
    for curve in fields.get("curves", ()):
        parts, total = curve["composition"], len(curve["composition"])
        ends = [sum(parts[:j]) for j in range(total + 1)]
        rows = [(row["j"], row["column"], row["height"]) for row in fields["knots"] if row["curve_id"] == curve["curve_id"]]
        good = good and sorted(rows) == [(j, end, Fraction(j, total)) for j, end in enumerate(ends)]
        for name in ("polygon", "staircase"):
            heights = samples[curve["curve_id"], name]
            good = good and len(heights) == curve["n1"] + 1 == sum(parts) + 1
            good = good and heights[0] == 0 and heights[-1] == 1 and heights == sorted(heights)
            for k, height in enumerate(heights):
                level = max(j for j, end in enumerate(ends) if end <= k)
                exact = Fraction(level, total)
                if name == "polygon" and k < curve["n1"]:
                    exact += Fraction(k - ends[level], parts[level] * total)
                good = good and height == exact
    return good


def v2(request, fields):
    """Polygon class from the order of the parts: 02 Prop 13, 03 Prop 5.4."""

    shapes, good = _shapes(fields), True
    for curve in fields.get("curves", ()):
        parts = list(curve["composition"])
        falling, rising = parts == sorted(parts, reverse=True), parts == sorted(parts)
        expected = {(True, True): "affine", (True, False): "convex", (False, True): "concave", (False, False): "mixed"}[falling, rising]
        good = good and shapes[curve["curve_id"], "polygon"] == expected and (expected == "affine") == _constant(parts)
    return good


def v3(request, fields):
    """Staircase samples affine only for all ones (K6a); second differences agree."""

    shapes, samples, good = _shapes(fields), _samples(fields), True
    for curve in fields.get("curves", ()):
        good = good and (shapes[curve["curve_id"], "staircase"] == "affine") == (set(curve["composition"]) == {1})
    if "second_differences" in fields:
        rows = {(row["curve_id"], row["representation"], row["k"]): row["value"] for row in fields["second_differences"]}
        wanted = {
            (*name, k): (heights[k + 1] - heights[k]) - (heights[k] - heights[k - 1])
            for name, heights in samples.items() for k in range(1, len(heights) - 1)
        }
        good = good and rows == wanted
        for name, turns in groupby(sorted(rows), key=lambda key: key[:2]):
            signs = {(rows[key] > 0) - (rows[key] < 0) for key in turns} - {0}
            good = good and shapes[name] == {(): "affine", (1,): "convex", (-1,): "concave"}.get(tuple(signs), "mixed")
    return good


def v4(request, fields):
    if "refined" not in fields:
        return True
    row, shapes = fields["refined"][0], _shapes(fields)
    curves = {curve["curve_id"]: curve for curve in fields["curves"]}
    before, after = curves[row["curve_id"]], curves[row["refined_curve_id"]]
    def same(name):
        return shapes[before["curve_id"], name] == shapes[after["curve_id"], name]
    return (
        [part * row["factor"] for part in before["composition"]] == list(after["composition"])
        and after["n1"] == row["factor"] * before["n1"]
        and row["polygon_class_same"] is True and same("polygon") and row["staircase_class_same"] == same("staircase")
    )


def _partitions(n):
    """p(n) by adding one part size at a time, without listing anything."""

    ways = [1] + [0] * n
    for part in range(1, n + 1):
        for total in range(part, n + 1):
            ways[total] += ways[total - part]
    return ways[n]


def v5(request, fields):
    if "census" not in fields:
        return True
    n = request.scalar("n")
    count = {row["class"]: row["count"] for row in fields["census"]}
    return (
        all(row["n"] == n for row in fields["census"]) and sum(count.values()) == 2 ** (n - 1)
        and count["affine"] == sum(1 for d in range(1, n + 1) if n % d == 0)
        and count["affine"] + count["convex"] == count["affine"] + count["concave"] == _partitions(n)
    )


CHECKS = {"P05.V%d" % (number + 1): check for number, check in enumerate((v1, v2, v3, v4, v5))}
