# PROJECT-01 integration governing passages

These quotations are copied from the original Mathematical Machine README, the file supplied to ChatGPT.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Line numbers are positions in that file. Text inside a quotation block is the source. A note after a block is not part of the quotation.

Where §G and §F differ, §G governs. Historical sentences that say an old CLI or executable was accepted are history of the original machine. They are not a status of Mathematical Machine V2.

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

## Section F.3, PROJECT-01 paragraph, lines 414–418

```
#### PROJECT-01 — Ordered units and partitions (core accepted, version 1.0.0; CLI and executable 1.1.0, §G.5.1)
- **Role:** the common skeleton that every reading is projected onto. **Source:** 05 §§1–3, 05a P2.
- **In → out:** `int` N and cut sets, or compositions → `SegmentedChain`, block lengths, equal-partition test, refinement, join and meet, counts.
- **Consumers:** 02 (group skeletons), 03 (union on one cycle), 05 (composition c), 06 (equal partitions), 07 (episode skeleton), 09 (all projections).
- **Invariant:** receives only `int`. Its interface is frozen at 1.0.0.
```

The sentence that the old interface is frozen is historical.

## Section F.6, lines 654–670

```
### F.6 Integration checkpoints

ChatGPT's six checkpoints respect the dependency graph, because each one is a prefix of the build order. They are adopted with three rules:

1. A checkpoint is run only after all of its components are **individually accepted and published**.
2. Each checkpoint adds its tests to `master_example/`, runs every earlier suite and checkpoint, records a short checkpoint record (commands, environment, results, failures), and goes to independent review.
3. A checkpoint failure blocks the next component until the failure is understood (§F.7).

| Checkpoint | After | Master-example stages verified | Negative examples |
|---|---|---|---|
| A | 02 | A (fitting, G vs S, skeletons) | N-2, N-3 |
| B | 04 | B, C (merger, union, Row 1, N₁, sound alignment M-C2s/M-C5) | N-1, N-4, N-5 |
| C | 06 | D, E (shapes, refinement F1, arithmetic, N₁ vs ℓ) | N-8 |
| D | 08 | F, G (journeys, episode, outcomes, catalogue C) | N-6, N-7, N-9, N-10, N-11 |
| E | 09 | H (projections, non-injectivity, information loss) | — |
| F | 10 | the whole `MachineReport` for M, E1–E5 and the integer twin | all |
```

## Section F.8, lines 680–695

```
### F.8 Final acceptance criteria for the abstract machine

The integrated abstract mathematical machine is complete only when all of these hold:

1. All ten components are individually accepted, with completion records, and published with the Author's authorization.
1a. Every component has an accepted, frozen exe whose SHA-256 is recorded and which passes its exe acceptance tests. The full master example runs end to end through PROJECT-10's exe using only the exes in its manifest.
2. Every interface in §F.3 is satisfied at its stated version, and no accepted component was changed without a reviewed change record.
3. Checkpoints A–F have passed and have records.
4. Every expected value in §F.5.2 and every negative result in §F.5.3 has been reproduced by the machine and independently verified by ChatGPT.
5. The complete regression suite (`run_all_checks.py`) passes in repeated fresh processes on at least two environments, with matching fingerprints.
6. Every `MachineReport` names its assumptions (A1–A6) and limitations.
7. No empirical conclusion about music, emotion or stories is drawn, and the machine's documentation says so (06 §13).
8. No claim of a new result about the Riemann hypothesis (06 §14).
9. The record states plainly that **completing the abstract machine is not completing an audio, visual or storytelling system.**
```

## Section G.1.2 ID row, line 826

```
| `ID` | string `[A-Za-z0-9][A-Za-z0-9_.-]*`, at most 64 characters | `str` | an identifier |
```

## Section G.1.3 unit(N) row, line 860

```
| `unit(N)` | index/count | units of a chain [N] (PROJECT-01) | — |
```

## Section G.1.4, lines 868–910

```
#### G.1.4 Identity and source references (AR-13)

**Within a document,** every table has a primary key (possibly composite). **A typed key value** is written `KEY`, a list of `KeyPart` rows in primary-key column order:

`X.T.KeyPart`: one row = one primary-key column of one key value.

| Column | Type | Unit | Req | Key | Meaning and constraints |
|---|---|---|---|---|---|
| `column` | ID | — | R | | the primary-key column name |
| `int` | INT | — | C | | present iff that column's type is integer-like |
| `rat` | RAT | — | C | | present iff that column's type is rational-like |
| `text` | TEXT | — | C | | present iff that column's type is string-like (ID, ENUM, …) |

Exactly one of `int`, `rat` and `text` is present.

**Across documents,** a derived row is linked to the rows it came from by a relationship table that every result bundle may contain:

`X.T.SourceRef`: one row = one link from one row of this document to one source row. **Primary key: `ref_id`** (an ID). The full tuple (`derived_table`, `derived_key`, `role`, `source_document_sha256`, `source_table`, `source_key`) must be **unique** (corrected in revision 4, R2-1: the earlier three-column key collided when one role had several sources).

| Column | Type | Unit | Req | Key | Meaning and constraints |
|---|---|---|---|---|---|
| `ref_id` | ID | — | R | PK | |
| `derived_table` | ID | — | R | | a table of this document |
| `derived_key` | KEY | — | R | | its row's primary key |
| `role` | ID | — | R | | why the source is used (for example `lattice_a`) |
| `origin` | ENUM(fixture, upstream) | — | R | | `fixture`: supplied by the person or test; `upstream`: an earlier run's published output |
| `source_document_sha256` | SHA | — | R | | the exact source document's bytes (fixture file or published output) |
| `source_run` | RUN | — | C | | present iff origin = upstream |
| `source_table` | ID | — | R | | |
| `source_key` | KEY | — | R | | |

- A row with **no** SourceRef rows is **locally produced** by this run.
- A derived row may have **several** SourceRef rows (several roles, or several sources for one role).
- Request bundles carry the same table, so an executable knows the provenance of every input row and copies it forward. Result rows derived from input rows get SourceRef rows pointing at **the original sources**, not at the intermediate request document.

**Reference rules** (checked by PROJECT-10 on every edge, and by tests):

| ID | Rule |
|---|---|
| X.V1 | the source document's SHA-256 equals `source_document_sha256`; for `upstream`, that document is the published output of `source_run` (INFRA-02 publication check passed) |
| X.V2 | `source_table` exists in that document's schema, and exactly one row of it has `source_key` (existence and uniqueness) |
| X.V3 | every value the destination copied from the source row equals the source value exactly (copied-value equality) |
| X.V4 | each KeyPart's value kind matches the source table's key column type |
```

## Section G.1.6, lines 915–921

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

## Section G.4.4 F-2, F-5, and F-17, lines 1566–1577

```
| F-2 | P01's table `P01.T.CountResult` is named **`Count`** in its rule set, because the bundle `CountResult` has that name; S.K1 `name-collision` refuses any such clash |
```

```
| F-5 (revised), H-1 … H-9 | the checker compares rules with a trusted **ArchitectureReference** document (Arch* tables, in the same bootstrap schema), so it checks conformity to the approved architecture, not only internal consistency (S.K10) |
```

```
| F-17 | approval needs the trusted SHA-256 of the canonical rule document **and** of the reference, and a passing S.OP.CHECK |
```

## Section G.4.4 F-20 and V-1 through V-3, lines 1578–1581

```
| F-19, F-20, F-21 | producers and consumers checked (new code `unauthorized-reader`); SORT checks that an `upstream` FK target is **claimed** by a SourceRef with the matching typed source identity (table and typed key). That claim is **verified against the actual source documents** only by source verification (`verify_sources` / LOAD, X.V1–X.V4, V-1 … V-3); SourceRef rows are checked |
```

```
| V-1, V-2, V-3 | source verification reports `problems` and `identity_only` separately and is `complete` only with neither; an upstream SourceRef must match an approved edge map from that producer bundle; fixture rows are checked against the fixture's bytes, after the fixture passes the existing contribution-level SORT |
```

## Section G.4.4 worked example 1, lines 1424–1435

```
**Worked example 1: PROJECT-01, job `count`** (operation P01.OP.COUNT)

| Section | Owner | Role | Writers | Instance |
|---|---|---|---|---|
| `project01.io` / CountRequest | P01 | input | fixture, I-xx (none planned) | the fixture document's SHA |
| `project01.io` / CountResult | P01 | output | [P01] | run r1 |

1. The tagged input is one **scalar** record `CountRequest.n` = 6, writer fixture. The sorter checks that the writer is allowed, sorts it into the input section, and verifies it complete.
2. P01 runs P01.OP.COUNT.
3. It returns the result record CountResult {n=6}: partitions = 32, equal_partitions = 4, written by P01 run r1.
4. The sorter places it in the **output section instance r1**; INFRA-02 seals it.
5. A later run r2 for n = 6 creates instance r2; r1 stays as it was.
```

## Section G.5.1, lines 1614–1665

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

**A. Objects**
- `P01.T.Chain`: `chain_id` ID PK · `n` POS (`unit(n)`) · `cuts` LIST⟨NAT⟩ (strictly increasing, in 1 … n−1).
- `P01.T.Composition` (request only): `chain_id` ID PK · `parts` LIST⟨POS⟩ (non-empty).
- `P01.T.Block`: (`chain_id` FK→Chain, `block_index` NAT) PK · `start` NAT · `length` POS (`unit(n)`).

**B. Properties**
- `P01.T.ChainProperties`: `chain_id` PK · `block_count` POS · `is_equal` BOOL · `block_length` POS (C: iff `is_equal`) · `composition` LIST⟨POS⟩.
- `P01.T.CountResult`: `n` POS PK · `partitions` POS (= 2^(n−1)) · `equal_partitions` POS (= τ(n)).

**C. Relationships**
- `P01.T.ChainPair` (request): `pair_id` PK · `a_chain_id`, `b_chain_id` FK→Chain (same n). The chains are rows of the `chains` field, never nested inside the pair (S-AR-7).
- `P01.T.Refinement`: `pair_id` PK · `a_refines_b`, `b_refines_a` BOOL.
- `P01.T.JoinMeet`: `pair_id` PK · `join_id`, `meet_id` FK→Chain.

**D. Operations** (map to the accepted functions)

| Op | Definition | Accepted function |
|---|---|---|
| OP.DESCRIBE | blocks are the differences of 0, K, n; cuts are the partial sums | `SegmentedChain`, `cuts_to_composition`, `composition_to_cuts` |
| OP.EQUAL | K_d = {d, 2d, …} ∩ [1, n−1] for d ∣ n | `equal_partition_cuts`, `equal_partitions` |
| OP.REFINE | a refines b ⇔ cuts(b) ⊆ cuts(a) | `refines` |
| OP.JOINMEET | join = cuts(a) ∪ cuts(b); meet = cuts(a) ∩ cuts(b) | `join`, `meet` |
| OP.COUNT | 2^(n−1); τ(n) | `count_partitions`, `count_equal_partitions` |

**E. Verification**

| ID | Condition |
|---|---|
| P01.V1 | Σ `length` = n; every length ≥ 1 |
| P01.V2 | `start₀` = 0; `start_{k+1}` = `start_k` + `length_k` |
| P01.V3 | cuts → composition → cuts and composition → cuts → composition are identities |
| P01.V4 | `is_equal` ⇔ all lengths equal; then `block_length` ∣ n |
| P01.V5 | refines ⇔ inclusion of cut sets (05a P2) |
| P01.V6 | K_d ⊇ K_e ⇔ d ∣ e (Prop 3.3) |
| P01.V7 | **join:** refines a and b; every common refinement refines it. **meet:** refined by a and b; it refines every common coarsening (lattice property, 05 Def 3.2) |
| P01.V8 | **count:** `partitions` = the number of enumerated cut sets; `equal_partitions` = the number of divisors (exhaustive oracles; accepted tests for n ≤ 8) |

**F. Errors:** P01.E1 InputError/`schema` (n ≤ 0, cut out of range, duplicate cut, malformed composition, sum mismatch, d not a divisor, pair with different n) · P01.E2 any INFRA-01 error.

**G. Integration:** bundled by 02 (skeleton only), 03, 05, 06, 07, 09.
```

The historical CLI and executable acceptance in the heading is history of the original machine.

## Section G.6 I-20, lines 2146–2148

```
| **I-20** | P01 CountResult(partitions, equal_partitions) | P09 `CorrespondRequest.counts` | `counts` | n equal (AR-20) |

**Every edge** checks X.V1–X.V4 (§G.1.4), interface versions, units (U1, U2), the recorded assumptions, and propagates non-existence as `blocked`, never as numbers.
```
