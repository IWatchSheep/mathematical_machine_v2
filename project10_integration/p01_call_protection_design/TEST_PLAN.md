# Call protection: test plan

All tests use a recorder in place of the process. None is native evidence. They are in `tests/test_assignment_65.py`.

| Group | Tests |
|---|---|
| C1 to C4 | `Opening`, `DuringTheRun_*`, `InsideTheInstalledCheck_*`: 53 faulty factories, 21 faults over eleven points, 37 changes at three verifications, for every native case |
| G1 | `TimeLimit`, and six faults of the limit in `DuringTheRun_*` |
| G2 | `RunnerRecords.test_the_runner_never_gets_the_trusted_record` |
| G3 | the three other tests of `RunnerRecords` |
| G4 | planned mistakes: `review/mutation_69b.py` |
