# PROJECT-01 command-line requirements

**Status: Assignment 21 design only.** On 2026-12-22 the Author accepted the PROJECT-01 library wrapper and authorized Assignment 21, the PROJECT-01 command-line design. This file states the later command-line contract. It does not authorize a production command-line program, packaging, an executable, a coordinator extension, a commit, a push, or PROJECT-02.

The accepted mathematical core remains [`../core.py`](../core.py). The accepted library wrapper remains [`../wrapper.py`](../wrapper.py). The Author-approved integration design remains [`../integration_design/`](../integration_design/). Those bytes are not rewritten. ChatGPT writes `FLOWCHART.md` and `CONSISTENCY.md` independently. This package leaves those two files absent.

## 1. Scope

**Engineering decision ED-21-1.** The command-line design lives in `project01_ordered_units/cli_design/`. The existing integration-design and witness bytes stay unchanged. A later implementation, if authorized, adds a command-line adapter. It does not edit `core.py` or `wrapper.py`.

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

**Governing requirement (E-B.1; G.1.2 `RUN`; accepted runner).** The runner chooses `run_id` as 32 lowercase hex digits. The work directory is `approved_root/run_id`. The child working directory is that fresh directory.

**Engineering decision ED-21-2.** The command-line adapter takes `run_id` from the final segment of the working directory. That segment must be exactly 32 lowercase hex digits. The library local marker `ffffffffffffffffffffffffffffffff` is refused even though it is 32 lowercase hex digits. An invalid working directory writes nothing trusted and exits 1.

The working-directory spelling may contain a platform separator. The adapter uses that spelling only to read the final segment. Argv paths remain subject to the accepted path policy, which rejects a backslash and does not rewrite it.

The adapter builds `NormalizationContext(run_id)` from that segment. It does not use the library local marker as a runner identity.

## 4. Paths, reads, and writes

**Governing requirement (accepted INFRA-02 path policy; G.4.3; E-B.2).** The runner writes `input.json` and later publishes `output.json`. The child writes `output.json.partial`. The child does not rename the partial file. The child does not write `output.json`.

**Engineering decision ED-21-3.** After argv and the working directory are accepted, the adapter checks paths before any write:

- `--input` and `--output` are accepted `lexical_absolute` paths. A backslash is refused.
- The input basename is `input.json`. The output basename is `output.json.partial`.
- The parent of `--input` and the parent of `--output` are the working directory, compared by directory identity. A Windows alias does not bypass that comparison.
- `input.json` is an ordinary file. Links, directories, and special files are refused.
- `output.json.partial`, `output.json`, and `problems.csv` are absent before the child writes. A collision or stale name is refused.
- Linked ancestors are refused. An unsupported identity check fails closed.

A path, identity, or stale-name failure writes nothing trusted and exits 1.

**Engineering decision ED-21-4.** The input read is ordinary and bounded. The adapter reads at most 1,048,577 bytes. A read failure exits 1 and writes an error document to the partial path if that write is still safe. Bytes beyond 1,048,576 are not required: the accepted exchange rejects a document over 1,048,576 bytes.

Writes use exclusive creation and do not follow a link. The adapter writes only:

- success or error bytes to the runner-supplied partial path
- `problems.csv` in the working directory, for exit 2

The adapter does not write any other path.

## 5. Failure precedence

**Engineering decision ED-21-5.** The command-line adapter applies this order:

1. Argv is not exactly five tokens in the required order: write nothing trusted, exit 1.
2. Working-directory `run_id` is invalid, or is the library local marker: write nothing trusted, exit 1.
3. Path, identity, ordinary-file, or stale-name check fails: write nothing trusted, exit 1.
4. Command is not one of the five names: write the unknown-command error document and `problems.csv`, exit 2 if both writes succeed, otherwise exit 1.
5. Input read fails: exit 1, error document if possible.
6. Trusted pin inventory cannot be loaded or verified: exit 1, error document if possible. The wrapper is not called.
7. Pin selection and one `wrap` call, as §6.
8. Write the wrapper outcome, as §7.

Malformed argv is decided before the command vocabulary, because an incomplete argv does not supply a trusted output path. Path checks precede every write, including the unknown-command write.

## 6. Trusted pin selection

**Governing requirement (ED-19B-5; CONTAINER.md; accepted wrapper).** Pin selection is trusted and explicit. The wrapper receives the selected container identity, the rule bytes, the architecture bytes, and both trusted digests. It does not infer the pin from a request-supplied digest. A later command-line program selects the independently pinned container whose declared `N` equals the request `n`. If no pin exists, the invocation is unsupported trusted-container scope, exit 2, and the core is not called.

The accepted wrapper requires a `TrustedPin` before it decodes. The request `n` is therefore obtained before that call.

**Engineering decision ED-21-6.** There is no general-`N` pin. The adapter loads the four pinned rule and architecture files from the trusted design-data inventory, hashes those bytes, and compares the digests with the approved inventory and with the independently expected hashes in this package. A missing file, a digest mismatch, or a failed CHECK is an internal failure. Request metadata and request-supplied digests are not authority.

The generated request registries of the four pins have the same `project01.io` `1.0.0` field types. INFRA-01 decode does not compare a row `n` with `unit(N)`. Assignment 21 recorded that equality in `review/CLI_ADMISSION_PROBE_21.txt`: the eight source-free witnesses, the structural SourceRef request, `n = 0`, `n = 8`, and a JSON float decode identically against all four generated request registries. Units remain sorter metadata. The wrapper pin check remains required.

Pin selection therefore uses accepted exact exchange admission, then the wrapper:

1. Verify all four trusted pin files.
2. CHECK and GENERATE the bootstrap container `p01.n1`. This bootstrap supplies a request registry only. It is not authority for another `N`.
3. `decode_document` the request bytes against `registry_for` of that bootstrap registry and the command's request bundle.
4. If decode returns a `Rejection` or `RegistryFault`, call `wrap` once with the bootstrap pin. The wrapper repeats admission and returns the same class of refusal. The core is not called.
5. If decode returns a `Document`, collect the request `n` values: the scalar `n` for `count` and `equal-partitions`; every Chain `n` for `describe` from chains, `refine`, and `join-meet`; every composition sum for `describe` from compositions. A composition sum of more than 100 digits is not used as a pin key.
6. If those values are one integer `n` and a pinned container declares that `N`, select that container.
7. Otherwise select the bootstrap pin. Mixed `n`, missing usable `n`, malformed later rows, nonempty sources, and unpinned `N` remain wrapper refusals. The adapter does not reclassify them.
8. Call `wrap` once with the selected pin, the original request bytes, and `NormalizationContext(run_id)`.

The adapter does not call the core. It does not TAG, SORT, or encode a result. It does not try all four pins. It does not parse JSON outside `decode_document`.

This reconciles integration pseudocode §11. That later mapping selected a pin before reading the input, and it did not say how `n` is known. The command-line adapter reads the input after path checks, admits the bytes with the accepted exchange, selects the pin from the admitted `n`, and then calls `wrap`.

Malformed input, mixed `n`, unsupported `N`, oversize documents, and nonempty SourceRefs keep the wrapper's failure precedence: decode, TAG/SORT, malformed mathematical input, no-source, unpinned or mixed `n`, operational bounds, derived IDs, then the core.

## 7. Wrapper call and process outcome

**Engineering decision ED-21-7.** After complete command, path, read, and pin-inventory admission, the adapter calls the accepted `wrap` once. Success writes the exact `result_bytes` to the partial path and exits 0, including a positive nondivisor `EqualAbsence`. Input refusal writes the canonical `error_bytes` to the partial path and `csv_bytes` as `problems.csv`, and exits 2 only when both writes succeed. Internal failure writes `error_bytes` to the partial path if possible and exits 1. A failed required write exits 1 and is not claimed as exit 2. No partial successful document is trusted. The child does not publish `output.json`.

The runner verifies the canonical error document. Standard output and standard error are not the result. This pilot introduces no source authentication.

## 8. Exit codes

| Exit | Meaning |
|---|---|
| 0 | A successfully computed result, including `EqualAbsence` |
| 2 | Malformed or unsupported input; error document plus problems CSV |
| 1 | Handled internal failure, path or I/O failure, invalid argv or working directory, or a required write that failed |
| other | Crash; nothing trusted |

## 9. Verification planned for a later implementation

A later command-line implementation, if authorized after this design is approved, tests the five commands, the eight source-free witnesses and their raw request SHA-256 provenance, malformed and extraneous argv, unknown command, pin selection for all four `N`, mixed and unsupported `N`, composition-only describe, SourceRef refusal, the nondivisor, read and write failures, invalid working directory, output and CSV boundaries, and safe path behavior.

Those process tests are distinct from future frozen executable artifact tests and from actual coordinator integration. This assignment runs neither the command-line program nor those later gates.

Cumulative verification retains the protected 303 tests, the 37 wrapper tests, the independent Assignment 20A probe, the witnesses, and the preceding supplementary checks. T01 is unchanged. I-20 remains pending.

## 10. Outside this design

No production command-line Python, packaging, executable, coordinator extension, real `P01.count` binding, PROJECT-02, commit, or push. No backup-designation write. The original Mathematical Machine and both permanent backup designations stay unchanged.
