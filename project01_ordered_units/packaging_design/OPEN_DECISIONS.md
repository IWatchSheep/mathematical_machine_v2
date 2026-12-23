# PROJECT-01 packaging decisions

**Status: Assignment 24.** On 2026-12-23 the Author accepted the amended packaging design, including ChatGPT's five resolutions and ED-23R-1 through ED-23R-4. The original Assignment 23 open-decision text is preserved in [`previous/assignment-23/OPEN_DECISIONS.md`](previous/assignment-23/OPEN_DECISIONS.md). This assignment does not install PyInstaller or build.

## OD-23-1 Comparative onefile trial — approved

V2 uses onedir only. A new comparative onefile trial is waived on the historical E-G.3 comparison already performed for old PROJECT-01. That waiver is not a claim about V2 onefile behavior or acceptance. The V2 folder candidate must prove its own Windows runtime and timeout/cleanup behavior.

## OD-23-2 `source_commit` spelling — approved

`source_commit` is the 64 lowercase hex SHA-256 of the uncompressed native SHA-1 Git commit object's exact bytes: ASCII `commit `, the decimal byte length of the payload, a NUL byte, and the raw commit payload. SHA-1 of those same bytes must equal the actual Git commit ID. Both values are recorded in evidence, with the tree and the mapping to accepted source identities.

The field is an object fingerprint by this engineering decision. It is not a native Git SHA-256 repository object ID and not a padded SHA-1. The native payload is recovered without text re-encoding or newline changes. The accepted runner only checks format. Evidence independently verifies source identity.

Independent example using current archived commit `07d22b437ecfb104957cde2c5c331576dacc2d12`: `6086ca6e19ce25ffe0394beb52020df274abd74e70c599da171f13ff653b5b50`. The payload-only hash differs: `fd39a76a14d0480ec977749df81c6fbf43aa7ee60a5b28bc9ef5ed492b09fb78`. That example is not the future CLI checkpoint.

## OD-23-3 Bundled version spelling — approved

Manifest pairs are `machine_exchange` `1.0.0`, `machine_runner` `1.0.0`, and `machine_sorter` `1.0.0`. Those pairs are explicit V2 packaging labels for the accepted package `INTERFACE_VERSION` `"1"`. They do not revise the packages' public interfaces, version constants, or wire format. PROJECT-01 itself is component `P01` at interface and artifact `1.0.0`. Historical `1.1.0` is not adopted.

## OD-23-4 Frozen `PIN_DIR` observation — approved as a plan

Documented PyInstaller entry `__file__` and `_internal` layout support accepted `PIN_DIR` unchanged. This assignment approves the plan, not observed executable behavior. The later build verifies native Windows file access against the actual frozen artifact with the source checkout unavailable, `PYTHONPATH` unset, no ambient Python, and the eight files at `_internal/integration_design/data`. A diagnostic build or tracing may establish internal path behavior. It is not a substitute for acceptance of the final bytes. The frozen CLI is not changed to print debug output. If real pin resolution fails, work stops for review.

## OD-23-5 `verification_results` timing — approved

Native direct and runner tests use the candidate manifest digest. After those tests, `verification_results` is finalized with the actual relevant completed test outcomes and references. The candidate digest and the final digest are both recorded and preserved. The unchanged complete folder is verified under the final digest. Manifest-dependent positive runner checks are rerun with fresh call and ledger records. Earlier seals are not reused. Later backup, restore, and final verification evidence stay outside the immutable manifest. If final qualification fails, the candidate is rejected. A trusted manifest is not rewritten.

## Additional approved amendments

- ED-23R-1: eight explicit `--add-data` file entries; unique unused staging; no `--noconfirm` overwrite; planned rename of `project01` to `project01_v1.0.0`; exact Windows PowerShell argument vector; standard non-freethreaded x64 interpreter; wheel-only hash lock; complete dependency closure; no unpinned source fallback.
- ED-23R-2: exit 2 requires canonical error partial and `problems.csv`; missing or tampered frozen pin under direct child invocation is exit 1, wrap 0; host runner artifact refusal is distinct; additional accepted CLI refusals are recorded.
- ED-23R-3: the source-checkpoint proposal contains the reviewed recipe, lock, exact inventory, accepted source and data, acceptance registration, and retained Assignment 23 copies.
- ED-23R-4: source CLI acceptance is not real artifact acceptance; Windows runner verification, promotion, timeout cleanup, two copies, restoration, and separately authorized unused `dist/` placement remain later gates.

## Not open

V2 versions remain `1.0.0`. Historical `1.1.0` is not adopted. The runner API is not changed. Windows is the intended artifact target. This assignment does not install PyInstaller or build.
