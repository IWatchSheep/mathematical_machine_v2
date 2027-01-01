# Version 1.0.0 of PROJECT-02 to PROJECT-10, prepared for the final review

**Status, 2027-01-01: provisional. Not accepted by ChatGPT or by the Author, not published, no tag.** The Author accepted ChatGPT's review of Assignment 79 and authorized this preparation as Assignment 80. Three local commits exist, and a fourth holds this document and the evidence. Nothing was pushed. Nothing here changes the accepted parts: PROJECT-01 and its program, the exchange, the runner, the sorter, and the coordinator with PROJECT-01.

The parts, folders, and commands are those of [`CANDIDATE_77.md`](CANDIDATE_77.md). The approved amendments are in [`AMENDMENTS_79.md`](AMENDMENTS_79.md).

## 1. The commits

| Commit | Content | ID | OD-23-2 identity, SHA-256 of the raw commit object |
|---|---|---|---|
| candidate checkpoint | the reviewed candidate 0.3.0, 303 files, unchanged | `6249c75a00449809ab182c1f3fcc85f6d4a80a78` | `04bf0120a65e9abf4d09cf7ed7c364391d9f3e072da7dcd5ee00c2611bef34be` |
| release preparation | version 1.0.0, build recipe, corrections R79-01 to R79-03, tests, design texts | `787958b954e2736ca9a9e3817de21c45e539738b` | `bc447e245402fcfc1eb187a45cab9070c609286fd3e69ed2407800f8d78a1e97` |
| pins | only the manifest digests of the eight programs | `f9b1764134102df2745db9edf38c01df3827ed72` | `914056c0343d939396d359764867bf7af14eb8532af6435161d2c79f2dfe6728` |

The parent of the first is the published commit `9a660fea1c627eb8403b9cc99a68aa26ce2bc0ce`.

## 2. The programs

PROJECT-02 to PROJECT-09 were built from a fresh checkout of *release preparation*, and PROJECT-10 from a fresh checkout of *pins*. They were **not** built from one and the same commit. The pins commit changes two files, and no file that the eight programs contain. PROJECT-01 was not built again; its accepted program is used.

| Project | SHA-256 of the program | SHA-256 of `manifest.json` | Built from |
|---|---|---|---|
| PROJECT-02 | `2c053efa679873d0ed10a919abd96de1448131647c5f793d356bb0d2de62c082` | `674a84883c13f2970a891a583e598df18645ac94e5d8a768cce450287c749cfd` | `release preparation` |
| PROJECT-03 | `dcfd2ab88d4bd5c1b99f4be76d53c50690bad83d079202f5dd2494f789c5de51` | `fa1ca312419949a9a7ed29b0f72a093eb75efd975bbe97bae5d9a30c1aa8cb38` | `release preparation` |
| PROJECT-04 | `51963b968a5a846ca6ab89338a7b90f8f729d21e024ec0b82e0ef0144adf958e` | `39a7e6977ef71c012adb31fafed85b7ef4141f26f0f2ba2bdf2e0d644a298d19` | `release preparation` |
| PROJECT-05 | `553c74e87ab3da90e69849fc68d7b8c2bbd7be41059aebb5334f31a3bb2926f9` | `a7b51cb73e35a1e8c6c23a7e2e3b31e1c3b0e632a7442cd51d72a3bfc51424cc` | `release preparation` |
| PROJECT-06 | `e44a8158d79d2c7b4806c1de4b02cd9b574ad642f852c1ff60f923181c915e47` | `37299869ec89984342c5163b433ff99e142942d6c1851c21cc90ac5bd13057d9` | `release preparation` |
| PROJECT-07 | `5c814a30a3ffd4f01ad08397951fdbce3bf65ca05e0c36b9a933e6502ae7619a` | `50453d6731d08e2f0029325283833f13dd81fc745322c79f5f9c60ca5fa76b09` | `release preparation` |
| PROJECT-08 | `837c570787d07aab8c7d9c271669e9520b814693a1248f0aa62d96d7b1bc50d4` | `a51e9866523f5691342a4aa125ae730f0f6e7b92f6c612a31347129f9934dc51` | `release preparation` |
| PROJECT-09 | `648b28b156f75ee3e716408531dfdf2174f129b31c2dfcc19358de6a149ebf2e` | `d95ded9fbf3d3c17c787b8e8efd2130ece0d0ac9fbd7f98fee3eade19e650c9d` | `release preparation` |
| PROJECT-10 | `4241be2553f31b77db95efb71ae93a7f1d7da62b562661f8e47e8b9a311a08eb` | `e6af24ee5190b88bb33afe14641fd0d6bc018439dae33e908431dc678680b59f` | `pins` |

Each program was built a second time from a second fresh checkout in another folder. Every file, the manifest included, was the same byte for byte. Fixed: `PYTHONHASHSEED=1`, `SOURCE_DATE_EPOCH=1798761600`, CPython 3.15.2, and the wheels of `project01_ordered_units/packaging/requirements-packaging.lock`. The recipe is [`../packaging_candidates/build.py`](../packaging_candidates/build.py). Both builds were made on one computer.

## 3. What was corrected

| Finding of ChatGPT | Correction |
|---|---|
| R79-01: the manifest had no Git commit, and a 40-digit commit ID does not fit the accepted runner | the recipe builds only from a clean checkout, byte for byte the commit, and writes the SHA-256 of the raw commit object, as OD-23-2 asks. It first checks that the SHA-1 of the same bytes is the commit ID. The runner is not changed |
| R79-02: the checker of kept evidence stopped on malformed shapes | every malformed report, record, or manifest gives named problems. The checker authenticates nothing |
| R79-03: no test for squarefree against the square factors | `test_r79_03_squarefree_against_the_square_factors`; the mutant that removes the check is now noticed. The mathematics is not changed |

Also changed: limitation L7 of every report says "a completed run is not an acceptance of this program under README F.8" without the word candidate; the traceability table now measures its links; the tests of the recipe are new.

## 4. Evidence

- Seven fixture sets through `project10.exe`: 173 launches, 217 comparisons, 0 differences. 50 direct cases, 0 failed. Records `native_f1_*` and `direct_f1_*` in [`../master_example/evidence/`](../master_example/evidence/)
- Compared with version 0.3.0, cell by cell: 426 documents, 155,623 cells. Only version numbers, run ids, digests, and the sentence of L7 differ
- Checkpoints A to F, candidate records: [`CHECKPOINTS_80.md`](CHECKPOINTS_80.md)
- [`EVIDENCE_LINKS_80.csv`](EVIDENCE_LINKS_80.csv), one line for each of 154 IDs. Native evidence: 32 with a compared value, 34 with a case of their own, 81 only indirect, 7 none. Tests only: P02.E2, P04.E1, P04.N1, P04.N5, M-D2, M-D3, M-D4

These are links that were checked, not a proof, and not a claim that everything was tested.

## 5. README §F.8, every gate

| Criterion | State | Evidence, and what is missing |
|---|---|---|
| 1 ten components accepted, with completion records, and published | **Open** | PROJECT-01 is. The other nine have provisional completion records. Missing: ChatGPT's technical acceptance, the Author's acceptance of each, publication |
| 1a an accepted, frozen program of every component, tested; the master example through PROJECT-10's program with only the programs of its manifest | **Open** | Programs built from commits, equal twice, and run; the master example runs end to end with pinned programs. Missing: acceptance and freezing |
| 2 every interface of §F.3; no accepted component changed without a record | **Open** | Interfaces and approved amendments exist, H₁ left out by AM-78-11. No accepted component was changed. Missing: ChatGPT's final check |
| 3 checkpoints A to F passed, with records | **Open** | All values pass. The records are candidate records, because rule 1 of §F.6 wants accepted and published components first. See section 6 |
| 4 every expected value and negative result reproduced, and verified by ChatGPT | **Open** | Reproduced natively or in tests, see section 4. ChatGPT verified 0.3.0. Missing: its check of 1.0.0 |
| 5 `run_all_checks.py` in repeated fresh processes on two environments, equal fingerprints | **Open** | Windows 11, twice. Missing: Linux for 1.0.0, which ChatGPT will run |
| 6 every report names A1 to A6 and the limitations | Met, to be confirmed | every native report; check P10.V |
| 7 no empirical conclusion | Met, to be confirmed | the next paragraph and every report |
| 8 no claim of a new result about the Riemann hypothesis | Met, to be confirmed | the same |
| 9 the statement of scope | Met, to be confirmed | the same |

**Completing the abstract machine is not completing an audio, visual, or storytelling system.** No conclusion about music, emotion, or stories is drawn, and no new result about the Riemann hypothesis is claimed. Outcome and valence are supplied data.

## 6. A decision for the Author: §F.6

§F.6 says that a checkpoint runs only after each of its components was individually accepted and published, and that a failed checkpoint blocks the next component. The nine components were developed together, so that order did not happen and cannot happen any more. Two ways are possible. **Neither was chosen here.**

**Way A, one narrow amendment.** Proposed text, AM-80-01:

> For version 1.0.0 of PROJECT-02 to PROJECT-10 only, the components may be accepted and published together in one step, each with its own completion record and its own decision. After that publication, checkpoints A, B, C, D, E, and F are run in this order on the published programs, each with every earlier suite and its negative examples, and each goes to independent review. A checkpoint that fails stops all later ones until the failure is understood under §F.7. The records say that the components were built and published together and not one after the other. No mathematical or verification criterion changes, and §F.8 is complete only after F.

**Way B, the original order.** Accept and publish PROJECT-02, run checkpoint A; accept and publish PROJECT-03 and PROJECT-04, run B; and so on to F. No amendment is needed. It takes six rounds of publication, checkpoint, and review. The programs could stay the same, because they are already built and pinned.

Claude proposes way A, because both ways run the same checks on the same programs in the same order, and way A says openly what happened. Way B keeps the README to the letter.

## 7. The proposed sequence after the review

1. ChatGPT reviews this state, runs Linux, and gives its technical acceptance or its findings.
2. The Author decides about AM-80-01, and about each of the nine components.
3. With the Author's authorization, one commit records the acceptance. It changes documents only, and no program is built again.
4. With the Author's authorization, one normal push of `main`, without force. In way B, one push for each step, each ending at the commit of its stage.
5. Whether the programs are released as files, and under which tag, is a separate decision. They are not in Git.
6. The formal checkpoints A to F in order, each with its review.
7. One verified backup of the accepted state, in a new folder.
8. The Author's decision about §F.8.

## 8. Known limits that stay open

- **O78-01**: the accepted sorter does not judge a condition whose deciding column is a key. The components judge it in `machine_component`. The sorter is frozen.
- **O73-01**: line endings of ten files of the published coordinator.
- **L6**: an assembled request is stored with the writer kind `fixture`, and every report says so.
- **L11**: another process could exchange a folder between the check and the write. This is no protection from a hostile program that runs at the same time.
- PROJECT-01 stays at n = 1, 4, 6, and 12 (AM-78-10), so `correspond` in the full machine has the same limit.
- Rows that someone writes by hand can be false and still agree with each other. Only the full machine ties them to published results.
- The checker of kept evidence finds a set that contradicts itself. It cannot tell a completely invented, consistent set from a real one.
- Windows sometimes refuses for a moment to move or delete a new program. The cause is not proven. The recipe tries again for ten seconds.
- Not run for 1.0.0: Linux, a second Windows computer, power loss.
