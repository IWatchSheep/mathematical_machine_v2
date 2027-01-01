"""The one adapter shared by the component executables of PROJECT-02 to PROJECT-09.

Infrastructure only. It contains no mathematics and it is not an eleventh
project (README §F.2.6 E-G.1: one shared package instead of ten copies).
Candidate of Assignments 77 to 79. It uses the accepted exchange, runner paths, and
sorter and changes none of them.
"""

from machine_component.adapter import (
    Component, InputError, Link, Outcome, Request, Result, handle, located, one_document,
)
from machine_component.rules import RulesFault, build, parse

INTERFACE_VERSION = "1.0.0"

__all__ = (
    "INTERFACE_VERSION", "Component", "InputError", "Link", "Outcome", "Request",
    "Result", "RulesFault", "build", "handle", "located", "one_document",
    "parse",
)
