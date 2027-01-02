# Publication status, and how to read older records

**Status at the publication checkpoint of Assignment 56, 2026-12-28.** This file clarifies records that keep their original wording or their original bytes. It changes no acceptance, design, or evidence, and it authorizes nothing.

## Published commits

All are on `main` at `https://github.com/IWatchSheep/mathematical_machine_v2`. The table ends with that checkpoint. A later commit is not listed here, and the Git history shows it.

| Content | Commit |
|---|---|
| PROJECT-01 mathematical core | `8929d52f3692a9f23b22ecc32fa18d39d8fdd529` |
| PROJECT-01 reproducibility correction, with `.gitattributes` | `5840e1a9927460993178adb9d2cbfa02b7cfff4b` |
| Exact exchange, INFRA-01 | `c7d63887af2b6ad21c2684f767e96224d0cd72c5` |
| Process runner, INFRA-02 | `59ab6b891e69b81302906a5c113db6144f41e15d` |
| Universal sorter, INFRA-03 | `1f4160b6feecd831975e5ad2f7a2c68d187f3f50` |
| PROJECT-10 fixture-verified coordinator | `07d22b437ecfb104957cde2c5c331576dacc2d12` |
| PROJECT-01 source checkpoint | `57aff58a95b369b340f45418852e412027b819ae` |
| Native `P01.count` integration, `n = 6` | `0b58b3299a796190ae7e795804c3b7eeecc9597d` |
| Documentation corrections of 2026-12-27 | `66f8349377983cc01dc26145c56b0ba9fed4c875` |
| Native `P01.count` integration, `n` = 1, 4, and 12, accepted on 2026-12-28 | `eb4ecde1e820e8c9dfe264dd77f6dcc47b089827` |
| Documentation correction for that extension | `4b600412dd95fb78eb8b0a1e8445abcba63b5cc0` |

Assignment 56 published the last two commits on 2026-12-28 with one normal push. The record of the extension is [`PROJECT_10_P01_COUNT_EXTENSION.md`](PROJECT_10_P01_COUNT_EXTENSION.md).

The checkpoint "PROJECT-10 with PROJECT-01" was prepared on 2026-12-31: [`PROJECT_10_WITH_PROJECT_01.md`](PROJECT_10_WITH_PROJECT_01.md).

That checkpoint was published on 2027-01-01 as commit `9a660fea1c627eb8403b9cc99a68aa26ce2bc0ce`.

The Author accepted PROJECT-02 through PROJECT-10, version 1.0.0, on 2027-01-01 and authorized the publication of their source: [`ACCEPTANCE_82.md`](ACCEPTANCE_82.md). It was published as commit `74563fc44241837c67680a9398f4195b74182698`. The Author accepted the complete abstract machine under README §F.8 on 2027-01-02: [`COMPLETION_84.md`](COMPLETION_84.md).

## Records that keep their original wording

These records say that a publication, a commit, or an acceptance is still open. That was true when they were written. They are kept as they are, and the table above gives the current state.

| Record | Kind |
|---|---|
| The `design/` folders of PROJECT-02 to PROJECT-09 and of `project10_full_machine/` | Design documents as ChatGPT reviewed them. They call version 1.0.0 provisional. [`ACCEPTANCE_82.md`](ACCEPTANCE_82.md) gives the current state |
| `RELEASE_80.md`, `CHECKPOINTS_80.md`, `VERIFICATION_81.md`, and the older `CANDIDATE_*` and `AMENDMENTS_*` files here | Reports of each assignment, written before the acceptance |
| `ACCEPTANCE_82.md` | The acceptance of the nine components, written before the formal checkpoints. [`COMPLETION_84.md`](COMPLETION_84.md) gives the current state |
| `machine_sorter/evidence/ACCEPTANCE.md`, `project10_integration/evidence/ACCEPTANCE.md` | Acceptance evidence, written before the publication commit |
| `machine_sorter/design/amendments/ed-25/APPROVAL.md` | Design approval |
| `docs/PUBLICATION_PROPOSAL.md`, `docs/INFRA_01_PUBLICATION.md`, `docs/INFRA_02_PUBLICATION.md`, `docs/INFRA_03_PUBLICATION.md`, `docs/PROJECT_10_PUBLICATION.md` | File lists of each publication proposal |
| `project10_integration/P01_COUNT_EXTENSION.md`, `project10_integration/P01_COUNT_EXTENSION_49A.md` | Implementation records, written before the native launches. They say that acceptance is open and that only `n = 6` is accepted. [`PROJECT_10_P01_COUNT_EXTENSION.md`](PROJECT_10_P01_COUNT_EXTENSION.md) gives the current state |
| `project10_integration/p01_call_protection_design/`, `p01_operations_design/`, `coordinator_completion_design/`, `p10_correction_design/`, `p10_boundary_design/`, and `p01_count_call_binding_design/` | Designs of Assignments 64 to 71. They say that a review or an acceptance is open. [`PROJECT_10_WITH_PROJECT_01.md`](PROJECT_10_WITH_PROJECT_01.md) gives the current state |
| `project10_integration/P01_DESCRIBE.md` | Implementation map of Assignment 62, with a note on its present state |
| Files in a `design/` or `*_design/` folder, or a `previous/` folder | Frozen designs, proposals, and earlier versions |
| `project01_ordered_units/COMPLETION_RECORD.md`, on Assignment 06A | The correction it calls proposed is published as `5840e1a9927460993178adb9d2cbfa02b7cfff4b` |
| `project01_ordered_units/COMPLETION_RECORD.md`, on ChatGPT's comparison | Section 3 calls it still open. The first paragraph of the same record states ChatGPT's technical acceptance of 2026-12-17 |

## Fingerprint lists

A fingerprint list records the bytes of one acceptance, one proposal, or one commit. It is not a list of the present files, and it is not edited when a document changes later. To check a list, extract the commit it belongs to.

| List | Describes |
|---|---|
| `ACCEPTED_FINGERPRINTS.txt`, `DESIGN_FINGERPRINTS.txt` in an `evidence/` folder | The accepted files and the frozen design |
| `PUBLISHED_FINGERPRINTS.txt` in an `evidence/` folder | The publication commit of that component |
| `project01_ordered_units/packaging_design/CHECKPOINT_FINGERPRINTS.txt` | The source checkpoint `57aff58a95b369b340f45418852e412027b819ae` |

Assignment 45 corrected only status wording and notes in the eight documents below. No interface contract, requirement, or quotation changed. Their present bytes therefore differ from the older lists. The older bytes remain in commit `0b58b3299a796190ae7e795804c3b7eeecc9597d` and the commits before it, with these SHA-256 values:

| Document | SHA-256 before the correction, as stored by Git |
|---|---|
| `machine_sorter/INTERFACE.md` | `ac12657cdcf4d0a6488025a00e4542e3b148db1e1626c50d3d401c456fe19584` |
| `machine_sorter/TRACEABILITY.md` | `ec9a044552b6b743a154ae1a11da14283bfb146c15993d74719d0fc902ca46ea` |
| `machine_sorter/COMPLETION_RECORD.md` | `ddaf11cf29d15de52354a3627bc5d35868a6af59918df733991ad3d42837f7f1` |
| `project10_integration/INTERFACE.md` | `3911da2cb34ef74269bbd0e632d01b782f49f5283d3c5cd0e56b86060abe4bc4` |
| `project10_integration/TRACEABILITY.md` | `3fd34f91c42a1cfbbc69331d4356d1d95cb4436db396761c1e312cee1dc6d5e3` |
| `project10_integration/COMPLETION_RECORD.md` | `fd87ed2ea6af6e29050b4bc18e48e12c6676f5c40b0d85ba96b37bd6a3d7109d` |
| `reference/INFRA_03_GOVERNING_PASSAGES.md` | `278d7c2bc04ba487e49ecae05d9e19041eb535bd3bbc9d0c78cd81575f2e8297` |
| `reference/PROJECT_10_GOVERNING_PASSAGES.md` | `51b5ff1c2f644db38da8090e392a2cddcc3ef83b29d20cda8f8a1daf6735bc85` |

On 2026-12-28 a second correction of status wording, commit `4b600412dd95fb78eb8b0a1e8445abcba63b5cc0`, changed three of these eight documents again: `project10_integration/INTERFACE.md`, `project10_integration/COMPLETION_RECORD.md`, and `reference/PROJECT_10_GOVERNING_PASSAGES.md`. Their bytes between the two corrections are in commit `eb4ecde1e820e8c9dfe264dd77f6dcc47b089827`.

Assignment 57 prepared a third correction, of publication and backup status only. It changes `project10_integration/INTERFACE.md` and `reference/PROJECT_10_GOVERNING_PASSAGES.md` again. Their bytes between the second and the third correction are in commit `4b600412dd95fb78eb8b0a1e8445abcba63b5cc0`.

Assignment 73 corrected status wording in `project10_integration/INTERFACE.md`, `TRACEABILITY.md`, and `COMPLETION_RECORD.md`, and in `reference/PROJECT_10_GOVERNING_PASSAGES.md`. The first three also have additions of Assignments 65 to 71. Their bytes before that are in commit `18981abf6d74e28f02ce0b62e1deddeac41be745`.

No test checks the bytes of these eight documents. The files that tests do check, the frozen designs and the locked source files, are unchanged.

## Records of procedural exceptions

| Record | Content |
|---|---|
| [`NONCONFORMANCE_P50_01.md`](NONCONFORMANCE_P50_01.md) | Work continued after a failed preflight in Assignment 50. The record also holds the rules for review scripts |
| [`NONCONFORMANCE_P52_01.md`](NONCONFORMANCE_P52_01.md) | Work continued after a reading command hung in Assignment 52 |
| [`NONCONFORMANCE_P72_01.md`](NONCONFORMANCE_P72_01.md) | Part of a rehearsal was done after the launches of Assignment 72 |

The Author accepted each one as a single exception. None authorizes a similar deviation.
