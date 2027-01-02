# The full machine — interface

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Interface version 1.0.0, schema `project10.io` 1.0.0. The published program `machine` of PROJECT-10 with PROJECT-01 is another program and stays as it is.

## Calls

    project10 plan    --fixtures F1.json[,F2.json] [--pairs A-B] --output DIR
    project10 machine --config C.json --input DIR/input.json --output DIR/output.json

The flags stand in any order, and each at most once. A flag given twice, an unknown flag, or a missing value is a wrong call: exit 1, and nothing is opened or written (D78-02).

From source: `python -m project10_full_machine …`. Paths are absolute. `DIR` is an existing empty folder for `plan`.

| Exit | Meaning | Files |
|---|---|---|
| 0 | the request (`plan`) or the report (`machine`) was written. A report can say that stages were blocked or failed | `input.json` and `fixtures/<sha256>.json`; `output.json` |
| 2 | the fixture or the request is refused | `output.json` with the error report, `problems.csv` |
| 1 | wrong call, broken configuration, missing or changed program | none |

The configuration has exactly three entries: `programs`, the folder with `project01/` to `project09/`; `work_root`, a folder that does not exist yet; `timeout_ms`, 1 to 86400000. It has no digest. The pinned digests are in [`rules/programs.txt`](rules/programs.txt), and the digest of that list is in `pins.py`, inside the program.

Every folder is given by its one exact name. A link, a junction, or another spelling is refused, and so are places inside each other. The run folder holds `input.json` and `fixtures/` and nothing else. All this, the pins, and every needed program are checked before the first write, so a refused call leaves nothing new.

## Bundles

| Bundle | Content |
|---|---|
| `FixtureDocument` | one fixture: `setting`, `rows`, `sounds`, `piece`, story, `valuation`, catalogue. Only supplied data |
| `MachineRequest` | the names and digests of the fixtures, pairs, `plan`, `requirements`, digest of the edge rules |
| `MachineReport` | `stages`, `contributions`, `edges`, `edge_items`, `notes`, `status`, `assumptions`, `limitations` |

The columns are declared in [`rules/p10.tables.txt`](rules/p10.tables.txt) and generated as a list in [`rules/p10.columns.csv`](rules/p10.columns.csv).

`stages.schedule` is `completed`, `blocked`, `not-run`, `routing-error`, or `failed`. The machine is `complete`, `complete-with-nonexistence` when something was blocked or an optional input was absent, and `incomplete` after any defect.

## What is left in the work root

`programs/` the copies that ran, `<run id>/` the folder of each run, `requests/<run id>.json`, and `store/` with the ledgered results.

## Limits

- PROJECT-01 accepts n = 1, 4, 6, 12 only (L5).
- A fixture name has at most 24 characters. The work root must be short: the accepted store has a limit of about 108 characters for its folder.
- One machine run uses a work root, in one thread. A second run needs a new one.
- The programs run with the rights of the user. They are not in a sandbox.
- A folder is judged again before each write. Another process could still exchange it in between (L11). Files are created exclusively, so nothing existing is replaced.
