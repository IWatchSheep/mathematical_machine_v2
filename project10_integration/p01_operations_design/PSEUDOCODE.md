# Native equal-partitions, refine, and join-meet: pseudocode

Only the steps that differ from `../p01_describe_design/PSEUDOCODE.md` and `../p01_call_protection_design/PSEUDOCODE.md` are given.

```
TableCase: name, command, container and its digests, request and result digests and sizes,
           configuration keys, section root limit, folder,
           request = ((field, value or table), ...), result = ((table, rows), ...)     # ED-67-1

closed_configuration(config):
    describe keys present  -> as accepted
    operation_case or operation_request_bytes present -> closed_table_configuration    # ED-67-2
    otherwise              -> count, as accepted

closed_table_configuration(config):
    a name that is no text                 -> "malformed trusted configuration"
    no name                                -> "incomplete trusted configuration"
    a name that is not approved            -> "unknown operation case"
    keys must be exactly the common ones, operation_case, operation_request_bytes,
    and the two container keys of that case, each of its exact type

decision of the availability table:                                                    # ED-67-3
    exactly one of the five P01 commands "integrated" -> its own decision word
    two at once -> refused, as accepted
run_machine: every decision except none and "unbound" -> run_bound

request_problem(case, payload):                                                        # ED-67-4
    the fields are exactly those of the case; plain values by exact type and value;
    tables by row_differs, in order
result_problem(case, payload):
    FOR (table, rows) of case.result, in order:
        IF the found table is absent, malformed, or different:
            RETURN "<command> <table> mismatch"
    the exact bytes are compared last, as accepted

store_owner_problem(case, section_root, anchor):
    the folder must be case.folder, and may not be the folder of any other case        # AM-67-1

recover_operation(name, ...):                                                          # ED-67-5
    an unapproved name -> "unknown operation case"
    otherwise the accepted steps of recover_count, in their accepted order
```

| Decision | Choice and reason |
|---|---|
| ED-67-1 | One record type for three operations. A describe record keeps its own type, so nothing accepted is rewritten |
| ED-67-2 | One key `operation_case` for the three, because the case already says which operation it is |
| ED-67-3 | One decision word for each command, so that the word alone says what is bound |
| ED-67-4 | Tables are compared one after the other with a reason each. An empty table is stated, so an unexpected row is seen |
| ED-67-5 | One recovery entry for the three. It uses the same steps |
| Path limits | 200 less the longest path below a section root: 101 for equal-partitions, 92 for refine, 95 for join-meet. This gives 99, 108, and 105 |
