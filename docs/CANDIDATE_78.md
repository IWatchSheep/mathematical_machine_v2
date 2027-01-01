# The candidate of Assignments 77 and 78: PROJECT-02 to PROJECT-09, and the full machine

**Replaced by [`CANDIDATE_79.md`](CANDIDATE_79.md).** The text below is kept as it was submitted for version 0.2.0.

**Status, 2027-01-01: local candidates, version 0.2.0. Not accepted by ChatGPT or by the Author, not committed, not published, in no backup.** ChatGPT reviewed version 0.1.0 and returned it with six blocking defects, D77-01 to D77-06. This version corrects them. Nothing here changes the accepted parts: PROJECT-01, the exchange, the runner, the sorter, and PROJECT-10 with PROJECT-01.

The parts, their folders, and their commands are the same as in [`CANDIDATE_77.md`](CANDIDATE_77.md). The proposed amendments are in [`AMENDMENTS_78.md`](AMENDMENTS_78.md). [`TRACEABILITY_78.csv`](TRACEABILITY_78.csv) has one line for each ID of the architecture.

## What was corrected

| Finding | Correction | Where |
|---|---|---|
| D77-01: PROJECT-07 built an episode on rows that contradict each other | one column scale, one piece start, the terminal's own status, knot heights j/J, and one source document for each group of rows | `project07_journeys/core.py`, `component.py` |
| D77-02: PROJECT-08 accepted contradicting statuses, a wrong class, a foreign valuation | the five possible pairs of statuses, the arrival indices, the exact class, the episode's name, and one source document | `project08_outcomes_logic/` |
| D77-03: PROJECT-09 `correspond` passed when two false counts were equal | every counted table must be complete and agree with the others. The answer says whether the rows were published results | `project09_common_language/component.py` |
| D77-04: PROJECT-10 compared only part of the routed cells, and did not bind every result | every cell, literal, joined value, scalar, key, and source is worked out a second time without the router. A result of another program or run is refused, also at the last stage | `project10_full_machine/recheck.py`, `machine.py` |
| D77-05: PROJECT-10 wrote through a second name of a folder | exact ordinary folders, kept apart, judged before any write and again at each write | `project10_full_machine/places.py`, `command.py`, `launch.py` |
| D77-06: the archive had only summaries of the native runs | every request, result, report, ledger entry, and stream is kept with a manifest, and is checked again without the machine | `master_example/raw.py` |
| O77-06: rule texts were not pinned | edge rules and program list have pins, and all rule documents are opened before any write | `project10_full_machine/pins.py`, `registry.py` |

PROJECT-02 to PROJECT-06 were examined in the same way: each supplied cell and row of a request was changed alone. Every change that was accepted is a right request of its own, and none broke a program. Their code is unchanged except for the shared adapter and the version number. The examination found one gap in the accepted sorter, O78-01, which is reported and not changed.

## How it was checked

1. By the hand-derived values of README §F.5, §G.7, and §G.8. None was changed.
2. By a second construction in each project, and by damaging results, requests, references, programs, folders, and rules.
3. By the built programs. Every fixture ran through `project10.exe`, which started the candidate programs and a private copy of the accepted `project01.exe`.

A passing test is not a proof. The proofs used are written in each `design/REQUIREMENTS.md`.

## README §F.8, final acceptance

| Criterion | State |
|---|---|
| 1 ten components accepted and published | **Pending.** Eight are candidates, and the full PROJECT-10 is one |
| 1a an accepted, frozen program of every component; the master example through PROJECT-10's program | **Pending.** The programs are built from an uncommitted tree. The master example runs end to end |
| 2 every interface of §F.3 | **Pending** the Author's decisions in `AMENDMENTS_78.md`. H₁ is not offered |
| 3 checkpoints A to F passed, with records | **Pending.** The values pass. [`CHECKPOINTS_78.md`](CHECKPOINTS_78.md) has candidate records; rule 1 of §F.6 wants accepted components first |
| 4 every expected value reproduced, and verified by ChatGPT | Reproduced. **ChatGPT's verification is pending** |
| 5 `run_all_checks.py` in repeated processes on two environments | Windows 11, repeated. **The second environment is pending**: ChatGPT ran the new tests of 0.1.0 on Linux, not the whole set and not this version |
| 6 every report names A1 to A6 and the limitations | Met |
| 7 no empirical conclusion | Met |
| 8 no claim about the Riemann hypothesis | Met |
| 9 the statement of scope | The next paragraph |

**Completing the abstract machine is not completing an audio, visual, or storytelling system.** No conclusion about music, emotion, or stories is drawn, and no new result about the Riemann hypothesis is claimed. Outcome and valence are supplied data.

## Known limits

- Everything under "Known limits" in `CANDIDATE_77.md` is still true, for version 0.2.0.
- Folders are judged before each write, but another process could exchange one in between (L11). This is no protection from a hostile program that runs at the same time.
- Rows that someone writes by hand for one component can be false and still agree with each other. The component then answers about those rows. Only the full machine ties them to published results.
