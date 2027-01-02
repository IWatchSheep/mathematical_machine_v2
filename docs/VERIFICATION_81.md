# Version 1.0.0: the last corrections and the additional native evidence

**Status, 2027-01-01: provisional. Not accepted, not published, no tag.** The Author approved Assignment 81 and the amendment [`AM-80-01`](AMENDMENTS_81.md). This document continues [`RELEASE_80.md`](RELEASE_80.md), which has the commits and the programs. **No program was built again, and no file that a program contains was changed.** PROJECT-10 is not complete.

## 1. The finding D80-01

`master_example/raw.py` checks kept evidence. It is a helper and in no program. Two damaged manifests got past it: a digest that was a list ended it with a traceback, and `false, false, 1` in place of `0, 0, true` was taken as right, because Python says that false equals 0.

| Now | |
|---|---|
| Exits | an integer, in a manifest and in a process row. `false`, `0.0`, and `"0"` are not |
| `passed` | true or false, and only true is a success |
| Digests | 64 lowercase hexadecimal digits, for request, answer, and program |
| Cases | each name once |
| The published record | compared with the manifest by value **and** type. Ledger numbers and the seven checks of an edge too |
| Numbers | NaN, infinity, and a number too large to be finite are refused with a reason |

The 37 older sets give the same answers as before, the known failed one too. The checker still authenticates nothing. It compares the mathematics of a machine run through `expected.py`, which was not changed and compares by value only.

## 2. Ten more native launches

Started once each, in this order, with the exact requests of ChatGPT's review package and the programs 1.0.0. Record: `master_example/evidence/direct_g1_supplement.json`. Expectations: ChatGPT's, calculated apart from the programs.

| | Program | Case | Result |
|---|---|---|---|
| 1 | PROJECT-02 | P02.E1: the group indices of a row have a gap | refused, exit 2 |
| 2 | PROJECT-04 | P04.E1: the piece starts at 1/4 | refused, exit 2 |
| 3 | PROJECT-04 | P04.E1: the finish is 41/4 | refused, exit 2 |
| 4 | PROJECT-04 | P04.E1: a sound ends after the piece | refused, exit 2 |
| 5 | PROJECT-04 | P04.E1: the piece ends where it starts | refused, exit 2 |
| 6 | PROJECT-04 | P04.N1: no terminal end | `absent`, no count, finish at 20 |
| 7 | PROJECT-04 | P04.N5: the terminal ends at 14, the piece at 13 | `outside-piece`, no count, finish at 20 |
| 8 | PROJECT-05 | M-D4: (1, 2, 3) | concave and mixed; every sample, knot, and second difference as expected |
| 9 | PROJECT-08 | M-G4: (1, 1, 1, 1, 1, 1) | affine, not a training match |
| 10 | PROJECT-08 | N-10: a valence, but the journey did not arrive | refused, exit 2 |

## 3. What the native evidence covers now

- [`NAMED_VALUES_81.csv`](NAMED_VALUES_81.csv): all 57 named values and negative results of README §F.5.2, §F.5.3, and §G.8, in 79 comparisons. Four of them are consequences that follow from printed values, and are marked *derived*.
- [`EVIDENCE_LINKS_81.csv`](EVIDENCE_LINKS_81.csv), the successor of `EVIDENCE_LINKS_80.csv`, which stays: of 154 IDs, 73 are compared directly, 81 are indirect, and none rests on tests only.
- Corrected links: the case "points not increasing" belongs to P02.E2, not to P02.E1. M-D2 and M-D3 had native results that were not linked. M-G4 was linked to N-9, which is another composition.

An error ID often has several forms, and only the named form was seen natively. The other forms are tested in the source. 81 indirect links are not direct comparisons.

**One form is not shown natively.** §F.5.3 asks for a float coordinate, and the native case has one, as the *end* of a sound. The table of §G.8 words it as the *start*. The source refuses that too, at `/payload/sounds/0/start`. Its launch was not among the ten that were authorized, so it was not made. It is in the plan for checkpoint A.

## 4. README §F.8

| Criterion | State | Missing |
|---|---|---|
| 1, 1a ten accepted and published components, frozen programs | **Open** | ChatGPT's check of this correction, the Author's decision for each component, publication, freezing |
| 2 interfaces | reviewed by ChatGPT in Assignment 80 | confirmation with the acceptance |
| 3 checkpoints A to F | **Open** | section 5, after publication |
| 4 every named value and negative result | reproduced natively, see section 3 | ChatGPT's check |
| 5 repeated tests on two environments | met for the source of Assignment 80, Windows and Linux with equal fingerprints | the same once more for the corrected helper |
| 6, 7, 8, 9 assumptions, limits, no empirical and no Riemann claim, scope | confirmed by ChatGPT in Assignment 80 | |

**Completing the abstract machine is not completing an audio, visual, or storytelling system.**

## 5. Plan for the formal checkpoints

**A plan, not evidence, and not authorized.** [`CHECKPOINT_PLAN_81.csv`](CHECKPOINT_PLAN_81.csv) lists every request with its digest and its expected exit. The programs are those of `RELEASE_80.md` section 2 and the accepted `project01.exe`, each checked against its manifest before and after. The values are those of `NAMED_VALUES_81.csv`. Nothing is started before the acceptance, the publication, and a separate authorization.

| Checkpoint | New direct launches | With every earlier checkpoint again |
|---|---|---|
| A, after PROJECT-02 | 10 | 10 |
| B, after PROJECT-04 | 24 | 34 |
| C, after PROJECT-06 | 17 | 51 |
| D, after PROJECT-08 | 26 | 77 |
| E, after PROJECT-09 | 6 | 83 |
| F, after PROJECT-10 | seven sets through `project10.exe` and 16 single calls of it | 83, and 30 starts of `project10.exe`, which starts 173 component programs, two of them `project01.exe` |

At most 541 starts: 338 direct ones, 30 of `project10.exe`, and 173 by it. The complete tests run again at each checkpoint. A discrepancy stops the sequence, §F.7; no launch is repeated to get another answer.

## 6. Next

1. ChatGPT checks this state and repeats the tests on Linux.
2. The Author decides about each of the nine components, and about one review for A to F.
3. With the Author's authorization: the fifth commit, one normal push of `main`, and a check from a fresh copy.
4. Whether the programs are published as files, and a tag, is a decision of its own.
5. With a separate authorization: checkpoints A to F, their review, and the Author's decision about §F.8.
6. With a separate authorization: a backup of the final state in a new folder on the `BACKUPS` USB disk.

The limits of `RELEASE_80.md` section 8 stay open as they are: O78-01, O73-01, L6, L11, PROJECT-01 for n = 1, 4, 6, and 12, and one backup device.
