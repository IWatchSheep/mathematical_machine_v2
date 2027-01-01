# P01.count call binding: proposed tests

**Status: Assignment 64B, corrected proposed design, awaiting review and approval. Written by Claude, 2026-12-29. Not written as project tests.** Every test is offline and uses stand-ins. None starts `project01.exe`. "Everywhere" means all four count cases, R02 and R03, at all eleven points. Expected answers are in [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md). A passing test is not a proof.

Each run compares the class, reason, exact evidence keys, field, commands and program files requested, entries, attempt, held pair, final check, `replaced_result`, anchor, and the bytes of earlier entries. Counting the rows of a table is never a test result.

## C1. Changes during a run

| Id | Change | Expected |
|---|---|---|
| C1.1 | A legal `describe` call with its matching digest, and a call for the section root; everywhere. The `describe` call with the old digest; every case and point | Section 4, field `call`. No process ever gets `describe` |
| C1.2 | Call absent, none; everywhere. A lookalike and another type; every case and point | Field `call`, no exception |
| C1.3 | Each of the other fields alone, with matching digest, and a call moved as a whole to another root; every case and point | Field `call` |
| C1.4 | A call with an additional field, a text subclass, a mapping subclass, or no fields; every case and point | Field `call` |
| C1.5 | Digest other, none, absent; everywhere. Bytes, and a text subclass; every case and point | Field `digest` |
| C1.6 | The original record changed inside; everywhere. Emptied, malformed, with an additional field, without fields; every case and point | Field `binding`, `not-checked` |
| C1.7 | The held binding: nothing, a made-up case, the other operation, no call, another call, another digest; points 2 to 11 | Section 4, `intact` |
| C1.8 | The trusted record changed inside, while the held binding and the opened record are equal good copies; points 2 to 11 | Field `binding`, `not-checked` |
| C1.9 | Equal copies of call and digest; everywhere. An equal record made by hand, and an equal held binding; every case and point | The run completes |
| C1.10 | Case and call, request and call, view and call, call and digest together | The first in the accepted order |
| C1.11 | Five of these in a used store with the held pair supplied | The same, from 2 entries on; earlier bytes unchanged |
| C1.12 | The held binding, `opened.call`, and `opened.digest` exchanged together, so that they agree: another command, and another root; points 2 to 11 | Field `binding`, `intact` |
| C1.13 | The held binding alone gets another call with its matching digest; points 2 to 11 | Field `call`, `intact` |

## C2. Wrong from the start

Every test of this group compares **every file and folder** of the site before and after, and records every call of `verify_artifact`, `prepare`, and `execute`.

| Id | Test | Expected |
|---|---|---|
| C2.1 | The factory gives each of the eleven fields wrong, with valid digest; four cases, R02 and R03 | Section 2. No call of the runner, nothing new |
| C2.2 | Wrong roots: the section root, a folder above, a folder below the section root, the root with a slash, all fields moved to the section root | The same |
| C2.3 | Each field missing, none, or bytes; an additional field; no fields; a mapping or text subclass; nothing; a mapping; a lookalike | The same |
| C2.4 | The factory raises `CallerFault`; `KeyError`; `OSError` | `substituted call metadata`; the other two are not hidden |
| C2.5 | The record changed inside during the check of the installed program at the opening: directly after the runner has verified it, after the folder was read, and after the whole check | Section 8. Never another folder |
| C2.6 | Each fault of C1.1 to C1.6 between the opening and the binding; the work root changed in the configuration; malformed bindings; a wrong, missing, or inexact digest from the opening | `wrong container`, nothing new |
| C2.7 | C2.1 to C2.3 for a used store, in four examples | The two entries and all bytes stay |
| C2.8 | A wrong record together with a wrong request, layout, installed file, anchor, or machine request | Section 2, order |
| C2.9 | `count_call_problem` asked directly for every field, and `exact_call_fields` for every shape | The name of the first wrong field, or `record` |

## C3. Runner and sealed records

| Id | Test | Expected |
|---|---|---|
| C3.1 | A spy at `verify_artifact` and `prepare`, with `opened` holding equal copies | The runner gets the trusted record and digest themselves, three times |
| C3.2 | `prepare` seals another command, program file, or time limit | Section 5, no process |
| C3.3 | Each of the 15 fields of the execution record, and several together | Section 5, one process |
| C3.4 | The call changed while the artifact is verified, and while `prepare` is called | Field `call`, no process |
| C3.5 | Limit L1: a change after the last check before `execute` | The test records the limit and claims no protection |
| C3.6 | Limit L2: a change after the last of the nine binding checks | The run completes with the trusted digest |

## C3a. Inside the check of the installed program, D64A-01

A spy at `verify_artifact` changes the record when the runner returns, at the first, second, and third verification of a run. Another spy records every folder that `_membership` reads. All four cases with R02 and R03. Every test compares the calls of the runner, the folders, and all of the list at the top.

| Id | Test | Expected |
|---|---|---|
| C3a.1 | Each of the eleven fields missing, wrong, none, or bytes; `artifact_path` inside the section root; all fields moved there | Section 8, first table |
| C3a.2 | An additional field; a text subclass; a mapping subclass; no names; no mapping; no fields | The same |
| C3a.3 | Equal values in a new mapping | The run completes |
| C3a.4 | Six of these faults in a used store with the held pair supplied | The same, from 2 entries on |
| C3a.5 | The same six with a program that the runner reports as damaged, and with a foreign file beside the program; both damages alone | Section 8, second table |
| C3a.6 | The six after the folder was read; and changed and whole again in the final check | Section 8, second table |
| C3a.7 | The six in the final check with a damaged anchor, without a held pair, after a fault of `prepare`, and after a wrong count row | The first reason stays |
| C3a.8 | `opened.call`, `opened.digest`, the held binding, and the work root of the configuration changed at the second and third verification; equal copies | Section 8, second table |
| C3a.9 | The runner or the reading of the folder raises `OSError`, also with a changed record | The exception is not hidden |
| C3a.10 | Limit L4: the record is changed while the runner is still at work | The test records the limit and claims no protection |
| C3a.11 | ChatGPT's four probes of the review of Assignment 64A, unmodified | Defined refusals, no foreign folder |

## C4. Priority

| Id | Test | Expected |
|---|---|---|
| C4.1 | Every row of section 6 | Section 6 |
| C4.2 | A fault while the report is encoded, and with a refused report | The binding refusal, `replaced_result` |

## C5. Preservation

| Id | Test | Expected |
|---|---|---|
| C5.1 | All 727 registered tests, by name, unedited | Windows 713 passed and 14 skipped; Linux 722 passed and 5 skipped |
| C5.2 | The four cases with R02 and R03, eight combinations, before and after the change, with repeatable identities | Reports, evidence, ledgers, and stored bytes identical |
| C5.3 | The 2,012 questions of Assignment 62 | Identical, except the 308 answers of AM-64A-1 |
| C5.4 | **Both describe cases, before and after the change:** unchanged runs; every fault of C1 at the eleven points; faults after the last check; used stores; faults of the opening and of the binding; every test of C3a; D02 and D03 | **Every answer identical**, with report, evidence, stored bytes, and exceptions |
| C5.5 | Digests of the containers, frozen designs, inventory, native evidence, and installed program | Identical |

## C6. Planned mistakes

Each is put alone into a disposable copy, and a test named beforehand must report it. The unmodified copy must pass the same tests.

| No. | Mistake |
|---|---|
| 1–4 | No check at the opening; no second check there; the check also stops a describe; one field is not compared |
| 5–7 | An additional field, another text type, or another mapping type is accepted |
| 8–12 | The bound record does not meet the work root; a missing call raises when the run is bound; the bound record, the opened call, or the opened digest is not checked |
| 13–15 | The runner gets the opened call; it gets the opened digest; a describe gets the bound digest |
| 16–20 | The trusted record is not asked at every check; the held digest is not compared with the kept one; no guard before the program is verified; none in the final check; the final check uses the opened record instead |
| 21–22 | The sealed component or command is not compared |
| 23–26 | The first evidence, the attempt, or the held pair is lost; a wrong output is accepted |
| 27–29 | No comparison directly after the runner; the same, and the folder comes from the record, which is D64A-01 itself; a changed record comes before the runner's report |
| 30–33 | A changed record in the final check is called `intact`, or a damaged program; a report without a completed check; at the opening it is called a damaged program |
| 34–36 | A describe gets the new step; a disk fault is hidden; the final check takes the root from the opened record |

Two planned changes have no visible effect, and the tests must show that. If the sealed values are taken from the opened record, the answers stay the same, because the binding check stands directly before. If the folder is taken from the record behind the new comparison, they stay the same too, because the record was just compared. So the comparison alone keeps another folder from being read, and mistake 27 shows that the trusted root alone does so too. Mistake 28 removes both, and another folder is read.

## C7. Regression

The whole Windows and Linux regression as in Assignments 62 to 64A, with nothing beside it, the demonstrations, the independent scripts of earlier reviews, a clean snapshot after all tests have ended, and an unchanged installed program. No native launch.
