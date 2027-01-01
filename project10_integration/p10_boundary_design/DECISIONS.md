# Last boundary corrections: decisions

## The Author's decision

On 2026-12-31 the Author wrote: "I accept ChatGPT's independent review of Assignment 70. I choose option A for the producer header and authorize Assignment 71 exactly as proposed." The review's dispositions are recorded as follows. Nothing here says more than the review did.

| Item | Recorded state |
|---|---|
| Producer header, D68-03 | **Option A.** Deferred, not waived. E-D.5 stays pending until an accepted PROJECT-10 artifact exists. No `0.0.0`, no change of INFRA-01. The header described in `../p10_correction_design/REPORT_PRODUCER_PROPOSAL.md` and interface 2.0.0 are not approved |
| AM-66-1 to AM-66-5, AM-67-1, AM-67-2 | intent approved. Technical acceptance of the integrated candidate waits for D70-01 and D70-02 |
| ED-70-6, 6b, 7, 8, 9 | approved: strict separation from the configuration's folder; no error file when the protected places are unknown; no publication without links; every applicable skip keeps a gate pending; evidence from `review/` |
| `machine` and exit 1 for a broken trusted store | approved earlier, kept |
| PROJECT-10 executable | none now |

## Engineering decisions, open to review

- **ED-71-1. Exact types first.** The opened record, its base, its case, and its view are admitted by exact type before one of their fields is read. A right type with wrong values is left to the binding check, which has the older reasons. A field that is missing later is treated as an empty one.
- **ED-71-2. Runner and registries too.** ChatGPT named the case and the view. The same survey showed that a missing or foreign `base` or `runner`, missing request bytes, and missing registries crash as well, a wrong `runner` even after a store write. They are the same defect at the same boundary, so they are corrected here. They are asked after every older reason and before the first write.
- **ED-71-3. An event is not a test.** Set-up and ending of a class or module have a record of their own. The tests that passed keep their outcome.
- **ED-71-4. One explanation only.** A missing test is skipped only if the set-up of its own class or module was skipped, none failed, and no test started.
- **ED-71-5. System identity.** `platform` is not used any more. The words of the field `system` are therefore different from those of Assignment 70. No record depends on them.

## Limits

- A registry that is present but of a wrong kind still gives a failed stage, as before. For the result registry that is after the process. This is a defined outcome and was not changed.
- The trust boundary of `../p10_correction_design/DECISIONS.md` is unchanged: one operator, one thread, and nobody who changes the code or private objects.
- The refusal of Windows to delete a test program after `machine_runner`'s class `Process` is recorded in `review/CLEANUP_PROBE_71_1.txt`. The cause is not established. That package was not changed.
