# P01.describe integration: engineering decisions

**Status: Assignment 61A, corrected design, awaiting ChatGPT's independent review and the Author's design approval. Written by Claude, 2026-12-28.** None is a mathematical statement.

| Id | Decision | Reason | Alternative not chosen |
|---|---|---|---|
| ED-61-1 | Integrate the two source-free witnesses for `n = 4` only | The assignment names them, and the accepted program already answers them | Any describe request. It would need results that are not pinned beforehand |
| ED-61-2 | Extend the one accepted path. A case record has a type, and the type gives the operation | One set of trust rules. Accepted repairs protect both operations | A copy of the path for describe. Two copies can drift apart |
| ED-61-3 | A new record type `DescribeCase`. `CountCase`, `CASE_NAMES`, `approved_case`, and `PLAN_SCOPES` stay as they are | Accepted tests check the exact content of these | New fields or names in the count records |
| ED-61-4 | The expected tables are stored in the record as constants and compared field by field with exact types | The coordinator compares and does not calculate. In Python, true equals 1 | Calculate them. That would put mathematics in the coordinator |
| ED-61-5 | The availability table selects the operation. Exactly one command may be integrated in a run | It is the accepted switch, and the choice is visible | Both operations in one run. It needs two stores and two pairs in one run |
| ED-61-6 | The configuration names the case in `describe_case`, with `describe_request_bytes` and the pair `p01_n4_*` | Container `p01.n4` serves three approved cases, so it cannot select one | Select by the request. A wrong request would silently choose another case |
| ED-61-7 | The two selections must agree. If not: `operation selection mismatch` | A mistaken configuration is refused before any write | Trust one of them |
| ED-61-8 | New scopes D02 and D03 in a separate constant | R02 and R03 name `P01.count`. Using them for describe would change their meaning | Add them to `PLAN_SCOPES` |
| ED-61-9 | D02 holds the ten planned positions and `P01.describe` | It shows the whole planned machine as incomplete. The inventory lists `describe` apart from the ten | Nine positions without the count. That is not the whole machine |
| ED-61-10 | Stores `<base>/p01-describe-n4-cut2/section` and `<base>/p01-describe-comp-31/section`, each with `anchor.json` beside `section` | The path names the owner before the first entry, as in ED-48A-1 | One shared describe store |
| ED-61-11 | The section root limit is 106 characters | `DescribeRequest` is three characters longer than `CountRequest`. The longest path is then exactly 200. Observed: 200 for input, 187 for output | 109. It would pass the accepted path policy |
| ED-61-12 | Three output reasons: chain, block, and properties mismatch | The report says which part is wrong. `count row mismatch` keeps its meaning | One reason |
| ED-61-13 | `sealed_problem` also compares the sealed command with the bound case | Observed: with today's checks, a call changed to `count` during a describe run is refused only after the process was requested. Both commands share one container, so this matters now. In a describe run the value is a constant. A count run keeps the accepted comparison | Rely on the later checks |
| ED-61-14 | `recover_describe` in `real_recover.py`. Accepted `recover` is unchanged | Observed: `recover` opens a describe store with the count view, because the container is the same. So it cannot prove the owner | Change `recover` |
| ED-61-15 | Keep the accepted procedure names, also where one now serves both operations | Accepted tests replace these names | Rename them and edit accepted tests |
| ED-61-16 | Four native launches later: each case with D02, then D03 in the same store | The Author's decision of 2026-12-28. It is the standard of Assignment 50, and it shows a real continuation from 2 to 4 entries | Two launches, one for each case |
| ED-61A-1 | The approved bound case gives the refusal words. Without one, the fixed words of the count are used for both operations | Nothing in an unapproved object may choose an operation. D61-01 | A word chosen by the type or text of the unapproved object |
| ED-61A-2 | The binding holds the immutable call record and its digest. A describe run compares them at every binding check, field `call` or `digest`, and uses only the bound call for the runner and the final check | One rule for all eleven points, with the accepted form of a refusal. The runner starts only what it sealed. D61-02 | Accept a later change of the local object as harmless. Then the evidence `call_digest` could differ from the launch |
| ED-61A-3 | The key table of a ledger entry has roles as keys, and the bundle names come from the case | A table with bundle names is fixed when the file is loaded. D61-03 | Add the describe bundles to one table. Then a foreign bundle would be known to every case |
| ED-61A-4 | Expected rows are constant tuples of pairs. Found rows are the dicts of the accepted `payload_of`. They are compared by column with exact types | Constants cannot change, and the order of columns cannot matter. D61-03 | Dicts as constants. They can be changed during a run |
| ED-61A-5 | The evidence value `availability` stays `bound` | It is the accepted general state. The operation is shown by `plan_scope`, the stage, and the evidence key | `bound-describe` |

## The Author's decisions of 2026-12-28

1. **Launches:** four, for later verification. TEST_PLAN T13 has the order, the stores, and the held pairs. None is authorized now.
2. **The word for the count in D02:** `not-integrated` stays, with the meaning "not integrated in this run's configuration".
3. **Amendments:** AM-61-1, AM-61-2, and AM-61-3 of [`REQUIREMENTS.md`](REQUIREMENTS.md) section 4 are approved.

There is no open question for the Author in this design, and no unresolved mathematical question.

## Observation O61A-1, for a possible later decision

In an accepted **count** run, a deliberately injected change of `opened.call` to `describe`, made before `prepare`, leads to one process request with the command `describe`, and only then to a refusal, `uncertain STORE`. No wrong result is stored. An absent call record ends the run with an exception. No configuration can cause either. Assignment 61A leaves these answers unchanged, and no amendment is proposed. The rule of ED-61A-2 could later be extended to the count, with its own approval.

## Proposed later stages

Each needs its own authorization: ChatGPT's review of this corrected design; the Author's design approval; implementation without a launch; implementation review; native verification; acceptance; publication.
