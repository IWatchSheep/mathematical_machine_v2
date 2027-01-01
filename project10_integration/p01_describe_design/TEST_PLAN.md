# P01.describe integration: proposed tests

**Status: Assignment 61A, corrected design, awaiting ChatGPT's independent review and the Author's design approval. Written by Claude, 2026-12-28. Not written as project tests.** Tests T1 to T12 are offline. They use controlled stand-in output and never start `project01.exe`. T13 is the later native verification, and it needs its own authorization. "Both cases" means `describe_n4_cut2` and `describe_comp_31`. "Both scopes" means D02 and D03. "The table" means the named section of [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md). A passing test is not a proof.

## T1. Mathematics and fingerprints

| Id | Test | Expected |
|---|---|---|
| T1.1 | For N = 1 to 8, list cut sets, and compositions separately. Cuts to composition to cuts, and composition to cuts to composition | Identities; `2^(N−1)` of each |
| T1.2 | V1, V2, and V4 on every one of them | True; `block_length` exactly for equal ones, and it divides N |
| T1.3 | Build both requests and results without the core | The bytes of `EXPECTED_RESULTS.md` |
| T1.4 | Compare every field of both records with the design and the data, with exact types | Equal |
| T1.5 | Malformed cuts: 0, 4, 5, −1, repeated, falling, Boolean, fraction, text; `n` = 0 | Refused by the accepted wrapper, and by the test's own rules |
| T1.6 | Malformed compositions: empty, 0, negative, Boolean, fraction, text; both forms together | The same |
| T1.7 | Search the binding for an import of the core or a calculation of cuts or lengths | None |
| T1.8 | `n4_cut2` differs from a composition request (2, 2), and `comp_31` from a chain with cuts [3], although the mathematics is the same | Different bytes; `describe request pin mismatch` |

## T2. Success, both cases and both scopes

| Id | Test | Expected |
|---|---|---|
| T2.1 | Bound run with the correct output | Stage completed; one process request with command `describe` |
| T2.2 | Report bytes against the pinned stand-in | Equal, with the live run identity |
| T2.3 | D02 | `incomplete`, 1 completed, 10 not run. `P01.count` is `not-integrated`, for this run |
| T2.4 | D03 | `complete`, and `plan_scope` D03 says that it is the subset |
| T2.5 | The unequal case | Completed and published. No failure word anywhere |
| T2.6 | Evidence keys and values, section 5 | `describe_request_sha256`, no `count_request_sha256`; `availability` is `bound`; the attempt has `P01.describe` and `real` |
| T2.7 | Ledger entries and stored bytes | Section 6; exact bytes |
| T2.8 | D02, then D03 in the same store, with the pair of the first run held outside the store and supplied | 2, then 4 entries; earlier bytes unchanged. A wrong held pair is refused without a process |
| T2.9 | Eight successive runs in one process that change between the operations | No run uses a value of the other operation |

## T3. Operation and case selection

| Id | Test | Expected |
|---|---|---|
| T3.1 | The accepted availability table tests, and each new combination | Section 7 |
| T3.2 | Describe availability with each count configuration, and the reverse | `operation selection mismatch` |
| T3.3 | Each required key absent; each count key, other container pair, or supplied digest added | `incomplete`, `unexpected` |
| T3.4 | Wrong exact type of every new key, with subclasses of text and bytes | `malformed trusted configuration` |
| T3.5 | Case names: unknown, empty, other spelling, `n4`, `n6` | `unknown describe case` |
| T3.6 | Each case with the other case's request, and with each count request | `describe request pin mismatch` |
| T3.7 | Each other cut set and composition of 4; two chains; sources; changed spacing | The same |
| T3.8 | Rules and architecture of 1, 6, and 12 under the `p01_n4` keys | `ruleset-not-approved` |
| T3.9 | R02, R03, one changed byte, and a plan with two describes, in a describe run; D02 and D03 in each count run | `InputRejection` |

After each refusal, no file is written and no process is requested.

## T4. Wrong results, both cases

| Id | Test | Expected |
|---|---|---|
| T4.1 | Every row of section 9 in a whole run | The stated reason; nothing published; the input section stays |
| T4.2 | The same files, asked of `output_problem` directly | The second reason column of section 9 |
| T4.3 | The table comparison, asked directly: a table absent, not a tuple, a list, too long, in another row order; a row that is a list or a tuple of pairs; each column absent, added, or not text; every value of another exact type: true for 1, 1 for true, 2.0 for 2, a list for a tuple, bytes for text | The reason of the changed table |
| T4.4 | Two defects in different tables | The first reason in the order chain, block, properties |
| T4.5 | A wanted row that names a column twice | It never matches, and its record is not approved |
| T4.6 | `output_problem` called directly with unreadable output, a wrong digest, other bytes, or other provenance | The accepted order of reasons |
| T4.7 | All 42 failure reports | The digests in `NEGATIVE_REPORTS.txt` |

## T5. Native failure, with a stand-in

| Id | Test | Expected |
|---|---|---|
| T5.1 | Start failure, timeout, signal, exit 1, 2, and another code, no output, stale output, refused artifact | The accepted execution word; `failed`; no output section |
| T5.2 | `prepare` refuses or raises; `execute` raises | Accepted answers; `launch_observed` as accepted |
| T5.3 | Count process requests in every failure | At most one |
| T5.4 | Changed program, manifest, or installed file, before opening and before launch | Refused; no process |

## T6. Stores

| Id | Test | Expected |
|---|---|---|
| T6.1 | The six **named** case folders: each case with the named folder of each other case, empty and used | `unsafe path` for the 30 pairs in both states; nothing written |
| T6.2 | Each case with its own folder below each other named folder | `unsafe path` |
| T6.3 | For the two describe cases and n = 1, 4, 12: another leaf name; another letter case of the folder; another folder name; a level between folder and `section`; an anchor in another base, of another name, or inside the section; a link; a reserved root that is around, inside, or equal to the store; a folder above that holds `ledger` or `sections` | `unsafe path` |
| T6.4 | **Positive:** each case in another ordinary base, with its right folder and anchor | Admitted. The base is the operator's choice |
| T6.5 | **Accepted limit, n = 6 only:** a free store name; a free name below an unmarked folder that holds `ledger` | Admitted, as today. The second is refused when the operator lists that folder in `reserved_roots` |
| T6.6 | A used store copied under the named folder of another case, every pair with a describe case | TR `cross-mode or foreign ledger`, entry 1, field `bundle`, or `size` between the two describe cases |
| T6.7 | **Known limit:** an empty store renamed to another case's folder | Admitted. Nothing in it tells the former owner. The test records the limit and claims no protection |
| T6.8 | A foreign, absent, or malformed anchor beside a used store; a wrong held pair | The accepted `TrustRefusal`; store unchanged |
| T6.9 | A section root of 106 and of 107 characters | Admitted, longest paths 200 and 187; `unsafe path` |

## T7. Ledger

| Id | Test | Expected |
|---|---|---|
| T7.1 | For all six cases, both roles, entry 1 and a later entry: each field absent, changed, or of another type, and one field added, also `contributors` | `keys` for an absent or added field, `bundle` for an absent bundle, else the field. For `instance_id`, `path` comes first |
| T7.2 | A result without its request; a changed earlier entry; a contributor file | Refused |
| T7.3 | Both roles of every case under each other case | The first fields of section 6 |
| T7.4 | The key table of the module | Keys are roles. No bundle name is fixed when the file is loaded |

## T8. Data changed during a run

T8.1 to T8.5 are made at **all eleven** accepted points, for both cases. Section 8.1 gives the numbers of process requests and entries at each point. T8.6 to T8.10 are separate. A process that was requested stays counted.

| Id | Change | Expected |
|---|---|---|
| T8.1 | The case becomes the other describe case or count n = 4; a made-up record; a record with an equal but inexact value; nothing | Section 8.2 |
| T8.2 | Request bytes: the other request, a changeable copy, nothing | Section 8.2 |
| T8.3 | Rule bytes, architecture bytes, recorded digest, or name of the view; one command in the index; another order of the index | Section 8.2 |
| T8.4 | The call record becomes one for `count` with its matching digest; the same without the digest; no call; another digest; no digest | Section 8.2. No process ever gets the command `count` |
| T8.5 | An equal copy of the case; an equal new call record | Completed at every point |
| T8.6 | `prepare` seals an invocation for `count`, or with another time limit, while `opened` is correct | Section 8.3, no process |
| T8.7 | The call was wrong from the opening on | Section 8.3, field `command`, no process |
| T8.8 | The execution record is changed in one field, and in several | Section 8.3, the first field in the accepted order, one process |
| T8.9 | Malformed bindings: nothing, a tuple, a lookalike, no case, a text as case, a made-up describe or count case; and each single field of a good binding changed | Section 8.4 |
| T8.10 | `route_real_count` and `bind_real_stage_plan` asked directly with other, changeable, or absent request bytes and with a made-up case | Section 8.4 |
| T8.11 | A change after the last check of the view, before STORE | STORE gets the private copy |

## T9. Recovery

| Id | Test | Expected |
|---|---|---|
| T9.1 | All four sections after two runs, both cases | Exact bytes |
| T9.2 | Empty request list on the own used store | Empty list |
| T9.3 | Empty request list on each other **named** store, empty and used | TR `unsafe-path` |
| T9.4 | Empty request list on a **used** foreign store under the right name | TR `cross-mode or foreign ledger` |
| T9.5 | The own store while it is still empty | TR `trusted head absent`. The same answer for a renamed empty store, which cannot be told apart |
| T9.6 | `recover_count` on describe stores, `recover_describe` on count stores, and wrong names in both | Section 10 |
| T9.7 | Another bundle, container, sequence, head, rule bytes, or shape of the list | Section 10 |
| T9.8 | Every recovery | No file changed |

## T10. Preservation

| Id | Test | Expected |
|---|---|---|
| T10.1 | All 609 registered tests, by name, with unedited files | Pass, with the known platform skips |
| T10.2 | The four count cases in both scopes: reports, evidence, ledger entries, and stored bytes, before and after the change | Identical, except for run identities |
| T10.3 | Every count refusal reason, and a changed or absent call, digest, or case in a count run at all eleven points | Identical, except AM-61-1 to AM-61-3 |
| T10.4 | Fixture and unbound real mode; public names | Identical |
| T10.5 | Digests of the inventory, containers, frozen designs, R02, R03, evidence, and installed program | Identical |

## T11. Forbidden operations

`equal-partitions`, `refine`, `join-meet`, and each PROJECT-02 to PROJECT-09 command as `integrated`, alone and with describe: `foreign integrated command`. In a fixture configuration, describe is refused as today.

## T12. Whole regression

On Windows and Linux: every old and new test, the demonstrations, the exhaustive check, the independent scripts of earlier reviews, a clean snapshot, and an unchanged installed program.

## T13. Later native verification: four launches

The Author selected four launches on 2026-12-28. **None is authorized now.** They would start only after the implementation is accepted, and only with an authorization that names the base folder.

| Launch | Case | Scope | Held pair supplied | Expected report | Entries afterwards |
|---|---|---|---|---|---|
| 1 | `describe_n4_cut2` | D02 | none; new store | `incomplete`, stage completed | 2 |
| 2 | `describe_n4_cut2` | D03 | sequence 2 and head of launch 1 | `complete` for the subset | 4 |
| 3 | `describe_comp_31` | D02 | none; new store | `incomplete`, stage completed | 2 |
| 4 | `describe_comp_31` | D03 | sequence 2 and head of launch 3 | `complete` for the subset | 4 |

- **Stores:** `<base>/p01-describe-n4-cut2/section` for launches 1 and 2, and `<base>/p01-describe-comp-31/section` for 3 and 4, with `anchor.json` beside `section`. The section root has at most 106 characters. All accepted stores are reserved roots.
- **Before the first launch:** the installed identity is verified, the native script is rehearsed with a stand-in, and an unbound control run makes no launch.
- **Held pair:** after launch 1 and launch 3, the pair is written to a record outside the store, before the next launch, and it is supplied from that record and not from the anchor.
- **After each launch:** an external counter shows exactly one more launch; the report, the stored bytes, and the evidence equal the pinned ones; earlier entries and sections have unchanged bytes.
- **Failure:** the work stops. No retry, and no later launch, without a new authorization.
- **Afterwards, without a launch:** all four sections of each store are recovered; both stores are refused to every other case, by name and by ledger, also with an empty request list; the installed identity is verified again.
- **What this can show:** each case with each plan, and one real continuation from 2 to 4 entries. It says nothing about any other describe request. Each case needs its own evidence (E61.20).
