# Process-runner governing passages

These quotations are copied from the original Mathematical Machine README.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Line numbers are positions in that file. Text inside a quotation block is the source. A note after a block is not part of the quotation.

Where §G and §F differ, §G governs. Sentences that say a historical component is already done, and the commit identifiers of the original machine, are history. They are not an instruction to import that machine's files.

The exchange passages stay in [`INFRA_01_GOVERNING_PASSAGES.md`](INFRA_01_GOVERNING_PASSAGES.md). This file does not change them.

## Sequence and directory

§F.0 step 3 names both infrastructure directories. The historical "Done" clause on that line is omitted.

```
3. Build and independently verify the shared infrastructure, `machine_exchange/` and `machine_runner/` (§F.2.6 E-G.1).
```

§F.2.5:

```
machine_runner/                   infrastructure, no mathematics: manifest check, process isolation (§F.2.6 E-G)
```

E-18:

```
| E-18 | Shared infrastructure package | `machine_exchange/` and `machine_runner/`, accepted before PROJECT-01 1.1.0 (§F.2.6 E-G.1) | approved (ChatGPT review 3) |
```

§F.0, after the numbered steps:

```
There are still ten mathematical projects. The infrastructure is supporting engineering, not an additional project.
```

## E-A through E-G, lines 347–402

```
**E-A · Frozen artifacts**
1. Each project ships the Python package (development and source tests) **and** a standalone executable built from an accepted source checkpoint. The exe bundles its own Python and frozen copies of the upstream packages it imports. *Source is reused by import, never copied; only the packaging bundles it.*
2. Layout. New builds go to a staging directory and are moved into `dist/` only on acceptance:
   build/                                   staging, disposable
   dist/project01/v1.1.0/project01_v1.1.0/  accepted exe (folder build, see E-G)
   dist/project01/v1.1.0/manifest.json
   dist/project02/v1.0.0/…
3. An accepted version directory is **never overwritten**. A reviewed change produces a new version directory beside the old one. Consumers keep using the old version until a deliberate, verified upgrade.
4. `manifest.json` records: component, interface version, artifact version, source commit, build recipe (exact command), Python version, packaging-tool version, bundled upstream components and their versions, the SHA-256 of every file in the build, and the verification results.
5. **Backup (mandatory).** An exe is **fully accepted only after** two copies have been made and each verified against its artifact manifest: one in a local archive outside the repository and outside `build/`/`dist/`, and one off this computer (for example an external drive). The Author chooses both locations; private paths are not written into the repository. A GitHub Release is never assumed to be private, and its visibility is checked before anything is uploaded. *A hash detects a damaged exe but cannot restore it.*
5a. **A rebuilt exe is a new candidate artifact,** even from unchanged source, until its own identity and acceptance are established (E-G.2).
6. Exes and their folders are **not committed to git** (`build/` and `dist/` go in `.gitignore`). Manifests are recorded in the completion records.
```

```
**E-B · Process isolation**
1. PROJECT-10 runs every component as a separate process, each invocation in a **fresh working directory** with its own input and output files.
2. Output is written to a temporary name and renamed when complete (atomic where the filesystem allows). The coordinator **never reads an output file that existed before the run started**, so stale results cannot be accepted.
3. Each output is validated (schema, exactness, provenance) **before** it is passed to another component.
4. Timeouts, abnormal exit codes, and missing or malformed outputs are recorded in the `MachineReport` as reliability failures.
```

```
**E-C · Exit codes**

| Code | Meaning |
|---|---|
| 0 | a successfully computed result, including defined mathematical "does not exist" results (`Unconstrained`, `NoCommonCycle`, …) and valid counterexamples |
| 2 | malformed or unsupported input that the program could report; an error object is written |
| 1 | a handled internal failure; an error object is written if possible |
| anything else, or killed / timed out | native crash or operating-system termination: a reliability failure. **No output file is required or trusted** |
```

```
**E-E · Manifest protection**
1. PROJECT-10 holds a **call manifest** listing, for each approved artifact, its exact path and artifact version and the SHA-256 digest of its artifact manifest. It never searches for an exe by name.
2. **The complete artifact is verified, not just the `.exe`.** In a folder build, a bundled library or DLL could change while the `.exe` stays the same. Before every execution, the runner checks the whole artifact folder against its artifact manifest (E-A.4) and refuses to run on any **missing, modified or unexpected file**, a **wrong artifact version**, or a **manifest whose digest does not match** the one in the call manifest.
3. The call manifest is itself part of PROJECT-10's trusted, versioned configuration. Changing it is a reviewed change.
4. Backup copies are verified against the same artifact manifest.
5. Both the mathematical interface version and the artifact version are recorded.
6. *Limit:* a separate process is **not a security sandbox**, and it does not remove hardware or filesystem failures.
7. The manifests distinguish components that PROJECT-10 **calls as processes** from upstream packages **bundled inside** an exe. There are no unrecorded substitutions.
```

```
**E-F · Verification**
1. Source packages and the actual packaged exes are tested **separately**. An exe is accepted only when its exe acceptance tests pass on the master-example and negative fixtures and match the independently calculated expected results.
2. Fault tests: wrong hash, missing exe, incompatible schema version, malformed output, a stale output file present, timeout, and abnormal termination.
3. ChatGPT's Linux runs verify the *source*. They do not verify a Windows exe. Windows exe verification is done here and disclosed as such; independent Windows verification is used when available, and its absence is stated.
```

```
1. **One shared infrastructure package instead of ten copies.** Every CLI needs the same strict JSON reading (floats, duplicate keys, fractions), the same canonical serialization and the same error objects. PROJECT-10 and every checkpoint test need the same safe exe runner (manifest, fresh directory, stale-output guard, timeouts). Writing these ten times would be copying, and the copies could drift apart. Proposal: a small infrastructure package, `machine_exchange/` (codec, schemas, canonical form, fingerprints) and `machine_runner/` (manifest check and process isolation). It **contains no mathematics** and is **not an eleventh project**; the ten-project roadmap is unchanged. It gets its own tests, interface, version and completion record, and it is accepted **before** PROJECT-01 1.1.0. Each exe bundles a frozen copy of the version it was built with.
2. **Exe builds are not byte-reproducible.** I guess PyInstaller output will differ between two builds of the same source (timestamps, build paths). So an accepted exe cannot be re-verified by rebuilding and comparing hashes: **the accepted binary itself is the artifact.** That makes the backup (E-A.5) essential rather than optional. Verification means the recorded hash plus the exe acceptance tests.
3. **Folder builds rather than single-file builds.** I guess a single-file exe unpacks itself into a temporary folder on every run. That is slower, depends on the temp directory, and is more often flagged by antivirus. A folder build (`--onedir`) runs in place, and every file in it is hashed in the manifest. Both should be tried on PROJECT-01 1.1.0 and the choice recorded.
```

**Note, not part of the quotation.** The "I guess" sentences are the README's own labels. This design does not promote them to theorems. §F.0 step 5 later records the trial:

```
5. Test both packaging forms (onedir and onefile) on PROJECT-01 (§F.2.6 E-G.3). **Done:** **onedir** accepted. The onefile build was six times slower, ran as two processes, and on a runner timeout its child process survived and left its temporary folder.
```

**Note, not part of the quotation.** The "Done" clause is history. The recorded choice is folder build. A surviving child and a leftover temporary folder are the stated onefile failure. They are not a second kill procedure.

## §G.1.2, the run identifier

```
| `RUN` | string, 32 lowercase hex | `str` | an INFRA-02 `run_id` |
```

§G.4.4.13 also says:

```
- **Outputs:** `instance_id` is the invocation's `run_id` (128 random bits, unique).
```

**Note, not part of the quotation.** Thirty-two hexadecimal characters are 128 bits. The section-store layout that uses this identifier is INFRA-03. The identifier itself is the runner's.

## §G.2, one row

```
| INFRA-02 | verified isolated runs; rows; publication | library | — | INFRA-01 | P10, tests | INFRA-01 | 1.0.0 / bundled | verified (independent Linux regression: 162 tests, 159 passed, 3 skipped) | **[A]** `a46656a` |
```

**Note, not part of the quotation.** The version, the test count, and the commit are the original machine's record. They do not accept a package in this repository.

## §G.4.2, lines 993–1004

```
#### G.4.2 INFRA-02 **[A]** (`a46656a`)

| Table | One row = | Primary key | Other columns |
|---|---|---|---|
| `R.T.ApprovedArtifact` | one approved executable | `component` | versions, paths, `manifest_sha256` |
| `R.T.ArtifactFile` | one artifact file | (`component`, `artifact_version`, `path`) | `size`, `sha256` |
| `R.T.Invocation` | one question (sealed before running) | `run_id` | component, versions, command, both manifest digests, input digest |
| `R.T.Result` | one answer (sealed after verification and recording) | `run_id` (FK→Invocation) | the invocation columns, output digest, exit code, status, completion flags, record digest |
| `R.T.Finding` (CSV) | one artifact or run problem | (`run_id`, row number) | `source`, `kind`, `path`, `detail` |
| `R.T.PublicationCheck` (CSV) | one of the 23 comparisons | (`run_id`, `field`) | `expected`, `actual`, `match`, `reason` |

Status ENUM (10 values) as in INFRA-02; only `ok` with an intact sealed row is publishable.
```

**Note, not part of the quotation.** The README names the count 10 and the value `ok`. It does not list the other nine values. It names the count 23 and does not list those field names. The historical marker `[A]` and the commit are history.

## §G.4.3, the command line

```
| invocation | `projectNN.exe <command> --input <dir>/input.json --output <dir>/output.json` |
| request document | schema `projectNN.io` 1.0.0; payload = the command's request bundle (§G.5); fixture or coordinator-built, with a `SourceRef` table for every non-local row |
| result document, exit 0 | the same schema with provenance; payload = the command's result bundle, which includes `SourceRef` |
| exit 2 / 1 / other | error document plus problems CSV / error document if possible / crash, nothing trusted |
```

## §G.4.4, the runner's job

```
| **Runner** (INFRA-02) | runs and publishes the programs | — |
```

```
**Built on, not duplicating:** INFRA-01 provides every document, exact number, canonical form and error; INFRA-02 provides every run and publication.
```

## Publication, §G.4.4.13

```
*Revision 7 said that replacing a sealed output was "impossible". That was wrong:* INFRA-02's `publish` writes with `os.replace`, which **can** replace an existing file (its accepted contract, unchanged), and its HMAC seal only proves which verified bytes belonged to which run **within one process**. Sections therefore use the section store of §G.4.4.13.
```

```
**INFRA-02's `publish` contract is not changed;** it stays available for person-named destinations, where replacement is intended.
```

```
- The path is checked by the INFRA-02 safe-path and no-links rules.
```

```
3. **`runner.publish(result, <unique new temp name in the section folder>, expected=invocation)`**, so the accepted INFRA-02 publication check runs in full: result seal, runner ledger, invocation identity, verification and recording completed, output SHA-256, and its 23 compared columns, with its CSV evidence;
```

```
**After a restart:** INFRA-02's HMAC keys are per process and are **not** used for saved sections. A section is verified by its SHA-256 against the ledger, and the ledger by its hash chain.
```

**Note, not part of the quotation.** The section store's `os.link` no-overwrite rule, its ledger, and its rejection names belong to INFRA-03. The sentences quoted here are the constraints they place on the runner: `publish` may replace, the seal is per process, and the publication check has the parts named in step 3. The safe-path and no-links sentences name rules this README does not state.

## Operations named by PROJECT-10

```
**D. Operations:** OP.SCHEDULE (topological order of StagePlan) · OP.RUN (INFRA-02 `prepare` → `execute` → `publish`) · OP.BUILD-INPUT (copy published rows, add SourceRef) · OP.CHECK-EDGE (§G.6 checks).
```

```
| `execution` | INFRA-02 status ENUM | C | completed or failed only |
| `publication` | ENUM(accepted, refused) | C | completed or failed only |
```

```
**failed:** prepared and executed, with a non-ok execution status or a refused publication (has a run_id)
```

**Note, not part of the quotation.** Scheduling statuses `completed`, `blocked`, `not-run`, `routing-error`, and `failed` are PROJECT-10. They are not the runner's ten statuses. A defined mathematical non-existence is exit 0 (E-C). PROJECT-10 may later classify that result as `blocked`. The runner does not make that classification.

**Note, not part of any quotation.** Assignment 10A gives engineering names to the ten statuses, the twenty-three comparisons, the HMAC construction, and the safe-path rules. Assignment 10B states the operational checks for the post-execution input, the process lifecycle, ledger membership, segment containment, and ordinary-file opens. Those names and checks are in `machine_runner/design/`. They are not sentences of this README. Assignment 11 records one path-policy amendment in those same design documents. The amendment is an engineering decision. It is not a sentence of this README.

## Failure handling, §F.7

```
- **An unexplained crash or inconsistent result:** treat it as a reliability failure (README §B). Rerun in a fresh process and in a second interpreter, and do not infer a hardware cause from one failure.
```
