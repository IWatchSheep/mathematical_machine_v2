"""INFRA-02 process runner.

Manifest check, one isolated process, and publication. Interface
version 1 of this repository. The approved design in design/ is the
contract. This package does not interpret a mathematical payload.

No command-line program and no executable packaging live here.
The exact exchange is used and not modified.
"""

from machine_runner.core import (
    INTERFACE_VERSION,
    Call,
    CallerFault,
    Comparison,
    Finding,
    Invocation,
    Prepared,
    Publication,
    Result,
    Runner,
    call_digest,
    call_record,
    comparison_csv,
    comparison_rows,
    decide_status,
    seal_record,
    tags_equal,
)

# ``Runner.findings`` and ``Runner.evidence`` are methods. They are not
# re-exported as functions.

__all__ = (
    "INTERFACE_VERSION",
    "Call",
    "CallerFault",
    "Comparison",
    "Finding",
    "Invocation",
    "Prepared",
    "Publication",
    "Result",
    "Runner",
    "call_digest",
    "call_record",
    "comparison_csv",
    "comparison_rows",
    "decide_status",
    "seal_record",
    "tags_equal",
)
