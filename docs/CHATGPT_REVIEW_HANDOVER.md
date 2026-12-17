# ChatGPT review handover

**Status: standing requirement.** The Author set this rule on 2026-12-16. It applies to every assignment that asks for ChatGPT's review, including this setup.

## One archive

Each handover is a single zip file named `CHATGPT_REVIEW.zip` in the root of this repository. The Author uploads that one file. Review does not depend on collecting separate documents or on uploading more than one archive.

The archive is local until the Author decides to publish it. Git ignores `*.zip`.

## What the archive contains

Include every file ChatGPT needs for an independent review of that assignment:

| Required content | Where it goes |
|---|---|
| Assignment report | `review/`, named for the assignment |
| Mathematical reference documents that the assignment relies on | `reference/` |
| Source code and documentation that the assignment changed or proposes | the paths under review, plus `docs/` |
| Tests and verification results | test files and the recorded results, or a statement in the repository-status file that this assignment has none |
| Supporting evidence | `evidence/` when a component has it, otherwise the report's recorded checks |
| Repository identity and Git status | `review/REPOSITORY_STATUS.md`, captured when the archive is built |
| SHA-256 manifest | `review/FILE_HASHES.txt` |

The manifest lists every other file in the archive. It does not list its own digest. The digest of `CHATGPT_REVIEW.zip` is reported to the Author with the handover. It cannot be stored inside the zip it describes.

If a required class of file does not exist, the repository-status file says so in one explicit line. Silence is not a substitute for that line.

The archive does not contain the virtual environment, IDE metadata, credentials, retired archives, or the zip file itself.

## Preserving the previous archive

Replacing `CHATGPT_REVIEW.zip` keeps the file it replaces.

1. Compute the SHA-256 of the current `CHATGPT_REVIEW.zip`.
2. Copy it to `review/previous/`.
3. Name the copy `CHATGPT_REVIEW_<date>_<assignment>_<first 16 hex digits of its SHA-256>.zip`.
4. Confirm the copy's SHA-256 matches the file that was replaced.
5. Only then write the new `CHATGPT_REVIEW.zip`.

A file in `review/previous/` is not overwritten and is not placed inside the new archive. `review/previous/` is gitignored. These copies are local retention for the Author. They are not a second upload, and they are not one of the permanent backup designations of the original machine.

The old candidate's root `CHATGPT_REVIEW.zip` is a different file. It stays where it is. This procedure never writes to that path.

## Verification before handover

Before telling the Author the archive is ready:

1. Every manifest digest matches the file on disk and the bytes of that entry in the zip.
2. The zip's entry list is exactly the manifest plus `review/FILE_HASHES.txt`.
3. The zip contains no nested zip.
4. The preserved previous archive, if this handover replaced one, still has the digest recorded when it was copied.
5. Count the entries, the byte size, and the SHA-256 of `CHATGPT_REVIEW.zip`.

## What is reported to the Author

- Location of `CHATGPT_REVIEW.zip`.
- File count inside the archive.
- Size in bytes.
- SHA-256 of the archive.

The location of a preserved previous archive is reported in the same message when a replacement happened.
