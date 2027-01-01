# Call protection: consistency

Compared by Claude. ChatGPT's independent comparison is still to come.

| Governing text | Pseudocode | Code | Agreement |
|---|---|---|---|
| E-E.1 exact path, version, and manifest digest are held by PROJECT-10, never searched | `expected_call` from constants and the admitted root | `real_config.expected_call`, `private_call` | yes |
| E-E.2 the whole folder is checked before every execution | `installed_problem`; the runner checks again in `prepare` and `execute` | unchanged | yes |
| E-E.7 no unrecorded substitution | comparison at the opening, nine binding checks, sealed records against constants | `call_problem`, `run_refusal`, `sealed_problem` | yes |
| E-B.4 a timeout is recorded as a reliability failure | the limit in the record is the limit that was used | `state.timeout_ms` in `prepare` and evidence | yes |
| §G.5.10 F exit 1 only for a broken trusted configuration | a wrong record at the opening is a configuration refusal | `ConfigurationRefusal` | yes |
| §F.8 item 2 no accepted component changed | only `real_config`, `real_trust`, `real_count` | three files | yes |

**Amendments of accepted answers, each made under the master authorization and open to ChatGPT's review:**

| ID | Before | Now |
|---|---|---|
| AM-66-1 | A describe record that was wrong from the opening: `sealed identity mismatch`, field `command`, after a run folder and one entry existed | `substituted call metadata` at the opening. Nothing is written. The accepted test `SealedRecords.test_a_call_that_was_wrong_from_the_opening` was changed to this stricter answer and says so |
| AM-66-2 | A malformed describe record raised `KeyError` or `AttributeError` | A defined refusal, as for a count |
| AM-66-3 | A time limit changed during a run was used, or named in the evidence without having been used, or raised `KeyError` | `<operation> case not approved`, field `timeout_ms` |
| AM-66-4 | L1 and L4: a wrong command could be requested, or the runner could raise | The runner uses its own record. The refusal follows at the next check |
| AM-66-5 | 64B: "prepare got the bound record itself" | It gets an equal record of its own, which nothing else holds. The digest is the bound one |
