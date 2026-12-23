# PROJECT-01 planned later stages

**Status: Assignment 21A command-line design corrections.** The Author accepted the library wrapper, authorized Assignment 21, and authorized Assignment 21A. Later stages remain unauthorized.

| Gate | What it would add | What it would not do |
|---|---|---|
| Command-line design approval | Author approval of this package after ChatGPT's flowchart and consistency review | Implementation |
| Command-line implementation | Process adapter around the accepted wrapper, following this design | Packaging, executable, coordinator binding, PROJECT-02 |
| Packaging | Folder artifact, manifest, recorded hashes | Treating a rebuild as the same artifact |
| Executable acceptance | Frozen artifact tests, distinct from source process tests | Real coordinator publication |
| Coordinator extension | Separately reviewed real-mode admission, pins, and invocation path | Changing production coordinator bytes in this assignment |
| Integration | PROJECT-10 real-mode binding of `P01.count` through INFRA-02 and INFRA-03 | Filling the slot with a synthetic fixture; claiming I-20; claiming full-machine complete |
| Publication | Author-authorized commit and push of the accepted integrated stage | §F.8 |

Until the integration gate, T01 remains the unavailability baseline. PROJECT-02 starts only after PROJECT-01 integration is accepted, and only with a separate authorization. The next implementation gate after design approval is the command-line adapter only. The local-marker restriction remains a later compatibility decision if the Author later requires the child to accept every runner-allocated `RUN`.
