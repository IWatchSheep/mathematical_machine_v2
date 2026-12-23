# PROJECT-01 integration requirements

**Status: Assignment 19 design. Awaiting ChatGPT's independent flowchart and design review, then the Author's design approval.** This file states how the accepted PROJECT-01 mathematical core is fitted to the accepted exchange, runner, sorter, and coordinator. It does not authorize Python, a command-line program, an executable, packaging, real coordinator integration, a commit, a push, or PROJECT-02.

The governing text is the original Mathematical Machine README, 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. Quoted passages are in [`GOVERNING_PASSAGES.md`](GOVERNING_PASSAGES.md). Where §G and §F differ, §G governs. The accepted mathematical design remains [`../design/`](../design/). The accepted core remains [`../core.py`](../core.py). Those bytes are not revised by this package.

ChatGPT writes `FLOWCHART.md` from the governing README. `CONSISTENCY.md` is that comparison. Neither file is part of this handover.

## 1. Where this design sits

**Governing requirement (V2 development order; §C PROJECT-01; §G.5.1).** After PROJECT-10 is published, PROJECT-01 is fitted to that architecture without changing the accepted mathematical core. PROJECT-02 through PROJECT-09 stay unstarted. Coordinator-first construction does not waive the mathematical dependencies for real execution.

**Engineering decision ED-19-1.** The integration design files live in `project01_ordered_units/integration_design/`. That directory is separate from the five frozen mathematical design documents in `project01_ordered_units/design/`. This proposal creates no Python package.

**Engineering decision ED-19-2.** Distinct later gates, each requiring its own Author authorization:

1. Design approval of this package.
2. Wrapper implementation, still without packaging.
3. Packaging of a frozen artifact.
4. Coordinator integration of that artifact.
5. Publication of the integrated PROJECT-01 stage.

This assignment stops at gate 1. No later gate is opened by writing these documents.

## 2. What stays unchanged

- The accepted PROJECT-01 core, its five mathematical design documents, tests, and evidence.
- INFRA-01, INFRA-02, and INFRA-03.
- The accepted PROJECT-10 coordinator, its frozen design, and the planned inventory.
- Historical publication snapshots, including `docs/PROJECT_10_PUBLICATION.md`.

A later necessary change to a protected contract is a separate proposal with independent review.

The core domain remains every integer `N ≥ 1`, with no digit cutoff. The wrapper does not add a mathematical algorithm, does not copy the core body, and does not let PROJECT-10 call the core in-process.

## 3. Adapter boundary

**Governing requirement (§B; §F.2.5; §G.5.1 D).** Reuse is by import. The wrapper imports the accepted public operations named in [`../INTERFACE.md`](../INTERFACE.md). It does not reimplement composition, cuts, classification, refinement, Boolean join, Boolean meet, or the two counts.

| G.5.1 operation | Accepted V2 function | Historical G.5.1 spelling |
|---|---|---|
| OP.DESCRIBE | `chain_from_cuts`, `chain_from_composition`, `blocks`, `block_lengths`, `classify`, `describe` | `SegmentedChain`, `cuts_to_composition`, `composition_to_cuts` |
| OP.EQUAL | `equal_partition`, `equal_partitions`, `positive_divisors` | `equal_partition_cuts`, `equal_partitions` |
| OP.REFINE | `refines` | `refines` |
| OP.JOINMEET | `boolean_join`, `boolean_meet` | `join`, `meet` |
| OP.COUNT | `partition_count`, `equal_partition_count` | `count_partitions`, `count_equal_partitions` |

**Engineering decision ED-19-3.** The historical function names in G.5.1 D are the original machine's spellings. V2 uses the accepted INTERFACE names. `join-meet` is the Boolean lattice operations. It is not `equal_partition_join`. The equal-partition join remains a core operation and is not a G.5.1 command.

The wrapper translates wire rows into core arguments, calls the accepted function, and translates the returned records into result rows. A core `TypeError` or `ValueError` on an already decoded request is a wrapper defect, exit 1, unless the same condition is already a documented schema rejection. The wrapper does not catch a mathematical absence as an exception, because the core returns those absences as records.

## 4. Command contract

**Governing requirement (§G.4.3; §G.5.1).** The five commands, request bundles, and result bundles are:

| Command | Request bundle | Result bundle |
|---|---|---|
| `describe` | `DescribeRequest` | `DescribeResult` |
| `equal-partitions` | `EqualPartitionsRequest` | `EqualPartitionsResult` |
| `refine` | `RefineRequest` | `RefineResult` |
| `join-meet` | `JoinMeetRequest` | `JoinMeetResult` |
| `count` | `CountRequest` | `CountResult` |

The planned inventory uses those same names. The first real coordinator invocation is `P01.count`, request `CountRequest`, result `CountResult`.

**Governing requirement (§G.4.3).** Schema `project01.io` version `1.0.0`. A later artifact is invoked as `project01.exe <command> --input <dir>/input.json --output <dir>/output.json`. The accepted runner passes the absolute executable path, the command, `--input`, the absolute input path, `--output`, and the absolute partial output path. The working directory is the fresh run directory (E-B.1). Standard output and standard error are not the result.

**Engineering decision ED-19-4.** This assignment designs that command-line contract. It does not write the command-line program or the executable. The historical spelling `project01.exe` is the architecture invocation form. The later artifact identity is assigned only at the packaging gate.

Exit codes follow E-C and G.4.3:

| Exit | Meaning |
|---|---|
| 0 | A successfully computed result, including a defined mathematical non-existence |
| 2 | Malformed or unsupported input; error document plus problems CSV |
| 1 | Handled internal failure; error document if possible |
| other | Crash; nothing trusted |

## 5. Tables, identities, and order

**Governing requirement (§G.5.1 A–C; §G.1.5).** Tables and keys are the G.5.1 tables. Rows appear sorted by primary key unless a list column carries order. `cuts` and `composition` keep mathematical order. `block_index` starts at 0.

**Engineering decision ED-19-5.** `describe` requires exactly one of `chains` or `compositions`, and that field is non-empty. Both present, both absent, or an empty chosen list is P01.E1. A composition row has no `n`. The chain size is the sum of `parts` (Bijection 2.1). An explicit sum mismatch cannot arise on this wire form; a non-positive part or an empty parts list is still P01.E1.

**Engineering decision ED-19-6.** Request `chain_id` values are caller-supplied IDs. Equal-partition result IDs are `eq.<n>.<d>`. Join and meet result IDs are `join.<pair_id>` and `meet.<pair_id>`. A derived ID that collides with an input `chain_id` is P01.E1. These spellings satisfy the ID grammar.

**Engineering decision ED-19-7.** Every request and result bundle has an optional `sources` field (F-12). A local fixture request may omit it or send an empty list. A result includes `sources`. Locally produced rows have no SourceRef. Copied input rows keep the original SourceRef rows (G.1.4).

**Governing requirement (G.4.4 F-2).** Architecture table `P01.T.CountResult` is named `Count` in the PROJECT-01 rule set, because the bundle is `CountResult`. The result field remains `counts`. The two names are not interchangeable.

**Engineering decision ED-19-8.** Result provenance uses producer component `P01`, interface version `1.0.0`, and artifact version `1.0.0` for the first V2 command contract. The Python package `INTERFACE_VERSION` remains `"1"`. Those strings are distinct, as INFRA-01 already distinguishes package interface version from wire versions. Provenance inputs are exactly one row: `input.json` and the SHA-256 of the request bytes, matching the accepted runner check.

Units: `n`, cuts, starts, and lengths are `unit(n)` (G.1.3). PROJECT-01 assumptions are none of A1–A6; those belong to later stages. The wrapper records no invented assumption.

## 6. Malformed input and mathematical non-existence

**Governing requirement (F.2.3; E-C; G.1.6; Bijection 3.1; accepted core).** Malformed input is exit 2. A well-formed mathematical "does not exist" is exit 0 with a status row and a reason. JSON `null` is never used.

P01.E1 schema rejections, exit 2:

- `n ≤ 0`, or `n` not a positive integer after INFRA-01 admission;
- a cut out of range, including `0` and `n`;
- a duplicate cut;
- a malformed composition, including empty parts or a part less than 1;
- a pair whose chains have different `n`;
- `d` present and not a positive integer;
- describe with both or neither of `chains` and `compositions`;
- a missing foreign key, a repeated primary key, or a derived-ID collision.

P01.E2 is any INFRA-01 error, including a float, a Boolean in an integer field, JSON `null`, a document over 1,048,576 bytes, depth over 32, or an integer over 100 digits.

**Resolution recorded under Section A.** G.5.1 F lists "d not a divisor" among P01.E1 schema errors. Bijection 3.1 defines `K_d` only when `d` divides `n`. A positive integer `d` that does not divide `n` is well-formed POS whose equal partition does not exist. F.2.3, E-C, and G.1.6 require a returned mathematical result, not an error. The accepted core returns `NoEqualPartition`. G.1.6 is the universal architecture rule for absence. This design follows F.2.3, E-C, G.1.6, and the accepted core. The G.5.1 F phrase is recorded as conflicting historical CLI wording. It is not followed. This paragraph is not an "I guess".

**Engineering decision ED-19-9.** `EqualPartitionsResult` adds table `P01.T.EqualAbsence`: `n` POS, `d` POS, `status` ENUM(`no-equal-partition`), `reason` TEXT. Primary key is (`n`, `d`). When `d` is absent, or `d` divides `n`, `absences` is empty. When `d` is present and does not divide `n`, exit 0, `chains`/`blocks`/`properties` are empty, and `absences` has one row with reason `d does not divide n`. Empty chain tables without that absence row would be a silent default, which G.1.6 forbids. G.5.1 listed `chains`, `blocks`, and `properties` only; the added table is the G.1.6 representation. `d < 1` remains malformed, not absence.

`UndefinedEqualJoin` is not a G.5.1 command result. It stays a core record.

## 7. Exchange limits at the boundary

**Governing requirement (INFRA-01 INTERFACE; accepted core).** The core accepts every integer `N ≥ 1`. INFRA-01 rejects an integer of more than 100 digits, a document over 1,048,576 bytes, and depth over 32. The wrapper applies those limits at decode and encode. It does not change the core. A count whose result integers fit the exchange is returned even when listing every chain of that `n` would exhaust memory. `all_segmented_chains` is not a G.5.1 command. If a result document would exceed the byte limit, the wrapper exits 1 and trusts no truncated success document.

## 8. Runner, sorter, and coordinator binding

**Governing requirement (INFRA-02; INFRA-03; PROJECT-10 INTERFACE; E-B).** A later real invocation uses `Runner.prepare`, `Runner.execute`, and `Runner.publish`. The coordinator does not import `project01_ordered_units`. Documents use `decode_document` / `encode_document`. Sections use `check`, `tag`, `sort`, `assemble`, `store`, and `load` as applicable. Admission uses `generate` and `registry_for`. Only status `ok` with an intact sealed row is publishable.

**Engineering decision ED-19-10.** Until a later integration gate binds a packaged artifact, PROJECT-10 real mode keeps `P01.count` as `not-run` with reason `not-integrated`. T01 remains the ten-position unavailability case. A labeled synthetic fixture must not fill the real `CountResult` slot.

The later real binding, when authorized, supplies trusted pins: artifact path, artifact version, interface version, manifest SHA-256, PROJECT-01 rule-set bytes and architecture bytes with both trusted digests, and the planned-inventory digest `ae399fa8b2f519e935ffa15b94680ee02afa582311b0c4a6db19a851572bb133`. The coordinator report verifies only actual real runs.

The expected first real publication is `CountResult` for a declared `n`, with independently fixed counts. The worked example is `n = 6`, `partitions = 32`, `equal_partitions = 4`.

## 9. Edges and bundled dependencies

**Governing requirement (§C PROJECT-01; §G.5.1 G; §G.6).** PROJECT-01 has no incoming cross-project DATA edge. I-20 sends `CountResult(partitions, equal_partitions)` to P09 `CorrespondRequest.counts`, precondition `n` equal (AR-20). Every edge checks X.V1–X.V4, versions, units, and assumptions.

I-20 stays pending until PROJECT-09 exists. This design records the future interface. It does not implement the consumer and does not treat the edge as passed.

PROJECT-01 is bundled by 02 (skeleton only), 03, 05, 06, 07, and 09. Those are code dependencies. They are not DATA edges. M-A4 group skeletons use PROJECT-01 mathematics inside PROJECT-02; they are not a `P01.count` publication.

The full-machine report stays `incomplete` while PROJECT-02 through PROJECT-09 are unavailable. No fabricated `run_id`, row, or `blocked` status is written for an unavailable project. A subset integration status may be verified only inside its declared scope.

## 10. Progressive verification

The matrix is [`PROGRESSIVE_VERIFICATION.md`](PROGRESSIVE_VERIFICATION.md). Independently derived expected results are [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md). Planned later stages are [`PLANNED_STAGES.md`](PLANNED_STAGES.md). API mapping is [`API_MAPPING.md`](API_MAPPING.md).

Library entry points, consistent with the approved PROJECT-10 progressive verification design, and not a command-line program:

| Entry point | Scope at this stage |
|---|---|
| `verify_component("P01")` | PROJECT-01 mathematical tests, including the existing 38 |
| `verify_connection("I-20")` | Pending. Not a pass |
| `verify_integrated()` | Currently integrated real components and their invocation tests |
| `verify_complete()` | The permanent suite. It does not claim §F.6 checkpoint A or §F.8 |

A skipped, not-run, or pending check is reported as that. It is not a pass.

## 11. Outside this design

No implementation Python, CLI, executable, packaging, real stage integration, PROJECT-02 through PROJECT-09, commit, or push. No backup-designation write. The original Mathematical Machine and both permanent backup designations stay unchanged.
