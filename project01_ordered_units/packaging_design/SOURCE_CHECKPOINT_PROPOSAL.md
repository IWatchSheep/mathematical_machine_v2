# PROJECT-01 source-checkpoint proposal

**Status: Assignment 24 proposal only.** This file formulates a later, separately authorizable source checkpoint. It does not authorize a commit or a push. Published HEAD is not the source of the accepted CLI. The original Assignment 23 proposal is preserved in [`previous/assignment-23/SOURCE_CHECKPOINT_PROPOSAL.md`](previous/assignment-23/SOURCE_CHECKPOINT_PROPOSAL.md).

## Why a later commit is required

E-A.1 and E-A.4 require the executable to be built from an accepted source checkpoint with the actual source commit recorded. Current HEAD `07d22b437ecfb104957cde2c5c331576dacc2d12` omits the accepted wrapper, the accepted CLI, the integration-design data, the command-line design, and this packaging design.

## Proposed later inventory

The later commit, if authorized after this proposal is reviewed, would add the accepted untracked proposal and this amended packaging-design package to the published tree. The exact path list, working-tree digests, and proposed LF blob digests are [`CHECKPOINT_FINGERPRINTS.txt`](CHECKPOINT_FINGERPRINTS.txt). That fingerprint file lists every other proposed path. It does not list its own digest.

Required accepted source and data:

- `project01_ordered_units/wrapper.py`
- `project01_ordered_units/cli.py`
- `project01_ordered_units/tests/test_wrapper.py`
- `project01_ordered_units/tests/test_assignment_20a.py`
- `project01_ordered_units/tests/test_cli.py`
- `project01_ordered_units/integration_design/` including `data/` pin files and witnesses
- `project01_ordered_units/cli_design/` including frozen design bytes and preserved previous assignments

Required packaging design, after Author approval of this package:

- `project01_ordered_units/packaging_design/` including adopted `FLOWCHART.md` and `CONSISTENCY.md`, retained Assignment 23 copies, [`BUILD_RECIPE.md`](BUILD_RECIPE.md), [`packaging-lock.txt`](packaging-lock.txt), acceptance registration, and this proposal

Already published and required at build time by import:

- `project01_ordered_units/core.py` and the accepted mathematical design and tests
- `machine_exchange/`
- `machine_runner/`
- `machine_sorter/`
- `project10_integration/`

`review/`, zip archives, `build/`, `dist/`, private local paths, and raw `.git` stay out of the commit.

## Byte identities

`.gitattributes` stores text as LF. A working-tree byte string and its blob differ only when each CRLF is reduced to LF. The fingerprint file records both digests. The accepted CLI working-tree SHA-256 remains `5b6e586e8c3d00b00a77d0c453a2906dd88d2fd4a314f411db8bfc8e76b73c34`. Canonical pin and witness digests remain the accepted values.

The isolated proposal tree is built outside this repository. Its Git tree identity, parent HEAD, and clean-candidate regression without `review/` are recorded in the assignment report. This proposal does not stage the working repository.

## Build rule

The later build uses the committed checkpoint. It does not build from an uncommitted working tree. The Git SHA-1 of that later commit is recorded in evidence. The runner `source_commit` field is the approved OD-23-2 object fingerprint of that later commit. The current HEAD example `6086ca6e19ce25ffe0394beb52020df274abd74e70c599da171f13ff653b5b50` is not that later fingerprint.

## Not authorized now

No commit. No push. No build from HEAD. No relabeling of HEAD as the new CLI source. A new explicit Author authorization is required for a commit. Push requires a separate authorization. A verified checkpoint is required before build authority.
