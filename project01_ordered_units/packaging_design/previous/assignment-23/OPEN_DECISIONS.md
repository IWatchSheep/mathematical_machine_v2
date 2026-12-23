# PROJECT-01 packaging open decisions

**Status: Assignment 23.** These points are recorded for ChatGPT's independent design review and the Author's later decision. This assignment does not close them by implementation.

## OD-23-1 Comparative onefile trial

E-G.3 says both folder and single-file forms should be tried on PROJECT-01 and the choice recorded. E-20 prefers the folder build. The original machine recorded an onedir acceptance and an onefile comparison. That historical trial is not V2 acceptance.

Recommendation: the V2 candidate form is `--onedir`. Author approval is requested on whether a new V2 comparative onefile candidate is required.

## OD-23-2 `source_commit` spelling

E-A.4 requires the source commit. The accepted runner requires 64 lowercase hex digits. Git SHA-1 in this repository is 40 hex digits. The runner API is not changed.

Proposed reconciliation: the manifest field holds the SHA-256 of the later source-checkpoint Git commit object; the Git SHA-1 is recorded in evidence. Review and Author approval are required.

## OD-23-3 Bundled version spelling

E-E.7 requires bundled upstream packages and their versions. The accepted runner `_VER` requires `MAJOR.MINOR.PATCH`. Accepted infrastructure `INTERFACE_VERSION` is `"1"`.

Proposed packaging-manifest spelling: `machine_exchange` `1.0.0`, `machine_runner` `1.0.0`, and `machine_sorter` `1.0.0`, distinct from package `INTERFACE_VERSION` `"1"` and from wire `format_version` `1.0.0`. Review and Author approval are required.

## OD-23-4 Frozen `PIN_DIR` observation

Official PyInstaller 6.22.3 documentation supports the planned layout in which accepted `cli.py` resolves pins under `_internal/integration_design/data` without editing `cli.py`. The later build must observe the actual frozen `__file__`. If the observation differs, work stops and a CLI-path change is raised for separate approval.

## OD-23-5 `verification_results` timing

E-A.4 requires verification results in the manifest. A trusted sibling digest cannot be rewritten by later tests.

Recommendation: freeze-time `verification_results` records the inventory check and states that executable acceptance is a later gate; later acceptance evidence stays in a separate record. If review requires later outcomes inside the manifest, the digest is pinned only after those tests.

## Not open

V2 versions remain `1.0.0`. Historical `1.1.0` is not adopted. The runner API is not changed. Windows is the intended artifact target. This assignment does not install PyInstaller or build.
