"""PROJECT-03 command ``merge``: request tables -> core -> result tables. §G.5.3."""

from machine_component import Component, InputError, Link, Result, located
from machine_component.cli import load
from project02_uniform_fitting import Lattice
from project03_subdivisions_cycles import INTERFACE_VERSION
from project03_subdivisions_cycles.core import CommonCycle, merge
from project03_subdivisions_cycles.verify import CHECKS

ARTIFACT_VERSION = "1.0.0"
RULES_SHA256 = "6d0f97a901cb50cb4e41df98621122bc097432290abc2ae29e33526ed92363ac"
ARCHITECTURE_SHA256 = "94bc03a7cdeee0a3d6e00e3fc73fa68d98f427fe1fbbf5f062c887eb13f106c0"


def merge_rows(request):
    rows = {row["lattice_id"]: row for row in request.rows("lattices")}
    names = [request.scalar("lattice_a"), request.scalar("lattice_b")]
    for name, field in zip(names, ("lattice_a", "lattice_b")):
        if name not in rows:
            raise InputError("no lattice has this identifier", "/payload/" + field)
    if names[0] == names[1]:
        raise InputError("lattice_a and lattice_b name the same lattice", "/payload/lattice_b")
    a, b = (Lattice(rows[name]["offset"], rows[name]["width"]) for name in names)
    with located("/payload/lattices"):
        made = merge(a, b, request.scalar("cycle_start"))
    if type(made.m2) is CommonCycle:
        m2 = {"status": "exists", "base": made.m2.base, "period": made.m2.period, "cycle_units": made.m2.units}
    else:
        m2 = {"status": "no-common-cycle", "reason": made.m2.reason}
    fields = {
        "m1": [{"lattice_id": "m1", "width": made.m1.width, "offset": made.m1.offset}],
        "period": [{"lcm": made.period}], "m2": [m2],
        "row_units": [{"lattice": name, "units": units} for name, units in zip("ab", made.units)],
        "identities": [
            {"identity": name, "applicable": holds is not None, "holds": holds}
            for name, holds in made.identities.items()
        ],
    }
    both = [("M1", ("m1",)), ("Period", (made.period,)), ("M2", (m2["status"],))]
    if made.check is not None:
        fields["cycle_check"] = [{
            "cycle_start": made.check.start, "on_a": made.check.on_a, "on_b": made.check.on_b,
            "status": "shared" if made.check.shared else "not-shared",
        }]
        both.append(("CycleCheck", (made.check.start,)))
    if made.union is not None:
        fields["union"] = [{"start": made.union.start, "chain_id": "union", "uniform": made.union.uniform}]
        fields["chains"] = [{"chain_id": "union", "n": made.union.chain.N, "cuts": made.union.chain.cuts}]
        both += [("Union", (made.union.start,)), ("Chain", ("union",))]
    roles = list(zip(names, ("lattice_a", "lattice_b"), "ab"))
    links = [Link(table, key, "Lattice", (name,), role) for table, key in both for name, role, _row in roles]
    links += [Link("RowUnits", (row,), "Lattice", (name,), role) for name, role, row in roles]
    return Result(fields, links)


RULES, ARCHITECTURE = load(__file__, "p03")
COMPONENT = Component(
    "P03", INTERFACE_VERSION, ARTIFACT_VERSION, RULES, ARCHITECTURE, RULES_SHA256,
    ARCHITECTURE_SHA256, {"merge": merge_rows}, CHECKS,
)
