"""P08.V1 to P08.V5 on the result tables themselves."""


def _one(request, name):
    return (request.rows(name) or [None])[0]


def _items(request):
    found = {}
    for row in request.rows("items"):
        found.setdefault(row["item_id"], set()).add(row["attribute"])
    return found


def _class(parts):
    """From the signs of c_(j+1) - c_j; not the core's comparison."""

    signs = {(b > a) - (b < a) for a, b in zip(parts, parts[1:])} - {0}
    return {(): "affine", (-1,): "convex", (1,): "concave"}.get(tuple(sorted(signs)), "mixed")


def v1(request, fields):
    if "outcome" not in fields:
        return True
    row, journey, valuation = fields["outcome"][0], _one(request, "journey"), _one(request, "valuation")
    wanted = {"not-arrived": "incomplete", "not-first-arrival": None}.get(journey["status"], valuation.get("valence"))
    return (
        row.get("outcome") == wanted and (row["evaluation"] == "not-evaluated") == (journey["status"] == "not-first-arrival")
        and (wanted == valuation.get("valence") or valuation.get("valence") is None)
    )


def v2(request, fields):
    """Match means every c_j = c*. A match is affine; with n1 = J c*, the converse holds."""

    if "outcome" not in fields:
        return True
    row, curve, reference = fields["outcome"][0], _one(request, "curve"), _one(request, "valuation").get("reference_c")
    if not request.rows("episode"):
        return row.get("shape") is None and row.get("training_match") is None
    parts, match = curve["composition"], row.get("training_match")
    if (match is None) != (reference is None) or row.get("shape") != _one(request, "shape")["class"]:
        return False
    if match is None:
        return True
    return (
        match == (set(parts) == {reference}) and (not match or row["shape"] == "affine")
        and (curve["n1"] != len(parts) * reference or match == (row["shape"] == "affine"))
    )


def v3(request, fields):
    if "implications" not in fields:
        return True
    items, asked = _items(request), {row["implication_id"]: row for row in request.rows("implications")}
    good = {row["attribute"] for row in fields["shared"]} == {
        a for have in items.values() for a in have if all(a in other for other in items.values())
    }
    for row in fields["implications"]:
        rule = asked.pop(row["implication_id"])
        having = {name for name, have in items.items() if all(a in have for a in rule["premise"])}
        holding = {name for name in having if all(a in items[name] for a in rule["conclusion"])}
        good = good and row["valid"] == (having == holding) and row["vacuous"] == (not having)
        good = good and (row.get("counterexample") is None if row["valid"] else row["counterexample"] in having - holding)
    return good and not asked


def v4(request, fields):
    return all(
        len({row["attribute"], row["complement"]} & have) == 1
        for have in _items(request).values() for row in request.rows("complements")
    )


def v5(request, fields):
    """The curve, its shape, and the episode agree on the one terminal count."""

    episode, curve, shape = _one(request, "episode"), _one(request, "curve"), _one(request, "shape")
    return episode is None or (
        episode["n1"] == curve["n1"] == sum(curve["composition"]) and shape["curve_id"] == curve["curve_id"]
        and shape["representation"] == "polygon" and shape["class"] == _class(curve["composition"])
    )


CHECKS = {"P08.V%d" % (number + 1): check for number, check in enumerate((v1, v2, v3, v4, v5))}
