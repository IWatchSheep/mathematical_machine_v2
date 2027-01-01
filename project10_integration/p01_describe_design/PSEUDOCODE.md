# P01.describe integration: pseudocode

**Status: Assignment 61A, corrected design, awaiting ChatGPT's independent review and the Author's design approval. Written by Claude, 2026-12-28. Not implemented.** Capital words are control flow. `NEW` marks a new procedure, and `CHANGED` an accepted one. Everything not shown stays exactly as accepted, including its order. Passages are quoted in [`GOVERNING_PASSAGES.md`](GOVERNING_PASSAGES.md), decisions are in [`DECISIONS.md`](DECISIONS.md), and corrections in [`REVISIONS.md`](REVISIONS.md).

## 1. Constants and records, `real_pins.py`

```
# NEW. What differs between the two operations. ED-61-2
RECORD Operation: command, stage_id, request_bundle, result_bundle, decision,
                  plan_scopes, evidence_key,
                  reason_pin, reason_case, reason_rejected

# NEW. One immutable record for each describe case. ED-61-3, ED-61-4
RECORD DescribeCase: name, ruleset_id, rules_sha256, architecture_sha256,
                     request_sha256, request_size, result_sha256, result_size,
                     rule_key, architecture_key, section_root_limit, folder,
                     request_field,            # "chains" or "compositions"
                     request_rows, chains, blocks, properties
    # The last four are tuples of rows. A row is a tuple of (column, value) pairs, in
    # column order, and names each column once. A list of numbers is a tuple.
    # Values: EXPECTED_RESULTS.md section 2. OP.DESCRIBE, P01.V1 to V4.
    # An unequal case has no pair "block_length". G.5.1 ChainProperties.
    # Example, n4_cut2, chains:
    #   ( (("chain_id", "c.4.2"), ("cuts", (2,)), ("n", 4)), )

DESCRIBE_CASE_NAMES = ("n4_cut2", "comp_31")
DESCRIBE_PLAN_SCOPES = {digest of D02: "D02", digest of D03: "D03"}       # ED-61-8
# Both records: ruleset p01.n4, keys p01_n4_rule_bytes and p01_n4_architecture_bytes,
# section_root_limit 106 (ED-61-11), folders p01-describe-n4-cut2 and p01-describe-comp-31.

PROCEDURE approved_describe_case(name):                                    # NEW
    IF name is not exact text, or not in DESCRIBE_CASE_NAMES: RETURN none
    RETURN the constant record

# approved_case, CASE_NAMES, CountCase, and PLAN_SCOPES are unchanged. ED-61-3

PROCEDURE count_operation():                                               # NEW
    # Built when asked, so that the accepted constants are read at that moment. BC-48A-2
    RETURN Operation(COMMAND, STAGE_ID, REQUEST_BUNDLE, RESULT_BUNDLE, "bound",
                     PLAN_SCOPES, "count_request_sha256",
                     "count request pin mismatch", "count case not approved",
                     "count request rejected")

PROCEDURE operation_of(case):                                              # NEW
    # Only the exact type decides. No text of the object is read. There is no global switch.
    IF type(case) is CountCase:    RETURN count_operation()
    IF type(case) is DescribeCase:
        RETURN Operation("describe", "P01.describe", "DescribeRequest", "DescribeResult",
                         "bound-describe", DESCRIBE_PLAN_SCOPES, "describe_request_sha256",
                         "describe request pin mismatch", "describe case not approved",
                         "describe request rejected")
    RETURN none

PROCEDURE exact_same(left, right):                                         # NEW
    # In Python true equals 1 and 1.0, so exact types are compared at every depth. ED-61-4
    IF the exact types differ: RETURN false
    IF it is a tuple: RETURN equal length AND exact_same for every pair of items
    RETURN left == right

PROCEDURE same_case(left, right):                                          # CHANGED
    RETURN both have the same type, that type is CountCase or DescribeCase,
           AND exact_same for every field

PROCEDURE is_approved(case):                                               # CHANGED
    IF type(case) is CountCase:    RETURN same_case(case, approved_case(case.name))
    IF type(case) is DescribeCase: RETURN same_case(case, approved_describe_case(case.name))
    RETURN false
```

## 2. Operation selection, `real_config.py` and `coordinator.py`

```
BOUND_DESCRIBE = "bound-describe"

PROCEDURE normalize_real_availability(table):                              # CHANGED, AM-61-1
    accepted checks unchanged: shape, words, conflicts, legacy keys
    integrated = the (component, command) pairs whose real value is "integrated"
    IF integrated is exactly {P01 describe}:     RETURN BOUND_DESCRIBE
    IF integrated holds any pair but P01 count:  RETURN refusal "foreign integrated command"
    RETURN BOUND if P01 count is integrated, ELSE UNBOUND      # accepted
    # Both together are refused, as the accepted test T8.1 requires.

PROCEDURE real_availability(stage, decision):                              # CHANGED
    IF decision is BOUND and stage is P01 count:             RETURN proceed
    IF decision is BOUND_DESCRIBE and stage is P01 describe: RETURN proceed
    RETURN not-run, real_unavailability(component)
    # Accepted words. For P01 the word is "not-integrated". It means: not integrated in
    # this run's configuration. The Author retained it on 2026-12-28.

PROCEDURE run_machine(request_bytes, config):                              # CHANGED, one line
    decision = accepted normalized decision
    IF it is a refusal: RETURN it
    IF decision is "bound" or "bound-describe":
        RETURN run_bound(request_bytes, config, decision)
    accepted unbound and fixture path, unchanged
```

## 3. Case selection, `real_config.py`

```
PROCEDURE closed_configuration(config):                                    # CHANGED
    IF config is not an exact dict: RETURN refusal "incomplete trusted configuration"
    IF "describe_case" or "describe_request_bytes" is a key:
        RETURN closed_describe_configuration(config)
    accepted count procedure, unchanged
    # A count configuration with a describe key is refused in the describe branch,
    # because count_request_bytes is unexpected there. The reason stays the accepted one.

PROCEDURE closed_describe_configuration(config):                           # NEW, ED-61-6
    fields = accepted common fields WITHOUT count_request_bytes
             + describe_case: text + describe_request_bytes: bytes
             + p01_n4_rule_bytes: bytes + p01_n4_architecture_bytes: bytes
    IF a key is not in fields, trusted_seq, trusted_head:
        RETURN refusal "unexpected trusted configuration field"
    IF a field is absent, or exactly one of trusted_seq and trusted_head is present:
        RETURN refusal "incomplete trusted configuration"
    IF a value has not its exact type, or an item of reserved_roots is not text:
        RETURN refusal "malformed trusted configuration"
    case = approved_describe_case(config.describe_case)
    IF none: RETURN refusal "unknown describe case"
    RETURN case

PROCEDURE open_real_configuration(config):          # CHANGED. Still exactly one argument
    case = closed_configuration(config);  IF refusal: RETURN it
    op = operation_of(case)
    accepted order: coordinator documents, container digests, CHECK, read rules,
        count_container_view(case, ...), GENERATE for op.request_bundle and op.result_bundle
    request_bytes = config.count_request_bytes OR config.describe_request_bytes, by op
        # Exact bytes already: the closed configuration checked the type.
    IF sha256(request_bytes) != case.request_sha256: RETURN refusal op.reason_pin
    decode with the generated request registry
        a registry refusal is returned unchanged; not a Document: refusal op.reason_rejected
    IF op is count: accepted checks of n and of sources, unchanged
    ELSE IF describe_request_problem(case, payload): RETURN refusal op.reason_pin
    accepted layout check with the case: refusal "unsafe path"
    accepted Runner; call_record with command = op.command
    accepted installed identity check
    opened.case = case, and the other accepted fields

PROCEDURE count_container_view(case, rules, architecture):                 # CHANGED
    # The name stays, ED-61-15. It serves every approved case.
    accepted checks, in which the two sections must be owned by P01 with
    command op.command, and be op.request_bundle (input) and op.result_bundle (output)

# approved_view, RealContainerView, _same_index, container_arguments,
# case_layout_problem, and installed_problem: unchanged. D49-01 applies as it is.
```

## 4. Store ownership, `real_config.py`

```
PROCEDURE store_owner_problem(case, section_root, anchor_path):  # CHANGED, AM-61-2, AM-61-3
    IF not is_approved(case): RETURN "store owner"
    folders = folders of the four count cases + folders of the two describe cases
    accepted rules, unchanged, with this longer list:
        n = 6:  refuse if a part of the section root or anchor is one of the five other
                folders. Then admit. This branch looks at names only. It does NOT look
                for a store above an unmarked path. Such paths are the operator's duty
                (reserved_roots). Accepted limit, not changed.
        else:   the section root is <base>/<case.folder>/section
                the anchor is <base>/<case.folder>/anchor.json, with the SAME base
                no part of <base> is one of the six folders
                no folder above holds a "ledger" or "sections" entry
    # <base> itself is the operator's choice. Another ordinary base is admitted.
    # For a named folder this holds while the store is empty. A renamed EMPTY folder has no
    # trace of its former owner. No procedure can see that. REQUIREMENTS section 5.
```

## 5. Comparison of tables, new file `real_describe.py`

```
# It imports real_pins only. It compares and never calculates. E61.17
#
# What is found: payload_of(document), as accepted. freeze has turned the payload and each
# row into an ordinary dict of column to value, each list into a tuple, and has left out
# the row's type name. Before that, decoding has proved the row type of every table, so
# a "chains" table can hold Chain rows only. An absent optional field is an absent key.

PROCEDURE row_differs(found, wanted):                                      # NEW, D61-03
    IF type(found) is not dict, or a key of it is not exact text: RETURN true
    names = the columns of wanted, in order
    IF a name occurs twice in names: RETURN true        # a wrong constant never matches
    IF the set of keys of found is not the set of names: RETURN true
        # absent, added, and exchanged columns, and so an absent or added block_length
    FOR each (column, value) of wanted:                 # by column name, not by position
        IF not exact_same(found[column], value): RETURN true
    RETURN false

PROCEDURE rows_differ(found, wanted):                                      # NEW
    IF type(found) is not tuple, or its length is not the length of wanted: RETURN true
    RETURN row_differs is true for any found row and the wanted row at the same place
        # so the order of rows matters

PROCEDURE describe_request_problem(case, payload):                         # NEW
    IF type(payload) is not dict, or its keys are not exactly {case.request_field}: RETURN true
        # Exactly one of chains and compositions, and no sources. G.5.1 command table
    RETURN rows_differ(payload[case.request_field], case.request_rows)

PROCEDURE describe_result_problem(case, payload):                          # NEW
    tables = payload IF type(payload) is dict, ELSE an empty dict
    IF rows_differ(tables.chains or none, case.chains):         RETURN "describe chain mismatch"
        # n and cuts: the composition-to-cuts direction. P01.V3
    IF rows_differ(tables.blocks or none, case.blocks):         RETURN "describe block mismatch"
        # starts and lengths. P01.V1, P01.V2
    IF rows_differ(tables.properties or none, case.properties): RETURN "describe properties mismatch"
        # composition: the cuts-to-composition direction; equality and block length. P01.V3, V4
    RETURN none
    # An absent or malformed table gives the reason of its own table.
    # is_equal = false is an expected value of describe_comp_31. It is never a failure. E61.8
```

## 6. One binding for the whole run, `real_trust.py`

```
RECORD RunBinding: case, request_sha256, ruleset_id, rules_sha256, architecture_sha256,
                   call, call_digest                                       # two NEW fields
    # call is the immutable call record made from trusted constants when the configuration
    # was opened. Both fields are recorded for every run. Only a describe run uses them.

PROCEDURE bind_run(opened):                                                # CHANGED
    accepted fields, then opened.call and opened.digest

PROCEDURE binding_problem(binding, opened):                                # CHANGED, D61-01
    1. IF type(binding) is not RunBinding, OR not is_approved(binding.case):
           RETURN ("count case not approved", field "binding")
           # The fixed fallback for BOTH operations. Without an approved bound case there
           # is no trusted operation, and nothing in the object may choose one.
    2. op = operation_of(binding.case)      # only now. Never from opened.case
    3. IF not is_approved(opened.case):              RETURN (op.reason_case, field "case")
    4. IF not same_case(opened.case, binding.case):  RETURN (op.reason_pin, field "case")
           # Another type is never the same case, although p01.n4 serves both operations.
    5. IF type(opened.request_bytes) is not bytes, OR its sha256 != binding.request_sha256:
                                                     RETURN (op.reason_pin, no evidence)
           # The type first, then the digest. D49A-01
    6. IF a recorded digest or name of binding differs from binding.case:
                                                     RETURN (op.reason_case, field "view")
    7. IF approved_view(binding.case, opened.view) is none:
                                                     RETURN (op.reason_case, field "view")
    8. IF type(binding.case) is DescribeCase:                              # D61-02
         a. IF type(binding.call) is not Call, OR its digest != binding.call_digest:
                                                     RETURN (op.reason_case, field "binding")
         b. IF type(opened.call) is not Call, OR its digest != binding.call_digest:
                                                     RETURN (op.reason_case, field "call")
         c. IF opened.digest is not exact_same as binding.call_digest:
                                                     RETURN (op.reason_case, field "digest")
    RETURN none
    # Steps 1 to 7 give every accepted count answer. Step 8 is not asked in a count run,
    # because it would change accepted count answers. DECISIONS, observation O61A-1.

binding_refusal, case_refusal, RunState, held_state, capture_store, new_attempt,
admit_case_ledger, candidate_problem, store_transaction: unchanged
    # case_refusal(case) keeps the one reason "count case not approved" for any unapproved
    # object. No run reaches it before binding_problem has answered.

# D61-03. The accepted table _KEYS is built when the file is loaded, and its keys are the
# two count bundles. It is REPLACED by a constant table with roles as keys:
_ROLE_KEYS = {"input":  common names + fixture_sha256 + stage,
              "output": common names + run_id}

PROCEDURE entry_role(op, bundle):                                          # NEW
    IF type(bundle) is not text:      RETURN none
    IF bundle == op.request_bundle:   RETURN "input"
    IF bundle == op.result_bundle:    RETURN "output"
    RETURN none

PROCEDURE case_entry_problem(case, row, seq, previous, sealed_run):        # CHANGED
    IF not is_approved(case): RETURN "ruleset_id"                          # accepted
    op = operation_of(case);  role = entry_role(op, row.bundle)
    IF role is none: RETURN "bundle"
        # So a count entry can never stand in a describe store, nor the reverse.
    IF the names of row are not exactly _ROLE_KEYS[role], plus previous_entry_sha256
       when seq > 1: RETURN "keys"            # proves the absence of contributors
    the accepted exact values, in the accepted order: ruleset_id, ruleset_sha256, component,
        command = op.command, writer_kind, size, sha256, seq, path;
        for the input role stage = op.stage_id, fixture_sha256; previous_entry_sha256;
        then instance_id, and for the output role run_id and the sealed run_id
    # The two describe cases share bundles and container. Size separates them first.

PROCEDURE ledger_problem(case, snapshot):                                  # CHANGED
    accepted order; op.result_bundle must follow op.request_bundle
```

## 7. The run, `real_count.py`

```
PROCEDURE request_differs(case, request_bytes):                            # NEW, D61-01
    IF type(case) is DescribeCase AND type(request_bytes) is not bytes: RETURN true
    RETURN sha256(request_bytes) != case.request_sha256
    # For a count, exactly the accepted expression. A run has checked the type before.

PROCEDURE trusted_call(binding, opened):                                   # NEW, D61-02
    IF type(binding) is RunBinding AND type(binding.case) is DescribeCase: RETURN binding.call
    RETURN opened.call                                                     # accepted, for a count

PROCEDURE run_bound(request_bytes, config, decision):                      # CHANGED
    opened = open_real_configuration(config);  IF refusal: RETURN it
    op = operation_of(opened.case)
    IF op is not none AND op.decision != decision:
        RETURN ConfigurationRefusal "operation selection mismatch"         # ED-61-7
        # Opening only reads. Nothing was written.
    binding = bind_run(opened)
    admitted = admit_real_request(request_bytes, opened);  IF refusal: RETURN it
    problem = binding_problem(binding, opened)
    IF problem:                                                            # R49-1, D61-01
        reason = "wrong container"
        IF type(binding) is RunBinding AND is_approved(binding.case)
           AND problem.reason == operation_of(binding.case).reason_pin:
            reason = problem.reason
        RETURN ConfigurationRefusal reason        # no evidence, as accepted
    op = operation_of(binding.case)                # from here on, only the binding
    bound = bind_real_stage_plan(admitted, opened, decision);  IF refusal: RETURN it
    attempt = new_attempt(the plan row whose stage_id is op.stage_id)
        # so attempt.stage_id is "P01.describe" and attempt.fixture_id is "real"
    accepted order: ledger admission with binding.case, stages in schedule order,
        finish_bound_run

PROCEDURE plan_problem(rows, op = count_operation()):                      # CHANGED
    every row has fixture_id "real", else "foreign fixture_id"
    more than one row of (P01, op.command): "duplicate logical " + op.stage_id
    none, or another stage_id: "unauthorized command or pin"

PROCEDURE admit_real_request(request_bytes, opened):                       # CHANGED
    accepted admission; no fixture rows
    op = operation_of(opened.case), or count_operation() if there is none
        # As accepted, a missing case is not judged here. The binding check follows at once.
    scope = op.plan_scopes[sha256(request_bytes)]
    IF none: RETURN InputRejection "bound request identity not approved"
    plan_problem(rows, op)

PROCEDURE bind_real_stage_plan(admitted, opened, decision):                # CHANGED, D61-01
    1. IF not is_approved(opened.case):  RETURN ConfigurationRefusal "wrong container"
    2. IF request_differs(opened.case, opened.request_bytes):
           RETURN ConfigurationRefusal operation_of(opened.case).reason_pin
    3. IF fixtures: RETURN InputRejection "fixture cannot replace real request"
    4. RETURN accepted bind_stage_plan
    # In a run, binding_problem has just proved that opened.case is the bound case.

PROCEDURE route_real_count(opened, stage):                                 # CHANGED, D61-01
    1. IF case_refusal(opened.case): RETURN it     # "count case not approved", field "case"
    2. op = operation_of(opened.case)
    3. IF request_differs(opened.case, opened.request_bytes):
           RETURN TrustRefusal op.reason_pin, with no evidence
    4. decode; not a Document: RETURN routing defect
    5. IF count: accepted check of n and sources
       ELSE IF describe_request_problem(case, payload): RETURN routing defect
    6. TAG with op.request_bundle
    7. WriterContext: fixture, the case's rules, command op.command, the request digest,
           to_stage the stage, fixture_id "real"
           # The input check of G.4.4.12: the stage's command is the section's command.
    8. SORT;  accepted and byte-identical to the request, or routing defect

PROCEDURE _expected(binding, bundle, run_id):                              # CHANGED
    accepted fields, with command, bundles, and stage of operation_of(binding.case)

PROCEDURE sealed_problem(record, opened, run_id):                          # CHANGED, D61-02
    IF not is_approved(opened.case): RETURN "input_sha256"                 # accepted
    the accepted fields in the accepted order: component, command, artifact_version,
        interface_version, schema, schema_version, artifact_path, manifest_path,
        executable_path, manifest_sha256, run_id, call_manifest_sha256, input_sha256,
        timeout_ms, work_directory
    their trusted values are the accepted ones. For a describe case, component is "P01" and
        command is op.command, both constants, and not values of a call record
    RETURN the first field that differs, or none

PROCEDURE output_problem(offered, output_sha256, opened):    # CHANGED. Three arguments stay
    accepted: readable, sealed digest, decode, provenance
    IF count: accepted count row check
    ELSE: problem = describe_result_problem(case, payload);  IF any: RETURN it
    accepted: exact size and digest, or "output witness mismatch"
    # The byte check comes last and covers everything. The table checks name the defect.

PROCEDURE invoke_real_count(opened, state, loaded, attempt):               # CHANGED, D61-02
    accepted order, with these values:
    verify_artifact(trusted_call(state.binding, opened));  binding check
    prepare(trusted_call(state.binding, opened), ...);     binding check
    sealed_problem(sealed invocation): TrustRefusal "sealed identity mismatch", field
    binding check                       # the last one before the launch
    execute once;                                          binding check
    sealed_problem(execution record);   status;  output_problem;  binding check
    STORE with op.result_bundle
    # execute takes only the run identity. The runner starts what it sealed, and it keeps its
    # own copy of the call. Nothing in opened can change the command after prepare.

PROCEDURE run_count_stage(opened, state, stage, attempt):                  # CHANGED
    only the bundle name comes from op

PROCEDURE _final_check(opened, state):                                     # CHANGED, D61-02
    accepted, with installed_problem(opened.runner, trusted_call(state.binding, opened))
    # A removed call record must not end the run with an exception. The binding check that
    # follows gives the refusal. Found by the model, STOP_61A_2.

PROCEDURE finish_bound_run(...):                                           # CHANGED, D61-01
    accepted order: final check; TrustRefusal outcome kept first; no pair; binding check;
        encode; binding check                                              # R49-2, R49-3
    evidence of a completed report: the accepted keys and values, with
        operation_of(state.binding.case).evidence_key: state.binding.request_sha256
        availability: "bound"      # the accepted general state, for both operations.
                                   # The selection word "bound-describe" is not evidence.
    # A TrustRefusal has neither count_request_sha256 nor describe_request_sha256, as today.
```

## 8. Recovery, `real_recover.py`

```
PROCEDURE recover_describe(case_name, section_root, trusted_seq, trusted_head,
                           rules, architecture, needed):                   # NEW, ED-61-14
    case = approved_describe_case(case_name)
    IF none: RETURN ConfigurationRefusal "unknown describe case"
    the accepted steps of recover_count, in the accepted order, with the bundles of op:
    1. container view of the case        ConfigurationRefusal, its accepted reasons
    2. exact shape of needed             "malformed trusted configuration"
       another container or bundle       "wrong container"
    3. admitted section path             accepted TrustRefusal
    4. store_owner_problem               TrustRefusal "unsafe-path"
    5. trusted head empty or none        TrustRefusal "trusted head absent"
    6. verified snapshot at the pair     accepted TrustRefusal
    7. ledger_problem, WHOLE ledger      TrustRefusal "cross-mode or foreign ledger"
    8. accepted recover
    # Reads only. The empty needed list also proves the owner first. An own store that is
    # still empty has no head, so step 5 answers. Accepted recover_count does the same.

recover_count: same answers as before. A describe case name is "wrong container".
Accepted recover is unchanged. It is not an approved way to recover a describe store.
```

## 9. Failures

```
before admission     -> ConfigurationRefusal or InputRejection. Nothing written.
routing or input     -> stage "routing-error"
prepare refused      -> stage "not-run", "prepare-refused"
native failure       -> stage "failed", accepted execution word. One launch at most, no retry
wrong output         -> stage "failed", first reason. The input section stays. No output section
trust failure        -> TrustRefusal. First reason and all evidence kept. Nothing repaired
```
