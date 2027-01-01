# The candidate of Assignments 77 to 79: PROJECT-02 to PROJECT-09, and the full machine

**Status, 2027-01-01: local candidates, version 0.3.0. Not accepted by ChatGPT or by the Author, not committed, not published.** ChatGPT reviewed version 0.2.0 and found the six earlier defects corrected and three further ones, D78-01 to D78-03. This version corrects them. Nothing here changes the accepted parts: PROJECT-01, the exchange, the runner, the sorter, and PROJECT-10 with PROJECT-01.

The parts, their folders, and their commands are the same as in [`CANDIDATE_77.md`](CANDIDATE_77.md). The corrections of D77-01 to D77-06 are in [`CANDIDATE_78.md`](CANDIDATE_78.md). The amendments and the Author's decisions are in [`AMENDMENTS_79.md`](AMENDMENTS_79.md). [`TRACEABILITY_79.csv`](TRACEABILITY_79.csv) has one line for each ID of the architecture.

## What was corrected

| Finding | Correction | Where |
|---|---|---|
| D78-01: PROJECT-09 `correspond` said "rows of published results" when the request's references only claimed it | the answer always says that it compares the supplied rows and does not authenticate their sources. References that contradict each other are still refused. PROJECT-10, which reads the published documents, reports that by itself, in its checks X.V1 to X.V3 and in L9 | `project09_common_language/component.py`, `project10_full_machine/machine.py` |
| D78-01, sizes: 2^omega was computed before omega and n were judged | n above 16 is refused first. omega is compared with the size of n before any power is made | `project09_common_language/component.py` |
| D78-02: a flag given twice was accepted, and its first value was lost | a flag given twice is a wrong call, exit 1, for every flag of `plan` and `machine`, before anything is opened or written | `project10_full_machine/command.py` |
| D78-03: the checker of kept evidence did not compare a stage's input digest | every stage is bound to its kept request, also a refused one; the ledger and the completed stages are one to one; a refused stage has no publication; each source key is complete; an unreadable file is named | `master_example/raw.py` |

PROJECT-02 to PROJECT-08 have no change except the version number. No expected value, no rule document of a component, and no edge was changed.

## How it was checked

As [`CANDIDATE_78.md`](CANDIDATE_78.md) says, again for this version: the hand-derived values of README §F.5, §G.7, and §G.8; a second construction in each project; damage to results, requests, references, programs, folders, rules, and now also to kept evidence; and every fixture through the built `project10.exe`. A passing test is not a proof.

## README §F.8, final acceptance

| Criterion | State |
|---|---|
| 1 ten components accepted and published | **Pending.** Eight are candidates, and the full PROJECT-10 is one |
| 1a an accepted, frozen program of every component; the master example through PROJECT-10's program | **Pending.** The programs are built from an uncommitted tree. The master example runs end to end |
| 2 every interface of §F.3 | The Author decided the amendments. H₁ is left out by AM-78-11. ChatGPT's final review is pending |
| 3 checkpoints A to F passed, with records | **Pending.** The values pass. [`CHECKPOINTS_79.md`](CHECKPOINTS_79.md) has candidate records; rule 1 of §F.6 wants accepted components first |
| 4 every expected value reproduced, and verified by ChatGPT | Reproduced. ChatGPT verified many values of version 0.2.0 by its own derivations; **for this version it is pending** |
| 5 `run_all_checks.py` in repeated processes on two environments | Windows 11, repeated. **Linux is pending.** ChatGPT's Linux run of 0.2.0 gave the same fingerprint of the mathematics and passed all tests together with a second partial run, which ChatGPT does not count as a clean complete run |
| 6 every report names A1 to A6 and the limitations | Met |
| 7 no empirical conclusion | Met |
| 8 no claim about the Riemann hypothesis | Met |
| 9 the statement of scope | The next paragraph |

**Completing the abstract machine is not completing an audio, visual, or storytelling system.** No conclusion about music, emotion, or stories is drawn, and no new result about the Riemann hypothesis is claimed. Outcome and valence are supplied data.

## Known limits

- Everything under "Known limits" in `CANDIDATE_77.md` is still true, for version 0.3.0.
- Folders are judged before each write, but another process could exchange one in between (L11). This is no protection from a hostile program that runs at the same time.
- Rows that someone writes by hand for one component can be false and still agree with each other. The component then answers about those rows. Only the full machine ties them to published results.
- The checker of kept evidence finds a set that contradicts itself. A set in which every file, the manifest, and the published record were changed together needs a digest kept elsewhere. The sets of direct cases show recorded exits; they do not start a program again.
