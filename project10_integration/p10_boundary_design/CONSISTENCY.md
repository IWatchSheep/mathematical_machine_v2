# Last boundary corrections: consistency

Claude's comparison with ChatGPT's two flowcharts of the Assignment 70 review.

| Box of the flowchart | Design | Code | Tests in `test_assignment_71.py` |
|---|---|---|---|
| exact opened case and well-formed view before accessing fields | ED-71-1 | `real_trust.opened_problem`, `bind_run` | `Malformed_*`, `LaterChecks` |
| no: defined refusal, no writes or launch | the same | `real_count.run_bound` | `Malformed_*`, which compare every file |
| preserve admitted first-reason order | E71.4 | order in `run_bound`; `tools_problem` last | `Priorities`, also run against the code of Assignment 70 |
| validate fixture events by class or module and phase | ED-71-3 | `verification._holders`, `class_outcomes` | `FixtureEvents`, `Nested`, `Answers` |
| missing tests explained only by matching set-up skip | ED-71-4 | `class_outcomes` | `Answers` |
| six individual outcomes and distinct events | ED-71-3 | `TestRecord.fixtures` | `FixtureEvents` |
| skip, expected failure, fixture skip: pending | E71.7 | `_unproved`, `_state` | `FixtureEvents`, `Answers.test_the_gate` |
| D70-03 | ED-71-5 | `verification._system` | `NoProcess` |

**One difference in order.** In the flowchart the malformed opening is the first question. In the code the older refusal "operation selection mismatch" comes before it, because E71.4 keeps every older first reason. Neither writes or starts anything.

**Changed tests.** None. Every test file of Assignment 70 and earlier is unchanged.

**No mathematics changed.** No expected answer, request, result, rule, or report byte differs from Assignment 70.
