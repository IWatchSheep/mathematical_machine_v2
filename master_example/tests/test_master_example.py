"""The comparison with the expected values must be able to fail.

Checkpoints A to F of README §F.6 are tested in project10_full_machine.
Here every expected value of M is compared, and every one is damaged once.
"""

import copy
import csv
import unittest

from master_example import expected, fixtures, traceability
from master_example.fingerprint import results
from project10_full_machine.tests.standin import cached


class Expected(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results = results(cached("M", "Twin", pairs=(("M", "Twin"),))[1])

    def test_f_5_g_7_every_value_of_m(self):
        made, wrong = expected.compare(self.results, ["M", "Twin", "M-Twin"])
        self.assertEqual(wrong, [])
        self.assertEqual(made, 63)

    def test_each_comparison_can_fail(self):
        """A missing last row in any table of M is found."""

        stages = {stage: payload for (fixture, stage), payload in self.results.items() if fixture == "M"}
        tables = {
            "P01.count": ("counts",), "P02.fit-rows": ("boundaries", "lattices", "memberships", "gaps"), "P02.skeleton": ("chains",),
            "P03.merge": ("m1", "row_units", "period", "m2", "identities", "union", "chains"), "P04.row1": ("row1", "columns", "alignments", "terminal"),
            "P05.trajectory": ("knots", "samples", "second_differences", "shapes"), "P05.census": ("census",),
            "P06.arithmetic": ("divisors", "classes", "affine_structures", "coprime_pairs", "square_factors", "pair_checks"),
            "P07.journey": ("journey", "phases", "terminal_steps", "episode", "chains"), "P08.outcome": ("outcome",), "P08.catalogue": ("shared", "implications"),
            "P09.project": ("projections", "chains"), "P09.correspond": ("correspondences",),
        }
        self.assertEqual(set(tables), set(stages))
        for stage, names in tables.items():
            for name in names:
                wrong = copy.deepcopy(stages)
                wrong[stage][name].pop()
                try:
                    differences = [which for which, found, right in expected.master(wrong) if found != right]
                except (IndexError, KeyError, StopIteration):
                    continue
                self.assertTrue(differences, (stage, name))

    def test_every_fixture_has_an_expectation(self):
        self.assertEqual(set(expected.STAGES), set(fixtures.variants()) | {"M", "Twin", "Other"})
        self.assertEqual(expected.KEPT & expected.LOST, set())

    def test_g_12_every_id_is_traced(self):
        """README §G.12: each ID of the architecture is in a traceability document, and the table is current."""

        wanted = traceability.wanted()
        with open(traceability.TARGET, encoding="utf-8", newline="") as file:
            head, *found = csv.reader(file)
        self.assertEqual(head, ["project", "id", "code", "tests", "link", "named", "not seen to run"])
        self.assertEqual([(row[0], row[1]) for row in found], [("PROJECT-" + number, identity) for number, identity in sorted(wanted, key=lambda item: item[0])])
        for project, identity, units, tests, link, named, unseen in found:
            with self.subTest(identity):
                number = project[-2:]
                # The same names as in the documents now. What ran is measured by the program itself, and not again here.
                (now,) = [row for row in traceability.links(number, {}) if row[0] == identity]
                self.assertTrue(now[1])
                self.assertEqual(("; ".join(now[2]), "; ".join(now[3])), (units, tests))
                self.assertEqual(named, traceability.named(number, identity))
                self.assertEqual((link, unseen), ("exercised" if units else "data", ""))

    def test_g_12_what_counts_as_a_link(self):
        """A link is measured. A named unit that did not run, and a test that failed or is missing, are told apart."""

        seen = {("core.py", "fit", ""), ("core.py", "fit", "VALUE_LIMIT"), ("verify.py", "v2", ""), ("core.py", "Lattice.index_of", "")}
        for unit, answer in {
            "fit": True, "other": False, "VALUE_LIMIT": True, "core.py": True, "x/core.py": True, "component.py": False, "verify.v2": True,
            "verify.v3": False, "Lattice": True, "Lattice.index_of": True, "Lattice.other": False, "all": None, "rules/p02.tables.txt": None,
        }.items():
            self.assertIs(traceability.ran(unit, seen), answer, unit)
        names = [name for _cell, _units, tests in traceability.table("05") for name in tests]
        good = {name: [True, [["core.py", "refine", ""]]] for name in names}
        def link(observed):
            return next((row[4], row[5]) for row in traceability.links("05", observed) if row[0] == "P05.OP.REFINE")
        self.assertEqual(link(good), ("exercised", []))
        self.assertEqual(link({name: [True, [["core.py", "census", ""]]] for name in names}), ("partly", ["refine"]))
        self.assertEqual(link({name: [False, rows] for name, (_good, rows) in good.items()}), ("no test", []))
        self.assertEqual(link({}), ("no test", ["refine"]))


if __name__ == "__main__":
    unittest.main()
