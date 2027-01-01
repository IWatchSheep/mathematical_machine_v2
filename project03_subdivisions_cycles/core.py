"""PROJECT-03 core: common subdivisions and common cycles (Stage B, the merger).

Governing text: README 06 §3 and §8; 02 Props 7-10; 05 Prop 6.1; §F.3
PROJECT-03; §G.5.3. Step names S1..S5 are those of design/PSEUDOCODE.md.
M1 always exists for rational lattices. M2 exists only under a condition, and
its absence is a result.
"""

from dataclasses import dataclass
from fractions import Fraction
from math import gcd

from project01_ordered_units import Chain, boolean_join, classify, equal_partition
from project02_uniform_fitting import Lattice, exact, lattice_through, rational_gcd

NO_CYCLE = "the offset difference is not a multiple of the gcd of the widths"
UNION_LIMIT = 10000


@dataclass(frozen=True)
class CommonCycle:
    """M2: the lines both lattices have. ``base`` is the one in [0, period)."""

    base: Fraction
    period: Fraction
    units: int


@dataclass(frozen=True)
class NoCommonCycle:
    reason: str = NO_CYCLE


@dataclass(frozen=True)
class CycleCheck:
    start: Fraction
    on_a: bool
    on_b: bool

    @property
    def shared(self):
        return self.on_a and self.on_b


@dataclass(frozen=True)
class Union:
    """The historical boundary union over one cycle. It is never Row 1."""

    start: Fraction
    chain: Chain
    uniform: bool


@dataclass(frozen=True)
class Merger:
    m1: Lattice
    period: Fraction
    m2: object
    units: tuple
    identities: dict
    check: object
    union: object


def common_subdivision(a, b):
    """P03.OP.M1 — w1 = gcd(w_a, w_b, phi_a - phi_b). 02 Prop 7; F2. S1."""

    width = rational_gcd(a.width, b.width, a.offset - b.offset)
    return lattice_through(a.offset, width)


def common_period(a, b):
    """P03.OP.PERIOD — lcm of the widths; no claim that lines are shared. S2."""

    return a.width * b.width / rational_gcd(a.width, b.width)


def common_cycle(a, b):
    """P03.OP.M2 — the shared lines, or why there are none. 02 Prop 8. S3.

    With g = gcd(w_a, w_b), A = w_a/g and B = w_b/g coprime, a shared line
    phi_a + i*w_a needs i*A = (phi_b - phi_a)/g modulo B.
    """

    g = rational_gcd(a.width, b.width)
    distance = (b.offset - a.offset) / g
    if distance.denominator != 1:
        return NoCommonCycle()
    steps_a, steps_b = int(a.width / g), int(b.width / g)
    index = distance.numerator * pow(steps_a, -1, steps_b) % steps_b if steps_b > 1 else 0
    period = common_period(a, b)
    width = common_subdivision(a, b).width
    return CommonCycle((a.offset + index * a.width) % period, period, int(period / width))


def union_on_cycle(a, b, cycle, start):
    """P03.OP.UNION — the join of both rows' cuts on [l]. 05 Prop 6.1(a). S5."""

    width = common_subdivision(a, b).width
    units = tuple(int(row.width / width) for row in (a, b))
    if sum(units) > UNION_LIMIT:
        raise ValueError("the union would have more than %d cuts; unsupported size" % UNION_LIMIT)
    chain = boolean_join(*(equal_partition(cycle.units, unit) for unit in units))
    return Union(start, chain, classify(chain).is_equal)


def merge(a, b, cycle_start=None):
    """P03.OP.M1, PERIOD, M2, CYCLE, UNION on two fitted lattices. S1-S5."""

    m1, period, m2 = common_subdivision(a, b), common_period(a, b), common_cycle(a, b)
    units = tuple(int(row.width / m1.width) for row in (a, b))
    product = a.width * b.width
    exists = type(m2) is CommonCycle
    identities = {"width-product": rational_gcd(a.width, b.width) * period == product}
    for name, holds in (
        ("m1-product", m1.width * period == product), ("coprime-units", gcd(*units) == 1),
        ("cycle-units", exists and m2.units == units[0] * units[1]),
    ):
        identities[name] = holds if exists else None
    check = None
    if cycle_start is not None:
        start = exact(cycle_start)
        check = CycleCheck(start, a.contains(start), b.contains(start))
    union = None
    if exists and (check is None or check.shared):
        union = union_on_cycle(a, b, m2, m2.base if check is None else check.start)
    return Merger(m1, period, m2, units, identities, check, union)
