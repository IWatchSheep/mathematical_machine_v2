# PROJECT-01 real-mode coordinator extension

**Status: Assignment 19B later-gate design. Not authorized for implementation.** The accepted PROJECT-10 coordinator remains the fixture-verified coordinator. This file identifies the production boundaries that a later reviewed extension must change. It does not edit `project10_integration/`. It does not weaken T01. It does not fill a real slot with a synthetic fixture. STORE of a real result uses the coordinator sealed invocation `run_id`. A library local normalization marker is not that identity.

## Why configuration is not enough

`coordinator.py` `bind_stage_plan` lines 242–243 always reject a real available stage as a missing contributor. `admit_request` decodes fixture bundles only in fixture mode. `route_stage.py` `build_input` / `route_contributions` and `invoke.py` `verify_input_sources` / `verify_output_provenance` / `invoke_stage` use `TEST_COMMANDS`, `test_registries`, and fixture-specific maps. Binding an artifact and calling `run_machine` is not sufficient.

## Later extension, when separately authorized

The extension must:

1. Keep fixture mode and T01 unchanged. Real `P01.count` unavailability remains `not-run` / `not-integrated` until the packaged artifact is bound.
2. Admit a real `CountRequest` contributor for `P01.count`. The first real request is the n = 6 witness, container `p01.n6`.
3. Verify trusted pins: artifact path, versions, manifest SHA-256, rule-set SHA-256, architecture SHA-256, and the planned-inventory digest.
4. CHECK the pinned container, GENERATE the `CountRequest` and `CountResult` registries, TAG/SORT the request, STORE the input, then `Runner.prepare` / `execute` / `publish`.
5. Verify result provenance, STORE the output, and record the actual sealed `run_id` only after publication.
6. Refuse a missing artifact, a wrong pin, a fixture substituted for the real result, and a trust failure. No synthetic substitution.
7. Leave PROJECT-02 through PROJECT-09 `not-run`. The full-machine report stays `incomplete`.
8. Leave I-20 pending.

## Witnesses required at that later gate

- Real subset: `P01.count` completed with the n = 6 CountResult, other positions `not-run`.
- Full incomplete report: ten positions, `P01.count` completed only if actually invoked, remaining projects unavailable, status `incomplete`.
- Invocation failure and trust failure: no completed report, no fabricated `run_id`.
- T01 remains the unavailability baseline when the artifact is not bound.

Existing coordinator acceptance remains fixture-verified. This file is not permission to modify it now.
