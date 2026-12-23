# PROJECT-01 executable packaging governing passages

**Status: Assignment 24.** These quotations are copied from the original Mathematical Machine README, the file supplied to ChatGPT. The original Assignment 23 passages file is preserved in [`previous/assignment-23/GOVERNING_PASSAGES.md`](previous/assignment-23/GOVERNING_PASSAGES.md). The quotations themselves are unchanged.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Line numbers are positions in that file. Text inside a quotation block is the source. A note after a block is not part of the quotation.

Where §G and §F differ, §G governs. Historical sentences that say an old CLI or executable was accepted are history of the original machine. They are not a status of Mathematical Machine V2.

The accepted PROJECT-01 integration design remains [`../integration_design/`](../integration_design/). The accepted command-line design remains [`../cli_design/`](../cli_design/). This packaging package does not rewrite those bytes.

## Section A, lines 7–9

```
## A. How to use this README

This single document contains the active specification, the original README and all eleven mathematical study documents. Read the active plan first, then the final mathematical summary, then the original statements and detailed proofs as needed. Historical passages are preserved as reference, **not active instructions**. The old 24 jobs are not reopened. Later original clarifications (especially Statements 23 and 28–30) govern earlier wording; the mathematical correction notes and final summary govern their base documents. New engineering choices must be explicitly identified and cannot change a theorem or the Author's source statements. Resolve documented questions from this README. Where alternatives remain, compare them, label conjectural interpretations “I guess”, and do not demand a new Author explanation merely to choose a candidate. Report genuine blockers rather than silently guessing.
```

## Section B, permanent independent review, line 19

```
- **Permanent independent review rule.** Every new independent review archive, including documentation-only revisions, must receive archive-integrity verification and complete independent regression testing. Record the actual environment, commands, passes, failures, skips and incomplete checks. Independently verify the relevant mathematics, and compare results between reviewers. Required verification that is incomplete blocks final acceptance.
```

## Historical F.0 packaging steps, lines 181–183

```
5. Test both packaging forms (onedir and onefile) on PROJECT-01 (§F.2.6 E-G.3). **Done:** **onedir** accepted. The onefile build was six times slower, ran as two processes, and on a runner timeout its child process survived and left its temporary folder.
6. Freeze, verify and back up the selected accepted artifact (§F.2.6 E-A). **Done:** built from the committed blobs of `62f7292` (PyInstaller 6.22.3, CPython 3.15.2, hash-pinned build environment) and preserved in `dist/project01/v1.1.0/`. Its artifact manifest `e0436267d18a65c08d91924d8b5219e74323520669220dbc4e0eb15023bb5427` and its evidence-records index `e5b42e216c46bb73ed148ea770332d6101663e150a8da03a0546107aba17113a` are the **trusted fingerprints** (ChatGPT's evidence approval). Two independent backups (a local folder outside the repository, and an external USB drive) each verified against both at that acceptance, and a restore test from the external copy passed. That is the historical backup acceptance. After this computer was reformatted the local PROJECT-01 folder was absent; it has since been recovered from the verified external backup, and the recovered local copy verifies against the same two fingerprints. The accepted executable was not rebuilt. **Preservation procedure:** `project01_ordered_units/packaging/backup_artifact.py` (`index`, `backup`, `verify`); details in PROJECT-01's COMPLETION_RECORD §16 and §24–§26.
7. Demonstrate safe process execution and rejection of altered artifacts (§F.2.6 E-E, E-F). **Done** on the final executable, its `dist` copy and its restored copy: INFRA-02 runs, STORE/LOAD of the real results, and refusal of altered, missing and unexpected files and of altered sections. These are Claude's native Windows runs; ChatGPT verified the source on Linux. The executable has not been run on a second Windows computer.
```

Note: those sentences are history of the original machine. They are not V2 executable acceptance.

## F.2.5, lines 316–341, layout and versions

```
#### F.2.5 Package layout, reuse and versions
```

```
build/                            exe staging (git-ignored, disposable)
dist/                             accepted exes, dist/projectNN/vX.Y.Z/ (git-ignored, backed up, §F.2.6)
```

```
- **Reuse by import, never by copy.** For example, 03, 04 and 07 import `Lattice` from 02 and `SegmentedChain` from 01.
- **Versions:** each `INTERFACE.md` header carries an interface version. Acceptance gives 1.0.0. A change that breaks compatibility raises the major number and needs a reviewed change record; downstream interfaces state which versions they require. PROJECT-01 becomes 1.0.0 by a documentation-only header line in its publication commit, with no code change.
```

## F.2.6, lines 343–406

```
#### F.2.6 One separate executable per project (Author's decision; safeguards agreed with ChatGPT)

**Goal:** accepted work is preserved, changes are detectable, and failures are contained as far as possible. Size is not a concern. *Honest limit (ChatGPT):* separate programs do not make breakage impossible. New code could still overwrite files or supply incompatible data, and operating-system or hardware failures can still happen. The safeguards below exist to stop, detect and contain those cases.

**E-A · Frozen artifacts**
1. Each project ships the Python package (development and source tests) **and** a standalone executable built from an accepted source checkpoint. The exe bundles its own Python and frozen copies of the upstream packages it imports. *Source is reused by import, never copied; only the packaging bundles it.*
2. Layout. New builds go to a staging directory and are moved into `dist/` only on acceptance:
   ```
   build/                                   staging, disposable
   dist/project01/v1.1.0/project01_v1.1.0/  accepted exe (folder build, see E-G)
   dist/project01/v1.1.0/manifest.json
   dist/project02/v1.0.0/…
   ```
3. An accepted version directory is **never overwritten**. A reviewed change produces a new version directory beside the old one. Consumers keep using the old version until a deliberate, verified upgrade.
4. `manifest.json` records: component, interface version, artifact version, source commit, build recipe (exact command), Python version, packaging-tool version, bundled upstream components and their versions, the SHA-256 of every file in the build, and the verification results.
5. **Backup (mandatory).** An exe is **fully accepted only after** two copies have been made and each verified against its artifact manifest: one in a local archive outside the repository and outside `build/`/`dist/`, and one off this computer (for example an external drive). The Author chooses both locations; private paths are not written into the repository. A GitHub Release is never assumed to be private, and its visibility is checked before anything is uploaded. *A hash detects a damaged exe but cannot restore it.*
5a. **A rebuilt exe is a new candidate artifact,** even from unchanged source, until its own identity and acceptance are established (E-G.2).
6. Exes and their folders are **not committed to git** (`build/` and `dist/` go in `.gitignore`). Manifests are recorded in the completion records.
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

**E-F · Verification**
1. Source packages and the actual packaged exes are tested **separately**. An exe is accepted only when its exe acceptance tests pass on the master-example and negative fixtures and match the independently calculated expected results.
2. Fault tests: wrong hash, missing exe, incompatible schema version, malformed output, a stale output file present, timeout, and abnormal termination.
3. ChatGPT's Linux runs verify the *source*. They do not verify a Windows exe. Windows exe verification is done here and disclosed as such; independent Windows verification is used when available, and its absence is stated.

**E-G · Additions proposed by Claude and approved** (see §F.9.2)
1. **One shared infrastructure package instead of ten copies.** Every CLI needs the same strict JSON reading (floats, duplicate keys, fractions), the same canonical serialization and the same error objects. PROJECT-10 and every checkpoint test need the same safe exe runner (manifest, fresh directory, stale-output guard, timeouts). Writing these ten times would be copying, and the copies could drift apart. Proposal: a small infrastructure package, `machine_exchange/` (codec, schemas, canonical form, fingerprints) and `machine_runner/` (manifest check and process isolation). It **contains no mathematics** and is **not an eleventh project**; the ten-project roadmap is unchanged. It gets its own tests, interface, version and completion record, and it is accepted **before** PROJECT-01 1.1.0. Each exe bundles a frozen copy of the version it was built with.
2. **Exe builds are not byte-reproducible.** I guess PyInstaller output will differ between two builds of the same source (timestamps, build paths). So an accepted exe cannot be re-verified by rebuilding and comparing hashes: **the accepted binary itself is the artifact.** That makes the backup (E-A.5) essential rather than optional. Verification means the recorded hash plus the exe acceptance tests.
3. **Folder builds rather than single-file builds.** I guess a single-file exe unpacks itself into a temporary folder on every run. That is slower, depends on the temp directory, and is more often flagged by antivirus. A folder build (`--onedir`) runs in place, and every file in it is hashed in the manifest. Both should be tried on PROJECT-01 1.1.0 and the choice recorded.

**Packaging tool (E-14).** PyInstaller, as a **build-time dependency only**, in a separate build environment with a pinned version, **approved by the Author** (2026-11-27). ChatGPT reports that the PyInstaller 6.22.3 documentation lists Python 3.8–3.15. I have not verified this myself; it will be checked when PyInstaller is installed. Documented support is not a guarantee for this exact interpreter, so the first build on PROJECT-01 is the real test. Antivirus or other protections are never disabled to make a build pass.

**PROJECT-01 first.** Publish PROJECT-01 1.0.0 as accepted. Then build the infrastructure package, then add `cli.py` and the exe to PROJECT-01 as reviewed interface 1.1.0, with `core.py` and its accepted tests unchanged. That proves the whole pattern on the smallest component before PROJECT-02: package, freeze, back up, test the exe, invoke it from another program, and refuse a tampered copy.
```

Note: the historical layout and the closing “PROJECT-01 first” paragraph use `1.1.0`. V2 wrapper provenance already encodes `1.0.0`. This design retains the V2 spelling. Historical `1.1.0` is not adopted. E-B, E-C, and E-D remain the accepted process, exit-code, and exchange contracts already used by the source CLI; they are not rewritten here.

## F.11, lines 766–772

```
| E-14 | Packaging tool | PyInstaller, build-time only, pinned, separate build environment | **approved by the Author** (2026-11-27); exact versions verified before installation |
| E-16 | Where exes live | `dist/projectNN/vX.Y.Z/` plus backups (§F.2.6 E-A) | accepted, with backup protection |
| E-17 | PROJECT-01 exe | publish 1.0.0 first; then `cli.py` and exe as reviewed 1.1.0, `core.py` unchanged | accepted |
| E-19 | Exe artifact is irreplaceable | backup mandatory; verification = hash + exe tests, never rebuild-and-compare (E-G.2) | approved (ChatGPT review 3) |
| E-20 | Build form | folder build (`--onedir`) preferred; both tried on PROJECT-01 (E-G.3) | approved (ChatGPT review 3) |
| E-21 | Backup locations | one folder outside the repository, plus an off-machine copy chosen by the Author | the Author's choice; private paths are not recorded in the repository |
```

Note: E-17's historical `1.1.0` is original-machine history.

## G.4.3, lines 1006–1014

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

Note: the accepted runner and CLI pass `output.json.partial` to the child. The child does not publish `output.json`. That accepted V2 contract is retained.

## G.5.1, lines 1614–1624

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

Note: the heading's historical CLI and executable `1.1.0` acceptance is original-machine history. The five commands remain the PROJECT-01 command set.

## README resolution recorded for this assignment

1. Packaging requires an accepted source checkpoint and a recorded source commit. Current HEAD is not that checkpoint.
2. Folder packaging is preferred. Both forms should be tried on PROJECT-01. Historical trial is not V2 acceptance. OD-23-1 is approved: V2 uses onedir only, and a new comparative onefile trial is waived on the historical E-G.3 basis.
3. Manifest fields are those of E-A.4, reconciled with the accepted runner's exact key set and 64-hex `source_commit`. OD-23-2 is approved: the field is the SHA-256 of the uncompressed native SHA-1 Git commit object.
4. Source tests and Windows executable tests stay separate.
5. PyInstaller is build-time only. This assignment verifies official documentation and does not install the tool.
6. V2 versions remain the wrapper spellings `1.0.0`. Historical `1.1.0` is not adopted. OD-23-3 bundled labels `1.0.0` do not revise package `INTERFACE_VERSION` `"1"`.
