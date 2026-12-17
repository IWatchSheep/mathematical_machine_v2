# Repository layout

**Status: the PROJECT-01 core is published as commit `8929d52f3692a9f23b22ecc32fa18d39d8fdd529`, and the reproducibility correction is commit `5840e1a9927460993178adb9d2cbfa02b7cfff4b`.** That first commit's file list is [`PUBLICATION_PROPOSAL.md`](PUBLICATION_PROPOSAL.md). The INFRA-01 exact exchange is accepted and published. Its file list is [`INFRA_01_PUBLICATION.md`](INFRA_01_PUBLICATION.md). This file does not authorize a runner, a sorter, or PROJECT-02.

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
reference/
  GOVERNING_SOURCES.md
  INFRA_01_GOVERNING_PASSAGES.md
  PROJECT_01_GOVERNING_PASSAGES.md
  PROJECT_01_MATHEMATICS.md
  SETUP_DECISIONS.md
  ROADMAP.md
machine_exchange/
  design/
    REQUIREMENTS.md
    PSEUDOCODE.md
    FLOWCHART.md
    CONSISTENCY.md
    EXPECTED_RESULTS.md
  core.py
  tests/
  evidence/
project01_ordered_units/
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
```

`FLOWCHART.md` is ChatGPT's independent reading of PROJECT-01. `CONSISTENCY.md` records the comparison and the three engineering clarifications. The Author approved that package on 2026-12-17. The five design files are unchanged. `core.py` follows them.

`machine_exchange/` holds the exact-exchange implementation, its tests, and the five approved design documents. Those five documents were not revised to match the program. `core.py` follows them. The interface is `INTERFACE.md`.

The working copy also has a gitignored `review/` directory. It holds assignment reports, the private local record, hash manifests, and retired archives. Those files go into `CHATGPT_REVIEW.zip`. They are not proposed as committed documentation, and the mathematical documents do not depend on opening them. Zip archives are gitignored as well. The standing rule is [`CHATGPT_REVIEW_HANDOVER.md`](CHATGPT_REVIEW_HANDOVER.md).

The PyCharm sample `main.py` is absent. The virtual environment and IDE metadata were already in place and are left as the Author set them. `.venv/` and `.idea/` are ignored by git.

There is no executable and no command-line program.

The directory name is an engineering label for PROJECT-01, whose subject is ordered units. No file from the original implementation is copied into it.

The exact-exchange component is the only infrastructure implemented. A runner, a sorter, and executables appear only when the Author authorizes that stage.

## Commit

The published PROJECT-01 commit is `8929d52f3692a9f23b22ecc32fa18d39d8fdd529`, the forty-three-file list in [`PUBLICATION_PROPOSAL.md`](PUBLICATION_PROPOSAL.md). The INFRA-01 publication is the commit that adds `machine_exchange/`. Its parent is `5840e1a9927460993178adb9d2cbfa02b7cfff4b`, and its file list is [`INFRA_01_PUBLICATION.md`](INFRA_01_PUBLICATION.md). `review/` and zip archives are not in either commit. Private local paths are not written in `docs/`, `reference/`, `machine_exchange/`, or `project01_ordered_units/`. The acceptance fingerprints and the published blob fingerprints for the exchange are in `machine_exchange/evidence/`. A runner, a sorter, and PROJECT-02 are not authorized by this file.
