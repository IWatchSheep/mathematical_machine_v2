# P01.count call binding: expected results

**Status: Assignment 64B, corrected proposed design, awaiting review and approval. Written by Claude, 2026-12-29. Not implemented.** The proposed answers were written before the disposable model of this design was run on them. "Today" means the unchanged candidate. All processes were stand-ins. CR is `ConfigurationRefusal`, and it has a reason and no evidence. TR is `TrustRefusal`.

The answers are the same for `n` = 1, 4, 6, and 12 and for R02 and R03. Everything here is about a **count**. For a describe, every answer stays exactly as it is today.

## 1. The eleven points

| No. | Point of the change | Process requests | New entries | Attempt at the refusal | `replaced_result` | `held_state` |
|---|---|---|---|---|---|---|
| 1 | before plan binding | 0 | 0 | none. CR, nothing written | – | – |
| 2 | before routing | 0 | 0 | no STORE called | none | intact |
| 3 | before input STORE | 0 | 0 | no STORE called | none | intact |
| 4 | before prepare | 0 | 1 | input stored; `prepare` absent | none | intact |
| 5 | after prepare | 0 | 1 | `sealed`; `allocated_run_id`; no `run_id`; launch `no` | none | intact |
| 6 | before execute | 0 | 1 | `sealed`; `run_id`; not attempted; launch `no` | none | intact |
| 7 | after execute | 1 | 1 | attempted; launch `yes`; output STORE not called | none | intact |
| 8 | before output STORE | 1 | 1 | the same | none | intact |
| 9 | after output STORE | 1 | 2 | output stored, `output_instance_id` present | `completed` | intact |
| 10 | during the final check | 1 | 2 | the same | `completed` | intact |
| 11 | during report encoding | 1 | 2 | the same | `completed` | intact |

The refusal comes at the next binding check, and no report is returned. From point 2 on, the evidence has exactly `bound_run`, and `field` where a table names one. `bound_run` holds the attempt, the held pair, the final check, and `replaced_result`. The anchor on disk is equal to the held pair. In a used store the numbers of entries start from the earlier ones, whose bytes do not change.

## 2. Wrong when the configuration is opened

| Fault of the record | Answer | Asked of the runner |
|---|---|---|
| Any one of the eleven fields wrong, with a valid digest | CR `substituted call metadata` | nothing |
| A wrong root: the section root, a folder above it, one below it, or the root with a slash; all fields moved to the section root | the same | nothing |
| A field missing, none, or bytes; an additional field; no fields; a mapping or text subclass | the same | nothing |
| Not a record at all: nothing, a mapping, or a lookalike | the same | nothing |
| The factory raises `CallerFault` | the same, as today | nothing |
| The factory raises another exception | It is not hidden, as today | nothing |
| The record is changed inside while the installed program is checked. Section 8 | the same | `verify_artifact` once |

**In every row:** no `prepare`, no process, no STORE, and no new or changed file or folder. A used store keeps its two entries and all bytes.

**Two faults at the opening.** An unsafe layout comes first with `unsafe path`. A wrong request comes first with `count request pin mismatch`. The wrong record comes before a damaged installed file, a damaged anchor, and a wrong machine request. Section 8 gives the order if the record is changed only during the check of the program.

## 3. Changed between the opening and the binding

| Fault | Answer |
|---|---|
| Any fault of the call or digest of section 4, a call moved as a whole to another root, or a changed work root in the configuration | CR `wrong container` |
| A wrong, missing, or inexact digest from the opening | the same |
| `bind_run` gives nothing, a tuple, a lookalike, a binding without a case or with a made-up one, without a call, with another call, or with another or no digest | the same |
| An equal copy | the run completes |

No `prepare`, no process, and nothing written. The runner was asked once, for the check of the installed program at the opening.

## 4. Changed during the run, points 2 to 11

| Changed object | Answer | Field | `installed_identity` |
|---|---|---|---|
| `opened.call`: one field with matching or old digest, absent, none, a lookalike, another type, malformed, with an additional field, or moved | TR `count case not approved` | `call` | intact |
| `opened.digest`: other, none, absent, bytes, or a text subclass | the same | `digest` | intact |
| The held binding: nothing, no call, another call or another digest alone, or a made-up case | the same | `binding` | intact |
| The held binding with another call and its matching digest | the same | `call` | intact |
| The held binding, `opened.call`, and `opened.digest` exchanged together, so that they agree | the same | `binding` | intact |
| The trusted record itself changed inside, also when all others are good copies | the same | `binding` | `not-checked`; `intact` at points 10 and 11, where the final check is already over |
| The held binding with a describe case | TR `describe request pin mismatch` | `case` | intact |
| Equal copies | the run completes | – | intact |

At point 1 the first two rows and the changed record give CR `wrong container`.

**Several faults at once.** Case and call: field `case`. Request bytes and call: `count request pin mismatch`, no field, also at point 1. View and call: field `view`. Call and digest: field `call`.

## 5. Sealed records

TR `sealed identity mismatch`. The field is the first difference in the accepted order: `component`, `command`, `artifact_version`, `interface_version`, `schema`, `schema_version`, `artifact_path`, `manifest_path`, `executable_path`, `manifest_sha256`, `run_id`, `call_manifest_sha256`, `input_sha256`, `timeout_ms`, `work_directory`.

| Fault | Process | Entries | Attempt |
|---|---|---|---|
| `prepare` sealed another command, program file, or time limit | 0 | 1 | `sealed`, no `run_id`, launch `no` |
| The execution record differs in one of the 15 fields, or in several | 1 | 1 | `run_id`, launch `yes`, output STORE not called |

## 6. Two failures at once

| First failure | With the call absent | With the trusted record changed inside |
|---|---|---|
| Installed file damaged, at point 4 | TR `changed trusted artifact` | TR `count case not approved`, `binding`; `not-checked` |
| Installed file damaged, at point 8 | TR `count case not approved`, `call`; `installed_identity` is `artifact` | the same as above |
| Installed file damaged, at point 9 | TR `changed trusted artifact` | the same as above |
| Anchor damaged, at point 9 | TR `malformed anchor` | TR `malformed anchor` |
| The anchor was malformed before the run, no held pair | TR `malformed anchor` | the same |
| `prepare` raised | TR `prepare fault` | the same |
| The report was refused | TR `count case not approved`, `call` | the same, field `binding` |
| A wrong count row | the same; `replaced_result` is `failed` | the same, field `binding` |

## 7. Today's answers of a count, for comparison

Measured on the unchanged candidate for `n` = 4: the opening and the binding completely, the main faults with R03 at all eleven points, and the others at alternating points.

| Fault | When | Today |
|---|---|---|
| Another command | at the opening, or before the binding | **One process with the command `describe`**, then TR `uncertain STORE` |
| Another installed program file | at the opening, or before the binding | **A process of the other file.** The stand-in wrote the right bytes, and **the run completed** |
| The section root as `approved_root` | the same | A run folder inside the section root, one process, then TR `orphan or unexpected store evidence` |
| Another `schema` or `schema_version`; a root above or below | the same | TR `prepare fault` after one entry |
| One of the other six fields | at the opening | CR `artifact not approved` |
| | before the binding | TR `changed trusted artifact` after one entry |
| An additional field, or a mapping subclass | at the opening, or before the binding | Not noticed. The run completes |
| A field missing or none, no fields, or no record at all | at the opening | Uncaught `KeyError`, `AttributeError`, or `CallerFault`, or CR `artifact not approved` |
| The work root changed in the configuration | before the binding | Not noticed. The run completes |
| Another command | points 2 to 4 | **One process with the command `describe`**, then TR `uncertain STORE` |
| | points 5 to 7 | TR `sealed identity mismatch` |
| | points 8 to 11 | The run completes |
| Call absent | points 1 to 9 | Uncaught `AttributeError` |
| | points 10 and 11 | The run completes |
| Digest other or none | points 2 to 7 | TR `prepare fault`, then `sealed identity mismatch` |
| | points 8 to 11 | The run completes **with the wrong digest, or none, in its evidence** |
| The held binding with another call or digest | points 2 to 11 | Not noticed. The run completes |
| The held binding, `opened.call`, and `opened.digest` exchanged together | points 2 to 4 | One process with the other command, as in the row above |

No configuration is known that causes one of these faults. No accepted native result is affected.

## 8. Changed inside the check of the installed program

The runner verifies the program at three places: at the opening, before `prepare`, and in the final check. In this section, the inside of the trusted record is changed at the moment when the runner has finished and returns. "Folder" is the reading of the version folder by the coordinator. **In every row, only the trusted version folder is read.**

| Moment | Any one of the eleven fields missing, wrong, none, or bytes; all fields moved to the section root; an additional field; a text or mapping subclass; no names, no mapping, or no fields | Process requests | Entries |
|---|---|---|---|
| Opening | CR `substituted call metadata`. The folder is not read. No new or changed file or folder | 0 | 0 |
| Before `prepare` | TR `count case not approved`, `binding`; `not-checked`. No `prepare`, no run folder | 0 | 1 |
| Final check | TR `count case not approved`, `binding`; `not-checked`; `replaced_result` is `completed`. The folder is not read again. The launch and both entries stay recorded | 1 | 2 |

In a used store the numbers of entries start from the two earlier ones.

| Two faults, or another moment | Opening | Before `prepare` | Final check |
|---|---|---|---|
| The runner itself reports a damaged program, and the record is changed | CR `artifact not approved` | TR `changed trusted artifact`; at the end `not-checked` | TR `changed trusted artifact`; `installed_identity` is `artifact` |
| A foreign file beside the program, which only the reading of the folder finds, and the record is changed | CR `substituted call metadata` | as in the first table | as in the first table |
| The same foreign file, and the record is whole | CR `artifact not approved`, as today | found in the final check | TR `changed trusted artifact`; `membership`, as today |
| The record is changed after the folder was read | CR `substituted call metadata` | – | TR `count case not approved`, `binding`; `intact` |
| The record is changed, and whole again before the next binding check | – | – | TR `count case not approved`, `binding`; `not-checked`. No report |
| The anchor is damaged too | – | – | TR `malformed anchor`; `not-checked` |
| `opened.call`, `opened.digest`, or the held binding is changed, and the trusted record is whole | – | field `call`, `digest`, or `binding`; `intact` | the same |
| The work root in the configuration is changed | CR `wrong container` when the run is bound | the run completes | the run completes |
| The runner, or the reading of the folder, raises `OSError`, also together with a changed record | It is not hidden, as today | the same | the same |
| The record loses `artifact_path` while the runner is still at work. Limit L4 | `AttributeError` from the runner, as today | the same | the same |
| Equal values are put into the record | the run completes | the run completes | the run completes |

If the run has already been refused, its first reason stays, and the final check says `not-checked`: without a held pair `malformed anchor`, and after a fault of `prepare` `prepare fault`. After a wrong count row the answer is `count case not approved`, and `replaced_result` is `failed`.

**The former proposal.** In the model of Assignment 64A, a missing `artifact_path` raised `AttributeError` at the opening and in the final check. A foreign `artifact_path` made the coordinator read the version folder of another place, and the answers were `artifact not approved` and `changed trusted artifact`.

## 9. What stays equal

Asked of the candidate and of the model:

- **Describe:** 2,099 questions for both cases, both scopes, fresh and used stores, all eleven points, faults of the opening, inside the check of the installed program, of the binding, and after the last check. **Every answer is identical**, with its evidence, report, stored bytes, and exceptions.
- **Earlier questions of Assignment 62** about counts, fixture mode, unbound mode, stores, recovery, and refusals: 2,012. Of these, 1,704 are equal byte for byte. The other 308 are the seven call faults of section 4 at eleven points for four cases, as designed.
- **The 727 accepted tests**, unedited, on the model on Windows: 713 passed and 14 were skipped, the same 14 as before.
