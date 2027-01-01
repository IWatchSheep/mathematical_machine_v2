# Native equal-partitions, refine, and join-meet: expected results

The tables were derived by hand from the definitions before the program was asked. The exact bytes, sizes, and digests are in `data/IDENTITIES.txt`. Three things agree on them: the derivation, an enumeration in `Mathematics`, and the PROJECT-01 source program (`review/SOURCE_67.txt`). The accepted executable is asked in Assignment 69.

**equal_n6.** d = 1: cuts {1,2,3,4,5}, composition (1,1,1,1,1,1). d = 2: {2,4}, (2,2,2). d = 3: {3}, (3,3). d = 6: ∅, (6). 6 + 3 + 2 + 1 = 12 blocks. No absences.

**equal_n4_d3.** 3 does not divide 4. Blocks of 3 would end at 3 and 6, and 6 is not 4.

**refine_n4.** {2} ⊆ {1,2,3}, so `a_refines_b` is true. {1,2,3} is not a subset of {2}, so `b_refines_a` is false.

**joinmeet_n12.** {4,8} ∪ {3,6,9} = {3,4,6,8,9}. {4,8} ∩ {3,6,9} = ∅, one block of 12.

| Situation | Answer | Processes | Entries |
|---|---|---|---|
| Complete plan (E02, F02, J02) | `incomplete`: 1 completed, 10 not-run | 1 | 2 |
| Restricted plan (E03, F03, J03) | `complete`, one stage. Not a complete machine | 1 | 2 |
| Wrong value in a table | `failed`, `<command> <table> mismatch` | 1 | 1 |
| Same tables, other bytes | `failed`, `output witness mismatch` | 1 | 1 |
| Exit 1, 2, or another, timeout, no output | `failed` | 1 | 1 |
| Another request, container, or case | refusal | 0 | 0 |
| Store of another case | refusal | 0 | unchanged |

An `incomplete` complete-plan run is right: ten positions are not integrated in that run.
