# Repository layout

**Status: the PROJECT-01 core is published as commit `8929d52f3692a9f23b22ecc32fa18d39d8fdd529`, and the reproducibility correction is commit `5840e1a9927460993178adb9d2cbfa02b7cfff4b`.** That first commit's file list is [`PUBLICATION_PROPOSAL.md`](PUBLICATION_PROPOSAL.md). The INFRA-01 exact exchange is accepted and published. Its file list is [`INFRA_01_PUBLICATION.md`](INFRA_01_PUBLICATION.md). The INFRA-02 process runner is accepted and published. Its file list is [`INFRA_02_PUBLICATION.md`](INFRA_02_PUBLICATION.md). The Author approved the Assignment 14 amendment and authorized the INFRA-03 implementation on 2026-12-17. Assignment 14C corrects the direct-edge and contribution-kind boundaries from the Assignment 14B review. The Author approved the ED-25 amendment, including the four engineering clarifications, and authorized Assignment 14D on 2026-12-18. On 2026-12-18 ChatGPT recommended acceptance of the INFRA-03 implementation, archive 473 entries, 1,429,371 bytes, SHA-256 `5fb3758acdac33501a79392bc7d7f33c6bbf4bc7bd4dd8bc7fcdef69cc10db9f`, and the Author accepted it. INFRA-03 is published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50`, parent `59ab6b891e69b81302906a5c113db6144f41e15d`, tree `41670119748be61c330b94569e29c3f6242c0050`. ChatGPT independently confirmed that publication. On 2026-12-22 the Author authorized Assignment 16, the PROJECT-10 design, Assignment 16A, the design revision, Assignment 16B, the contract closure, and Assignment 16C, the final design corrections. On the same day the Author accepted the PROJECT-10 design, including ChatGPT's two binding implementation clarifications, and authorized Assignment 17, the PROJECT-10 coordinator implementation. On 2026-12-22 the Author authorized Assignment 17A, the PROJECT-10 implementation corrections. On 2026-12-22 the Author authorized Assignment 17B, the comprehensive trusted-anchor correction. On 2026-12-22 the Author authorized Assignment 17C, the final trusted-anchor boundary corrections. On 2026-12-22 ChatGPT recommended technical acceptance of the PROJECT-10 Integrated Coordinator implementation as the reviewed fixture-verified coordinator, archive 914 entries, 2,967,332 bytes, SHA-256 `b830cf5f356ee5175cbd5ea79df518cfba7b547bfc0caba920a44c92e9157bd2`. The Author accepted that implementation the same day and authorized Assignment 18, the acceptance and publication proposal. The coordinator is published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`. Fixture verification is not real integration. On 2026-12-27 the Author accepted native `P01.count` for `n = 6`, published as commit `0b58b3299a796190ae7e795804c3b7eeecc9597d`. Its parent `57aff58a95b369b340f45418852e412027b819ae` is the PROJECT-01 source checkpoint. On 2026-12-28 the Author accepted native `P01.count` for `n` = 1, 4, and 12, published the same day as commit `eb4ecde1e820e8c9dfe264dd77f6dcc47b089827`. On 2026-12-31 the Author accepted native results for ten named inputs of all five PROJECT-01 commands, one of them through the command `machine`: [`PROJECT_10_WITH_PROJECT_01.md`](PROJECT_10_WITH_PROJECT_01.md). This file does not authorize a commit, a push, or PROJECT-02.

## What is here now

```
.gitattributes
AGENTS.md
README.md
.gitignore
docs/
  REPOSITORY_LAYOUT.md
  CHATGPT_REVIEW_HANDOVER.md
  DEVELOPMENT.md
  VERIFICATION.md
  BACKUP.md
  COMPLETION_RECORD_TEMPLATE.md
  PUBLICATION_PROPOSAL.md
  INFRA_01_PUBLICATION.md
  INFRA_02_PUBLICATION.md
  INFRA_03_PUBLICATION.md
  PROJECT_10_PUBLICATION.md
  PROJECT_10_P01_COUNT_INTEGRATION.md
  PROJECT_10_P01_COUNT_EXTENSION.md
  NONCONFORMANCE_P50_01.md
  NONCONFORMANCE_P52_01.md
  PUBLICATION_STATUS.md
reference/
  GOVERNING_SOURCES.md
  INFRA_01_GOVERNING_PASSAGES.md
  PROJECT_01_GOVERNING_PASSAGES.md
  PROJECT_01_MATHEMATICS.md
  SETUP_DECISIONS.md
  ROADMAP.md
  INFRA_02_GOVERNING_PASSAGES.md
  INFRA_03_GOVERNING_PASSAGES.md
  PROJECT_10_GOVERNING_PASSAGES.md
project10_integration/
  design/
    REQUIREMENTS.md
    PSEUDOCODE.md
    FLOWCHART.md
    CONSISTENCY.md
    EXPECTED_RESULTS.md
    INDEPENDENT_EXPECTATIONS.md
    PROGRESSIVE_VERIFICATION.md
    CONTAINER.md
    FINGERPRINTS.md
    data/
    previous/
  p01_binding_design/
  p01_count_extension_design/
  __init__.py
  records.py
  config.py
  registry.py
  schedule.py
  route_stage.py
  invoke.py
  verify.py
  report.py
  recover.py
  coordinator.py
  real_config.py
  real_count.py
  real_pins.py
  real_recover.py
  real_trust.py
  P01_BINDING.md
  P01_COUNT_EXTENSION.md
  P01_COUNT_EXTENSION_49A.md
  INTERFACE.md
  TRACEABILITY.md
  COMPLETION_RECORD.md
  evidence/
  tests/
machine_sorter/
  design/
    REQUIREMENTS.md
    PSEUDOCODE.md
    FLOWCHART.md
    CONSISTENCY.md
    EXPECTED_RESULTS.md
    FINGERPRINTS.md
    previous/
  __init__.py
  schemas.py
  support.py
  check.py
  generate.py
  container.py
  sort.py
  route.py
  store.py
  demo.py
  INTERFACE.md
  TRACEABILITY.md
  COMPLETION_RECORD.md
  evidence/
  tests/
machine_runner/
  design/
    REQUIREMENTS.md
    PSEUDOCODE.md
    FLOWCHART.md
    CONSISTENCY.md
    EXPECTED_RESULTS.md
    previous/
  evidence/
    DESIGN_FINGERPRINTS.txt
    ACCEPTED_FINGERPRINTS.txt
    PUBLISHED_FINGERPRINTS.txt
  __init__.py
  core.py
  paths.py
  process.py
  demo.py
  INTERFACE.md
  TRACEABILITY.md
  COMPLETION_RECORD.md
  tests/
machine_exchange/
  design/
    REQUIREMENTS.md
    PSEUDOCODE.md
    FLOWCHART.md
    CONSISTENCY.md
    EXPECTED_RESULTS.md
  __init__.py
  core.py
  demo.py
  INTERFACE.md
  TRACEABILITY.md
  COMPLETION_RECORD.md
  tests/
  evidence/
project01_ordered_units/
  design/
    REQUIREMENTS.md
    PSEUDOCODE.md
    FLOWCHART.md
    CONSISTENCY.md
    EXPECTED_RESULTS.md
  integration_design/
  cli_design/
  packaging_design/
  __init__.py
  core.py
  wrapper.py
  cli.py
  demo.py
  INTERFACE.md
  TRACEABILITY.md
  COMPLETION_RECORD.md
  tests/
  evidence/
```

`FLOWCHART.md` is ChatGPT's independent reading of PROJECT-01. `CONSISTENCY.md` records the comparison and the three engineering clarifications. The Author approved that package on 2026-12-17. The five design files are unchanged. `core.py` follows them.

`machine_exchange/` holds the exact-exchange implementation, its tests, and the five approved design documents. Those five documents were not revised to match the program. `core.py` follows them. The interface is `INTERFACE.md`.

The working copy also has a gitignored `review/` directory. It holds assignment reports, the private local record, hash manifests, and retired archives. Those files go into `CHATGPT_REVIEW.zip`. They are not proposed as committed documentation, and the mathematical documents do not depend on opening them. Zip archives are gitignored as well. The standing rule is [`CHATGPT_REVIEW_HANDOVER.md`](CHATGPT_REVIEW_HANDOVER.md).

The PyCharm sample `main.py` is absent. The virtual environment and IDE metadata were already in place and are left as the Author set them. `.venv/` and `.idea/` are ignored by git.

`docs/PROJECT_10_P01_COUNT_INTEGRATION.md` records the accepted native `P01.count` integration for `n = 6`, and `docs/PROJECT_10_P01_COUNT_EXTENSION.md` records it for `n` = 1, 4, and 12. `docs/PROJECT_10_WITH_PROJECT_01.md` records the checkpoint with all five PROJECT-01 commands. Its code, designs, and tests are in `project10_integration/`. The approved executable is in ignored `dist/` and is not a committed file.

The directory name is an engineering label for PROJECT-01, whose subject is ordered units. No file from the original implementation is copied into it.

The exact exchange and the process runner are accepted and published. The runner design was frozen before the Python. `FLOWCHART.md` begins with ChatGPT's independent diagrams. The Assignment 10A, 10B, and 11 revisions are recorded after them. The INFRA-03 design is frozen in `machine_sorter/design/`. `FLOWCHART.md` and `CONSISTENCY.md` begin with ChatGPT's independent text. The Author accepted the implementation on 2026-12-18. It is published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50`. The approved PROJECT-10 design is in `project10_integration/design/`. `FLOWCHART.md` begins with ChatGPT's independent diagrams. `CONSISTENCY.md` begins with ChatGPT's independent review. Assignment 16A, 16B, 16C, and 17 notes are appended after those original bytes. Assignment 17 implements the coordinator library in `project10_integration/`. Assignment 17A corrects that implementation. Assignment 17B corrects the trusted-anchor boundary of that implementation. Assignment 17C corrects the remaining trusted-anchor boundary of that implementation. On 2026-12-22 ChatGPT recommended technical acceptance of that fixture-verified coordinator, and the Author accepted it and authorized Assignment 18. The coordinator is published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`. Fixture verification is not real integration. The native `P01.count` binding for `n = 6` is in the `real_*.py` files, and its approved design is in `project10_integration/p01_binding_design/`. It is published as commit `0b58b3299a796190ae7e795804c3b7eeecc9597d`. Its extension to `n` = 1, 4, and 12 is in the same files and in `real_recover.py`, and the frozen design is in `project10_integration/p01_count_extension_design/`. It was published on 2026-12-28 as commit `eb4ecde1e820e8c9dfe264dd77f6dcc47b089827`. The PROJECT-01 v1.0.0 executable is the only approved executable. Another one appears only when the Author authorizes that stage.

## Commit

The published PROJECT-01 commit is `8929d52f3692a9f23b22ecc32fa18d39d8fdd529`, the forty-three-file list in [`PUBLICATION_PROPOSAL.md`](PUBLICATION_PROPOSAL.md). The INFRA-01 publication is the commit that adds `machine_exchange/`. Its parent is `5840e1a9927460993178adb9d2cbfa02b7cfff4b`, and its file list is [`INFRA_01_PUBLICATION.md`](INFRA_01_PUBLICATION.md). `review/` and zip archives are not in either commit. Private local paths are not written in `docs/`, `reference/`, `machine_exchange/`, or `project01_ordered_units/`. The acceptance fingerprints and the published blob fingerprints for the exchange are in `machine_exchange/evidence/`. The process runner publication is the commit that adds `machine_runner/`. Its parent is `c7d63887af2b6ad21c2684f767e96224d0cd72c5`, and its file list is [`INFRA_02_PUBLICATION.md`](INFRA_02_PUBLICATION.md). The acceptance fingerprints and the published blob fingerprints for the runner are in `machine_runner/evidence/`. The Author accepted the INFRA-03 implementation on 2026-12-18. It is published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50`. The publication file list is [`INFRA_03_PUBLICATION.md`](INFRA_03_PUBLICATION.md). That publication file is a historical snapshot of the proposal and is not rewritten. On 2026-12-22 the Author authorized Assignment 16, the PROJECT-10 design, Assignment 16A, the design revision, Assignment 16B, the contract closure, and Assignment 16C, the final design corrections. On the same day the Author accepted the PROJECT-10 design, including ChatGPT's two binding implementation clarifications, and authorized Assignment 17, the PROJECT-10 coordinator implementation. On 2026-12-22 the Author authorized Assignment 17A, the PROJECT-10 implementation corrections. On 2026-12-22 the Author authorized Assignment 17B, the comprehensive trusted-anchor correction. On 2026-12-22 the Author authorized Assignment 17C, the final trusted-anchor boundary corrections. On 2026-12-22 ChatGPT recommended technical acceptance of the PROJECT-10 Integrated Coordinator implementation as the reviewed fixture-verified coordinator, archive 914 entries, 2,967,332 bytes, SHA-256 `b830cf5f356ee5175cbd5ea79df518cfba7b547bfc0caba920a44c92e9157bd2`. The Author accepted that implementation the same day and authorized Assignment 18, the acceptance and publication proposal. The coordinator is published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`. Its file list is [`PROJECT_10_PUBLICATION.md`](PROJECT_10_PUBLICATION.md), a historical snapshot of the proposal. Commit `57aff58a95b369b340f45418852e412027b819ae` is the PROJECT-01 source checkpoint, and commit `0b58b3299a796190ae7e795804c3b7eeecc9597d` adds the native `P01.count` integration for `n = 6`. Commit `eb4ecde1e820e8c9dfe264dd77f6dcc47b089827` adds `n` = 1, 4, and 12, and commit `4b600412dd95fb78eb8b0a1e8445abcba63b5cc0` is its documentation correction. Assignment 56 published both on 2026-12-28. Fixture verification is not real integration. This file does not authorize a commit, a push, or PROJECT-02.
