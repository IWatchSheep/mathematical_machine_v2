# PROJECT-01 command-line traceability

**Status: Assignment 22 source adapter.** This table maps governing requirements to the command-line design and to the Assignment 22 source tests. A passing test is not a proof. The Assignment 21A original is preserved in [`previous/assignment-21a/TRACEABILITY.md`](previous/assignment-21a/TRACEABILITY.md).

| Requirement | Design | Assignment 22 check |
|---|---|---|
| G.4.3 five-token invocation | REQUIREMENTS §2; PSEUDOCODE §1 | `test_cli.TestCliArgv` |
| G.5.1 five commands | REQUIREMENTS §2 | `test_cli.TestCliWitnesses` |
| E-B.1 fresh working directory | REQUIREMENTS §3 | invalid `run_id` and controlled local-marker refusal |
| E-B.2 temporary output | REQUIREMENTS §4; child writes only `output.json.partial` | preexisting partial or final name, including dangling entries |
| E-C exit codes | REQUIREMENTS §8 | 0 / 2 / 1 cases |
| G.1.6 absence versus malformed | EqualAbsence exit 0; `d < 1` exit 2 | `equal_n4_d3` and `d = 0` |
| ED-19B-5 trusted pin | REQUIREMENTS §6; PSEUDOCODE §3 | four-`N` selection; unpinned `n = 8` |
| No general-`N` pin | REQUIREMENTS §1 and §6 | `n = 333` exit 2 under production pins |
| Decode before n-specific wrap | PSEUDOCODE §3 | count `n = 6` selects `p01.n6` after bootstrap decode |
| Distinct `N` set | REQUIREMENTS §6 | multirow same `N`; mixed `N` |
| Trusted CHECK and registry shapes | ED-21A-3 | failed CHECK, missing registry, `RegistryFault`; wrap 0 |
| Wrapper called once | PSEUDOCODE §1 | recorded wrap-call count |
| CLI-local bounded read | ED-21A-1; PSEUDOCODE §4 | exact limit, limit+1, larger file, read-count |
| Physical directory identity | ED-21A-2; PSEUDOCODE §2 | parent mismatch, native Windows cwd, case alias, unavailable identity |
| Partial path and CSV | REQUIREMENTS §7 | write-failure and close-failure cases |
| Common outcome writer | ED-21A-4 | unknown command uses the same writer |
| No child publication | PSEUDOCODE §5 | `output.json` absent after child exit 0 |
| `Runner.execute` versus `Runner.publish` | REQUIREMENTS §4; API_MAPPING | later runner test, not this source stage |
| No source authentication | no-source refusal retained | `joinmeet_n12_src` exit 2 |
| Raw SHA provenance | EXPECTED_RESULTS §2 | result input digest equals request witness digest, including accepted noncanonical spelling |
| Local-marker pilot restriction | ED-21-2; D21-04 | controlled marker directory |
| Overflow composition sum | ED-21A-5 | exit 1, one wrap, no mathematics, no required CSV |
| Both describe alternatives | ED-21A-5; CONSISTENCY D21-02 | exit 2, one wrap, no mathematics |
| Protected cumulative suite | Assignment 22 regression | recorded in the assignment report |

ChatGPT's independent Assignment 21 flowchart is adopted in `FLOWCHART.md`. Assignment 21A notes remain after those bytes. ChatGPT's independent Assignment 21A consistency review is adopted in `CONSISTENCY.md`. Assignment 22 notes are appended after those adopted bytes. ED-21A-5 and the implementation-reading clarifications are recorded in [`DESIGN_ACCEPTANCE.md`](DESIGN_ACCEPTANCE.md).
