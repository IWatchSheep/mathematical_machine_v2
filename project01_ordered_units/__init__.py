"""PROJECT-01 ordered units.

Mathematical core for segmented chains. Interface version 1 of this
repository. The approved design in design/ is the contract. This
package adds no mathematical behavior beyond that design.

No command-line program and no shared infrastructure live here.
"""

from project01_ordered_units.core import (
    BOTH_NOT_EQUAL,
    INTERFACE_VERSION,
    LEFT_NOT_EQUAL,
    OMITTED,
    RIGHT_NOT_EQUAL,
    Block,
    Chain,
    Classification,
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
    partition_count,
    positive_divisors,
    refines,
    validated_chain,
)

__all__ = (
    "BOTH_NOT_EQUAL",
    "INTERFACE_VERSION",
    "LEFT_NOT_EQUAL",
    "OMITTED",
    "RIGHT_NOT_EQUAL",
    "Block",
    "Chain",
    "Classification",
    "NoEqualPartition",
    "UndefinedEqualJoin",
    "all_segmented_chains",
    "block_lengths",
    "blocks",
    "boolean_join",
    "boolean_meet",
    "chain_from_composition",
    "chain_from_cuts",
    "classify",
    "cuts",
    "describe",
    "equal_partition",
    "equal_partition_count",
    "equal_partition_join",
    "equal_partitions",
    "partition_count",
    "positive_divisors",
    "refines",
    "validated_chain",
)
