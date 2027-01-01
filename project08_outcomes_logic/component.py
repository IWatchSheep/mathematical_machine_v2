"""PROJECT-08 commands: request tables -> core -> result tables. §G.5.8."""

from machine_component import Component, InputError, Link, Result, located, one_document
from machine_component.cli import load
from project08_outcomes_logic import INTERFACE_VERSION
from project08_outcomes_logic.core import check_complements, check_journey, implication, outcome, polygon_class, shared
from project08_outcomes_logic.verify import CHECKS

ARTIFACT_VERSION = "1.0.0"
RULES_SHA256 = "f792a4b46983676b3b6b6a80da727de733e3860437c865f6472cdbe45d47d512"
ARCHITECTURE_SHA256 = "d4cba8cc3f0b5057afb581da1bd99883bb79e98f157fe9787d1e1387ea2b0f53"


PRODUCERS = {
    "Journey": ("Journey", "journey"), "Episode": ("Episode", "episode"),
    "Curve": ("Curve", "terminal_curve"), "Shape": ("Shape", "terminal_shape"),
}
# PROJECT-07 gives every episode this identifier. Without an episode row it is the
# one key a valuation may have: the episode that this journey would have.
NO_EPISODE_KEY = "episode"


def _terminal(request):
    """The terminal curve and shape of the episode, or (None, None). S0."""

    with located("/payload/journey"):
        check_journey(**{name: request.rows("journey")[0].get(name) for name in ("status", "first_arrival_index", "last_index", "episode_status")})
    journey, episode = request.rows("journey")[0], (request.rows("episode") or [None])[0]
    curve, shape = ((request.rows(name) or [None])[0] for name in ("curve", "shape"))
    if (episode is not None) != (journey["episode_status"] == "produced"):
        raise InputError("an episode is present exactly when the journey produced one", "/payload/episode")
    named = request.rows("valuation")[0]["episode_ref"]
    if named != (NO_EPISODE_KEY if episode is None else episode["episode_id"]):
        raise InputError("the valuation is about another episode", "/payload/valuation/" + named)
    if (curve is None) != (shape is None) or episode is not None and curve is None:
        raise InputError("an episode needs its terminal curve and shape, and one of them is never alone", "/payload/curve")
    own = [("Journey", (journey["journey_id"],))] + ([("Episode", (episode["episode_id"],))] if episode else [])
    one_document(request, own, PRODUCERS)
    if curve is None:
        return None, None
    if shape["curve_id"] != curve["curve_id"] or shape["representation"] != "polygon":
        raise InputError("the shape is not the polygon class of this curve", "/payload/shape")
    if sum(curve["composition"]) != curve["n1"] or episode is not None and curve["n1"] != episode["n1"]:
        raise InputError("the curve is not a composition of the episode's n1", "/payload/curve/" + curve["curve_id"])
    if shape["class"] != polygon_class(curve["composition"]):
        raise InputError("the shape contradicts the composition", "/payload/shape")
    one_document(request, [("Curve", (curve["curve_id"],)), ("Shape", (shape["curve_id"], "polygon"))], PRODUCERS)
    _same_curve(request)
    # §G.5.8: a curve may be supplied without an episode, for example when the
    # journey is not main. It is checked, and no outcome is read from it.
    return (curve, shape) if episode is not None else (None, None)


def _same_curve(request):
    """P08.V5 as far as this request shows it: curve and shape name one curve of their document.

    That the episode was built on the same document is in the result of
    PROJECT-07, so the coordinator checks it (lineage of I-11 and I-10).
    """

    names = {
        part["text"] for ref in request.rows("sources") if ref["role"] in ("terminal_curve", "terminal_shape")
        for part in ref["source_key"] if part["column"] == "curve_id"
    }
    if len(names) > 1:
        raise InputError("the curve and the shape come from two curves", "/payload/sources")


def outcomes(request):
    journey, valuation = request.rows("journey")[0], request.rows("valuation")[0]
    curve, shape = _terminal(request)
    with located("/payload/valuation/" + valuation["episode_ref"]):
        made = outcome(journey["status"], curve and curve["composition"], valuation.get("valence"), valuation.get("reference_c"))
    row = {
        "evaluation": made.evaluation, "outcome": made.outcome, "shape": shape and shape["class"],
        "training_match": made.training_match, "reason": made.reason,
    }
    key = (made.evaluation,)
    links = [
        Link("Outcome", key, "Journey", (journey["journey_id"],), "journey"),
        Link("Outcome", key, "Valuation", (valuation["episode_ref"],), "valuation"),
    ]
    if curve is not None:
        links += [
            Link("Outcome", key, "Episode", (request.rows("episode")[0]["episode_id"],), "episode"),
            Link("Outcome", key, "Curve", (curve["curve_id"],), "terminal_curve"),
            Link("Outcome", key, "Shape", (shape["curve_id"], shape["representation"]), "terminal_shape"),
        ]
    return Result({"outcome": [row]}, links)


def catalogue(request):
    items = {}
    for row in request.rows("items"):
        items.setdefault(row["item_id"], set()).add(row["attribute"])
    with located("/payload/items"):
        check_complements(items, [(row["attribute"], row["complement"]) for row in request.rows("complements")])
    fields, links = {"shared": [{"attribute": name} for name in shared(items)], "implications": []}, []
    for row in request.rows("implications"):
        made = implication(items, row["premise"], row["conclusion"])
        fields["implications"].append({
            "implication_id": row["implication_id"], "valid": made.valid, "vacuous": made.vacuous, "counterexample": made.counterexample,
        })
        links.append(Link("Implication", (row["implication_id"],), "ImplicationRequest", (row["implication_id"],), "implication"))
    links += [Link("Shared", (a["attribute"],), "CatalogueItem", (name, a["attribute"]), "item") for a in fields["shared"] for name in sorted(items)]
    return Result(fields, links)


RULES, ARCHITECTURE = load(__file__, "p08")
COMPONENT = Component(
    "P08", INTERFACE_VERSION, ARTIFACT_VERSION, RULES, ARCHITECTURE, RULES_SHA256,
    ARCHITECTURE_SHA256, {"outcome": outcomes, "catalogue": catalogue}, CHECKS,
)
