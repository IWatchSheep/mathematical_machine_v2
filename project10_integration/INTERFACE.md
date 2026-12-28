# PROJECT-10 interface

**Status: interface version 1 of this repository. The fixture-verified coordinator is accepted and published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`.** The Author accepted the PROJECT-10 design, including ChatGPT's two binding implementation clarifications, on 2026-12-22 and authorized Assignment 17. On the same day the Author authorized Assignment 17A, the PROJECT-10 implementation corrections, Assignment 17B, the trusted-anchor correction, and Assignment 17C, the final trusted-anchor boundary corrections. On 2026-12-22 ChatGPT recommended technical acceptance of that reviewed fixture-verified coordinator, and the Author accepted it and authorized Assignment 18. This file does not authorize a commit, a push, a command-line program, an executable, PROJECT-01 restructuring, or PROJECT-02 through PROJECT-09. In real mode only `P01.count` is integrated, for `n = 6`, accepted on 2026-12-27 and published as commit `0b58b3299a796190ae7e795804c3b7eeecc9597d`, and for `n` = 1, 4, and 12, accepted on 2026-12-28, committed locally as `eb4ecde1e820e8c9dfe264dd77f6dcc47b089827` and not yet pushed. The interface for `n = 6` is [`P01_BINDING.md`](P01_BINDING.md). The extension is described in [`P01_COUNT_EXTENSION.md`](P01_COUNT_EXTENSION.md), and its current state is in [`../docs/PROJECT_10_P01_COUNT_EXTENSION.md`](../docs/PROJECT_10_P01_COUNT_EXTENSION.md). Fixture verification is not real integration.

The contract is the frozen design in [`design/`](design/). This file names the Python spelling. The coordinator performs no mathematical operation, converts no unit, guesses no missing value, and overwrites no conflicting record.

Import from `project10_integration`. The standard library is the only dependency. The exact exchange, the process runner, and the sorter are imported and not modified. PROJECT-01 is not imported. There is no command-line program.

## Records

| Record | Meaning |
|---|---|
| `ConfigurationRefusal` | Trusted configuration is broken. No stage is scheduled |
| `InputRejection` | The `MachineRequest` or StagePlan is malformed. No stage is scheduled |
| `TrustRefusal` | Trusted store integrity failed. No completed `MachineReport` |
| `MachineRun` | A completed coordinator report plus ED-6 evidence outside the report |

`INTERFACE_VERSION` is `"1"`.

## Operations

| Python name | Role |
|---|---|
| `run_machine(request_bytes, config)` | Admit, bind, schedule, route, store, invoke, and report |
| `recover(section_root, trusted_seq, trusted_head, container, needed)` | Restart from the independently held head |

`run_machine` returns one of the four records above. A configuration refusal, an input rejection, and a trust refusal are not reports.

## Configuration

Trusted fields include `mode` (`real` or `fixture`), `timeout_ms`, `section_root`, `anchor_path`, coordinator rule and architecture bytes and digests, planned-inventory bytes and digest, `availability`, `calls`, and `runner`. Fixture mode also requires the test-only container bytes and digests, `runners`, and `fixture_documents`.

Admission uses `registries = machine_sorter.generate(rule_document)` and `registry_for(registries, bundle)`. `RegistryFault` is a returned record. Fixture containers generate only their actual bundles.

The coordinator owns one exclusive section root. Path admission runs before any ledger read. `verify_ledger_snapshot` is the accepted sorter check. It is imported from `machine_sorter.store` and is not a new public sorter operation.

STORE output publishes through the accepted runner. Each fixture `Runner` lists both the component folder and the coordinator section root. The call `approved_root` remains the component folder.

## Checks

From the repository root, with the project virtual environment:

```
python -m unittest -v project10_integration.tests.test_coordinator project10_integration.tests.test_trust project10_integration.tests.test_assignment_17a project10_integration.tests.test_assignment_17b project10_integration.tests.test_assignment_17c
```
