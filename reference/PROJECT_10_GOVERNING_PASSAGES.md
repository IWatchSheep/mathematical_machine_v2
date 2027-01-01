# PROJECT-10 governing passages

**Status: citation record for the accepted PROJECT-10 design and the accepted fixture-verified coordinator.** The Author authorized the PROJECT-10 Integrated Coordinator design on 2026-12-22 and later accepted that design, including ChatGPT's two binding implementation clarifications. On 2026-12-22 the Author accepted the fixture-verified coordinator and authorized Assignment 18. That coordinator is published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`. On 2026-12-28, in real mode only `P01.count` was integrated, for `n = 6`, accepted on 2026-12-27 and published as commit `0b58b3299a796190ae7e795804c3b7eeecc9597d`, and for `n` = 1, 4, and 12, accepted on 2026-12-28 and published the same day as commit `eb4ecde1e820e8c9dfe264dd77f6dcc47b089827`. On 2026-12-31 the Author accepted native results for ten named inputs of all five PROJECT-01 commands, one of them through the command `machine`: [`../docs/PROJECT_10_WITH_PROJECT_01.md`](../docs/PROJECT_10_WITH_PROJECT_01.md). This file does not authorize a command-line program, an executable, a commit, or a push. PROJECT-02 through PROJECT-09 are not started. Fixture verification is not real integration.

The original README is the governing text. Size 541,060 bytes. SHA-256 7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78. Where §G and §F differ, §G governs. Later original clarifications govern earlier wording. The correction notes and the final mathematical summary govern their base documents. Historical acceptance, original-machine commit ids, frozen fingerprints, and Stage 1 / Stage 2 notes are history. They are not an instruction to copy code into this repository.

Quotations are verbatim. A note under a quotation is not part of it.

The V2 development order adopted on 2026-12-17 is an engineering amendment of this repository. It does not change the original README. Coordinator-first construction does not waive the mathematical dependency order for real execution.


## Section A and Section B

`
## A. How to use this README

This single document contains the active specification, the original README and all eleven mathematical study documents. Read the active plan first, then the final mathematical summary, then the original statements and detailed proofs as needed. Historical passages are preserved as reference, **not active instructions**. The old 24 jobs are not reopened. Later original clarifications (especially Statements 23 and 28–30) govern earlier wording; the mathematical correction notes and final summary govern their base documents. New engineering choices must be explicitly identified and cannot change a theorem or the Author's source statements. Resolve documented questions from this README. Where alternatives remain, compare them, label conjectural interpretations “I guess”, and do not demand a new Author explanation merely to choose a candidate. Report genuine blockers rather than silently guessing.

## B. Active scope and working rules

- Initial inputs are abstract finite mathematical objects, not recordings or generated stories. No AI training, audio ingestion, automated storytelling or full GUI is in the initial scope. No claim of a new result on the Riemann hypothesis.
- Build one small project at a time. Each must be independently usable, have a documented interface and exact acceptance conditions, and finish before a dependent project begins. Reuse completed components rather than copying their implementations.
- Proposed implementation language: Python, with integers and exact rational arithmetic for finite commensurable coordinates. Unsupported real-valued or approximate input must be explicitly distinguished from mathematically impossible fits. A floating-point approximation is not proof of exact equality. No external dependency is assumed initially.
- Separate definitions, conditional theorems, engineering decisions, analogies and untested empirical hypotheses. A passing test is not validation of music or narrative meaning. Preserve source data and report limitations.
- Each component gets its own directory, small independent demonstration, tests, interface description and completion record. No large interface is required to finish a component. Integration consumes documented interfaces and does not rewrite completed components without an explicit reviewed change.
- Verify with independent expected results, counterexamples, small exhaustive cases where feasible, and regression tests. Record interpreter/environment, commands, results and failures. A previously reported runtime reliability issue means unexplained crashes or inconsistent numerical results block acceptance; use independent checks and a known-reliable environment when necessary. Do not infer hardware root cause from a single failure.
- **Permanent independent review rule.** Every new independent review archive, including documentation-only revisions, must receive archive-integrity verification and complete independent regression testing. Record the actual environment, commands, passes, failures, skips and incomplete checks. Independently verify the relevant mathematics, and compare results between reviewers. Required verification that is incomplete blocks final acceptance.
- Before accepting a component, review the actual source and evidence, not merely its author's report. Preserve accepted checkpoints, keep failed evidence, and never stage unrelated changes. The Author explicitly authorizes every commit and push. Keep local identity configured with the GitHub noreply address, and exclude private paths, virtual environments, ZIPs and credentials from publication.
- **Mathematical Fallback and Return Method** (proposed by the Author, permanent). When an engineering problem cannot be resolved confidently, do not keep changing code in the hope of stumbling on the right mathematics. Instead:
  1. Stop modifying the affected implementation.
  2. Preserve the last verified working version.
  3. Record the precise problem and any reproducible failures.
  4. Remove unnecessary implementation details.
  5. Express the problem using mathematical definitions, equations, relations or other appropriate abstract objects.
  6. Investigate it through examples, proofs and counterexamples.
  7. Distinguish established mathematical results from conjectures.
  8. Obtain independent mathematical review.
  9. Translate the mathematical answer into a precise engineering specification.
  10. Return to the literal implementation.
  11. Independently verify that the implementation satisfies the mathematical specification.
  12. Preserve the mathematical investigation as part of the component's documentation.

  If the mathematical investigation does not resolve the problem, preserve it as unresolved rather than forcing a solution. This method supplements, rather than replaces, ordinary debugging and hardware reliability investigation.
`

**Note, not part of the quotation.** Section A is the reading rule. Section B is the permanent independent-review and fallback rule.

## Section C PROJECT-10 and Section D

`
### PROJECT-10 — Integration of verified components

- **Source:** 06 §§3–10,13–16; all corrected study documents.
- **Dependencies:** 01–09 accepted.
- **Inputs:** Small explicit abstract fixtures with known row boundaries, terminal distributions, arithmetic and journey metadata.
- **Outputs:** End-to-end inspectable mathematical result using component interfaces, including assumptions and limitations.
- **Invariants:** All component contracts still hold; input provenance retained; no unsupported inference of empirical hypotheses.
- **Counterexamples / edge cases:** Include the 4/3 merger, offset failure, prime total with non-affine ending, staircase refinement and outcome/shape independence.
- **Verification:** Independent expected results derived by hand, integration assertions, complete component regression suite and reproducible acceptance record.
- **Scope / limitations:** Integration finishes the abstract mathematical model only. Real-world audio, narrative meaning and any further engineering require a separate approved scope.
- **Completion gate:** documented interface, standalone demonstration, all specified independent checks and regressions pass, limitations recorded, source and evidence reviewed, Author accepts the component.

## D. Completion record (one per small project)

Record project ID; source theorem and assumptions; approved interface; implemented files; test cases and independent oracle; environment and exact commands; expected and actual results; failures and corrections; unresolved limitations; dependency versions; review decision; and authorized commit ID. A test pass is not a proof of an untested original hypothesis. No project is complete just because its code exists.
`

**Note, not part of the quotation.** The PROJECT-10 row is the active contract. Historical "accepted and published" sentences in §C belong to the original machine.

## F.0 Agreed implementation sequence

`
### F.0 Agreed implementation sequence

1. Publish PROJECT-01 1.0.0. **Done** (commit `5a4fe40`).
2. Consolidate this plan into the README. **Done** (commit `015185d`).
3. Build and independently verify the shared infrastructure, `machine_exchange/` and `machine_runner/` (§F.2.6 E-G.1). **Done:** INFRA-01 (commit `adada2c`) and INFRA-02 (commit `a46656a`).
3a. Agree the complete row-and-column architecture (section G). **Done:** revision 9 approved.
3b. Build INFRA-03, the universal sorter and section store, in stages S-1 … S-7 (§G.4.4.11), with independent reviews after S-2, S-5 and S-7. **Done:** all seven stages accepted and the sorter frozen (2026-11-28, §G.4.4.14), published in commit `c35056c`.
4. Add PROJECT-01's CLI (using INFRA-03) and executable as version 1.1.0, with `core.py` and its accepted tests unchanged, and the frozen sorter unchanged (its fingerprint recorded before and after). **Done:** source fully approved by ChatGPT after four review rounds and published in commit `62f7292`; `core.py`, its 29 tests, INFRA-01, INFRA-02 and the sorter (`e24a99c1…5dd7`) unchanged, before and after.
5. Test both packaging forms (onedir and onefile) on PROJECT-01 (§F.2.6 E-G.3). **Done:** **onedir** accepted. The onefile build was six times slower, ran as two processes, and on a runner timeout its child process survived and left its temporary folder.
6. Freeze, verify and back up the selected accepted artifact (§F.2.6 E-A). **Done:** built from the committed blobs of `62f7292` (PyInstaller 6.22.3, CPython 3.15.2, hash-pinned build environment) and preserved in `dist/project01/v1.1.0/`. Its artifact manifest `e0436267d18a65c08d91924d8b5219e74323520669220dbc4e0eb15023bb5427` and its evidence-records index `e5b42e216c46bb73ed148ea770332d6101663e150a8da03a0546107aba17113a` are the **trusted fingerprints** (ChatGPT's evidence approval). Two independent backups (a local folder outside the repository, and an external USB drive) each verified against both at that acceptance, and a restore test from the external copy passed. That is the historical backup acceptance. After this computer was reformatted the local PROJECT-01 folder was absent; it has since been recovered from the verified external backup, and the recovered local copy verifies against the same two fingerprints. The accepted executable was not rebuilt. **Preservation procedure:** `project01_ordered_units/packaging/backup_artifact.py` (`index`, `backup`, `verify`); details in PROJECT-01's COMPLETION_RECORD §16 and §24–§26.
7. Demonstrate safe process execution and rejection of altered artifacts (§F.2.6 E-E, E-F). **Done** on the final executable, its `dist` copy and its restored copy: INFRA-02 runs, STORE/LOAD of the real results, and refusal of altered, missing and unexpected files and of altered sections. These are Claude's native Windows runs; ChatGPT verified the source on Linux. The executable has not been run on a second Windows computer.
**PROJECT-01 1.1.0: FULL ACCEPTANCE** (ChatGPT, 2026-11-28). The accepted executable must not be rebuilt or overwritten. Known limits: native Windows execution was performed by Claude, not independently; portability to a second Windows computer is unverified; on Windows a clone must lie in a folder whose path is shorter than about 107 characters (the longest repository path is 152); the executable and the backup mechanisms are not security sandboxes.
8. Only then proceed to PROJECT-02, and so on through PROJECT-10 and final acceptance (§F.8). **PROJECT-02 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-02, completion record §14; publication commit `6ce4845ca44002ee6d00d231d13ab3ce54bca9a6`, completion record §15). Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. **PROJECT-03 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-02, completion record §11; publication commit `7c20667b8b69d644f817a9ac45f4b2ea555969ed`, completion record §12). The executable was not rebuilt. Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. **PROJECT-04 version 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-02, completion record §9; publication commit `47bdb9fd2160455141330e720f58debefccdc775`, completion record §10). The executable was not rebuilt. Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. **PROJECT-05 version 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-02, completion record §9; publication commit `9ff243f9614d5affa33a11f7cde505b9ed144f02`, completion record §10). The executable was not rebuilt. Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. **PROJECT-06 version 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-02, completion record §10; publication commit `1e9965d58d377218d33ccd6e437506be2f38d09d`, completion record §11). The executable was not rebuilt. Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. **PROJECT-07 version 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-03, completion record §8; publication commit `5fc4ce7e67d99dd4fa45fe330d5939ef1a9cd02a`, completion record §9). The executable was not rebuilt. Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. **PROJECT-08 version 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-03, completion record §8; publication commit `d48ddb3e790cca64badd071fc7af748dc8aae522`, completion record §9). The executable was not rebuilt. Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. **PROJECT-09 version 1.0.0 is accepted and published** (technical acceptance, ChatGPT, 2026-12-03, completion record §8; publication commit `8971a7d33c1a05a1b6215637c89717300e45e4e7`, completion record §9). The executable was not rebuilt. Native Windows execution and the physical backups were checked on this computer; portability to a second Windows computer has not been established. PROJECT-10 Stage 1, the scheduling core, is accepted and committed as `d6c342b2a9528860dc15f06a482fbf8c1c3ad9a6`. Stage 2, the production machine, is prepared for review. It is not committed, not packaged as an executable, and not §F.8 acceptance.

There are still ten mathematical projects. The infrastructure is supporting engineering, not an additional project. Phase 2 (§F.10) is outside the authorized scope.
`

**Note, not part of the quotation.** The Done records and commit ids are the original machine. V2 has published INFRA-01, INFRA-02, and INFRA-03. The Author accepted the fixture-verified PROJECT-10 coordinator on 2026-12-22. That coordinator is published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`. Fixture verification is not real integration. The V2 order places coordinator design before PROJECT-01 CLI integration.

## F.1.1 Dependency graph

`
### F.1 Architecture and dependency graph

#### F.1.1 Dependency graph (from README §C, verified)

| Project | Depends on (README) | Dependency depth |
|---|---|---|
| 01 Ordered units and partitions | — | 0 |
| 02 Independent uniform column fitting | 01 | 1 |
| 03 Common subdivisions and cycles | 01, 02 | 2 |
| 04 Row 1 and boundary preservation | 02, 03 | 3 |
| 05 Polygon and staircase trajectories | 01, 04 | 4 |
| 06 Divisibility and counting identities | 01; **03, 04 (data, AR-9)**; 05 (verification only, AR-9) | 5 |
| 07 Main and terminal journeys | 01, 04, 05 | 5 |
| 08 Goals, outcomes and catalogue logic | 05, 07 | 6 |
| 09 Common mathematical representations | 01–08 | 7 |
| 10 Integration | 01–09 accepted | 8 |

```mermaid
graph LR
  P01[01 Units & partitions] --> P02[02 Fitting]
  P01 --> P03[03 Subdivisions & cycles]
  P02 --> P03
  P02 --> P04[04 Row 1]
  P03 --> P04
  P01 --> P05[05 Trajectories]
  P04 --> P05
  P01 --> P06[06 Divisibility]
  P05 -.->|verify only| P06
  P03 --> P06
  P04 --> P06
  P01 --> P07[07 Journeys]
  P04 --> P07
  P05 --> P07
  P05 --> P08[08 Outcomes & logic]
  P07 --> P08
  P01 & P02 & P03 & P04 & P05 & P06 & P07 & P08 --> P09[09 Common language]
  P09 --> P10[10 Integration]
```

The graph has no cycles, and the numbering is a valid build order. 06 and 07 do not depend on each other and could be built in either order.
`

**Note, not part of the quotation.** The graph is the authority for real execution. 06 and 07 do not depend on each other.

## F.1.3 Data flow

`
#### F.1.3 Data flow through the machine

```mermaid
graph TD
  R2["Row 2 data (Group A)<br/>groups, sounds: rational times"] --> F2["02 fit (G-fit primary)<br/>g₂, φ₂"]
  R3["Row 3 data (Group B)"] --> F3["02 fit<br/>g₃, φ₃"]
  F2 --> M["03 merge<br/>M1: w₁ · M2: cycle · union on one cycle"]
  F3 --> M
  M --> R1["04 Row 1<br/>Λ₁, column indices of every source boundary,<br/>finish index, terminal span N₁"]
  R2 --> R1
  R3 --> R1
  R1 --> T["05 terminal shape<br/>composition c of N₁ → polygon / staircase samples, classes"]
  T --> NT["06 arithmetic<br/>τ, ω, B, primes, coprime pairs, square factors<br/>of N₁ and ℓ (kept separate)"]
  M -->|"m′, n′, ℓ (integers in Row 1 units)"| NT
  G["Supplied story graph, path, goal set"] --> J["07 journeys<br/>γ first arrival, η terminal, episode skeleton"]
  R1 --> J
  T --> J
  J --> O["08 outcomes & logic<br/>arrival, supplied β, shape, training match, catalogue"]
  T --> O
  V["Supplied valence β, reference c*, catalogue"] --> O
  F2 & M & R1 & T & NT & J & O --> P["09 projections onto the unit chain<br/>+ information-loss report"]
  P --> X["10 integrated report with provenance"]
```
`

**Note, not part of the quotation.** The coordinator reports component results. It does not compute them.

## F.2.6 Process isolation, manifests, and exchange

`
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

**E-D · Exact exchange format**
1. Versioned JSON schemas, part of each component's `INTERFACE.md`.
2. Integers are JSON integers, and fractions are strings in lowest terms (`"3/2"`, `"-5/4"`, `"0"`).
3. **Rejected:** JSON floats, `NaN`, `Infinity`, malformed fractions, zero denominators, non-canonical fractions (`"6/4"`), duplicate object keys, unknown fields, wrong field types, and `true`/`false` where an integer is expected.
4. Every object is tagged: `{"type": "Lattice", "offset": "0", "width": "1/2"}`.
5. Every output records the producing component, interface and artifact versions, and the SHA-256 of each input file.
6. **Canonical serialization** for fingerprints: UTF-8, sorted keys, no insignificant whitespace, fractions as above. Fingerprints are computed on that form only.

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

---
`

**Note, not part of the quotation.** PROJECT-10 runs every component as a separate process. When the PROJECT-10 design was written, V2 had not authorized an executable. The PROJECT-01 v1.0.0 executable has since been accepted for its approved pilot scope. For any component without an accepted artifact and an approved binding, a real invocation is unavailable.

## F.3 PROJECT-10 contract and F.4 assumptions

`
#### PROJECT-10 — Integration
- **Role:** coordinates the verified components by running their frozen exes (§F.2.6) and passing files between them. **It contains no mathematics of its own** and does not wrap or reimplement the components' logic.
- **Inputs:** a fixture: rows, span, finish, terminal end, composition, story data, β, c*, catalogue.
- **Outputs:** `MachineReport` with the result of every stage, every "does not exist" result, the assumptions in force (G-fit, M1 as Row 1, t* = b₃, H₂ model), the limitations, and the provenance log.
- **Acceptance:** the complete master example, all negative examples, and every earlier checkpoint test.

---

### F.4 Modelling assumptions the machine makes explicit

These are the study's *chosen definitions* (06 §10; 05 §17), named in every `MachineReport`:

| # | Assumption | Source | Alternative kept |
|---|---|---|---|
| A1 | G-fit is primary | 02 F4.4; 02a K1 | S-fit available, never mixed |
| A2 | Row 1 = M1 (or an M4 refinement) | 02 Prop. 10.1, Remark 10.2 | M2 reported alongside, not as Row 1 (Finding 10.3) |
| A3 | Rows meet: Row 2 then Row 3 | Statement 23; 04 Remark 3.2; 05a P7 | overlapping rows: merger only, no episode skeleton |
| A4 | Finish line t* = b₃, terminal starts there | 02 Prop. 11; 02a K5 (conditional) | — |
| A5 | Height model H₂: polygon and staircase both computed | 02a K6/K6a; open problem 3 | H₁ explicit samples optional |
| A6 | Outcome and valence are supplied, never inferred | 04a M4 | — |

---
`

**Note, not part of the quotation.** The coordinator contains no mathematics of its own. Every MachineReport names A1 through A6.

## F.6 checkpoints, F.7 failure handling, F.8 final acceptance

`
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

---

### F.7 Failure handling

- **A component test fails:** keep the failed evidence, find out whether the component or the test is wrong (as in PROJECT-01, run 0), and record the explanation in the completion record.
- **A checkpoint test fails while the component suites pass:** the contract between components is wrong or incomplete. Stop, and do not patch the component to satisfy the test. Apply the **Mathematical Fallback and Return Method** (README §B): state the mismatch as a mathematical question about the two interfaces, resolve it with review, then change the specification and, through a reviewed change, the component.
- **An unexplained crash or inconsistent result:** treat it as a reliability failure (README §B). Rerun in a fresh process and in a second interpreter, and do not infer a hardware cause from one failure.
- **An open question in the study is reached** (approximate fit, style invariants, H₁ vs H₂): do not force a choice into software. Keep both alternatives (A1–A5) or record it as unresolved.

---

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

---
`

**Note, not part of the quotation.** F.8 is final acceptance of the abstract machine. Coordinator design or fixture verification is not F.8 acceptance.

## G introduction and G.0

`
## G. Row-and-column architecture (approved baseline)

**Status: approved for staged implementation** (ChatGPT, review of architecture revision 9; the Author's direction). It is the specification that every remaining executable, every job and the universal sorter (INFRA-03) must follow. **INFRA-03 is built and frozen** (fingerprint `e24a99c1…5dd7`, §G.2). **PROJECT-01 1.1.0 and PROJECT-02 1.0.0 are accepted and published.** PROJECT-02's publication commit is `6ce4845ca44002ee6d00d231d13ab3ce54bca9a6` (completion record §15). **PROJECT-03 1.0.0 is accepted and published.** Its publication commit is `7c20667b8b69d644f817a9ac45f4b2ea555969ed` (completion record §12). **PROJECT-04 version 1.0.0 is accepted and published.** Its publication commit is `47bdb9fd2160455141330e720f58debefccdc775` (completion record §10). **PROJECT-05 version 1.0.0 is accepted and published.** Its publication commit is `9ff243f9614d5affa33a11f7cde505b9ed144f02` (completion record §10). **PROJECT-06 version 1.0.0 is accepted and published.** Its publication commit is `1e9965d58d377218d33ccd6e437506be2f38d09d` (completion record §11). **PROJECT-07 version 1.0.0 is accepted and published.** Its publication commit is `5fc4ce7e67d99dd4fa45fe330d5939ef1a9cd02a` (completion record §9). **PROJECT-08 version 1.0.0 is accepted and published.** Its publication commit is `d48ddb3e790cca64badd071fc7af748dc8aae522` (completion record §9). **PROJECT-09 version 1.0.0 is accepted and published.** Its publication commit is `8971a7d33c1a05a1b6215637c89717300e45e4e7` (completion record §9). PROJECT-10 Stage 1, the scheduling core, is accepted and committed as `d6c342b2a9528860dc15f06a482fbf8c1c3ad9a6`. Stage 2, the production machine, is prepared for review. It is not committed, not packaged as an executable, and not §F.8 acceptance. Portability of the PROJECT-02, PROJECT-03, PROJECT-04, PROJECT-05, PROJECT-06, PROJECT-07, PROJECT-08, and PROJECT-09 executables to other Windows computers has not been established.

**Status markers:** **[A]** accepted and published · **[R]** implemented, accepted in review, not yet published · **[P]** planned, specified here only. **Verification states:** *specified* (in this section) · *implemented* (tests exist) · *verified* (tests pass and are independently reviewed).

**Precedence:** where this section and §F differ, **this section governs**, because it is the later agreed refinement. The corrections it made to §F are applied there too: the master-example sounds (AR-1) in §F.5, the dependency edges (AR-9) in §F.1.1, and the sequence in §F.0. Within this section, `§G.x` refers to its own subsections, and references such as `06 §3` refer to the embedded study (section H).

The Author's method, in brief: **describe the mathematics, the rows, the columns and their relationships; agree on them; then write code that references them.** One universal sorter, following approved rules, organizes the data of every executable into independently owned job sections, kept as separate sealed files.

### G.0 How to read this document

| § | Contents |
|---|---|
| 1 | Universal rules: table format, column types, **coordinate systems and units**, **source references**, order, absence |
| 2 | Master executable table |
| 3 | Dependency kinds and the dependency table (reconciled) |
| 4 | Shared infrastructure as tables; the common command contract; **§G.4.4 the universal tagged-data sorter (INFRA-03)** |
| 5 | PROJECT-01 … PROJECT-10: **for every command a request bundle and a result bundle**, then tables A–G |
| 6 | Integration table: every DATA edge with complete source and destination fields |
| 7 | The master example as tables, through all ten projects, plus the coordinate fixtures |
| 8 | Negative fixtures and valid counterexamples: each with its request bundle |
| 9 | Architecture verification: the nine checks plus the completeness checks |
| 10 | Cross-reference of the historical 24 jobs |
| 11 | Decisions AR-1 … AR-16 and their status |
| 12 | How code and tests reference this architecture |
| 13 | Changes from revision 1 |

---
`

**Note, not part of the quotation.** Where §G and §F differ, §G governs.

## G.1.4 through G.1.6 identity, order, and absence

`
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

#### G.1.5 Order

Order is explicit: either a `LIST⟨T⟩` column, when order is part of the value, or an `*_index` NAT column from 0 plus a uniqueness condition. Rows appear on the wire sorted by primary key unless stated otherwise.

#### G.1.6 Absence and non-existence

- **JSON `null` is never used;** an optional column is absent.
- **Mathematical non-existence** is a row with a `status` ENUM and a `reason`, never a missing row or an exception, and never replaced by a number.
- **Malformed input** is an error document (exit 2) plus a problems CSV.
- **Conditional columns** state exactly which status values they appear with (for example `P04.T.TerminalSpan`).

`

**Note, not part of the quotation.** PROJECT-10 checks X.V1 through X.V4 on every edge. JSON null is never used. Mathematical non-existence is a status row.

## G.2 master executable table and G.3 dependency kinds

`
### G.2 Master executable table

| ID | Purpose | Commands | Request → result bundles | Upstream (kind) | Downstream | Bundled | Interface / artifact | Verification state | Status |
|---|---|---|---|---|---|---|---|---|---|
| INFRA-01 | exact documents; problem reports | library | — | — | all | — | 1.0.0 / bundled | verified | **[A]** `adada2c` |
| INFRA-02 | verified isolated runs; rows; publication | library | — | INFRA-01 | P10, tests | INFRA-01 | 1.0.0 / bundled | verified (independent Linux regression: 162 tests, 159 passed, 3 skipped) | **[A]** `a46656a` |
| INFRA-03 | universal tagged-data sorter + rule checker (Author's proposal, §G.4.4) | library (`check`, `sort`, `tag`, `route`, `assemble`, `store`, `load`) | §G.4.4 | INFRA-01; uses INFRA-02 for routing published outputs | all executables' CLIs; P10 | INFRA-01, INFRA-02 | rule language 1.1.0; frozen code fingerprint `e24a99c1…5dd7` (§G.4.4.14) / bundled | verified (independent Linux regression: 405 tests, 402 passed, 3 skipped) | **[A]** frozen, `c35056c` |
| PROJECT-01 | ordered units, partitions | `describe`, `equal-partitions`, `refine`, `join-meet`, `count` | §G.5.1 | — | 02, 03, 05, 06, 07, 09 | INFRA-01, INFRA-02, INFRA-03 | core 1.0.0 **[A]**; CLI 1.1.0 **[A]** `62f7292`; executable 1.1.0 **[A]** (built from `62f7292`; manifest `e0436267…5427`, trusted records index `e5b42e21…113a`; two backups verified at the 2026-11-28 acceptance and a restore test passed; the local backup was later recovered from the external copy after it was absent) | core and CLI verified (independent Linux regression of the source: 485 tests, 468 passed, 0 failures) | core, CLI and executable 1.1.0 **[A]**, fully accepted and frozen |
| PROJECT-02 | uniform fitting (Stage A) | `fit-rows`, `fit-set`, `skeleton` | §G.5.2 | 01 (BUNDLED, skeleton only) | 03, 04 | 01, INFRA-01 | core and CLI 1.0.0 **[A]**; executable 1.0.0 **[A]** built from `c1c59fd` (manifest `52ee92ba…b9e4`, trusted records index `e1da95da…5992`, supplemental index `a54e9f42…0d92`), published in `6ce4845` | core, CLI and executable verified. Independent Linux regression: 94 executions, 87 passed, 7 method skips. Native Windows execution was on this Windows 11 AMD64 computer only | **[A]** accepted and published |
| PROJECT-03 | merger, cycles (Stage B) | `merge` | §G.5.3 | 02 (BUNDLED + DATA), 01 (BUNDLED) | 04, 06, 09 | 01, 02, INFRA-01 | interface 0.2.0; artifact 1.0.0 **[A]** built from `fb3c0f5` (manifest `12eaf1e4…a370`, trusted records index `97f8f76d…f8ff`, preserved seven-record index `90a5eaee…9a8a`), published in `7c20667` | core, CLI and executable verified on this Windows 11 AMD64 computer. Independent Linux regression of archive `ea7cc9a2`: seven suites, 637 executions, 608 passed, 29 method skips, 4 class skips, 0 failures | **[A]** accepted and published |
| PROJECT-04 | Row 1, terminal span (Stage C) | `row1` | §G.5.4 | 02 (BUNDLED + DATA), 03 (DATA) | 05, 06, 07, 09 | 01, 02, INFRA-01 | interface 0.2.0; artifact 1.0.0 **[A]** built from `52acc2f6` (manifest `8ba70042…5891`, trusted records index `045c2e09…f16d`, preserved seven-record index `a25da366…f894`), published in `47bdb9f` | core, CLI and executable verified on this Windows 11 AMD64 computer. Independent Linux regression of archive `0f8d3388`: eight suites, 710 executions, 39 skip records including class-level skips, 0 failures | **[A]** accepted and published |
| PROJECT-05 | trajectories (Stage D) | `trajectory`, `refine`, `census` | §G.5.5 | 01 (BUNDLED), 04 (DATA) | 06 (VERIFY), 07, 08, 09 | 01, INFRA-01 | interface 0.2.0; artifact 1.0.0 **[A]** built from `18f59f5` (manifest `eb71a1d9…8826`, trusted records index `73f5d141…c5f0`, preserved seven-record index `dcbd2468…68fd`), published in `9ff243f` | core, CLI and executable verified on this Windows 11 AMD64 computer. Independent Linux regression of archive `1c858dd7`: nine suites, 789 executions, 45 skip records including class-level skips, 0 failures | **[A]** accepted and published |
| PROJECT-06 | divisibility, counting | `arithmetic` | §G.5.6 | 01 (BUNDLED), 03 (DATA), 04 (DATA), 05 (VERIFY) | 09 | 01, INFRA-01 | interface 0.2.0; artifact 1.0.0 **[A]** built from `fa94a54` (manifest `06f105df…c189`, trusted records index `c0ddfc37…ef5a`, preserved seven-record index `dfa6392f…7b26`), published in `1e9965d` | core, CLI and executable verified on this Windows 11 AMD64 computer. Independent Linux regression of archive `72f4d502`: ten suites, 848 executions, 51 skip records including class-level skips, 0 failures | **[A]** accepted and published |
| PROJECT-07 | journeys, episode | `journey` | §G.5.7 | 01 (BUNDLED), 04 (DATA), 05 (DATA) | 08, 09 | 01, INFRA-01 | interface 0.2.0; artifact 1.0.0 **[A]** built from `4e40aaf` (manifest `13017c1c…2028`, trusted records index `f8444516…d122`, preserved seven-record index `3193b9a6…bf36`), published in `5fc4ce7` | core, CLI and executable verified on this Windows 11 AMD64 computer. Independent Linux regression of archive `376e153d`: eleven suites, 919 executions, 57 skip records including class-level skips, 0 failures | **[A]** accepted and published |
| PROJECT-08 | outcomes, catalogue | `outcome`, `catalogue` | §G.5.8 | 05 (DATA), 07 (DATA) | 09 | INFRA-01 | interface 0.2.0; artifact 1.0.0 **[A]** built from `76d587a` (manifest `f1b8cc29…6ce7`, trusted records index `d59eb16a…a9b7`, preserved seven-record index `abbd1441…9141`), published in `d48ddb3` | core, CLI and executable verified on this Windows 11 AMD64 computer. Independent Linux regression of archive `9a46eda4`: twelve suites, 990 executions, 63 skip records including class-level skips, 0 failures | **[A]** accepted and published |
| PROJECT-09 | correspondences, losses | `project`, `correspond`, `losses` | §G.5.9 | 01 (BUNDLED), 01–08 (DATA) | 10 | 01, INFRA-01 | interface 0.2.0; artifact 1.0.0 **[A]** built from `932d5fa` (manifest `17d95364…fbee`, trusted records index `d87f2836…e503`, preserved seven-record index `1e3f8c9f…293b`), published in `8971a7d` | core, CLI and executable verified on this Windows 11 AMD64 computer. Independent Linux regression of archive `7f543f65`: thirteen suites, 1,059 executions, 69 skip records including class-level skips, 0 failures | **[A]** accepted and published |
| PROJECT-10 | coordination; machine report | `machine` | §G.5.10 | 01–09 (subprocess) | — | INFRA-01, INFRA-02, INFRA-03 | 1.0.0 [P]; Stage 1 accepted; Stage 2 prepared for review | fixture M published P01–P08, the skeleton, the catalogue, correspond and project; losses is not-run | [P] Stage 2 prepared for review; not §F.8 acceptance |

---

### G.3 Dependency kinds and dependency table (reconciled with §G.2 and §G.6)

| Kind | Meaning | Mechanism |
|---|---|---|
| **BUNDLED** | imports the upstream package's code | frozen copy inside the exe |
| **DATA** | consumes rows of another executable's published run | PROJECT-10 edge (§G.6) with SourceRef rows |
| **VERIFY** | a cross-component relationship checked in tests and checkpoints only | no runtime call |
| **subprocess** | PROJECT-10 runs the executable | INFRA-02 |

| From → to | Kind | What crosses | §G.6 edges |
|---|---|---|---|
| 01 → 02 | BUNDLED | `SegmentedChain` for `skeleton` only (AR-12); the fitting itself does not use 01 | — |
| 01 → 03 | BUNDLED | `SegmentedChain`, `join` (union) | — |
| 02 → 03 | BUNDLED + DATA | `Lattice`, `index_of` (code); Fit and Lattice rows (data) | I-01, I-02 |
| 02 → 04 | BUNDLED + DATA | `index_of`, row model (code); Row, Sound, Group, Boundary, Fit (data) | I-04 |
| 03 → 04 | DATA | M1 | I-03 |
| 01 → 05 | BUNDLED | `SegmentedChain` | — |
| 04 → 05 | DATA | TerminalSpan | I-05 |
| 01 → 06 | BUNDLED | equal partitions | — |
| **03 → 06** | **DATA** (AR-9) | RowUnits, M2 | I-08 |
| **04 → 06** | **DATA** (AR-9) | TerminalSpan.n1 | I-09 |
| 05 → 06 | **VERIFY** (AR-9) | affine structures ↔ census | — |
| 01 → 07 | BUNDLED | episode chain | — |
| 04 → 07 | DATA | TerminalSpan, GroupSpan (one producer; P07 computes Phase) | I-06 |
| 05 → 07 | DATA | Curve, Knot | I-07 |
| 05 → 08 | DATA | Curve (composition) and Shape | I-10 |
| 07 → 08 | DATA | Journey, Episode | I-11 |
| 01 → 09 | BUNDLED + DATA | chains for projections (code); P01 CountResult (data, `correspond`) | I-20 |
| 02, 03, 04, 05, 06, 07, 08 → 09 | DATA | Sound (02); Union + Chain (03); Row1 (04); census (05); arithmetic rows (06); Episode, skeleton Chain, Phase, State, Edge, Goal, Journey (07); Outcome (08); each edge has one producer, assembled per request | I-12 … I-15, I-17 … I-19, I-21 |
| 01–09 → 10 | subprocess | runs | I-16 |
| INFRA-03 → every executable's CLI, P10 | BUNDLED | the sorter, generated schemas, rule checker (§G.4.4) | all edges, as EdgeRule rows |

Every edge goes from a lower to a higher project number, so there are **no cycles**.

`

**Note, not part of the quotation.** PROJECT-10 runs 01 through 09 as subprocesses. DATA edges are PROJECT-10 edges. VERIFY is tests only. Historical [A] rows are the original machine.

## G.4.3 command contract and G.4.4.1 data flow

`
#### G.4.3 Common command contract

| Item | Rule |
|---|---|
| invocation | `projectNN.exe <command> --input <dir>/input.json --output <dir>/output.json` |
| request document | schema `projectNN.io` 1.0.0; payload = the command's request bundle (§G.5); fixture or coordinator-built, with a `SourceRef` table for every non-local row |
| result document, exit 0 | the same schema with provenance; payload = the command's result bundle, which includes `SourceRef` |
| exit 2 / 1 / other | error document plus problems CSV / error document if possible / crash, nothing trusted |
| bundle naming | `<Command>Request`, `<Command>Result` (for example `FitRowsRequest`) |

#### G.4.4 INFRA-03 `machine_sorter`: the universal tagged-data sorter (the Author's proposal) [A] (as of its publication commit; [R] before it)

**Idea (the Author):** tag every piece of data with what it is, hand it to **one** sorter, and let the sorter put it into the right rows and columns by following approved rules. The sorter is written and verified once. Each new kind of data needs new **rule rows**, not new sorting code.

**Status:** accepted in principle by ChatGPT (review of revision 3); this is revision 4 of the section. **Built, independently verified and frozen (2026-11-28).** How the implementation reads this section, the accepted corrections, the frozen fingerprint and the known limits are in **§G.4.4.14**, which takes precedence where the two differ in wording.

| Mechanism | Responsibility | Never does |
|---|---|---|
| **Bootstrap reader** (§G.4.4.2) | reads rule documents with a small, fixed, hand-written, independently reviewed schema | depend on the checker, the generator or the sorter |
| **Rule checker** (S.OP.CHECK) | verifies the rule tables | sort data |
| **Schema generator** (S.OP.GENERATE) | builds each project's `machine_exchange` registry from checked rules | — |
| **Sorter** (S.OP.SORT, TAG, ROUTE) | organizes tagged data into bundles and routes results between executables, reporting every rejection | mathematics; guessing, correcting, converting or overwriting |
| **Executables** (P01–P10) | mathematical operations | data organization |
| **Runner** (INFRA-02) | runs and publishes the programs | — |

**No circular dependency:** bootstrap reader → checker → generator → sorter. The sorter can *also* sort rule documents through a meta rule set describing the rule tables. That is only a **cross-check** (S.V10), never the trusted path.

**Built on, not duplicating:** INFRA-01 provides every document, exact number, canonical form and error; INFRA-02 provides every run and publication.

##### G.4.4.1 The data flow

```
raw data ──tag──▶ tagged records ──SORT (request rules)──▶ request bundle ──▶ executable (math)
                                                                                 │
  next request ◀──SORT◀──ROUTE (edge rules: select, join, map)◀──TAG◀───────────┘ published result bundle
```

**Honest limit (ChatGPT):** routing replaces hand-written *data transfer* only where every transformation can be expressed in the rule language of §G.4.4.4: selection, joins, copying and key mapping. **Any computation is an operation of an executable, never of routing.** PROJECT-10 keeps hand-written *scheduling* (order, invocation, recording). Writing the routing rules for I-06 exposed one computation (step → group column ranges); it is now a P04 output table (`P04.T.GroupSpan`, §G.5.4), so that routing only copies.

`

**Note, not part of the quotation.** PROJECT-10 keeps hand-written scheduling. Routing does not compute.

## G.4.4.5 operations used by the coordinator

`
##### G.4.4.5 Operations

| Op ID | Definition |
|---|---|
| S.OP.READ | the bootstrap decode of a rule document (INFRA-01 strict) |
| S.OP.CHECK | §G.4.4.7; produces a CSV of checks; must pass before the rule set's SHA may be approved |
| S.OP.GENERATE | a registry for each rule set: tables → `ObjectSchema`, columns → kinds, bundles → `ObjectSchema` with ListOf/scalar fields |
| S.OP.SORT | the steps below |
| S.OP.TAG | bundle payload → records: a cell record per present non-key cell; a row record for every row of an all-key table, and for any row with no present non-key cell; a scalar record per present scalar; an empty-table record per present field with zero rows |
| S.OP.ROUTE | one edge over one published producer bundle → a Contribution (routed records with SourceRef: origin upstream, run, table, key, document SHA), or `blocked`, or `routing-error` (§G.4.4.4) |
| S.OP.ASSEMBLE | all Contributions for one planned consumer stage, **each with its own trusted WriterContext** (edge + from_run + to_stage, or fixture) → (1) **each context is authorized separately** for the target input section and stage (SectionWriter); one authorized edge never authorizes content from another source → `unauthorized-writer` for that contribution; (2) `contribution-conflict`; (3) the full S.OP.SORT of the union → the complete request. The coordinator then STOREs it with an **assembled** WriterContext that lists every contributor (§G.4.4.13) |

`

**Note, not part of the quotation.** ASSEMBLE authorizes each contribution separately. The coordinator STOREs the assembled request.

## G.4.4.13 section store and restart

`
##### G.4.4.13 Section store: no-overwrite creation and a restart-proof ledger (within INFRA-03)

A small **section-publication policy** built on the accepted infrastructure. **INFRA-02's `publish` contract is not changed;** it stays available for person-named destinations, where replacement is intended.

**Layout:** `sections/<ruleset_id>/<bundle>/<instance_id>.json`.
- **Outputs:** `instance_id` is the invocation's `run_id` (128 random bits, unique).
- **Inputs (revision 9):** a fresh `in-<128 random bits>` for every stored input, because a fixture-SHA prefix plus a reusable stage name could collide across repeated machine runs. The **full** fixture document SHA-256, the stage, the machine run and the full approved rule-set SHA-256 are kept in the ledger entry, not in the name.
- The path is checked by the INFRA-02 safe-path and no-links rules.

| Op ID | Definition |
|---|---|
| S.OP.STORE | **Output sections (revision 9):** STORE(runner, result, expected_invocation) reuses INFRA-02 unchanged:
1. WriterContext check (§G.4.4.12), from the expected Invocation;
2. the final path; if it exists → `section-exists`;
3. **`runner.publish(result, <unique new temp name in the section folder>, expected=invocation)`**, so the accepted INFRA-02 publication check runs in full: result seal, runner ledger, invocation identity, verification and recording completed, output SHA-256, and its 23 compared columns, with its CSV evidence;
4. the temp file's SHA-256 equals the sealed row's `output_sha256`;
5. `os.link(temp, final)` (no-overwrite), then remove the temp;
6. read back the final file and compare;
7. ledger append.

**The stored section is exactly the verified output document's bytes.** Sorting a published output (TAG → SORT) is a **validation only** (S.V2): if it would give different bytes → `normalization-mismatch`, and nothing is stored; no derived document is ever stored under the original result identity.

**Input sections:** the WriterContext (fixture, edge, or assembled) check; then the same temp, link, read-back and ledger steps on the canonical request document. Filesystems without links → `store-unsupported` (fail closed) |
| S.OP.LOAD | (1) the ledger chain is intact from entry 1 to the head; (2) a ledger entry exists for the section → otherwise `section-unrecorded`; (3) the file's SHA-256 and size equal the entry → otherwise **`section-modified`**; (4) if the caller supplies a **trusted head digest**, the head equals it → otherwise `ledger-mismatch`. Only then are the bytes decoded (INFRA-01) and used. **Loading never writes** |

`S.T.SectionRecord`: one row = one ledger entry, stored as `ledger/<seq>.json`, each created exclusively, append-only.

| Column | Type | Req | Meaning |
|---|---|---|---|
| `seq` | POS | R PK | 1, 2, 3, … with no gaps |
| `ruleset_id`, `bundle`, `instance_id` | ID | R | the section instance (unique) |
| `ruleset_sha256` | SHA | R | the approved rule set used |
| `writer_kind` | ENUM(invocation, fixture, edge, assembled) | R | from the WriterContext |
| `contributors_sha256` | SHA | C: assembled | the SHA-256 of the canonical list of contributor contexts, stored as `S.T.SectionContributor` rows (below) |
| `machine_run` | ID | C: input | the P10 machine execution that stored it |
| `component`, `command`, `run_id` | | C: invocation | |
| `fixture_document_sha256` / `edge_id`, `from_run` / `to_stage` | | C | |
| `path` | TEXT | R | the relative section path |
| `sha256`, `size` | SHA, NAT | R | the stored bytes |
| `previous_entry_sha256` | SHA | C: seq > 1 | the SHA-256 of the previous entry's canonical bytes (**hash chain**) |

**Checked on this Windows machine (NTFS, CPython 3.15.2) during planning:** `os.link` onto an existing name raises `FileExistsError` and the original bytes remain, while `os.replace` overwrites. **Confirmed independently on Linux by ChatGPT** (CPython 3.13.5), including a concurrent race in which exactly one of two `os.link` writers succeeded. This verifies the primitive, not the unwritten STORE.

**After a restart:** INFRA-02's HMAC keys are per process and are **not** used for saved sections. A section is verified by its SHA-256 against the ledger, and the ledger by its hash chain.

`S.T.SectionContributor`: (`seq`, `contributor_index`) PK · `kind` ENUM(fixture, edge) · `fixture_document_sha256` (C) · `edge_id`, `from_run` (C) · `to_stage`. These are the contributors of an assembled input, recorded beside its ledger entry.

**Trust model (honest):**
- The chain shows that **no recorded entry was changed or removed in the middle**.
- Anchoring the chain needs a **trusted head digest held elsewhere**: recorded in completion records and the backups (README E-A.5), or supplied by the person.
- Without an anchor, LOAD reports `chain-intact-unanchored`. That is accepted for ordinary-error protection, and says nothing about someone who rewrites both files and ledger.
- **Without an independently trusted head digest, a hash chain cannot detect that its final entries were removed** (truncation). Only the anchor detects that (ChatGPT).
- An interrupted STORE (file created, ledger not yet appended) leaves a file that LOAD refuses as `section-unrecorded`, and the instance can never be re-stored at that path, so a new run is needed. Such files are never deleted automatically.

**Section-store implementation acceptance conditions** (checked at stage S-6; the design above is not extended):

| # | Condition |
|---|---|
| SS-1 | **one ledger writer at a time:** an append first creates `ledger/.lock` exclusively (O_EXCL), and removes it afterwards. A lock that already exists → `ledger-busy`: refuse, never break it automatically, and report it for the person to resolve |
| SS-2 | **no partial ledger entry is ever committed:** an entry is written to a unique temp file, fsynced and read back, then committed by `os.link(temp, ledger/<seq>.json)`. Its sequence number is the next after the verified head. A partially written temp is never a committed entry |
| SS-3 | **interruption tests at every persistence boundary:** before the temp; temp written; final linked but temp left; temp removed but ledger not written; entry temp written but not linked; entry linked but lock left. Each restarts to a defined state: leftover temps are untrusted and may be listed; final-without-entry → `section-unrecorded`; a stale lock → `ledger-busy` |
| SS-4 | **three distinct states:** `file-created` (the final link exists) → `ledger-recorded` (its committed entry exists) → **`accepted`** (recorded, read back and verified, and for outputs the INFRA-02 publication check passed). Only `accepted` sections may be LOADed for use |
| SS-5 | input instance IDs are unique across repeated machine executions (`in-<random>`), and the full fixture and rule-set digests are in the entry |
| SS-6 | restart verification uses the trusted head digest (recorded in the MachineReport and in the backup records, README E-A.5); without it LOAD reports `chain-intact-unanchored` and states the truncation limit |
| SS-7 | tests: concurrency (two STOREs to one path: exactly one succeeds), concurrent appends (lock), interruption (SS-3), repeated invocation (new instances), and earlier sections byte-for-byte unchanged after every test |
`

**Note, not part of the quotation.** Restart verification uses SHA-256 and the hash chain. The trusted head is the CR-17 obligation of PROJECT-10.

## G.4.4.14 deferred obligations that belong to PROJECT-10

`
| F-2 | P01's table `P01.T.CountResult` is named **`Count`** in its rule set, because the bundle `CountResult` has that name; S.K1 `name-collision` refuses any such clash |
| F-3 | ColumnRule's `type` is written **`column_type`** (INFRA-01 reserves `type`) |
| F-4 | a rule table **`Command`** (`ruleset_id`, `version`, `command` PK · `component` · `request_bundle` · `result_bundle`) |
| F-5 (revised), H-1 … H-9 | the checker compares rules with a trusted **ArchitectureReference** document (Arch* tables, in the same bootstrap schema), so it checks conformity to the approved architecture, not only internal consistency (S.K10) |
| F-6 | S.K7: both columns of a rational type (RAT, TIME, WIDTH, HEIGHT) with the same unit |
| F-7, F-18 | coverage and `to_stage` checks at the rule level; the planned-stage level is bound to PROJECT-10's StagePlan (an open obligation) |
| F-8, F-11 | the S.K8 graph is (rule set, command) nodes; a map's cardinality comes from its pipeline's last `expect` |
| F-9, F-13, F-14 | wider S.K1/S.K2 scope (orphans, name collisions, formats); BOOL, LIST and KEY key columns refused; reserved names `KeyPart`, `SourceRef`, `sources` refused |
| F-10 | the S.K11 wording in §G.4.4.12 (corrected above) |
| F-12, F-15, F-22, F-23 | list values are `Value` rows; every bundle has an optional `sources` field; existing codes are used for unnamed cases; BOOL condition values are compared as `true`/`false` |
| F-16 | E-S1 … E-S6 and E-S10 run on test-only rule sets copying the README columns, as later projects have no approved rule sets yet |
| F-17 | approval needs the trusted SHA-256 of the canonical rule document **and** of the reference, and a passing S.OP.CHECK |
| F-19, F-20, F-21 | producers and consumers checked (new code `unauthorized-reader`); SORT checks that an `upstream` FK target is **claimed** by a SourceRef with the matching typed source identity (table and typed key). That claim is **verified against the actual source documents** only by source verification (`verify_sources` / LOAD, X.V1–X.V4, V-1 … V-3); SourceRef rows are checked |
| L-1 … L-5 | a repeated row record is `duplicate`; approved rules hold only trusted bytes and are regenerated at each use; KEY cells use `key_value`; typed keys compared; `record_id` must be an ID |
| N-1 … N-5 | each step re-derives from verified bytes: routing, assembly, storage of requests, ledger metadata and section direction cannot be substituted |
| V-1, V-2, V-3 | source verification reports `problems` and `identity_only` separately and is `complete` only with neither; an upstream SourceRef must match an approved edge map from that producer bundle; fixture rows are checked against the fixture's bytes, after the fixture passes the existing contribution-level SORT |
| CR-07 | FieldConditionRule (§G.4.4.2), rule language 1.1.0 |
| S-7 | the meta rule set `machine-sorter.meta` is generated from the bootstrap schema. Every rule document of the tests, including the meta rule set itself, round-trips through SORT (S.V10). It is a cross-check, never the trusted path |

**Verification results** (the final archive, SHA-256 `22ac6218…8820`):
- **ChatGPT's independent regression** (Linux CPython 3.13.5, all five components): 405 tests, 402 passed, 3 skipped (Windows junctions), 0 failures, 0 archived files modified.
- **Independent checks by ChatGPT:**
  - all 11 module fingerprints and the combined fingerprint recomputed and matched;
  - the targeted V-3 mutant run: 4 expected failures, and the positive test passed;
  - the mathematical checks repeated: 900 block-length pairs, 32 compositions of six.
- **Claude's execution** (Windows CPython 3.15.2):
  - 243 sorter tests on three interpreters and in five fresh processes;
  - 405 tests in all (401 passed, 4 skipped);
  - **385/385 mutants caught**, a figure ChatGPT inspected but did not rerun in full;
  - 174/174 S-2 negative cases.

**Known limits:**
- The sorter checks **structure, not meaning** (§G.4.4.10).
- Lists hold scalars only.
- Column conditions depend on one same-row column, and field conditions on one controller value.
- Durability against power loss is not claimed.
- An unanchored ledger rewrite is detected only with the trusted ledger head.
- Support is claimed **only for the verified rule language 1.1.0**, not for structures outside it.

**Deferred obligations** (later projects):
- **CR-19:** structures §G.5 does not foresee. Any new *kind* of rule is investigated and versioned separately.
- The PROJECT-10 StagePlan binding and planned-stage coverage (CR-16, F-7, F-18).
- A preserved home for the trusted ledger head (CR-17: PROJECT-10 and the backups).
- PROJECT-02's container was transcribed, reviewed and published in `6ce4845`. PROJECT-03's container was transcribed, reviewed and published in `7c20667`. PROJECT-04's container was transcribed, reviewed and published in `47bdb9f`. PROJECT-05's container was transcribed, reviewed and published in `9ff243f`. PROJECT-06's container was transcribed, reviewed and published in `1e9965d`. PROJECT-07's container was transcribed, reviewed and published in `5fc4ce7`. PROJECT-08's container was transcribed, reviewed and published in `d48ddb3`. PROJECT-09's container was transcribed, reviewed and published in `8971a7d`. The container of PROJECT-10 remains deferred (CR-18).
- Real later-project routing examples, S.V1, and complete master-fixture verification.
`

**Note, not part of the quotation.** CR-16, CR-17, CR-18, F-7, and F-18 were left open for PROJECT-10. This design takes them up. CR-19 stays: a new kind of rule is not invented here.

## G.5.10 PROJECT-10 and G.6 DATA edges

`
#### G.5.10 PROJECT-10 — Integration (Stage 1 accepted; Stage 2 prepared for review, not §F.8 acceptance)

**Command `machine`**

| Request bundle `MachineRequest` | Result bundle `MachineReport` |
|---|---|
| `fixtures`: fixture input documents (by SHA) · `plan`: StagePlan · **`requirements`: StageRequirement** · `edges`: the approved edge rule set (by SHA) | `stages`: Stage · `contributions`: Contribution (outcomes only) · `edges`: EdgeCheck · `status`: MachineStatus · `assumptions`: Assumption · `limitations`: Limitation |

**A. Objects:**
- `P10.T.StagePlan`: one row = one **planned stage** (the planned identity, known before anything runs): (`fixture_id`, `stage_id`) PK · `component` ID · `command` ID.
- `P10.T.StageRequirement`: (`fixture_id`, `stage_id`, `requires_stage`, **`edge_id`**) PK (one row per carrying edge; revision 8, A) · `mode` ENUM(required, optional). **Scheduling follows the optional-dependency rules table below** (revision 8, C): a required requirement that is blocked makes this stage blocked; a required requirement that is not-run, routing-error or failed makes it not-run; an optional requirement that is blocked lets the stage run without that field; an optional requirement that is not-run, routing-error or failed makes the stage not-run. Examples: P07 `journey` requires P04 (required) and P05 (**optional**), so with N-4 (blocked P05) the journey still runs and reports episode_status `terminal-not-valid`. P08 `outcome` requires P07 (required) and P05 (optional), so with N-11 it runs and reports `incomplete`. P06 requires P03 (required) and P04 (optional: terminal-count only if valid).

**B. Properties:** `P10.T.Stage` (**scheduling status ≠ execution status**):

| Column | Type | Req | Meaning |
|---|---|---|---|
| `fixture_id`, `stage_id` | ID | R PK | |
| `schedule` | ENUM(completed, blocked, not-run, routing-error, failed) | R | **completed:** ran and published. **blocked:** a required input is a mathematical non-existence result. **not-run:** a requirement was not-run, routing-error or failed (see the optional-dependency table below). **routing-error:** a required contribution failed to route, or the request-level SORT failed, **before** any invocation (no run_id). **failed:** prepared and executed, with a non-ok execution status or a refused publication (has a run_id) |
| `run_id` | RUN | C | completed or failed only; **a blocked or not-run stage has no invocation** |
| `execution` | INFRA-02 status ENUM | C | completed or failed only |
| `publication` | ENUM(accepted, refused) | C | completed or failed only |
| `blocked_by` | ID | C | blocked or not-run: the requirement stage |
| `reason` | TEXT | C | not completed |

**Optional-dependency rules** (a requirement with `mode` = optional):

| The optional dependency … | The consumer … | Report |
|---|---|---|
| completed (published) | runs, with the input included | normal |
| **blocked** (mathematical non-existence) | runs **without** that input; its field is absent | stage note: "optional input absent: blocked by <stage>" |
| **routing-error** | is **not-run** | the defect stays visible; it is never treated as non-existence |
| **failed** (execution or publication) | is **not-run** | the failure stays visible |
| not-run | is **not-run** | |

Only legitimate mathematical non-existence lets a stage proceed without an input; every defect stops its dependants.

`P10.T.MachineStatus` (one row): `status` ENUM(complete, complete-with-nonexistence, incomplete) · `completed`, `blocked`, `not_run`, `routing_error`, `failed` NAT (stage counts).
- **complete:** every stage completed.
- **complete-with-nonexistence:** some stages blocked or skipped optional inputs only because of mathematical non-existence, and nothing failed.
- **incomplete:** any routing-error, failed or not-run caused by a defect.

**C. Relationships**
- `P10.T.EdgeCheck`: one row = one routing attempt for one planned consumer stage: (`fixture_id`, `edge_id`, `to_stage`) PK · `from_run` RUN (the producer's published run; R) · `outcome` ENUM(routed, blocked, routing-error) · `to_run` RUN (**C: only once the consumer has been prepared**, which happens only after `routed`) · `reason` (C).
- `P10.T.EdgeCheckItem`: (`fixture_id`, `edge_id`, `to_stage`, `check`) PK · `check` ENUM(X.V1, X.V2, X.V3, X.V4, version, units, assumptions) · `passed` BOOL · `detail` TEXT.
- (`StageRequirement` replaces the revision-4 StageDependency.)

**D. Operations:** OP.SCHEDULE (topological order of StagePlan) · OP.RUN (INFRA-02 `prepare` → `execute` → `publish`) · OP.BUILD-INPUT (copy published rows, add SourceRef) · OP.CHECK-EDGE (§G.6 checks).

**E. Verification**

| ID | Condition |
|---|---|
| P10.V1 | every completed stage has a published, intact result row (INFRA-02) |
| P10.V2 | every edge's EdgeCheck passed before its consumer ran |
| P10.V3 | a non-existence result blocks dependants; it never becomes `failed` or a number |
| P10.V4 | blocked, not-run and **routing-error** stages have no `run_id`; an EdgeCheck has a `to_run` only after the consumer was prepared |
| P10.V5 | the report lists assumptions A1–A6 and the limitations |

**F. Errors:** a failed stage (crash, timeout, invalid output, refused publication) gives `schedule` = failed, and dependants are not-run. P10 itself exits 0 with the report, unless its own trusted configuration is broken (exit 1).

**G. Integration:** runs 01–09 (I-16). Contains no mathematics.

---

### G.6 Integration table (DATA edges, complete fields)

| Edge | Producer: table(columns) | Consumer: bundle.field (columns) | SourceRef role | Precondition |
|---|---|---|---|---|
| I-01 | P02 Fit(status, lattice_id) + Lattice(width, offset), row of phase A | P03 MergeRequest.lattices[a] (width, offset) | `lattice_a` | Fit status = fitted; mode = the requested fit mode |
| I-02 | the same, phase B row | P03 MergeRequest.lattices[b] | `lattice_b` | as I-01; a different row |
| I-03 | P03 M1(width, offset) | P04 Row1Request.lattice | `row1_lattice` | the P03 run's SourceRefs are I-01/I-02 of the same fixture |
| I-04 | P02 Row, Sound, Group (all columns) | P04 Row1Request.rows, sounds, groups | `row`, `sound`, `group` | the same P02 run(s) as I-01/I-02 |
| I-05 | P04 TerminalSpan(n1, status) | P05 Curve.n1 | `terminal_span` | status = valid; otherwise the P05 stage is **blocked** |
| I-06 | P04 TerminalSpan (pipeline `terminal`, zero-or-one) + GroupSpan (pipeline `group_spans`, one-or-more): **one producer** | P07 JourneyRequest.terminal, .group_spans | `terminal_span`, `group_span` | the same P04 run; P07 computes Phase from StepGroup ⋈ GroupSpan (OP.PHASES) |
| I-07 | P05 Curve(composition) + Knot(j, column) | P07 JourneyRequest.curve | `terminal_curve` | the curve's `terminal_span` SourceRef = the I-06 P04 row |
| I-08 | P03 RowUnits(units) + M2(cycle_units, status) | P06 Integer (role row-units; role cycle-count, C: M2 exists) | `row_units`, `cycle` | row-units always; cycle-count only if M2 exists |
| I-09 | P04 TerminalSpan(n1) | P06 Integer (role terminal-count) | `terminal_count` | status = valid |
| I-10 | P05 Curve(composition) + Shape(polygon class) | P08 OutcomeRequest.curve, shape | `terminal_curve`, `terminal_shape` | the same curve as I-07 |
| I-11 | P07 Journey, Episode | P08 OutcomeRequest.journey, episode | `journey`, `episode` | — |
| I-12 | P03 Union + its Chain | P09 `ProjectRequest.unions` → Projection reading `boundary-union` | `union` | M2 exists; otherwise the field is absent (optional requirement) |
| I-13 | P05 CensusRow | P09 CorrespondRequest | `census` | n equal |
| I-14 | P06 Class, CoprimePair, FactorPair, SquareFactor | P09 CorrespondRequest | `arithmetic` | n equal |
| I-15 | P07 Episode(skeleton), Phase | P09 ProjectRequest | `episode`, `phases` | — |
| I-16 | every stage | P10 report | — | — |
| **I-17** | P08 Outcome(evaluation, outcome, shape) | P09 LossesRequest | `outcome` | the same fixture (R2-5) |
| **I-18** | P02 Sound (one-or-more): **one producer** | P09 LossesRequest.sounds | `sound` | the same fixture |
| **I-21** | P04 Row1 (exactly-one) | P09 LossesRequest.row1 | `row1` | the same fixture (split from the revision-5 I-18, which had two producers) |
| **I-19** | P07 Journey(status) + State, Edge, Goal (published by P07 `journey`) | P09 LossesRequest | `journey`, `graph` | the same fixture |
| **I-20** | P01 CountResult(partitions, equal_partitions) | P09 `CorrespondRequest.counts` | `counts` | n equal (AR-20) |

**Every edge** checks X.V1–X.V4 (§G.1.4), interface versions, units (U1, U2), the recorded assumptions, and propagates non-existence as `blocked`, never as numbers.
`

**Note, not part of the quotation.** Scheduling status is not execution status. Optional-dependency rules are the scheduling law. Historical Stage 1 acceptance is the original machine.

## G.7.2 PROJECT-10 expected row and G.8 blocked fixture

`

**P10:** all stages completed and published; all EdgeChecks passed.

#### G.7.3 Coordinate fixtures (AR-14), verified exactly

| Fixture | Change from M | Λ₁ | Piece start a | i_abs(a) | Row 2 group boundaries (abs / piece) | Finish (abs / piece) | Terminal (abs / term) | M2 base (in [0, 6)) |
|---|---|---|---|---|---|---|---|---|
| **S-1** non-zero start | every time + 4 (span [4, 17]) | w₁ 1/2, φ₁ 0 (row3 offset 1/2) | 4 | 8 | 8, 12, 16 / 0, 4, 8 | 28 / 20 | 28 … 34 / 0 … 6 | 2 |
| **S-2** negative start | every time − 3 (span [−3, 10]) | w₁ 1/2, φ₁ 0 (row2 offset 1, row3 offset 1) | −3 | −6 | −6, −2, 2 / 0, 4, 8 | 14 / 20 | 14 … 20 / 0 … 6 | 1 |

**Expected:**
- `piece` and `term` columns are identical to fixture M;
- `abs1` columns differ by +8 and −6;
- every count (26, 6, 12) is unchanged.

These fixtures catch any code that uses an absolute index as a local one. In S-1 the M2 base (2) lies before the piece; a requested `cycle_start` of 8 is shared and is used for the union (P03.V7).

---

### G.8 Negative fixtures and counterexamples (each with its request)

| ID | Request (command: changed rows) | Expected result rows | Kind |
|---|---|---|---|
| N-1 | P03 `merge`: lattices given directly (origin fixture): (2, 0), (3/2, 5/4) | M1 w₁ 1/4; RowUnits 8, 6; M2 `no-common-cycle`; only width-product applicable; no Union | non-existence |
| N-2 | P02 `fit-set`: points [] and [0] | Fit `unconstrained` for both | non-existence |
| N-3 | P02 `fit-rows`: a sound start written as `0.5` | error UnsupportedInput / float, with path | error |
| N-4 | P04 `row1`: terminal_end 53/4 | TerminalSpan `off-grid` | non-existence |
| N-5a | P04: terminal_end 10 (≤ t_s) | `invalid-span` (start_abs 20, end_abs 20) | non-existence |
| N-5b | P04: terminal_start 21/2, finish unchanged 10 | `not-at-finish` | non-existence |
| N-6 | P07: path …, B, B3, B | Journey `not-first-arrival` (6, 8); Prefix A … B; episode_status `journey-not-main` | non-existence |
| N-7 | P07: path A, M, … | error: missing edge A→M | error |
| N-8 | P05 `trajectory`: n1 5, c (3, 2) | polygon convex | counterexample |
| N-9 | P08 `outcome`: terminal curve (3, 3, 3), c* 2 | affine; training_match false | counterexample |
| N-10 | P08 `outcome`: no valence on a completed episode; or a valence with the E5 journey | error | error |
| N-11 | P07: path A, A1, M, B1; then P08 | `not-arrived`; episode_status `not-arrived`; outcome incomplete | non-existence |
| **N-12** | P03 `merge`: lattices (1/2, 0), (3/2, 0) | w₁ 1/2; RowUnits 1, 3; ℓ 3; Union (1, 1, 1) **uniform true** (AR-15) | counterexample |
| M′ | P02/P04: row2 group 0 sounds [0, 5/4], [5/4, 2] | S-fit width 1/4; sound 5/4 `non-aligned` under G; Row 1 still 26 columns | valid |
| Gap-in-group | P02: row2 group 0 sounds [0, 1/2], [3/2, 2] (a gap inside the group) | group span [0, 2] unchanged; valid (AR-1 qualification) | valid |
| Blocked | P10 with N-4 | P05 `blocked` (blocked_by the P04 stage); P07 episode `terminal-not-valid`; no run_id for the blocked stage | non-existence |
`

**Note, not part of the quotation.** Fixture M expects every stage completed and every EdgeCheck passed, on the original machine after P01 through P09 existed. V2 cannot claim that row until real integration. The Blocked fixture is the N-4 scheduling case.

## G.11 decisions used by this design

`
| AR-4 | default finish = the last group end of the **unique** phase-B row; terminal start is a separate column (P04.T.Piece) | **accepted** |
| AR-5 | domain validation uses InputError/`schema`; INFRA-01 is unchanged | **accepted** |
| AR-6 | object identity: replaced by AR-13 | **revised** |
| AR-7 | P10 copies published values only, verified by X.V1–V4 | **accepted** |
| AR-8 | H₁ height samples: deferred until an input contract exists; stays in the mathematical reference | **accepted (deferred)** |
| AR-9 | 03→06 and 04→06 are DATA; 05→06 is VERIFY; reconciled in §§2, 3, 5, 6 | **accepted** |
| AR-10 | a command may run several operations; operation IDs stay distinct | **accepted** |
| AR-11 | registry schemas represent the wire tables; operations enforce domain invariants | **accepted** |
| AR-12 | P02 bundles P01 for `skeleton` (M-A4) only; the fitting does not use P01 | **accepted** |
| AR-13 | source references by (`origin`, document SHA, `source_run`, `source_table`, typed `source_key`); a multi-source `SourceRef` table; X.V1–V4 | **for review** |
| AR-14 | coordinate systems `u`, `nat(L)`, `abs1`, `piece`, `term`, plus count units; fixtures S-1, S-2 | **for review** |
| AR-15 | P03.V6 corrected: the union is uniform ⇔ one block count divides the other (⇔ min = 1 in the coprime case); exhaustive check to 30; N-12 | **for review** |
| S-AR-1 | **the Author's universal tagged-data sorter** is supporting infrastructure INFRA-03 `machine_sorter` (not an eleventh project): rule tables + checker + sorter (§G.4.4); it is built after INFRA-02 is published and before PROJECT-01 1.1.0 | **for review** |
| S-AR-2 | rule tables are the **single source** of every column dictionary; project registry schemas are generated from them (refines AR-11); the §G.5 markdown is checked against them (S.K8) | **for review** |
| S-AR-3 | the rule set is pinned once per tagged document by its SHA-256, so a per-record schema version is not needed (difference from ChatGPT's list); an optional strict tagged-CSV reader for people is deferred | **for review** |
| S-AR-4 | tables whose columns are all key columns are supplied as `row` records (revision 4: a record **kind**, replacing the `@row` tag) | **for review** |
| S-AR-5 | the sorter checks **structure only** (types, units, keys, FKs, presence, conditions, cardinality, the closed S.C catalogue); mathematical invariants stay in each executable's category E; the sorter never invents, corrects, converts or overwrites | **for review** |
| AR-16 | complete request and result bundles for all 21 commands; the P04 terminal_start column; the P06 analysis of every role; the P07 prefix and episode_status; the P08 terminal curve and `not-evaluated`; P09 and P10 complete; P10 scheduling ≠ execution | **for review** |
| S-AR-6 | five record kinds (cell, row, scalar, empty-table, absent); an empty list ≠ an empty table; no nesting below cells | **for review** |
| S-AR-7 | each table appears in at most one field of a bundle, so the destination identity is (table, key) and records carry no field; P01 ChainPair refers to chains by key | **for review** |
| S-AR-8 | `ForeignKeyRule`: whole-tuple foreign keys with presence and scope; `RelationRule`: offset < width made explicit | **for review** |
| S-AR-9 | routing = an **ordered pipeline** (Edge, EdgeStep: start, join, filter, expect, status; EdgeMap) with the outcomes routed, blocked and routing-error; the order fixes when selection, joins, cardinality and mathematical status are checked (revision 5); computations stay in executables (P04 GroupSpan) | **for review** |
| S-AR-11 | **sections and ownership** (the Author): one logical master structure; a section = (rule set, bundle) owned by one executable and job; a section instance = one sealed document; `SectionRule` + SORT step 3a + S.K11; no shared mutable table (§G.4.4.12) | **for review** |
| S-AR-12 | **writer identity from trusted context** (WriterContext: the invocation's component and command, the rule set, the fixture or edge and its stage), never from provenance; SectionWriter rows; output = exactly one job writer (revision 8) | **for review** |
| S-AR-13 | **section store** (S.OP.STORE/LOAD): no-overwrite creation via `os.link`, fail closed; an append-only hash-chained ledger with an optional trusted head anchor; restart verification by SHA-256, not by HMAC; INFRA-02 `publish` unchanged (revision 8) | **for review** |
| S-AR-10 | a hand-written bootstrap schema reads the rule tables; the self-describing meta rule set is a cross-check only | **for review** |
`

**Note, not part of the quotation.** AR-7: PROJECT-10 copies published values only. AR-16 separates scheduling from execution. S-AR-13 is restart verification by SHA-256.

## Final mathematical summary, source named by PROJECT-10

The PROJECT-10 source row names 06 §§3–10 and 13–16. Those sections are the mathematics the integrated report must preserve. The coordinator does not recompute them.

### 06 §3

`
## 3. Part I — Independent fitting and the uniform merger

**Exact fit (Definition).** A boundary set $B$ fits $\Lambda(\varphi,w)$ if $B\subseteq\varphi+w\mathbb Z$.
- **G-fit** uses group boundaries. It is the primary candidate, consistent with Statement 8: individual sounds are not automatically Row 1 boundaries.
- **S-fit** uses sound boundaries. It is a stricter candidate, retained and not prohibited.

**Proposition (02 Prop. 2, Cor. 2.1).** Let $B$ have at least two points. Then $B$ fits some $\Lambda(\varphi,w)$ iff $D(B)\subseteq w\mathbb Z$. If the gaps are commensurable, $D(B)=g\mathbb Z$ and the fitting widths are exactly $g/n$. **Each row therefore has a unique coarsest uniform width $g_r$.**
- Incommensurable gaps give no exact fit.
- One-point sets fit every width.
- Rational data always fit, but $g$ may be musically meaningless (02 Remark 2.4).

**G-fit vs S-fit (02 Prop. 3).** $g^G_r$ is a multiple of $g^S_r$, and the two can differ (CE 3.1).

**Merger (02 Props. 7–9; 05 Prop. 6.1).**
- **M1, common subdivision:** $w_1=\gcd(g_2,g_3,\varphi_2-\varphi_3)$. With a shared boundary this is $\gcd(g_2,g_3)$. Both native systems survive intact inside it.
  - **Existence (F2):** this greatest positive common subdivision exists **only when $g_2$, $g_3$ and $\varphi_2-\varphi_3$ are commensurable**, so that $D(B_2\cup B_3)$ is cyclic. For incommensurable widths or offset differences, no positive common subdivision exists (02 Prop. 7; Fact F1 in 02 §4).
- **M2, common cycle:** the lattices meet iff $\varphi_2-\varphi_3\in g_2\mathbb Z+g_3\mathbb Z$, and then they meet every $\operatorname{lcm}(g_2,g_3)$.
- **Product identity:** $\gcd\cdot\operatorname{lcm}=g_2g_3$.
- **M1 is the coarsest uniform structure containing both rows' boundaries** (02 Prop. 10.1). This is a consequence of the exact-fit definition, not a decree.
- **Different origins** can share a subdivision ($\tfrac12$) and yet never share a column line: $B_2=\{0,4,8\}$, $B_3=\{\tfrac12,\tfrac72,\tfrac{13}2\}$.

**Row 1 (02 Def. 14; 02a K4–K5).** Row 1 receives $\Lambda_1=\Lambda(\varphi_1,w_1)$ and covers the piece. Coverage is not occupancy (sound in every column). Under M1, the finish line $t^\ast=b_3$ lies on $\Lambda_1$. This is **conditional** on that formalization of Statement 32.

**Approximate fit (02 §4.2).** It is ill-posed without extra conditions. Small widths always fit (CE 4.2a), and a short span lets every width fit (CE 4.2b). This is an open problem.

`

### 06 §4

`
## 4. Part I — Terminal trajectories: polygon and staircase

A **low-to-high trajectory** is $y_0=0\le y_1\le\dots\le y_{N}=1$ with $N=N_1$. It is **affine** if $\Delta^2y_k=y_{k+1}-2y_k+y_{k-1}=0$ for $1\le k\le N-1$. It is **convex** if $\Delta^2y_k\ge0$. Convexity alone does not imply increase. "Curved" means **non-affine**.

**Height models.**
- $H_1$: an external height $h$, not identified with pitch.
- $H_2$: a row-level height with $J$ transitions using $c_1,\dots,c_J$ columns. This has two representations:

| Representation | Construction | Affine exactly when |
|---|---|---|
| **Polygon** | linear interpolation between the knots $(C_j,j/J)$ | all $c_j$ equal (02 Prop. 13) |
| **Staircase** | constant during each transition, then a jump | **samples** affine iff all $c_j=1$; the continuous staircase is never affine (02a K6a; 03a L1) |

*I guess:* the staircase is closer to the literal movement in Statement 5, and the polygon is closer to the 2D graph in Statement 30. Both are kept.

**Results.**
- **For the polygon, the grid does not create the shape.** Refining $w_1$ multiplies every $c_j$ by $n$, and the polygon's shape class is unchanged (02 Prop. 14). Under $H_1$, sampling an unchanged underlying trajectory more finely preserves affine and strictly convex classes (02 Prop. 12). **This invariance does not hold for staircase samples (F1):** $(1,1)$ has affine staircase samples, but its refinement $(2,2)$ does not. This does not contradict the polygon result.
- **A convex trajectory has at least as many low samples as the line.** Equality is possible (02 Prop. 15, CE 15.2). Counting *whole* columns as low needs interpolation or monotonicity (02a K7).
- **One column cannot display curvature.** Two points are always collinear. This is a limit on observation, not proof of straightness (02 Prop. 16).
- **The M2 width cannot in general count the transitions** of an ending formed from the rows' groups (02 Prop. 17).
- **Scale invariance under $t\mapsto\lambda t+c$**, applied to the whole structure and to $h$: the counts and shape classes are invariant. Absolute widths can be compared numerically; the README only says no common width is *imposed* (02a K8).

`

### 06 §5

`
## 5. Part II — Divisibility, primes, coprime pairs

**Equal partitions and linear endings (03 §4–5; 03a L3).**
- The equal regroupings of $N$ columns correspond to the divisors of $N$, so there are $\tau(N)$ of them.
- The affine polygon structures are $(J,c)$ with $Jc=N$, also $\tau(N)$ of them. All trace **one** normalized line, so $\tau$ counts internal divisions, not shapes.

**Primes.** For $N\ge2$: $N$ is prime $\iff$ there are exactly two equal regroupings $\iff$ exactly two affine structures, $(1,p)$ and $(p,1)$. *I guess this is the exact form of Statement 32's "divided by nothing but 1 and itself".* $N=1$ is neither prime nor composite.

**Forced non-affinity.** A linear polygon needs $J\mid N_1$. If $N_1=p$ is prime and $1<J<p$, the ending is non-affine (03 Prop. 5.3).

**Shape counts** among the $2^{N-1}$ compositions:
- convex: $p(N)$;
- concave: $p(N)$;
- affine: $\tau(N)$;
- mixed: $2^{N-1}-2p(N)+\tau(N)$. The first mixed case is $(1,2,1)$, at $N=4$.

**gcd and lcm.**
- **Bézout:** $\gcd=ag_2+bg_3$ for some integers $a,b$. *I guess* this is an analogy for Statement 12's "row addition".
- **Exponents:** M1 takes the minimum exponent of each prime and M2 the maximum.
- **A reduced ratio is always coprime.** That is not evidence of anything special, though the ratio still records relative size (03a L5).
- **Coprimality depends on the unit chosen** (03 Prop. 7.2).

**Row pairs (03 Prop. 8.2–8.3).** In Row 1 units with a shared boundary, $m'=g_2/w_1$ and $n'=g_3/w_1$ are coprime and $\ell=m'n'$. There are $B(\ell)=2^{\omega(\ell)}$ such ordered pairs: each prime power of $\ell$ goes wholly to one row.

**Square factors (03a B1–B3; 04a M11).** Write $A(N)=\tau(N)$.
- $B(N)\le A(N)$, with equality **iff $N$ is squarefree**.
- **Bijection:** $(a,b)\mapsto(d,u,v)$ with $d=\gcd(a,b)$ and $a=du$, $b=dv$, $\gcd(u,v)=1$, $N=d^2uv$. Hence $A(N)=\sum_{d^2\mid N}B(N/d^2)$.

**Scope.** Comparing $A$ and $B$ at the same $N$ does not assume that a piece's $N_1$ equals its $\ell$.
`

### 06 §6

`
## 6. Part II — Zeta identities, with domains

| Identity | Counts | Valid for |
|---|---|---|
| $\zeta(s)=\sum n^{-s}=\prod_p(1-p^{-s})^{-1}$ | (Euler product) | $\operatorname{Re}s>1$ |
| $\sum_{N\ge1}\tau(N)N^{-s}=\zeta(s)^2$ | affine endings | $\operatorname{Re}s>1$ |
| $\sum_{N\ge2}(\tau(N)-2)N^{-s}=(\zeta(s)-1)^2$ | affine endings with $J,c\ge2$; coefficient $0$ iff $N$ prime | $\operatorname{Re}s>1$ |
| $\sum_{N\ge1}2^{\omega(N)}N^{-s}=\zeta(s)^2/\zeta(2s)$ | coprime row pairs | $\operatorname{Re}s>1$ |
| $\sum_{N\ge1}\mu(N)^2N^{-s}=\zeta(s)/\zeta(2s)$ | squarefree $N$, where $A=B$ | $\operatorname{Re}s>1$ |
| density of coprime pairs $=$ density of squarefree integers $=1/\zeta(2)=6/\pi^2$ | — | natural density |
| $\sum_{N\le x}\tau(N)=x\ln x+(2\gamma-1)x+O(\sqrt x)$ | linear endings up to $x$ | Dirichlet (1849) |

The series converge only for $\operatorname{Re}s>1$. Statements about zeros concern the **meromorphic continuations** of the right-hand sides. Zeros pass to a counting series only through a specific identity, with possible cancellations or poles checked (03a L7–L8).

`

### 06 §7

`
## 7. Part III — Journeys, episodes, outcomes

**Story space and paths.** A directed graph $(S,\to)$. **All** finite paths, including the length-0 identity paths, form the **free category** under compatible concatenation. **The loops at each fixed state form a monoid under compatible concatenation** (F3; 04a M3; 05a P4).

**Main journey $\gamma$.** A path whose last state is the **first arrival** in the goal set $B$. This is stronger than "the final state lies in $B$". The steps of $\gamma$ carry phase A (Row 2), then phase B (Row 3). First-arrival journeys are **not closed** under concatenation.

**Terminal journey $\eta$.** A low-to-high path through the levels of $H_2$, occupying $[t^\ast,t^\ast+N_1w_1]$ and starting when $\gamma$ arrives.

**Episode $E=(\gamma,\eta)$.** In the sequential A-then-B model with the common unit $w_1$, its skeleton is a chain of $n_2+n_3+N_1$ units with distinguished cuts at $n_2$ and at the finish line (05a P7). **No relation between $N_1$ and $n_2+n_3$ is forced** within the arithmetic model (04a M9).

**Addition.** A contribution $v(\mathrm A)+v(\mathrm B)$ takes values in a commutative monoid: a count, a duration, a progress or a distance. In metric terms, $d(a,b)=d(a,M)+d(M,b)$ means the chain $a,M,b$ is shortest. A continuous geodesic through $M$ follows only in a geodesic space (04a M2).

**$1+1=2$ vs the Boolean.** "$1+1=2$" is true in every story, so it cannot be the outcome (04 Prop. 5.2).

**Outcomes.** There are three: incomplete; or completed with $\beta$ = success; or completed with $\beta$ = disappointment. Statement 25 has a sad ending still reach Point B.

**Proposition 6.1′ (04a M4).** Among completed episodes, all four combinations of $\beta$ and affine/non-affine terminal shape are admissible. **Neither forces the other.**

**Race (04a M5).** Each counterexample is about main-journey progress:
- R2 runs at constant speed $\tfrac12$ and loses: linear progress.
- R3, with $p=(t/0.9)^2$, finishes at $0.9<1$ and wins: convex progress.

These refute rules tied to the progress curve. They do not refute a separately defined rule about $\eta$.

**Uniform progression vs training (04a M6).**
- Uniform ($c_j$ all equal) $\iff$ affine polygon.
- A training match ($c_j=c^\ast$) implies affine, but not conversely: $(3,3,3)$ with $c^\ast=2$ is affine and does not match.
- With $N_1=Jc^\ast$ fixed, affine $\iff$ training match.

These are the **two conditional versions** of Statement 26. In general, Statement 26 does not hold.

**Equal episodes and turn-taking.**
- For fixed $K$, an equal division of $N\ge1$ steps into $K$ episodes exists iff $K\mid N$, and it is unique. There are $\tau(N)$ in total.
- Periods $m,n$ from a common origin start together every $\operatorname{lcm}(m,n)$. Alternation, non-overlap and conversational meaning are **not** implied (04a M7–M8).

**Catalogue logic (Statement 31, logic only; 05 §11; 05a P5).**
- Shared properties $I(C)$ and valid implications $\mathrm{Imp}(C)$, between attribute *sets*, are both antitone in $C$.
- An implication can be valid with neither side universal.
- Vacuous validity occurs when no item has the premise.
- Negative properties are represented as complementary attributes.
- Armstrong's rules are sound.
- **Validity in $C$ means consistency with that catalogue, not universal truth.**

`

### 06 §8

`
## 8. Part IV — The common language

**The unit chain** $[N]$ with a cut set $K$ is read as columns (music), units of $1$ (arithmetic) or steps (story).

**Order convention:** cut sets are ordered by inclusion, so more cuts means finer.

| Correspondence | Kind |
|---|---|
| Cut sets $K$ ↔ compositions of $N$ ↔ subsets of $\{1,\dots,N-1\}$; there are $2^{N-1}$ | **Bijection** |
| Equal partitions ↔ $D(N)$ | **Bijection**: an order *anti*-isomorphism by block length, an isomorphism by block count (05a P2) |
| Affine polygon endings ↔ $D(N)$ | **Bijection** |
| $N$ prime ⟺ exactly two of each of the above | **Equivalence** |
| Coprime pairs with product $\ell$ ↔ subsets of the primes of $\ell$ | **Bijection** |
| Factor pairs ↔ (square factor, coprime pair) | **Bijection** |
| Episode ↔ chain with two distinguished cuts (sequential model) | **Definition** |
| "$1+1=2$" ↔ the prime $2$, $D(2)=\{1,2\}$ | **Analogy** only |

**Theorem (05 Prop. 6.1): the two joins.** On $[\ell]$ with rows of block lengths $m',n'$:

| Operation | Ordered set | Result for $(4,3)$ on $[12]$ |
|---|---|---|
| Historical **boundary union** | join among *all* partitions, $K_{m'}\cup K_{n'}$ | $[3,1,2,2,1,3]$, unequal |
| **M1** | join among *equal* partitions, $K_{\gcd}$ | width $\gcd=1$ |
| **M2** | meet, $K_{m'}\cap K_{n'}=\varnothing$ | one block, $\operatorname{lcm}=12$ |

**This is why the original project's boundary merger never gave uniform columns.** It solved the right problem in the wrong ordered set. Statement 29's demand for uniform columns is exactly the choice of the equal-partition order.

`

### 06 §9

`
## 9. What the correspondences forget

The maps to the unit chain are many-to-one (05 Prop. 13.1).

**Preserved:** the number of units, the order of blocks, block lengths, equality of blocks, refinement and divisibility, and the counts.

**Forgotten:**
- actual durations ($w_1$, $u$, milliseconds) and step durations;
- sound identity and attributes;
- height values;
- which rows existed, their offsets, and whether fitting was G-fit or S-fit;
- story states, the graph and the goal;
- valence, emotion and meaning.

*The skeleton says how things divide, not what they are.*

`

### 06 §10

`
## 10. Proven results (under stated assumptions)

| Area | Results |
|---|---|
| Fitting | 02 Props 1–3, 4.1 (declared period; fundamental period under 03a L2), 5.2 |
| Merger | 02 Props 7–9, 10.1; 05 Prop 6.1 |
| Row 1 | 02 Prop 11 (conditional, 02a K5) |
| Trajectories | 02 Props 12–18; 02a 13S |
| Number theory | 03 Props 4.1, 5.1–5.4, 7.1–7.2, 8.2–8.3; Identities 11.2–11.3; 03a B1–B3; 04a M11 |
| Stories | 04 Props 1.5 (conditional), 5.2, 7.2, 9.1, 9.3, 10.1, 11.2; 04a M2, M4 (6.1′), M6 (8.4′) |
| Common language | 05 Bijections 2.1, 3.1, 4.1, 6.2, 7.1; Props 3.3 (with 05a P2), 5.1, 6.1, 11.2, 13.1 |

`

### 06 §§13–16

`
## 13. Formalization versus empirical validation

- **What this study did:** it supplied precise mathematical meanings for the Author's ideas, proved what follows from them, and found where they fail (counterexamples) and under what conditions they hold (conditional theorems).
- **What it did not do:** test any claim about real music, listeners, emotions or stories. Whether "modern" music produces non-affine endings, whether breath sets group lengths, and whether sad endings are curved all remain **untested hypotheses**. The mathematics now states exactly what such a test would have to measure.
- **"23 formalized" ≠ "23 proven hypotheses."**

---

## 14. The Riemann hypothesis

**Statement (Riemann, 1859; unproven).** Every non-trivial zero of the continued $\zeta$ has real part $\tfrac12$. Equivalently (von Koch, 1901), $\pi(x)=\operatorname{Li}(x)+O(\sqrt x\log x)$, a bound on **the error made when $\operatorname{Li}(x)$ approximates the number of primes**.

**What the study established:**
- divisibility relations (prime $N_1$ ↔ exactly two affine structures);
- coprime and square-factor bijections;
- the density $6/\pi^2$;
- exact Dirichlet-series identities on $\operatorname{Re}s>1$.

**What it did not establish:** any constraint on the non-trivial zeros. RH can be **restated** in the model's words, for example "column counts with exactly two affine endings number $\operatorname{Li}(x)+O(\sqrt x\log x)$". That is possible only because those counts *are* the divisor function, so it is a **relabelling of known equivalent forms**, with no new method or evidence.

**Conclusion: no new result concerning the Riemann hypothesis has been established.**

---

## 15. Open problems (mathematical)

1. **Approximate fitting:** which extra conditions make a coarsest approximate width well defined (02 §4.2)?
2. **"Style or feeling" (Statements 3, 14):** what formal invariant could express it?
3. **$H_1$ vs $H_2$, polygon vs staircase:** which best formalizes "high"? They give different prime–linearity behaviour.
4. **The restatement problem:** is there a natural musical counting function whose Dirichlet series is not elementarily built from $\zeta$ (03 §13)?

## 16. Final qualifications from ChatGPT's publication review

These also amend the detailed documents.

| # | Qualification | Amends |
|---|---|---|
| F1 | Refinement invariance of shape holds for the polygon (and for unchanged underlying $H_1$ trajectories), not for staircase samples. Counterexample: $(1,1)\to(2,2)$. | 02 Prop. 14 scope; 06 §4 |
| F2 | The M1 merger exists only under commensurability of $g_2$, $g_3$ and $\varphi_2-\varphi_3$ | 06 §3; restates 02 Prop. 7 |
| F3 | "The loops at each fixed state form a monoid." No exclusivity claim is made. | 04a M3; 06 §7 |

*End of the final summary. The original music machine remains stopped. Any future implementation would be a separate decision and a separate project.*
`
