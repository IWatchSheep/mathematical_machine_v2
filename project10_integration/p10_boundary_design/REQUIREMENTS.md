# Last boundary corrections: requirements

**Status: Assignment 71. Design by Claude, 2026-12-31. The Author accepted ChatGPT's review of Assignment 70, chose option A for the producer header, and authorized this correction. Not reviewed, not accepted.** It contains no mathematics. It extends `../p10_correction_design/`, which stays as it was. Where they differ, this folder governs.

| ID | Requirement | Finding | Source |
|---|---|---|---|
| E71.1 | The opened run is admitted by exact type before one of its fields is read: the record itself, its accepted base, its case, its view. A missing, empty, or foreign one is a defined `ConfigurationRefusal`. Nothing is written or started | D70-01 | README §F.2.6 E-C, E-E.1 |
| E71.2 | The same holds when it is exchanged while the run is being bound, and when a field is missing at a later binding check | D70-01 | the same |
| E71.3 | The runner and the two registries of the opened run are admitted before the first write | D70-01, found here | the same |
| E71.4 | Every reason that a well-formed wrong record, a wrong request, or a wrong selection has today stays the first reason. There is no general catching of exceptions | D70-01 | ED-66-1, ED-70-4 |
| E71.5 | The set-up and the ending of a class or module are events of their own, with phase, holder, outcome, and reason. They are never added to the outcome of a test | D70-02 | §F.6 rule 3; §F.7; `../design/PROGRESSIVE_VERIFICATION.md` 6 |
| E71.6 | Only a skipped set-up of exactly this class or its module, with no started test, explains tests that are missing. Nothing else does | D70-02 | the same |
| E71.7 | A skipped ending leaves the gate pending. A failed one fails it. The tests that passed still count as passed | D70-02 | the same |
| E71.8 | An event that does not belong to the class that was asked for makes the whole answer invalid: failed, every test not run | D70-02 | the same |
| E71.9 | The identity of the source and the system is read without starting a process, also in a new interpreter | D70-03 | the same |
| E71.10 | E-D.5 stays pending (option A) until an accepted PROJECT-10 artifact exists. No invented version, no change of the exchange | D68-03 | §F.2.6 E-D.5 |

PROJECT-01, `machine_exchange`, `machine_runner`, and `machine_sorter` do not change. No expected mathematical answer changes. The approved program is not started.
