# PROJECT-10 real-mode P01.count binding governing passages

**Status: Assignment 37A citation record. Quotations unchanged.** The original README is the governing text. Size 541,060 bytes. SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. Where §G and §F differ, §G governs. Quotations are verbatim. A note under a quotation is not part of it. Historical original-machine acceptance is not a V2 instruction to copy code.

## F.2.6 E-B, E-E, E-F

`
**E-B · Process isolation**
1. PROJECT-10 runs every component as a separate process, each invocation in a **fresh working directory** with its own input and output files.
2. Output is written to a temporary name and renamed when complete (atomic where the filesystem allows). The coordinator **never reads an output file that existed before the run started**, so stale results cannot be accepted.
3. Each output is validated (schema, exactness, provenance) **before** it is passed to another component.
4. Timeouts, abnormal exit codes, and missing or malformed outputs are recorded in the `MachineReport` as reliability failures.
`

`
**E-E · Manifest protection**
1. PROJECT-10 holds a **call manifest** listing, for each approved artifact, its exact path and artifact version and the SHA-256 digest of its artifact manifest. It never searches for an exe by name.
2. **The complete artifact is verified, not just the `.exe`.** In a folder build, a bundled library or DLL could change while the `.exe` stays the same. Before every execution, the runner checks the whole artifact folder against its artifact manifest (E-A.4) and refuses to run on any **missing, modified or unexpected file**, a **wrong artifact version**, or a **manifest whose digest does not match** the one in the call manifest.
3. The call manifest is itself part of PROJECT-10's trusted, versioned configuration. Changing it is a reviewed change.
`

`
**E-F · Verification**
1. Source packages and the actual packaged exes are tested **separately**. An exe is accepted only when its exe acceptance tests pass on the master-example and negative fixtures and match the independently calculated expected results.
3. ChatGPT's Linux runs verify the *source*. They do not verify a Windows exe. Windows exe verification is done here and disclosed as such; independent Windows verification is used when available, and its absence is stated.
`

**Note.** V2 artifact version is `1.0.0`. Historical `1.1.0` is original-machine history. The installed V2 layout is `dist/project01/v1.0.0/`.

## F.6 and F.8

`
### F.6 Integration checkpoints

1. A checkpoint is run only after all of its components are **individually accepted and published**.
2. Each checkpoint adds its tests to `master_example/`, runs every earlier suite and checkpoint, records a short checkpoint record (commands, environment, results, failures), and goes to independent review.
3. A checkpoint failure blocks the next component until the failure is understood (§F.7).
`

`
| A | 02 | A (fitting, G vs S, skeletons) | N-2, N-3 |
`

`
### F.8 Final acceptance criteria for the abstract machine

The integrated abstract mathematical machine is complete only when all of these hold:
`

**Note.** Checkpoint A waits until PROJECT-01 and PROJECT-02 are individually accepted and published. §F.8 remains a later gate. This design does not accept either early.

## G.1.4 Source references

`
| `origin` | ENUM(fixture, upstream) | — | R | | `fixture`: supplied by the person or test; `upstream`: an earlier run's published output |
`

`
- A row with **no** SourceRef rows is **locally produced** by this run.
- Request bundles carry the same table, so an executable knows the provenance of every input row and copies it forward.
`

`
| X.V1 | the source document's SHA-256 equals `source_document_sha256`; for `upstream`, that document is the published output of `source_run` (INFRA-02 publication check passed) |
`

**Note.** The source-free CountRequest has no SourceRef rows. The four-pin pilot refuses a nonempty SourceRef list. SORT is not X.V1–X.V4.

## G.5.1 count

`
| `count` | `n` POS | `counts`: CountResult | OP.COUNT |
`

`
- `P01.T.CountResult`: `n` POS PK · `partitions` POS (= 2^(n−1)) · `equal_partitions` POS (= τ(n)).
`

`
| OP.COUNT | 2^(n−1); τ(n) | `count_partitions`, `count_equal_partitions` |
`

`
| P01.V8 | **count:** `partitions` = the number of enumerated cut sets; `equal_partitions` = the number of divisors (exhaustive oracles; accepted tests for n ≤ 8) |
`

**Note.** For n = 6, 2^5 = 32 and τ(6) = 4. The coordinator does not recompute those values.

## G.5.10 PROJECT-10

`
| Request bundle `MachineRequest` | Result bundle `MachineReport` |
| `fixtures`: fixture input documents (by SHA) · `plan`: StagePlan · **`requirements`: StageRequirement** · `edges`: the approved edge rule set (by SHA) | `stages`: Stage · `contributions`: Contribution (outcomes only) · `edges`: EdgeCheck · `status`: MachineStatus · `assumptions`: Assumption · `limitations`: Limitation |
`

`
| `schedule` | ENUM(completed, blocked, not-run, routing-error, failed) | R | **completed:** ran and published. **blocked:** a required input is a mathematical non-existence result. **not-run:** a requirement was not-run, routing-error or failed (see the optional-dependency table below). **routing-error:** a required contribution failed to route, or the request-level SORT failed, **before** any invocation (no run_id). **failed:** prepared and executed, with a non-ok execution status or a refused publication (has a run_id) |
| `run_id` | RUN | C | completed or failed only; **a blocked or not-run stage has no invocation** |
`

`
- **complete:** every stage completed.
- **complete-with-nonexistence:** some stages blocked or skipped optional inputs only because of mathematical non-existence, and nothing failed.
- **incomplete:** any routing-error, failed or not-run caused by a defect.
`

`
**F. Errors:** a failed stage (crash, timeout, invalid output, refused publication) gives `schedule` = failed, and dependants are not-run. P10 itself exits 0 with the report, unless its own trusted configuration is broken (exit 1).

**G. Integration:** runs 01–09 (I-16). Contains no mathematics.
`

**Note.** Unavailability is a defect relative to a complete machine, so T01 and the later full ten-position report are `incomplete`. The library returns a report or a refusal. It does not exit the process.

## G.6 I-20

`
| **I-20** | P01 CountResult(partitions, equal_partitions) | P09 `CorrespondRequest.counts` | `counts` | n equal (AR-20) |
`

`
**Every edge** checks X.V1–X.V4 (§G.1.4), interface versions, units (U1, U2), the recorded assumptions, and propagates non-existence as `blocked`, never as numbers.
`

**Note.** PROJECT-01 has no incoming DATA edge. I-20 is the outgoing count edge to P09. It stays pending until PROJECT-09 exists.

## Accepted design passages that this package does not rewrite

- PROJECT-10 REQUIREMENTS ED-4, ED-12, ED-15, ED-18, ED-19, ED-23, ED-24, ED-25, ED-27.
- PROJECT-10 PROGRESSIVE_VERIFICATION ED-16 and the four test kinds.
- PROJECT-01 integration REQUIREMENTS §8 and §9, including T01 until binding, I-20 pending, and the n = 6 CountResult expectation.
- COORDINATOR_EXTENSION.md later-extension list, items 1 through 8.
- Packaging REQUIREMENTS ED-23-2 and ED-23-3: versions `1.0.0`, folder `project01_v1.0.0`, executable `project01.exe`.
