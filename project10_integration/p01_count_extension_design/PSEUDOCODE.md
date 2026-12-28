# P01.count extension: pseudocode

**Status: approved by the Author on 2026-12-28, with binding clarifications BC-48A-1 and BC-48A-2, and frozen before implementation. Written by Claude. Not Python.** It replaces the Assignment 48 text and includes both clarifications. Procedures keep the names of the accepted code. NEW marks a new procedure. CASE marks a line where a value of the selected case replaces an `n = 6` constant. Every other line is accepted behavior, written out. [`SUBSTITUTIONS.md`](SUBSTITUTIONS.md) accounts for every replaced constant. Governing passages are in brackets.

## 1. Approved cases

```
# ED-48-2, ED-48A-3. The values are constants of the coordinator.
# n, partitions, and equal_partitions were derived outside the coordinator
# [05 Bijections 2.1 and 3.1]. The coordinator only compares them.
RECORD CountCase, immutable:
    name                                 # "n1", "n4", "n6", "n12"
    n, ruleset_id
    rules_sha256, architecture_sha256
    request_sha256, request_size
    partitions, equal_partitions
    result_sha256, result_size
    rule_key, architecture_key           # the two configuration keys
    section_root_limit                   # 109, and 108 for n12. ED-48-6
    folder                               # "p01-n1", "p01-n4", "p01-n6", "p01-n12"

PROCEDURE approved_case(name):                                 # NEW, in real_pins.py
    IF name is not an exact text value: RETURN none
    IF name is "n1", "n4", or "n12": RETURN that constant record of EXPECTED_RESULTS.md
    IF name is "n6": RETURN a record built now from the accepted n = 6 constants
        # Built on request, not once at import. An accepted test changes one of
        # these constants for a moment and must still see the refusal.
    RETURN none

PROCEDURE is_approved(case):                                   # NEW, in real_pins.py
    # A record is trusted because it equals a coordinator constant in every field,
    # not because someone made it. D48-03.
    RETURN type of case is exactly CountCase
       AND approved_case(case.name) is not none
       AND every field has the same exact type and value as in that record

PROCEDURE case_refusal(case):                                  # NEW, in real_trust.py
    IF is_approved(case): RETURN none
    RETURN TrustRefusal "count case not approved"
    # No configuration can reach this reason. It reports a programming fault. ED-48A-4
```

`case` is a required argument wherever it appears below. It has no default. A call without it fails at once, and no `n = 6` rule is applied in its place. Procedures that receive `opened` read `opened.case`, which `open_real_configuration` always sets.

## 2. Entry

```
PROCEDURE run_machine(request_bytes, config):                  # unchanged
    decision = normalize_real_availability(config availability)   # read once, unchanged
    IF decision is a refusal: RETURN it
    IF decision is bound: RETURN run_bound(request_bytes, config, decision)
    # Fixture mode and unbound real mode never look at the cases. E48.10
    RETURN the accepted path
```

## 3. Case selection and configuration

```
PROCEDURE closed_configuration(config):
    # Returns the selected case, or ConfigurationRefusal. Reads no file.
    IF config is not an exact dict: REFUSE "incomplete trusted configuration"
    present = keys of config
    allowed = accepted common keys + accepted held-pair keys + the container keys of all cases
    IF present has a key outside allowed: REFUSE "unexpected trusted configuration field"
    given = container keys in present                                              # CASE
    touched = every case with at least one key in given                            # CASE
    IF touched has more than one case: REFUSE "unexpected trusted configuration field"
    IF touched is empty, or given is not both keys of the one touched case:
        REFUSE "incomplete trusted configuration"
    IF a common key is missing, or exactly one held-pair key is present:
        REFUSE "incomplete trusted configuration"
    FOR each field present: IF its type is not the exact type:
        REFUSE "malformed trusted configuration"
    IF any member of reserved_roots is not an exact text value:
        REFUSE "malformed trusted configuration"
    RETURN approved_case(name of the touched case)                                 # CASE
```

```
PROCEDURE open_real_configuration(config):
    case = closed_configuration(config);  IF refusal: RETURN it                    # CASE
    base = open_configuration(accepted fields, with the coordinator's own three digests)
    IF base is a refusal: RETURN it unchanged

    rules = config[case.rule_key];  architecture = config[case.architecture_key]   # CASE
    IF SHA-256(rules) is not case.rules_sha256
       or SHA-256(architecture) is not case.architecture_sha256:                   # CASE
        REFUSE "ruleset-not-approved"
    report = check(rules, architecture)
    IF report is not a CheckReport, or its passed is not exactly true: REFUSE "rule check failed"
    document = read_rules(rules);  IF not a Document: REFUSE "rule document rejected"
    view = count_container_view(case, rules, architecture);  IF refusal: RETURN it # CASE
    request_registry = generated_registry(document, "CountRequest")
    IF it is a refusal: RETURN that refusal unchanged
    result_registry = generated_registry(document, "CountResult")
    IF it is a refusal: RETURN that refusal unchanged

    request = config["count_request_bytes"]
    IF SHA-256(request) is not case.request_sha256: REFUSE "count request pin mismatch"  # CASE
    decoded = decode_exact(request, request_registry)
    IF it is a ConfigurationRefusal: RETURN it unchanged
    IF it is not a Document: REFUSE "count request rejected"
    IF its n is not case.n: REFUSE "count request pin mismatch"                    # CASE
    IF it has sources: REFUSE "nonempty SourceRefs not admitted"

    IF case_layout_problem(case, work_root, section_root, anchor_path,
                           reserved_roots) is not none: REFUSE "unsafe path"       # CASE
    runner = Runner(result_registry, [work_root, section_root])
    call = call_record(the accepted constants)             # the same for every case
    IF either raised CallerFault: REFUSE "substituted call metadata"
    # Executable, manifest, version, membership, folder digest. [E-E items 1 to 3]
    IF installed_problem(runner, call) is not none: REFUSE "artifact not approved"
    RETURN opened: the nine accepted fields, and opened.case = case                # CASE
```

```
PROCEDURE count_container_view(case, rules, architecture):     # NEW, from the accepted view
    IF not is_approved(case): REFUSE "wrong container"
    IF either value is not exact bytes: REFUSE "rule document rejected"
    IF the two SHA-256 values are not those of case: REFUSE "ruleset-not-approved" # CASE
    container = open_container(rules, architecture, the two digests of case)       # CASE
    IF it is not a Container: REFUSE "rule check failed"
    IF index ruleset_id, rules digest, or architecture digest is not that of case:
        REFUSE "wrong container"                                                   # CASE
    FOR (pins.REQUEST_BUNDLE, input) and (pins.RESULT_BUNDLE, output):   # BC-48A-2.1
        # The accepted loop over the common pins. The names are not written here.
        IF the section is absent, or its role, owner, or command differs: REFUSE "wrong container"
    RETURN the six-field view, with ruleset_id and digests of case                 # CASE
```

## 4. Store ownership

```
# D48-01. ED-48A-1. ED-48A-2 is approved. The path itself says which case owns a store, so an empty store
# has an owner before it has an entry:
#     <base>/p01-n4/section            the section root of n = 4
#     <base>/p01-n4/anchor.json        the anchor of n = 4
# The operator chooses base. The coordinator fixes everything after it.

PROCEDURE store_owner_problem(case, section_root, anchor_path or none):    # NEW, in real_config.py
    IF not is_approved(case): RETURN "store owner"
    names = the folder names of all cases
    parts(path) = the components of path, compared without letter case
    IF case.name is "n6":
        # Accepted n = 6 stores may have any name, as before.
        # Amendment ED-48A-2, approved separately:
        IF parts of section_root or anchor_path contain p01-n1, p01-n4, or p01-n12:
            RETURN "store owner"
        RETURN none
    folder = parent of section_root
    IF the last name of section_root is not exactly "section": RETURN "store owner"
    IF the last name of folder is not exactly case.folder: RETURN "store owner"
    IF anchor_path is given and is not exactly folder + "/anchor.json": RETURN "store owner"
    IF any component above folder is one of names: RETURN "store owner"
    # A case folder inside another store would also make that store refuse.
    FOR folder and each directory above it, up to the file system root:
        IF it has an entry named "ledger" or "sections": RETURN "store owner"
    RETURN none

PROCEDURE case_layout_problem(case, work_root, section_root, anchor_path, reserved_roots):
    IF not is_approved(case): RETURN "store owner"             # before any field is used
    IF any path has a refused spelling: RETURN "path spelling"
    IF the work root is not named dist: RETURN "work root is not dist"
    IF section_root is longer than case.section_root_limit
       or work_root is longer than 106: RETURN "path length"                       # CASE
    find the physical identity of every path, from the root down, following no link
    IF any is unsafe, a link, or another spelling of a place: RETURN "unsafe physical path"
    problem = store_owner_problem(case, section_root, anchor_path)                 # NEW step
    IF problem: RETURN it
    IF section and work root, section and anchor, or anchor and version root overlap,
       by spelling or by file identity: RETURN "overlapping roots"
    IF work root, section root, or anchor overlaps a reserved root: RETURN "reserved root"
    IF work, version, or section root is not an ordinary directory
       or the parent of the anchor is not: RETURN "not an ordinary directory"
    IF the anchor is a directory: RETURN "anchor is a directory"
    RETURN none
```

## 5. Request and plan binding

```
PROCEDURE admit_real_request(request_bytes, opened):           # unchanged
    result = admit_request(request_bytes, opened.base)
    IF it is an InputRejection or ConfigurationRefusal: RETURN it unchanged
    IF it has fixtures: REJECT "real source-free request is not a fixture"
    # The two approved identities name the plan, R02 or R03. They hold no n.
    IF SHA-256(request_bytes) is not R02 or R03: REJECT "bound request identity not approved"
    IF plan_problem(plan) is not none: REJECT with that problem
    RETURN payload, fixtures, scope

PROCEDURE bind_real_stage_plan(admitted, opened, decision):
    IF not is_approved(opened.case): REFUSE "wrong container"
    IF SHA-256(opened.request_bytes) is not opened.case.request_sha256:            # CASE
        REFUSE "count request pin mismatch"                    # ConfigurationRefusal
    IF there are fixtures: REJECT "fixture cannot replace real request"
    RETURN bind_stage_plan(...) unchanged, refusal included
```

## 6. One bound run

```
# BC-48A-1. An approved case is not enough. It must be the case of this run.
RECORD RunBinding, immutable:
    case, request_sha256                 # the approved record and its request pin
    ruleset_id, rules_sha256, architecture_sha256     # as the selected view gave them

PROCEDURE bind_run(opened):                                    # NEW, in real_trust.py
    RETURN RunBinding(opened.case, opened.case.request_sha256, the three identities of opened.view)
    # Called once, right after open_real_configuration succeeds. Never made again from
    # later request bytes, ledger entries, or results.

PROCEDURE binding_problem(binding, opened):                    # NEW. (reason, evidence) or none
    IF binding is not a RunBinding, or not is_approved(binding.case):
        "count case not approved", field "binding"
    IF not is_approved(opened.case): "count case not approved", field "case"
    IF opened.case differs from binding.case in any field, type or value:
        "count request pin mismatch", field "case"             # an equal copy is allowed
    IF SHA-256(opened.request_bytes) is not binding.request_sha256:
        "count request pin mismatch", no field                 # the accepted routing evidence
    FOR each of the three view identities:
        IF opened.view, binding, and binding.case do not agree:
            "count case not approved", field "view"
    RETURN none

PROCEDURE binding_refusal(binding, opened): the TrustRefusal of binding_problem, or none
```

```
PROCEDURE run_bound(request_bytes, config, decision):
    opened = open_real_configuration(config);                 IF refusal: RETURN it
    binding = bind_run(opened)                                # BC-48A-1
    admitted = admit_real_request(request_bytes, opened);     IF refusal: RETURN it
    IF binding_problem(binding, opened):                      # before plan binding
        "count request pin mismatch" -> ConfigurationRefusal with that reason
        "count case not approved"    -> ConfigurationRefusal "wrong container"
    bound = bind_real_stage_plan(admitted, opened, decision); IF refusal: RETURN it
    # Nothing has been written or launched up to here.
    attempt = new_attempt(the P01.count row)
        # every field present; stage_id and fixture_id from the plan;
        # execute_attempted false; launch_observed "no"; STORE flags false
    state = RunState(section_root, anchor_path, binding)      # state.pair is none
    supplied = the held pair of the configuration, or none
    held = admit_case_ledger(binding.case, section_root, anchor_path, supplied)    # CASE
    IF held is a TrustRefusal:
        RETURN finish_bound_run(opened, state, held, no stages, attempt, request_bytes, scope)
    state.pair = held                                         # set only here and after a STORE
    FOR each stage in the accepted order:
        IF it is not P01.count: record not-run with the accepted reason; CONTINUE
        outcome = run_count_stage(opened, state, stage, attempt)
        IF outcome is a TrustRefusal: STOP the loop
        record outcome
    RETURN finish_bound_run(opened, state, outcome, stages, attempt, request_bytes, scope)
```

## 7. Ledger and trusted anchor

```
PROCEDURE admit_case_ledger(case, section_root, anchor_path, supplied):    # first failure returns
    IF case_refusal(case): RETURN it
    IF admit_anchor_evidence(anchor_path, section_root) refuses: RETURN it
    anchor = read_anchor(anchor_path);  IF none: RETURN TrustRefusal "malformed anchor"
    IF supplied is given:
        IF its sequence is negative: "conflicting independently held records"
        IF no anchor file exists and supplied is not the genesis pair:
            "missing independently held anchor"
        IF supplied is not anchor: "conflicting independently held records"
    snapshot = held_state(section_root, anchor_path, anchor); IF refusal: RETURN it
    refused = ledger_problem(case, snapshot);                 IF refusal: RETURN it # CASE
    RETURN anchor

PROCEDURE ledger_problem(case, snapshot):                      # NEW name, accepted loop
    IF case_refusal(case): RETURN it                           # also for an empty ledger
    previous_digest = none;  previous_bundle = none
    FOR sequence = 1 to the number of entries:
        problem = case_entry_problem(case, entry, sequence, previous_digest)       # CASE
        IF none, and the entry is a CountResult, and previous_bundle is not CountRequest:
            problem = "result without its request"
        IF problem: RETURN TrustRefusal "cross-mode or foreign ledger", {entry, field}
        previous_digest = SHA-256(entry bytes);  previous_bundle = bundle of the entry
    RETURN none
    # An empty ledger passes. It has no case. Ownership comes from section 4.

PROCEDURE case_entry_problem(case, row, sequence, previous_digest, sealed_run = none):
    # Returns the first field that differs. The order is accepted.
    IF not is_approved(case): RETURN "ruleset_id"
    IF bundle is not CountRequest or CountResult: RETURN "bundle"
    IF the key set is not exact for this bundle and sequence: RETURN "keys"
    compare exact type and value, in this order:
        ruleset_id, ruleset_sha256                             of case             # CASE
        component P01, command count, writer_kind fixture or invocation
        size, sha256                                           of case             # CASE
        seq, path built from case.ruleset_id                                       # CASE
        for a request: stage, and fixture_sha256 = case.request_sha256             # CASE
        for sequence > 1: previous_entry_sha256
    check the instance identity form; for a result also run_id = instance_id,
        and the sealed run identity when it is given ("sealed run_id")
    RETURN none

PROCEDURE store_transaction(case, call_store, state, view, bundle, expected, pinned,
                            sealed_run, attempt, side):        # accepted order [ED-37B-4]
    IF case_refusal(case): RETURN it                           # before STORE
    before = held_state(section_root, anchor_path, state.pair); IF refusal: RETURN it
    attempt.<side>_store_called = true
    stored = call_store(), exactly once. An exception is kept as the outcome.
    capture_store(attempt, side, stored)
        # Records what STORE said: status, claim, and for the output its publication
        # evidence. A claim is not a verified identity.
    IF stored is accepted:
        refused = candidate_problem(case, stored, state, before, bundle, sealed_run) # CASE
        IF refused: RETURN it                                  # before the anchor can move
    inspected = inspect_store_outcome(stored, ..., view, anchor_path, expected)
    IF inspected is a TrustRefusal: RETURN it, with the exception evidence if STORE raised
    IF inspected is an ordinary refusal:
        intact = held_state(section_root, anchor_path, state.pair)
        RETURN intact if it is a TrustRefusal, otherwise the ordinary refusal
    IF the bytes read back are not pinned: RETURN TrustRefusal "read-back mismatch"
    anchor = read_anchor(anchor_path)
    IF none: "malformed anchor".  IF not the new pair: "anchor persistence failed"
    state.pair = the new pair
    # Verified identity. Only here, after every check.
    attempt.<side>_instance_id, _seq, _head = the verified values
    RETURN the bytes

PROCEDURE candidate_problem(case, stored, state, before, bundle, sealed_run):
    IF case_refusal(case): RETURN it
    IF the sequence is not held + 1: "unexpected sequence"
    after = load_trusted_snapshot(...); IF refusal: RETURN it
    IF after is not before plus one entry, or an earlier entry changed:
        "prior ledger prefix changed"
    problem = "bundle", or case_entry_problem(case, new entry, sequence, held head,
              sealed_run) when the bundle is right                                 # CASE
    IF problem: "unexpected store", with the field
    IF a contributor file exists: "unexpected store", "contributor sibling"
    IF the anchor cannot be read: "malformed anchor"
    IF the anchor is not still the held pair: "conflicting independently held anchor"
    RETURN none
```

## 8. Route, launch, and exact result

```
PROCEDURE route_real_count(opened, stage):
    # Three different answers. They are not merged. D48-04.
    IF case_refusal(opened.case): RETURN it
    IF SHA-256(opened.request_bytes) is not opened.case.request_sha256:            # CASE
        RETURN TrustRefusal "count request pin mismatch"       # trusted bytes changed
    decoded = decode the request;      IF not a Document: RETURN none
    IF n is not opened.case.n, or it has sources: RETURN none                      # CASE
    tagged = tag(request, CountRequest, container of the view)
    IF tagged is not bytes: RETURN none
    writer = WriterContext("fixture", case.rules_sha256, count,
             fixture_document_sha256 = case.request_sha256, stage, fixture_id)     # CASE
    outcome = sort(tagged, writer, container of the view)
    IF it is not an accepted SortOutcome whose bytes equal the request: RETURN none
    RETURN sorted bytes, writer

# "check binding" means: refused = binding_refusal(state.binding, opened). If it is not
# none, RETURN it. Nothing after it is called: no STORE, no prepare, no execute.

PROCEDURE run_count_stage(opened, state, stage, attempt):
    check binding                                              # before routing
    routed = route_real_count(opened, stage)
    IF routed is a TrustRefusal: RETURN it
    IF routed is none: RETURN routing-error, "routing defect"
    check binding                                              # before the input STORE
    view = opened.view                                         # the view that was just checked
    stored = store_transaction(state.binding.case, input STORE, state, view, CountRequest,
             _expected(state.binding, CountRequest, none), opened.request_bytes,
             none, attempt, "input")                                               # CASE
    IF a TrustRefusal: RETURN it
    IF an ordinary refusal: RETURN routing-error with the STORE status
    RETURN invoke_real_count(opened, state, stored, attempt)

PROCEDURE _expected(binding, bundle, run_id):                  # expected STORE identity
    case = binding.case                                        # only from a verified binding
    ruleset_id, ruleset_sha256, size, sha256 of case for this bundle               # CASE
    fixture_sha256 = case.request_sha256 for the input, none for the output        # CASE
    writer kind, component, command, run_id; stage for the input; instance_id for the output
    # The contributors key is left out on purpose, as in the accepted code.

PROCEDURE invoke_real_count(opened, state, loaded, attempt):
    findings = runner.verify_artifact(call);  attempt.artifact_findings = findings [E-E item 2]
    IF there are any: RETURN TrustRefusal "changed trusted artifact"
    check binding                                              # before prepare
    prepared = runner.prepare(call, loaded, timeout, digest)
    IF it raised: attempt.prepare = "raised"; RETURN TrustRefusal "prepare fault"
    attempt.allocated_run_id = prepared.run_id;  attempt.prepare_findings = findings
    IF there is no invocation:
        attempt.prepare = "refused"
        RETURN not-run, "prepare-refused"                      # no run_id in the stage result
    attempt.prepare = "sealed"
    check binding                                              # after prepare
    IF sealed_problem(invocation, opened, run_id): RETURN TrustRefusal "sealed identity mismatch"
    attempt.run_id = run_id                                    # only after that check
    check binding                                              # just before execute
    attempt.execute_attempted = true;  attempt.launch_observed = "not-proven"
    result = runner.execute(run_id)                            # exactly one call [E-B item 1]
    IF it raised: RETURN TrustRefusal "execute fault"          # launch stays "not-proven"
    attempt.execution = status
    attempt.launch_observed = "no" for artifact-refused or stale-output,
                              "not-proven" for start-failed, otherwise "yes"
    attempt.exit_code, output_sha256, runner_findings = the runner's evidence
    IF the runner has an error document: attempt.error_document_sha256 = its digest
    check binding                                              # after execute
    IF sealed_problem(result, opened, run_id): RETURN TrustRefusal "sealed identity mismatch"
    IF status is not ok: RETURN failed(run_id, status, "publication not attempted")
    offered = the ordinary file output.json within the read limit, otherwise none
    problem = output_problem(offered, result.output_sha256, opened)                # CASE
    IF problem: RETURN failed(run_id, "ok", problem)           # no output STORE, no retry
    check binding                                              # before the output STORE
    view = opened.view                                         # the view that was just checked
    stored = store_transaction(state.binding.case, output STORE of the original bytes, state,
             view, CountResult, _expected(state.binding, CountResult, run_id),
             offered, run_id, attempt, "output")                                   # CASE
    IF a TrustRefusal: RETURN it
    IF an ordinary refusal: RETURN failed(run_id, "ok", the STORE status)
    RETURN completed, run_id, execution ok, publication accepted

PROCEDURE sealed_problem(record, opened, run_id):              # first field that differs
    IF not is_approved(opened.case): RETURN "input_sha256"
    compare the ten accepted call fields, run_id, call_manifest_sha256, timeout_ms,
        work_directory, and input_sha256 = opened.case.request_sha256              # CASE

PROCEDURE output_problem(offered, output_sha256, opened):
    # The third argument was the result registry. It is now opened, which holds that
    # registry and the case. An accepted test replaces this procedure by one that takes
    # three arguments, so the case arrives without a fourth one. ED-48A-5
    # First defect wins. The order is accepted. [E-B item 3]
    IF offered is not bytes: "output unreadable"
    IF SHA-256(offered) is not output_sha256: "output digest mismatch"
    decode with opened.result_registry;  IF not a Document: "output decode failure"
    IF not _provenance_exact(opened.case, document): "output provenance mismatch"  # CASE
    IF there is not exactly one row, or n, partitions, or equal_partitions is not an
       exact integer equal to opened.case: "count row mismatch"                    # CASE
    IF size or SHA-256 is not opened.case.result: "output witness mismatch"        # CASE
    RETURN none

PROCEDURE _provenance_exact(case, document):
    IF not is_approved(case): RETURN false                     # -> "output provenance mismatch"
    producer is P01, version 1.0.0, interface 1.0.0, and the inputs are exactly
    one: input.json with case.request_sha256                                       # CASE
```

## 9. Final check, report, and status

```
PROCEDURE _final_check(opened, state):                         # unchanged, read only
    check the installed identity and record it
    IF state.pair is none:
        # No pair was established. None is taken from the anchor, the ledger, or the
        # configuration. The ledger is not loaded.
        final.held_state = "not-established"
        final.anchor_evidence = "admitted" or the refusal reason
        RETURN final, first failure
    check the held state at state.pair and record it
    RETURN final, first failure                                # installed identity first

PROCEDURE finish_bound_run(opened, state, outcome, stages, attempt, request_bytes, scope):
    final, broken = _final_check(opened, state)                # on every path
    bound_run = {attempt, pair = state.pair, final, replaced_result = none}
    IF outcome is a TrustRefusal:
        RETURN TrustRefusal(its own reason, its own evidence + bound_run)   # first reason stays
    IF state.pair is none: RETURN TrustRefusal "trusted pair not established"
    broken = broken, or else binding_refusal(state.binding, opened)
        # An installed or held-state failure stays ahead of a case fault.
    IF broken:
        replaced_result = schedule and reason of outcome
        RETURN TrustRefusal(broken reason, broken evidence + bound_run)
    encoded = encode_report(...)
    IF binding_refusal(state.binding, opened):                 # again, before any return
        RETURN TrustRefusal as above. No report leaves the run.
    IF it is refused: RETURN ConfigurationRefusal "report admission failed"
        # Sections that were already committed stay. Nothing is rolled back.
    # R02 is "incomplete". R03 is "complete" for that subset only. Neither says that
    # PROJECT-10 is complete. E48.12
    RETURN MachineRun with the accepted evidence keys, and
        count_request_sha256 = state.binding.request_sha256    # the original case # CASE
        launches = 1 only when launch_observed is "yes"
```

## 10. Recovery

```
PROCEDURE recover(section_root, trusted_seq, trusted_head, container, needed)
    # Accepted and unchanged. With an empty needed list it never looks at the container.
    # So an empty answer does not prove which case a store belongs to. D48-02.

PROCEDURE recover_count(case_name, section_root, trusted_seq, trusted_head,
                        rules, architecture, needed):          # NEW, in real_recover.py
    # The only approved recovery of a count store for n = 1, 4, and 12. ED-48A-6
    case = approved_case(case_name);  IF none: RETURN ConfigurationRefusal "wrong container"
    view = count_container_view(case, rules, architecture);  IF refusal: RETURN it
    IF needed is not an exact list, or an item is not an exact dict with exactly the
       text fields ruleset_id, bundle, and instance_id:
        RETURN ConfigurationRefusal "malformed trusted configuration"
    IF an item names another ruleset_id, or a bundle other than CountRequest and CountResult:
        RETURN ConfigurationRefusal "wrong container"
    IF admit_section_paths(section_root) refuses: RETURN it
    IF store_owner_problem(case, section_root, none): RETURN TrustRefusal "unsafe-path"
    IF trusted_head is absent: RETURN TrustRefusal "trusted head absent"
    snapshot = load_trusted_snapshot(section_root, trusted_seq, trusted_head)
    IF refusal: RETURN it
    # The whole ledger is checked against the case, also when needed is empty.
    IF ledger_problem(case, snapshot): RETURN it
    RETURN recover(section_root, trusted_seq, trusted_head, view, needed)
    # An empty needed list now returns an empty list only after the store was proved
    # to belong to the case. Reads only. Writes nothing.
```

```
AFTER a failure in one store:
    ordinary failure, trust intact   -> a new run may be authorized. It appends new entries
                                        with a new run_id. The old request entry stays.
    TrustRefusal                     -> stop. Keep every file. A person investigates.
    never                            -> delete, repair, renumber, or reuse a run_id
```

## 11. Legacy entry points for n = 6

```
# Accepted callers and tests use these names with these arguments. Each one names n = 6
# explicitly and calls the general procedure. The bound path never calls them.
p01_n6_container_view(rules, architecture) = count_container_view(approved_case("n6"), ...)
layout_problem(work, section, anchor, reserved) = case_layout_problem(approved_case("n6"), ...)
real_trust.admit_real_ledger(section, anchor, supplied)
                                           = admit_case_ledger(approved_case("n6"), ...)
entry_problem(row, sequence, previous, sealed_run = none)
                                           = case_entry_problem(approved_case("n6"), ...)

# Accepted tests replace the name admit_real_ledger inside real_count. There, that name is
# bound to admit_case_ledger, which requires the case. So the general path cannot reach the
# legacy procedure by that name.
```

## 12. Evidence kept without shortening, BC-48A-2

The accepted dictionaries stay complete: `exception_evidence` for prepare and execute; `field` for a sealed identity; `findings` for a changed artifact; `held`, `trusted_seq`, and `trusted_head` for a supplied pair; the original evidence of candidate, STORE, and read-back refusals. The accepted inspector does the append and read-back checks. Common pins, `pins.REQUEST_BUNDLE` and `pins.RESULT_BUNDLE` among them, are read where the accepted code reads them.

## 13. Operating boundary

One coordinator at a time may use a work root, a section root, and an anchor. All cases use the same work root, so runs of different cases are also made one at a time. Concurrent use is still not verified.
