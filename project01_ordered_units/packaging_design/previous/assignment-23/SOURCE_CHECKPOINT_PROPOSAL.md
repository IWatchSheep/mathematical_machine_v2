# PROJECT-01 source-checkpoint proposal

**Status: Assignment 23 proposal only.** This file formulates a later, separately authorizable source checkpoint. It does not authorize a commit or a push. Published HEAD is not the source of the accepted CLI.

## Why a later commit is required

E-A.1 and E-A.4 require the executable to be built from an accepted source checkpoint with the actual source commit recorded. Current HEAD `07d22b437ecfb104957cde2c5c331576dacc2d12` omits the accepted wrapper, the accepted CLI, the integration-design data, the command-line design, and this packaging design.

## Proposed later inventory

The later commit, if authorized after design approval, would add the accepted untracked proposal and this packaging-design package to the published tree. Exact membership is reviewed again at that later gate.

Required accepted source and data:

- `project01_ordered_units/wrapper.py`
- `project01_ordered_units/cli.py`
- `project01_ordered_units/tests/test_wrapper.py`
- `project01_ordered_units/tests/test_assignment_20a.py`
- `project01_ordered_units/tests/test_cli.py`
- `project01_ordered_units/integration_design/` including `data/` pin files and witnesses
- `project01_ordered_units/cli_design/` including frozen design bytes and preserved previous assignments

Required packaging design, after Author approval of this package:

- `project01_ordered_units/packaging_design/`

Already published and required at build time by import:

- `project01_ordered_units/core.py` and the accepted mathematical design and tests
- `machine_exchange/`
- `machine_runner/`
- `machine_sorter/`

`review/`, zip archives, `build/`, `dist/`, and private local paths stay out of the commit.

## Byte identities

`.gitattributes` stores text as LF. A working-tree byte string and its blob differ only when each CRLF is reduced to LF. The later publication proposal records both digests, as previous publication proposals did. The accepted CLI working-tree SHA-256 remains `5b6e586e8c3d00b00a77d0c453a2906dd88d2fd4a314f411db8bfc8e76b73c34`.

## Build rule

The later build uses the committed checkpoint. It does not build from an uncommitted working tree. The Git SHA-1 of that later commit is recorded in evidence. The runner `source_commit` spelling remains open decision OD-23-2.

## Not authorized now

No commit. No push. No build from HEAD. No relabeling of HEAD as the new CLI source.
