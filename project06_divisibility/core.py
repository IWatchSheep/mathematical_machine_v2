"""PROJECT-06 core: divisibility and counting identities.

Governing text: README 06 §5; 03 §§1-8; 03a B1, B3; 04a M11; §F.3 PROJECT-06;
§G.5.6. Step names S1..S5 are those of design/PSEUDOCODE.md. Positive integers
only. The role of an integer is a label: it keeps N1 and l apart and changes no
result (U2). The zeta identities are reference text and are not computed.
"""

from dataclasses import dataclass
from math import gcd

VALUE_LIMIT = 10 ** 12
DIVISOR_LIMIT = 240


@dataclass(frozen=True)
class Arithmetic:
    value: int
    prime_powers: tuple
    divisors: tuple
    coprime_pairs: tuple
    square_factors: tuple

    @property
    def tau(self):
        return len(self.divisors)

    @property
    def omega(self):
        return len(self.prime_powers)

    @property
    def coprime_count(self):
        """B = 2^omega. 03 Prop 8.3."""
        return 2 ** self.omega

    @property
    def squarefree(self):
        return all(exponent == 1 for _prime, exponent in self.prime_powers)

    @property
    def kind(self):
        """1 is a unit, neither prime nor composite. 03 Fact 3.1."""
        return "unit" if self.value == 1 else "prime" if self.prime_powers == ((self.value, 1),) else "composite"

    @property
    def factor_pairs(self):
        """(a, b) with a*b = value; the affine structures (J, c) are the same pairs. 03 Prop 5.1."""
        return tuple((a, self.value // a) for a in self.divisors)


def positive(value):
    if type(value) is not int:
        raise TypeError("only a positive integer has divisors here")
    if value < 1:
        raise ValueError("the value is at least 1")
    if value > VALUE_LIMIT:
        raise ValueError("a value above %d is an unsupported size" % VALUE_LIMIT)
    return value


def factorize(value):
    """(p, exponent) by trial division. 03 Fact 2.2. S1."""

    rest, prime, found = positive(value), 2, []
    while prime * prime <= rest:
        exponent = 0
        while rest % prime == 0:
            rest, exponent = rest // prime, exponent + 1
        if exponent:
            found.append((prime, exponent))
        prime += 1 if prime == 2 else 2
    return tuple(found + [(rest, 1)] if rest > 1 else found)


def products(prime_powers):
    """Every product of prime powers below the given exponents: the divisors. S2."""

    found = [1]
    for prime, exponent in prime_powers:
        found = [item * prime ** k for item in found for k in range(exponent + 1)]
    return tuple(sorted(found))


def coprime_splits(value, prime_powers):
    """Each whole prime power goes to one side. 03 Prop 8.3. S3."""

    sides = [1]
    for prime, exponent in prime_powers:
        sides += [side * prime ** exponent for side in sides]
    return tuple((side, value // side) for side in sorted(sides))


def analyse(value):
    """P06.OP.ARITHMETIC — every finite fact about one positive integer. S1-S4."""

    powers = factorize(value)
    divisors = products(powers)
    if len(divisors) > DIVISOR_LIMIT:
        raise ValueError("more than %d divisors is an unsupported size" % DIVISOR_LIMIT)
    squares = []
    for d in products(tuple((prime, exponent // 2) for prime, exponent in powers)):
        rest = value // (d * d)
        squares += [(d, u, v) for u, v in coprime_splits(rest, factorize(rest))]
    return Arithmetic(value, powers, divisors, coprime_splits(value, powers), tuple(sorted(squares)))


def pair_check(m, n):
    """(coprime, product) of two counts in the same unit. 03 Props 7.1, 8.2. S5."""

    return gcd(positive(m), positive(n)) == 1, m * n
