# PROJECT-01 executable packaging requirements

**Status: Assignment 23 design only.** On 2026-12-23 the Author accepted the PROJECT-01 source command-line adapter and authorized Assignment 23, the PROJECT-01 executable packaging design. This file states the later packaging contract. It does not authorize packaging-tool installation, a build, an executable, a source-checkpoint commit, a push, coordinator integration, PROJECT-02, or §F.8.

The accepted mathematical core remains [`../core.py`](../core.py). The accepted library wrapper remains [`../wrapper.py`](../wrapper.py). The accepted source command-line adapter remains [`../cli.py`](../cli.py). The Author-approved integration design remains [`../integration_design/`](../integration_design/). The Author-approved command-line design remains [`../cli_design/`](../cli_design/). Those bytes are not rewritten. ChatGPT's independent flowchart and consistency review of this package are left for ChatGPT. `FLOWCHART.md` and `CONSISTENCY.md` are absent from this folder.

Source command-line acceptance is not packaged-artifact acceptance. Historical PROJECT-01 CLI and executable `1.1.0` is history of the original machine. It is not a V2 identity.

## 1. Scope

**Engineering decision ED-23-1.** The packaging design lives in `project01_ordered_units/packaging_design/`. Frozen source, accepted designs, pin data, witnesses, published infrastructure, and the accepted coordinator stay unchanged. A later packaging stage, if authorized, adds a build recipe and a candidate artifact. It does not edit `core.py`, `wrapper.py`, `cli.py`, or the accepted runner.

This assignment writes the design package only. It does not install PyInstaller, create `build/` contents, write `dist/`, or produce a manifest of a real artifact.

The intended artifact target is Windows. A Linux or WSL source success is not Windows executable acceptance (E-F.3). No other operating-system artifact is proposed.

The first real coordinator invocation remains `P01.count`. T01 remains `not-run` / `not-integrated`. I-20 remains pending. PROJECT-02 waits for real PROJECT-01 integration acceptance.

## 2. Versions and identity

**Governing requirement (F.2.5; E-A.4; E-E.5; accepted wrapper).** The V2 interface version and artifact version already encoded by the accepted wrapper are `1.0.0`. Result provenance producer is `P01`. Those spellings are retained.

**Engineering decision ED-23-2, retained from ED-19-4.** Historical `1.1.0` is not adopted. An incompatible version change needs a separate reviewed design. The accepted runner `_VER` admits `1.0.0`. The later call record uses component `P01`, interface version `1.0.0`, and artifact version `1.0.0`.

**Engineering decision ED-23-3.** The artifact folder name is `project01_v1.0.0`. The Windows executable relative path is `project01.exe`. The accepted runner `executable_path` is that relative path inside the artifact folder. The runner API is not changed.

## 3. Source checkpoint before any build

**Governing requirement (E-A.1; E-A.4).** The executable is built from an accepted source checkpoint. The manifest records the actual source commit.

**Current fact.** Published HEAD `07d22b437ecfb104957cde2c5c331576dacc2d12` does not contain the accepted wrapper, the accepted CLI, the integration-design data, or this packaging design. That HEAD is not the source of the new CLI. This assignment does not commit or push.

**Engineering decision ED-23-4.** A later, separately authorized immutable source commit must contain the accepted bytes before any build. The candidate inventory is [`SOURCE_CHECKPOINT_PROPOSAL.md`](SOURCE_CHECKPOINT_PROPOSAL.md). Exact LF and CRLF identities are handled as previous publication proposals: `.gitattributes` stores text as LF; a working-tree byte string and its blob differ only when each CRLF is reduced to LF. The build uses the committed checkpoint, not an uncommitted working tree.

## 4. Build environment and tool

**Governing requirement (E-14; E-A.1).** PyInstaller is the approved packaging tool. It is a build-time dependency only, in a separate build environment with a pinned version. Antivirus and other protections are never disabled.

**Engineering decision ED-23-5.** The planned pin, verified from current official documentation on 2026-12-23 and not installed in this assignment, is:

| Item | Planned identity |
|---|---|
| Interpreter | Windows CPython 3.15.2, the project interpreter |
| PyInstaller | 6.22.3, released 2026-09-12 |
| Official manual | PyInstaller 6.22.3 documentation; Python 3.8 and newer |
| PyPI `requires_python` | `<3.16,>=3.8` |
| Windows win_amd64 wheel SHA-256 | `500bd58c7bf7e584a8435adccbd763a0b918d5c12b08d74ff50fd79b2915458b` |
| Source distribution SHA-256 | `05eb2f5615503e72939a7224d68b4aff572c6b0438ee4a17d0a4b481f399362d` |

Documented support is not a guarantee for this exact interpreter. The first authorized build is the real test. The unreleased changelog dated 2026-12-23 records a Windows Python 3.15 `python3t.dll` collection fix. That unreleased tree is not pinned. The later build gate re-reads the then-current official release notes before installation.

The planned hash lock, including PyInstaller's Windows build-time dependencies, is recorded in [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md). Installation waits for a later authorization.

The project virtual environment stays the source-test environment. The packaging environment is a separate later environment. This assignment does not create it.

## 5. Entry point, bundling, and frozen pins

**Governing requirement (E-A.1; accepted CLI).** The later artifact uses the accepted CLI. A second CLI is not written. Source is reused by import. Only packaging bundles the imported packages.

**Engineering decision ED-23-6.** The planned entry script is the accepted `project01_ordered_units/cli.py`. The frozen program keeps the accepted five-token argv contract after the executable. The child still writes `output.json.partial` and does not publish `output.json`.

The accepted CLI loads pins from:

```
PIN_DIR = Path(__file__).resolve().parent / "integration_design" / "data"
```

It does not load pins from the working directory or from an external source tree. `_read_trusted_file` resolves the operating-system path, converts `\` to `/` only for that resolved spelling, and requires `lexical_absolute`.

**Engineering decision ED-23-7.** Official PyInstaller 6.22.3 runtime documentation states that, for a one-folder bundle, `sys._MEIPASS` is the `_internal` folder, and that the bundled `__main__.__file__` is the absolute path of the entry script inside that bundle folder. If the later build uses `cli.py` as the entry script, the documented frozen `__file__` is `_internal/cli.py`, so the accepted `PIN_DIR` expression resolves to `_internal/integration_design/data`. The eight four-pin rule and architecture files are therefore planned as frozen resources at destination `integration_design/data` relative to the bundle folder. The later build must observe the actual frozen `__file__` and the actual pin paths. If those observations do not match the accepted CLI resolution, the build stops and a CLI-path change is raised for separate approval. This design does not edit `cli.py`.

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

**Governing requirement (E-A.2; E-A.3; E-A.5a; E-G.2; E-G.3; E-20).** New builds go to ignored staging. An accepted version directory is never overwritten. A rebuilt executable is a new candidate, even from unchanged source. Folder packaging is preferred. Both forms should be tried on PROJECT-01 and the choice recorded. Historical onefile evidence is not V2 acceptance.

**Engineering decision ED-23-8.** The recommended V2 candidate form is `--onedir` with the default `_internal` contents directory. Staging uses ignored `build/`. Accepted `dist/` paths are not written in a build stage. `.gitignore` already ignores `build/`, `dist/`, and `*.spec`.

**Open decision OD-23-1.** E-G.3 says both forms should be tried on PROJECT-01. The original machine recorded an onedir acceptance and an onefile comparison. That historical trial is not a V2 trial. This design recommends folder packaging as the V2 candidate. Whether a new V2 comparative onefile candidate is required is an Author decision. A comparative onefile build, if authorized, is a separate candidate and is not the accepted artifact unless later accepted.

Process isolation is preserved. A later timeout test must not leave a surviving child as an accepted outcome. Antivirus is never disabled.

## 7. Layout

**Governing requirement (E-A.2), reconciled with V2 versions.** Historical layout used `v1.1.0`. V2 uses `v1.0.0`.

Later accepted layout, after a separately authorized acceptance and move:

```
build/                                   staging, disposable
dist/project01/v1.0.0/project01_v1.0.0/  accepted folder artifact
dist/project01/v1.0.0/manifest.json      sibling manifest, outside the artifact folder
```

The sibling manifest is not a row in its own file list. The runner does not search for an executable by name (E-E.1).

## 8. Manifest contract

**Governing requirement (E-A.4; E-E.1; E-E.2; E-E.7; accepted INFRA-02 §7).** The later manifest is canonical UTF-8 JSON, at most 1,048,576 bytes, sorted keys, no insignificant whitespace, no unknown fields. The accepted `_parse_manifest` requires exactly these keys:

`artifact_version`, `build_recipe`, `bundled`, `component`, `files`, `interface_version`, `packaging_tool_version`, `python_version`, `source_commit`, `verification_results`.

Each file row is exactly `path`, `size`, and `sha256`. Inventory order is lexicographic by the relative `/` path. Paths are unique. Every file in the artifact folder is listed. Links, hard links, reparse points, special files, and case collisions are refused. The runner hashes the sibling manifest and verifies the complete folder against the call identity.

**Engineering decision ED-23-9.** Planned field values, subject to the open decisions below:

| Field | Planned value |
|---|---|
| `component` | `P01` |
| `interface_version` | `1.0.0` |
| `artifact_version` | `1.0.0` |
| `python_version` | `3.15.2` |
| `packaging_tool_version` | `6.22.3` |
| `build_recipe` | the exact later authorized command, recorded after that command is approved |
| `bundled` | ID and version pairs for the frozen upstream packages |
| `files` | complete folder inventory |
| `verification_results` | freeze-time inventory statement; later acceptance evidence stays outside the trusted manifest |

**Open decision OD-23-2.** Accepted `_COMMIT` is `_HEX64`, so `source_commit` must be 64 lowercase hex digits. This repository's Git commit identity is a 40-hex SHA-1. The runner API is not changed. The proposed reconciliation is: `source_commit` holds the SHA-256 of the later source-checkpoint Git commit object; the Git SHA-1 is recorded in the evidence record. That proposal needs ChatGPT review and Author approval. A 40-hex Git SHA-1 is not a legal runner `source_commit`.

**Open decision OD-23-3.** Accepted `_VER` requires `MAJOR.MINOR.PATCH`. The accepted infrastructure packages record `INTERFACE_VERSION` `"1"`. The proposed bundled spelling is `1.0.0` for `machine_exchange`, `machine_runner`, and `machine_sorter`, labeled as a packaging-manifest spelling required by the accepted runner and distinct from package `INTERFACE_VERSION` `"1"` and from wire `format_version` `1.0.0`. PROJECT-01 itself is the called component `P01`, not a bundled upstream row. That proposal needs ChatGPT review and Author approval.

**Engineering decision ED-23-10.** After the sibling manifest digest is pinned, later tests do not rewrite that trusted manifest. Freeze-time `verification_results` records the inventory check and states that executable acceptance is a later gate. Later acceptance evidence is a separate record. Changing the sibling manifest would change the trusted digest even if the folder bytes stayed the same. If review requires later test outcomes inside `verification_results`, the digest is pinned only after those tests, and the tests run against a candidate whose digest is recorded as not yet trusted.

The call manifest pins the sibling digest. `Runner.verify_artifact` remains the accepted check. This assignment does not call `Runner.execute` on a real artifact.

## 9. Later verification gates

**Governing requirement (E-F.1; E-F.2; E-F.3; E-A.5; §B).** Source tests and actual frozen-artifact tests stay separate. Full artifact acceptance requires two independently verified backup copies and a restore test. The Author chooses private backup locations after the artifact exists. Private paths are not written into tracked files. Permanent historical backups stay untouched.

The planned later tests, commands, and expected results are in [`EXPECTED_RESULTS.md`](EXPECTED_RESULTS.md). They are not run in this assignment, because no artifact exists.

## 10. What this assignment does not do

No packaging code, no PyInstaller installation, no executable, no `dist/` write, no source publication, no coordinator change, no I-20, no PROJECT-02, and no §F.8. A passing source test is not a proof and is not executable acceptance.
