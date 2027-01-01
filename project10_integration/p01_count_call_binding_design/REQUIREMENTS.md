# P01.count call binding: requirements

**Status: Assignment 64B, corrected proposed design, awaiting ChatGPT's independent review and the Author's design approval. Written by Claude, 2026-12-29. Not implemented.** It answers observation O61A-1 and corrects the findings D64-01, D64-02, D64-03, and D64A-01. It authorizes no code, launch, rebuild, commit, or push. O61A-1 stays open until a later implementation is accepted. PROJECT-10 is not complete. A passing test is not a proof.

| Document | Content |
|---|---|
| [`PSEUDOCODE.md`](PSEUDOCODE.md) | Commented changes in three files |
| [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md) | Answers at the opening and at all eleven points, beside today's answers |
| [`TEST_PLAN.md`](TEST_PLAN.md) | Later offline tests and planned mistakes |
| [`DECISIONS.md`](DECISIONS.md) | Corrections, engineering decisions, amendments to approve, limits, observations |
| [`TRACEABILITY.md`](TRACEABILITY.md) | Source to requirement to procedure to test |

`FLOWCHART.md` and `CONSISTENCY.md` are left for ChatGPT's independent work. `IDENTITIES.txt` lists the size and SHA-256 of the files above.

## 1. The problem

The call record says which program is started, with which command. When a run starts, the binding stores the original record and its digest. A **describe** run compares them at every check. A **count** run does not. It uses `opened.call` and `opened.digest` directly.

If a fault inside the program exchanges `opened.call` for a legal `describe` call with its matching digest before `prepare`, today's count run starts one process with the command `describe` and refuses only afterwards. If the record is missing, the run ends with an uncaught exception. If the record is already wrong when the configuration is opened, a run can write into the store before it refuses. The check of the installed program also takes the folder that it reads from the record, after the runner has used it. If the record is damaged at that moment, the check raises or reads another folder. No configuration is known that causes any of this, and no wrong stored result was shown. It is a weakness of the internal binding and not a mathematical defect.

## 2. Governing text

The original README, 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`, lines 386 to 388:

```
1. PROJECT-10 holds a **call manifest** listing, for each approved artifact, its exact path and artifact version and the SHA-256 digest of its artifact manifest. It never searches for an exe by name.
2. **The complete artifact is verified, not just the `.exe`.** In a folder build, a bundled library or DLL could change while the `.exe` stays the same. Before every execution, the runner checks the whole artifact folder against its artifact manifest (E-A.4) and refuses to run on any **missing, modified or unexpected file**, a **wrong artifact version**, or a **manifest whose digest does not match** the one in the call manifest.
3. The call manifest is itself part of PROJECT-10's trusted, versioned configuration. Changing it is a reviewed change.
```

**Note.** A record that differs from the approved one is not the trusted one, whether it was wrong from the start or changed later. The accepted count design says: "Before execute, the sealed invocation is compared with the trusted call, call digest, manifest digest, CountRequest digest, timeout, and work directory" ([`../p01_binding_design/REQUIREMENTS.md`](../p01_binding_design/REQUIREMENTS.md)). The approved describe design ([`../p01_describe_design/PSEUDOCODE.md`](../p01_describe_design/PSEUDOCODE.md)) is a precedent and not a permission.

## 3. Requirements

| Id | Requirement |
|---|---|
| E64A.1 | Before the call record of a count is used for anything, all eleven fields are compared with constants and the admitted work root. This comes before the installed program is checked and before any write |
| E64A.2 | A wrong record at the opening gives a defined refusal. No check of the program by the runner, no `prepare`, no store or anchor write, no run folder, and no process has happened then |
| E64A.3 | A record counts as complete only if it is an exact `Call` with exactly the eleven named fields, each an exact text. A correct digest alone is not enough |
| E64A.4 | Every count run, for `n` = 1, 4, 6, and 12, is bound to the record and digest of its opening. At every binding check the bound record, `opened.call`, and `opened.digest` must agree |
| E64A.5 | An absent, malformed, exchanged, or inexact record or digest gives a defined refusal and never an uncaught exception, at the opening, inside the check of the installed program, when the run is bound, and later. The only exception is a change while the runner itself is at work, limit L4 |
| E64A.6 | An equal immutable copy is accepted |
| E64A.7 | In a count run, the runner gets only the trusted record and its digest, also when the held binding was exchanged. Without an intact trusted record, at the start of the final check or inside it, the final check says `not-checked` and does not use the opened one instead |
| E64A.8 | The sealed invocation and the execution record of a count are compared with constants, the trusted root, and the run's own values |
| E64A.9 | The accepted order of checks stays. The first reason, its evidence, the attempt, the replaced result, and the held pair stay |
| E64A.10 | A requested process stays counted. An accepted entry stays. Nothing is repaired, removed, or repeated |
| E64A.11 | **Every describe run behaves exactly as today**, also in every faulty and exceptional situation, with the same evidence |
| E64A.12 | Exceptions that are not a refusal of the caller's record are not hidden. A fault of the disk or of the program still shows itself |
| E64B.1 | In both checks of the installed program, at the opening and at the end of a run, all eleven fields of a count record are compared again directly after the runner has verified the program. Nothing is taken from the record before that comparison |
| E64B.2 | The version folder that is read is found from the admitted work root, which is held as a text of its own. It is never found from the call record. No other folder is read |
| E64B.3 | A count run gives no report if its final check of the installed program was not completed, also when the record is whole again afterwards |
| E64B.4 | If the runner itself reports damage, the accepted reason stays first. A changed record comes before everything that would be found in the folder afterwards |
| E64A.13 | Unchanged: mathematics, pinned bytes, schemas, store paths, scopes, availability, reports and evidence of successful runs, fixture and unbound mode, ownership, recovery, and public signatures. All 727 registered tests stay, unedited, and pass |

## 4. The fault model

**Covered, for a count:** a record factory that returns a wrong, incomplete, or inexact record; and one or more faults inside the coordinator that exchange, change, or remove `opened.call`, `opened.digest`, the held binding, or the inside of the record, at the opening, inside both checks of the installed program directly before and after the runner has verified it and after the folder was read, when the run is bound, and at any of the eleven accepted points; and a runner that seals or reports another identity.

**Trusted, and not checked by this design:** the constants of `real_pins.py`, the running code, the runner object, the run's own state object, and one coordinator at a time. Whoever can change both the trusted record and every check can defeat any rule of this kind. [`DECISIONS.md`](DECISIONS.md) section 4 names the known limits.

## 5. Unknown or unresolved

There is no unresolved mathematical question. This design has no mathematics. The engineering observations O64-1, O64-2, and O64A-1 are reported in [`DECISIONS.md`](DECISIONS.md) and not repaired.
