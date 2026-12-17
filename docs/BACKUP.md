# Backup arrangements

**Status: arrangement for review.** This setup creates no backup copy of an artifact. It does not write to either permanent backup.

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
