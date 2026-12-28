# P01.count extension: approval record

**Status: approved by the Author on 2026-12-28, with binding clarifications BC-48A-1 and BC-48A-2, and frozen before implementation. Written by Claude.**

| Item | The Author's decision |
|---|---|
| Assignment 48A design, archive SHA-256 `3d07b7628017c84377a565ca48be66ce43bfdd62bb54e487be70251c21abdaa1` | Approved, including BC-48A-1 and BC-48A-2 |
| Amendment ED-48A-2, `n = 6` refuses the folders of the new cases | Approved separately |
| Prime inputs | Left for a later assignment |
| Six native verification launches | Planned for a later stage. Not authorized |
| Assignment 49 | Authorized: offline implementation only |
| Launch, rebuild, commit, push | Not authorized |

The clarifications are in [`CONSISTENCY_48A_ADDENDUM.md`](CONSISTENCY_48A_ADDENDUM.md), ChatGPT's text, unchanged. They govern this package.

## How Claude reads three details of BC-48A-1

The addendum leaves these small points open. Each reading refuses in every case. They are listed so that the implementation review can check them.

| Id | Point | Reading |
|---|---|---|
| R49-1 | The refusal kind for an unapproved record before the plan is admitted. The addendum gives a kind for a view mismatch there, but not for this | `ConfigurationRefusal`, `wrong container`, as for a view mismatch. No ledger has been read, and every accepted refusal at that point is of this kind |
| R49-2 | Evidence when the request bytes themselves change after admission | None, as in accepted routing. The field is given when the case record differs |
| R49-3 | A case fault found after report encoding, when encoding was also refused | The case fault, because no report may leave a run without trust |

## Freeze

`FROZEN.txt` lists the size and SHA-256 of every other file in this folder. It was written before any production code of Assignment 49. A later change of a listed file needs a new design review.
