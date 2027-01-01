# Corrections of Assignments 65 to 69: consistency

Claude's comparison, for ChatGPT's own. The left column is ChatGPT's consistency review and flowcharts 66 and 68.

| Requirement of the review | Design | Code | Tests |
|---|---|---|---|
| D66-01, the admitted time limit is independent before the binding | ED-70-1, ED-70-2 | `real_trust.admitted_identity`, `identity_problem`; `real_count.run_bound` | `Identity_*` |
| also root, case, request, digest; refusal before any write | the same | the same | `test_the_places`, `test_another_case` |
| D66-02, every evidence field from an independent record | ED-70-3, ED-70-5 | `RunState.case`, `unchanged`; `_finished_run`; `_copied` | `LateChanges_*`, `HeldValues` |
| a fault before the last check is refused, without a crash | ED-70-3 | `run_refusal`, `binding_lost` | `test_before_a_check_and_between_two` |
| D66-03, the opening has a record of its own; first reasons kept | ED-70-4 | `real_config.open_real_configuration`, `RunState.new_call` | `OpeningRecords_*`, `KeptRecord`, `test_assignment_65.RunnerRecords` |
| D68-01, a safe folder before any file | ED-70-6 | `command.unsafe_folder`, `_protected`, `_marked`, `_nothing` | `Folders` |
| no replacing on publication | ED-70-7 | `command._Folder`, `_link_name` | `Folders` |
| D68-02, process status, shape, identities, six outcomes | ED-70-8 | `verification.class_outcomes`, `run_tests`, `_state` | `Outcomes`, `Gates` |
| O68-01, source, tests, evidence, edges, gaps in the record | ED-70-9 | `verification.source_identity`, `native_evidence`, `_checked` | `Gates` |
| D68-03, a producer header, nothing invented | `REPORT_PRODUCER_PROPOSAL.md` | none | `review/check_report_producer_70.py`, a model |

**Differences from ChatGPT's flowchart 68.** It gives a "safe error if possible" for a configuration that is not valid. Here a configuration that cannot be read or parsed gives a message only, because the protected places are then unknown. One that can be parsed but is refused later gives the error document. The producer header in box K is not there yet.

**Changed older tests**, both belong to Assignments 65 and 68, which are not accepted: the spy of `RunnerRecords` no longer throws away what it saw at the opening (4 records instead of 3); the site of `Command` has the configuration in a folder of its own, and its expectations follow D68-01. The former files are in `review/CANDIDATE_69_ORIGINAL/`. The two amended tests of Assignment 62 did not change again.

**No mathematics changed.** No expected answer, request, result, rule, or report byte differs from Assignment 69.
