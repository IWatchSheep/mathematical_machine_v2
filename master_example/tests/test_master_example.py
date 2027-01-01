"""The comparison with the expected values must be able to fail.

Checkpoints A to F of README §F.6 are tested in project10_full_machine.
Here every expected value of M is compared, and every one is damaged once.
"""

import copy
import unittest

from master_example import expected, fixtures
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

        from master_example import traceability
        found = list(traceability.rows())
        self.assertEqual([identity for _number, identity, *where in found if not where[2]], [])
        self.assertEqual(len(traceability.TARGET.read_text(encoding="utf-8").splitlines()), len(found) + 1)


if __name__ == "__main__":
    unittest.main()
