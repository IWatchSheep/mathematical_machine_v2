# PROJECT-01 command-line traceability

**Status: Assignment 21A design corrections.** This table maps governing requirements to the command-line design. No command-line implementation exists. A later test name is a planned check, not a recorded pass.

| Requirement | Design | Later check, not run |
|---|---|---|
| G.4.3 five-token invocation | REQUIREMENTS §2; PSEUDOCODE §1 | argv order and flag tests |
| G.5.1 five commands | REQUIREMENTS §2 | one success witness per command |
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
| `Runner.execute` versus `Runner.publish` | REQUIREMENTS §4; API_MAPPING | later runner test, not this design stage |
| No source authentication | no-source refusal retained | `joinmeet_n12_src` exit 2 |
| Raw SHA provenance | EXPECTED_RESULTS §2 | result input digest equals request witness digest |
| Local-marker pilot restriction | ED-21-2; D21-04 | controlled marker directory |
| Protected cumulative suite | Assignment 21A regression | recorded in the assignment report |

ChatGPT's independent Assignment 21 flowchart is adopted in `FLOWCHART.md`. Assignment 21A notes are appended after those bytes.
