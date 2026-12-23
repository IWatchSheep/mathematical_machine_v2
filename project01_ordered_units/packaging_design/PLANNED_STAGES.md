# PROJECT-01 planned later stages

**Status: Assignment 24 packaging design registration.** The Author accepted the amended packaging design and authorized this source-checkpoint proposal. Later stages remain unauthorized. The original Assignment 23 stages are preserved in [`previous/assignment-23/PLANNED_STAGES.md`](previous/assignment-23/PLANNED_STAGES.md).

| Gate | What it would add | What it would not do |
|---|---|---|
| Packaging design approval | Registered on 2026-12-23, including OD-23-1 through OD-23-5 and ED-23R-1 through ED-23R-4 | Tool installation, build, commit |
| Source-checkpoint proposal | Isolated exact tree, recipe, lock, and fingerprints | Treating current HEAD as the new CLI source; committing |
| Source checkpoint | Separately authorized immutable commit of the accepted bytes, then a verified checkpoint | Building from an uncommitted working tree |
| Build environment | Separate hash-locked PyInstaller environment after separate authorization | Installing into the source-test environment as the pin; disabling antivirus; source-build fallback |
| Folder candidate build | `--onedir` staging under a unique unused ignored `build/` root | Writing accepted `dist/`; treating a rebuild as the same artifact; using `--noconfirm` to overwrite |
| Comparative onefile candidate | Waived for V2 under OD-23-1 | Accepting onefile from historical evidence alone |
| Candidate tests | Native Windows direct tests against the candidate manifest digest | Treating the candidate digest as a trusted accepted identity |
| Final manifest | Finalize `verification_results` with actual completed outcomes; record both digests | Rewriting a trusted manifest after a failed qualification |
| Executable acceptance | Frozen artifact tests, Windows runner verification, promotion, and timeout cleanup | Real coordinator publication |
| Backup | Two verified copies and a restore test | Private paths in tracked files; touching historical backups |
| Dist placement | Separately authorized unused version path after artifact acceptance | Overwriting an accepted version |
| Coordinator extension | Separately reviewed real-mode admission, pins, and invocation path | Changing production coordinator bytes in this assignment |
| Integration | PROJECT-10 real-mode binding of `P01.count` through INFRA-02 and INFRA-03 | Filling the slot with a synthetic fixture; claiming I-20; claiming full-machine complete |
| Publication | Author-authorized commit and push of the accepted integrated stage | §F.8 |

Until the integration gate, T01 remains the unavailability baseline. PROJECT-02 starts only after PROJECT-01 integration is accepted, and only with a separate authorization.
