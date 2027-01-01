# Last boundary corrections: pseudocode

```
run_bound(request, config, decision):
    identity := admitted_identity(config)                         # unchanged, ED-70-1
    opened   := open_real_configuration(config)
    if opened is a refusal: return it                             # unchanged
    op := operation of the case of opened, or none                # an absent case gives none
    if op exists and op.decision != decision: refuse "operation selection mismatch"   # unchanged first reason
    binding := bind_run(opened)
    if opened_problem(opened): refuse "wrong container"           # E71.1, E71.2
    admit the request; check the binding, the call, the identity  # unchanged order and reasons
    if tools_problem(opened): refuse "wrong container"            # E71.3, before the first write
    continue as before

opened_problem(opened):       # exact types only. No field of them is read
    the record itself is RealOpened
    base is Opened; case is CountCase, DescribeCase, or TableCase; view is RealContainerView

bind_run(opened):
    if opened_problem(opened): return none                        # a binding check refuses none
    otherwise as before; a missing field of the view is bound as none, and is refused later

binding_problem(binding, opened):
    as before; a missing case, view, or request is treated as an empty one    # E71.2

tools_problem(opened):
    runner is exactly Runner; both registries are present

class_outcomes(ids, returncode, stdout, stderr):
    unchanged up to the tests themselves
    for every event that is not a test:
        read "PHASE (HOLDER)". PHASE is one of the four. The outcome is skipped or failed
        HOLDER of a class phase is exactly the class of ids, of a module phase exactly its module
        a set-up event together with a started test is a contradiction
        otherwise: the answer is invalid, every test not-run, failed          # E71.8
    a test without an outcome:
        skipped, with the reason of the set-up, if a set-up was skipped and no set-up failed    # E71.6
        otherwise not-run
    return tests, number started, events

state: failed if an event failed; pending if an event was skipped             # E71.7

system identity: sys.version, and os.uname() or sys.getwindowsversion()       # E71.9
```

The module of a class is the longest part of its name that is a loaded module, because discovery loaded it.
