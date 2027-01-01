"""P07.V1 to P07.V6 on the result tables themselves."""


def _path(request):
    return [row["state"] for row in sorted(request.rows("path"), key=lambda row: row["step_index"])]


def _phases(fields):
    return sorted(fields["phases"], key=lambda row: row["step"])


def _one(request, name):
    return (request.rows(name) or [None])[0]


def v1(request, fields):
    edges = {(row["from_state"], row["to_state"]) for row in fields["edges"]}
    path = _path(request)
    return all((path[k], path[k + 1]) in edges for k in range(len(path) - 1)) and all(
        fields[name] == request.rows(name) for name in ("states", "edges", "goals")
    )


def v2(request, fields):
    path, goals = _path(request), {row["state"] for row in fields["goals"]}
    arrivals = [k for k, state in enumerate(path) if state in goals]
    row = fields["journey"][0]
    status = "not-arrived" if not arrivals else "main-journey" if arrivals == [len(path) - 1] else "not-first-arrival"
    prefix = [(k, state) for k, state in enumerate(path) if k <= arrivals[0]] if status == "not-first-arrival" else []
    return (
        (row["status"], row.get("first_arrival_index"), row["last_index"]) == (status, min(arrivals, default=None), len(path) - 1)
        and [(r["step_index"], r["state"]) for r in fields.get("prefix", ())] == prefix
    )


def v3(request, fields):
    """Phases against the supplied lookup, in order, without a gap or an overlap."""

    rows, journey = _phases(fields), fields["journey"][0]
    steps = journey.get("first_arrival_index")
    steps = journey["last_index"] if steps is None else steps
    spans = {(row["row_id"], row["group_index"]): row for row in request.rows("group_spans")}
    lookup = {row["step"]: spans[row["row_id"], row["group_index"]] for row in request.rows("step_groups")}
    word = "".join(row["phase"] for row in rows)
    return (
        [row["step"] for row in rows] == list(range(1, steps + 1)) and word == "A" * word.count("A") + "B" * word.count("B")
        and all(a["end_abs"] == b["start_abs"] for a, b in zip(rows, rows[1:]))
        and all(row[name] == lookup[row["step"]][name] for row in rows for name in ("phase", "start_abs", "end_abs"))
        and (journey["status"] != "main-journey" or set(word) == {"A", "B"})
    )


def v4(request, fields):
    if "episode" not in fields:
        return "terminal_steps" not in fields
    terminal, curve = _one(request, "terminal"), _one(request, "curve")
    steps = [(row["level"], row["knot_term"], row["knot_abs"]) for row in fields["terminal_steps"]]
    parts = curve["composition"]
    return (
        terminal["status"] == "valid" and terminal["start_abs"] == terminal["finish_abs"] == _phases(fields)[-1]["end_abs"]
        and steps == [(j, sum(parts[:j]), terminal["start_abs"] + sum(parts[:j])) for j in range(len(parts) + 1)]
        and steps[-1][2] == terminal["end_abs"]
    )


def v5(request, fields):
    if "episode" not in fields:
        return "chains" not in fields
    row, chain, rows = fields["episode"][0], fields["chains"][0], _phases(fields)
    middle = next(item["start_abs"] for item in rows if item["phase"] == "B")
    terminal = _one(request, "terminal")
    start = rows[0]["start_abs"]
    return (
        row["skeleton_chain_id"] == chain["chain_id"] and row["n1"] == terminal["n1"]
        and [0, *chain["cuts"], chain["n"]] == [0, middle - start, rows[-1]["end_abs"] - start, terminal["end_abs"] - start]
        and (row["n2"], row["n3"], row["n1"]) == (chain["cuts"][0], chain["cuts"][1] - chain["cuts"][0], chain["n"] - chain["cuts"][1])
    )


def v6(request, fields):
    row, terminal = fields["journey"][0], _one(request, "terminal")
    expected = {"not-arrived": "not-arrived", "not-first-arrival": "journey-not-main"}.get(row["status"])
    if expected is None:
        expected = "no-terminal-supplied" if terminal is None else "produced" if terminal["status"] == "valid" else "terminal-not-valid"
    return row["episode_status"] == expected and ("episode" in fields) == (expected == "produced")


CHECKS = {"P07.V%d" % (number + 1): check for number, check in enumerate((v1, v2, v3, v4, v5, v6))}
