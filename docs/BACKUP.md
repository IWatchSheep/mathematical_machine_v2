# Backup arrangements

**Status, 2027-01-01.** The next section is the current state. The sections under "Historical setup text" were written on 2026-12-16, before any executable existed. They are kept as a record, and their present tense describes that date.

## Current state

**Accepted implementation and executable.** The PROJECT-01 v1.0.0 executable is built, and native results of all five PROJECT-01 commands are accepted for ten named inputs. The records are [`PROJECT_10_WITH_PROJECT_01.md`](PROJECT_10_WITH_PROJECT_01.md), [`PROJECT_10_P01_COUNT_INTEGRATION.md`](PROJECT_10_P01_COUNT_INTEGRATION.md) and [`PROJECT_10_P01_COUNT_EXTENSION.md`](PROJECT_10_P01_COUNT_EXTENSION.md). The executable is in ignored `dist/`. Git does not store it, so a commit or a push does not back it up.

**Designations.** A designation names a physical device. A drive letter is not an identity, because it changes when a device moves.

| Designation | Content | Device | State on 2026-12-27 |
|---|---|---|---|
| `AUTHOR-BACKUP-DESIGNATION-2026-12-07-01` | Original Mathematical Machine | USB device with the label `BACKUPS` | Located and verified |
| `AUTHOR-BACKUP-DESIGNATION-2026-12-07-02` | Original Mathematical Machine | Internal SATA disk of an earlier computer | Unresolved. The disk is not connected |
| `AUTHOR-V2-BACKUP-DESIGNATION-2026-12-24-03` | PROJECT-01 v1.0.0 of this repository | Internal drive of this computer | Verified |
| `AUTHOR-V2-BACKUP-DESIGNATION-2026-12-24-04` | PROJECT-01 v1.0.0 of this repository | USB device with the label `BACKUPS` | Verified |

Earlier local records of this repository exchanged designations 01 and 02. The table is the corrected identification. Designation 02 is not retired, replaced, or reassigned. That needs the Author's separate approval. Other copies of designation 01 do not take its place.

**Backups of this repository.** On 2026-12-27 the Author authorized new external backups, and on 2026-12-28 one more supplement. On 2027-01-01 the Author authorized more, on the `BACKUPS` USB device only. The folders up to `MMV2-20261228-C58` were made on two devices: the `BACKUPS` USB device and a second external drive. The folders are separate from every designation above, and they have no designation id.

| Folder | Content | State |
|---|---|---|
| `MMV2-20261227` | **Full backup.** The complete project with its ignored files: Git history through `57aff58a95b369b340f45418852e412027b819ae`, the then uncommitted work, the executable, evidence, and review archives | Verified. Restored from both devices and compared with the source. Use it for the executable and the evidence |
| `MMV2-20261227-C42` | Supplement with the committed history through `0b58b3299a796190ae7e795804c3b7eeecc9597d` | **Flawed. Do not use it for a normal restore.** The history is complete, but the bundle has no `HEAD`, so a plain `git clone` checks out no files. It works only with `git clone --branch main` |
| `MMV2-20261227-C42B` | Corrected supplement with the same history | Verified. Cloned from both devices, and all 809 files matched. Older than the next one |
| `MMV2-20261227-C46` | Supplement with the committed history through `66f8349377983cc01dc26145c56b0ba9fed4c875` | Verified. Restored from both devices, and all 810 files matched. Older than the next one |
| `MMV2-20261228-C54` | Supplement with the committed history through `4b600412dd95fb78eb8b0a1e8445abcba63b5cc0`, 11 commits and 844 tracked files, and with private review records and evidence that are not in the full backup. 4,830 files on each device | Verified on 2026-12-28 in Assignment 55. Read back and restored from both devices, and all 844 tracked files matched. Older than the next ones, and still needed for its private records |
| `MMV2-20261228-C58` | Supplement with the committed history through `18981abf6d74e28f02ce0b62e1deddeac41be745`, and with the private review records up to the start of Assignment 60. 357 files, 307,975,772 bytes on each device | Verified on 2026-12-28 in Assignment 60. Read back and restored from both devices. Older than the next one, and still needed for its private records |
| `MMV2-20270101-C74` | Supplement with the committed history through `9a660fea1c627eb8403b9cc99a68aa26ce2bc0ce`, 13 commits and 946 tracked files, with the private review records since `C58` and the exact Windows bytes of the tracked files. 5,577 files, 771,795,112 bytes. SHA-256 of its manifest: `9200ba04d8007a970e172de54b263a5d9ef0950f4b6331fbf84fe2b8844daf61` | **On one device only, the `BACKUPS` USB device.** Verified on 2027-01-01 in Assignment 75: every byte read back, and the complete project restored from the disk and compared, 14,880 files in scope. Older than the next one, and still needed |
| `MMV2-20270101-CANDIDATE78` | Supplement with the **unaccepted** candidate 0.2.0 of PROJECT-02 to PROJECT-10 as it was at the end of Assignment 78: every tracked and new source file with its exact bytes, the candidate programs of Assignments 77 and 78, and the review records since `C74`. 4,888 files, 1,202,635,811 bytes. SHA-256 of its manifest: `5a7b1fcb50c56bf84e01650bb1a1a448c1e3059f528d252a54629cc4ef106ed7` | **On one device only, the `BACKUPS` USB device.** Verified on 2027-01-01 in Assignment 79: every byte read back, and the complete project restored from the disk and compared, 18,877 files. Older than the next one, and still needed |
| `MMV2-20270101-CANDIDATE79` | Supplement with the **unaccepted** candidate 0.3.0 as ChatGPT reviewed it in Assignment 79, before any commit of it: every source file with its exact bytes, its programs, and the review records since `CANDIDATE78`. 2,859 files. SHA-256 of its manifest: `e50b1700bbe6bb57d1d0b2ca0ca27bc8900f971401d7e5cb0f40b801e648bfc4` | **On one device only, the `BACKUPS` USB device.** Verified on 2027-01-01 in Assignment 80: every byte read back, and the complete project restored from the disk and compared, 20,488 files |
| `MMV2-20270101-RELEASE80` | Supplement with the programs 1.0.0, the four commits of Assignment 80, and the review records since `CANDIDATE79`. 2,704 files. SHA-256 of its manifest: `fa1f99be0ff69a33480ea05d72e8f7f0f47b2f76c659940eb4f13269f234109f` | **On one device only, the `BACKUPS` USB device.** Verified on 2027-01-01: every byte read back, and the complete project restored from the disk and compared. Still needed: among these folders only this one holds the programs 1.0.0 of PROJECT-02 to PROJECT-10 |
| `MMV2-20270101-ACCEPTED82` | Supplement with the accepted state, all commits up to `74563fc44241837c67680a9398f4195b74182698`, and the review records since `RELEASE80`. 1,512 files, 288,475,771 bytes. SHA-256 of its manifest: `d19284d849f337af50cc65282d1d481e47cff6f1ed0f406d89dff4d0c97cf430` | **On one device only, the `BACKUPS` USB device.** Verified on 2027-01-01: every byte read back, and the complete project restored from the disk and compared, 22,172 files. Still needed |
| `MMV2-20270101-CHECKPOINTS83` | Supplement with the evidence of the formal checkpoints, the records of the publication, and the archive of the combined review. 3,186 files, 148,529,164 bytes. SHA-256 of its manifest: `ba0570305667ad927f0f309af2281644fb56b5bb74c44f1e18319e7083b6dc7d` | **On one device only, the `BACKUPS` USB device.** Verified on 2027-01-01: every byte read back, and the complete project restored from the disk and compared, 24,074 files |

**One device is enough, by the Author's amendment AM-78-13 of 2027-01-01** ([`AMENDMENTS_79.md`](AMENDMENTS_79.md)). Before it, the Author had accepted one verified external backup instead of two for `C74` alone. The earlier folders were verified on two devices when they were made; the second drive was not opened in Assignment 75, so its present state is not known. The amendment replaces the two locations asked for under "When a future artifact needs a backup" below; the other rules there still hold. One device is less safe than two.

A supplement does not replace the full backup. Among these folders, only the full backup holds the approved program of PROJECT-01. To restore the complete project, all nine folders are needed, in this order:

`MMV2-20261227` → `MMV2-20261228-C54` → `MMV2-20261228-C58` → `MMV2-20270101-C74` → `MMV2-20270101-CANDIDATE78` → `MMV2-20270101-CANDIDATE79` → `MMV2-20270101-RELEASE80` → `MMV2-20270101-ACCEPTED82` → `MMV2-20270101-CHECKPOINTS83`

Follow the restore guide in `MMV2-20270101-CHECKPOINTS83`, or the one in `MMV2-20270101-C74` for the state of that commit. Git does not keep the Windows line endings of 224 tracked files, so the guide lays the exact working files over the clone as the last step. Do not discard an older folder: each holds private files that no later one repeats. The private folders are kept apart from the shareable ones and are never published.

The flawed folders are kept unchanged. The verification is in the local review records for Assignments 41, 42, 46, and 55. Assignment 56 only confirmed that both `C54` folders were present with their recorded manifest. It did not read their content again.

**What these folders do not hold.** They end with the archive of the combined review. The closure of Assignment 84, with the commit that adds this text, goes into one more new folder on the same disk, `MMV2-20270102-CLOSURE84`. It is made after this text and has its own restore guide. It needs all nine folders above. Intermediate files of the program builder were left out; the list is in the folder. The private review archives of Assignments 42, 43, and 44 are not in any of these backups. Their files are kept elsewhere, except their own versions of two local status records and of the archive's file list.

An existing backup is not overwritten, changed, or deleted. A later state needs a new folder and the Author's authorization.

# Historical setup text, 2026-12-16

## What is already preserved

Two permanent designations already exist for the original Mathematical Machine. This repository does not use them as destinations, sources, or verification targets.

| Designation | Role |
|---|---|
| `AUTHOR-BACKUP-DESIGNATION-2026-12-07-01` | External permanent backup |
| `AUTHOR-BACKUP-DESIGNATION-2026-12-07-02` | Internal permanent backup |

Their locations on this computer are kept in the local review record. They are not written into the documents proposed for commit.

Also left untouched:

- the old candidate, read while the setup was drafted;
- the other local copies of the original machine;
- executables, evidence, and history in those trees.

This setup confirmed that those directories exist. It did not list their contents, hash their artifacts, or write into them. The published mathematical study at commit `9a514bd102e96cff7be01a06b848f616cc34263a` is a reference. It is not modified.

## What was checked, and the limit of that check

Existence of a directory is not a content audit. This setup does not reopen Checkpoint A, does not re-verify historical executable fingerprints, and does not claim a new backup of the original machine. The original preservation stands on its existing designations and history.

## This repository, until an artifact exists

There is no executable and no accepted build. The two-location artifact rule therefore has nothing to copy.

The text of this setup lives in the working tree. Its review copy is `CHATGPT_REVIEW.zip` in the project folder, built by the standing rule in [`CHATGPT_REVIEW_HANDOVER.md`](CHATGPT_REVIEW_HANDOVER.md). That zip is a review package, not a backup designation, and it is not placed in either permanent backup. Git ignores it. A replaced review zip is kept under `review/previous/` and is not a permanent backup designation either.

After the Author approves a commit, that commit is the recoverable text history of the approved setup. A git commit does not replace a later two-location backup of an executable. A hash can show that a file changed. A hash cannot restore a lost file.

## When a future artifact needs a backup

Only after the Author authorizes an artifact, and only after the Author names the destinations:

1. The Author chooses two new locations: one outside this repository and off the project drive's working copy, and one off this computer.
2. Neither location is `AUTHOR-BACKUP-DESIGNATION-2026-12-07-01` or `AUTHOR-BACKUP-DESIGNATION-2026-12-07-02`.
3. The Author assigns new designation ids. Those ids, not the private paths, go in the completion record that is committed.
4. Each copy is verified against the artifact's SHA-256 manifest before the artifact is called accepted.
5. An accepted artifact directory is not overwritten. A rebuilt file is a new candidate until its own checks and backup verification succeed.
6. Nothing from the original machine is copied in order to satisfy this rule.

No destination has been chosen, because no artifact exists and the Author has not named one.
