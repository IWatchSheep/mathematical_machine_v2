# machine_component — interface

**Status: version 1.0.0, shared source of the nine components that the Author accepted on 2027-01-01:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). Interface version 1.0.0. Shared infrastructure of PROJECT-02 to PROJECT-10, not a mathematical project (README §F.2.3).

It exists so that the eight new programs do not each carry their own copy of the same request handling.

| Part | Use |
|---|---|
| `Component` | the identity of one program: versions, rule documents and their pinned digests, commands, checks |
| `handle(component, command, data)` | admit the request with the accepted sorter, call the command, sort the result, run every check, encode. Returns an `Outcome`: success, input refusal, or internal failure |
| `Request`, `Result`, `Link` | rows in, rows out, and from which input row a result row comes |
| `InputError`, `located` | a refusal with its place in the document |
| `cli.main` | the process contract of README §F.2.6 E-B, E-C: exit 0, 2, 1 |
| `rules.parse`, `write_rules.py` | a readable text declaration of the tables becomes the two JSON documents the accepted sorter reads, and the column list |
| `one_document` | refuses rows whose references do not name one producer document. It reads the references only. It returns what they claim, and proves no publication (D78-01) |
| `testing` | helpers for tests only. No program uses them. `sweep` changes every supplied cell alone and lists what was still accepted |

## Order of work for one request

1. Read at most 1 MiB, and check that the working folder is the run folder.
2. Open the rule documents. A digest that is not the pinned one is an internal failure.
3. Decode, and sort through the accepted S.OP.SORT. Any fault refuses the request.
4. Call the mathematics. `InputError` is a refusal; any other error is an internal failure.
5. Sort the result with the same rules.
6. Run every check of the component on the rows. A failed check publishes nothing.
7. Write the partial output once. An existing file is never overwritten.

## Limits

- The architecture document is generated from the same declaration as the rules, so the sorter's comparison of the two (S.K9) says nothing here. The independent check is the test `test_declared_columns_are_those_of_the_readme` of each project, which reads the quoted README.
- The accepted sorter does not judge a `when` condition whose deciding column is a key column (O78-01). `key_conditions` judges those here, for requests and for results. The sorter is not changed.
- A result of more than 1 MiB is refused as an unsupported size. It is not cut.

Tests: `machine_component/tests/test_machine_component.py`.
