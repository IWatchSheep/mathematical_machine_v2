"""P06.V1 to P06.V6 on the result tables themselves."""

from math import gcd, isqrt


def _groups(fields, name, *columns):
    found = {row["integer_id"]: [] for row in fields["integers"]}
    for row in fields[name]:
        found[row["integer_id"]].append(tuple(row[column] for column in columns))
    return found


def _classes(fields):
    return {row["integer_id"]: row for row in fields["classes"]}


def _values(fields):
    return {row["integer_id"]: row["value"] for row in fields["integers"]}


def v1(request, fields):
    """Divisors by pairing small and large ones, not by prime powers."""

    divisors, factors = _groups(fields, "divisors", "d"), _groups(fields, "factor_pairs", "a", "b")
    affine, classes = _groups(fields, "affine_structures", "J", "c"), _classes(fields)
    for name, value in _values(fields).items():
        small = [d for d in range(1, isqrt(value) + 1) if value % d == 0]
        every = sorted(set(small + [value // d for d in small]))
        if not (
            sorted(d for d, in divisors[name]) == every and classes[name]["tau"] == len(every)
            and sorted(factors[name]) == sorted(affine[name]) == [(d, value // d) for d in every]
        ):
            return False
    return True


def v2(request, fields):
    pairs, factors, classes = _groups(fields, "coprime_pairs", "a", "b"), _groups(fields, "factor_pairs", "a", "b"), _classes(fields)
    for name in _values(fields):
        row = classes[name]
        free = not any(a % (p * p) == 0 for a, _b in factors[name] for p in range(2, isqrt(a) + 1)) if row["tau"] < 50 else row["squarefree"]
        if not (
            sorted(pairs[name]) == sorted(pair for pair in factors[name] if gcd(*pair) == 1)
            and row["B"] == len(pairs[name]) == 2 ** row["omega"] <= row["tau"]
            and (row["B"] == row["tau"]) == row["squarefree"] == free
        ):
            return False
    return True


def v3(request, fields):
    """(a, b) -> (gcd, a/gcd, b/gcd) maps the factor pairs onto the rows. 04a M11."""

    squares, factors = _groups(fields, "square_factors", "d", "u", "v"), _groups(fields, "factor_pairs", "a", "b")
    return all(
        sorted(squares[name]) == sorted((gcd(a, b), a // gcd(a, b), b // gcd(a, b)) for a, b in factors[name])
        for name in _values(fields)
    )


def v4(request, fields):
    powers, classes, good = _groups(fields, "prime_powers", "p", "exponent"), _classes(fields), True
    for name, value in _values(fields).items():
        total = 1
        for prime, exponent in powers[name]:
            good = good and prime > 1 and all(prime % d for d in range(2, isqrt(prime) + 1))
            total *= prime ** exponent
        kind = "unit" if value == 1 else "prime" if classes[name]["tau"] == 2 else "composite"
        good = good and total == value and classes[name]["class"] == kind and classes[name]["omega"] == len(powers[name])
    return good


def v5(request, fields):
    values, pairs = _values(fields), _groups(fields, "coprime_pairs", "a", "b")
    cycles = {row["value"]: row["integer_id"] for row in reversed(fields["integers"]) if row["role"] == "cycle-count"}
    for row in fields.get("pair_checks", ()):
        m, n = values[row["m_id"]], values[row["n_id"]]
        owner = cycles.get(m * n)
        if (row["coprime"], row["product"], row.get("product_integer_id")) != (gcd(m, n) == 1, m * n, owner):
            return False
        if row.get("is_coprime_pair_of_product") != (None if owner is None else (m, n) in pairs[owner]):
            return False
        if owner is not None and row["coprime"] != row["is_coprime_pair_of_product"]:
            return False
    return len(fields.get("pair_checks", ())) == len(request.rows("pairs"))


def v6(request, fields):
    """The affine rows against the affine census of PROJECT-05, counted here by
    the condition of 02 Prop 13 on every composition, for values up to 10.
    The comparison with PROJECT-05 itself is a test, not a runtime call (VERIFY)."""

    affine = _groups(fields, "affine_structures", "J", "c")
    def equal_compositions(total):
        found = 0
        for cuts in range(2 ** (total - 1)):
            marks = [0] + [k for k in range(1, total) if cuts >> (k - 1) & 1] + [total]
            found += len({b - a for a, b in zip(marks, marks[1:])}) == 1
        return found
    return all(len(affine[name]) == equal_compositions(value) for name, value in _values(fields).items() if value <= 10)


CHECKS = {"P06.V%d" % (number + 1): check for number, check in enumerate((v1, v2, v3, v4, v5, v6))}
