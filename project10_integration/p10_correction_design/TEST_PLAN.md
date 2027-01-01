# Corrections of Assignments 65 to 69: test plan

| Group | Tests, in `tests/test_assignment_70.py` unless named | Finding |
|---|---|---|
| S1 | `Identity`: all ten cases, both plans, exchanges at and after the opening | D66-01 |
| S2 | `LateChanges`: after the ninth check and before every check | D66-02 |
| S3 | `OpeningRecords`: what the runner is given, from the first call on | D66-03 |
| S4 | `Folders`: the safe-folder rule, with the whole tree compared before and after | D68-01 |
| S5 | `Outcomes`: every outcome, broken processes, malformed answers | D68-02 |
| S6 | `Gates`: source, evidence, gaps | O68-01 |
| S7 | ChatGPT's probes, unchanged, must no longer show a defect | all |
| S8 | `review/check_report_producer_70.py`, a model. Not production code | D68-03 |
| S9 | planned mistakes: `review/mutation_70d.py`, the 49 of `mutation_69b.py` again, with texts moved where the code moved, and new ones for each finding | all |
| S10 | the whole suite, with warnings as errors, and the older demonstrations, audits, and evidence checks | all |
| — | a native run | not authorized here |
