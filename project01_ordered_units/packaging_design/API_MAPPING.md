# PROJECT-01 executable packaging API mapping

**Status: Assignment 24 amended packaging design.** This file names the accepted APIs and later packaging surfaces. No packaging Python is written in this assignment. The runner API is not changed. The original Assignment 23 mapping is preserved in [`previous/assignment-23/API_MAPPING.md`](previous/assignment-23/API_MAPPING.md).

## Accepted PROJECT-01 source

| API | Use |
|---|---|
| `project01_ordered_units.cli` | Accepted entry. Later frozen program uses this adapter, not a second CLI |
| `PIN_DIR` | `Path(__file__).resolve().parent / "integration_design" / "data"` |
| `_load_pins` | Loads the eight rule and architecture files; refuses missing, empty, or digest-mismatched bytes |
| `wrap` | One library call after pin selection |
| `INTERFACE_VERSION` / `ARTIFACT_VERSION` | `1.0.0` |
| provenance producer | `P01` |

The later artifact does not import the source tree at runtime. Frozen copies of the accepted packages are bundled. Direct child invocation of a missing or tampered frozen pin is exit 1 with wrap 0. That case is distinct from host runner refusal of altered listed pin bytes.

## INFRA-01

| API | Use |
|---|---|
| canonical JSON | Sibling manifest uses UTF-8, sorted keys, and no insignificant whitespace |
| `BYTE_LIMIT` | Manifest size cap 1,048,576 |
| provenance | Frozen child results keep wrapper provenance, including raw input SHA-256 |

## INFRA-02

| API | Use |
|---|---|
| `_parse_manifest` | Exact ten keys; `source_commit` is 64 lowercase hex; versions match `_VER` |
| `Runner.verify_artifact` | Complete folder check against the sibling manifest; finding order is the accepted order |
| `Runner.prepare` / `Runner.execute` | Later process tests; child argv remains five tokens after the executable |
| `Runner.publish` | Later sealed snapshot write; not the run-directory promotion |
| `executable_path` | Relative path `project01.exe` inside the artifact folder |
| `manifest_path` | Sibling `manifest.json` outside the artifact folder |
| `manifest_sha256` | Pinned digest of the sibling bytes; candidate digest during tests, final digest after completed outcomes |

The runner is imported by the source CLI for path policy. The later executable bundles a frozen copy of that accepted package. The runner that verifies and launches the artifact remains the accepted host runner. The runner checks `source_commit` format only. Evidence independently verifies the Git object fingerprint.

## INFRA-03

| API | Use |
|---|---|
| `check` | Trusted pin CHECK, already used by the accepted CLI |
| `generate` / `registry_for` | Trusted registry construction, already used by the accepted CLI |

Package `INTERFACE_VERSION` remains `"1"`. Manifest bundled labels `1.0.0` do not revise that public constant.

## Later packaging tool

| Surface | Use |
|---|---|
| PyInstaller 6.22.3 | Build-time only; not installed in this assignment |
| `--onedir` | Approved V2 folder form |
| `--add-data` | Eight explicit pin-file entries, destination `integration_design/data` |
| `--name project01` | Candidate folder and executable name before planned rename |
| `sys._MEIPASS` | One-folder bundle folder `_internal` |
| `__main__.__file__` | Documented frozen entry-script path; later build observes the actual value |
| `packaging-lock.txt` | Wheel-only hash lock for the later separate environment |
| `BUILD_RECIPE.md` | Exact later Windows PowerShell argument vector |

No coordinator API is extended in this assignment.
