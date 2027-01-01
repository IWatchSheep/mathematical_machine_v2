# Call protection: expected results

Written before the tests were run. `W` is the reason `<operation> case not approved`.

| Fault | Answer | Process requests | Entries |
|---|---|---|---|
| Any of the eleven fields wrong, missing, `None`, or bytes at the opening; an extra field; another type; no record | `ConfigurationRefusal` `substituted call metadata` | 0 | 0, nothing written |
| A program error of another kind while the record is made (`KeyError`) | not hidden, it is raised | 0 | 0 |
| A record, digest, or limit lost before the run is bound, or a record of another root with its own correct digest | `ConfigurationRefusal` `wrong container` | 0 | 0 |
| The opened record exchanged or lost during the run | `W`, field `call` | as the point says | as the point says |
| The digest | `W`, field `digest` | | |
| The limit, in the configuration or the opened run | `W`, field `timeout_ms` | | |
| The shared record changed inside | `W`, field `binding`; the final check says `not-checked` | | |
| An equal copy of record and digest | the run completes | 1 | 2 |
| The shared record changed directly before `prepare` | `W`, field `binding` | 0 | 1 |
| The shared record changed directly before `execute`, former L1 | `W`, field `binding`; the request had the approved command and program | 1 | 1 |
| The shared record emptied while the runner reads, former L4 | the same, and no exception | 0 or 1 | 1 |
| The runner's own record changed after `prepare` | `W`, field `binding` | 0 | 1 |
| Limit or digest changed after the ninth check, L2 | the report, with the values that were used | 1 | 2 |

The points and their numbers of process requests and entries are `POINTS` in `tests/count_helpers.py`.
