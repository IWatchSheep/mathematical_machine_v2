# Command, demonstration, and verification entry points: requirements

**Status: Assignment 68. Designed and implemented by Claude on 2026-12-31 under the Author's master authorization of that day. Not yet reviewed by ChatGPT.** It contains no mathematics.

**Corrected in Assignment 70.** ChatGPT's review found defects in this design and its code. Where they differ, [`../p10_correction_design/`](../p10_correction_design/) governs. The text below is unchanged.

| ID | Requirement | Source |
|---|---|---|
| E68.1 | PROJECT-10 has the command `machine`, with `--input <dir>/input.json --output <dir>/output.json` | §G.2; §G.4.3; §G.5.10 |
| E68.2 | Exit 0 with the report, also when a stage failed. Exit 1 when the trusted configuration is broken. Exit 2 with an error document and a problems CSV for a refused request | §G.5.10 F; §G.4.3; §F.2.6 E-C |
| E68.3 | An output file that existed before is never read or replaced. Output is written under a temporary name and renamed | §F.2.6 E-B.2 |
| E68.4 | The configuration is the operator's. The request cannot choose a program, a digest, or a place | §F.2.6 E-E.1, E-E.7 |
| E68.5 | A standalone demonstration | §C, completion gate |
| E68.6 | `verify_component`, `verify_connection`, `verify_integrated`, `verify_complete`, with a gate record | `../design/PROGRESSIVE_VERIFICATION.md` 5, 6; ED-16 |
| E68.7 | A pending gate, a skipped test, and a passed test stay distinct. §F.8 is not claimed while an item is missing | the same, 5 to 7 |

**On authority.** ED-3 of the accepted design says "Library `run_machine`; no CLI", and the older documents say that no command-line program is authorized. The README requires the command. The master authorization of 2026-12-31 allows production code within PROJECT-10's required scope. Claude read the two together as permission. This is a material decision and is open to the Author's and ChatGPT's correction. The command is a thin layer: removing `command.py` and `__main__.py` changes nothing else.

**No PROJECT-10 executable was built.** §F.8 item 1a needs one for the complete machine, with executables of all ten components. PROJECT-02 to PROJECT-09 do not exist here, so an executable now could not meet that item, and every rebuild is a new candidate (E-A.5a). Full acceptance of an executable also needs two backups in places that the Author chooses (E-A.5).
