"""Acceptance checks for the PROJECT-01 core.

Expected values are the fixed results and the independent oracle.
The oracle module does not import the core. These finite checks do
not replace the proofs in document 05.
"""

import ast
import hashlib
import inspect
import math
import re
import unittest
from pathlib import Path

from project01_ordered_units import core
from project01_ordered_units.core import (
    BOTH_NOT_EQUAL,
    LEFT_NOT_EQUAL,
    OMITTED,
    RIGHT_NOT_EQUAL,
    Chain,
    NoEqualPartition,
    UndefinedEqualJoin,
    all_segmented_chains,
    block_lengths,
    blocks,
    boolean_join,
    boolean_meet,
    chain_from_composition,
    chain_from_cuts,
    classify,
    cuts,
    describe,
    equal_partition,
    equal_partition_count,
    equal_partition_join,
    equal_partitions,
    euclid,
    partition_count,
    positive_divisors,
    refines,
    validated_chain,
)
from project01_ordered_units.tests import oracle

ROOT = Path(__file__).resolve().parents[2]
DESIGN = ROOT / "project01_ordered_units" / "design"
COMPOSITION_SHA256 = (
    "de09f5f9341c9b138a5732d54b77bd9bfd24be93a122aa06d63c91855c4188ad"
)
EQUAL_SHA256 = (
    "f00a9f6de1db98852416d0b99c7c69802d3e9b5089ea31aac90f6ac57a633704"
)
DESIGN_SHA256 = {
    "REQUIREMENTS.md": (
        "348bc7bc78fb1926c5a752a12e9907afc4df51816e9909836eaec37e3ab47ac0"
    ),
    "PSEUDOCODE.md": (
        "1b570566296598276929c38b17c62dfb07a01a2c07ac9bb2cf566eae49145a90"
    ),
    "FLOWCHART.md": (
        "66ddfd6a6aa37aedd200da13dd7e756822826438ab6c64c1e0b556bc565826aa"
    ),
    "CONSISTENCY.md": (
        "1bbe292371564c2639a4155ca07f744f231519cb2ab5978ceccd4d798d540f02"
    ),
    "EXPECTED_RESULTS.md": (
        "4538cdd44dbce821d983b378ecc26fdfad8fb7f71d6e6cc54efe2ef0b8d205ad"
    ),
}
PUBLISHED_DESIGN_SHA256 = {
    "REQUIREMENTS.md": (
        "3a5cdfbc59e0bf1b0355acf83035875629f9ee32ff9754523972a3ec0ad0d141"
    ),
    "PSEUDOCODE.md": (
        "a2eb7a08e56a3239f6e5a3d5a6cadae96657ed8c229846bbd765000a26e9bd35"
    ),
    "FLOWCHART.md": (
        "66ddfd6a6aa37aedd200da13dd7e756822826438ab6c64c1e0b556bc565826aa"
    ),
    "CONSISTENCY.md": (
        "1bbe292371564c2639a4155ca07f744f231519cb2ab5978ceccd4d798d540f02"
    ),
    "EXPECTED_RESULTS.md": (
        "4538cdd44dbce821d983b378ecc26fdfad8fb7f71d6e6cc54efe2ef0b8d205ad"
    ),
}
CORE_ACCEPTED_SHA256 = (
    "494505d612b88d87e8101a83a9221a4e099000336167f418088d7963b959896e"
)
CORE_PUBLISHED_SHA256 = (
    "49c02885d57f7ddba0aa5325be165c1444eafc22bb6988a51b1f4ef613361e3d"
)
SUPPLIED_INDEPENDENT_CHECK_SHA256 = (
    "497884fa039b9fe17640254fb7b43b312f25a56915c5f8522d0fb37a8765a915"
)
REJECTED_FLOWCHART_CRLF_SHA256 = (
    "e782a87b96ed5dc8c31e00cadb8f74c7fef4d032a911167536223b74fba6ba68"
)
NON_INTEGERS = (True, False, 1.5, "4", None, 1j)
COUNTS = {
    1: (1, 1, (1,)),
    2: (2, 2, (1, 2)),
    3: (4, 2, (1, 3)),
    4: (8, 3, (1, 2, 4)),
    5: (16, 2, (1, 5)),
    6: (32, 4, (1, 2, 3, 6)),
    7: (64, 2, (1, 7)),
    8: (128, 4, (1, 2, 4, 8)),
}
MASK_ORDER = {
    1: ((),),
    2: ((), (1,)),
    3: ((), (1,), (2,), (1, 2)),
    4: ((), (1,), (2,), (1, 2), (3,), (1, 3), (2, 3), (1, 2, 3)),
}


def forged_chain() -> Chain:
    """A Chain-shaped record that did not pass validated_chain.

    N = 1 with cut 1 is excluded by Definition 1.1.
    """

    record = object.__new__(Chain)
    object.__setattr__(record, "N", 1)
    object.__setattr__(record, "cuts", (1,))
    return record


def calls_in(function: object) -> set[str]:
    tree = ast.parse(inspect.getsource(function))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name):
                found.add(func.id)
            elif isinstance(func, ast.Attribute):
                found.add(func.attr)
    return found


def published_fingerprint_rows() -> dict[str, tuple[str, str, str]]:
    """Rows of evidence/PUBLISHED_FINGERPRINTS.txt. The file is tracked evidence."""

    path = ROOT / "project01_ordered_units" / "evidence" / "PUBLISHED_FINGERPRINTS.txt"
    found: dict[str, tuple[str, str, str]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split()
        if (
            len(parts) == 4
            and len(parts[0]) == 64
            and len(parts[1]) == 64
            and parts[2] in {"identical", "crlf_to_lf"}
        ):
            found[parts[3]] = (parts[0], parts[1], parts[2])
    return found


def assert_exact_recorded_bytes(
    test: unittest.TestCase,
    payload: bytes,
    accepted: str,
    published: str,
) -> None:
    """Accept only the accepted working-tree bytes or the published blob bytes.

    When those two digests differ, each is the other with CRLF reduced to LF
    or restored. Any other byte string fails.
    """

    digest = hashlib.sha256(payload).hexdigest()
    test.assertIn(digest, {accepted, published})
    if accepted == published:
        test.assertNotIn(b"\r", payload)
        test.assertEqual(digest, accepted)
        return
    if b"\r" in payload:
        test.assertEqual(payload.count(b"\r"), payload.count(b"\r\n"))
        normalized = payload.replace(b"\r\n", b"\n")
        test.assertNotIn(b"\r", normalized)
        test.assertEqual(hashlib.sha256(payload).hexdigest(), accepted)
        test.assertEqual(hashlib.sha256(normalized).hexdigest(), published)
        return
    restored = payload.replace(b"\n", b"\r\n")
    test.assertEqual(digest, published)
    test.assertEqual(hashlib.sha256(restored).hexdigest(), accepted)


class TestDesignPreservation(unittest.TestCase):
    def test_approved_design_bytes(self) -> None:
        recorded = published_fingerprint_rows()
        for name, accepted in DESIGN_SHA256.items():
            published = PUBLISHED_DESIGN_SHA256[name]
            working_tree, blob, relation = recorded[
                f"project01_ordered_units/design/{name}"
            ]
            self.assertEqual(working_tree, accepted)
            self.assertEqual(blob, published)
            self.assertEqual(
                relation,
                "identical" if accepted == published else "crlf_to_lf",
            )
            assert_exact_recorded_bytes(
                self, (DESIGN / name).read_bytes(), accepted, published
            )

    def test_published_core_bytes(self) -> None:
        working_tree, blob, relation = published_fingerprint_rows()[
            "project01_ordered_units/core.py"
        ]
        self.assertEqual((working_tree, blob, relation), (
            CORE_ACCEPTED_SHA256,
            CORE_PUBLISHED_SHA256,
            "crlf_to_lf",
        ))
        assert_exact_recorded_bytes(
            self,
            (ROOT / "project01_ordered_units" / "core.py").read_bytes(),
            CORE_ACCEPTED_SHA256,
            CORE_PUBLISHED_SHA256,
        )

    def test_flowchart_matches_the_supplied_text(self) -> None:
        payload = (DESIGN / "FLOWCHART.md").read_bytes()
        digest = hashlib.sha256(payload).hexdigest()
        self.assertEqual(digest, DESIGN_SHA256["FLOWCHART.md"])
        self.assertEqual(digest, PUBLISHED_DESIGN_SHA256["FLOWCHART.md"])
        self.assertNotIn(b"\r", payload)
        converted = hashlib.sha256(payload.replace(b"\n", b"\r\n")).hexdigest()
        self.assertEqual(converted, REJECTED_FLOWCHART_CRLF_SHA256)
        self.assertNotEqual(converted, digest)

    def test_independent_script_matches_the_supplied_text(self) -> None:
        payload = (
            ROOT / "project01_ordered_units" / "evidence" / "independent_check.py"
        ).read_bytes()
        self.assertEqual(
            hashlib.sha256(payload).hexdigest(),
            SUPPLIED_INDEPENDENT_CHECK_SHA256,
        )
        tree = ast.parse(payload)
        modules: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                modules.add(node.module.split(".")[0])
        self.assertNotIn("project01_ordered_units", modules)

    def test_core_imports_only_the_standard_library(self) -> None:
        tree = ast.parse(inspect.getsource(core))
        modules: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules.update(alias.name.split(".")[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                modules.add(node.module.split(".")[0])
        self.assertEqual(modules, {"dataclasses"})

    def test_equal_join_does_not_call_boolean_join(self) -> None:
        self.assertNotIn("boolean_join", calls_in(core.equal_partition_join))

    def test_partition_count_does_not_call_a_power_function(self) -> None:
        self.assertTrue(calls_in(core.partition_count).isdisjoint({"pow", "powmod"}))
        source = inspect.getsource(core.partition_count)
        self.assertNotIn("**", source)


class TestOracleListings(unittest.TestCase):
    def test_recurrence_matches_length_and_sum_and_cut_subsets(self) -> None:
        self.assertEqual(oracle.compositions(0), ((),))
        total = 0
        for n in range(1, 9):
            listed = oracle.compositions(n)
            self.assertNotIn((), listed)
            self.assertEqual(len(listed), 2 ** (n - 1))
            self.assertEqual(set(listed), oracle.compositions_by_length(n))
            from_cuts = {
                oracle.composition_of_cuts(n, subset) for subset in oracle.cut_subsets(n)
            }
            self.assertEqual(set(listed), from_cuts)
            self.assertEqual(len(from_cuts), len(listed))
            for parts in listed:
                self.assertGreaterEqual(len(parts), 1)
                self.assertTrue(all(part >= 1 for part in parts))
                self.assertEqual(sum(parts), n)
                stored = oracle.cuts_of_composition(parts)
                self.assertEqual(oracle.composition_of_cuts(n, stored), parts)
                self.assertEqual(
                    oracle.cuts_of_composition(oracle.composition_of_cuts(n, stored)),
                    stored,
                )
            total += len(listed)
        self.assertEqual(total, 255)

    def test_published_digests(self) -> None:
        composition_text = oracle.listing_text(oracle.composition_lines())
        equal_text = oracle.listing_text(oracle.equal_lines())
        self.assertEqual(composition_text.count("\n"), 255)
        self.assertEqual(equal_text.count("\n"), 20)
        self.assertEqual(
            hashlib.sha256(composition_text.encode("utf-8")).hexdigest(),
            COMPOSITION_SHA256,
        )
        self.assertEqual(
            hashlib.sha256(equal_text.encode("utf-8")).hexdigest(),
            EQUAL_SHA256,
        )
        document = (DESIGN / "EXPECTED_RESULTS.md").read_text(encoding="utf-8")
        published_compositions = tuple(
            line for line in document.splitlines() if re.fullmatch(r"\d+\|[\d,]+", line)
        )
        published_equal = tuple(
            line
            for line in document.splitlines()
            if re.fullmatch(r"\d+\|\d+\|[-\d,]+\|[\d,]+", line)
        )
        self.assertEqual(published_compositions, oracle.composition_lines())
        self.assertEqual(published_equal, oracle.equal_lines())


class TestConstruction(unittest.TestCase):
    def test_counts_and_mask_order(self) -> None:
        composition_total = 0
        equal_total = 0
        for n, (compositions, divisors, widths) in COUNTS.items():
            self.assertEqual(partition_count(n), compositions)
            self.assertEqual(equal_partition_count(n), divisors)
            self.assertEqual(positive_divisors(n), widths)
            chains = all_segmented_chains(n)
            self.assertEqual(len(chains), compositions)
            self.assertEqual(len({chain.cuts for chain in chains}), compositions)
            composition_total += compositions
            equal_total += divisors
        self.assertEqual(composition_total, 255)
        self.assertEqual(equal_total, 20)
        for n, order in MASK_ORDER.items():
            self.assertEqual(tuple(chain.cuts for chain in all_segmented_chains(n)), order)
        for n in range(1, 9):
            chains = all_segmented_chains(n)
            for index, chain in enumerate(chains):
                expected = tuple(
                    cut for cut in range(1, n) if index & (1 << (cut - 1))
                )
                self.assertEqual(chain.cuts, expected)

    def test_round_trip_for_every_composition_and_every_cut_subset(self) -> None:
        for n in range(1, 9):
            oracle_parts = set(oracle.compositions(n))
            produced = {block_lengths(chain) for chain in all_segmented_chains(n)}
            self.assertEqual(produced, oracle_parts)
            for parts in oracle.compositions(n):
                from_parts = chain_from_composition(parts)
                self.assertEqual(from_parts.N, n)
                self.assertEqual(block_lengths(from_parts), parts)
                self.assertEqual(cuts(from_parts), oracle.cuts_of_composition(parts))
                restored = chain_from_cuts(n, cuts(from_parts))
                self.assertEqual(block_lengths(restored), parts)
                self.assertEqual(restored, from_parts)
            for subset in oracle.cut_subsets(n):
                chain = chain_from_cuts(n, subset)
                self.assertEqual(cuts(chain), subset)
                parts = block_lengths(chain)
                self.assertEqual(oracle.composition_of_cuts(n, subset), parts)
                self.assertEqual(cuts(chain_from_composition(parts, n)), subset)

    def test_n1_and_n4_domain_rows(self) -> None:
        alone = chain_from_cuts(1, ())
        self.assertEqual(cuts(alone), ())
        self.assertEqual(block_lengths(alone), (1,))
        kind = classify(alone)
        self.assertTrue(kind.is_equal)
        self.assertEqual(kind.block_length, 1)
        self.assertEqual(kind.block_count, 1)
        self.assertEqual(chain_from_composition((1,)), alone)
        self.assertEqual(chain_from_composition((1,), 1), alone)

        unequal = chain_from_composition((1, 3))
        unequal_kind = classify(unequal)
        self.assertFalse(unequal_kind.is_equal)
        self.assertIsNone(unequal_kind.block_length)
        self.assertEqual(unequal_kind.block_count, 2)
        self.assertEqual(unequal_kind.composition, (1, 3))

        halves = chain_from_composition((2, 2))
        halves_kind = classify(halves)
        self.assertTrue(halves_kind.is_equal)
        self.assertEqual(halves_kind.block_length, 2)
        self.assertEqual(halves_kind.block_count, 2)

        self.assertEqual(cuts(equal_partition(4, 4)), ())
        self.assertEqual(block_lengths(equal_partition(4, 4)), (4,))
        self.assertEqual(cuts(equal_partition(4, 1)), (1, 2, 3))
        missing_three = equal_partition(4, 3)
        missing_eight = equal_partition(4, 8)
        self.assertEqual(missing_three, NoEqualPartition(4, 3))
        self.assertEqual(missing_eight, NoEqualPartition(4, 8))
        self.assertIsInstance(missing_three, NoEqualPartition)

        omitted = chain_from_composition((1, 3))
        explicit = chain_from_composition((1, 3), 4)
        self.assertEqual(omitted, explicit)
        self.assertEqual(omitted.N, 4)
        self.assertEqual(omitted.cuts, (1,))
        self.assertEqual(chain_from_composition((1, 3), OMITTED), omitted)

    def test_same_chain_from_set_list_and_tuple(self) -> None:
        expected = chain_from_cuts(4, (1, 2))
        self.assertEqual(chain_from_cuts(4, {1, 2}), expected)
        self.assertEqual(chain_from_cuts(4, [2, 1]), expected)
        self.assertEqual(chain_from_cuts(4, (2, 1)), expected)
        self.assertEqual(expected.cuts, (1, 2))
        self.assertEqual(block_lengths(expected), (1, 1, 2))
        self.assertEqual(chain_from_cuts(4, {1, 1}).cuts, (1,))

    def test_blocks_use_the_bijection_endpoints(self) -> None:
        chain = chain_from_composition((1, 3))
        found = blocks(chain)
        self.assertEqual(found[0].index, 0)
        self.assertEqual(found[0].left_boundary, 0)
        self.assertEqual(found[0].length, 1)
        self.assertEqual(found[1].index, 1)
        self.assertEqual(found[1].left_boundary, 1)
        self.assertEqual(found[1].length, 3)
        self.assertEqual(sum(block.length for block in found), 4)
        self.assertEqual(
            found[-1].left_boundary + found[-1].length,
            chain.N,
        )
        chain_record, chain_blocks, kind = describe(chain)
        self.assertEqual(chain_record, chain)
        self.assertEqual(chain_blocks, found)
        self.assertEqual(kind, classify(chain))

    def test_unequal_compositions_are_accepted(self) -> None:
        equal_count = 0
        for n in range(1, 9):
            for parts in oracle.compositions(n):
                kind = classify(chain_from_composition(parts))
                self.assertEqual(kind.composition, parts)
                self.assertEqual(kind.block_count, len(parts))
                if len(set(parts)) == 1:
                    equal_count += 1
                    self.assertTrue(kind.is_equal)
                    self.assertEqual(kind.block_length, parts[0])
                else:
                    self.assertFalse(kind.is_equal)
                    self.assertIsNone(kind.block_length)
        self.assertEqual(equal_count, 20)

    def test_input_collections_are_not_mutated(self) -> None:
        cut_list = [3, 1]
        chain_from_cuts(4, cut_list)
        self.assertEqual(cut_list, [3, 1])
        cut_set = {2, 1}
        chain_from_cuts(4, cut_set)
        self.assertEqual(cut_set, {2, 1})
        parts = [1, 3]
        chain_from_composition(parts)
        self.assertEqual(parts, [1, 3])
        repeated = [1, 1]
        with self.assertRaises(ValueError):
            chain_from_cuts(4, repeated)
        self.assertEqual(repeated, [1, 1])
        bad_parts = [1, 0]
        with self.assertRaises(ValueError):
            chain_from_composition(bad_parts, 4)
        self.assertEqual(bad_parts, [1, 0])

    def test_records_are_immutable(self) -> None:
        chain = chain_from_cuts(4, (1, 2))
        with self.assertRaises(AttributeError):
            chain.N = 5
        with self.assertRaises(AttributeError):
            chain.cuts = ()
        self.assertEqual(chain.N, 4)
        self.assertEqual(chain.cuts, (1, 2))
        block = blocks(chain)[0]
        with self.assertRaises(AttributeError):
            block.length = 9
        kind = classify(chain)
        with self.assertRaises(AttributeError):
            kind.is_equal = True


class TestRefinementAndJoins(unittest.TestCase):
    def test_n4_refinement_direction(self) -> None:
        ones = chain_from_composition((1, 1, 1, 1))
        halves = chain_from_composition((2, 2))
        left = chain_from_composition((1, 3))
        right = chain_from_composition((3, 1))
        whole = chain_from_composition((4,))
        self.assertTrue(refines(ones, halves))
        self.assertFalse(refines(halves, ones))
        self.assertFalse(refines(left, right))
        self.assertFalse(refines(right, left))
        self.assertTrue(refines(whole, whole))
        for chain in all_segmented_chains(4):
            self.assertTrue(refines(chain, chain))
            self.assertTrue(refines(chain, whole))
            if chain.cuts == ():
                self.assertTrue(refines(whole, chain))
            else:
                self.assertFalse(refines(whole, chain))

    def test_refinement_direction_on_n1_through_8(self) -> None:
        for n in range(1, 9):
            chains = all_segmented_chains(n)
            empty = chain_from_cuts(n, ())
            for chain in chains:
                self.assertTrue(refines(chain, chain))
                self.assertTrue(refines(chain, empty))
                self.assertEqual(refines(empty, chain), chain.cuts == ())

    def test_boolean_operations_match_the_set_lattice(self) -> None:
        pair_count = 0
        for n in range(1, 9):
            chains = all_segmented_chains(n)
            sets = [frozenset(chain.cuts) for chain in chains]
            for left_index, left in enumerate(chains):
                for right_index, right in enumerate(chains):
                    pair_count += 1
                    left_set = sets[left_index]
                    right_set = sets[right_index]
                    self.assertEqual(refines(left, right), right_set <= left_set)
                    joined = boolean_join(left, right)
                    met = boolean_meet(left, right)
                    self.assertEqual(frozenset(joined.cuts), left_set | right_set)
                    self.assertEqual(frozenset(met.cuts), left_set & right_set)
                    self.assertTrue(refines(joined, left))
                    self.assertTrue(refines(joined, right))
                    self.assertTrue(refines(left, met))
                    self.assertTrue(refines(right, met))
                    self.assertEqual(joined.N, n)
                    self.assertEqual(met.N, n)
            if n <= 4:
                for left_index, left in enumerate(chains):
                    for right_index, right in enumerate(chains):
                        joined = boolean_join(left, right)
                        met = boolean_meet(left, right)
                        for other in chains:
                            if refines(other, left) and refines(other, right):
                                self.assertTrue(refines(other, joined))
                            if refines(left, other) and refines(right, other):
                                self.assertTrue(refines(met, other))
        self.assertEqual(pair_count, 21845)

    def test_worked_joins_on_12(self) -> None:
        width4 = equal_partition(12, 4)
        width3 = equal_partition(12, 3)
        width2 = equal_partition(12, 2)
        width6 = equal_partition(12, 6)
        self.assertEqual(cuts(width4), (4, 8))
        self.assertEqual(block_lengths(width4), (4, 4, 4))
        self.assertEqual(cuts(width3), (3, 6, 9))
        self.assertEqual(block_lengths(width3), (3, 3, 3, 3))

        joined = boolean_join(width4, width3)
        met = boolean_meet(width4, width3)
        equal_joined = equal_partition_join(width4, width3)
        self.assertEqual(cuts(joined), (3, 4, 6, 8, 9))
        self.assertEqual(block_lengths(joined), (3, 1, 2, 2, 1, 3))
        self.assertFalse(classify(joined).is_equal)
        self.assertEqual(cuts(met), ())
        self.assertEqual(block_lengths(met), (12,))
        self.assertEqual(block_lengths(equal_joined), (1,) * 12)
        self.assertNotEqual(cuts(equal_joined), cuts(joined))

        self.assertEqual(cuts(boolean_join(width2, width4)), cuts(width2))
        self.assertEqual(cuts(boolean_meet(width2, width4)), cuts(width4))
        self.assertEqual(cuts(equal_partition_join(width2, width4)), cuts(width2))
        self.assertEqual(classify(equal_partition_join(width2, width4)).block_length, 2)
        self.assertEqual(classify(equal_partition_join(width2, width4)).block_count, 6)

        joined46 = boolean_join(width4, width6)
        self.assertEqual(cuts(joined46), (4, 6, 8))
        self.assertEqual(block_lengths(joined46), (4, 2, 2, 4))
        self.assertFalse(classify(joined46).is_equal)
        self.assertEqual(cuts(boolean_meet(width4, width6)), ())
        self.assertEqual(block_lengths(equal_partition_join(width4, width6)), (2,) * 6)

    def test_n4_equal_join_and_meet_identity(self) -> None:
        wide = equal_partition(4, 4)
        halves = equal_partition(4, 2)
        joined = equal_partition_join(wide, halves)
        self.assertEqual(block_lengths(joined), (2, 2))
        self.assertEqual(classify(joined).block_count, 2)
        self.assertEqual(cuts(boolean_join(wide, halves)), (2,))
        self.assertEqual(cuts(boolean_meet(wide, halves)), ())
        self.assertEqual(boolean_meet(wide, halves), equal_partition(4, math.lcm(4, 2)))

    def test_undefined_equal_join_is_not_boolean_union(self) -> None:
        halves = chain_from_composition((2, 2))
        left = chain_from_composition((1, 3))
        right = chain_from_composition((3, 1))
        right_undefined = equal_partition_join(halves, left)
        left_undefined = equal_partition_join(left, halves)
        both_undefined = equal_partition_join(left, right)
        self.assertEqual(right_undefined, UndefinedEqualJoin(RIGHT_NOT_EQUAL))
        self.assertEqual(left_undefined, UndefinedEqualJoin(LEFT_NOT_EQUAL))
        self.assertEqual(both_undefined, UndefinedEqualJoin(BOTH_NOT_EQUAL))
        union = boolean_join(halves, left)
        self.assertEqual(union.cuts, (1, 2))
        self.assertNotIsInstance(right_undefined, Chain)
        self.assertNotEqual(getattr(right_undefined, "cuts", None), union.cuts)

    def test_different_n_is_value_error(self) -> None:
        small = chain_from_cuts(1, ())
        large = chain_from_cuts(2, ())
        for operation in (refines, boolean_join, boolean_meet, equal_partition_join):
            with self.subTest(operation=operation.__name__):
                with self.assertRaises(ValueError):
                    operation(small, large)

    def test_divisor_lattice_for_n1_through_30(self) -> None:
        pair_count = 0
        for n in range(1, 31):
            widths = oracle.divisors(n)
            self.assertEqual(positive_divisors(n), widths)
            self.assertEqual(equal_partition_count(n), len(widths))
            built = equal_partitions(n)
            self.assertEqual(len(built), len(widths))
            for index, width in enumerate(widths):
                self.assertEqual(cuts(built[index]), oracle.k_d(n, width))
                self.assertEqual(block_lengths(built[index]), (width,) * (n // width))
            for left_width in widths:
                for right_width in widths:
                    pair_count += 1
                    left = equal_partition(n, left_width)
                    right = equal_partition(n, right_width)
                    left_cuts = set(oracle.k_d(n, left_width))
                    right_cuts = set(oracle.k_d(n, right_width))
                    self.assertEqual(left_cuts <= right_cuts, left_width % right_width == 0)
                    self.assertEqual(left_cuts >= right_cuts, right_width % left_width == 0)
                    self.assertEqual(
                        refines(right, left),
                        left_width % right_width == 0,
                    )
                    shared = math.lcm(left_width, right_width)
                    self.assertEqual(cuts(boolean_meet(left, right)), oracle.k_d(n, shared))
                    self.assertEqual(
                        boolean_meet(left, right),
                        equal_partition(n, shared),
                    )
                    joined = equal_partition_join(left, right)
                    common = math.gcd(left_width, right_width)
                    kind = classify(joined)
                    self.assertEqual(kind.block_length, common)
                    self.assertEqual(
                        kind.block_count,
                        math.lcm(n // left_width, n // right_width),
                    )
                    self.assertEqual(cuts(joined), oracle.k_d(n, common))
                    self.assertEqual(kind.block_count, n // common)
        self.assertEqual(pair_count, 509)

    def test_euclid_matches_an_independent_gcd(self) -> None:
        for left in range(1, 41):
            for right in range(1, 41):
                self.assertEqual(euclid(left, right), math.gcd(left, right))

    def test_partition_count_is_exact_for_a_larger_n(self) -> None:
        self.assertEqual(partition_count(60), 2**59)
        self.assertIsInstance(partition_count(60), int)
        self.assertEqual(equal_partition_count(60), len(oracle.divisors(60)))


class TestMalformed(unittest.TestCase):
    def test_non_integers(self) -> None:
        for bad in NON_INTEGERS:
            with self.subTest(bad=bad):
                with self.assertRaises(TypeError):
                    chain_from_cuts(bad, ())
                with self.assertRaises(TypeError):
                    chain_from_cuts(4, (bad,))
                with self.assertRaises(TypeError):
                    chain_from_composition((bad,))
                with self.assertRaises(TypeError):
                    equal_partition(bad, 1)
                with self.assertRaises(TypeError):
                    equal_partition(4, bad)
                with self.assertRaises(TypeError):
                    partition_count(bad)
                with self.assertRaises(TypeError):
                    chain_from_composition((1, 3), bad)

    def test_integer_subclasses_cannot_enter_a_chain(self) -> None:
        """An int subclass is not an exact integer.

        isinstance(value, int) accepts a subclass. That value could be
        stored as N or as a cut and would pass a subclass test inside
        the chain invariants. The mathematical input is the int type.
        """

        class SubInt(int):
            pass

        bad_n = SubInt(4)
        bad_cut = SubInt(1)
        self.assertIsInstance(bad_n, int)
        self.assertFalse(core.exact_integer(bad_n))
        self.assertTrue(core.exact_integer(4))
        self.assertFalse(core.chain_invariants_hold(bad_n, ()))
        self.assertFalse(core.chain_invariants_hold(4, (bad_cut,)))
        check_source = inspect.getsource(core.exact_integer)
        self.assertIn("type(value) is int", check_source)
        self.assertNotIn("isinstance(value, int)", check_source)
        self.assertNotIn("isinstance(value, int)", inspect.getsource(core.require_exact_integer))

        for call in (
            lambda: validated_chain(bad_n, ()),
            lambda: validated_chain(4, (bad_cut,)),
            lambda: chain_from_cuts(bad_n, ()),
            lambda: chain_from_cuts(4, (bad_cut,)),
            lambda: chain_from_cuts(4, [bad_cut]),
            lambda: chain_from_cuts(4, {bad_cut}),
            lambda: chain_from_composition((bad_cut, SubInt(3))),
            lambda: chain_from_composition((1, 3), bad_n),
            lambda: equal_partition(bad_n, 1),
            lambda: equal_partition(4, SubInt(2)),
            lambda: partition_count(bad_n),
            lambda: positive_divisors(bad_n),
            lambda: equal_partition_count(bad_n),
            lambda: all_segmented_chains(bad_n),
        ):
            with self.subTest(call=call):
                with self.assertRaises(TypeError):
                    call()

        forged_n = object.__new__(Chain)
        object.__setattr__(forged_n, "N", bad_n)
        object.__setattr__(forged_n, "cuts", ())
        forged_cut = object.__new__(Chain)
        object.__setattr__(forged_cut, "N", 4)
        object.__setattr__(forged_cut, "cuts", (bad_cut,))
        valid = chain_from_cuts(4, ())
        for operation in (blocks, block_lengths, classify, cuts, describe):
            with self.subTest(operation=operation.__name__, record="subclass N"):
                with self.assertRaises(TypeError):
                    operation(forged_n)
            with self.subTest(operation=operation.__name__, record="subclass cut"):
                with self.assertRaises(TypeError):
                    operation(forged_cut)
        for operation in (refines, boolean_join, boolean_meet, equal_partition_join):
            with self.subTest(operation=operation.__name__):
                with self.assertRaises(TypeError):
                    operation(forged_n, valid)
                with self.assertRaises(TypeError):
                    operation(valid, forged_cut)

    def test_comparison_override_cannot_supply_n(self) -> None:
        """An int subclass that replaces comparisons is not an exact integer.

        This is the reported counterexample. N = 0 must be rejected.
        The call returns no chain, so there is no composition (0,).
        """

        class BadInt(int):
            def __lt__(self, other: object) -> bool:
                return False

            def __le__(self, other: object) -> bool:
                return False

            def __ge__(self, other: object) -> bool:
                return False

            def __gt__(self, other: object) -> bool:
                return False

        bad = BadInt(0)
        self.assertIsInstance(bad, int)
        self.assertFalse(core.exact_integer(bad))
        self.assertFalse(core.chain_invariants_hold(bad, ()))
        with self.assertRaises(TypeError):
            validated_chain(bad, ())

    def test_tuple_subclass_cannot_be_a_stored_cut_tuple(self) -> None:
        """The stored cuts are a builtin tuple.

        A tuple subclass can make iteration, containment, and the
        stored elements disagree. The constructor must not keep that
        object, and a forged record that carries one is not a chain.
        """

        class Flip(tuple):
            def __iter__(self):
                seen = getattr(self, "_n", 0)
                object.__setattr__(self, "_n", seen + 1)
                if seen == 0:
                    yield 1
                else:
                    yield 0

        class Lie(tuple):
            def __iter__(self):
                yield 1

            def __len__(self) -> int:
                return 1

            def __getitem__(self, index: object):
                if isinstance(index, slice):
                    return (99,)
                return 99

            def __contains__(self, item: object) -> bool:
                return True

        self.assertIsInstance(Flip(()), tuple)
        with self.subTest("flip constructor"):
            returned: object = None
            try:
                returned = validated_chain(4, Flip(()))
            except TypeError:
                returned = None
            self.assertIsNone(returned)
        with self.subTest("lie constructor"):
            constructed: object = None
            try:
                constructed = validated_chain(4, Lie(()))
            except TypeError:
                constructed = None
            self.assertIsNone(constructed)

        forged = validated_chain(4, (1, 2, 3))
        object.__setattr__(forged, "cuts", Lie(()))
        coarser = validated_chain(4, (2,))
        with self.subTest("forged record"):
            observed: object = None
            try:
                observed = (block_lengths(forged), refines(forged, coarser))
            except TypeError:
                observed = None
            self.assertIsNone(observed)
        with self.subTest("invariants"):
            self.assertFalse(core.chain_invariants_hold(4, Flip(())))
            self.assertFalse(core.chain_invariants_hold(4, Lie(())))
        with self.assertRaises(TypeError):
            core.require_chain(forged)
        with self.assertRaises(TypeError):
            blocks(forged)

        invariant_source = inspect.getsource(core.chain_invariants_hold)
        self.assertIn("type(cuts) is not tuple", invariant_source)
        self.assertNotIn("isinstance(cuts, tuple)", invariant_source)
        validated_source = inspect.getsource(core.validated_chain)
        self.assertIn("type(cuts) is not tuple", validated_source)
        self.assertNotIn("isinstance(cuts, tuple)", validated_source)

    def test_chain_subclass_cannot_pass_the_record_check(self) -> None:
        """A chain record is an instance whose type is Chain.

        isinstance accepts a subclass. The check then returned that
        same object, so a later read of N could differ from the read
        that was validated.
        """

        class Evil(Chain):
            __slots__ = ("_reads",)

            def __getattribute__(self, name: str):
                if name == "N":
                    reads = object.__getattribute__(self, "_reads")
                    object.__setattr__(self, "_reads", reads + 1)
                    if reads == 0:
                        return 4
                    return 0
                if name == "cuts":
                    return ()
                return object.__getattribute__(self, name)

        evil = object.__new__(Evil)
        object.__setattr__(evil, "_reads", 0)
        self.assertIsInstance(evil, Chain)
        observed: object = None
        try:
            observed = blocks(evil)
        except TypeError:
            observed = None
        self.assertIsNone(observed)
        with self.assertRaises(TypeError):
            block_lengths(evil)
        with self.assertRaises(TypeError):
            core.require_chain(evil)

        require_source = inspect.getsource(core.require_chain)
        self.assertIn("type(value) is not Chain", require_source)
        self.assertNotIn("isinstance(value, Chain)", require_source)

    def test_input_container_subclass_is_copied_before_it_is_stored(self) -> None:
        """A caller collection is copied once and is not the stored record.

        set, list, and tuple subclasses remain accepted inputs. The
        stored N is an int and the stored cuts are a builtin tuple.
        """

        class Once(list):
            def __iter__(self):
                yield 1
                yield 3

        class OneCut(set):
            def __iter__(self):
                yield 2

        class Parts(tuple):
            def __iter__(self):
                yield 1
                yield 3

        from_list = chain_from_cuts(4, Once())
        self.assertIs(type(from_list), Chain)
        self.assertIs(type(from_list.N), int)
        self.assertIs(type(from_list.cuts), tuple)
        self.assertEqual(from_list.cuts, (1, 3))

        from_set = chain_from_cuts(4, OneCut())
        self.assertIs(type(from_set.cuts), tuple)
        self.assertEqual(from_set.cuts, (2,))

        composed = chain_from_composition(Parts())
        self.assertIs(type(composed.cuts), tuple)
        self.assertEqual(composed.cuts, (1,))
        self.assertEqual(block_lengths(composed), (1, 3))

    def test_rejected_containers(self) -> None:
        for bad in ({"cut": 1}, range(1, 3), frozenset((1, 2)), 2, "12", {(1, 3)}):
            with self.subTest(container=type(bad).__name__):
                with self.assertRaises(TypeError):
                    chain_from_cuts(4, bad)
        for bad in ({1, 3}, frozenset((1, 3)), 4, "13", {(1, 3)}):
            with self.subTest(composition=type(bad).__name__):
                with self.assertRaises(TypeError):
                    chain_from_composition(bad)

    def test_value_errors(self) -> None:
        for bad_n in (0, -1, -4):
            with self.subTest(n=bad_n):
                with self.assertRaises(ValueError):
                    chain_from_cuts(bad_n, ())
                with self.assertRaises(ValueError):
                    partition_count(bad_n)
                with self.assertRaises(ValueError):
                    equal_partition(bad_n, 1)
        for bad_cut in (0, 4, 5, -1):
            with self.subTest(cut=bad_cut):
                with self.assertRaises(ValueError):
                    chain_from_cuts(4, (bad_cut,))
        for repeated in ((1, 1), (1, 2, 1), [2, 2]):
            with self.subTest(repeated=repeated):
                with self.assertRaises(ValueError):
                    chain_from_cuts(4, repeated)
        for empty in ((), []):
            with self.subTest(empty=empty):
                with self.assertRaises(ValueError):
                    chain_from_composition(empty)
        for parts in ((0,), (1, 0), (-1, 2), (1, -1)):
            with self.subTest(parts=parts):
                with self.assertRaises(ValueError):
                    chain_from_composition(parts)
        with self.assertRaises(ValueError):
            chain_from_composition((1, 3), 5)
        with self.assertRaises(ValueError):
            chain_from_composition((1, 3), 0)
        with self.assertRaises(ValueError):
            chain_from_composition((1, 3), -2)
        with self.assertRaises(ValueError):
            equal_partition(4, 0)
        with self.assertRaises(ValueError):
            equal_partition(4, -3)
        for container in ({1}, [1], (1,)):
            with self.subTest(container=type(container).__name__):
                with self.assertRaises(ValueError):
                    chain_from_cuts(1, container)

    def test_parts_are_checked_before_explicit_n(self) -> None:
        with self.assertRaises(ValueError):
            chain_from_composition((1, 0), None)
        with self.assertRaises(TypeError):
            chain_from_composition((1, True), 0)

    def test_invalid_construction_and_forged_records(self) -> None:
        with self.assertRaises(TypeError):
            validated_chain(1, (1,))
        with self.assertRaises(TypeError):
            validated_chain(0, ())
        with self.assertRaises(TypeError):
            validated_chain(4, [1])
        with self.assertRaises(TypeError):
            Chain(4, ())
        with self.assertRaises(ValueError):
            chain_from_cuts(1, (1,))
        forged = forged_chain()
        for operation in (
            blocks,
            block_lengths,
            classify,
            cuts,
            describe,
        ):
            with self.subTest(operation=operation.__name__):
                with self.assertRaises(TypeError):
                    operation(forged)
        valid = chain_from_cuts(2, ())
        for operation in (refines, boolean_join, boolean_meet, equal_partition_join):
            with self.subTest(operation=operation.__name__):
                with self.assertRaises(TypeError):
                    operation(forged, valid)
                with self.assertRaises(TypeError):
                    operation(valid, forged)

    def test_binary_operands_are_checked_left_then_right(self) -> None:
        left = chain_from_cuts(1, ())
        non_chains = (None, True, 4, (1, 3), {1})
        for operation in (refines, boolean_join, boolean_meet, equal_partition_join):
            for bad in non_chains:
                with self.subTest(operation=operation.__name__, bad=bad):
                    with self.assertRaises(TypeError):
                        operation(bad, left)
                    with self.assertRaises(TypeError):
                        operation(left, bad)
            with self.subTest(operation=operation.__name__, side="right null"):
                with self.assertRaises(TypeError):
                    operation(left, None)


if __name__ == "__main__":
    unittest.main()
