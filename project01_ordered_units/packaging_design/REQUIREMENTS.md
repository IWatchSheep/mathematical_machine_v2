# PROJECT-01 executable packaging requirements

**Status: Assignment 24 amended packaging design, Author-accepted.** On 2026-12-23 the Author accepted the amended packaging design, including ChatGPT's five decision resolutions and ED-23R-1 through ED-23R-4, and authorized Assignment 24. This file states the packaging contract. It does not authorize packaging-tool installation, a build, an executable, a source-checkpoint commit, a push, coordinator integration, PROJECT-02, or §F.8.

The accepted mathematical core remains [`../core.py`](../core.py). The accepted library wrapper remains [`../wrapper.py`](../wrapper.py). The accepted source command-line adapter remains [`../cli.py`](../cli.py). The Author-approved integration design remains [`../integration_design/`](../integration_design/). The Author-approved command-line design remains [`../cli_design/`](../cli_design/). Those bytes are not rewritten. ChatGPT's independent flowchart and consistency review are adopted in [`FLOWCHART.md`](FLOWCHART.md) and [`CONSISTENCY.md`](CONSISTENCY.md). The original Assignment 23 design is preserved in [`previous/assignment-23/`](previous/assignment-23/).

Source command-line acceptance is not packaged-artifact acceptance. Historical PROJECT-01 CLI and executable `1.1.0` is history of the original machine. It is not a V2 identity. A passing test is not a proof.

## 1. Scope

**Engineering decision ED-23-1.** The packaging design lives in `project01_ordered_units/packaging_design/`. Frozen source, accepted designs, pin data, witnesses, published infrastructure, and the accepted coordinator stay unchanged. A later packaging stage, if authorized, uses the reviewed recipe and lock. It does not edit `core.py`, `wrapper.py`, `cli.py`, or the accepted runner.

This assignment registers the accepted design, writes the reviewable recipe and lock as text, and prepares an isolated source-checkpoint proposal. It does not install PyInstaller, create `build/` contents, write `dist/`, or produce a manifest of a real artifact.

The intended artifact target is Windows. A Linux or WSL source success is not Windows executable acceptance (E-F.3). No other operating-system artifact is proposed.

The first real coordinator invocation remains `P01.count`. T01 remains `not-run` / `not-integrated`. I-20 remains pending. PROJECT-02 waits for real PROJECT-01 integration acceptance.

## 2. Versions and identity

**Governing requirement (F.2.5; E-A.4; E-E.5; accepted wrapper).** The V2 interface version and artifact version already encoded by the accepted wrapper are `1.0.0`. Result provenance producer is `P01`. Those spellings are retained.

**Engineering decision ED-23-2, retained from ED-19-4.** Historical `1.1.0` is not adopted. An incompatible version change needs a separate reviewed design. The accepted runner `_VER` admits `1.0.0`. The later call record uses component `P01`, interface version `1.0.0`, and artifact version `1.0.0`.

**Engineering decision ED-23-3.** The artifact folder name is `project01_v1.0.0`. The Windows executable relative path is `project01.exe`. The accepted runner `executable_path` is that relative path inside the artifact folder. The runner API is not changed.

**Approved decision OD-23-3.** Manifest bundled pairs are `machine_exchange` `1.0.0`, `machine_runner` `1.0.0`, and `machine_sorter` `1.0.0`. Those pairs are explicit V2 packaging labels for the accepted package `INTERFACE_VERSION` `"1"`. They do not revise the packages' public interfaces, version constants, or wire format. PROJECT-01 itself is the called component `P01` at interface and artifact `1.0.0`. Accepted commits and file digests stay in evidence.

## 3. Source checkpoint before any build

**Governing requirement (E-A.1; E-A.4).** The executable is built from an accepted source checkpoint. The manifest records the actual source commit.

**Current fact.** Published HEAD `07d22b437ecfb104957cde2c5c331576dacc2d12` does not contain the accepted wrapper, the accepted CLI, the integration-design data, or this packaging design. That HEAD is not the source of the new CLI. This assignment does not commit or push.

**Engineering decision ED-23-4.** A later, separately authorized immutable source commit must contain the accepted bytes before any build. The candidate inventory, working-tree digests, proposed LF blob digests, and isolated tree identity are [`SOURCE_CHECKPOINT_PROPOSAL.md`](SOURCE_CHECKPOINT_PROPOSAL.md). `.gitattributes` stores text as LF. A working-tree byte string and its blob differ only when each CRLF is reduced to LF. The build uses the committed checkpoint, not an uncommitted working tree.

**Approved decision OD-23-2.** `source_commit` is the 64 lowercase hex SHA-256 of the uncompressed native SHA-1 Git commit object's exact bytes: ASCII `commit `, the decimal byte length of the payload, a NUL byte, and the raw commit payload. SHA-1 of those same bytes must equal the actual Git commit ID. Both values are recorded in evidence, with the tree and the mapping to accepted source identities. The field is an object fingerprint by this engineering decision. It is not a native Git SHA-256 repository object ID and not a padded SHA-1. The native payload is recovered without text re-encoding or newline changes. The accepted runner only checks the 64-hex format. Evidence independently verifies source identity. The independent example using current archived commit `07d22b437ecfb104957cde2c5c331576dacc2d12` is `6086ca6e19ce25ffe0394beb52020df274abd74e70c599da171f13ff653b5b50`. That example is not the future CLI checkpoint.

**Engineering decision ED-23R-3.** The source checkpoint contains the reviewed deterministic recipe and lock, the exact expected inventory, the accepted wrapper, CLI, pin and witness data, acceptance registration, and retained Assignment 23 design copies. `review/`, zip archives, `build/`, `dist/`, private paths, and raw `.git` stay out. A recipe is not excluded because `*.spec` is ignored. The tracked recipe is [`BUILD_RECIPE.md`](BUILD_RECIPE.md). The tracked lock is [`packaging-lock.txt`](packaging-lock.txt).

## 4. Build environment and tool

**Governing requirement (E-14; E-A.1).** PyInstaller is the approved packaging tool. It is a build-time dependency only, in a separate build environment with a pinned version. Antivirus and other protections are never disabled.

**Engineering decision ED-23-5.** The planned pin, verified from current official documentation on 2026-12-23 and not installed in this assignment, is:

| Item | Planned identity |
|---|---|
| Interpreter | Windows x64 standard CPython 3.15.2, non-freethreaded, `Py_GIL_DISABLED` 0 |
| PyInstaller | 6.22.3, released 2026-09-12 |
| Official manual | PyInstaller 6.22.3 documentation; Python 3.8 and newer |
| PyPI `requires_python` | `<3.16,>=3.8` |
| Windows win_amd64 wheel SHA-256 | `500bd58c7bf7e584a8435adccbd763a0b918d5c12b08d74ff50fd79b2915458b` |
| Source distribution SHA-256 | `05eb2f5615503e72939a7224d68b4aff572c6b0438ee4a17d0a4b481f399362d` |

Documented support is not a guarantee for this exact interpreter. The first authorized build is the real test. The unreleased changelog dated 2026-12-23 records a Windows Python 3.15 `python3t.dll` collection fix related to abi3t-compatible extensions. That unreleased tree is not pinned. The later build gate re-reads the then-current official release notes before installation.

**Engineering decision ED-23R-1.** The later install is wheel-only and hash-locked: `--only-binary=:all:` and `--require-hashes`. The complete Windows CPython 3.15.2 default closure is the seven wheels in [`packaging-lock.txt`](packaging-lock.txt). A source distribution is documentation. It is not an allowed fallback. The later build gate rechecks every lock hash and transitive dependency. Current planned versions are not an installed environment. This assignment does not upgrade or install.

The project virtual environment stays the source-test environment. The packaging environment is a separate later environment. This assignment does not create it.

Official references read on 2026-12-23:

- https://pyinstaller.org/en/v6.22.3/usage.html
- https://pyinstaller.org/en/v6.22.3/runtime-information.html
- https://pyinstaller.org/en/v6.22.3/index.html
- https://pypi.org/project/pyinstaller/6.22.3/

## 5. Entry point, bundling, and frozen pins

**Governing requirement (E-A.1; accepted CLI).** The later artifact uses the accepted CLI. A second CLI is not written. Source is reused by import. Only packaging bundles the imported packages.

**Engineering decision ED-23-6.** The planned entry script is the accepted `project01_ordered_units/cli.py`. The frozen program keeps the accepted five-token argv contract after the executable. The child still writes `output.json.partial` and does not publish `output.json`.

The accepted CLI loads pins from:

```
PIN_DIR = Path(__file__).resolve().parent / "integration_design" / "data"
```

It does not load pins from the working directory or from an external source tree. `_read_trusted_file` resolves the operating-system path, converts `\` to `/` only for that resolved spelling, and requires `lexical_absolute`.

**Engineering decision ED-23-7 and approved decision OD-23-4.** Official PyInstaller 6.22.3 runtime documentation states that, for a one-folder bundle, `sys._MEIPASS` is the `_internal` folder, and that the bundled `__main__.__file__` is the absolute path of the entry script inside that bundle folder. If the later build uses `cli.py` as the entry script, the documented frozen `__file__` is `_internal/cli.py`, so the accepted `PIN_DIR` expression resolves to `_internal/integration_design/data`. This assignment approves that plan. It does not observe executable behavior. The later build verifies native Windows file access against the actual frozen artifact with the source checkout unavailable, `PYTHONPATH` unset, no ambient Python, and the eight files at `_internal/integration_design/data`. A diagnostic build or tracing may establish internal path behavior. It is not a substitute for acceptance of the final bytes. The frozen CLI is not changed to print debug output. If real pin resolution fails, work stops for review. This design does not edit `cli.py`.

**Engineering decision ED-23R-1, resource inclusion.** The later build uses eight explicit `--add-data` file entries only: the four `p01.nX.rules.json` files and the four `.architecture.json` files. Each argument is quoted as `SOURCE:integration_design/data`. Directory inclusion of other JSON, CSV, or witness material is not used. The accepted entry remains `cli.py`. The name remains `project01`.

The eight required frozen pin files, with accepted SHA-256 identities, are:

| File | SHA-256 |
|---|---|
| `p01.n1.rules.json` | `4ed8728253e2d95d960529ff6ec9609eef6b6a10b4fa34c7314fa95b5622c0a5` |
| `p01.n1.architecture.json` | `6311cb60b8ecfba1e202396ece63488d59e986d766d2847ef0890e704db8e4a0` |
| `p01.n4.rules.json` | `2b7ee82c12ffc1289688604322a89a351a590a1f0d282ee4a17fd5838d4e88f4` |
| `p01.n4.architecture.json` | `178e905e1bc63ca574950f48d5a4ad62d483d98ffc3a83969c227896b66e163b` |
| `p01.n6.rules.json` | `6421f9f09db02abd8263fbbbea59bb6f154723a800bf65a2d80c72af75b081ee` |
| `p01.n6.architecture.json` | `8106058f0463d4ee508afd5445529140019f4e4388bf6dbfe0a07679efefb1bb` |
| `p01.n12.rules.json` | `1873cb80940eb3e2cc09172bb66c32c2af65c6ff164a94df8bc1df5e0c1cb385` |
| `p01.n12.architecture.json` | `ae2852ce4854f695b8c2aa1612cb7122fe078fb48efb43f2e12dc3ae93142226` |

The later artifact also bundles its own Python and frozen copies of the accepted packages the CLI actually imports: `project01_ordered_units` (`core.py` and `wrapper.py`), `machine_exchange`, `machine_runner`, and `machine_sorter`. Tests, design documents, and witness files are not runtime pin sources.

## 6. Folder form, staging, and rebuilds

**Governing requirement (E-A.2; E-A.3; E-A.5a; E-G.2; E-G.3; E-20).** New builds go to ignored staging. An accepted version directory is never overwritten. A rebuilt executable is a new candidate, even from unchanged source. Folder packaging is preferred. Historical onefile evidence is not V2 acceptance.

**Engineering decision ED-23-8.** The V2 candidate form is `--onedir` with the default `_internal` contents directory. Staging uses ignored `build/`. Accepted `dist/` paths are not written in a build stage. `.gitignore` already ignores `build/`, `dist/`, and `*.spec`.

**Approved decision OD-23-1.** V2 uses onedir only. A new comparative onefile trial is waived on the historical E-G.3 comparison already performed for old PROJECT-01. That waiver is not a claim about V2 onefile behavior or acceptance. The V2 folder candidate must prove its own Windows runtime and timeout/cleanup behavior.

**Engineering decision ED-23R-1, staging.** The later build uses a unique unused staging root and an explicit no-existing-target check. `--noconfirm` is not used to overwrite a candidate or an accepted artifact. The onedir folder `project01` is moved or renamed to `project01_v1.0.0` only through the planned new candidate or accepted layout, and identity is verified. The executable stays `project01.exe`. The exact Windows PowerShell argument vector is [`BUILD_RECIPE.md`](BUILD_RECIPE.md).

Process isolation is preserved. A later timeout test must not leave a surviving child as an accepted outcome. Antivirus is never disabled.

## 7. Layout

**Governing requirement (E-A.2), reconciled with V2 versions.** Historical layout used `v1.1.0`. V2 uses `v1.0.0`.

Later accepted layout, after a separately authorized acceptance and move:

```
build/                                   staging, disposable
dist/project01/v1.0.0/project01_v1.0.0/  accepted folder artifact
dist/project01/v1.0.0/manifest.json      sibling manifest, outside the artifact folder
```

The sibling manifest is not a row in its own file list. The runner does not search for an executable by name (E-E.1). Placement at a new unused `dist/` path requires separate authorization after artifact acceptance.

## 8. Manifest contract

**Governing requirement (E-A.4; E-E.1; E-E.2; E-E.7; accepted INFRA-02 §7).** The later manifest is canonical UTF-8 JSON, at most 1,048,576 bytes, sorted keys, no insignificant whitespace, no unknown fields. The accepted `_parse_manifest` requires exactly these keys:

`artifact_version`, `build_recipe`, `bundled`, `component`, `files`, `interface_version`, `packaging_tool_version`, `python_version`, `source_commit`, `verification_results`.

Each file row is exactly `path`, `size`, and `sha256`. Inventory order is lexicographic by the relative `/` path. Paths are unique. Every file in the artifact folder is listed. Links, hard links, reparse points, special files, and case collisions are refused. The runner hashes the sibling manifest and verifies the complete folder against the call identity.

**Engineering decision ED-23-9.** Planned field values:

| Field | Planned value |
|---|---|
| `component` | `P01` |
| `interface_version` | `1.0.0` |
| `artifact_version` | `1.0.0` |
| `python_version` | `3.15.2` |
| `packaging_tool_version` | `6.22.3` |
| `build_recipe` | the exact later authorized command from [`BUILD_RECIPE.md`](BUILD_RECIPE.md) |
| `bundled` | `machine_exchange` `1.0.0`, `machine_runner` `1.0.0`, `machine_sorter` `1.0.0` |
| `files` | complete folder inventory |
| `source_commit` | approved 64-hex object fingerprint from OD-23-2 |
| `verification_results` | candidate inventory during tests; later finalized with actual completed outcomes |

**Approved decision OD-23-5.** Native direct and runner tests use the candidate manifest digest. After those tests, `verification_results` is finalized with the actual relevant completed test outcomes and references, not only a planned inventory. The candidate digest and the final digest are both recorded and preserved. The unchanged complete folder is verified under the final digest. Manifest-dependent positive runner checks are rerun with fresh call and ledger records. Earlier seals are not reused. Later backup, restore, and final verification evidence stay outside the immutable manifest. If final qualification fails, the candidate is rejected. A trusted manifest is not rewritten.

The call manifest pins the sibling digest. `Runner.verify_artifact` remains the accepted check. This assignment does not call `Runner.execute` on a real artifact.

## 9. Later verification gates

**Governing requirement (E-F.1; E-F.2; E-F.3; E-A.5; §B).** Source tests and actual frozen-artifact tests stay separate. Full artifact acceptance requires two independently verified backup copies and a restore test. The Author chooses private backup locations after the artifact exists. Private paths are not written into tracked files. Permanent historical backups stay untouched.

**Engineering decision ED-23R-4.** Source CLI acceptance is not real artifact acceptance. Full frozen-artifact acceptance requires actual Windows runner verification, promotion, and timeout cleanup, two independent copies and restoration, and separately authorized unused `dist/` placement. Tests that alter candidates use disposable copies. Real coordinator binding and integration tests remain later.

The planned later tests, commands, and expected results are in [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md). They are not run in this assignment, because no artifact exists.

## 10. What this assignment does not do

No packaging-tool installation, no executable, no `dist/` write, no source publication, no coordinator change, no I-20, no PROJECT-02, and no §F.8. A passing source test is not a proof and is not executable acceptance.
