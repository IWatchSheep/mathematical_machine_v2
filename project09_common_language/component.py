"""PROJECT-09 commands: request tables -> core -> result tables. §G.5.9."""

from itertools import combinations
from math import gcd

from machine_component import Component, InputError, Link, Result, located, one_document
from machine_component.cli import load
from project01_ordered_units import block_lengths, chain_from_cuts
from project09_common_language import INTERFACE_VERSION
from project09_common_language.core import (
    ENUMERATION_LIMIT, FullObject, Reading, differences, enumerated_compositions, losses, not_compared, polygon_class, project,
)
from project09_common_language.verify import CHECKS

ARTIFACT_VERSION = "1.0.0"
RULES_SHA256 = "67911ededcb7c4d3a7a33400d7756ab40252c329a48dd01fbc4ed5bdccc08d95"
ARCHITECTURE_SHA256 = "d5684922385dd4869d920ee783a01c4cbaafb7ad3ed7abb0f99924f314b88316"


# table -> (producer's table, role) of the edge that fills it. §G.6 I-12 to I-21.
PRODUCERS = {
    "FixtureEpisode": ("Episode", "episode"), "FixtureChain": ("Chain", "episode"), "FixturePhase": ("Phase", "phases"),
    "FixtureUnion": ("Union", "union"), "FixtureJourney": ("Journey", "journey"), "FixtureState": ("State", "graph"),
    "FixtureEdge": ("Edge", "graph"), "FixtureGoal": ("Goal", "graph"), "FixtureSound": ("Sound", "sound"),
    "FixtureOutcome": ("Outcome", "outcome"), "FixtureRow1": ("Row1", "row1"),
}
UNION_PRODUCERS = dict(PRODUCERS, FixtureChain=("Chain", "union"))
# Said with every correspondence, whatever the request's references claim. Who
# wrote a row is known only to a caller that read the published document itself.
SCOPE = "; compares the supplied rows, does not authenticate their sources"
COUNTED = {
    "counts": ("Count", ("n",), "counts"), "census": ("CensusRow", ("n", "class"), "census"),
    "integers": ("Integer", ("integer_id",), "arithmetic"), "classes": ("Class", ("integer_id",), "arithmetic"),
    "coprime_pairs": ("CoprimePair", ("integer_id", "a"), "arithmetic"), "factor_pairs": ("FactorPair", ("integer_id", "a"), "arithmetic"),
    "square_factors": ("SquareFactor", ("integer_id", "d", "u"), "arithmetic"),
}


def _by_fixture(request, name):
    found = {row["fixture_id"]: [] for row in request.rows("readings")}
    for row in request.rows(name):
        found[row["fixture_id"]].append(row)
    return found


def _only(rows, fixture, name):
    if len(rows) != 1:
        raise InputError("fixture %s needs exactly one row here" % fixture, "/payload/" + name)
    return rows[0]


def _phases(rows, episode, name):
    """S0: the steps are 1, 2, ..., A before B, contiguous, and as long as the episode says. 05a P7."""

    here = "/payload/phases/" + name
    rows = sorted(rows, key=lambda row: row["step"])
    if [row["step"] for row in rows] != list(range(1, len(rows) + 1)):
        raise InputError("the steps are not 1, 2, 3, ...", here)
    letters = tuple(row["phase"] for row in rows)
    if set(letters) != {"A", "B"}:
        raise InputError("a completed episode has steps in both phases", here)
    if letters != tuple(sorted(letters)) or any(a["end_abs"] != b["start_abs"] for a, b in zip(rows, rows[1:])) or any(
            row["start_abs"] >= row["end_abs"] for row in rows):
        raise InputError("the steps are not positive, contiguous, and A before B", here)
    lengths = [sum(row["end_abs"] - row["start_abs"] for row in rows if row["phase"] == phase) for phase in "AB"]
    if lengths != [episode["n2"], episode["n3"]]:
        raise InputError("the steps are not as long as the episode's n2 and n3", here)
    return letters


def _union(rows, made, name):
    """S0: the optional boundary union of one fixture with its own chain. Informational, 06 §8."""

    if not rows:
        return None
    row = _only(rows, name, "unions")
    chain = made[row["chain_id"]]
    if row["uniform"] != (len(set(block_lengths(chain))) == 1):
        raise InputError("the union's uniform flag contradicts its chain", "/payload/unions/" + name)
    return row["start"], chain


def _lineage(request, name, episode, union, more=()):
    """One PROJECT-07 document per fixture, and one PROJECT-03 document for the union."""

    rows = [("FixtureEpisode", (name, episode["episode_id"])), ("FixtureChain", (name, episode["skeleton_chain_id"]))]
    rows += [("FixturePhase", (name, row["step"])) for row in request.rows("phases") if row["fixture_id"] == name]
    one_document(request, rows + list(more), PRODUCERS)
    if union is not None:
        one_document(request, [("FixtureUnion", (name, union["start"])), ("FixtureChain", (name, union["chain_id"]))], UNION_PRODUCERS)


def _readings(request):
    """One checked Reading per fixture, in identifier order."""

    episodes, chains = _by_fixture(request, "episodes"), _by_fixture(request, "chains")
    phases, unions = _by_fixture(request, "phases"), _by_fixture(request, "unions")
    found = []
    for row in request.rows("readings"):
        name = row["fixture_id"]
        episode = _only(episodes[name], name, "episodes")
        used = [episode["skeleton_chain_id"]] + [item["chain_id"] for item in unions[name]]
        if sorted(used) != sorted(item["chain_id"] for item in chains[name]):
            raise InputError("fixture %s needs the skeleton chain and the union's chain, each once and no other" % name, "/payload/chains/" + name)
        with located("/payload/chains/" + name):
            made = {item["chain_id"]: chain_from_cuts(item["n"], item["cuts"]) for item in chains[name]}
            reading = Reading(
                name, row["composition"], (episode["n2"], episode["n3"], episode["n1"]),
                made[episode["skeleton_chain_id"]], _phases(phases[name], episode, name), _union(unions[name], made, name),
            )
        found.append(reading)
        if sum(row["composition"]) != episode["n1"]:
            raise InputError("the terminal composition does not sum to the episode's n1", "/payload/readings/" + name)
    return found


def _copies(rows):
    return [Link("FixtureReading", (row["fixture_id"],), "FixtureReading", (row["fixture_id"],), default="reading") for row in rows]


def _episode_links(request, table, key, fixture):
    return [
        Link(table, key, "FixtureEpisode", (fixture, row["episode_id"]), "episode")
        for row in request.rows("episodes") if row["fixture_id"] == fixture
    ]


def projections(request):
    found = _readings(request)
    fields = {"readings": request.rows("readings"), "projections": [], "chains": [], "witnesses": []}
    links = _copies(fields["readings"])
    unions = {row["fixture_id"]: row for row in request.rows("unions")}
    episodes = {row["fixture_id"]: row for row in request.rows("episodes")}
    for reading in found:
        name = reading.fixture_id
        _lineage(request, name, episodes[name], unions.get(name))
        for kind, (chain, unit) in project(reading).items():
            chain_id = name + "." + kind
            if len(chain_id) > 64:
                raise InputError("the identifier is too long for its derived identifiers", "/payload/readings/" + name)
            fields["chains"].append({"chain_id": chain_id, "n": chain.N, "cuts": chain.cuts})
            fields["projections"].append({
                "fixture_id": name, "reading": kind, "chain_id": chain_id, "unit": unit,
                "equals_row1": chain == reading.skeleton,
            })
            if kind == "story-steps":
                links += [
                    Link("Projection", (name, kind), "FixturePhase", (name, row["step"]), "phase")
                    for row in request.rows("phases") if row["fixture_id"] == name
                ]
            elif kind == "boundary-union":
                links.append(Link("Projection", (name, kind), "FixtureUnion", (name, unions[name]["start"]), "union"))
            else:
                links += _episode_links(request, "Projection", (name, kind), name)
    for number, (a, b) in enumerate(combinations(found, 2), 1):
        key = "w%d" % number
        fields["witnesses"].append({
            "witness_id": key, "fixture_a": a.fixture_id, "fixture_b": b.fixture_id,
            "same_skeleton": a.skeleton == b.skeleton, "differs_in": differences(a, b),
            "not_compared": not_compared(a, b),
        })
        for side in (a, b):
            links += _episode_links(request, "Witness", (key,), side.fixture_id)
    return Result(fields, links)


def _contradiction(text):
    return InputError("the supplied rows contradict " + text, "/payload")


def _arithmetic(request, n):
    """S0: the upstream rows are about n, complete, and agree with each other. P09.E1.

    Nothing is enumerated here: the supplied rows are compared with the supplied
    counts (03 §4-5, 03a B1, B3). A coherent set of false rows cannot be found
    this way; only the producer's published document settles that, and this
    program never sees it. n is at most the enumeration limit here.
    """

    integers, row = request.rows("integers"), request.rows("classes")[0]
    if len(integers) != 1 or integers[0]["role"] != "terminal-count":
        raise InputError("correspond needs exactly one integer, and its role is terminal-count", "/payload/integers")
    if integers[0]["value"] != n:
        raise InputError("no integer has the value n", "/payload/integers")
    tau = row["tau"]
    if row["omega"] >= n.bit_length():  # omega different primes divide n, so 2^omega <= n. Judged before any power is made.
        raise _contradiction("each other: the class, tau, omega, B, and squarefree of n")
    kind = "unit" if tau == 1 else "prime" if tau == 2 else "composite"
    if (row["class"], row["B"], row["squarefree"]) != (kind, 2 ** row["omega"], row["B"] == tau) or row["B"] > tau or (tau == 1) != (n == 1):
        raise _contradiction("each other: the class, tau, omega, B, and squarefree of n")
    factors, coprime = ({r["a"]: r["b"] for r in request.rows(name)} for name in ("factor_pairs", "coprime_pairs"))
    squares = {(r["d"], r["u"], r["v"]) for r in request.rows("square_factors")}
    if any(a * b != n or factors.get(b) != a for a, b in factors.items()) or 1 not in factors or len(factors) != tau:
        raise _contradiction("tau: the factor pairs of n are not complete")
    if coprime != {a: b for a, b in factors.items() if gcd(a, b) == 1} or len(coprime) != row["B"]:
        raise _contradiction("B: the coprime pairs of n are not complete")
    if any(d * d * u * v != n or gcd(u, v) != 1 or (d, v, u) not in squares for d, u, v in squares) or len(squares) != tau:
        raise _contradiction("tau: the square-factor triples of n are not complete")
    if row["squarefree"] != all(d == 1 for d, _u, _v in squares):
        raise _contradiction("each other: squarefree and the square factors")
    return integers[0]["integer_id"], row


def _one_lineage(request):
    """Refuse references that contradict each other. §G.1.4.

    Each group of rows has one source document, and either every group claims a
    published one or none does. This judges the claims only. Nothing here reads
    the named documents, so a complete set of references proves no publication.
    """

    found = {
        one_document(request, [
            (table, tuple(row[name] for name in keys)) for field, (table, keys, role) in COUNTED.items() if role == group for row in request.rows(field)
        ], {table: (table, group) for table, _keys, _role in COUNTED.values()})
        for group in ("counts", "census", "arithmetic")
    }
    if len(found) != 1:
        raise InputError("some of the rows name a published source and some do not", "/payload/sources")


def correspondences(request):
    n, count = request.scalar("n"), request.rows("counts")[0]
    if n > ENUMERATION_LIMIT:
        raise InputError("an enumeration of 2^(n-1) compositions; n above %d is an unsupported size" % ENUMERATION_LIMIT, "/payload/n")
    if count["n"] != n or any(row["n"] != n for row in request.rows("census")):
        raise InputError("the counts and the census are not for this n", "/payload/n")
    name, arithmetic = _arithmetic(request, n)
    if sum(row["count"] for row in request.rows("census")) != count["partitions"]:
        raise _contradiction("each other: the census total and the partitions")
    sizes = {field: len(request.rows(field)) for field in ("coprime_pairs", "factor_pairs", "square_factors")}
    affine = next(row["count"] for row in request.rows("census") if row["class"] == "affine")
    compositions = enumerated_compositions(n)
    _one_lineage(request)
    table = (
        ("cuts-compositions", count["partitions"], compositions, "P01 partitions = enumerated compositions of n"),
        ("equal-divisors", count["equal_partitions"], arithmetic["tau"], "P01 equal partitions = P06 tau"),
        ("affine-divisors", affine, arithmetic["tau"], "P05 affine census = P06 tau"),
        ("coprime-subsets", sizes["coprime_pairs"], 2 ** arithmetic["omega"], "P06 coprime pairs = 2^omega"),
        ("factor-square", sizes["factor_pairs"], sizes["square_factors"], "P06 factor pairs = square-factor triples"),
    )
    for which, left, right, _method in table:
        if left != right:
            raise _contradiction("the theorem %s: %d and %d" % (which, left, right))
    fields = {"correspondences": [
        {"name": which, "n": n, "left_count": left, "right_count": right, "method": method + SCOPE, "holds": True}
        for which, left, right, method in table
    ]}
    sources = {
        "cuts-compositions": (("Count", (n,), "counts"),),
        "equal-divisors": (("Count", (n,), "counts"), ("Class", (name,), "arithmetic")),
        "affine-divisors": (("CensusRow", (n, "affine"), "census"), ("Class", (name,), "arithmetic")),
        "coprime-subsets": (("Class", (name,), "arithmetic"),),
        "factor-square": (("Integer", (name,), "arithmetic"),),
    }
    return Result(fields, [
        Link("Correspondence", (which, n), *source) for which, refs in sources.items() for source in refs
    ])


def loss_rows(request):
    readings, whole = _readings(request), []
    tables = {name: _by_fixture(request, name) for name in ("sounds", "row1", "journeys", "states", "edges", "goals", "outcomes", "phases")}
    for reading in readings:
        name = reading.fixture_id
        here = {key: value[name] for key, value in tables.items()}
        row1, journey, outcome = (_only(here[key], name, key) for key in ("row1", "journeys", "outcomes"))
        if journey["status"] != "main-journey" or outcome.get("outcome") not in ("success", "disappointment"):
            raise InputError("fixture %s has no completed and evaluated episode" % name, "/payload/outcomes")
        if outcome.get("shape") != polygon_class(reading.composition):
            raise InputError("the shape of fixture %s contradicts its composition" % name, "/payload/outcomes")
        steps = sorted(tables["phases"][name], key=lambda row: row["step"])
        if steps[0]["start_abs"] < row1["start_abs"] or steps[0]["start_abs"] + reading.skeleton.N > row1["start_abs"] + row1["column_count"]:
            raise InputError("the episode of fixture %s is not inside its Row 1" % name, "/payload/row1")
        episode = next(row for row in request.rows("episodes") if row["fixture_id"] == name)
        _lineage(request, name, episode, None, [("FixtureJourney", (name, journey["journey_id"]))] + [
            (table, (name, *(row[column] for column in columns)))
            for field, table, columns in (("states", "FixtureState", ("state",)), ("edges", "FixtureEdge", ("from_state", "to_state")), ("goals", "FixtureGoal", ("state",)))
            for row in here[field]
        ])
        one_document(request, [("FixtureSound", (name, row["row_id"], row["group_index"], row["sound_index"])) for row in here["sounds"]], PRODUCERS)
        sounds = [((row["row_id"], row["group_index"], row["sound_index"]), row) for row in here["sounds"]]
        whole.append(FullObject(
            reading, row1["width"], row1["offset"], row1["fit_mode"],
            tuple((key, row["end"] - row["start"]) for key, row in sounds),
            tuple((key, row["attribute"]) for key, row in sounds if row.get("attribute") is not None),
            frozenset(row["state"] for row in here["states"]),
            frozenset((row["from_state"], row["to_state"]) for row in here["edges"]),
            frozenset(row["state"] for row in here["goals"]), outcome["outcome"],
        ))
    names = [reading.fixture_id for reading in readings]
    pair = ".".join(names)
    if len(pair) > 64:
        raise InputError("the two identifiers are too long for the name of the pair", "/payload/readings")
    fields = {"readings": request.rows("readings"), "losses": [
        {"fixture_pair": pair, "property": name, "differs": differs, "status": "forgotten" if forgotten else "preserved"}
        for name, (differs, forgotten) in losses(*whole).items()
    ]}
    origin = {"w1": "row1", "offsets": "row1", "fit-mode": "row1", "valence": "outcomes"}
    of = {"row1": ("FixtureRow1", "row1_id", "row1"), "outcomes": ("FixtureOutcome", "evaluation", "outcome")}
    links = _copies(fields["readings"])
    for row in fields["losses"]:
        key = (pair, row["property"])
        for name in names:
            if row["property"] in origin:
                table, column, role = of[origin[row["property"]]]
                item = tables[origin[row["property"]]][name][0]
                links.append(Link("Loss", key, table, (name, item[column]), role))
            elif row["property"] in ("states", "graph", "goal"):
                links.append(Link("Loss", key, "FixtureJourney", (name, tables["journeys"][name][0]["journey_id"]), "journey"))
            elif row["property"] == "heights":
                links.append(Link("Loss", key, "FixtureReading", (name,), "reading"))
            elif row["property"] not in ("durations", "sound-attributes"):
                links += _episode_links(request, "Loss", key, name)
            else:
                links += [
                    Link("Loss", key, "FixtureSound", (name, s["row_id"], s["group_index"], s["sound_index"]), "sound")
                    for s in tables["sounds"][name]
                ]
    return Result(fields, links)


RULES, ARCHITECTURE = load(__file__, "p09")
COMPONENT = Component(
    "P09", INTERFACE_VERSION, ARTIFACT_VERSION, RULES, ARCHITECTURE, RULES_SHA256,
    ARCHITECTURE_SHA256,
    {"project": projections, "correspond": correspondences, "losses": loss_rows}, CHECKS,
)
