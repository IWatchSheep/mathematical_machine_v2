# PROJECT-10 interface

**Status: interface version 1 of this repository. The fixture-verified coordinator is accepted and published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`.** The Author accepted the PROJECT-10 design, including ChatGPT's two binding implementation clarifications, on 2026-12-22 and authorized Assignment 17. On the same day the Author authorized Assignment 17A, the PROJECT-10 implementation corrections, Assignment 17B, the trusted-anchor correction, and Assignment 17C, the final trusted-anchor boundary corrections. On 2026-12-22 ChatGPT recommended technical acceptance of that reviewed fixture-verified coordinator, and the Author accepted it and authorized Assignment 18. This file does not authorize a commit, a push, a command-line program, an executable, PROJECT-01 restructuring, or PROJECT-02 through PROJECT-09. On 2026-12-28, in real mode only `P01.count` was integrated, for `n = 6`, accepted on 2026-12-27 and published as commit `0b58b3299a796190ae7e795804c3b7eeecc9597d`, and for `n` = 1, 4, and 12, accepted on 2026-12-28 and published the same day as commit `eb4ecde1e820e8c9dfe264dd77f6dcc47b089827`. The interface for `n = 6` is [`P01_BINDING.md`](P01_BINDING.md). The extension is described in [`P01_COUNT_EXTENSION.md`](P01_COUNT_EXTENSION.md), and its current state is in [`../docs/PROJECT_10_P01_COUNT_EXTENSION.md`](../docs/PROJECT_10_P01_COUNT_EXTENSION.md). Fixture verification is not real integration.

**Since 2026-12-31 (Assignments 65 to 73):** the command `machine` ([`command.py`](command.py)), the demonstration ([`demo.py`](demo.py)), the verification entry points ([`verification.py`](verification.py)), and native bindings for all five PROJECT-01 commands, for ten named inputs and no other. ChatGPT recommended technical acceptance, and the Author accepted its reviews and the ten native results: [`../docs/PROJECT_10_WITH_PROJECT_01.md`](../docs/PROJECT_10_WITH_PROJECT_01.md). The sentences above describe the accepted state before that. The state of every requirement is in [`COMPLETION_CHECKLIST.md`](COMPLETION_CHECKLIST.md).

The contract is the frozen design in [`design/`](design/). This file names the Python spelling. The coordinator performs no mathematical operation, converts no unit, guesses no missing value, and overwrites no conflicting record.

Import from `project10_integration`. The standard library is the only dependency. The exact exchange, the process runner, and the sorter are imported and not modified. PROJECT-01 is not imported. The command `machine` is the only command-line program.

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

The following are not exported by the package. Import them from their module.

| Python name | Role |
|---|---|
| `real_recover.recover_count`, `recover_describe`, `recover_operation` | Restart of a native store, after the whole ledger was checked for its case |
| `command.main(argv)` | The command `machine` |
| `verification.verify_component`, `verify_connection`, `verify_integrated`, `verify_complete` | Progressive verification. A pending gate is never a pass |

`run_machine` returns one of the four records above. A configuration refusal, an input rejection, and a trust refusal are not reports.

## Configuration

Trusted fields include `mode` (`real` or `fixture`), `timeout_ms`, `section_root`, `anchor_path`, coordinator rule and architecture bytes and digests, planned-inventory bytes and digest, `availability`, `calls`, and `runner`. Fixture mode also requires the test-only container bytes and digests, `runners`, and `fixture_documents`.

Admission uses `registries = machine_sorter.generate(rule_document)` and `registry_for(registries, bundle)`. `RegistryFault` is a returned record. Fixture containers generate only their actual bundles.

The coordinator owns one exclusive section root. Path admission runs before any ledger read. `verify_ledger_snapshot` is the accepted sorter check. It is imported from `machine_sorter.store` and is not a new public sorter operation.

STORE output publishes through the accepted runner. Each fixture `Runner` lists both the component folder and the coordinator section root. The call `approved_root` remains the component folder.

## The command

```
python -m project10_integration machine --config FILE --input DIR/input.json --output DIR/output.json
```

Exit 0: a `MachineReport` was written, also when a stage failed. Exit 2: the request was refused, with an error document and `problems.csv`. Exit 1: the trusted configuration or store is broken, or an internal failure. The configuration file belongs to the operator and lies outside `DIR`:

```
{"interface_version": "1", "case": "n4", "timeout_ms": 120000,
 "work_root": ".../dist", "section_root": ".../p01-n4/section", "anchor_path": ".../p01-n4/anchor.json",
 "reserved_roots": [], "trusted_seq": 2, "trusted_head": "..."}
```

`trusted_seq` and `trusted_head` are given together or not at all. With `"case": null`, and without `work_root` and `reserved_roots`, nothing is integrated and every stage is `not-run`. The cases are `n1`, `n4`, `n6`, `n12`, `n4_cut2`, `comp_31`, `equal_n6`, `equal_n4_d3`, `refine_n4`, and `joinmeet_n12`. Each has its own folder name for its store.

**The folder of the request must be a separate one (ED-70-6).** It is an ordinary folder without a link, holds nothing but `input.json`, and is not equal to, inside, or around any of these: the folder of this program, the folder of the configuration, the work root, a reserved root, the section root, the folder of a case store, the anchor. No folder above it may look like a store or an installed program. Keep the configuration in a folder of its own. If this is not proved, or if the configuration cannot be read, the command gives a message and exit code 1 and writes **nothing**. A file that exists is never replaced.

## Demonstration

```
python -m project10_integration.demo
```

It needs gcc. It starts labeled test processes only.

## Checks

From the repository root, with the project virtual environment, everything: `python -m unittest discover`. The accepted coordinator suite alone:

```
python -m unittest -v project10_integration.tests.test_coordinator project10_integration.tests.test_trust project10_integration.tests.test_assignment_17a project10_integration.tests.test_assignment_17b project10_integration.tests.test_assignment_17c
```
