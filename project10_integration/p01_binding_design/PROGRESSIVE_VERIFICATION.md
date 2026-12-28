# PROJECT-10 real-mode P01.count progressive verification ladder

**Status: Assignment 37C design of the later verification ladder. Not run.** The approved PROJECT-10 progressive verification design is preserved. This file applies that ladder to the first real P01.count binding. It does not authorize a CLI, an executable launch in this assignment, I-20, §F.6 A, or §F.8. Fixture complete is not real complete. A skip is not a pass. WSL source tests are not Windows executable execution. The earlier originals are preserved in [`previous/assignment-37/`](previous/assignment-37/), [`previous/assignment-37a/`](previous/assignment-37a/), and [`previous/assignment-37b/`](previous/assignment-37b/).

## Four test kinds

| Kind | Later check | Status now |
|---|---|---|
| Independent mathematical tests | Existing PROJECT-01 suite, listings 255 / 20, n = 6 counts 32 and 4 | Accepted suite remains required regression. Binding tests not run |
| Connection tests | Incoming DATA edges: none. I-20: pending until P09 exists | No incoming edge to pass. I-20 is pending, not a pass |
| Coordinator invocation tests | Real P01.count through Runner and STORE; R01, R02, R03 | Design only. Not run |
| Cumulative integration regression | Every earlier accepted suite plus the new invocation suite | Required after a later implementation. Not a binding implementation now |

## Later permanent ladder, after design approval and implementation authorization

1. PROJECT-01 mathematical standalone tests, including the n = 6 witness equality.
2. Real P01.count invocation and raw canonical witness equality of request and the 417-byte result bytes.
3. Genuine Runner prepare / execute / publish, sorter STORE / LOAD, provenance, anchor, and report tests.
4. Real full ten-position incomplete report R02.
5. Declared subset R03, with subset complete not treated as full-machine complete.
6. T01 unbound unchanged.
7. All earlier fixture cases and accepted suites rerun.

## Refusal cases required later

Incorrect manifest or old digest; wrong rule, architecture, or version; wrong bundle or contributor or mode; absent generated bundle; every row of the availability decision table; every extra, missing, or wrongly typed configuration key; absent section root; unauthorized request identity, `fixture_id`, N, or command; nonempty SourceRefs or fixtures; missing artifact; altered artifact before and after admission; substituted result, including SORT bytes offered as the native result; runner failure; unsafe, equal, nested, or aliased paths; fixture ledger presented as real; stale configuration trust and ledger mismatch; every row of the trust-transaction table, each with an unmoved anchor; every negative report N01 through N11 in both scopes; all ten execution statuses with their recorded launch observation; a broken anchor, ledger, or artifact at the final check after each stage result; every admission refusal, with plan binding not called; every row of the trusted-pair-not-established table; an exception from `prepare`, from `execute`, and from each STORE; every row of the STORE evidence table for input and output; leftover temps and orphan siblings; coordinator-container recover of a `p01.n6` ledger; no launch when required; retained input after a later failure; exact expected schedules and records.

Failure injections use disposable copies or test seams only. The ten statuses can be produced by replacing the runner's process function in the test process, so no executable is needed for the negative cases. The accepted installation is never the injection target.

## Native host reporting

Windows executable execution is reported only when a Windows host actually runs the installed artifact through `Runner.execute`. A WSL source success is not Windows executable acceptance. A skip is recorded as a skip. An unrun check is recorded as unrun.

## Future connections

A connection check is added only when both endpoints exist. I-20 remains pending until PROJECT-09 exists. No P02–P09 data is fabricated.

## Entry points

| Entry point | Scope after this binding, if later accepted |
|---|---|
| `verify_component("P01")` | PROJECT-01 mathematical tests |
| `verify_connection("I-20")` | Pending. Not a pass |
| `verify_integrated()` | Currently integrated real components and their invocation tests |
| `verify_complete()` | Permanent suite. Does not claim §F.6 A or §F.8 |

No CLI is authorized.

## Remaining gates

§F.6 checkpoint A waits until PROJECT-01 and PROJECT-02 are individually accepted and published. Checkpoints B–F and §F.8 remain later. Component, edge, invocation, and cumulative checks stay distinct.

## This assignment

No new executable test is run. No binding implementation is written. Design-data CHECK, GENERATE, decode, TAG, SORT, disposable STORE / LOAD, and recover of the pinned documents are review-only construction, not coordinator acceptance. The Assignment 37B probe also exercised the candidate checks, the view, the availability decision, the closed configuration, and the ten statuses through accepted APIs, with the process function replaced by a recorder. The Assignment 37C probe repeated those checks and added the admission refusals, the trusted-pair-not-established cases, and the attempt and STORE evidence.
