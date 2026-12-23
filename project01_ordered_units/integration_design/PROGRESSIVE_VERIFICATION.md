# PROJECT-01 progressive verification matrix

**Status: Assignment 20A library wrapper corrections.** This matrix applies the approved PROJECT-10 progressive verification design to PROJECT-01. Assignment 20A authorizes wrapper-boundary corrections and their tests. It does not authorize a command-line program or an executable. Fixture complete is not real complete. §F.6 checkpoint A and §F.8 are not claimed.

## Gate record

Each later integration gate reports artifact identity, interface version, rule and architecture pins, proof of actual invocation and publication, that every required test ran, connections added only when both endpoints exist, and future checks left pending.

## Matrix

| Kind | Check | Expected now | Status in this assignment |
|---|---|---|---|
| Independent mathematics | Existing 38 PROJECT-01 tests | Pass | Required regression of the accepted suite |
| Independent mathematics | Reference listings 255 / 20 and extended 511 / 87381 | Pass | Required regression |
| Independent mathematics | G.5.1 expected rows in `EXPECTED_RESULTS.md` | Fixed witnesses | Design only; wrapper tests not run |
| Independent mathematics | `n = 1..8` counts and equal partitions | Counts in `EXPECTED_RESULTS.md` | Constructed without the core |
| Independent mathematics | Malformed versus `n=4`, `d=3` absence | Exit 2 versus exit 0 absence row | Design only |
| Design data | n-specific CHECK/GENERATE of `p01.n1`, `p01.n4`, `p01.n6`, `p01.n12` | Pass | Run this assignment; not wrapper acceptance |
| Design data | TAG/SORT of all ten bundles and normalized local results | Pass | Run this assignment; empty `sources` omitted |
| Design data | No-source pilot; `joinmeet_n12_src` structural only | Documented | SORT accepts the specimen; wrapper would refuse nonempty SourceRefs |
| Design data | Safe preflight predicates without huge core calls | Documented | Review-only probes this assignment |
| Design data | Outcome dispatch and local normalization marker | Documented | Review-only probes this assignment |
| Connection | Incoming DATA edges | None | No incoming edge to pass |
| Connection | I-20 to P09 | Pending until P09 exists | Pending, not a pass |
| Coordinator invocation | T01 real-mode unavailability | `P01.count` `not-run` / `not-integrated` | Remains valid; do not weaken |
| Coordinator invocation | Real `P01.count` subprocess | Later gate | Not run; no artifact |
| Coordinator invocation | Publication, section, anchor, ledger | Later gate | Not run |
| Cumulative regression | 303 previously registered tests and earlier demonstrations | Pass with recorded skips | Required this assignment |
| Final gates | §F.6 checkpoint A | After PROJECT-01 and PROJECT-02 published | Not applicable |
| Final gates | §F.8 | After all ten components and checkpoints | Not claimed |

## Library entry points

`verify_component("P01")`, `verify_connection("I-20")`, `verify_integrated()`, and `verify_complete()` are library entry points of the later verification design. This assignment adds no CLI test orchestration.

`verify_connection("I-20")` reports pending. `verify_complete()` reports which gates are not yet applicable.

The next implementation gate, after design approval, is the library wrapper only.

## Stop rule

If any required later gate fails, progression stops for independent correction before the next project starts. An unexplained failure is not patched by changing the accepted core.
