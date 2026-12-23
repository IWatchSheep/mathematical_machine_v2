# PROJECT-01 executable packaging traceability

**Status: Assignment 24 amended packaging design.** This table maps governing requirements to the packaging design. No packaging implementation exists. A later test is not claimed as run. ChatGPT's independent flowchart and consistency review are adopted in [`FLOWCHART.md`](FLOWCHART.md) and [`CONSISTENCY.md`](CONSISTENCY.md). The original Assignment 23 traceability is preserved in [`previous/assignment-23/TRACEABILITY.md`](previous/assignment-23/TRACEABILITY.md).

| Requirement | Design | Assignment 24 check |
|---|---|---|
| E-A.1 accepted source checkpoint | REQUIREMENTS §3; SOURCE_CHECKPOINT_PROPOSAL | isolated proposal prepared; no commit |
| E-A.2 staging then `dist/` | REQUIREMENTS §6 and §7 | design only; `dist/` not written |
| E-A.3 never overwrite accepted version | REQUIREMENTS §6; ED-23R-1 | unique unused staging; no `--noconfirm` overwrite |
| E-A.4 manifest fields | REQUIREMENTS §8; PSEUDOCODE §5 | design-time parser and fixture checks |
| E-A.5 backup | REQUIREMENTS §9; EXPECTED_RESULTS §7 | planned; not run |
| E-A.5a rebuild is a new candidate | REQUIREMENTS §6 | planned later identity rule |
| E-B process isolation | REQUIREMENTS §6; accepted CLI | later timeout tests remain separate |
| E-C exit codes | EXPECTED_RESULTS §3; ED-23R-2 | exit 2 requires error partial and CSV |
| E-E complete-folder verification | REQUIREMENTS §8; EXPECTED_RESULTS §4 | runner API unchanged |
| E-E.7 called versus bundled | REQUIREMENTS §2 and §8; OD-23-3 | bundled `1.0.0` labels approved |
| E-F.1 source and exe tests separate | EXPECTED_RESULTS | source regression only in this assignment |
| E-F.3 Windows exe distinct from Linux source | REQUIREMENTS §1 | Windows intended target |
| E-G.2 rebuild not byte-reproducible | REQUIREMENTS §6 | accepted binary is the later artifact |
| E-G.3 folder preference; both tried | REQUIREMENTS §6; OD-23-1 | onedir only; new V2 onefile trial waived |
| E-14 PyInstaller build-time only | REQUIREMENTS §4; BUILD_RECIPE; packaging-lock.txt | official docs read; tool not installed |
| G.4.3 invocation | accepted CLI; later `project01.exe` | five tokens after the executable |
| G.5.1 five commands | accepted CLI and wrapper | later frozen witnesses |
| V2 versions `1.0.0` | REQUIREMENTS §2 | wrapper encoding retained; historical `1.1.0` not adopted |
| Frozen pins, eight files | REQUIREMENTS §5; ED-23R-1 | eight explicit `--add-data` file entries |
| No pin load from cwd or source tree | REQUIREMENTS §5; OD-23-4 | later build observes frozen `__file__` |
| `source_commit` 64-hex runner contract | OD-23-2 | native Git object SHA-256 fingerprint |
| Trusted manifest not silently mutated | OD-23-5 | candidate digest, then final digest |
| Source CLI acceptance is not artifact acceptance | ACCEPTANCE_REGISTRATION; ED-23R-4 | registered |
| Protected source regression | assignment report | Windows and WSL logs |
| Clean candidate without `review/` | SOURCE_CHECKPOINT_PROPOSAL | protected tests of the isolated tree |
| No packaging installation or build | REQUIREMENTS §10 | no PyInstaller, no executable |

## Independent review adopted

ChatGPT constructed `FLOWCHART.md` from the governing statements and wrote `CONSISTENCY.md`. Assignment 24 adopts those bytes unchanged and appends registration notes after the independent prefixes.
