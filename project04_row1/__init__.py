"""PROJECT-04: Row 1 and boundary preservation. Candidate of Assignments 77 to 79."""

from project04_row1.core import (
    COLUMN_LIMIT, Alignment, GroupSpan, Piece, Row1, TerminalSpan, build_row1,
    finish_line, terminal,
)

INTERFACE_VERSION = "0.3.0"

__all__ = (
    "COLUMN_LIMIT", "INTERFACE_VERSION", "Alignment", "GroupSpan", "Piece", "Row1",
    "TerminalSpan", "build_row1", "finish_line", "terminal",
)
