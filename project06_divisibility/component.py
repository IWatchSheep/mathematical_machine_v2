"""PROJECT-06 command ``arithmetic``: request tables -> core -> result tables. §G.5.6."""

from machine_component import Component, Link, Result, located
from machine_component.cli import load
from project06_divisibility import INTERFACE_VERSION
from project06_divisibility.core import analyse, pair_check
from project06_divisibility.verify import CHECKS

ARTIFACT_VERSION = "1.0.0"
RULES_SHA256 = "40388d904842731630d893c55a703513125af3d73bcda99a5e1232bc049901b5"
ARCHITECTURE_SHA256 = "cbdeb2b519883dccbe1ce6a843cab4dda35cfcbdceb280be4f751bb2a0029115"


def arithmetic(request):
    integers = request.rows("integers")
    fields = {name: [] for name in (
        "divisors", "prime_powers", "classes", "factor_pairs", "coprime_pairs", "square_factors", "affine_structures",
    )}
    fields["integers"], facts = integers, {}
    for row in integers:
        name = {"integer_id": row["integer_id"]}
        with located("/payload/integers/" + row["integer_id"]):
            made = facts[row["integer_id"]] = analyse(row["value"])
        fields["divisors"] += [dict(name, d=d) for d in made.divisors]
        fields["prime_powers"] += [dict(name, p=p, exponent=e) for p, e in made.prime_powers]
        fields["classes"].append(dict(name, **{
            "class": made.kind, "tau": made.tau, "omega": made.omega, "B": made.coprime_count, "squarefree": made.squarefree,
        }))
        fields["factor_pairs"] += [dict(name, a=a, b=b) for a, b in made.factor_pairs]
        fields["coprime_pairs"] += [dict(name, a=a, b=b) for a, b in made.coprime_pairs]
        fields["square_factors"] += [dict(name, d=d, u=u, v=v) for d, u, v in made.square_factors]
        fields["affine_structures"] += [dict(name, J=a, c=b) for a, b in made.factor_pairs]
    links = [Link("Integer", (row["integer_id"],), "Integer", (row["integer_id"],), default="integer") for row in integers]
    links += [Link("Class", (row["integer_id"],), "Integer", (row["integer_id"],), default="integer") for row in integers]
    if request.has("pairs"):
        fields["pair_checks"] = []
    for pair in request.rows("pairs"):
        m, n = facts[pair["m_id"]].value, facts[pair["n_id"]].value
        coprime, product = pair_check(m, n)
        row = {"pair_id": pair["pair_id"], "m_id": pair["m_id"], "n_id": pair["n_id"], "coprime": coprime, "product": product}
        owner = next((i["integer_id"] for i in integers if i["role"] == "cycle-count" and i["value"] == product), None)
        if owner is not None:
            row.update(product_integer_id=owner, is_coprime_pair_of_product=(m, n) in facts[owner].coprime_pairs)
        fields["pair_checks"].append(row)
        links.append(Link("PairCheck", (pair["pair_id"],), "RowPair", (pair["pair_id"],), "pair"))
    return Result(fields, links)


RULES, ARCHITECTURE = load(__file__, "p06")
COMPONENT = Component(
    "P06", INTERFACE_VERSION, ARTIFACT_VERSION, RULES, ARCHITECTURE, RULES_SHA256,
    ARCHITECTURE_SHA256, {"arithmetic": arithmetic}, CHECKS,
)
