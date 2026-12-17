# INFRA-02 publication

**Date:** 2026-12-17  
**Status: this list is the publication of the accepted process runner.** The parent commit is `c7d63887af2b6ad21c2684f767e96224d0cd72c5`. The commit SHA and the tree SHA are reported with the handover. A file in this commit cannot contain that commit's own SHA.

ChatGPT gave independent technical acceptance on 2026-12-17 of the archive with 318 entries, 895,244 bytes, and SHA-256 `829b791c67aec373e98aed6c4a815626fd8001b6b2778aeab15597b6275a0c83`. The Author accepted the implementation the same day and authorized this publication. RUN-01 and RUN-02 are closed.

## What the commit contains

`machine_runner/core.py`, `paths.py`, and `process.py`, the test child, and the five files in `machine_runner/design/` are the bytes in that accepted archive. PROJECT-01 files and INFRA-01 files already published in `c7d63887af2b6ad21c2684f767e96224d0cd72c5` are unchanged. Acceptance registration updates the status sentences, `machine_runner/COMPLETION_RECORD.md`, `machine_runner/INTERFACE.md`, and the fingerprint comparison in `machine_runner/tests/test_runner.py`. That comparison accepts the accepted working-tree bytes or the published LF bytes. The runner behavior, the ten statuses, the twenty-three comparisons, and the HMAC vectors are unchanged.

```
.gitattributes
.gitignore
AGENTS.md
README.md
docs/BACKUP.md
docs/CHATGPT_REVIEW_HANDOVER.md
docs/COMPLETION_RECORD_TEMPLATE.md
docs/DEVELOPMENT.md
docs/INFRA_01_PUBLICATION.md
docs/INFRA_02_PUBLICATION.md
docs/PUBLICATION_PROPOSAL.md
docs/REPOSITORY_LAYOUT.md
docs/VERIFICATION.md
machine_exchange/COMPLETION_RECORD.md
machine_exchange/INTERFACE.md
machine_exchange/TRACEABILITY.md
machine_exchange/__init__.py
machine_exchange/core.py
machine_exchange/demo.py
machine_exchange/design/CONSISTENCY.md
machine_exchange/design/EXPECTED_RESULTS.md
machine_exchange/design/FLOWCHART.md
machine_exchange/design/PSEUDOCODE.md
machine_exchange/design/REQUIREMENTS.md
machine_exchange/design/previous/assignment-07/EXPECTED_RESULTS.md
machine_exchange/design/previous/assignment-07/PSEUDOCODE.md
machine_exchange/design/previous/assignment-07/README.md
machine_exchange/design/previous/assignment-07/REQUIREMENTS.md
machine_exchange/design/previous/assignment-07a/CONSISTENCY.md
machine_exchange/design/previous/assignment-07a/EXPECTED_RESULTS.md
machine_exchange/design/previous/assignment-07a/FLOWCHART.md
machine_exchange/design/previous/assignment-07a/PSEUDOCODE.md
machine_exchange/design/previous/assignment-07a/README.md
machine_exchange/design/previous/assignment-07a/REQUIREMENTS.md
machine_exchange/evidence/ACCEPTED_FINGERPRINTS.txt
machine_exchange/evidence/DESIGN_FINGERPRINTS.txt
machine_exchange/evidence/PUBLISHED_FINGERPRINTS.txt
machine_exchange/evidence/witness_check.py
machine_exchange/tests/__init__.py
machine_exchange/tests/oracle.py
machine_exchange/tests/test_exchange.py
machine_runner/COMPLETION_RECORD.md
machine_runner/INTERFACE.md
machine_runner/TRACEABILITY.md
machine_runner/__init__.py
machine_runner/core.py
machine_runner/demo.py
machine_runner/design/CONSISTENCY.md
machine_runner/design/EXPECTED_RESULTS.md
machine_runner/design/FLOWCHART.md
machine_runner/design/PSEUDOCODE.md
machine_runner/design/REQUIREMENTS.md
machine_runner/design/previous/assignment-10b/CONSISTENCY.md
machine_runner/design/previous/assignment-10b/EXPECTED_RESULTS.md
machine_runner/design/previous/assignment-10b/FLOWCHART.md
machine_runner/design/previous/assignment-10b/PSEUDOCODE.md
machine_runner/design/previous/assignment-10b/REQUIREMENTS.md
machine_runner/design/previous/chatgpt-assignment-10/CONSISTENCY.md
machine_runner/design/previous/chatgpt-assignment-10/FLOWCHART.md
machine_runner/design/previous/chatgpt-assignment-10/INDEPENDENT_EXPECTED_RESULTS.md
machine_runner/design/previous/chatgpt-assignment-10/SHA256SUMS.txt
machine_runner/design/previous/chatgpt-assignment-10/VERIFICATION.txt
machine_runner/evidence/ACCEPTED_FINGERPRINTS.txt
machine_runner/evidence/DESIGN_FINGERPRINTS.txt
machine_runner/evidence/PUBLISHED_FINGERPRINTS.txt
machine_runner/paths.py
machine_runner/process.py
machine_runner/tests/__init__.py
machine_runner/tests/fixture_child.c
machine_runner/tests/test_runner.py
project01_ordered_units/COMPLETION_RECORD.md
project01_ordered_units/INTERFACE.md
project01_ordered_units/TRACEABILITY.md
project01_ordered_units/__init__.py
project01_ordered_units/core.py
project01_ordered_units/demo.py
project01_ordered_units/design/CONSISTENCY.md
project01_ordered_units/design/EXPECTED_RESULTS.md
project01_ordered_units/design/FLOWCHART.md
project01_ordered_units/design/PSEUDOCODE.md
project01_ordered_units/design/REQUIREMENTS.md
project01_ordered_units/evidence/ACCEPTANCE_SUITE.txt
project01_ordered_units/evidence/ACCEPTED_FINGERPRINTS.txt
project01_ordered_units/evidence/DEMO_RUN.txt
project01_ordered_units/evidence/DESIGN_FINGERPRINTS.txt
project01_ordered_units/evidence/ENVIRONMENT.txt
project01_ordered_units/evidence/EXTENDED_CHECK.md
project01_ordered_units/evidence/EXTENDED_CHECK_RUN.txt
project01_ordered_units/evidence/INDEPENDENT_CHECK.txt
project01_ordered_units/evidence/PUBLISHED_FINGERPRINTS.txt
project01_ordered_units/evidence/RECORD_BOUNDARY_BEFORE.txt
project01_ordered_units/evidence/REVIEW_RESULTS.txt
project01_ordered_units/evidence/SUBCLASS_REJECTION_BEFORE.txt
project01_ordered_units/evidence/TEST_RUN.txt
project01_ordered_units/evidence/VERIFICATION_RECORD.md
project01_ordered_units/evidence/extended_check.py
project01_ordered_units/evidence/independent_check.py
project01_ordered_units/tests/__init__.py
project01_ordered_units/tests/oracle.py
project01_ordered_units/tests/test_project01.py
reference/GOVERNING_SOURCES.md
reference/INFRA_01_GOVERNING_PASSAGES.md
reference/INFRA_02_GOVERNING_PASSAGES.md
reference/PROJECT_01_GOVERNING_PASSAGES.md
reference/PROJECT_01_MATHEMATICS.md
reference/ROADMAP.md
reference/SETUP_DECISIONS.md
```

## Excluded from the commit

| Excluded | Reason |
|---|---|
| `.git/` | Git metadata. This publication does not change Git configuration |
| `.venv/` | Virtual environment |
| `.idea/` | IDE metadata |
| `__pycache__/`, `*.pyc` | Generated bytecode |
| `review/` | Local review record, including private paths, assignment reports, and retired archives |
| `*.zip` | Generated archives, including `CHATGPT_REVIEW.zip` and `review/previous/` |

No credential file and no private local path is in the list above.

## Line endings

`.gitattributes` stores text as LF, and a checkout materializes those LF bytes. `evidence/PUBLISHED_FINGERPRINTS.txt` records the working-tree digest and the blob digest of every other file in this commit. `identical` means the two byte strings are equal and contain no CR. `crlf_to_lf` means the blob is the working-tree byte string with each CRLF reduced to LF, and the blob contains no CR. A byte string that matches neither digest is not this publication.

## What this commit does not start

No INFRA-03, universal sorter, command-line program, executable, or PROJECT-02.

## Commit message

```
Publish the accepted INFRA-02 process runner.

The runner and the five frozen design documents are the bytes ChatGPT and the Author accepted. No sorter, command-line program, or PROJECT-02 is included.
```
