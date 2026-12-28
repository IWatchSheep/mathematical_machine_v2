# Real-mode P01.count binding: interface and traceability

**Status: accepted on 2026-12-27 for `P01.count`, `n = 6` only.** This is the Assignment 38 implementation with the Assignment 38A corrections. Assignment 39 verified it with two native launches. The record is [`../docs/PROJECT_10_P01_COUNT_INTEGRATION.md`](../docs/PROJECT_10_P01_COUNT_INTEGRATION.md). The later acceptance for `n` = 1, 4, and 12 has its own record, [`../docs/PROJECT_10_P01_COUNT_EXTENSION.md`](../docs/PROJECT_10_P01_COUNT_EXTENSION.md). PROJECT-10 is not complete. The approved design is [`p01_binding_design/`](p01_binding_design/). Controlled stand-ins are not a live native run. A passing test is not a proof.

## Use

The public interface is unchanged: `run_machine(request_bytes, config)` and `recover(...)`. In real mode, `availability` selects the path. Only `("P01", "count", "real"): "integrated"` binds. Any other well-formed table without an integrated value keeps the accepted unbound path. Fixture mode is unchanged.

A bound configuration has exactly these keys. An extra key is refused, even with the value `None`.

| Key | Type |
|---|---|
| `mode` | `str`, `real` |
| `availability` | `dict` |
| `timeout_ms` | `int` |
| `work_root`, `section_root`, `anchor_path` | `str`, absolute, forward slashes |
| `reserved_roots` | `tuple` of `str`; roots the binding must not touch |
| `coordinator_rule_bytes`, `coordinator_architecture_bytes`, `inventory_bytes` | `bytes` |
| `p01_n6_rule_bytes`, `p01_n6_architecture_bytes`, `count_request_bytes` | `bytes` |
| `trusted_seq`, `trusted_head` | `int` and `str`; optional, both or neither |

The work root must be the directory named `dist` that holds the installation. The section root and the parent of the anchor must already exist. The binding does not create them. Digests, call fields, and the runner are not caller input. They come from `real_pins.py`.

`run_machine` returns `MachineRun`, `ConfigurationRefusal`, `InputRejection`, or `TrustRefusal`. After plan binding, a `TrustRefusal` carries the attempt record under the evidence key `bound_run`.

`recover` needs the byte-bearing view returned by `real_config.p01_n6_container_view`. A raw sorter `Container` does not work.

## Root admission

These rules apply before anything is stored or executed. A failure is `ConfigurationRefusal`, `unsafe path`, or the accepted lexical refusal.

- Lexical spelling follows the accepted path policy, unchanged.
- The last segment of the work root is `dist`.
- The section root has at most 109 characters and the work root at most 106.
- Every existing part of each protected or reserved path is checked from the filesystem root down, without following links. A symbolic link, reparse point, special file, hard-linked file, or file used as a directory is refused.
- A path whose real spelling differs, such as a substituted drive, is refused.
- Protected and reserved paths may not be equal or nested. The comparison uses the spelling and the file identity. A filesystem root, such as `/` or `C:/`, contains every path on it.
- A reserved path may be absent. Its existing part is still checked. A path that cannot be queried is refused.

## Operating boundary: one coordinator

**Only one coordinator at a time may use a given work root, section root, and anchor.** Concurrent use has not been verified. The binding has no lock of its own. The sorter lock and the ledger checks are not a substitute for this rule. The operator must enforce it until concurrent use is independently verified.

## Files

| File | Content |
|---|---|
| `real_pins.py` | Constants |
| `real_config.py` | Availability decision, closed configuration, container view, root layout, installed identity |
| `real_trust.py` | Held state, exact ledger entries, attempt record, STORE transaction |
| `real_count.py` | Request admission, routing, invocation, final check, report |
| `coordinator.py` | Changed: `_real_dispatch`, the start of `run_machine`, and an optional `decision` argument of `bind_stage_plan` |
| `tests/test_assignment_38.py`, `tests/real_helpers.py` | New tests and their helpers |

## Procedures

| Approved procedure | Function | Test class |
|---|---|---|
| `run_real_machine` | `coordinator._real_dispatch`, `real_count.run_bound` | `Unbound`, `Success` |
| `new_attempt` | `real_trust.new_attempt` | `LedgerAdmission` |
| `generated_real_registry` | accepted `config.generated_registry` | `ConfigurationRefusals` |
| `open_real_configuration` | `real_config.open_real_configuration`, `closed_configuration`, `layout_problem`, `installed_problem` | `ConfigurationRefusals` |
| `p01_n6_container_view` | `real_config.p01_n6_container_view` | `Recovery` |
| `admit_real_request` | `real_count.admit_real_request`, `plan_problem` | `RequestRefusals` |
| `bind_real_stage_plan` | `real_count.bind_real_stage_plan`, `coordinator.bind_stage_plan` | `RequestRefusals`, `Success` |
| `normalize_real_availability`, `real_availability` | same names in `real_config` | `Availability` |
| `held_state`, `entry_problem`, `admit_real_ledger` | same names in `real_trust` | `LedgerAdmission` |
| `route_real_count` | `real_count.route_real_count` | `NegativeReports` |
| `store_transaction`, `capture_store` | same names in `real_trust`; `candidate_problem` | `StoreTransactions` |
| `store_real_count_input`, `store_real_count_output` | `real_count.run_count_stage`, `invoke_real_count` | `Success`, `StoreTransactions` |
| `invoke_real_count`, `observed_launch` | same names in `real_count`; `sealed_problem`, `output_problem` | `Invocation`, `NegativeReports` |
| `finish_bound_run` | `real_count.finish_bound_run`, `_final_check` | `FinalIntegrity` |

## Requirements

| Design rows | Where | Tests |
|---|---|---|
| B37.1 | No mathematical import in `real_*.py` | `Pins.test_the_binding_does_not_import_the_mathematical_core` |
| B37.2, B37.3, B37.6, B37.31 | `real_pins`, `output_problem` | `Pins`, `NegativeReports`, `GenuineInstallation` |
| B37.4, B37.16, B37.27 | accepted `Runner`; `sealed_problem` | `Invocation`, `CompiledStandIn` |
| B37.5, B37.14, B37.29 | `installed_problem`, `call_record` | `ConfigurationRefusals.test_installed_identity` |
| B37.7, B37.28, B37.41, B37.49 | `normalize_real_availability` | `Unbound`, `Availability` |
| B37.8 to B37.12 | `route_real_count` | `Success`, `RequestRefusals` |
| B37.13 | `open_real_configuration` | `ConfigurationRefusals.test_container_and_registry_faults` |
| B37.15, B37.43 | `layout_problem` | `ConfigurationRefusals.test_root_layout`, `test_path_length_limits`, and the link and identity tests |
| B37.17, B37.30, B37.37 to B37.40 | `store_transaction`, `candidate_problem`, `entry_problem` | `StoreTransactions`, `LedgerAdmission` |
| B37.18, B37.34, B37.44 | stage results of `real_count` | `NegativeReports`, all 38 pinned reports |
| B37.19 to B37.21, B37.32, B37.35 | `finish_bound_run` | `Success.test_r02_and_r03` |
| B37.22 to B37.25 | Outside this binding: I-20, §F.6, §F.8, and later projects | none |
| B37.26, B37.48 | `admit_real_request` | `RequestRefusals` |
| B37.33, B37.36 | `RealContainerView`, accepted `recover` | `Recovery` |
| B37.42 | `closed_configuration` | `ConfigurationRefusals.test_closed_key_set_and_types` |
| B37.45, B37.46, B37.54 to B37.57 | `new_attempt`, `capture_store`, `observed_launch` | `Success.test_success_evidence`, `Invocation`, `StoreTransactions` |
| B37.47, B37.52, B37.53 | `finish_bound_run`, `_final_check` | `FinalIntegrity`, `LedgerAdmission` |
| B37.50, B37.51 | `admit_real_ledger`, `held_state`, `store_transaction` | `LedgerAdmission`, `StoreTransactions.test_anchor_none_inside_the_transaction` |

## Binding clarifications of Assignment 38

| Clarification | Implementation |
|---|---|
| STORE is a deferred callable | `store_transaction(call_store, ...)`; `StoreTransactions.test_store_is_deferred_until_the_held_state_is_verified` |
| Exception evidence is a dictionary | `real_trust.exception_evidence` |
| One normalized availability decision | `decision` is passed through `run_bound`; `Success.test_availability_table_is_read_once` |
| The anchor never advances early | `candidate_problem` runs before the accepted inspector |
| No invented pair, result, or identity | `RunState.pair` starts as `None`; verified fields are set only at the end of `store_transaction` |

## Clarification of the approved design

`PSEUDOCODE.md`, procedure `invoke_real_count`, has a comment that says a CountResult with an added `sources` field is refused at decoding as an undeclared field. That comment is not accurate. The accepted registries give every generated bundle an optional `sources` field.

| Added to the CountResult | Refused as |
|---|---|
| an empty `sources` | N10, `output witness mismatch` |
| a `sources` row that does not fit its schema | N07, `output decode failure` |
| any undeclared field | N07, `output decode failure` |

The approved N07 and N10 rows are correct, and nothing is accepted that the design refuses. The approved text is kept unchanged as history. This note governs the reading of that comment.

## Engineering choices of the implementation

These are not mathematics and need review.

1. `ED-38-1`. Exception evidence is `{"error": type name, "message": text}`. When STORE raises, those keys are added to the accepted `uncertain STORE` evidence. The text can contain a local path. It is returned to the caller and is never put in a report.
2. `ED-38-2`. The accepted bounded reader stops at 8 MiB, so installed files are hashed in blocks. Links and hard links are refused.
3. `ED-38-3`. `bind_stage_plan` has an optional last argument. Without it, the accepted code path is the same as before.
4. `ED-38A-1`. The work root must be named `dist`. Its location stays trusted configuration, because the design allows no private path as a pin. The code does not read Git ignore rules. `.gitignore` lists `dist/`, and the review check confirms that it is ignored.
5. `ED-38A-2`. The binding has its own containment rule for filesystem roots. Accepted `inside_root` is unchanged and never treats a filesystem root as a container.
6. `ED-38A-3`. File identity is compared as well as spelling, for every existing part of a path. An unsafe existing anchor file is now `ConfigurationRefusal` instead of a later `TrustRefusal`. A malformed anchor is still `TrustRefusal`.
7. `ED-38A-4`. One coordinator at a time, as stated above.

A bind mount of a directory inside a protected root is not detected, because neither its spelling nor its ancestors show the relation. A bind mount of the protected root itself is detected.
