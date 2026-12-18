# S14C-01b on Windows

The original `independent_review_14c.py` is unchanged. On Windows its temporary directory contains backslashes, so S14C-01b returns `unsafe-path` before a file is linked. That exit is 1. It is not a passing probe and it is not counted as a pass.

The lexical path policy refuses a backslash. `machine_sorter/tests/test_assignment_14c.py` uses a forward-slash section root. There the producer bytes are accepted, the stored section bytes are the assembled request, and the ledger writer kind is `edge`.

On Linux the original script exits 0. S14C-01b returns `accepted`.
