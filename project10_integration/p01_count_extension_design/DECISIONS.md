# P01.count extension: engineering decisions and questions

**Status: approved by the Author on 2026-12-28, with binding clarifications BC-48A-1 and BC-48A-2, and frozen before implementation. Written by Claude. The questions at the end are answered in `APPROVAL.md`.** None is a mathematical statement.

ChatGPT recommended approval of ED-48-1, 2, 3, 4, 6, and 7, and recommended ED-48-11. It asked for conditions or a revision for ED-48-5, 8, 9, 10, and 12. Those five were revised. The Author approved all of them, ED-48A-1 to ED-48A-6, and separately amendment ED-48A-2, on 2026-12-28.

| Id | Decision | Reason | Alternative not chosen |
|---|---|---|---|
| ED-48-1 | Extend to `n` = 1, 4, and 12 only | These are the other inputs of the accepted executable. No rebuild is needed | New inputs with a rebuild. See question 1 |
| ED-48-2 | Keep one immutable record for each case, in `real_pins.py`. The `n = 6` record is built from the accepted constants when it is asked for | Every fingerprint of a case stays together. An accepted test changes one `n = 6` constant for a moment, and a record built once would miss that | Compute the expected counts. That would put mathematics in the coordinator |
| ED-48-3 | Select the case by the container keys of the trusted configuration: `p01_n1_`, `p01_n4_`, `p01_n6_`, or `p01_n12_`, each with `rule_bytes` and `architecture_bytes`. Exactly one pair | The accepted `n = 6` configuration stays valid without change. The choice is visible | Select by the request. A wrong request would then silently choose another case |
| ED-48-4 | Keep the two approved `MachineRequest` documents. `n` stays in the trusted CountRequest | The request format has no `n`. Adding one would change accepted rules | A new request format |
| ED-48-5, revised | One case for each run, and a separate section root and anchor for each case. ED-48A-1 enforces the assignment | A ledger check alone cannot say who owns an empty store | One shared store. It would need a new recovery interface |
| ED-48-6 | The section root limit is 109 characters for `n` = 1, 4, and 6, and 108 for `n = 12` | The name `p01.n12` is one character longer. The longest path, a temporary file, adds 92 characters, not 91, and the path policy allows 200. A run at 109 did complete in the design check, so 108 follows the policy and not a failure | 108 for all. That would change accepted `n = 6` behavior |
| ED-48-7 | Add no field to the report or the evidence. `count_request_sha256` identifies the case | The evidence of `n = 6` stays identical | Add `n` to the evidence |
| ED-48-8, replaced | The case is a required argument, or `opened.case`. There is no default. The Assignment 48 text had an `n = 6` default | A forgotten case must fail as a programming fault, not by a chance mismatch | A default, or a global current case |
| ED-48-9, revised | Keep four legacy `n = 6` entry points: `p01_n6_container_view`, `layout_problem`, `real_trust.admit_real_ledger`, and `entry_problem`. Each names `n = 6` explicitly. The bound path never calls them | Accepted tests and recovery instructions use them | Rename them and edit accepted tests |
| ED-48-10, revised | Keep every accepted refusal reason and distinction. Add one reason, in ED-48A-4 | No second meaning for an accepted reason | New reasons for an unsupported `n` |
| ED-48-11 | Verify each new case natively in both plans: six launches, R02 and R03 for 1, 4, and 12 | It is the standard that `n = 6` met | Three launches, R03 only |
| ED-48-12, revised | The operator still lists the other stores in `reserved_roots`. This is a second protection and not the guarantee | The coordinator cannot know that the list is complete | Rely on the list alone |
| ED-48A-1 | A store of `n` = 1, 4, or 12 must be `<base>/p01-n1/section`, `<base>/p01-n4/section`, or `<base>/p01-n12/section`, with `anchor.json` beside `section`. No folder above it may be a case folder or hold a `ledger` or `sections` entry | The path names the owner before the first entry. No setting can be forgotten | A marker file in the store: the accepted ledger check refuses extra files. A list of stores in the configuration: it could be incomplete or differ between runs |
| ED-48A-2 | **Amendment of accepted behavior, for separate approval.** `n = 6` refuses a section root or anchor inside `p01-n1`, `p01-n4`, or `p01-n12`, with `unsafe path` | Without it, an `n = 6` run could take an empty store of a new case. The next run of the new case would refuse, so nothing wrong is accepted, but the store is lost | Leave `n = 6` unchanged and make this the operator's duty |
| ED-48A-3 | Trust a case record only if its exact type and every field equal the approved record | It refuses made-up, changed, and mixed records. A Python Boolean equals 1, so the exact type matters | Compare object identity. The `n = 6` record is built on request, so that would refuse a genuine record |
| ED-48A-4 | One new reason, `count case not approved`, as `TrustRefusal`. No configuration can reach it | It reports a programming fault without using an accepted reason | Raise an exception and lose the evidence of the run |
| ED-48A-5 | The third argument of `output_problem` becomes `opened`, which holds the registry and the case | An accepted test replaces this procedure by one with exactly three arguments | A fourth argument. That accepted test would fail |
| ED-48A-6 | Add `recover_count` in a new file, `real_recover.py`. Accepted `recover` is not changed. A count store of a new case is recovered only through `recover_count`; `n = 6` may use either | It closes the counterexample without an amendment | Change `recover`. That would alter accepted fixture and `n = 6` recovery |

## Questions for the Author

1. **Prime inputs.** The assignment asks for prime cases. The mathematics is complete, but the accepted executable cannot count any prime. The proposal is to extend to 1, 4, and 12 now, and to treat primes as a separate, later assignment. That later work would need new containers for the chosen `n`, a changed PROJECT-01 inventory, a new version, a rebuild, and new qualification. The accepted version 1.0.0 would stay unchanged. If the Author wants it, the inputs 2, 3, 5, 7, and 8 would complete the range 1 to 8 that P01.V8 tests.
2. **Launches.** Whether to authorize six launches or three, at the later verification stage. This assignment authorizes none.

3. **Amendment ED-48A-2.** Whether `n = 6` should refuse the folders of the new cases. It is recommended. No accepted store uses such a folder. If it is declined, everything else in the design still holds, and the operator keeps `n = 6` out of those folders.

ChatGPT recommends the scope 1, 4, and 12 now, primes later, and six launches. There is no unresolved mathematical question.

## Proposed later stages

Each needs its own authorization: ChatGPT's design review; the Author's design approval; implementation without a launch; implementation review; native verification; acceptance; and publication.
