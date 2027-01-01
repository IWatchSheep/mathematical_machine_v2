"""The expected values of README §F.5, §G.7, and §G.8, and their comparison.

Every value below is written from the README or derived by hand in the design
documents. Nothing here computes an expected value from a program's result.
``compare(results)`` takes {(fixture, stage): payload} and returns the
differences as text lines, and the number of comparisons made.
"""

DONE = "completed"
NINE = (
    "P02.fit-rows", "P02.skeleton", "P03.merge", "P04.row1", "P05.trajectory", "P06.arithmetic",
    "P07.journey", "P08.outcome", "P09.project",
)
KEPT = {"n", "block-order", "block-lengths", "equality", "cuts"}
LOST = {"w1", "durations", "sound-attributes", "heights", "offsets", "fit-mode", "states", "graph", "goal", "valence"}


def pick(payload, field, *columns, **where):
    """The chosen columns of the rows that match; single values when one column is asked."""

    found = [row for row in payload.get(field, ()) if all(row.get(k.rstrip("_")) == v for k, v in where.items())]
    made = [tuple(row.get(c) for c in columns) for row in found]
    return [row[0] for row in made] if len(columns) == 1 else made


def master(p):
    """Every value of §G.7.2 for M. ``p``: stage -> payload. Yields (ID, found, expected)."""

    fit, sk, me, r1 = p["P02.fit-rows"], p["P02.skeleton"], p["P03.merge"], p["P04.row1"]
    yield "M-A1 row2.G", pick(fit, "boundaries", "t", set_id="row2.G"), ["0", "2", "4"]
    yield "M-A1 row2.S", pick(fit, "boundaries", "t", set_id="row2.S"), ["0", "3/2", "2", "7/2", "4"]
    yield "M-A1 row3.G", pick(fit, "boundaries", "t", set_id="row3.G"), ["4", "11/2", "7", "17/2", "10"]
    yield "M-A1 row3.S", pick(fit, "boundaries", "t", set_id="row3.S"), ["4", "5", "11/2", "13/2", "7", "8", "17/2", "19/2", "10"]
    yield "M-A2 M-A3", sorted(pick(fit, "lattices", "lattice_id", "width", "offset")), [("row2.G", "2", "0"), ("row2.S", "1/2", "0"), ("row3.G", "3/2", "1"), ("row3.S", "1/2", "0")]
    yield "native row2.G", pick(fit, "memberships", "native_index", set_id="row2.G"), [0, 1, 2]
    yield "native row3.G", pick(fit, "memberships", "native_index", set_id="row3.G"), [2, 3, 4, 5, 6]
    # README §G.7.2 A prints no native S indices. Width 1/2, offset 0: twice each time.
    yield "native row2.S", pick(fit, "memberships", "native_index", set_id="row2.S"), [0, 3, 4, 7, 8]
    yield "native row3.S", pick(fit, "memberships", "native_index", set_id="row3.S"), [8, 10, 11, 13, 14, 16, 17, 19, 20]
    for name, multiples in (("row2.G", [1, 1]), ("row2.S", [3, 1, 3, 1]), ("row3.G", [1] * 4), ("row3.S", [2, 1] * 4)):
        yield "multiples " + name, pick(fit, "gaps", "multiple", set_id=name), multiples
    yield "M-A4", pick(sk, "chains", "n", "cuts"), [(2, [1]), (4, [1, 2, 3])]
    yield "M-B1", pick(me, "m1", "width", "offset"), [("1/2", "0")]
    yield "M-B2", sorted(pick(me, "row_units", "lattice", "units")), [("a", 4), ("b", 3)]
    yield "M-B3 lcm", pick(me, "period", "lcm"), ["6"]
    yield "M-B3", pick(me, "m2", "status", "base", "period", "cycle_units"), [("exists", "4", "6", 12)]
    yield "M-B4", sorted(pick(me, "identities", "identity", "applicable", "holds")), [(n, True, True) for n in ("coprime-units", "cycle-units", "m1-product", "width-product")]
    yield "M-B5", pick(me, "union", "start", "uniform") + pick(me, "chains", "n", "cuts"), [("4", False), (12, [3, 4, 6, 8, 9])]
    yield "M-C1", pick(r1, "row1", "start_abs", "column_count"), [(0, 26)]
    yield "M-C1 columns", pick(r1, "columns", "abs_index"), list(range(26))
    yield "M-C2 row2", pick(r1, "alignments", "abs_index", "required", kind="group", row_id="row2"), [(k, True) for k in (0, 4, 8)]
    yield "M-C2 row3", pick(r1, "alignments", "abs_index", "required", kind="group", row_id="row3"), [(k, True) for k in (8, 11, 14, 17, 20)]
    yield "M-C2s row2", pick(r1, "alignments", "abs_index", "required", kind="sound", row_id="row2"), [(k, False) for k in (0, 3, 4, 7, 8)]
    yield "M-C2s row3", pick(r1, "alignments", "abs_index", "required", kind="sound", row_id="row3"), [(k, False) for k in (8, 10, 11, 13, 14, 16, 17, 19, 20)]
    yield "M-C3 M-C4", pick(r1, "terminal", "status", "finish", "finish_abs", "terminal_start", "terminal_end", "start_abs", "end_abs", "start_piece", "end_piece", "n1"), [("valid", "10", 20, "10", "13", 20, 26, 20, 26, 6)]
    tr, ar, jo, ou, ca = (p[name] for name in ("P05.trajectory", "P06.arithmetic", "P07.journey", "P08.outcome", "P08.catalogue"))
    yield "M-D1 knots", pick(tr, "knots", "j", "column", "height"), [(0, 0, "0"), (1, 2, "1/3"), (2, 4, "2/3"), (3, 6, "1")]
    yield "M-D1 polygon", pick(tr, "samples", "height", representation="polygon"), ["0", "1/6", "1/3", "1/2", "2/3", "5/6", "1"]
    yield "M-D1 staircase", pick(tr, "samples", "height", representation="staircase"), ["0", "0", "1/3", "1/3", "2/3", "2/3", "1"]
    yield "M-D1 turns", pick(tr, "second_differences", "value", representation="staircase"), ["1/3", "-1/3", "1/3", "-1/3", "1/3"]
    yield "M-D1 classes", sorted(pick(tr, "shapes", "representation", "class")), [("polygon", "affine"), ("staircase", "mixed")]
    yield "M-D7", dict(pick(p["P05.census"], "census", "class", "count")), {"affine": 4, "convex": 7, "concave": 7, "mixed": 14}
    names = {value: pick(ar, "integers", "integer_id", value=value) for value in (6, 12, 4, 3)}
    yield "E roles", sorted(pick(ar, "integers", "value", "role")), [(3, "row-units"), (4, "row-units"), (6, "terminal-count"), (12, "cycle-count")]
    if all(len(found) == 1 for found in names.values()):
        six, twelve, four, three = (names[value][0] for value in (6, 12, 4, 3))
        yield "M-E1", pick(ar, "divisors", "d", integer_id=six) + pick(ar, "classes", "class", "tau", "omega", "B", "squarefree", integer_id=six), [1, 2, 3, 6, ("composite", 4, 2, 4, True)]
        yield "M-E2", sorted(pick(ar, "affine_structures", "J", "c", integer_id=six)), [(1, 6), (2, 3), (3, 2), (6, 1)]
        yield "M-E3", pick(ar, "divisors", "d", integer_id=twelve) + pick(ar, "classes", "class", "tau", "omega", "B", "squarefree", integer_id=twelve), [1, 2, 3, 4, 6, 12, ("composite", 6, 2, 4, False)]
        yield "M-E3 pairs", sorted(pick(ar, "coprime_pairs", "a", "b", integer_id=twelve)), [(1, 12), (3, 4), (4, 3), (12, 1)]
        yield "M-E3 squares", sorted(pick(ar, "square_factors", "d", "u", "v", integer_id=twelve)), [(1, 1, 12), (1, 3, 4), (1, 4, 3), (1, 12, 1), (2, 1, 3), (2, 3, 1)]
        yield "E 4 and 3", pick(ar, "classes", "class", "tau", "omega", "B", "squarefree", integer_id=four) + pick(ar, "classes", "class", "tau", "omega", "B", "squarefree", integer_id=three), [("composite", 3, 1, 2, False), ("prime", 2, 1, 2, True)]
        # The tables the README does not print, by hand from the definitions.
        yield "E divisors of 4 and 3", pick(ar, "divisors", "d", integer_id=four) + pick(ar, "divisors", "d", integer_id=three), [1, 2, 4, 1, 3]
        for name, affine, coprime, squares in (
            (six, None, [(1, 6), (2, 3), (3, 2), (6, 1)], [(1, 1, 6), (1, 2, 3), (1, 3, 2), (1, 6, 1)]),
            (twelve, [(1, 12), (2, 6), (3, 4), (4, 3), (6, 2), (12, 1)], None, None),
            (four, [(1, 4), (2, 2), (4, 1)], [(1, 4), (4, 1)], [(1, 1, 4), (1, 4, 1), (2, 1, 1)]),
            (three, [(1, 3), (3, 1)], [(1, 3), (3, 1)], [(1, 1, 3), (1, 3, 1)]),
        ):
            for field, columns, right in (("affine_structures", ("J", "c"), affine), ("coprime_pairs", ("a", "b"), coprime), ("square_factors", ("d", "u", "v"), squares)):
                if right is not None:
                    yield "E %s %s" % (field, name), sorted(pick(ar, field, *columns, integer_id=name)), right
        yield "M-E4", pick(ar, "pair_checks", "coprime", "product", "product_integer_id", "is_coprime_pair_of_product"), [(True, 12, twelve, True)]
    yield "M-F1", pick(jo, "journey", "status", "first_arrival_index", "last_index", "episode_status"), [("main-journey", 6, 6, "produced")]
    yield "M-F2", pick(jo, "phases", "phase", "start_abs", "end_abs"), [("A", 0, 4), ("A", 4, 8), ("B", 8, 11), ("B", 11, 14), ("B", 14, 17), ("B", 17, 20)]
    yield "M-F3", pick(jo, "terminal_steps", "level", "knot_term", "knot_abs"), [(0, 0, 20), (1, 2, 22), (2, 4, 24), (3, 6, 26)]
    yield "M-F4", pick(jo, "episode", "n2", "n3", "n1") + pick(jo, "chains", "n", "cuts"), [(8, 12, 6), (26, [8, 20])]
    yield "M-G1", pick(ou, "outcome", "evaluation", "outcome", "shape", "training_match"), [("evaluated", "success", "affine", True)]
    yield "M-G5", pick(ca, "shared", "attribute") + sorted(pick(ca, "implications", "implication_id", "valid", "vacuous", "counterexample")), ["completed", ("affine-success", False, False, "E3"), ("incomplete-success", True, True, None), ("success-affine", False, False, "E2")]
    pr = p["P09.project"]
    chains = {c: (n, cuts) for c, n, cuts in pick(pr, "chains", "chain_id", "n", "cuts")}
    yield "M-H1 M-H2", {r: (*chains[c], unit, same) for r, c, unit, same in pick(pr, "projections", "reading", "chain_id", "unit", "equals_row1")}, {
        "row1-columns": (26, [8, 20], "cols1", True), "arithmetic": (26, [8, 20], "unit(n)", True),
        "story-steps": (6, [2], "step", False), "boundary-union": (12, [3, 4, 6, 8, 9], "cols1", False)}
    yield "H correspond", {n: (a, b, h) for n, a, b, h in pick(p["P09.correspond"], "correspondences", "name", "left_count", "right_count", "holds")}, {
        "cuts-compositions": (32, 32, True), "equal-divisors": (4, 4, True), "affine-divisors": (4, 4, True), "coprime-subsets": (4, 4, True), "factor-square": (4, 4, True)}
    yield "P01 n = 6", pick(p["P01.count"], "counts", "n", "partitions", "equal_partitions"), [(6, 32, 4)]


def moved(p, by, base, offsets, union_start):
    """S-1 and S-2: §G.7.3. Local columns as in M, absolute columns moved by ``by``."""

    r1, jo = p["P04.row1"], p["P07.journey"]
    yield "S start", pick(r1, "row1", "start_abs", "column_count"), [(by, 26)]
    yield "S groups", pick(r1, "alignments", "abs_index", "piece_index", kind="group", row_id="row2"), [(k + by, k) for k in (0, 4, 8)]
    yield "S finish and terminal", pick(r1, "terminal", "finish_abs", "start_abs", "end_abs", "start_piece", "end_piece", "n1"), [(20 + by, 20 + by, 26 + by, 20, 26, 6)]
    yield "S M1, M2", pick(p["P03.merge"], "m1", "width", "offset") + pick(p["P03.merge"], "m2", "base", "cycle_units"), [("1/2", "0"), (base, 12)]
    yield "S row offsets", [pick(p["P02.fit-rows"], "lattices", "offset", lattice_id=name)[0] for name in ("row2.G", "row3.G")], offsets
    yield "S union", pick(p["P03.merge"], "union", "start"), [union_start]
    yield "S terminal steps", pick(jo, "terminal_steps", "knot_term", "knot_abs"), [(k, 20 + by + k) for k in (0, 2, 4, 6)]
    yield "S skeleton", pick(jo, "chains", "n", "cuts"), [(26, [8, 20])]


def evaluated(p, outcome, shape, match):
    yield "M-G2", pick(p["P08.outcome"], "outcome", "evaluation", "outcome", "shape", "training_match"), [("evaluated", outcome, shape, match)]
    yield "same skeleton", pick(p["P07.journey"], "chains", "n", "cuts"), [(26, [8, 20])]


def no_count(p, status):
    yield "terminal " + status, pick(p["P04.row1"], "terminal", "status", "n1"), [(status, None)]
    yield "journey without episode", pick(p["P07.journey"], "journey", "status", "episode_status") + p["P07.journey"].get("episode", []), [("main-journey", "terminal-not-valid")]
    yield "integers without n1", sorted(pick(p["P06.arithmetic"], "integers", "value")), [3, 4, 12]
    yield "outcome without shape", pick(p["P08.outcome"], "outcome", "evaluation", "outcome", "shape"), [("evaluated", "success", None)]


def other_fixture(name, p):
    """The values that are special to one variant."""

    if name in ("S1", "S1c"):
        yield from moved(p, 8, "2", ["0", "1/2"], "8" if name == "S1c" else "2")
    elif name == "S2":
        yield from moved(p, -6, "1", ["1", "1"], "1")
    elif name in ("E2", "E3", "E4"):
        yield from evaluated(p, *{"E2": ("success", "convex", None), "E3": ("disappointment", "affine", True), "E4": ("disappointment", "convex", None)}[name])
    elif name == "E5":
        yield "M-G3 N-11", pick(p["P07.journey"], "journey", "status", "episode_status") + pick(p["P08.outcome"], "outcome", "evaluation", "outcome", "shape"), [("not-arrived", "not-arrived"), ("evaluated", "incomplete", None)]
    elif name in ("N4", "N5a", "N5b"):
        yield from no_count(p, {"N4": "off-grid", "N5a": "invalid-span", "N5b": "not-at-finish"}[name])
    elif name == "N6":
        yield "N-6", pick(p["P07.journey"], "journey", "status", "first_arrival_index", "last_index", "episode_status") + pick(p["P07.journey"], "prefix", "state"), [("not-first-arrival", 6, 8, "journey-not-main"), "A", "A1", "M", "B1", "B2", "B3", "B"]
        yield "N-6 outcome", pick(p["P08.outcome"], "outcome", "evaluation", "outcome"), [("not-evaluated", None)]
    elif name == "Mprime":
        yield "M-C5", pick(p["P04.row1"], "alignments", "t", "kind", "required", status="non-aligned") + pick(p["P04.row1"], "row1", "column_count"), [("5/4", "sound", False), 26]
        yield "M-C5 width of row2.S", pick(p["P02.fit-rows"], "lattices", "width", lattice_id="row2.S"), ["1/4"]
    elif name == "Gap":
        yield "gap in a group", pick(p["P04.row1"], "alignments", "abs_index", kind="group", row_id="row2") + pick(p["P04.row1"], "terminal", "n1"), [0, 4, 8, 6]
    elif name == "Twin":
        yield "twin w1 = 1", pick(p["P03.merge"], "m1", "width") + pick(p["P07.journey"], "chains", "n", "cuts"), ["1", (26, [8, 20])]
    elif name == "Other":
        yield "S-fit, other offset", pick(p["P04.row1"], "row1", "column_count") + pick(p["P03.merge"], "m1", "width", "offset"), [26, ("1", "1/2")]
        yield "same skeleton", pick(p["P07.journey"], "chains", "n", "cuts"), [(26, [8, 20])]
    elif name == "M-Twin":
        yield from pair(p, {"w1", "durations"}, ["boundary-union"])
    elif name == "M-Other":
        yield from pair(p, LOST, None)


def pair(p, forgotten, differs):
    rows = {row["property"]: (row["differs"], row["status"]) for row in p["P09.losses"]["losses"]}
    yield "M-H4", rows, {name: (name in forgotten, "forgotten" if name in forgotten else "preserved") for name in KEPT | LOST}
    witness = p["P09.project"]["witnesses"][0]
    yield "M-H3", (witness["same_skeleton"], bool(witness["differs_in"]) if differs is None else witness["differs_in"]), (True, True if differs is None else differs)


#: fixture -> (machine status when run alone, {stage: schedule} that differs from completed)
STAGES = {
    "M": ("complete", {}), "Twin": ("complete", {}), "Other": ("complete", {}), "E2": ("complete", {}), "E3": ("complete", {}),
    "E4": ("complete", {}), "S1": ("complete", {}), "S2": ("complete", {}), "S1c": ("complete", {}), "Mprime": ("complete", {}), "Gap": ("complete", {}),
    "E5": ("complete-with-nonexistence", {"P09.project": "blocked"}), "N6": ("complete-with-nonexistence", {"P09.project": "blocked"}),
    "N4": ("complete-with-nonexistence", {"P05.trajectory": "blocked", "P09.project": "blocked"}),
    "N5a": ("complete-with-nonexistence", {"P05.trajectory": "blocked", "P09.project": "blocked"}),
    "N5b": ("complete-with-nonexistence", {"P05.trajectory": "blocked", "P09.project": "blocked"}),
    "N7": ("incomplete", {"P07.journey": "failed", "P08.outcome": "not-run", "P09.project": "not-run"}),
    "N10": ("incomplete", {"P08.outcome": "failed"}),
}
EXTRA = {"M": ("P01.count", "P05.census", "P08.catalogue", "P09.correspond")}


def schedules(name):
    """Every planned stage of a fixture or a pair, with its expected schedule."""

    if "-" in name:
        return {"P09.project": DONE, "P09.losses": DONE}
    return dict(dict.fromkeys(NINE + EXTRA.get(name, ()), DONE), **STAGES[name][1])


def machine_status(names):
    """The status of a run of several fixtures is the worst of them."""

    found = {STAGES[name][0] for name in names if "-" not in name}
    return next(status for status in ("incomplete", "complete-with-nonexistence", "complete") if status in found)


def compare(results, names):
    """(number of comparisons, differences) for the stored results of these fixtures."""

    made, wrong = 0, []
    for name in names:
        p = {stage: payload for (fixture, stage), payload in results.items() if fixture == name}
        for which, found, expected in master(p) if name == "M" else other_fixture(name, p):
            made += 1
            if found != expected:
                wrong.append("%s %s: found %r, expected %r" % (name, which, found, expected))
    return made, wrong
