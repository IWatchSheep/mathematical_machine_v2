"""Coordinator result records. Engineering decisions ED-3, ED-5, ED-13, ED-18."""


class ConfigurationRefusal:
    """Trusted configuration is broken. No stage is scheduled."""

    __slots__ = ("reason",)

    def __init__(self, reason):
        self.reason = reason

    def __repr__(self):
        return f"ConfigurationRefusal({self.reason!r})"


class InputRejection:
    """The MachineRequest or StagePlan is malformed. No stage is scheduled."""

    __slots__ = ("reason",)

    def __init__(self, reason):
        self.reason = reason

    def __repr__(self):
        return f"InputRejection({self.reason!r})"


class TrustRefusal:
    """Trusted store integrity failed. No completed MachineReport."""

    __slots__ = ("reason", "evidence")

    def __init__(self, reason, evidence=None):
        self.reason = reason
        self.evidence = evidence if evidence is not None else {}

    def __repr__(self):
        return f"TrustRefusal({self.reason!r})"


class MachineRun:
    """A completed coordinator report plus ED-6 evidence outside the report."""

    __slots__ = ("report_bytes", "report", "evidence")

    def __init__(self, report_bytes, report, evidence):
        self.report_bytes = report_bytes
        self.report = report
        self.evidence = evidence
