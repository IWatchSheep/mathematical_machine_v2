# Corrections of Assignments 65 to 69: pseudocode

```
run_bound(request, config, decision):
    identity = admitted_identity(config)                                       # ED-70-1, before the opening
        case from the closed configuration; the time limit, work root, section root,
        anchor, and held pair as they stand now; an immutable record, or none
    opened = open_real_configuration(config);         refusal -> return it, unchanged
    IF the opened operation is not the one of decision:  refuse, as accepted
    binding = bind_run(opened)
    admit the request; binding_problem; call_problem of the bound record    -> as accepted, in this order
    IF identity_problem(identity, binding, config):   refuse before any write  # ED-70-2
        none, or another case or request digest  -> "<operation> request pin mismatch"
        another time limit, call digest, or place -> "wrong container"
    state = RunState(places of the identity, binding)
    ...
    the held pair that the operator supplied comes from the identity

RunState:  keeps the case of its binding beside the operation                  # ED-70-3
run_refusal: also refuses when the held case or the held request digest is not the kept one
after a check has passed, the case is taken from the state, never from the held binding

new_call(): a new record from the constants; compared with them before it is handed out;
            none when the kept record or the new one is not exact              # ED-70-4

open_real_configuration:
    call    = new record;  kept, never given to the runner
    private = new record;  given to the check of the installed program
    check both before. Then, in the accepted order of reasons:
        the runner's findings            -> "artifact not approved"
        either record has changed        -> "substituted call metadata"
        the version folder is not exact  -> "artifact not approved"

finish_bound_run:
    ... final check, held state, run_refusal, encoding, as accepted ...
    make the complete result, with a copy of the attempt                       # ED-70-5
    run_refusal once more;  refuse, or return the result made before it

machine(config path, input path, output path):                                 # ED-70-6
    D = the one folder of both paths, spelled as before
    read the configuration text, outside D;  parse it
    safe_folder(D, configuration) or:  message, exit 1, NOTHING written
    from here on refusals are written as before

safe_folder:
    the configuration can be read, is well formed, and has the known version;
        without it the protected places are not known
    D is an ordinary existing folder without a link, and holds nothing but input.json
    D does not equal, contain, or lie in, by spelling and by file identity:
        the folder of this program (source, review records, evidence, dist)
        the folder of the configuration
        work root, every reserved root, section root, the folder that a case store owns, the anchor
    neither D nor a folder above it has the mark of a store or of an installed program
        (ledger; sections; project01.exe; manifest.json beside its program folder)
    any place that cannot be judged counts as unsafe
before the first write the identity of D is taken again and must be the same

publish: a link to the finished temporary file, which fails if the name exists;  # ED-70-7
    then the temporary name is removed. On Windows, the rename, which also fails.

one test class, in a fresh process:                                              # ED-70-8
    the child records [test, outcome, text] for each test, and its answer goes to a
    channel that tests do not use
    the parent accepts it only if: exit 0; exactly the agreed shape; only known outcomes;
    every expected test once and no other.  Else: every test of the class that is not
    proved is "not-run", and the process itself is a failure
outcome of a test with parts: failed, then skipped, before the others
a class or module that cannot be set up: a failure; one that skips itself: each test is skipped

state:  failed   a failure, an unexpected success, a test not run, no test at all,
                 changed source during the run, or changed evidence
        pending  otherwise, when a gate is named, a test was skipped or is an expected failure
        passed   otherwise

gate record:                                                                     # ED-70-9
    source:    digest of every file of the five packages, before and after the tests
    tests:     every identifier with its outcome
    evidence:  for each recorded native run: absent, verified, or changed
               verified = every file has the pinned digest, and each recorded output has
               the bytes that are pinned for its case
    gaps:      what is known to be missing
```
