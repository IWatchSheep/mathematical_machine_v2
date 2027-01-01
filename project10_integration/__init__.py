"""PROJECT-10 Integrated Coordinator.

Interface version 1 of this repository. The frozen design in design/
is the contract. This package performs no mathematical operation,
converts no unit, guesses no missing value, and overwrites no
conflicting record.

The command ``machine`` is in ``command`` and ``__main__``. No executable
packaging lives here.
The exact exchange, the process runner, and the sorter are used and
not modified. PROJECT-01 is not imported.
"""

from project10_integration.coordinator import run_machine
from project10_integration.records import (
    ConfigurationRefusal,
    InputRejection,
    MachineRun,
    TrustRefusal,
)
from project10_integration.recover import recover

INTERFACE_VERSION = "1"

__all__ = (
    "INTERFACE_VERSION",
    "ConfigurationRefusal",
    "InputRejection",
    "MachineRun",
    "TrustRefusal",
    "recover",
    "run_machine",
)
