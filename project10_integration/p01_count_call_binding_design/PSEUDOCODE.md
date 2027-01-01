# P01.count call binding: pseudocode

**Status: Assignment 64B, corrected proposed design, awaiting review and approval. Written by Claude, 2026-12-29. Not implemented.** Capital words are control flow. `NEW` marks a new procedure, and `CHANGED` an accepted one. Everything not shown stays exactly as accepted, including its order. Three files change: `real_config.py`, `real_trust.py`, and `real_count.py`.

**One rule for all three files.** Every new step is asked for a count only. A describe run takes the accepted path, word for word. E64A.11.

## 1. `real_config.py`: the opening

```
PROCEDURE expected_count_call(work_root):                                  # NEW, ED-64A-1
    version_root = work_root + VERSION_ROOT
    RETURN the eleven approved fields:
        approved_root      work_root
        artifact_path      version_root + "/" + ARTIFACT_FOLDER
        artifact_version   ARTIFACT_VERSION
        command            the command of the count operation
        component          COMPONENT
        executable_path    EXECUTABLE
        interface_version  COMPONENT_INTERFACE_VERSION
        manifest_path      version_root + "/" + MANIFEST
        manifest_sha256    MANIFEST_SHA256
        schema             SCHEMA
        schema_version     SCHEMA_VERSION

PROCEDURE exact_call_fields(call):                                         # NEW, ED-64A-2
    IF type(call) is not Call:                          RETURN none
    fields = the inside mapping of the record, or none if it has none
    IF type(fields) is not dict:                        RETURN none
    IF a name or a value is not an exact text:          RETURN none
    IF the names are not exactly the eleven names:      RETURN none
    RETURN a copy of fields
    # Nothing here can raise for a missing, additional, or inexact field.

PROCEDURE count_call_problem(call, work_root):                             # NEW
    fields = exact_call_fields(call)
    IF fields is none: RETURN "record"
    RETURN the first of the eleven names, in the order above, whose value differs
           from expected_count_call(work_root), or none

PROCEDURE installed_problem(runner, call):                                 # CHANGED, only divided
    IF runner.verify_artifact(call) gives findings: RETURN "artifact"      # accepted
    RETURN version_folder_problem(the folder above call.artifact_path)     # accepted
    # For a describe only. The same steps, order, and answers as today.

PROCEDURE version_folder_problem(version_root):                            # NEW, accepted steps, moved
    the accepted check of the version folder, word for word: "membership", "manifest",
    "executable", "folder digest", or none

PROCEDURE installed_count_problem(runner, call, work_root):                # NEW, ED-64B-1, D64A-01
    # work_root is the admitted one, held outside the record.
    IF runner.verify_artifact(call) gives findings: RETURN "artifact"      # accepted reason first
    IF count_call_problem(call, work_root) is not none: RETURN "record"
        # Directly after the runner. Nothing has been taken from the record since.
    RETURN version_folder_problem(work_root + VERSION_ROOT)                # never from the record
    # No exception is caught. A fault of the disk or of the program stays visible.

PROCEDURE open_real_configuration(config):                                 # CHANGED, D64-01, D64-03, D64A-01
    accepted steps, up to and including the layout check
    make the runner and the call record, as accepted
        IF CallerFault: RETURN ConfigurationRefusal "substituted call metadata"   # accepted
        # Any other exception is not caught, as today. E64A.12.
    IF count AND count_call_problem(call, work_root) is not none:          # NEW step
        RETURN ConfigurationRefusal "substituted call metadata"
        # The record has not been used. The runner has done nothing.
    IF count: problem = installed_count_problem(runner, call, work_root)   # NEW, D64A-01
    ELSE:     problem = installed_problem(runner, call)                    # accepted
    IF problem is "record":                                                # NEW, ED-64B-2
        RETURN ConfigurationRefusal "substituted call metadata"
    IF problem is not none:
        RETURN ConfigurationRefusal "artifact not approved"                # accepted
    IF count AND count_call_problem(call, work_root) is not none:          # NEW step
        RETURN ConfigurationRefusal "substituted call metadata"
        # Asked again after the folder was read, so that the digest is never made of a
        # damaged record.
    digest = call_digest(call), and the accepted end
```

A `ConfigurationRefusal` has a reason and no evidence. That is the accepted form and stays. The name of the first wrong field is given by `count_call_problem`, and the tests ask it directly.

## 2. `real_trust.py`: the binding

```
PROCEDURE bind_run(opened):                                                # CHANGED
    IF type(opened.case) is CountCase:
        call and digest are read, and are none if absent
    ELSE: accepted, opened.call and opened.digest
    # RunBinding keeps its seven fields.

PROCEDURE count_call_identity(call):                                       # NEW, ED-64A-3
    IF exact_call_fields(call) is none: RETURN none
    TRY:  RETURN call_digest(call)          # accepted: SHA-256 of the canonical fields
    IF CallerFault: RETURN none             # a text without a canonical form. Nothing else is caught

PROCEDURE intact_count_call(call, digest):                                 # NEW
    found = count_call_identity(call)
    RETURN found is not none AND digest is exact_same as found
    # The constants are not asked again here. The record was compared with them at the
    # opening and before admission. A complete record with the same digest is the same record.

PROCEDURE binding_problem(binding, opened):                                # CHANGED
    steps 1 to 7, as accepted: binding, case, same case, request bytes, recorded view, view
    8. IF type(binding.case) is CountCase:                                 # NEW, ED-64A-3
         a. IF NOT intact_count_call(binding.call, binding.call_digest):
                                          RETURN (op.reason_case, field "binding")
         b. IF count_call_identity(opened.call, or none if absent) != binding.call_digest:
                                          RETURN (op.reason_case, field "call")
         c. IF opened.digest (or none if absent) is not exact_same as binding.call_digest:
                                          RETURN (op.reason_case, field "digest")
    9. IF type(binding.case) is DescribeCase: accepted step 8, word for word
    RETURN none

RECORD RunState(section_root, anchor_path, binding):                       # CHANGED, ED-64A-4, ED-64B-1
    accepted fields. When it is made with a count binding, it also keeps, and never changes:
        the call and the digest of that binding
    counting      = those two were kept
    count_call    = the kept call while intact_count_call(kept call, kept digest), ELSE none
    count_digest  = the kept digest
    count_root    = the approved root, copied as a text when the state is made. It is the
                    admitted work root, which run_bound has just compared. Empty, if the
                    record was already damaged at that moment, and then nothing fits it
    # Made straight after the first binding check. A later exchange of the held binding
    # does not reach the kept record. For a describe, counting is false.
```

## 3. `real_count.py`: the run

```
PROCEDURE run_call(state, opened):                                         # NEW, ED-64A-4
    IF state.counting: RETURN state.count_call      # the trusted record, or none
    RETURN trusted_call(state.binding, opened)      # accepted, unchanged

PROCEDURE run_digest(state, opened):                                       # NEW, D64-02
    IF state.counting: RETURN state.count_digest
    RETURN opened.digest                            # accepted, unchanged

PROCEDURE run_refusal(state, opened):                                      # NEW
    refused = binding_refusal(state.binding, opened)                       # accepted
    IF refused is none AND state.counting
       AND (state.count_call is none
            OR the digest of the held binding is not exact_same as state.count_digest):
        RETURN TrustRefusal "count case not approved", field "binding"
    RETURN refused
    # binding_problem compares the held binding with the opened record. If all of them were
    # exchanged together, they agree with each other. The digest that the run keeps by
    # itself shows the exchange.
    # It takes the place of the accepted binding check at all nine places of a run.

PROCEDURE run_bound(request_bytes, config, decision):                      # CHANGED
    accepted, up to and including the first binding check and its refusals
    IF the bound case is a CountCase
       AND count_call_problem(binding.call, config's work root) is not none:   # NEW step
        RETURN ConfigurationRefusal "wrong container"
        # All eleven fields of the bound record, once, before anything is written. A record
        # that was exchanged after the opening together with its digest is found here.
    accepted: plan binding, RunState, held ledger, stages

PROCEDURE run_count_stage(opened, state, stage, attempt):                  # CHANGED
    accepted, with run_refusal

PROCEDURE sealed_problem(record, opened, run_id):                          # CHANGED, ED-64A-5
    accepted, but for a count the ten fields component to manifest_sha256 are compared
    with expected_count_call(opened.call.approved_root), in the accepted order
    # The binding check directly before has just compared opened.call with the bound one.

PROCEDURE invoke_real_count(opened, state, loaded, attempt):               # CHANGED
    call = run_call(state, opened)
    IF state.counting AND call is none: RETURN run_refusal(state, opened)  # never none here
    verify_artifact(call)                 # accepted reason "changed trusted artifact" first
    run_refusal
    prepare(run_call, loaded, timeout, run_digest)                         # E64A.7
    run_refusal;  sealed_problem(sealed invocation);  run_refusal          # accepted order
    execute once; run_refusal;  sealed_problem(execution record)           # accepted order
    status;  output_problem;  run_refusal;  STORE                          # accepted order

PROCEDURE _final_check(opened, state):                                     # CHANGED
    call = run_call(state, opened)
    IF NOT state.counting: problem = installed_problem(opened.runner, call)     # accepted
    ELSE IF call is none:  problem = "record"
    ELSE: problem = installed_count_problem(opened.runner, call, state.count_root)   # D64A-01
    IF problem is "record":                                                # ED-64B-3
        installed_identity = "not-checked";  no failure is recorded here
        # finish_bound_run gives the refusal.
    ELSE: accepted: "intact", or the problem and "changed trusted artifact"
    held state: accepted, also without a held pair

PROCEDURE finish_bound_run(...):                                           # CHANGED
    accepted order, with run_refusal before and after encoding
    after the first run_refusal, IF nothing is refused yet
       AND installed_identity is "not-checked":                           # NEW, ED-64B-3
        TrustRefusal "count case not approved", field "binding"
        # The record was damaged during the check and is whole again.
    evidence of a completed report: call_digest = run_digest(state, opened)
```

## 4. Order of refusals

```
opening        accepted order; then, for a count, the record; then the runner verifies the
               installed program; then the record; then the version folder; then the record
               -> ConfigurationRefusal. No store, anchor, or run folder is touched
selection      "operation selection mismatch", accepted
machine request   accepted refusals
first binding check, then the work root
               -> ConfigurationRefusal "wrong container"; for changed request bytes the
                  accepted pin reason
plan, held ledger   accepted refusals
during the run
  before verify, no trusted record      run_refusal
  artifact changed                      "changed trusted artifact", before every binding fault
  binding check                         case, request, view, bound record, call, digest,
                                        trusted record, digest kept by the run
  prepare raised or refused             accepted
  sealed record                         first field that differs
end of the run                          first refusal of the run
                                        ELSE "trusted pair not established"
                                        ELSE installed identity, if it was checked,
                                        ELSE held state
                                        ELSE binding, ELSE a check that was not completed,
                                        ELSE binding after encoding
```
