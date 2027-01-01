"""PROJECT-06 tests, named by the IDs of README §F.5, §G.5.6, §G.7, §G.8."""

import unittest
from math import gcd

from machine_component.testing import problems, rows, run, sweep, undeclared, undetected
from project05_trajectories import census
from project06_divisibility import DIVISOR_LIMIT, VALUE_LIMIT, analyse, pair_check
from project06_divisibility.component import COMPONENT

M = {
    "integers": [
        {"integer_id": "n1", "value": 6, "role": "terminal-count"}, {"integer_id": "l", "value": 12, "role": "cycle-count"},
        {"integer_id": "a", "value": 4, "role": "row-units"}, {"integer_id": "b", "value": 3, "role": "row-units"},
    ],
    "pairs": [{"pair_id": "units", "m_id": "a", "n_id": "b"}],
}


class Mathematics(unittest.TestCase):
    def test_every_value_up_to_600_by_direct_search(self):
        for n in range(1, 601):
            made = analyse(n)
            divisors = tuple(d for d in range(1, n + 1) if n % d == 0)
            primes = [p for p in divisors if p > 1 and all(p % k for k in range(2, p))]
            self.assertEqual(made.divisors, divisors)
            self.assertEqual([p for p, _e in made.prime_powers], primes)
            self.assertEqual(made.coprime_pairs, tuple((a, n // a) for a in divisors if gcd(a, n // a) == 1))
            self.assertEqual(made.square_factors, tuple(
                (d, u, n // (d * d * u)) for d in divisors if n % (d * d) == 0
                for u in divisors if n // (d * d) % u == 0 and gcd(u, n // (d * d * u)) == 1
            ))
            self.assertEqual(made.squarefree, not any(n % (k * k) == 0 for k in range(2, n + 1)))

    def test_03a_b1_and_b3(self):
        def b(n):
            return sum(1 for a in range(1, n + 1) if n % a == 0 and gcd(a, n // a) == 1)
        for n in range(1, 401):
            made = analyse(n)
            self.assertLessEqual(made.coprime_count, made.tau)
            self.assertEqual(made.coprime_count == made.tau, made.squarefree)
            self.assertEqual(made.tau, sum(b(n // (d * d)) for d in range(1, n + 1) if n % (d * d) == 0))

    def test_v6_affine_structures_are_the_affine_census_of_project_05(self):
        for n in range(1, 13):
            self.assertEqual(len(analyse(n).factor_pairs), census(n)["affine"])

    def test_03_prop_5_3_primes_have_two_linear_endings(self):
        for n in range(2, 200):
            self.assertEqual(analyse(n).kind == "prime", len(analyse(n).factor_pairs) == 2)

    def test_pair_check(self):
        for m in range(1, 30):
            for n in range(1, 30):
                coprime, product = pair_check(m, n)
                self.assertEqual(coprime, not any(m % d == n % d == 0 for d in range(2, 30)))
                self.assertEqual(coprime, (m, n) in analyse(product).coprime_pairs)

    def test_limits_and_types(self):
        self.assertEqual(analyse(999_999_999_989).kind, "prime")
        self.assertLessEqual(analyse(720720).tau, DIVISOR_LIMIT)
        for bad in (0, -6, VALUE_LIMIT + 1):
            with self.assertRaises(ValueError):
                analyse(bad)
        with self.assertRaisesRegex(ValueError, "divisors is an unsupported size"):
            analyse(963_761_198_400)
        for bad in (True, 6.0, "6"):
            with self.assertRaises(TypeError):
                analyse(bad)


class Limits(unittest.TestCase):
    def test_borders(self):
        self.assertEqual((VALUE_LIMIT, DIVISOR_LIMIT), (1_000_000_000_000, 240))
        self.assertEqual(analyse(VALUE_LIMIT).prime_powers, ((2, 12), (5, 12)))
        self.assertEqual(analyse(720720).tau, 240)
        with self.assertRaisesRegex(ValueError, "a value above"):
            analyse(VALUE_LIMIT + 1)
        with self.assertRaisesRegex(ValueError, "more than 240 divisors"):
            analyse(2 ** 240 if VALUE_LIMIT > 2 ** 240 else 1441440)


class MasterExample(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = run(COMPONENT, "arithmetic", M)

    def of(self, field, name, *columns):
        return [tuple(r[c] for c in columns) for r in rows(self.out, field) if r["integer_id"] == name]

    def test_m_e1_six(self):
        self.assertEqual(self.of("divisors", "n1", "d"), [(1,), (2,), (3,), (6,)])
        self.assertEqual(self.of("classes", "n1", "class", "tau", "omega", "B", "squarefree"), [("composite", 4, 2, 4, True)])

    def test_m_e2_affine_structures(self):
        self.assertEqual(self.of("affine_structures", "n1", "J", "c"), [(1, 6), (2, 3), (3, 2), (6, 1)])

    def test_m_e3_twelve(self):
        self.assertEqual(self.of("classes", "l", "class", "tau", "omega", "B", "squarefree"), [("composite", 6, 2, 4, False)])
        self.assertEqual(self.of("coprime_pairs", "l", "a", "b"), [(1, 12), (3, 4), (4, 3), (12, 1)])
        self.assertEqual(self.of("square_factors", "l", "d", "u", "v"), [(1, 1, 12), (1, 3, 4), (1, 4, 3), (1, 12, 1), (2, 1, 3), (2, 3, 1)])
        self.assertEqual(self.of("prime_powers", "l", "p", "exponent"), [(2, 2), (3, 1)])

    def test_m_e4_row_pair(self):
        self.assertEqual(rows(self.out, "pair_checks"), [{
            "pair_id": "units", "m_id": "a", "n_id": "b", "coprime": True, "product": 12,
            "product_integer_id": "l", "is_coprime_pair_of_product": True,
        }])

    def test_row_units_are_analysed_in_full(self):
        self.assertEqual(self.of("classes", "a", "class", "tau", "B"), [("composite", 3, 2)])
        self.assertEqual(self.of("classes", "b", "class", "tau", "B"), [("prime", 2, 2)])


class Variants(unittest.TestCase):
    def test_n_1_row_units_eight_and_six_without_a_cycle(self):
        out = run(COMPONENT, "arithmetic", {
            "integers": [{"integer_id": "a", "value": 8, "role": "row-units"}, {"integer_id": "b", "value": 6, "role": "row-units"}],
            "pairs": [{"pair_id": "units", "m_id": "a", "n_id": "b"}],
        })
        self.assertEqual(rows(out, "pair_checks"), [{"pair_id": "units", "m_id": "a", "n_id": "b", "coprime": False, "product": 48}])

    def test_n_8_five_is_prime_and_one_is_a_unit(self):
        out = run(COMPONENT, "arithmetic", {"integers": [
            {"integer_id": "five", "value": 5, "role": "terminal-count"}, {"integer_id": "one", "value": 1, "role": "other"}]})
        self.assertEqual({r["integer_id"]: (r["class"], r["tau"], r["omega"], r["B"]) for r in rows(out, "classes")}, {"five": ("prime", 2, 1, 2), "one": ("unit", 1, 0, 1)})
        self.assertIsNone(rows(out, "pair_checks"))

    def test_the_role_changes_no_number(self):
        found = []
        for role in ("terminal-count", "cycle-count", "row-units", "other"):
            out = run(COMPONENT, "arithmetic", {"integers": [{"integer_id": "x", "value": 12, "role": role}]})
            found.append([rows(out, field) for field in ("divisors", "classes", "factor_pairs", "coprime_pairs", "square_factors")])
        self.assertTrue(all(item == found[0] for item in found))

    def test_e_malformed(self):
        for fields, text in (
            ({"integers": []}, "cardinality"), ({"integers": [dict(M["integers"][0], value=VALUE_LIMIT + 1)]}, "unsupported size"),
            (dict(M, pairs=[{"pair_id": "p", "m_id": "a", "n_id": "zz"}]), "missing-reference"),
        ):
            out = run(COMPONENT, "arithmetic", fields)
            self.assertEqual(out.status, "input-refusal")
            self.assertIn(text, problems(out)[0][1])
        from machine_component.testing import request_bytes
        data = request_bytes(COMPONENT, "arithmetic", M)
        for bad in (b'"value":0', b'"value":-6', b'"value":6.0', b'"value":"6"', b'"value":true'):
            self.assertEqual(run(COMPONENT, "arithmetic", data.replace(b'"value":6', bad, 1)).status, "input-refusal")


class Supplied(unittest.TestCase):
    """Assignment 78: each supplied cell or row changed alone. No change may break the program inside."""

    def test_sweep_one_cell_at_a_time(self):
        """Every integer is a request of its own. Only the names that a pair uses are bound."""

        fields = {"integers": [{"integer_id": "i%d" % k, "value": v, "role": "other"} for k, v in enumerate((4, 3, 12))], "pairs": [{"pair_id": "p", "m_id": "i0", "n_id": "i1"}]}
        self.assertEqual(sweep(COMPONENT, "arithmetic", fields), ({"integers -row", "integers.integer_id", "integers.role", "integers.value", "pairs -row", "pairs.pair_id"}, []))


class Verification(unittest.TestCase):
    def test_each_check_refuses_damage(self):
        def put(field, index, **cells):
            return lambda fields: fields[field][index].update(cells)
        def drop(field, index=-1):
            return lambda fields: fields[field].pop(index)
        self.assertEqual(undetected(COMPONENT, "arithmetic", M, [
            ("P06.V1", drop("divisors")), ("P06.V1", put("factor_pairs", 1, b=4)), ("P06.V1", put("classes", 0, tau=5)), ("P06.V1", drop("affine_structures")),
            ("P06.V2", drop("coprime_pairs")), ("P06.V2", put("classes", 2, B=6)), ("P06.V2", put("classes", 2, squarefree=True)),
            ("P06.V3", drop("square_factors")), ("P06.V3", put("square_factors", 0, d=2)), ("P06.V4", put("classes", 0, **{"class": "prime"})),
            ("P06.V4", put("prime_powers", 0, exponent=3)), ("P06.V4", put("classes", 0, omega=2)), ("P06.V5", put("pair_checks", 0, coprime=False)),
            ("P06.V5", put("pair_checks", 0, product_integer_id="n1")), ("P06.V5", drop("pair_checks")), ("P06.V6", drop("affine_structures")),
        ]), [])

    def test_checks_refuse_a_false_prime_and_a_false_pair(self):
        def false_prime(fields):
            rows = [row for row in fields["prime_powers"] if row["integer_id"] == "x"]
            rows[0].update(p=4, exponent=1)
        def one_is_prime(fields):
            fields["prime_powers"].append({"integer_id": "x", "p": 1, "exponent": 1})
            fields["classes"][0]["omega"] = 1
        twelve, unit = [{"integers": [{"integer_id": "x", "role": "terminal-count", "value": value}]} for value in (12, 1)]
        self.assertEqual(undetected(COMPONENT, "arithmetic", twelve, [("P06.V4", false_prime)]), [])
        self.assertEqual(undetected(COMPONENT, "arithmetic", unit, [("P06.V4", one_is_prime)]), [])
        self.assertEqual(undetected(COMPONENT, "arithmetic", M, [
            ("P06.V5", lambda f: f["pair_checks"][0].update(is_coprime_pair_of_product=False)),
            ("P06.V5", lambda f: f["pair_checks"][0].pop("is_coprime_pair_of_product")),
        ]), [])

    def test_a_cycle_count_that_is_not_the_product(self):
        fields = dict(M, integers=[dict(row, value=24) if row["role"] == "cycle-count" else row for row in M["integers"]])
        self.assertEqual([row.get("product_integer_id") for row in rows(run(COMPONENT, "arithmetic", fields), "pair_checks")], [None])

    def test_declared_columns_are_those_of_the_readme(self):
        # §G.5.6 puts RowPair inside the request bundle line, with the same three columns.
        self.assertEqual(undeclared("p06", __file__, {"RowPair"}), [])


if __name__ == "__main__":
    unittest.main()
