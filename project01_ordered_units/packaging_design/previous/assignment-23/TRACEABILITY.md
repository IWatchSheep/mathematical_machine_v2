# PROJECT-01 executable packaging traceability

**Status: Assignment 23 design only.** This table maps governing requirements to the packaging design. No packaging implementation exists. A later test is not claimed as run. ChatGPT's independent flowchart and consistency review are left for ChatGPT. `FLOWCHART.md` and `CONSISTENCY.md` are absent.

| Requirement | Design | Assignment 23 check |
|---|---|---|
| E-A.1 accepted source checkpoint | REQUIREMENTS §3; SOURCE_CHECKPOINT_PROPOSAL | HEAD recorded as not the new CLI source; no commit |
| E-A.2 staging then `dist/` | REQUIREMENTS §6 and §7 | design only; `dist/` not written |
| E-A.3 never overwrite accepted version | REQUIREMENTS §6 | rebuild is a new candidate |
| E-A.4 manifest fields | REQUIREMENTS §8; PSEUDOCODE §5 | design-time parser checks of a constructed sample |
| E-A.5 backup | REQUIREMENTS §9; EXPECTED_RESULTS §7 | planned; not run |
| E-A.5a rebuild is a new candidate | REQUIREMENTS §6 | planned later identity rule |
| E-B process isolation | REQUIREMENTS §6; accepted CLI | later timeout tests remain separate |
| E-C exit codes | EXPECTED_RESULTS §3 | retained from accepted CLI |
| E-E complete-folder verification | REQUIREMENTS §8; EXPECTED_RESULTS §4 | runner API unchanged |
| E-E.7 called versus bundled | REQUIREMENTS §8; OD-23-3 | proposed bundled pairs |
| E-F.1 source and exe tests separate | EXPECTED_RESULTS | source regression only in this assignment |
| E-F.3 Windows exe distinct from Linux source | REQUIREMENTS §1 | Windows intended target |
| E-G.2 rebuild not byte-reproducible | REQUIREMENTS §6 | accepted binary is the later artifact |
| E-G.3 folder preference; both tried | REQUIREMENTS §6; OD-23-1 | onedir recommended; Author decision on comparative onefile |
| E-14 PyInstaller build-time only | REQUIREMENTS §4 | official docs read; tool not installed |
| G.4.3 invocation | accepted CLI; later `project01.exe` | five tokens after the executable |
| G.5.1 five commands | accepted CLI and wrapper | later frozen witnesses |
| V2 versions `1.0.0` | REQUIREMENTS §2 | wrapper encoding retained; historical `1.1.0` not adopted |
| Frozen pins, eight files | REQUIREMENTS §5 | accepted pin hashes recorded |
| No pin load from cwd or source tree | REQUIREMENTS §5; ED-23-7 | later build observes frozen `__file__` |
| `source_commit` 64-hex runner contract | OD-23-2 | 40-hex Git SHA-1 recorded as illegal for the runner field |
| Trusted manifest not silently mutated | ED-23-10; OD-23-5 | later evidence separate |
| Source CLI acceptance is not artifact acceptance | ACCEPTANCE_REGISTRATION | registered |
| Protected source regression | assignment report | Windows and WSL logs |
| No packaging code | REQUIREMENTS §10 | no PyInstaller, no executable |

## Independent review left open

ChatGPT constructs `FLOWCHART.md` from the governing statements and writes `CONSISTENCY.md`. Those files are not written by this assignment.
