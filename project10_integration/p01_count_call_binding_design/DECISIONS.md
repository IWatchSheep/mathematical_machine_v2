# P01.count call binding: decisions and amendments

**Status: Assignment 64B, corrected proposed design, awaiting review and approval. Written by Claude, 2026-12-29. Not implemented.** None is a mathematical statement.

## 1. Corrections of the Assignment 64 and 64A proposals

| Finding | What was wrong | Correction |
|---|---|---|
| D64-01 | A wrong record from the opening was refused only after `prepare` had made a run folder, possibly inside the section root | All eleven fields are compared at the opening, before the installed program is checked and before any write. The old limit L3 is gone |
| D64-02 | The digest for `prepare` and for the evidence came from the binding for both operations. This changed a completed describe answer | Every change is asked for a count only. A describe run takes the accepted path word for word. The old AM-64-4 is **withdrawn** |
| D64-03 | A record without its `command` raised `KeyError` at the opening | The shape of the record is checked before it is used and again before its digest is made. This needs a third file, `real_config.py` |
| D64A-01 | The check of the installed program took the folder that it reads from the record, after the runner had used it and before the record was compared again. A record damaged at that moment raised `AttributeError`, or another folder was read. The opening and the final check were both affected | The record is compared directly after the runner has verified the program, and the folder comes from the admitted work root. ED-64B-1 to ED-64B-4 |

Two more faults were found in drafts of Assignment 64A and removed. First, a draft compared the constants at every binding check. The unedited accepted tests showed that this is wrong: one of them asks that check after its test installation is gone. Now the constants are compared at the opening and before admission, and later checks use the unchanged digest. Second, the next draft did not notice when the held binding, `opened.call`, and `opened.digest` were exchanged together for others that agree with each other. Reading the draft again showed it. Now the digest of the held binding is also compared with the one that the run keeps by itself.

## 2. Engineering decisions

| Id | Decision | Reason | Alternative not chosen |
|---|---|---|---|
| ED-64A-1 | One procedure gives the eleven approved fields. The opening compares with it before the first use of the record | Nothing wrong can then reach the runner or the store | Check after `prepare`, as in Assignment 64. Too late |
| ED-64A-2 | A complete record is an exact `Call` with exactly eleven exact texts | The accepted digest ignores an additional field, so equal digests do not prove an exact record | Digest only |
| ED-64A-3 | Later checks ask: complete, and still the bound digest. A count gets its own step 8. The describe step stays word for word | The digest covers all eleven values. The accepted tests stay valid | Compare the constants at every check. It breaks an accepted test |
| ED-64A-4 | The state of a count run keeps the trusted record and digest by itself, and every check compares the held binding with them | The final check of the program then stays possible when the held binding was exchanged, an exchange of everything at once is noticed, and the opened record is never used instead | Take it from the held binding. Then a second record is trusted without need |
| ED-64A-5 | Sealed records of a count are compared with constants and the trusted root | The runner is checked against the approved values and not against a copy | Compare with the opened record, as today |
| ED-64A-6 | The words are accepted ones: `substituted call metadata` at the opening, `wrong container` before admission, `count case not approved` afterwards | No new reason is needed. A `ConfigurationRefusal` has no evidence, as accepted | New reasons |
| ED-64A-7 | Only `CallerFault` is caught, where the accepted code or the runner uses it to refuse a record | A fault of the disk or of the program must stay visible. E64A.12 | Catch every exception |
| ED-64B-1 | A count gets its own check of the installed program, `installed_count_problem`. It compares all eleven fields directly after the runner, and finds the folder from the admitted work root. The accepted check of the folder is moved, word for word, into `version_folder_problem`, and both operations use it | The record is never used between a possible change and its comparison. Two barriers, each enough against another folder | Give the runner a private copy of the record. This would also cover L4 at these places, but the runner would no longer verify the record that the run trusts, and it would not help at `prepare` and `execute`. It belongs to the decision about the runner, L1 |
| ED-64B-2 | At the opening this is `substituted call metadata`, as for every other wrong record there | One fault, one reason | `artifact not approved`. It would blame a program that is whole |
| ED-64B-3 | In the final check this is `not-checked`, and the run is refused with `count case not approved`, field `binding`, also if the record is whole again | The check was not completed, so nothing may be said about the program, and no report may follow | A new word. Not needed |
| ED-64B-4 | A report of damage by the runner stays before the comparison | This is the accepted first reason, and the same order as before `prepare` | The record first. It would change accepted reasons without need |
| ED-64A-8 | `real_config.py` is added to the files that may change | The record is made there, and D64-01 and D64-03 can be corrected only there | Make the record in another file. A larger change |

## 3. Amendments of accepted answers, for the Author to approve

They take the place of AM-64-1 to AM-64-4. **AM-64B-2 and AM-64B-3 take the place of AM-64A-2 and AM-64A-3**, which are withdrawn. AM-64A-1, AM-64A-4, and AM-64A-5 did not change. All are for a count only.

| Id | Accepted answer today | Proposed |
|---|---|---|
| AM-64A-1 | `opened.call` or `opened.digest` exchanged, changed, or missing during a run: the run completes, refuses later, refuses with another reason, or raises | `count case not approved`, field `call` or `digest`, at the next binding check |
| AM-64B-2 | The bound record or its digest, changed or missing during a run, is not noticed, or raises. If the record is changed inside the final check, the check raises, or reads another folder and says `changed trusted artifact` | `count case not approved`, field `binding`. If the inside of the trusted record itself was changed before the final check, or in it before the folder is read, `installed_identity` is the new word `not-checked`, and only the trusted folder can have been read. This refusal then comes before a damaged installed file, except if the runner itself reported the damage in the final check: then `changed trusted artifact` stays first. Without a completed final check there is never a report |
| AM-64B-3 | The record is wrong when the configuration is opened, or becomes wrong during the opening. Today, by field: `artifact not approved`; `prepare fault` after one entry; a process of a wrong command or program; or an exception | `ConfigurationRefusal` `substituted call metadata`. Nothing is written, no folder outside the trusted one is read, and the runner is not asked, except that it has verified the program once if the record was changed during or after that. It comes after the layout check and before `artifact not approved`. So it also comes before a damaged anchor and before a wrong machine request, if both are present. One order is accepted as it is: if the runner itself reports a damaged program, `artifact not approved` comes before a record that was changed afterwards |
| AM-64A-4 | The record or digest is changed between the opening and the binding, or the binding is made without them. Today: `changed trusted artifact` and others, or an exception, or no notice | `ConfigurationRefusal` `wrong container`, before admission. Nothing is written. The same if the work root in the configuration was changed at that moment |
| AM-64A-5 | The approved scope of code for this correction was `real_trust.py` and `real_count.py` | `real_config.py` is added |

No accepted test needs an edit. No describe answer changes.

## 4. Known limits

| Id | Limit |
|---|---|
| L1 | The runner keeps the same record object that the run trusts. If the inside of that object is changed in memory after the last check and before the runner uses it, the runner uses the changed values. Before `execute`, a wrong command is then still requested, and the refusal follows. Only the runner could close this, and it is not changed |
| L2 | A change after the very last check is not seen. The evidence of a count then still names the trusted digest |
| L3 | Someone who can change the constants, the running code, the state object, or the runner can defeat every check |
| L4 | The runner reads the record several times while it verifies the program, prepares, and starts. If the inside of the record is changed while the runner is at work, the runner uses the changed values. A missing field can then raise an exception inside the runner, and a changed path can be read there. The exception is not hidden. This is the same boundary as L1, and only the runner, or a private copy for it, could close it |

## 5. Observations, reported and not repaired

- **O64-1, the time limit.** `timeout_ms` is read from the configuration during the run, for both operations. If it changes before `prepare`, the run uses the new limit and says so. If it changes at the end, the evidence names a limit that was not used. If it disappears, the run can end with an exception.
- **O64-2, describe from the start.** A describe record that is wrong from the start in `executable_path` is not refused. With the section root as `approved_root`, a describe run also makes a run folder inside the section root and requests a process before it refuses. A wrong command, `schema`, or `schema_version` is refused, but only after one entry.
- **O64A-1, describe and missing or malformed records.** A describe run can end with an exception when the inside of its record is damaged, when a record is missing at the binding, or when it is malformed at the opening. The evidence of a completed describe run names `opened.digest`, also when that was changed after the last check. If the held binding, the opened record, and its digest are exchanged together near the end, a describe run does not notice it. This is today's behavior. It is kept only because this assignment is about the count. It is not desirable.

ChatGPT recommends one separate design assignment for O64-1, O64-2, and O64A-1 before publication, and an explicit decision about the boundary of the runner, L1 with L4.

## 6. Questions for the Author, after ChatGPT's review

1. Approval of the design and of AM-64A-1, AM-64B-2, AM-64B-3, AM-64A-4, and AM-64A-5, each by itself.
2. A separate design assignment for O64-1, O64-2, and O64A-1, and a decision about the runner, L1 and L4.
3. Whether a small native verification is needed after the implementation. The bytes given to the program and accepted from it do not change. ChatGPT recommends a tightly bounded one if the binding of the invocation changes.

## 7. Proposed later stages

Each needs its own authorization: ChatGPT's design review; the Author's approval; offline implementation; implementation review; the decision about native verification; acceptance; publication and backup.
