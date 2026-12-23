# PROJECT-01 integration requirements

**Status: Author-approved Assignment 19B design, with Assignment 20 implementation-reading clarifications and Assignment 20A boundary corrections.** On 2026-12-22 the Author approved the PROJECT-01 integration design and authorized Assignment 20, the library wrapper only. On the same day the Author authorized Assignment 20A, the library wrapper corrections. This file states how the accepted PROJECT-01 mathematical core is fitted to the accepted exchange, runner, sorter, and coordinator. Assignment 20A authorizes only the four wrapper-boundary corrections. It does not authorize a command-line program, an executable, packaging, real coordinator integration, a commit, a push, or PROJECT-02.

The governing text is the original Mathematical Machine README, 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. Quoted passages are in [`GOVERNING_PASSAGES.md`](GOVERNING_PASSAGES.md). Where §G and §F differ, §G governs. The accepted mathematical design remains [`../design/`](../design/). The accepted core remains [`../core.py`](../core.py). Those bytes are not revised by this package.

ChatGPT's independent flowchart is [`FLOWCHART.md`](FLOWCHART.md). The Assignment 19 comparison is [`CONSISTENCY.md`](CONSISTENCY.md). Assignment 19A notes and ChatGPT's Assignment 19A review are adopted bytes. Assignment 19B notes and ChatGPT's Assignment 19B acceptance are adopted bytes. Assignment 20 notes are appended after those adopted bytes. The Assignment 19 originals are in [`previous/assignment-19/`](previous/assignment-19/). The Assignment 19A originals are in [`previous/assignment-19a/`](previous/assignment-19a/). The Assignment 19B originals are in [`previous/assignment-19b/`](previous/assignment-19b/).

## 1. Where this design sits

**Governing requirement (V2 development order; §C PROJECT-01; §G.5.1).** After PROJECT-10 is published, PROJECT-01 is fitted to that architecture without changing the accepted mathematical core. PROJECT-02 through PROJECT-09 stay unstarted. Coordinator-first construction does not waive the mathematical dependencies for real execution.

**Engineering decision ED-19-1.** The integration design files live in `project01_ordered_units/integration_design/`. That directory is separate from the five frozen mathematical design documents in `project01_ordered_units/design/`. This proposal creates no Python package.

**Engineering decision ED-19-2.** Distinct later gates, each requiring its own Author authorization:

1. Design approval of this package.
2. Library wrapper implementation, without a command-line program, packaging, or file I/O.
3. Command-line program and executable packaging of a frozen artifact.
4. Coordinator integration of that artifact, after a separately reviewed real-mode coordinator extension.
5. Publication of the integrated PROJECT-01 stage.

The Author approved gate 1 on 2026-12-22 and authorized gate 2, the library wrapper only. No later gate is opened by that authorization.

**Engineering decision ED-19B-1.** The proposed adapter scope of this package is the four-pin pilot `p01.n1`, `p01.n4`, `p01.n6`, and `p01.n12`. That scope is distinct from the mathematical core domain `N ≥ 1` and from a future general command-line program. A later pin for another `N` is a separately reviewed design-data act.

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

**Engineering decision ED-19B-2.** The library wrapper receives the command, the request bytes, a trusted pin, and a trusted normalization context. It returns canonical result bytes or a rejection. It performs no command-line parsing and no file I/O. Command-line mapping, partial-path writes, and problems CSV writes belong to the later command-line gate.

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

**Engineering decision ED-19-4.** This assignment designs that command-line contract for the later gate. It does not write the command-line program or the executable. The historical spelling `project01.exe` is the architecture invocation form. The later artifact identity is assigned only at the packaging gate. This V2 command contract is a new interface. It does not adopt the historical CLI identity `1.1.0`. Result provenance uses interface version `1.0.0` and artifact version `1.0.0` for the first V2 command contract. The Python package `INTERFACE_VERSION` remains `"1"`.

Exit codes follow E-C and G.4.3:

| Exit | Meaning |
|---|---|
| 0 | A successfully computed result, including a defined mathematical non-existence |
| 2 | Malformed or unsupported input; error document plus problems CSV |
| 1 | Handled internal failure, including a documented resource or representability refusal; error document if possible |
| other | Crash; nothing trusted |

**Engineering decision ED-19A-1, revised by ED-19B-3.** After the executable, argv contains five tokens: command, `--input`, input-path, `--output`, output-path. Malformed argv, including a missing token or a wrong flag order, writes nothing trusted and exits 1. The accepted runner always supplies those five tokens. An unknown command is unsupported input, exit 2, with an error document and problems CSV. The library wrapper does not inspect argv.

## 5. Tables, identities, and order

**Governing requirement (§G.5.1 A–C; §G.1.5).** Tables and keys are the G.5.1 tables, plus the Author-approved `EqualAbsence` table. Rows appear sorted by primary key unless a list column carries order. `cuts` and `composition` keep mathematical order. `block_index` starts at 0.

The checked containers, keys, units, cardinalities, conditions, writers, and pins are [`CONTAINER.md`](CONTAINER.md).

**Engineering decision ED-19-5.** `describe` requires exactly one of `chains` or `compositions` to be present. Presence is tested first. The chosen list is then required to be non-empty. Both present, including a present empty list beside a non-empty list, both absent, or an empty chosen list is P01.E1. A composition row has no `n`. The chain size is the sum of `parts` (Bijection 2.1). A non-positive part or an empty parts list is P01.E1. A composition whose sum exceeds 100 digits is a representability refusal, exit 1, not P01.E1. The composition sum is checked against the declared `N` of the trusted pin before the core call.

**Engineering decision ED-19-6.** Request `chain_id` values are caller-supplied IDs of at most 64 characters (G.1.2). Equal-partition result IDs are `eq.<n>.<d>` when that spelling is at most 64 characters. Join and meet result IDs are `join.<pair_id>` and `meet.<pair_id>` when those spellings are at most 64 characters. A derived ID that would exceed 64 characters is unsupported input, exit 2. The wrapper does not truncate. A derived ID that collides with an input `chain_id` is P01.E1. `pair_id` longer than 59 characters cannot form a valid `join.` or `meet.` ID. Derived-ID length is checked before any materializing core call.

**Engineering decision ED-19-7, revised by ED-19B-4.** Every request and result bundle has an optional `sources` field (F-12). A local fixture request may omit it. A canonical local result omits `sources` when the list is empty. The accepted sorter omits empty `sources` on SORT. Offering `sources: []` is a STORE `normalization-mismatch`. Locally produced rows have no SourceRef.

This four-pin pilot admits no nonempty SourceRef. A request whose `sources` list is present and nonempty is unsupported input, exit 2. The wrapper does not search filenames from untrusted input. SORT is not source verification (F-20; V-1 through V-3; G.1.4 X.V1 through X.V4). A later verified-source contract needs actual fixture bytes, trusted digests, typed schema and keys, and copied-value equality. The library must receive that trusted evidence. Absence of source bytes or maps yields `identity_only`, not `complete`. Hashes are not invented.

The positive SourceRef witness `joinmeet_n12_src` remains structural SORT evidence. Its digest of sixty-four `b` characters is a placeholder. It is not a wrapper success. Changing that digest or the original key does not make SORT refuse, which is expected sorter behavior.

A later verified-source mapping, when separately approved, would preserve original source identities, would not copy a ChainPair SourceRef onto a Refinement row, and would point derived rows at the original sources of the input rows they used. That mapping is not admitted by this pilot.

**Governing requirement (G.4.4 F-2).** Architecture table `P01.T.CountResult` is named `Count` in the PROJECT-01 rule set, because the bundle is `CountResult`. The result field remains `counts`. The two names are not interchangeable.

**Engineering decision ED-19-8.** Result provenance uses producer component `P01`, interface version `1.0.0`, and artifact version `1.0.0`. Provenance inputs are exactly one row: `input.json` and the SHA-256 of the request bytes, matching the accepted runner check. SORT regenerates the envelope. The wrapper restores producer provenance after SORT and before returning the canonical result. Provenance is not dropped.

**Engineering decision ED-19A-2.** Units follow G.1.3 `unit(N)` for chain coordinates. The accepted checker admits only concrete `unit(N)`. This design therefore pins n-specific containers. G.1.3's `unit(n)` remains the mathematical notation. It is not written into a checked rule document. Dimensionless re-labeling is not used. The core domain and the supported trusted-container scope are distinct. A request whose chain rows do not share one `n`, or whose `n` has no pinned container, is unsupported trusted-container scope, exit 2. The core still accepts mixed-n describe mathematically. Trusted TAG/SORT of that request waits for a separately reviewed rule-language change or a later pin policy.

`n`, cuts, starts, lengths, composition parts, and `block_length` carry `unit(N)` of the pinned container. Partition counts, `block_count`, identifiers, and Booleans are dimensionless. PROJECT-01 assumptions are none of A1–A6.

**Engineering decision ED-19B-5.** Pin selection is trusted and explicit. The library wrapper receives the selected container identity, the rule bytes, the architecture bytes, and both trusted digests. It does not infer the trusted pin from a request-supplied rule digest. A composition-only request has no `n` field; after the composition sum is known, that sum must equal the declared `N` of the supplied pin. An ordinary fixture invocation supplies the pin for the intended `N`. A later command-line program, if authorized, selects the independently pinned container whose declared `N` equals the request `n`. If no pin exists, the invocation is unsupported trusted-container scope, exit 2, and the core is not called.

## 6. Malformed input and mathematical non-existence

**Governing requirement (F.2.3; E-C; G.1.6; Bijection 3.1; accepted core).** Malformed input is exit 2. A well-formed mathematical "does not exist" is exit 0 with a status row and a reason. JSON `null` is never used.

P01.E1 schema rejections, exit 2, category `InputError`, kind `schema`:

- `n ≤ 0`, or `n` not a positive integer after INFRA-01 admission;
- a cut out of range, including `0` and `n`;
- a duplicate cut;
- a malformed composition, including empty parts or a part less than 1;
- a pair whose chains have different `n`;
- `d` present and not a positive integer;
- describe with both or neither of `chains` and `compositions`, or an empty chosen list;
- a missing foreign key, a repeated primary key, or a derived-ID collision.

**Engineering decision ED-19B-6.** P01.E1 calls the accepted fault factory `fault("type-constraint", location, message=...)` and then `rejection_package([fault])`. The wire kind is `schema` and the category is `InputError`. The wrapper does not construct a wire `schema` as a fault class. SORT rejection rows are not exchange `Fault` objects. An exit 2 SORT or value refusal is converted to a defined location and message, then packaged by `rejection_package`.

P01.E2 is any INFRA-01 error, including a float, a Boolean in an integer field, JSON `null`, a document over 1,048,576 bytes, depth over 32, or an integer over 100 digits. INFRA-01 `type-constraint` maps to `InputError` / `schema`.

**Author-approved V2 interface amendment.** G.5.1 F lists "d not a divisor" among P01.E1 schema errors. G.1.6 is earlier in §G than G.5.1. No later correction of that specific CLI sentence was found. Precedence is therefore not claimed. On 2026-12-22 the Author approved representing a positive nondivisor as mathematical non-existence, with an explicit `EqualAbsence` result rather than an error. That approval is a V2 interface amendment. The original README is not changed. The accepted core is not changed.

**Engineering decision ED-19-9.** `EqualPartitionsResult` adds table `P01.T.EqualAbsence`: `n` POS, `d` POS, `status` ENUM(`no-equal-partition`), `reason` TEXT. Primary key is (`n`, `d`). When `d` is absent, or `d` divides `n`, `absences` is empty. When `d` is present and does not divide `n`, exit 0, `chains`/`blocks`/`properties` are empty, and `absences` has one row with reason `d does not divide n`. Empty chain tables without that absence row would be a silent default, which G.1.6 forbids. `d < 1` remains malformed, not absence.

`UndefinedEqualJoin` is not a G.5.1 command result. It stays a core record.

## 7. Exchange limits and operational bounds

**Governing requirement (INFRA-01 INTERFACE; accepted core).** The core accepts every integer `N ≥ 1`. INFRA-01 rejects an integer of more than 100 digits, a document over 1,048,576 bytes, and depth over 32. The wrapper applies those limits at decode and encode. It does not change the core.

**Engineering decision ED-19A-3, revised by ED-19B-7.** Operational preflight happens after admission and before the core call. The order is:

1. INFRA-01 decode and TAG/SORT.
2. Malformed mathematical input, including `n < 1` and `d < 1`, exit 2.
3. Unpinned or mixed `n`, unsupported trusted-container scope, exit 2. The core is not called.
4. Operational bounds for a supported pinned `n`, exit 1. The core is not called when the bound is exceeded.
5. Derived-ID length and collision checks, before materialization.
6. The accepted core call.

| Bound | Limit | Outcome |
|---|---|---|
| count `n` | `n ≤ 333` when that `n` is a supported pin | `n = 333` returns `2^332`, 100 digits. `n = 334` would need 101 digits. Exit 1, no core call |
| equal-partitions, `d` absent | `n ≤ 333` when that `n` is a supported pin | listing uses `positive_divisors`, which loops through `n`. Exit 1 above the bound |
| equal-partitions, `d` present, nondivisor | `n` any admitted supported POS | sparse `EqualAbsence`. Remainder is a size guard only. The accepted core still determines absence. Not a resource refusal and not P01.E1 |
| equal-partitions, `d` present, divisor | derived ID at most 64 characters; `n/d - 1 ≤ 10000`; estimated result bytes within 1,048,576 | otherwise exit 1 or, for a long ID, exit 2. `equal_partition` is not called until those checks pass |
| composition sum | at most 100 digits, and equal to the declared pin `N` | digit overflow exit 1; pin mismatch exit 2 |
| result document, including any later nonempty `sources` | at most 1,048,576 bytes | otherwise exit 1 |

The four production pins admit only `n` in `{1, 4, 6, 12}`. Under those pins, `n = 333` and `n = 334` are unsupported trusted-container scope, exit 2. They are mathematical boundary cases, or test-only trusted-pin cases, and they are not reachable as production-pin successes. A test-only pin for `n = 333` or `n = 334` is labeled as such and is not a production pin.

**Engineering decision ED-20-1.** The library returns a typed `WrapperOutcome` with fields `status`, `result_bytes`, `error_bytes`, and `csv_bytes`. `status` is exactly `success`, `input-refusal`, or `internal-failure`. Success carries canonical result bytes and no error bytes. Input refusal carries the canonical error document and problems CSV. Internal failure carries an error document when one can be built. A result-encode `Rejection` is an internal failure, even though the exchange record type is the same as an input `Rejection`.

**Engineering decision ED-20-2.** A refused `SortOutcome` is converted row by row. The location is `/payload`, then `/table`, then `/key`, then `/column`, omitting empty parts. The message is the SORT `check` name, then `: ` and `reason` when `reason` is nonempty. Each row becomes `fault("type-constraint", location, message=message)`. An unexpected SORT type is an internal failure. No field is read before the exact type check.

**Engineering decision ED-20-3.** Preflight is a complete separate pass over the whole request. The order is malformed input, then no-source, then unpinned or mixed `n`, then operational bounds, then derived IDs, then the conservative size guard, then the accepted core. A malformed later row or pair never permits a prior partial mathematical computation or success.

**Engineering decision ED-20-4.** The composition-sum overflow guard is the exception to that ordering. After malformed parts are refused, a sum of more than 100 digits is a representability refusal. Otherwise a sum unequal to the pin is unsupported. Neither case calls the core.

**Engineering decision ED-20-5.** The production adapter verifies the supplied pin identity and both digest and byte identities against the approved four-pin inventory. A caller-created self-consistent fifth container is refused. A test-only pin is not admitted by the production adapter.

**Engineering decision ED-20-6.** With `n ≤ 12` and a request already bounded by 1,048,576 bytes, result expansion is finite. Assignment 20 used `2048 + 256 × emitted chains + 128 × n × emitted chains + 256 × pair or count rows`. Assignment 20A replaces that formula. The Assignment 20A bound is recorded in ED-20A-4. If the estimate exceeds 1,048,576, the outcome is an internal failure and the core is not called. After encoding, the accepted exchange byte cap is enforced on the exact result bytes. Truncated output is not trusted. A larger future pin or a generalized resource estimator is a separate design-data gate.

**Engineering decision ED-20A-1.** Before inventory lookup, comparison, or hashing, the wrapper checks exact field types of `TrustedPin` and `NormalizationContext`. `rule_set`, `rules_sha256`, and `architecture_sha256` are exact builtin `str`. `declared_n` is an exact positive builtin `int`; a Boolean or a float is refused. `rules_bytes` and `architecture_bytes` are exact immutable `bytes`; a `bytearray` is refused. `run_id` is an exact builtin `str` of 32 lowercase hex digits. A missing field is an internal failure. There is no coercion. An invalid trusted field is an internal failure, not an input refusal, and the core is not called. A frozen dataclass is not a type validator.

**Engineering decision ED-20A-2.** The public `APPROVED_PINS` inventory is a read-only mapping of read-only rows. Neither the outer map nor a nested row is a mutable authority. Lookup remains available to callers and tests. Attempted insertion or nested replacement fails. The four real pins stay byte-identical and digest-identical. This protects ordinary library use of a fixed inventory. It is not a claim that arbitrary Python code cannot rewrite module globals.

**Engineering decision ED-20A-3.** `generate` must return a mapping that contains both the request bundle and the result bundle. `registry_for` is then called separately for each. An accepted `SortOutcome` has exact Boolean `accepted`, and an accepted payload is an exact `Tagged` whose type name is the expected bundle. A refused `SortOutcome` has a tuple of exact `RejectionRow` values. Request SORT rows `ruleset-not-approved` and `unauthorized-writer` are trusted-context failures, internal failure, not input refusal. Other authentic request SORT rows remain input refusals under ED-20-2. An unexpected outcome, registry, payload, or row shape is an internal failure. No field is read before the exact type check. Authentic exchange input `Rejection` values remain input refusals. A result-encode `Rejection` remains an internal failure. Anticipated API exceptions at this boundary are `TypeError`, `ValueError`, `KeyError`, and `AttributeError`; they become internal failures. `BaseException` is not caught. No core call and no partial success follow an invalid admission.

**Engineering decision ED-20A-4.** The conservative preflight bound for the four-pin pilot is:

- envelope and provenance: 1,024 bytes
- `Chain` row: 256 bytes
- `Block` row: 192 bytes
- `ChainProperties` row: 256 bytes
- `Refinement` row: 192 bytes
- `JoinMeet` row: 256 bytes
- `EqualAbsence` row: 512 bytes, covering a 100-digit `d`
- `Count` row: 256 bytes

The command estimates are:

- `describe`: `1024 + C × (256 + 256 + n × 192)`
- `equal-partitions` with `d` omitted: `1024 + n × (256 + 256 + n × 192)`
- `equal-partitions` with a divisor `d`: `1024 + 256 + 256 + n × 192`
- `equal-partitions` with a nondivisor `d`: `1024 + 512`
- `refine`: `1024 + P × 192`
- `join-meet`: `1024 + (C + 2P) × 256 + P × 256`
- `count`: `1024 + 256`

`C` is the admitted chain or composition count. `P` is the admitted pair count. `n` is the declared pin. These row bounds cover a 64-character identifier, `n ≤ 12`, at most 11 cuts, composition parts, Boolean values, and punctuation. Measured Assignment 20A sizes include the ChatGPT reproduction of 100 long `n = 1` describe identifiers at 41,886 bytes, against this estimate of 71,424 bytes. The bound may over-refuse a request whose exact encode would still fit. That tradeoff is accepted for this pilot. The exact encode cap remains 1,048,576 bytes.

The conservative cut bound `10000` is an engineering size guard. It is not a mathematical cutoff of the core. For the four production pins the largest equal-partition cut list has length 11.

A resource refusal is not mathematical absence. Huge inputs are not executed as probes. Every encode `Rejection`, including a digit-size rejection, and every `RegistryFault` is handled. No truncated success document is trusted. Output capacity includes any later nonempty `sources`. Encode refusal is exit 1.

`all_segmented_chains` is not a G.5.1 command.

## 8. Runner, sorter, and coordinator binding

**Governing requirement (INFRA-02; INFRA-03; PROJECT-10 INTERFACE; E-B).** A later real invocation uses `Runner.prepare`, `Runner.execute`, and `Runner.publish`. The coordinator does not import `project01_ordered_units`. Documents use `decode_document` / `encode_document`. Sections use `check`, `tag`, `sort`, `assemble`, `store`, and `load` as applicable. Admission uses `generate` and `registry_for` separately for the request bundle and the result bundle. Only status `ok` with an intact sealed row is publishable.

The wrapper does not sort rows by hand. TAG and SORT of the accepted sorter produce the canonical payload. The request registry is `registry_for(generate(checked rules), request bundle)`. The result registry is `registry_for(..., result bundle)`. Encode uses `incoming`, `tagged`, and `provenance`. Direct construction of `Incoming` is refused by the accepted codec.

**Engineering decision ED-19B-8.** Return and type dispatch is exact:

- `check` returns a `CheckReport` or an exchange refusal. A failed CHECK is exit 1.
- `decode_document` returns an exact `Document` before any field is read. A `Rejection` is exit 2. A `RegistryFault` is exit 1.
- `tag` returns bytes before `sort` is called. Any other TAG result is dispatched as `Rejection` exit 2 or infrastructure refusal exit 1.
- `sort` returns a `SortOutcome`, a `Rejection`, a `RegistryFault`, or another infrastructure refusal. An accepted outcome is required. A SORT input refusal is converted to an exchange error, exit 2. A pin, CHECK, or other infrastructure refusal is exit 1.
- Read and write I/O failures at the later command-line gate are exit 1. The library wrapper performs no file I/O.

**Engineering decision ED-19B-9.** The library wrapper's trusted normalization context is distinct from a real runner invocation and from a section writer identity. SORT of a result requires an invocation writer with a nonempty `run_id`. The local normalization marker is the 32 lowercase hex token `ffffffffffffffffffffffffffffffff`. That token is not a runner `run_id`. Two nonempty normalization markers produce identical payload bytes. The local marker must never become a real invocation identity. STORE still uses the coordinator's actual sealed invocation. The accepted runner receives no extra arguments.

A later command-line child, when authorized, takes the work-directory basename as the runner-chosen `run_id`. The basename must be 32 lowercase hex digits. That CLI policy is not a library argument.

**Engineering decision ED-19A-4, revised by ED-19B-10.** At the later command-line gate, exit 2 writes the canonical error document to the runner-supplied `--output` path, which is `output.json.partial`. The companion problems CSV is `problems.csv` in the fresh run directory. Exit 1 writes an error document to the same partial path if possible, including after a failed result encoding or an exception path. If the required error document or CSV cannot be written, the process does not claim exit 2. The runner verifies the canonical error document. It does not verify the CSV. No partial successful document is written. The library wrapper returns the rejection bytes and does not write those files.

**Engineering decision ED-19-10.** Until a later integration gate binds a packaged artifact, PROJECT-10 real mode keeps `P01.count` as `not-run` with reason `not-integrated`. T01 remains the ten-position unavailability case. A labeled synthetic fixture must not fill the real `CountResult` slot.

Configuration alone cannot activate real mode. The accepted `bind_stage_plan` rejects a real available stage as a missing contributor. Real-mode admission, routing, and invocation currently use fixture maps. The later coordinator extension is [`COORDINATOR_EXTENSION.md`](COORDINATOR_EXTENSION.md). Production coordinator bytes stay unchanged now.

The later real binding, when authorized, supplies trusted pins: artifact path, artifact version, interface version, manifest SHA-256, the `p01.n6` rule-set bytes and architecture bytes with both trusted digests, and the planned-inventory digest `ae399fa8b2f519e935ffa15b94680ee02afa582311b0c4a6db19a851572bb133`. The coordinator report verifies only actual real runs.

The expected first real publication is `CountResult` for `n = 6`, `partitions = 32`, `equal_partitions = 4`.

## 9. Edges and bundled dependencies

**Governing requirement (§C PROJECT-01; §G.5.1 G; §G.6).** PROJECT-01 has no incoming cross-project DATA edge. I-20 sends `CountResult(partitions, equal_partitions)` to P09 `CorrespondRequest.counts`, precondition `n` equal (AR-20). The Count row `n` carries `unit(N)` of that verified `n`. `partitions` and `equal_partitions` are dimensionless. Every edge checks X.V1–X.V4, versions, units, and assumptions.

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

Assignment 20 authorizes the library wrapper only. No command-line program, executable, packaging, real stage integration, PROJECT-02 through PROJECT-09, commit, or push. No backup-designation write. The original Mathematical Machine and both permanent backup designations stay unchanged.
