# Backup arrangements

**Status, 2026-12-28.** The next section is the current state. The sections under "Historical setup text" were written on 2026-12-16, before any executable existed. They are kept as a record, and their present tense describes that date.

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

**Backups of this repository.** On 2026-12-27 the Author authorized new external backups, and on 2026-12-28 one more supplement. Each folder below exists on two devices: the `BACKUPS` USB device and a second external drive. The folders are separate from every designation above, and they have no designation id.

| Folder | Content | State |
|---|---|---|
| `MMV2-20261227` | **Full backup.** The complete project with its ignored files: Git history through `57aff58a95b369b340f45418852e412027b819ae`, the then uncommitted work, the executable, evidence, and review archives | Verified. Restored from both devices and compared with the source. Use it for the executable and the evidence |
| `MMV2-20261227-C42` | Supplement with the committed history through `0b58b3299a796190ae7e795804c3b7eeecc9597d` | **Flawed. Do not use it for a normal restore.** The history is complete, but the bundle has no `HEAD`, so a plain `git clone` checks out no files. It works only with `git clone --branch main` |
| `MMV2-20261227-C42B` | Corrected supplement with the same history | Verified. Cloned from both devices, and all 809 files matched. Older than the next one |
| `MMV2-20261227-C46` | Supplement with the committed history through `66f8349377983cc01dc26145c56b0ba9fed4c875` | Verified. Restored from both devices, and all 810 files matched. Older than the next one |
| `MMV2-20261228-C54` | Supplement with the committed history through `4b600412dd95fb78eb8b0a1e8445abcba63b5cc0`, 11 commits and 844 tracked files, and with private review records and evidence that are not in the full backup. 4,830 files on each device | Verified on 2026-12-28 in Assignment 55. Read back and restored from both devices, and all 844 tracked files matched. This is the recommended supplement |

A supplement does not replace the full backup. Among these folders, only the full backup holds the approved program. To restore the complete project, follow `RESTORE.md` in the older full backup `MMV2-20261227`, and then `RESTORE.md` in `MMV2-20261228-C54`.

The flawed folders are kept unchanged. The verification is in the local review records for Assignments 41, 42, 46, and 55. Assignment 56 only confirmed that both `C54` folders were present with their recorded manifest. It did not read their content again.

**What `C54` does not hold.** It ends at commit `4b600412dd95fb78eb8b0a1e8445abcba63b5cc0`. Private review records written after its content was collected in Assignment 55 are in no external backup listed here. The private review archives of Assignments 42, 43, and 44 are not in any of these backups. Their files are kept elsewhere, except their own versions of two local status records and of the archive's file list.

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
