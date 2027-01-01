"""PROJECT-05 commands: request tables -> core -> result tables. §G.5.5."""

from machine_component import Component, InputError, Link, Result, located
from machine_component.cli import load
from project05_trajectories import INTERFACE_VERSION
from project05_trajectories.core import CLASSES, REPRESENTATIONS, census, refine, trajectory
from project05_trajectories.verify import CHECKS

ARTIFACT_VERSION = "1.0.0"
RULES_SHA256 = "18afc9c21e746b265e68c2be4958cbdcd38b3f22e5812f89eac2fb4d705ee97a"
ARCHITECTURE_SHA256 = "3462832a49d775e1aa4137edf6137ce976e3cc633a37af96a1eb6c0ced0fb8de"


def _tables(curves, turns=True):
    """Curves and everything derived from them."""

    fields = {"curves": [], "knots": [], "samples": [], "second_differences": [], "shapes": []}
    for row in curves:
        name = row["curve_id"]
        here = "/payload/curves/" + name
        if sum(row["composition"]) != row["n1"]:
            raise InputError("the parts do not sum to n1", here)
        with located(here):
            made = trajectory(row["composition"])
        fields["curves"].append(row)
        fields["knots"] += [{"curve_id": name, "j": j, "column": c, "height": h} for j, c, h in made.knots]
        for kind in REPRESENTATIONS:
            key = {"curve_id": name, "representation": kind}
            fields["samples"] += [dict(key, k=k, height=h) for k, h in enumerate(made.samples[kind])]
            fields["second_differences"] += [dict(key, k=k, value=v) for k, v in enumerate(made.turns[kind], 1)]
            fields["shapes"].append(dict(key, **{"class": made.shapes[kind]}))
    if not turns:
        del fields["second_differences"]
    return fields


def _links(table, key, name, role=None):
    return Link(table, key, "Curve", (name,), role, "curve")


def trajectories(request):
    fields = _tables(request.rows("curves"))
    links = [_links("Curve", (row["curve_id"],), row["curve_id"]) for row in fields["curves"]]
    links += [_links("Shape", (row["curve_id"], row["representation"]), row["curve_id"], "curve") for row in fields["shapes"]]
    return Result(fields, links)


def refinement(request):
    row, factor = request.rows("curve")[0], request.scalar("factor")
    name = row["curve_id"]
    with located("/payload/curve/" + name):
        parts = refine(row["composition"], factor)
    other = "%s.x%d" % (name, factor)
    if len(other) > 64:
        raise InputError("the identifier is too long for its derived identifiers", "/payload/curve/" + name)
    fields = _tables([row, {"curve_id": other, "n1": row["n1"] * factor, "composition": parts}], turns=False)
    shape = {(item["curve_id"], item["representation"]): item["class"] for item in fields["shapes"]}
    fields["refined"] = [dict(
        {"curve_id": name, "factor": factor, "refined_curve_id": other},
        **{kind + "_class_same": shape[name, kind] == shape[other, kind] for kind in REPRESENTATIONS},
    )]
    return Result(fields, [_links("Curve", (name,), name), _links("Curve", (other,), name, "refined_from")])


def census_rows(request):
    n = request.scalar("n")
    with located("/payload/n"):
        counts = census(n)
    return Result({"census": [{"n": n, "class": name, "count": counts[name]} for name in CLASSES]})


RULES, ARCHITECTURE = load(__file__, "p05")
COMPONENT = Component(
    "P05", INTERFACE_VERSION, ARTIFACT_VERSION, RULES, ARCHITECTURE, RULES_SHA256,
    ARCHITECTURE_SHA256,
    {"trajectory": trajectories, "refine": refinement, "census": census_rows}, CHECKS,
)
