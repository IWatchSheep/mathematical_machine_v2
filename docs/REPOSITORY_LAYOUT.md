# Repository layout

**Status: description of the working tree after acceptance of the PROJECT-01 mathematical core on 2026-12-17.** No commit is authorized. The first commit is proposed in [`PUBLICATION_PROPOSAL.md`](PUBLICATION_PROPOSAL.md).

## What is here now

```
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
  PROJECT_01_GOVERNING_PASSAGES.md
  PROJECT_01_MATHEMATICS.md
  SETUP_DECISIONS.md
  ROADMAP.md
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

`FLOWCHART.md` is ChatGPT's independent reading. `CONSISTENCY.md` records the comparison and the three engineering clarifications. The Author approved that package on 2026-12-17. The five design files are unchanged. `core.py` follows them.

The working copy also has a gitignored `review/` directory. It holds assignment reports, the private local record, hash manifests, and retired archives. Those files go into `CHATGPT_REVIEW.zip`. They are not proposed as committed documentation, and the mathematical documents do not depend on opening them. Zip archives are gitignored as well. The standing rule is [`CHATGPT_REVIEW_HANDOVER.md`](CHATGPT_REVIEW_HANDOVER.md).

The PyCharm sample `main.py` is absent. The virtual environment and IDE metadata were already in place and are left as the Author set them. `.venv/` and `.idea/` are ignored by git.

There is no executable and no command-line program.

The directory name is an engineering label for PROJECT-01, whose subject is ordered units. No file from the original implementation is copied into it.

Later projects, shared exchange code, a runner, fixtures, and executables appear only when the Author authorizes that stage.

## Commit

No commit is authorized. The proposed file list is [`PUBLICATION_PROPOSAL.md`](PUBLICATION_PROPOSAL.md). `review/` and zip archives stay out of that proposal. Private local paths are not written in `docs/`, `reference/`, or `project01_ordered_units/`. The acceptance fingerprints and the acceptance-suite log are in `project01_ordered_units/evidence/`, so they remain in the proposed tree. The gitignored review archive is not their only copy.
