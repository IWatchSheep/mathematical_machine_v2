# Call protection: pseudocode

Only the steps that differ from `../p01_count_call_binding_design/PSEUDOCODE.md` are given. `op` is the operation of the approved case.

```
expected_call(op, work_root):                       # ED-66-1, constants only
    RETURN the eleven fields, with op.command

private_call(op, work_root):                        # ED-66-3
    RETURN a NEW call record of expected_call(op, work_root)

open_real_configuration(config):
    ... as accepted ...
    limit = the time limit that open_configuration has just checked      # ED-66-2
    call = private_call(op, work_root)
    IF call_problem(op, call, work_root):            RETURN refusal "substituted call metadata"
    problem = installed_problem(op, runner, call, work_root)             # ED-64B-1, every operation
    IF problem is "record":                          RETURN refusal "substituted call metadata"
    IF problem:                                      RETURN refusal "artifact not approved"
    IF call_problem(op, call, work_root):            RETURN refusal "substituted call metadata"
    keep call, its digest, and limit in the opened run

bind_run(opened):  the binding also holds limit; a missing value is held as None

binding_problem(binding, opened):
    ... binding, case, request, view as accepted ...
    IF binding.call is not intact:                   field "binding"
    IF opened.call has another identity:             field "call"
    IF opened.digest is not exactly the bound one:   field "digest"
    IF the bound limit is no int, or opened.timeout_ms or config["timeout_ms"]
       is not exactly the bound one:                 field "timeout_ms"   # last, ED-66-2

run_refusal(state, opened, private = none):
    refused = binding_problem of the held binding
    IF none, and (the trusted record is not intact, or the held digest or limit is not the
       trusted one, or private is given and differs from the constants):
        refuse "<operation> case not approved", field "binding"

invoke(opened, state, ...):
    private = new record, or refuse when the trusted one is not intact
    findings = runner.verify_artifact(private);      damage first, as accepted
    run_refusal(state, opened, private)
    private = new record
    prepared = runner.prepare(private, input, state.limit, state.digest)
    run_refusal(state, opened, private); compare the sealed invocation with constants and the values just checked
    run_refusal(state, opened, private); execute once
    run_refusal(state, opened, private); compare the execution record the same way
    ... output as accepted ...

final check: a new record, checked against state.root; none -> "not-checked", as ED-64B-3
evidence:    digest and limit of the state
```
