# PROJECT-01 library wrapper traceability

**Status: Assignment 20A.** This table maps approved requirements and flowchart nodes to the library implementation and the tests that exercised them. A passing test is not a proof.

| Requirement or node | Implementation | Test |
|---|---|---|
| Five G.5.1 commands | `wrapper.COMMANDS` and `_dispatch` | `test_eight_source_free_witnesses_match_byte_for_byte`; `test_all_four_pins_and_supplementary_commands` |
| Accepted core only | imports from `project01_ordered_units.core` | witness byte equality; supplementary mathematical values |
| Four-pin inventory | `APPROVED_PINS` and `_handle` digest checks | `test_wrong_digest_architecture_and_fifth_pin`; `test_test_only_numeric_preflight_limits` |
| Explicit trusted pin | `TrustedPin` | fifth-pin and digest tests |
| Exact pin and normalization field types | `_pin_fields_ok`; `_normalization_ok` | `test_assignment_20a.TestTrustedPinFields` |
| Immutable approved inventory | read-only `APPROVED_PINS` | `test_assignment_20a.TestImmutableInventory` |
| Infrastructure SORT and exact payload shape | `_sort_request`; `_accepted_payload` | `test_assignment_20a.TestInfrastructureShape` |
| Conservative size bound | `conservative_result_bytes` | `test_assignment_20a.TestConservativeSizeBound` |
| Local normalization marker | `LOCAL_MARKER` | `test_local_marker_is_not_provenance` |
| Typed outcome | `WrapperOutcome` | success, input-refusal, and internal-failure assertions |
| Complete preflight before core | `_preflight` then `_dispatch` | `test_complete_preflight_makes_no_core_call_on_malformed_later_row`; `test_malformed_input_does_not_call_count_core` |
| Composition-sum overflow exception | `_collect_resource` | design bound; 101-digit wire integer refused at decode |
| No-source pilot | admitted-request and sorted-payload source checks | `test_no_source_original_and_forged_witness`; `test_empty_optional_sources_are_admitted` |
| EqualAbsence for positive nondivisor | `_equal_partitions` | `equal_n4_d3` witness |
| Derived ID length and collision | `_collect_ids` | `test_long_derived_id_and_collision` |
| Unpinned 333/334 | scope check against declared N | `test_unpinned_333_and_334_under_production_pins` |
| Test-only 333/334 and 10000/10001 | `count_within_limit`; `cuts_within_limit` | `test_test_only_numeric_preflight_limits` |
| Conservative size guard and byte cap | `conservative_result_bytes`; encode length | `test_byte_cap_refusal_without_huge_allocation`; `test_conservative_estimate_is_finite_for_witnesses` |
| SORT row mapping | `_sort_refusal` | duplicate, range, missing FK, and cardinality refusals |
| Result-encode Rejection is internal | `_encode_success` | `test_result_encode_rejection_is_internal` |
| TAG/SORT/CHECK type dispatch | exact type checks | `test_fault_injection_tag_and_sort_are_labeled_test_only`; `test_check_failure_injection_is_internal` |
| Provenance of original request bytes | `fingerprint_of_bytes(request_bytes)` | witness provenance hash comparison |
| No CLI, file I/O, STORE, coordinator | library returns bytes only | wrapper module has no runner or store import |

Witness expected bytes remain the approved files in `witnesses/`. They were not regenerated from wrapper output.
