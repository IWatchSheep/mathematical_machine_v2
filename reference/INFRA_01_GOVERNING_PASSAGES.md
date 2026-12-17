# Exact-exchange governing passages

These quotations are copied from the original Mathematical Machine README.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Line numbers are positions in that file. Text inside a quotation block is the source. A note after a block is not part of the quotation.

Where §G and §F differ, §G governs. The note in §G that says its corrections were applied to §F.0 is the reason the sequence below is read from the current §F.0 text. Sentences that say a historical component is already done, and the commit identifiers of the original machine, are history. They are not an instruction to import that machine's files.

The PROJECT-01 mathematical passages stay in [`PROJECT_01_GOVERNING_PASSAGES.md`](PROJECT_01_GOVERNING_PASSAGES.md). This file does not change them.

## Sequence, §F.0

The operational sentences are:

```
3. Build and independently verify the shared infrastructure, `machine_exchange/` and `machine_runner/` (§F.2.6 E-G.1).
3a. Agree the complete row-and-column architecture (section G).
3b. Build INFRA-03, the universal sorter and section store, in stages S-1 … S-7 (§G.4.4.11), with independent reviews after S-2, S-5 and S-7.
4. Add PROJECT-01's CLI (using INFRA-03) and executable as version 1.1.0, with `core.py` and its accepted tests unchanged, and the frozen sorter unchanged (its fingerprint recorded before and after).
8. Only then proceed to PROJECT-02
```

```
There are still ten mathematical projects. The infrastructure is supporting engineering, not an additional project.
```

**Note, not part of the quotation.** Each of those numbered lines continues with a historical "Done" record and original-machine commit identifiers. Those clauses are omitted here because they are history. The step numbers and the named packages are the sequence.

## Layout and the package decision

§F.2.5 names the two directories:

```
machine_exchange/                 infrastructure, no mathematics: exact JSON codec, schemas, fingerprints (§F.2.6 E-G)
machine_runner/                   infrastructure, no mathematics: manifest check, process isolation (§F.2.6 E-G)
```

E-18:

```
| E-18 | Shared infrastructure package | `machine_exchange/` and `machine_runner/`, accepted before PROJECT-01 1.1.0 (§F.2.6 E-G.1) | approved (ChatGPT review 3) |
```

## E-C, exit codes, as a boundary

```
| Code | Meaning |
|---|---|
| 0 | a successfully computed result, including defined mathematical "does not exist" results (`Unconstrained`, `NoCommonCycle`, …) and valid counterexamples |
| 2 | malformed or unsupported input that the program could report; an error object is written |
| 1 | a handled internal failure; an error object is written if possible |
| anything else, or killed / timed out | native crash or operating-system termination: a reliability failure. **No output file is required or trusted** |
```

**Note, not part of the quotation.** These are process codes of a program. The exchange component writes the error object. It does not exit a process.

## E-D, exact exchange format, lines 377–383

```
**E-D · Exact exchange format**
1. Versioned JSON schemas, part of each component's `INTERFACE.md`.
2. Integers are JSON integers, and fractions are strings in lowest terms (`"3/2"`, `"-5/4"`, `"0"`).
3. **Rejected:** JSON floats, `NaN`, `Infinity`, malformed fractions, zero denominators, non-canonical fractions (`"6/4"`), duplicate object keys, unknown fields, wrong field types, and `true`/`false` where an integer is expected.
4. Every object is tagged: `{"type": "Lattice", "offset": "0", "width": "1/2"}`.
5. Every output records the producing component, interface and artifact versions, and the SHA-256 of each input file.
6. **Canonical serialization** for fingerprints: UTF-8, sorted keys, no insignificant whitespace, fractions as above. Fingerprints are computed on that form only.
```

## E-G.1, lines 400

```
1. **One shared infrastructure package instead of ten copies.** Every CLI needs the same strict JSON reading (floats, duplicate keys, fractions), the same canonical serialization and the same error objects. PROJECT-10 and every checkpoint test need the same safe exe runner (manifest, fresh directory, stale-output guard, timeouts). Writing these ten times would be copying, and the copies could drift apart. Proposal: a small infrastructure package, `machine_exchange/` (codec, schemas, canonical form, fingerprints) and `machine_runner/` (manifest check and process isolation). It **contains no mathematics** and is **not an eleventh project**; the ten-project roadmap is unchanged. It gets its own tests, interface, version and completion record, and it is accepted **before** PROJECT-01 1.1.0. Each exe bundles a frozen copy of the version it was built with.
```

## Precedence, §G

```
**Precedence:** where this section and §F differ, **this section governs**, because it is the later agreed refinement.
```

## §G.1.1, the wire paragraph, line 820

```
**On the wire,** a table is a JSON list of tagged row objects inside a `machine_exchange` document. A command's request or result is **one bundle object** whose fields are its tables and scalar parameters (§G.4.3). **In CSV** (inspection only), the same columns appear in the same order. JSON is authoritative; CSV explains.
```

## §G.1.2, column types, lines 822–844

```
| Type | Wire | Python | Meaning / constraint |
|---|---|---|---|
| `ID` | string `[A-Za-z0-9][A-Za-z0-9_.-]*`, at most 64 characters | `str` | an identifier |
| `RUN` | string, 32 lowercase hex | `str` | an INFRA-02 `run_id` |
| `SHA` | string, 64 lowercase hex | `str` | a SHA-256 digest |
| `VER` | string `X.Y.Z` | `str` | a semantic version |
| `NAT` | JSON integer ≥ 0 | `int` | |
| `POS` | JSON integer ≥ 1 | `int` | |
| `INT` | JSON integer | `int` | |
| `RAT` | canonical fraction string | `Fraction` | |
| `TIME` | `RAT` | `Fraction` | an absolute time coordinate (§G.1.3) |
| `WIDTH` | `RAT` > 0 | `Fraction` | |
| `OFFSET` | `RAT`, 0 ≤ φ < its width | `Fraction` | |
| `HEIGHT` | `RAT` in [0, 1] | `Fraction` | |
| `BOOL` | `true`/`false` | `bool` | never an integer |
| `ENUM(…)` | listed strings | `str` | closed set |
| `TEXT` | string | `str` | safe-escaped free text |
| `LIST⟨T⟩` | ordered JSON array | `list` | only where order is part of the value |
| `KEY` | `LIST⟨KeyPart⟩` | `list` | a typed primary-key value (§G.1.4) |
```

```
Rationals are always strings; no floats anywhere.
```

**Note, not part of the quotation.** The OFFSET comparison with a width is relational. S-AR-8 places that relation on the sorter. TIME's unit conversion is `P02.OP.INDEX`, not this component. `KEY` and `KeyPart` are defined for project registries in §G.1.4. §G.4.1 says those shared schemas do not change the exchange component.

## §G.1.5, line 914

```
Order is explicit: either a `LIST⟨T⟩` column, when order is part of the value, or an `*_index` NAT column from 0 plus a uniqueness condition. Rows appear on the wire sorted by primary key unless stated otherwise.
```

**Note, not part of the quotation.** The sorter's S.V3 states the canonical table order and says executables emit rows through the generator's encoder. Sorting rows by primary key is not a step of the exchange codec. The codec sorts object keys only (E-D.6).

## §G.1.6, lines 916–921

```
- **JSON `null` is never used;** an optional column is absent.
- **Mathematical non-existence** is a row with a `status` ENUM and a `reason`, never a missing row or an exception, and never replaced by a number.
- **Malformed input** is an error document (exit 2) plus a problems CSV.
- **Conditional columns** state exactly which status values they appear with (for example `P04.T.TerminalSpan`).
```

## §G.4.1, lines 983–991

```
| Table | One row = | Columns |
|---|---|---|
| `X.T.Document` | one exchange document | `format` · `format_version` · `schema` · `schema_version` · `payload` · `provenance` (O) |
| `X.T.Provenance` | a producer statement | `producer` (component, interface_version, artifact_version) · `inputs` LIST⟨(name, sha256)⟩ |
| `X.T.Error` | one rejection | `category` · `kind` (14 kinds) · `message` · `location` · `line`, `column` (O) |
| `X.T.Problem` (CSV) | one located problem | `role`, `kind`, `line`, `column`, `path`, `text`, `message` |
| `X.T.KeyPart`, `X.T.SourceRef` | §G.1.4 | **new in this architecture:** a shared schema to be defined in each project's registry (a reserved table name); no change to INFRA-01 |
```

**Note, not part of the quotation.** The parenthetical "14 kinds" is the whole of the catalogue in this README. The kind strings, the category strings, and the problem `role` strings are not listed. The design leaves them unresolved.

## §G.4.3, command contract, as a boundary

```
| invocation | `projectNN.exe <command> --input <dir>/input.json --output <dir>/output.json` |
| request document | schema `projectNN.io` 1.0.0; payload = the command's request bundle (§G.5); fixture or coordinator-built, with a `SourceRef` table for every non-local row |
| result document, exit 0 | the same schema with provenance; payload = the command's result bundle, which includes `SourceRef` |
| exit 2 / 1 / other | error document plus problems CSV / error document if possible / crash, nothing trusted |
| bundle naming | `<Command>Request`, `<Command>Result` (for example `FitRowsRequest`) |
```

**Note, not part of the quotation.** The invocation line is a later executable. The document and error-object sentences are the exchange contract that executable will call.

## Built on, not duplicating, §G.4.4

```
**Built on, not duplicating:** INFRA-01 provides every document, exact number, canonical form and error; INFRA-02 provides every run and publication.
```

## F-3, reserved field name

```
| F-3 | ColumnRule's `type` is written **`column_type`** (INFRA-01 reserves `type`) |
```

## AR-5 and AR-11

```
| AR-5 | domain validation uses InputError/`schema`; INFRA-01 is unchanged | **accepted** |
| AR-11 | registry schemas represent the wire tables; operations enforce domain invariants | **accepted** |
```
