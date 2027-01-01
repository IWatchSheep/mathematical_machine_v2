# Command, demonstration, and verification entry points: pseudocode

```
machine --config C --input D/input.json --output D/output.json                    # ED-68-1

places:                                                                           # ED-68-5
    both paths absolute, both in one ordinary folder D, with exactly these names
    none of output.json, output.json.partial, problems.csv, evidence.json exists
    otherwise: a message, exit 1, nothing written

configuration:                                                                    # ED-68-2
    C is an ordinary file outside D, of at most 65,536 bytes; JSON without
    duplicate keys or fractions; exactly: interface_version "1", case (a name or null),
    timeout_ms, section_root, anchor_path, with a case also work_root and reserved_roots,
    and optionally trusted_seq and trusted_head together
    rules, inventory, and the request of the case are read from the package;
    their digests are constants in the code, so a changed file is refused
    case null -> a real run with nothing integrated
    refused -> error document, exit 1

request = D/input.json; unreadable -> refused as an input
result = run_machine(request, configuration)

exit codes:                                                                       # ED-68-3
    MachineRun            evidence.json, then output.json = the exact report bytes; 0
    InputRejection        problems.csv, then output.json = error document; 2
    ConfigurationRefusal  output.json = error document; 1
    TrustRefusal          evidence.json if there is any, output.json = error document; 1
    a needed file cannot be written, or an unexpected exception (shown): 1

evidence.json is the ED-6 evidence as plain JSON. It is not an exchange document.   # ED-68-4
output.json is written last: output.json.partial, then the name.                    # ED-68-5

demonstration:                                                                      # ED-68-6
    compile the labeled test process; run T28, T05, and T01; compare the status and
    counts with fixed expectations; read every stored section again; exit 0 only
    if everything is as expected

run_tests(packages):                                                                # ED-68-8
    find every test; run each class in a fresh process, in parallel
    a process that ends without an answer is a failure
state = failed when a test failed, when a discovered test did not run, or when none exists;
        otherwise pending when a gate is named; otherwise passed

verify_component(P01)       PROJECT-01's own tests                                  # ED-68-7
verify_component(P02..P09)  pending; no test and no artifact exist
verify_connection(edge)     pending until both of its components exist              # ED-68-9
verify_integrated()         PROJECT-01, the three infrastructure suites, PROJECT-10
verify_complete()           the same tests, with every F.6 and F.8 gate             # ED-68-10
```

**ED-68-10.** The gates are named one by one, and the function has no branch that removes one. `verify_complete` can therefore not say `passed` before someone changes this list in a reviewed change.
