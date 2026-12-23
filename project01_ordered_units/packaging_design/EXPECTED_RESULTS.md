# PROJECT-01 executable packaging expected results

**Status: Assignment 24 amended packaging expected results.** These values come from the accepted CLI witnesses, the accepted runner contract, ChatGPT's ED-23R-2 refusal evidence, and a second reading of the packaging passages. No executable exists. No later artifact test in this file has been run.

The mathematical listings remain those of [`../design/EXPECTED_RESULTS.md`](../design/EXPECTED_RESULTS.md). The source-process witness identities remain those of [`../cli_design/EXPECTED_RESULTS.md`](../cli_design/EXPECTED_RESULTS.md). `IDENTITIES.json` SHA-256 remains `2fc609a6601b844a88b1c5342e29f34223fddb7e0f0438a247770ce8ce39d0fd`. The original Assignment 23 expected results are preserved in [`previous/assignment-23/EXPECTED_RESULTS.md`](previous/assignment-23/EXPECTED_RESULTS.md).

A later frozen-artifact test is distinct from the accepted source-process tests. A source pass is not an executable pass. A skip is not a pass.

## 1. Independent constructions retained

`partitions(n) = 2^(n-1)`. `equal_partitions(n) = τ(n)`. Count `n = 6` remains `partitions = 32`, `equal_partitions = 4`. Count `n = 1` remains `1` and `1`. A positive nondivisor remains `EqualAbsence`, exit 0, reason `d does not divide n`.

## 2. Eight source-free witnesses for a later frozen process test

A later frozen test places each request witness at `input.json` in a fresh directory whose basename is 32 lowercase hex digits, invokes `project01.exe` with the five-token argv contract, and compares `output.json.partial` with the matching result witness. Result provenance `inputs[0].sha256` equals the raw request-witness SHA-256. The child does not create `output.json`.

| Command | Request witness | Request SHA-256 | Result witness | Result SHA-256 | Pin |
|---|---|---|---|---|---|
| `count` | `count_n6.request.json` | `a57f3138a8b629f232350520482e23a793c7a1350c7801d9568e9c32160b3216` | `count_n6.result.json` | `36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590` | `p01.n6` |
| `count` | `count_n1.request.json` | `d7b0dd48ab1f6fe8dd9245c63759c07363e212ba682a54a93616e62c4a10d96c` | `count_n1.result.json` | `79253de753e6d49663568fdd1ca6375997c9a609c8bfe2259ab3a8a9b4cf9460` | `p01.n1` |
| `describe` | `describe_n4_cut2.request.json` | `ff559ce8a147956712c21d3a9e711712eac970446f2a1fa918b76ec973bffaa5` | `describe_n4_cut2.result.json` | `ec14ee9bcf3081030839c23a3c079387a4822a08c94f250a35f8af5ca879089b` | `p01.n4` |
| `describe` | `describe_comp_31.request.json` | `6396c17b16cb87884b75050d4068d15d2ed7cc8a49a2d149fb352b2392708840` | `describe_comp_31.result.json` | `a8a63a23a9194dbf0f9f6661c7032a7add055293975edfd68a816e8c33f35ac4` | `p01.n4` |
| `equal-partitions` | `equal_n6.request.json` | `cd15fcb4a17d06ca44a44a722cb5769514b060e880a5bd868d2752c17267a96c` | `equal_n6.result.json` | `5322c239c3269cb0cbdee7b3ce043fc13dbbd60b5525fd62fa01242572a450a7` | `p01.n6` |
| `equal-partitions` | `equal_n4_d3.request.json` | `b5fc6554fa675eadd59f6f4557631e96db1c2dfa889189fb198b55fbd8fed00f` | `equal_n4_d3.result.json` | `4bdd3430068bc2433be2103be9ae75d89347ade154f1e771f041e9554fcd6417` | `p01.n4` |
| `refine` | `refine_n4.request.json` | `8b6ee48159dd1aa100d10e5b2f7934730a50136ebffb8a78891e2876b102ff37` | `refine_n4.result.json` | `7ea6b17b18430032e7e4575f1e76d05c242b3079545eabbf272eef7a4b76ce77` | `p01.n4` |
| `join-meet` | `joinmeet_n12.request.json` | `a6201859ae7aaac47ae706d94c011c4f2c9a03994546864181596a53ea9c6ec7` | `joinmeet_n12.result.json` | `ef8284ecd0ced9f599a9e0f7ae7397ca34f810c3751ed8611848bb9bbcf73e9e` | `p01.n12` |

`equal_n4_d3` is the positive nondivisor. Exit 0. The result contains one `EqualAbsence` row and empty chain tables.

## 3. Later frozen CLI refusals retained from the accepted source adapter

Exit 2 requires a canonical error partial and `problems.csv`. Exit 1 internal failure writes a canonical error partial if safe and does not require `problems.csv`. The child does not publish `output.json`.

| Case | Exit | Files |
|---|---|---|
| four tokens after the executable | 1 | nothing trusted written |
| six tokens after the executable | 1 | nothing trusted written |
| `--output` before `--input` | 1 | nothing trusted written |
| unknown command | 2 | canonical error partial and `problems.csv` |
| unpinned `n` | 2 | canonical error partial and `problems.csv` |
| `d < 1` | 2 | canonical error partial and `problems.csv` |
| `joinmeet_n12_src` | 2 | canonical error partial and `problems.csv`; no-source refusal |
| noncanonical raw input digest | 2 | canonical error partial and `problems.csv` |
| JSON float, including count `n` as `6.0` | 2 | canonical error partial and `problems.csv` |
| duplicate JSON field | 2 | canonical error partial and `problems.csv` |
| unknown metadata field | 2 | canonical error partial and `problems.csv` |
| request document of 1,048,577 bytes | 2 | canonical error partial and `problems.csv` |
| ordinary file larger than 1,048,577 bytes | 2 | canonical error partial and `problems.csv`; remaining bytes unread |
| describe composition whose sum has more than 100 digits | 1 | canonical error partial if safe; no CSV required |
| describe chains and compositions both present | 2 | canonical error partial and `problems.csv` |
| describe empty chain list | 2 | canonical error partial and `problems.csv` |
| describe chains with mixed `n` | 2 | canonical error partial and `problems.csv` |
| malformed argv path, including a backslash | 1 | nothing trusted written |
| invalid working-directory `run_id` | 1 | nothing trusted written |
| controlled all-`ff` directory | 1 | nothing trusted written |
| preexisting `output.json.partial`, `output.json`, or `problems.csv` | 1 | preexisting bytes unchanged |
| missing frozen pin file, direct child invocation, valid paths | 1 | wrap 0; canonical error partial if safe; no CSV required |
| tampered frozen pin bytes, direct child invocation, valid paths | 1 | wrap 0; canonical error partial if safe; no CSV required |

The all-`ff` refusal remains the deliberate pilot restriction. Host runner artifact refusal before launch, for altered listed pin bytes, is a distinct later check: `modified-file` and launch refused. That host refusal is not the direct-child missing-or-tampered-pin case.

## 4. Later artifact and manifest cases

These cases use the accepted runner verification rules and finding order. They are later tests. This assignment records only design-time parser and fixture checks of constructed samples, not a real artifact.

| Case | Expected later result |
|---|---|
| copied artifact folder plus matching sibling manifest and pinned digest | verification findings empty |
| missing listed file | `missing-file`; launch refused |
| modified listed file, including an altered listed pin | `modified-file`; launch refused |
| extra file in the artifact folder | `unexpected-file`; launch refused |
| missing `project01.exe` | `missing-exe`; may also record `missing-file`; launch refused |
| wrong artifact version in the call record | `wrong-artifact-version`; launch refused |
| wrong interface version in the call record | `interface-version-mismatch`; launch refused |
| sibling digest different from the call pin | `manifest-digest-mismatch`; bytes not parsed as a verified manifest |
| unknown manifest field | `manifest-record` |
| noncanonical JSON | `manifest-record` |
| 40-hex `source_commit` | `manifest-record` under the accepted `_COMMIT` |
| bundled version `"1"` | `manifest-record` under the accepted `_VER` |
| link, hard link, reparse point, or special file | corresponding finding; launch refused |
| case collision | `case-collision`; launch refused |
| frozen run with source checkout absent, `PYTHONPATH` unset, and no ambient Python | eight witnesses still match; eight pins at `_internal/integration_design/data` |
| rebuild from the same commit | new candidate identity; old accepted folder not overwritten |
| candidate digest used during native tests | recorded; not a trusted accepted identity |
| final digest after completed outcomes | recorded; earlier seals not reused |

Expected findings match the accepted runner finding order. The runner is not modified.

## 5. Planned later commands

These commands are planned. They are not run in Assignment 24.

Source regression, already authorized as a protected check of accepted source:

```
python -m unittest discover -v
python -m project01_ordered_units.cli count --input <abs>/input.json --output <abs>/output.json.partial
```

Later hash-locked build environment, after separate authorization:

```
python -m pip install --only-binary=:all: --require-hashes -r project01_ordered_units/packaging_design/packaging-lock.txt
```

Later folder build, after separate authorization, uses the exact Windows PowerShell argument vector in [`BUILD_RECIPE.md`](BUILD_RECIPE.md). That recipe uses eight explicit `--add-data` file entries, unique unused staging, no `--noconfirm`, and `--name project01`. The planned entry remains the accepted `cli.py`.

Later frozen witness invocation:

```
<copied-artifact>/project01.exe count --input <abs>/input.json --output <abs>/output.json.partial
```

Later runner promotion and timeout tests remain separate from the child tests.

## 6. Planned hash lock

Fetched from PyPI on 2026-12-23. Not installed. The tracked lock is [`packaging-lock.txt`](packaging-lock.txt).

| Distribution | Version | File | SHA-256 |
|---|---|---|---|
| PyInstaller | 6.22.3 | `pyinstaller-6.22.3-py3-none-win_amd64.whl` | `500bd58c7bf7e584a8435adccbd763a0b918d5c12b08d74ff50fd79b2915458b` |
| PyInstaller | 6.22.3 | `pyinstaller-6.22.3.tar.gz` | `05eb2f5615503e72939a7224d68b4aff572c6b0438ee4a17d0a4b481f399362d` |
| altgraph | 0.17.5 | `altgraph-0.17.5-py2.py3-none-any.whl` | `f3a22400bce1b0c701683820ac4f3b159cd301acab067c51c653e06961600597` |
| packaging | 26.4 | `packaging-26.4-py3-none-any.whl` | `81383611a09c1bc0b08b76e0fd5829d7c6824c65b27a6aee339da133f4233ea2` |
| pefile | 2024.8.26 | `pefile-2024.8.26-py3-none-any.whl` | `76f8b485dcd3b1bb8166f1128d395fa3d87af26360c2358fb75b80019b957c6f` |
| pyinstaller-hooks-contrib | 2026.11 | `pyinstaller_hooks_contrib-2026.11-py3-none-any.whl` | `20709535dc4e30d19b1767097ce622f40e12c3112b88d084a1289d01f1183f1b` |
| pywin32-ctypes | 0.2.3 | `pywin32_ctypes-0.2.3-py3-none-any.whl` | `8a1513379d709975552d202d942d9837758905c8d01eb82b8bcc30918929e7b8` |
| setuptools | 84.2.1 | `setuptools-84.2.1-py3-none-any.whl` | `ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2` |

The source distribution hash is documentation. The wheel-only lock does not allow a source fallback. Windows CPython 3.15.2 default closure is the seven wheels. `importlib-metadata` is required only for `python_version < 3.10`. `macholib` is Darwin only. Extras `completion` and `hook-testing` are not required.

The later build gate re-reads PyPI and the official notes before installation. A changed current release is a new pin decision, not a silent upgrade.

## 7. Backup and acceptance conditions

Full artifact acceptance requires:

1. frozen-artifact tests distinct from source tests
2. recorded inventory, candidate digest, and final sibling-manifest digest
3. actual Windows runner verification, promotion, and timeout cleanup
4. two independently verified copies, one outside the repository and outside `build/`/`dist/`, and one off this computer
5. a restore test from a verified copy
6. Author choice of private locations after the artifact exists
7. no private paths in tracked files
8. permanent historical backups left untouched
9. separately authorized placement at a new unused `dist/` path

Test counts distinguish skips and non-passes. Windows executable verification is disclosed as Windows verification. ChatGPT's Linux source runs do not verify a Windows executable (E-F.3).

## 8. This assignment's actual results

Packaging-tool installation: not run. Build: not run. Executable tests: not run. `Runner.execute` on a real artifact: not run. Backup: not run. Source regression of accepted components is recorded in the assignment report.
