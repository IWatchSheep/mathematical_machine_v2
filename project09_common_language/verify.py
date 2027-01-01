"""P09.V1 to P09.V5 on the result tables themselves."""

ELSEWHERE = {"w1", "durations", "sound-attributes", "offsets", "fit-mode", "states", "graph", "goal", "valence"}
SKELETON = ("n", "block-order", "block-lengths", "equality", "cuts")


def _blocks(chain):
    marks = [0, *chain["cuts"], chain["n"]]
    return [b - a for a, b in zip(marks, marks[1:])]


def _readings(fields):
    chains = {row["chain_id"]: row for row in fields["chains"]}
    return {(row["fixture_id"], row["reading"]): (chains[row["chain_id"]], row) for row in fields["projections"]}


def v1(request, fields):
    """Both readings are the episode's own (n2, n3, n1)."""

    if "projections" not in fields:
        return True
    found = _readings(fields)
    return all(
        _blocks(found[row["fixture_id"], name][0]) == [row["n2"], row["n3"], row["n1"]] and found[row["fixture_id"], name][1]["unit"] == unit
        for row in request.rows("episodes") for name, unit in (("row1-columns", "cols1"), ("arithmetic", "unit(n)"))
    )


def v2(request, fields):
    """Steps are counted in steps, and agreement with Row 1 is only reported."""

    if "projections" not in fields:
        return True
    found, unions = _readings(fields), {row["fixture_id"]: row["chain_id"] for row in request.rows("unions")}
    source = {(row["fixture_id"], row["chain_id"]): row for row in request.rows("chains")}
    good = True
    for (fixture, name), (chain, row) in found.items():
        row1 = found[fixture, "row1-columns"][0]
        good = good and row["equals_row1"] == ((chain["n"], chain["cuts"]) == (row1["n"], row1["cuts"]))
        if name == "story-steps":
            marks = [r["phase"] for r in request.rows("phases") if r["fixture_id"] == fixture]
            good = good and row["unit"] == "step" and _blocks(chain) == [sum(m == p for m in marks) for p in "AB"]
        if name == "boundary-union":
            original = source[fixture, unions[fixture]]
            good = good and row["unit"] == "cols1" and (chain["n"], chain["cuts"]) == (original["n"], original["cuts"])
    return good and {f for f, name in found if name == "boundary-union"} == set(unions)


def v3(request, fields):
    if "correspondences" not in fields:
        return True
    n = request.scalar("n")
    return all(
        row["holds"] is True and row["left_count"] == row["right_count"] and row["n"] == n for row in fields["correspondences"]
    ) and next(row["left_count"] for row in fields["correspondences"] if row["name"] == "cuts-compositions") == 1 << (n - 1)


def v4(request, fields):
    """Each witness is a true comparison. That one exists is a fact about the
    chosen fixtures, so the tests require it for M and its integer twin."""

    if "witnesses" not in fields:
        return True
    names = sorted(row["fixture_id"] for row in request.rows("readings"))
    shape = {row["fixture_id"]: (row["n2"], row["n3"], row["n1"]) for row in request.rows("episodes")}
    parts = {row["fixture_id"]: row["composition"] for row in request.rows("readings")}
    cuts = {row["fixture_id"]: [row["n2"], row["n2"] + row["n3"]] for row in request.rows("episodes")}
    chains = {(row["fixture_id"], row["chain_id"]): (row["n"], row["cuts"]) for row in request.rows("chains")}
    unions = {row["fixture_id"]: (row["start"], chains[row["fixture_id"], row["chain_id"]]) for row in request.rows("unions")}
    steps = {name: [row["phase"] for row in request.rows("phases") if row["fixture_id"] == name] for name in names}

    def wanted(a, b):
        found = {"heights"} if parts[a] != parts[b] else set()
        for name, left, right in (
            ("n", sum(shape[a]), sum(shape[b])), ("block-order", shape[a], shape[b]), ("block-lengths", sorted(shape[a]), sorted(shape[b])),
            ("equality", len(set(shape[a])) == 1, len(set(shape[b])) == 1), ("cuts", cuts[a], cuts[b]), ("story-steps", steps[a], steps[b]),
        ):
            found |= {name} if left != right else set()
        both = a in unions and b in unions
        return found | ({"boundary-union"} if both and unions[a] != unions[b] else set()), ELSEWHERE | (set() if both else {"boundary-union"})

    return sorted((row["fixture_a"], row["fixture_b"]) for row in fields["witnesses"]) == [
        (a, b) for a in names for b in names if a < b
    ] and all(
        row["same_skeleton"] == (shape[row["fixture_a"]] == shape[row["fixture_b"]])
        and (set(row["differs_in"]), set(row["not_compared"])) == wanted(row["fixture_a"], row["fixture_b"])
        for row in fields["witnesses"]
    )


def v5(request, fields):
    if "losses" not in fields:
        return True
    shape = {(row["n2"], row["n3"], row["n1"]) for row in request.rows("episodes")}
    status = {row["property"]: row for row in fields["losses"]}
    return len(status) == 15 and all(status[name]["status"] == "preserved" for name in SKELETON) and all(
        (row["status"] == "forgotten") == (row["differs"] and len(shape) == 1) for row in fields["losses"]
    ) and status["w1"]["differs"] == (len({row["width"] for row in request.rows("row1")}) == 2)


CHECKS = {"P09.V%d" % (number + 1): check for number, check in enumerate((v1, v2, v3, v4, v5))}
