# INFRA-02 interface

**Status: interface version 1 of this repository, accepted and published.** The Author approved the path-policy amendment and authorized this implementation on 2026-12-17. ChatGPT gave independent technical acceptance on 2026-12-17, and the Author accepted the implementation the same day. This version is not the artifact `interface_version` `1.0.0`, and it is not the exchange wire `format_version` `1.0.0`. This file does not authorize INFRA-03, a sorter, a command-line program, an executable, or PROJECT-02.

The contract is the frozen design in [`design/`](design/). This file names the Python spelling. Exception text is not part of the contract. A caller fault before a run identifier is allocated is `CallerFault`. A run that is allocated and then refused is a `Prepared` record whose `invocation` is `None`, with numbered findings.

Import from `machine_runner`. The standard library is the only dependency. The exact exchange is imported and not modified. There is no command-line program.

## Records

| Record | Fields | Meaning |
|---|---|---|
| `Call` | the eleven call fields | Immutable caller record. Construct it with `call_record`. Direct construction raises `TypeError` |
| `Invocation` | the invocation fields, `record_sha256`, `seal` | Sealed invocation. Omitted fields are absent. Direct construction raises `TypeError` |
| `Result` | the invocation fields, `status`, `verification_completed`, `recording_completed`, and the optional `exit_code` and `output_sha256` | Sealed terminal result. An omitted exit code or digest is absent, not `None`. Direct construction raises `TypeError` |
| `Finding` | `number`, `kind`, `source`, `path` | One numbered finding. `source` is `artifact`, `run`, or `publication` |
| `Comparison` | `number`, `field`, `expected`, `actual`, `match`, `reason` | One of the twenty-three publication rows |
| `Prepared` | `run_id`, `invocation`, `findings` | One `prepare`. `invocation` is `None` when the run was not sealed |
| `Publication` | `accepted`, `rows`, `findings`, `csv`, `destination_unchanged` | Publication evidence. `rows` has exactly twenty-three comparisons |
| `CallerFault` | `message` | The caller record is unusable. No `run_id` is allocated |

The eleven call fields are `approved_root`, `artifact_path`, `artifact_version`, `command`, `component`, `executable_path`, `interface_version`, `manifest_path`, `manifest_sha256`, `schema`, and `schema_version`.

A Boolean is not an integer. A present `exit_code` is an `int` from 0 through 4294967295. JSON null is not stored. `record_version` is `"1"`.

## Operations

| Python name | Arguments | Returns |
|---|---|---|
| `call_record` | the eleven call fields as keywords | `Call`, or `CallerFault` |
| `call_digest` | `Call` | 64 lowercase hex digits, or `CallerFault` |
| `seal_record` | 32 key bytes, domain `invocation` or `result`, fields | `Invocation` or `Result`. The live `Runner` does not accept this key |
| `tags_equal` | two 32-byte tags | `True` only when every byte matches |
| `comparison_rows` | key, ledger invocation, ledger result, presented result, offered bytes, snapshot, registry | exactly twenty-three `Comparison` rows |
| `comparison_csv` | those rows | CSV text with the header `field,expected,actual,match,reason` |
| `decide_status` | a process outcome | `(status, exit code or None)` before any output file is read. `None` status means the exit is 0, 1, or 2 |
| `Runner` | success registry, approved roots | one instance. Its HMAC key is `secrets.token_bytes(32)` |
| `Runner.verify_artifact` | `Call` | numbered findings. Any finding refuses a launch |
| `Runner.prepare` | `Call`, input `bytes`, `timeout_ms`, call digest | `Prepared` |
| `Runner.execute` | `run_id` | `Result`. A second execute raises `CallerFault` and does not launch |
| `Runner.publish` | `Result`, offered `bytes`, destination, expected `Invocation` | `Publication` |
| `Runner.findings` | `run_id` | the findings stored for that run |
| `Runner.evidence` | `run_id` | retained error-document bytes, or `None` |

`INTERFACE_VERSION` is `"1"`.

`prepare` that does not seal records findings and does not use the ten-status enumeration. That `run_id` is consumed. `execute` of it is `CallerFault`. Retry is a new `prepare`.

The ten statuses are `ok`, `artifact-refused`, `stale-output`, `start-failed`, `timeout`, `abnormal-termination`, `input-error`, `internal-error`, `missing-output`, and `invalid-output`. Only `ok` with an intact sealed row is publishable.

## Paths and publication

The manifest file and every publication destination stay strictly inside an approved root. The manifest's parent may be an approved root or a directory inside one. A destination equal to the root is refused. Containment is by path segments. A backslash is rejected and is not rewritten.

Windows filesystem aliases do not bypass a protected path. Where an existing path is compared with a protected file, the runner requires the operating-system file identity. If that identity cannot be established, the path is refused.

Publication writes the validated snapshot only when the result is the ledger row for this instance and all twenty-three comparisons match. The CSV is still returned when publication is refused. `destination_unchanged` is true when the destination was not replaced.

## Outside this interface

No universal sorter, command line, executable packaging, or PROJECT-02 schema. The success registry is supplied by the caller and is not part of a seal. Error documents are checked against the runner's own `machine-exchange.error` `1.0.0` registry. Mathematical payloads are not interpreted.

## Checks

From the repository root, with the project virtual environment:

```
python -m unittest -v machine_runner.tests.test_runner
python -m machine_runner.demo
```
