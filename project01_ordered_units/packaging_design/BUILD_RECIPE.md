# PROJECT-01 packaging build recipe

**Status: Assignment 24 recipe proposal.** This file is the tracked deterministic recipe. It is not a `.spec` file. It is not executed in this assignment. PyInstaller is not installed. No candidate is built.

The later build uses a clean committed source snapshot, a separate locked environment, and Windows x64 standard non-freethreaded CPython 3.15.2. Placeholders below are not private local paths.

## Interpreter identity required before install or build

The later packaging interpreter must report:

| Check | Required value |
|---|---|
| implementation | CPython |
| version | `3.15.2` |
| machine | `AMD64` |
| architecture | `64bit` |
| `Py_GIL_DISABLED` | `0` |
| `SOABI` | `cp315-win_amd64` |
| `Py_DEBUG` | `0` |

A freethreaded interpreter is refused. The source-test virtual environment is not the packaging pin.

## Later hash-locked install

After separate authorization, in the separate packaging environment:

```
python -m pip install --only-binary=:all: --require-hashes -r project01_ordered_units/packaging_design/packaging-lock.txt
```

The lock contains seven wheels. A source distribution is not an allowed fallback. Every lock hash and transitive dependency is rechecked at that later gate.

## Staging

`<staging-root>` is a unique unused path under ignored `build/`. The later build requires that the path does not already exist. `--noconfirm` is not used. Accepted `dist/` is not written.

## Exact Windows PowerShell argument vector

Official PyInstaller 6.22.3 usage documents `--add-data SOURCE:DEST` with a colon separator, including the Windows example. ChatGPT's approved spelling is the same colon form. The first authorized build confirms that the installed tool accepts this spelling. If the installed tool refuses it, work stops for review. The spelling is not silently changed.

Each `--add-data` value is one quoted `SOURCE:integration_design/data` file entry. Directory inclusion is not used.

```
& <locked-python> -m PyInstaller --clean --onedir --name project01 --contents-directory _internal --distpath <staging-root>/dist --workpath <staging-root>/work --specpath <staging-root>/spec --paths <checkpoint-root> --add-data "<checkpoint-root>/project01_ordered_units/integration_design/data/p01.n1.rules.json:integration_design/data" --add-data "<checkpoint-root>/project01_ordered_units/integration_design/data/p01.n1.architecture.json:integration_design/data" --add-data "<checkpoint-root>/project01_ordered_units/integration_design/data/p01.n4.rules.json:integration_design/data" --add-data "<checkpoint-root>/project01_ordered_units/integration_design/data/p01.n4.architecture.json:integration_design/data" --add-data "<checkpoint-root>/project01_ordered_units/integration_design/data/p01.n6.rules.json:integration_design/data" --add-data "<checkpoint-root>/project01_ordered_units/integration_design/data/p01.n6.architecture.json:integration_design/data" --add-data "<checkpoint-root>/project01_ordered_units/integration_design/data/p01.n12.rules.json:integration_design/data" --add-data "<checkpoint-root>/project01_ordered_units/integration_design/data/p01.n12.architecture.json:integration_design/data" <checkpoint-root>/project01_ordered_units/cli.py
```

The generated spec, if PyInstaller writes one under `<staging-root>/spec`, is disposable build output. It is not the tracked recipe.

## After the build

1. Require `<staging-root>/dist/project01/project01.exe`.
2. Require the eight pin files at `<staging-root>/dist/project01/_internal/integration_design/data/`.
3. Rename `project01` to `project01_v1.0.0` only inside the unused candidate layout.
4. Require the executable remains `project01.exe`.
5. Observe frozen `__file__`, `sys._MEIPASS`, and the eight pin paths with the source checkout unavailable, `PYTHONPATH` unset, and no ambient Python.
6. If pin resolution fails, stop for review. Do not edit `cli.py`.

## Unresolved tool behavior

- Documented PyInstaller support is not a guarantee for CPython 3.15.2. The first authorized build is the real test.
- The unreleased 2026-12-23 changelog records a Windows Python 3.15 `python3t.dll` collection fix related to abi3t-compatible extensions. That unreleased tree is not pinned.
- Actual frozen `__file__` and pin-file access are not observed in this assignment.
- The installed tool's acceptance of the colon `--add-data` spelling on this Windows interpreter is not observed in this assignment.
- UPX, if present on `PATH`, is not part of this recipe. The later build gate records whether UPX is used. This recipe does not add `--noupx` unless that later gate decides it.

## Official references read on 2026-12-23

- https://pyinstaller.org/en/v6.22.3/usage.html
- https://pyinstaller.org/en/v6.22.3/runtime-information.html
- https://pyinstaller.org/en/v6.22.3/index.html
- https://pypi.org/project/pyinstaller/6.22.3/
