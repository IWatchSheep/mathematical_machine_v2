# PROJECT-01 command-line requirements

**Status: Assignment 21A design corrections.** On 2026-12-22 the Author accepted the PROJECT-01 library wrapper and authorized Assignment 21, the PROJECT-01 command-line design. On 2026-12-23 the Author authorized Assignment 21A, the PROJECT-01 CLI boundary design corrections. This file states the later command-line contract. It does not authorize a production command-line program, packaging, an executable, a coordinator extension, a commit, a push, or PROJECT-02.

The accepted mathematical core remains [`../core.py`](../core.py). The accepted library wrapper remains [`../wrapper.py`](../wrapper.py). The Author-approved integration design remains [`../integration_design/`](../integration_design/). Those bytes are not rewritten. ChatGPT's Assignment 21 `FLOWCHART.md` and `CONSISTENCY.md` are adopted in this folder. Assignment 21A notes are appended after those independent bytes.

The Assignment 21 originals are preserved in [`previous/assignment-21/`](previous/assignment-21/).

## 1. Scope

**Engineering decision ED-21-1, retained.** The command-line design lives in `project01_ordered_units/cli_design/`. The existing integration-design and witness bytes stay unchanged. A later implementation, if authorized, adds a command-line adapter. It does not edit `core.py` or `wrapper.py`.

The command-line adapter is a process boundary around the accepted wrapper. It parses argv, checks the runner-created directory and paths, reads the request, selects a trusted pin, calls `wrap` once, and writes the wrapper outcome. Mathematics stays in the accepted core. Request admission, pin verification, TAG, SORT, preflight, and result encoding stay in the accepted wrapper.

This four-pin pilot remains `p01.n1`, `p01.n4`, `p01.n6`, and `p01.n12`. There is no general-`N` pin. The core domain remains every integer `N ≥ 1`. An unpinned `N` is unsupported trusted-container scope.

The first real coordinator invocation remains `P01.count`. T01 remains `not-run` / `not-integrated`. I-20 remains pending. PROJECT-02 waits for real PROJECT-01 integration acceptance.

## 2. Invocation

**Governing requirement (§G.4.3; E-B.1; accepted INFRA-02).** A later artifact is invoked as `project01.exe <command> --input <dir>/input.json --output <dir>/output.json`. The accepted runner passes:

1. the absolute executable path
2. the command
3. `--input`
4. the absolute input path
5. `--output`
6. the absolute partial output path

The working directory is the fresh run directory. Standard output and standard error are not the result.

**Engineering decision ED-19-4, retained.** The historical spelling `project01.exe` is the architecture invocation form. The later artifact identity is assigned only at the packaging gate. This V2 command contract is a new interface. It does not adopt the historical CLI identity `1.1.0`. Result provenance uses interface version `1.0.0` and artifact version `1.0.0`.

**Engineering decision ED-19A-1, revised by ED-19B-3, retained.** After the executable, argv contains exactly five tokens: command, `--input`, input-path, `--output`, output-path. The flags and their order are exact. Malformed argv writes nothing trusted and exits 1.

The five commands are `describe`, `equal-partitions`, `refine`, `join-meet`, and `count`.

## 3. Working directory and run identity

**Governing requirement (E-B.1; G.1.2 `RUN`; accepted runner).** The runner chooses `run_id` as 32 lowercase hex digits. The work directory is `approved_root/run_id`. The child working directory is that fresh directory. G.1.2 `RUN` admits every 32-lowercase-hex spelling, including `ffffffffffffffffffffffffffffffff`.

**Engineering decision ED-21-2, retained and clarified by D21-04.** The command-line adapter takes `run_id` from the final segment of the working directory. That segment must be exactly 32 lowercase hex digits. The library local marker `ffffffffffffffffffffffffffffffff` is refused even though it is 32 lowercase hex digits. An invalid working directory writes nothing trusted and exits 1.

The accepted `Runner.prepare` allocates 16 random bytes and does not exclude the all-`ff` spelling. That spelling is a valid `RUN` under G.1.2 and may be produced by the accepted runner. The child refusal is a deliberate pilot restriction. It is not a claim that the accepted runner cannot allocate that identity. A later compatibility decision may revisit the restriction. This assignment does not change the frozen runner. A later process test uses a controlled marker directory. It does not wait for a random collision.

A syntactically correct working-directory name is not a sealed invocation. The child cannot authenticate runner ownership from the basename. Actual runner ownership remains external to the child and belongs to later integration.

The working-directory spelling may contain a platform separator. The adapter uses that spelling only to read the final segment. Argv paths remain subject to the accepted path policy, which rejects a backslash and does not rewrite it.

The adapter builds `NormalizationContext(run_id)` from that segment. It does not use the library local marker as a runner identity.

## 4. Paths, reads, and writes

**Governing requirement (accepted INFRA-02 path policy; G.4.3; E-B.2).** The runner writes `input.json`. After a verified child exit 0, `Runner.execute` promotes `output.json.partial` to `output.json` in the run directory. The child writes `output.json.partial`. The child does not rename the partial file. The child does not write `output.json`. `Runner.publish` is a later sealed snapshot write to a separate permitted destination. It is not the run-directory promotion, and it forbids a work-directory destination.

**Engineering decision ED-21-3, revised by ED-21A-1 and ED-21A-2.** After argv and the working directory are accepted, the adapter checks paths before any write.

Argv spellings stay untouched. `lexical_absolute` must accept both `--input` and `--output`. A backslash in an argv path is refused and is not rewritten. The input basename is `input.json`. The output basename is `output.json.partial`. `output.json` is not a child write path.

`same_identity` is lexical. Windows folds ASCII case. Linux does not. It is not a physical identity check. `file_identity` expects a `lexical_absolute` string and returns a tuple, `None` when absent, or `UNKNOWN` for a link or a failed query.

**Engineering decision ED-21A-2.** Native Windows cwd typically contains backslashes. The adapter obtains the OS working-directory spelling and, only for that OS spelling, replaces `\` with `/` so that `lexical_absolute` and `file_identity` can be called. That conversion is not applied to argv paths. If the converted cwd spelling is not `lexical_absolute`, the check fails closed.

The adapter then:

- takes `parent_path` of the input path and of the output path
- requires both parents and the converted cwd to be ordinary directories, not links, not reparse points, and not `UNKNOWN`
- requires `file_identity` of both parents and of the converted cwd to be the same physical tuple
- walks ancestors of both argv paths and refuses a link or an unsupported check
- requires `open_ordinary(input)` to be ordinary, including refusal of a hard link
- treats any preexisting entry at `output.json.partial`, `output.json`, or `problems.csv` as not absent, including a dangling link or a hard link
- treats an unknown `lexists` or stat outcome as not absent

`problems.csv` and the final-name guard are derived from the verified parent with forward slashes: `parent + "/problems.csv"` and `parent + "/output.json"`. They are not formed by concatenating an unchecked native cwd. Every generated path is checked with `lexical_absolute`.

A path, identity, ordinary-file, or stale-name failure writes nothing trusted and exits 1.

`open_ordinary` is a pre-open check. It does not open the file. `create_exclusive` does not itself check ancestors. The adapter rechecks the bound directory, ordinary input, and absent write names at the actual read and write boundaries. The runner-controlled fresh directory is assumed not to be mutated concurrently by an untrusted writer. This design does not claim race-proof sandboxing.

**Engineering decision ED-21-4, revised by ED-21A-1.** The accepted `read_ordinary(path, limit)` is not the command-line read bound. That function loops while `total <= limit` and reads 1 MiB blocks, so it can return more than `limit` bytes. The independent Assignment 21 probe recorded a 2 MiB ordinary file with limit 1,048,576 returning 2,097,152 bytes. That observation is evidence of the difference from the required CLI-local bound. It is not a request to modify the accepted runner. Slicing after an unbounded read does not meet a read bound.

The adapter performs a CLI-local length-limited binary read:

1. Recheck `open_ordinary(input)` at the read boundary.
2. Open the ordinary file without following a link.
3. Read remaining bytes up to `BYTE_LIMIT + 1` (1,048,577). Stop at EOF or at that cap. Make no other input read.
4. Close the file. A close failure is a read failure.
5. Return the original bytes that were read.

An admitted request keeps those original bytes. A document of exactly 1,048,576 bytes is admitted to later exchange checks. A document of 1,048,577 bytes or more is later an exchange byte-limit refusal. The adapter does not truncate a longer file and then claim success. A read or close failure exits 1 and writes an internal error document to the partial path if that write is still safe.

Writes use exclusive creation and do not follow a link. The accepted `create_exclusive` returns `None` on success and a finding string otherwise. The adapter requires a full write and a successful close. The adapter writes only:

- success or error bytes to the runner-supplied partial path
- `problems.csv` derived from the verified parent, for exit 2

The adapter does not write any other path. On an error path it does not overwrite a partial already created by a failed write, and it does not remove stale files.

## 5. Failure precedence

**Engineering decision ED-21-5, retained.** The command-line adapter applies this order:

1. Argv is not exactly five tokens in the required order: write nothing trusted, exit 1.
2. Working-directory `run_id` is invalid, or is the library local marker: write nothing trusted, exit 1.
3. Path, identity, ordinary-file, or stale-name check fails: write nothing trusted, exit 1.
4. Command is not one of the five names: call `wrap` once with unused pin and unused normalization, then the common outcome writer. Exit 2 only if both error and CSV writes succeed.
5. Input read fails: exit 1, error document if possible. Wrap is not called.
6. Trusted pin inventory cannot be loaded, hashed, or CHECK-verified: exit 1, error document if possible. Wrap is not called.
7. Pin selection returns internal failure: exit 1, error document if possible. Wrap is not called.
8. Pin selection returns a selected trusted pin: one `wrap` call, as §6.
9. Write the wrapper outcome through the common writer, as §7.

Malformed argv is decided before the command vocabulary, because an incomplete argv does not supply a trusted output path. Path checks precede every write, including the unknown-command write. Unknown command is decided before the input read.

## 6. Trusted pin selection

**Governing requirement (ED-19B-5; CONTAINER.md; accepted wrapper).** Pin selection is trusted and explicit. The wrapper receives the selected container identity, the rule bytes, the architecture bytes, and both trusted digests. It does not infer the pin from a request-supplied digest. A later command-line program selects the independently pinned container whose declared `N` equals the request `n`. If no pin exists, the invocation is unsupported trusted-container scope, exit 2, and the core is not called.

The accepted wrapper requires a `TrustedPin` before it decodes. The request `n` is therefore obtained before that call.

**Engineering decision ED-21-6, revised by ED-21A-3.** There is no general-`N` pin. The adapter loads the four pinned rule and architecture files from the trusted design-data inventory, hashes those bytes, and compares the digests with the approved inventory and with the independently expected hashes in this package. A missing file or a digest mismatch is an internal failure. Request metadata and request-supplied digests are not authority.

All four pins are CHECK-verified. `check(rule_bytes, architecture_bytes)` must return exactly `CheckReport` with `passed is True`. A `Rejection`, a `RegistryFault`, a failed report, or any other type is an internal failure. Wrap is not called.

The generated request registries of the four pins have the same `project01.io` `1.0.0` structure, including nested descriptors. ChatGPT's independent Assignment 21 probe compared complete schema structures and exact decode bytes or canonical rejection and CSV equality for 23 samples. INFRA-01 decode does not compare a row `n` with `unit(N)`. Units remain sorter metadata. The wrapper pin check remains required.

Pin selection therefore uses accepted exact exchange admission, then the wrapper:

1. Verify all four trusted pin files and CHECK all four.
2. `read_rules` of the bootstrap `p01.n1` rule bytes must return exactly `Document`. `generate` of that document must return a mapping. `registry_for` of that mapping and the command's request bundle must return a one-schema registry. Any other shape is an internal failure.
3. This bootstrap supplies a request registry only. It is not authority for another `N`.
4. `decode_document` the original request bytes against that registry.
5. If decode returns exactly `Rejection`, select the bootstrap pin. The wrapper repeats admission and returns the input refusal. The core is not called.
6. If decode returns `RegistryFault` or any unexpected class, that is a caller-registry or trusted-API failure. The adapter does not call `wrap` and does not claim that a second admission would yield the same outcome. Exit 1, error document if possible.
7. If decode returns exactly `Document`, the payload must be exactly `Tagged` whose type name is the command's request bundle. Any other payload is an internal failure. Wrap is not called.
8. Collect the distinct integer `N` set, not the number of rows: the scalar `n` for `count` and `equal-partitions`; every Chain `n` for `describe` from chains, `refine`, and `join-meet`; every composition sum for `describe` from compositions. A composition sum of more than 100 digits is omitted from that set. The adapter does not coerce a field. Unknown fields are rejected by decode; they are not ignored.
9. If that set is exactly one integer `n` and a pinned container declares that `N`, select that container.
10. Otherwise select the bootstrap pin. Mixed `n`, missing usable `n`, an empty list, malformed later rows, nonempty sources, and unpinned `N` remain wrapper refusals. The adapter does not reclassify them.
11. Call `wrap` once with the selected pin, the original request bytes, and `NormalizationContext(run_id)`.

`select pin` returns either a selected trusted pin or an internal failure. The caller checks that return before `wrap`. An internal failure does not become a pin.

The adapter does not call the core. It does not TAG, SORT, or encode a result. It does not try all four pins. It does not parse JSON outside `decode_document`. A request-supplied digest cannot select a pin.

This reconciles integration pseudocode §11. That later mapping selected a pin before reading the input, and it did not say how `n` is known. The command-line adapter reads the input after path checks, admits the bytes with the accepted exchange, selects the pin from the admitted `n`, and then calls `wrap`.

Malformed input, mixed `n`, unsupported `N`, oversize documents, and nonempty SourceRefs keep the wrapper's failure precedence: decode, TAG/SORT, malformed mathematical input, no-source, unpinned or mixed `n`, operational bounds, derived IDs, then the core.

A malformed present row is not skipped so that mathematics can succeed. Wrapper preflight remains authoritative.

## 7. Wrapper call and process outcome

**Engineering decision ED-21-7, revised by ED-21A-4.** After complete command, path, read, and pin admission, the adapter calls the accepted `wrap` once. Unknown command also calls `wrap` once, before the input read, and then uses the same writer.

The writer first checks the outcome shape. The value must be exactly `WrapperOutcome`. `status` must be exactly `success`, `input-refusal`, or `internal-failure`. Success requires `result_bytes` to be bytes and requires `error_bytes` and `csv_bytes` to be absent. Input refusal requires `error_bytes` and `csv_bytes` to be bytes and requires `result_bytes` to be absent. Internal failure may have no `error_bytes`, as with a wrapper `RegistryFault`. An unexpected status, a missing mandatory byte field, or a wrong type is an internal failure. Exit 1.

Success writes the exact `result_bytes` to the partial path and exits 0 only after a full write and close, including a positive nondivisor `EqualAbsence`. Input refusal writes the canonical `error_bytes` to the partial path and `csv_bytes` as `problems.csv`, and exits 2 only when both writes and closes succeed. Internal failure writes `error_bytes` to the partial path if those bytes exist and the write is still safe, then exits 1. A failed required write exits 1 and is not claimed as exit 2. If the CSV write fails after the error document was written, the error evidence remains and the exit is 1. A failed success write may leave incomplete bytes. Those bytes are never trusted. No partial successful document is trusted. The child does not publish `output.json`. Child exit 0 is not runner `ok`.

**Engineering decision ED-21A-4, error factory.** A pre-wrap internal failure uses one concrete factory:

```
rejection_package([fault("type-constraint", "/cli", message=<stable safe text>)])
```

The result must be exactly `Rejection`. The adapter never calls `fault` with the invented kind `registry`. Failure codes and messages are fixed. Raw exception strings and unsafe paths are not required in the report. If the factory fails, the adapter still exits 1.

The runner verifies the canonical error document. Standard output and standard error are not the result. This pilot introduces no source authentication. The child calls neither `Runner.execute` nor `Runner.publish`.

## 8. Exit codes

| Exit | Meaning |
|---|---|
| 0 | A successfully computed result, including `EqualAbsence` |
| 2 | Malformed or unsupported input; error document plus problems CSV |
| 1 | Handled internal failure, path or I/O failure, invalid argv or working directory, or a required write that failed |
| other | Crash; nothing trusted |

## 9. Verification planned for a later implementation

A later command-line implementation, if authorized after this design is approved, tests the five commands, the eight source-free witnesses and their raw request SHA-256 provenance, malformed and extraneous argv, unknown command, pin selection for all four `N`, mixed and unsupported `N`, composition-only describe, SourceRef refusal, the nondivisor, read and write failures, invalid working directory, output and CSV boundaries, and safe path behavior.

The later vectors also record expected exit, files written, wrap-call count, and whether mathematics can run. They include parent mismatch, native Windows cwd, case aliases, linked ancestors, stale dangling names, hard-linked input, identity unavailable, path length, exact-limit and over-limit reads with read-count evidence, failed bootstrap and non-bootstrap CHECK, unknown or missing registry, `RegistryFault`, unexpected `Document` or payload, multirow same `N`, both describe alternative fields, empty list, oversized composition sum, unknown metadata fields, malformed outcomes, error-factory failure, write or close failure, and a controlled local-marker directory.

Those process tests are distinct from future frozen executable artifact tests and from actual coordinator integration. This assignment runs neither the command-line program nor those later gates. Test-only injections are recorded separately from real I/O observations.

Cumulative verification retains the protected 303 tests, the 37 wrapper tests, the independent Assignment 20A probe, the independent Assignment 21 CLI design probe, the witnesses, and the preceding supplementary checks. T01 is unchanged. I-20 remains pending.

## 10. Outside this design

No production command-line Python, packaging, executable, coordinator extension, real `P01.count` binding, PROJECT-02, commit, or push. No backup-designation write. The original Mathematical Machine and both permanent backup designations stay unchanged. Accepted `machine_runner/paths.py` is not modified.
