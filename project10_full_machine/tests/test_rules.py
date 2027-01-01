"""The edge rules and the program pins. README §G.4.4.4, S.K8, §G.6."""

import re
import subprocess
import sys
import unittest

from project10_full_machine.edges import EdgeFault, parse
from project10_full_machine.registry import HERE, ROOT, ConfigurationFault, Registry
from project10_full_machine.tests.standin import component, registry

TEXT = (HERE / "edges.txt").read_text(encoding="utf-8")
PROGRAMS = (HERE / "programs.txt").read_text(encoding="utf-8")
README = (ROOT / "reference/PROJECT_10_GOVERNING_PASSAGES.md").read_text(encoding="utf-8")


class Integration(unittest.TestCase):
    """§G.6, row by row. Typed from the README table, not from the rule file."""

    TABLE = {
        "I-01": ("P02", {"Lattice": "width offset"}, "P03", "lattices", {"lattice_a"}),
        "I-02": ("P02", {"Lattice": "width offset"}, "P03", "lattices", {"lattice_b"}),
        "I-03": ("P03", {"M1": "width offset"}, "P04", "lattice", {"row1_lattice"}),
        "I-04": ("P02", {"Row": "phase", "Sound": "start end attribute", "Group": "span_start span_end"}, "P04", "rows sounds groups", {"row", "sound", "group"}),
        "I-05": ("P04", {"TerminalSpan": "n1"}, "P05", "curves", {"terminal_span"}),
        "I-06": ("P04", {"TerminalSpan": "finish_abs start_abs end_abs n1", "GroupSpan": "phase start_abs end_abs"}, "P07", "terminal group_spans", {"terminal_span", "group_span"}),
        "I-07": ("P05", {"Curve": "composition", "Knot": "column"}, "P07", "curve knots", {"terminal_curve"}),
        "I-08": ("P03", {"RowUnits": "units", "M2": "cycle_units"}, "P06", "integers", {"row_units", "cycle"}),
        "I-09": ("P04", {"TerminalSpan": "n1"}, "P06", "integers", {"terminal_count"}),
        "I-10": ("P05", {"Curve": "composition", "Shape": "class"}, "P08", "curve shape", {"terminal_curve", "terminal_shape"}),
        "I-11": ("P07", {"Journey": "status", "Episode": "n1"}, "P08", "journey episode", {"journey", "episode"}),
        "I-12": ("P03", {"Union": "chain_id", "Chain": "n cuts"}, "P09", "unions chains", {"union"}),
        "I-13": ("P05", {"CensusRow": "count"}, "P09", "census", {"census"}),
        "I-14": ("P06", {"Class": "tau omega", "CoprimePair": "b", "FactorPair": "b", "SquareFactor": "v"}, "P09", "classes coprime_pairs factor_pairs square_factors", {"arithmetic"}),
        "I-15": ("P07", {"Episode": "skeleton_chain_id", "Phase": "phase"}, "P09", "episodes phases", {"episode", "phases"}),
        "I-17": ("P08", {"Outcome": "outcome shape"}, "P09", "outcomes", {"outcome"}),
        "I-18": ("P02", {"Sound": "start end attribute"}, "P09", "sounds", {"sound"}),
        "I-19": ("P07", {"Journey": "status", "State": "", "Edge": "", "Goal": ""}, "P09", "journeys states edges goals", {"journey", "graph"}),
        "I-20": ("P01", {"Count": "partitions equal_partitions"}, "P09", "counts", {"counts"}),
        "I-21": ("P04", {"Row1": "width offset"}, "P09", "row1", {"row1"}),
    }

    def test_each_edge_carries_what_g_6_names(self):
        edges = {}
        for edge in registry().edges:
            edges.setdefault(edge.edge_id, []).append(edge)
        self.assertEqual(set(edges) - {"fixture"}, set(self.TABLE))
        for name, (producer, columns, consumer, fields, roles) in self.TABLE.items():
            self.assertIn(name, README)
            for edge in edges[name]:
                self.assertEqual((edge.producer, edge.consumer), (producer, consumer))
                maps = [made for _n, _s, every in edge.pipelines for made in every if made.table]
                carried = {(item.table, item.column) for made in maps for item in made.items}
                for table, wanted in columns.items():
                    self.assertIn(table, {made.table for made in maps})
                    self.assertLessEqual({(table, column) for column in wanted.split()}, carried, name)
                self.assertLessEqual(set(fields.split()), {made.field for made in maps})
                self.assertEqual({made.role for made in maps}, roles, name)

    def test_optional_edges_are_those_of_g_5_10(self):
        self.assertEqual({e.edge_id for e in registry().edges if e.optional}, {"I-07", "I-09", "I-10", "I-12"})

    def test_no_edge_runs_against_the_dependency_order(self):
        for edge in registry().edges:
            if edge.edge_id != "fixture":
                self.assertLess(edge.producer, edge.consumer)


class Checker(unittest.TestCase):
    """Each planned fault in the rule text stops the machine before anything runs."""

    def refused(self, old, new, text=TEXT):
        self.assertEqual(text.count(old) > 0, True, old)
        with self.assertRaises(ConfigurationFault, msg="%r -> %r" % (old, new)):
            Registry(edges=text.replace(old, new, 1).encode("utf-8"))

    def test_s_k8_faults(self):
        for old, new in (
            ("edge I-03 P03 MergeResult", "edge I-03 P03 MergeAnswer"), ("-> P04 Row1Request assume A2", "-> P04 Row9Request assume A2"),
            ("start M1", "start M9"), ("start M1", "start Row"), ("    start M1\n", ""), ("join Lattice on Fit.lattice_id = Lattice.lattice_id", "join Lattice on Fit.status = Lattice.lattice_id"),
            ("filter Row.phase = A", "filter Row.phase = C"), ("ok fitted blocked unconstrained", "ok fitted blocked fitted"),
            ("blocked absent,not-at-finish,off-grid", "blocked not-at-finish,off-grid"), ("    expect exactly-one\n    rows lattice M1", "    rows lattice M1"),
            ("rows lattice M1 key same", "rows latice M1 key same"), ("rows lattice M1 key same role row1_lattice : width offset", "rows lattice M1 key same role row1_lattice : width"),
            ("row1_lattice : width offset", "row1_lattice : width offset width"), ("value~RowUnits.units", "value=RowUnits.units"), ("n1=TerminalSpan.n1", "n1~TerminalSpan.n1"),
            ("n1=TerminalSpan.n1", "n1=TerminalSpan.finish"), ("role='row-units'", "role='row-unit'"), ("integer_id='cycle' ", ""),
            ("rows episodes Episode key fixture", "rows episodes Episode key same"), ("scalar lattice_a = Lattice.lattice_id", "scalar lattice_a = Lattice.width"),
            ("lineage I-03 M1", "lineage I-99 M1"), ("lineage I-03 M1", "lineage I-03 Curve"), ("rows states State key same role graph :", "rows states State key same role graph : colour"),
            ("expect exactly-one\n    scalar n ~", "expect one-or-more\n    scalar n ~"),
        ):
            self.refused(old, new)

    def test_a_missing_edge_leaves_a_field_unfilled(self):
        block = TEXT[TEXT.index("edge I-03"):TEXT.index("edge I-04")]
        self.refused(block, "")

    def test_an_edge_declared_twice(self):
        block = TEXT[TEXT.index("edge I-20"):TEXT.index("edge I-21")]
        self.refused(block, block + block)

    def test_unreadable_lines_name_their_number(self):
        for bad in ("edge I-01 P02", "pipeline p", "edge a P b -> Q c\n  start T", "edge a P b -> Q c\n  pipeline p\n    jump T",
                    "edge a P b -> Q c\n  pipeline p\n    expect two", "edge a P b -> Q c\n  pipeline p\n    start T\n    rows f T key same role r : a\n    expect exactly-one",
                    "edge a P b -> Q c\n  pipeline p\n    start T\n    rows f T key other role r : a", "edge a P b -> Q c\n  pipeline p\n    filter Tx = a"):
            with self.assertRaisesRegex(EdgeFault, r"line \d+"):
                parse(bad)
        with self.assertRaises(ConfigurationFault):
            Registry(edges=b"\xff")


class Pins(unittest.TestCase):
    def test_pins_are_the_components_own_identities(self):
        for number in ("02", "03", "04", "05", "06", "07", "08", "09"):
            pin, own = registry().program("P" + number), component("P" + number)
            self.assertEqual((pin.rules_sha256, pin.architecture_sha256, pin.interface_version, pin.artifact_version),
                             (own.rules_sha256, own.architecture_sha256, own.interface_version, own.artifact_version))

    def test_project_01_is_the_accepted_release(self):
        from project10_integration import real_pins
        for n in (1, 4, 6, 12):
            pin = registry().program("P01", n)
            self.assertEqual((pin.manifest_sha256, pin.artifact_version), (real_pins.MANIFEST_SHA256, "1.0.0"))
        with self.assertRaises(ConfigurationFault):
            registry().program("P01", 5)

    def test_a_wrong_pin_stops_the_machine(self):
        pin = registry().program("P04").rules_sha256
        with self.assertRaises(ConfigurationFault):
            Registry(programs=PROGRAMS.replace(pin, "0" * 64))
        with self.assertRaises(ConfigurationFault):
            Registry(programs=PROGRAMS.replace("project04 ", "project04 extra "))

    def test_the_coordinator_loads_no_component_code(self):
        code = ("import sys; from project10_full_machine.registry import Registry; import project10_full_machine.command; Registry(); "
                "print(sorted(n for n in sys.modules if n.startswith('project') and n.endswith(('.core', '.component', '.partitions'))))")
        done = subprocess.run([sys.executable, "-B", "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=60)
        self.assertEqual((done.returncode, done.stdout.strip()), (0, "[]"), done.stderr)

    def test_no_arithmetic_on_fixture_values(self):
        """§G.5.10 G. No Fraction, gcd, or fractions import in the full machine."""

        for path in (HERE.parent).glob("*.py"):
            self.assertIsNone(re.search(r"\bFraction\b|\bfractions\b|\bgcd\b|\bmath\b(?!ematic)", path.read_text(encoding="utf-8")), path.name)


if __name__ == "__main__":
    unittest.main()
