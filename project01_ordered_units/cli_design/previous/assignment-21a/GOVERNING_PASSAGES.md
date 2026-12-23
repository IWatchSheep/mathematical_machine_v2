# PROJECT-01 command-line governing passages

**Status: Assignment 21A.** The quotations below are unchanged from Assignment 21. Assignment 21A adds the accepted runner execute and publish distinction after those quotations.

These quotations are copied from the original Mathematical Machine README, the file supplied to ChatGPT.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Line numbers are positions in that file. Text inside a quotation block is the source. A note after a block is not part of the quotation.

Where §G and §F differ, §G governs. Historical sentences that say an old CLI or executable was accepted are history of the original machine. They are not a status of Mathematical Machine V2.

The accepted PROJECT-01 integration design remains [`../integration_design/`](../integration_design/). This command-line package does not rewrite those bytes. The accepted library wrapper remains [`../wrapper.py`](../wrapper.py).

## Section A, lines 7–9

```
## A. How to use this README

This single document contains the active specification, the original README and all eleven mathematical study documents. Read the active plan first, then the final mathematical summary, then the original statements and detailed proofs as needed. Historical passages are preserved as reference, **not active instructions**. The old 24 jobs are not reopened. Later original clarifications (especially Statements 23 and 28–30) govern earlier wording; the mathematical correction notes and final summary govern their base documents. New engineering choices must be explicitly identified and cannot change a theorem or the Author's source statements. Resolve documented questions from this README. Where alternatives remain, compare them, label conjectural interpretations “I guess”, and do not demand a new Author explanation merely to choose a candidate. Report genuine blockers rather than silently guessing.
```

## Section B, permanent independent review, line 19

```
- **Permanent independent review rule.** Every new independent review archive, including documentation-only revisions, must receive archive-integrity verification and complete independent regression testing. Record the actual environment, commands, passes, failures, skips and incomplete checks. Independently verify the relevant mathematics, and compare results between reviewers. Required verification that is incomplete blocks final acceptance.
```

## Active plan, section C, PROJECT-01, lines 41–51

```
### PROJECT-01 — Ordered units and partitions

- **Source:** 06 §§1,8; 05 §§2–3.
- **Dependencies:** None.
- **Inputs:** Positive integer N; internal cut set K; alternatively a positive composition of N.
- **Outputs:** Ordered consecutive block lengths, inverse cut set, equal-partition classification, refinement relation.
- **Invariants:** Cuts lie in 1..N−1; lengths positive and sum to N; inverse maps round-trip; 2^(N−1) partitions and τ(N) equal partitions.
- **Counterexamples / edge cases:** N=1 has one partition; reject zero/negative N, out-of-range cuts, malformed compositions. Unequal blocks are valid, not uniform.
- **Verification:** Enumerate all cut subsets for N=1..8 and compare against an independent composition enumeration. Verify every equal partition against divisibility.
- **Scope / limitations:** No sounds or story meanings. Provide an independent finite example and reusable interface.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.
```

## Section F.2.3, lines 304–309

```
#### F.2.3 Two kinds of "no": errors versus mathematical results

| Kind | Examples | Representation |
|---|---|---|
| **Malformed or unsupported input** (a programming or data error) | wrong type, float, N ≤ 0, cut out of range, duplicate cut, path through a missing edge | exception: `TypeError` / `UnsupportedInput` / `ValueError`, as PROJECT-01 already does |
| **Well-formed input whose mathematical answer is "does not exist"** | unconstrained fit (0 or 1 point), no common cycle (phase incompatible), off-grid terminal endpoint, terminal span ≤ 0, no first arrival, valence undefined for an incomplete episode | **returned result value**: a frozen dataclass with a `reason`, such as `Unconstrained`, `NoCommonCycle`, `OffGrid`, `InvalidSpan`, `NotArrived`. Never `None`, never a silent default |
```

## Section F.2.5, lines 316–341, first layout lines

```
#### F.2.5 Package layout, reuse and versions

```
README.md
project01_ordered_units/          (exists)
project02_uniform_fitting/
...
machine_exchange/                 infrastructure, no mathematics: exact JSON codec, schemas, fingerprints (§F.2.6 E-G)
machine_runner/                   infrastructure, no mathematics: manifest check, process isolation (§F.2.6 E-G)
```
```

The command-line program, when later authorized, stays inside `project01_ordered_units/`. It does not copy the accepted core or the accepted wrapper.

## Section F.2.6 E-B and E-C, lines 362–375

```
**E-B · Process isolation**
1. PROJECT-10 runs every component as a separate process, each invocation in a **fresh working directory** with its own input and output files.
2. Output is written to a temporary name and renamed when complete (atomic where the filesystem allows). The coordinator **never reads an output file that existed before the run started**, so stale results cannot be accepted.
3. Each output is validated (schema, exactness, provenance) **before** it is passed to another component.
4. Timeouts, abnormal exit codes, and missing or malformed outputs are recorded in the `MachineReport` as reliability failures.

**E-C · Exit codes**

| Code | Meaning |
|---|---|
| 0 | a successfully computed result, including defined mathematical "does not exist" results (`Unconstrained`, `NoCommonCycle`, …) and valid counterexamples |
| 2 | malformed or unsupported input that the program could report; an error object is written |
| 1 | a handled internal failure; an error object is written if possible |
| anything else, or killed / timed out | native crash or operating-system termination: a reliability failure. **No output file is required or trusted** |
```

E-B.2's rename is the runner's promotion of a completed temporary output. The accepted INFRA-02 child writes `output.json.partial`. The child does not rename that file to `output.json`. After a verified child exit 0, `Runner.execute` promotes the partial file to run-directory `output.json`. `Runner.publish` is a later sealed snapshot write to a separate permitted destination.

## Section F.2.6 E-D, lines 377–383

```
**E-D · Exact exchange format**
1. Versioned JSON schemas, part of each component's `INTERFACE.md`.
2. Integers are JSON integers, and fractions are strings in lowest terms (`"3/2"`, `"-5/4"`, `"0"`).
3. **Rejected:** JSON floats, `NaN`, `Infinity`, malformed fractions, zero denominators, non-canonical fractions (`"6/4"`), duplicate object keys, unknown fields, wrong field types, and `true`/`false` where an integer is expected.
4. Every object is tagged: `{"type": "Lattice", "offset": "0", "width": "1/2"}`.
5. Every output records the producing component, interface and artifact versions, and the SHA-256 of each input file.
6. **Canonical serialization** for fingerprints: UTF-8, sorted keys, no insignificant whitespace, fractions as above. Fingerprints are computed on that form only.
```

## Section F.2.6 E-F.1, line 395

```
1. Source packages and the actual packaged exes are tested **separately**. An exe is accepted only when its exe acceptance tests pass on the master-example and negative fixtures and match the independently calculated expected results.
```

## Section G.1.2, lines 822–831

```
#### G.1.2 Column types

| Type | Wire | Python | Meaning / constraint |
|---|---|---|---|
| `ID` | string `[A-Za-z0-9][A-Za-z0-9_.-]*`, at most 64 characters | `str` | an identifier |
| `RUN` | string, 32 lowercase hex | `str` | an INFRA-02 `run_id` |
| `SHA` | string, 64 lowercase hex | `str` | a SHA-256 digest |
| `VER` | string `X.Y.Z` | `str` | a semantic version |
| `NAT` | JSON integer ≥ 0 | `int` | |
| `POS` | JSON integer ≥ 1 | `int` | |
```

## Section G.1.3 unit(N) row, line 860

```
| `unit(N)` | index/count | units of a chain [N] (PROJECT-01) | — |
```

## Section G.1.6, lines 916–921

```
#### G.1.6 Absence and non-existence

- **JSON `null` is never used;** an optional column is absent.
- **Mathematical non-existence** is a row with a `status` ENUM and a `reason`, never a missing row or an exception, and never replaced by a number.
- **Malformed input** is an error document (exit 2) plus a problems CSV.
- **Conditional columns** state exactly which status values they appear with (for example `P04.T.TerminalSpan`).
```

## Section G.4.3, lines 1006–1014

```
#### G.4.3 Common command contract

| Item | Rule |
|---|---|
| invocation | `projectNN.exe <command> --input <dir>/input.json --output <dir>/output.json` |
| request document | schema `projectNN.io` 1.0.0; payload = the command's request bundle (§G.5); fixture or coordinator-built, with a `SourceRef` table for every non-local row |
| result document, exit 0 | the same schema with provenance; payload = the command's result bundle, which includes `SourceRef` |
| exit 2 / 1 / other | error document plus problems CSV / error document if possible / crash, nothing trusted |
| bundle naming | `<Command>Request`, `<Command>Result` (for example `FitRowsRequest`) |
```

G.4.3 names the architecture output `output.json`. The accepted runner passes the child the partial path `output.json.partial`. After verified success, `Runner.execute` owns promotion of `output.json` in the run directory. `Runner.publish` is a later separate destination write.

## Section G.5.1, lines 1614–1664

```
#### G.5.1 PROJECT-01 — Ordered units and partitions (core **[A]**; CLI and executable 1.1.0 **[A]**, fully accepted and frozen)

**Commands**

| Command | Request bundle | Result bundle | Operations |
|---|---|---|---|
| `describe` | `chains`: Chain (cuts given) **or** `compositions`: Composition | `chains`: Chain · `blocks`: Block · `properties`: ChainProperties | OP.DESCRIBE |
| `equal-partitions` | `n` POS · `d` POS (O; absent = all divisors) | `chains`, `blocks`, `properties` | OP.EQUAL |
| `refine` | `chains`: Chain · `pairs`: ChainPair | `refinements`: Refinement | OP.REFINE |
| `join-meet` | `chains`: Chain · `pairs`: ChainPair | `chains` (the input, join and meet chains) · `joinmeet`: JoinMeet | OP.JOINMEET |
| `count` | `n` POS | `counts`: CountResult | OP.COUNT |
```

```
**F. Errors:** P01.E1 InputError/`schema` (n ≤ 0, cut out of range, duplicate cut, malformed composition, sum mismatch, d not a divisor, pair with different n) · P01.E2 any INFRA-01 error.
```

The historical CLI identity `1.1.0` is not adopted. The Author-approved V2 amendment represents a positive nondivisor as `EqualAbsence`, exit 0. `d < 1` remains malformed.

## Accepted runner contract used by this design

These sentences are the accepted INFRA-02 interface and implementation, not the original README.

- `Runner.prepare` allocates `run_id` as 32 lowercase hex digits and creates `approved_root/run_id`. Allocation uses 16 random bytes and does not exclude `ffffffffffffffffffffffffffffffff`.
- `Runner.execute` refuses a launch when `output.json` or `output.json.partial` already exists.
- Child arguments are the absolute executable, the command, `--input`, the absolute input path, `--output`, and the absolute partial path.
- The working directory is the fresh run directory.
- Standard output and standard error are not the result.
- After a verified child exit 0, `Runner.execute` promotes `output.json.partial` to run-directory `output.json` and records `ok`. Child exit 0 is not itself runner `ok`.
- `Runner.publish` writes a sealed snapshot to a separate permitted destination. It is not the run-directory promotion, and it forbids a work-directory destination.
- The runner verifies a canonical error document against `machine-exchange.error` `1.0.0`. It does not verify the problems CSV.
- A backslash is rejected and is not rewritten. Links are not followed. Windows aliases do not bypass a protected path.
- `same_identity` is lexical. `file_identity` is the physical identity query and requires a `lexical_absolute` spelling.
- `read_ordinary(path, limit)` is an accepted runner read. It is not the command-line length bound.
