# P01.describe integration: revisions

**Status: Assignment 61A, 2026-12-28, written by Claude.** This file records the corrections of the Assignment 61 design. The corrected design awaits ChatGPT's independent review and the Author's design approval.

## 1. History of this folder

| Item | State |
|---|---|
| [`FLOWCHART.md`](FLOWCHART.md), [`CONSISTENCY.md`](CONSISTENCY.md) | Written by ChatGPT as the review of **Assignment 61**, and copied word for word. They judge the design of Assignment 61. They do not say that this corrected design has passed. SHA-256 `cde651c5ffa3d16226924f9281f8c3c219f8a04349571df277625eab6d6f65e4` and `f633cccd430bd183d61d3d47ed166243daf0174a6bafe1a503c8a360b2c192ae` |
| [`MATHEMATICS.md`](MATHEMATICS.md), [`GOVERNING_PASSAGES.md`](GOVERNING_PASSAGES.md), all of [`data/`](data/) | Unchanged from Assignment 61, byte for byte. ChatGPT verified the mathematics independently, and the Author accepted the results on 2026-12-28 |
| The other documents | Corrected. The first versions are kept in the review record and in the Assignment 61 archive |

## 2. Corrections

| Finding | What was wrong | Correction | Tests |
|---|---|---|---|
| **D61-01** | The order of the binding check was only a comment. Four places with the literal count reason had no replacement. A describe pin mismatch would have become `wrong container` | PSEUDOCODE 6: eight numbered steps, type first, the approved **bound** case gives the words, one fixed fallback. PSEUDOCODE 7: exact branches of `run_bound`, `bind_real_stage_plan`, `route_real_count`, `finish_bound_run`, with evidence keys. New `request_differs` checks the exact type before hashing | T2.6, T8.1 to T8.3, T8.9, T8.10 |
| **D61-02** | One test asked for "no process" at points after the process, and `sealed_problem` alone cannot see a call record that is exchanged later | The binding holds the immutable call and its digest. A describe run compares them at every binding check, and uses only the bound call. The sealed command is compared with a constant. Tables for each point and each object are in EXPECTED_RESULTS 8 | T8.4 to T8.8 |
| **D61-03** | The fixed key table `_KEYS` was not listed. The form of the found rows and the comparison were not defined | `_ROLE_KEYS` and `entry_role` replace it. PSEUDOCODE 5 defines the found form, the column sets, and the comparison by column with exact types | T4.1 to T4.6, T7.1, T7.3, T7.4 |
| **D61-04** | Store tests promised more than the rules give | T6 and T9 separate named folders, other ordinary bases, used stores, and empty renamed stores. REQUIREMENTS 5 names the limits. No accepted rule changed | T6.1 to T6.8, T9.3 to T9.5 |

Sources: `INDEPENDENT_REVIEW_61.md`, findings D61-01 to D61-04, and the accepted files `real_trust.py`, `real_count.py`, `real_config.py`, and `real_recover.py` of commit `18981abf6d74e28f02ce0b62e1deddeac41be745`.

## 3. Further changes made by Claude

| Change | Reason |
|---|---|
| `case_reason` and the change of `case_refusal` were removed from the design | The fixed fallback makes them unnecessary. `case_refusal` stays as accepted |
| `candidate_problem` and `store_transaction` are no longer listed as changed | They read no bundle name of their own |
| `_final_check` and `invoke_real_count` use the bound call in a describe run | The model of this correction showed that an absent call record ended a run with an exception. See `STOP_61A_2` in the review record |
| An own empty store answers `trusted head absent` in recovery | The first text could be read as an empty list |
| ED-61-13 no longer says that a count call "always" carries `count` | With an injected fault it may not. See observation O61A-1 in [`DECISIONS.md`](DECISIONS.md) |

**No further change of an accepted count answer is proposed.**

## 4. The Author's decisions of 2026-12-28

1. Amendments AM-61-1, AM-61-2, and AM-61-3 are approved.
2. Four native launches are selected for later verification. They are not authorized now.
3. The word `not-integrated` stays, with its meaning for one run.
4. The independently verified mathematical results are accepted.
