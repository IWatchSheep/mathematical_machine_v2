# The full machine — consistency

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

| README point | Here | Finding |
|---|---|---|
| §G.6 edges I-01 to I-21 | `rules/edges.txt` | agree. A test compares the copied columns with a list read from §G.6 by hand |
| I-15, episode and phases of PROJECT-07 | two consumers: PROJECT-09 `project` and `losses` | agree. §G.5.9 C needs rows of several producers for its full objects, so I-17 to I-19 and I-21 go to `losses` |
| `correspond` of PROJECT-09 | I-20 the counts of PROJECT-01, I-13 the census of PROJECT-05, I-14 the arithmetic of PROJECT-06 | agree. Before Assignment 78 this table wrongly named I-15 here; the code was right. PROJECT-09 authenticates nothing; the report's checks X.V1 to X.V3 of these three edges are what ties its rows to published results (D78-01, L9) |
| X.V3, every routed cell | `recheck.py`, by another way than the router | **corrected** in Assignment 78 (D77-04): literals and joined cells were not compared |
| paths | `places.py` on the accepted `machine_runner.paths` | **corrected** in Assignment 78 (D77-05). What remains: another process could exchange a folder between the check and the write (L11) |
| `Contribution.checks_passed` | the number of passed checks of each source, the fixture included | **addition** of Assignment 78: the fixture has no EdgeCheck row in §G.5.10 |
| I-16 | the report itself | agree |
| I-21, `Row1` with width and offset | copied from PROJECT-04 | agrees with §G.6; §G.5.4 does not list the two columns |
| §G.5.10 optional edges | `optional` on an edge line | agree |
| fixture M says n = 6 for `correspond` | `Setting.correspond_n` | agree. PROJECT-01's accepted program takes n = 1, 4, 6, 12 only, so other n are refused when planning. **Author's decision** whether to extend it |
| `correspond` with a terminal count that is not valid | routing-error | **interpretation**: `correspond_n` is supplied for a terminal that does not exist. This is a wrong fixture, not a mathematical absence |
| §G.5.10 B statuses | `complete`, `complete-with-nonexistence`, `incomplete` | agree |
| writer kind of an assembled request | `fixture` | **limitation L6**. The accepted sorter has the kind `edge` only for one pinned edge and one producer; an assembled request has several. The real sources are in the contribution rows and in `sources` |
| FixturePair, `requires_fixture`, `from_fixture`, `input_sha256`, `output_sha256` | tables of P10 | **additions**, so that two fixtures can meet in PROJECT-09 and a report row names its two documents |
| two-program rule of §F.2.3, VERIFY edges | tests, not runtime calls | agree |
| E-D.5 producer header | `P10`, 1.0.0, provisional | follows the Author's option A for the published coordinator, whose report still has none |
