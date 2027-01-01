"""Test-only helpers for native equal-partitions, refine, and join-meet. Not production code.

The approved executable is never launched. The expected bytes are the data of
p01_operations_design. They are not computed from the binding.
"""

import json
from pathlib import Path

from machine_runner import core as runner_core  # noqa: F401  the guard of a test module uses it

from project10_integration import real_pins as pins
from project10_integration.tests import describe_helpers
from project10_integration.tests.describe_helpers import SIX, canonical, digest
from project10_integration.tests.real_helpers import ROOT

DATA = Path(ROOT) / "project10_integration" / "p01_operations_design" / "data"
CONTAINERS = Path(ROOT) / "project01_ordered_units" / "integration_design" / "data"
TABLES = ("equal_n6", "equal_n4_d3", "refine_n4", "joinmeet_n12")
ALL = SIX + TABLES
COMMAND = {"equal_n6": "equal-partitions", "equal_n4_d3": "equal-partitions",
           "refine_n4": "refine", "joinmeet_n12": "join-meet"}
NUMBER = {"equal_n6": 6, "equal_n4_d3": 4, "refine_n4": 4, "joinmeet_n12": 12}
BUNDLE = {"equal-partitions": "EqualPartitions", "refine": "Refine", "join-meet": "JoinMeet"}
TAG = {"equal-partitions": "E", "refine": "F", "join-meet": "J"}
FOLDER = {"equal_n6": "p01-equal-n6", "equal_n4_d3": "p01-equal-n4-d3",
          "refine_n4": "p01-refine-n4", "joinmeet_n12": "p01-joinmeet-n12"}
LIMIT = {"equal_n6": 99, "equal_n4_d3": 99, "refine_n4": 108, "joinmeet_n12": 105}
REQUEST = {name: (DATA / (name + ".request.json")).read_bytes() for name in TABLES}
RESULT = {name: (DATA / (name + ".result.json")).read_bytes() for name in TABLES}
PLANS, REPORTS = {}, {}
for _tag in TAG.values():
    for _number, _middle in (("02", ""), ("03", ".subset")):
        PLANS[_tag + _number] = (DATA / (_tag + _number + _middle + ".MachineRequest.json")).read_bytes()
        REPORTS[_tag + _number] = (
            DATA / (_tag + _number + _middle + ".MachineReport.standin.json")).read_bytes()


def containers(name):
    """The rule and architecture bytes of the container of a case."""

    stem = "p01.n%d." % NUMBER[name]
    return tuple((CONTAINERS / (stem + kind + ".json")).read_bytes()
                 for kind in ("rules", "architecture"))


def case_keys(name):
    if name not in TABLES:
        return describe_helpers.case_keys(name)
    rules, architecture = containers(name)
    n = NUMBER[name]
    return {
        "availability": {("P01", COMMAND[name], "real"): "integrated"},
        "operation_case": name, "operation_request_bytes": REQUEST[name],
        "p01_n%d_rule_bytes" % n: rules, "p01_n%d_architecture_bytes" % n: architecture,
    }


class CaseSite(describe_helpers.CaseSite):
    """A disposable site for any of the ten native cases."""

    def __init__(self, name, tail=None, length=None, **options):
        if name in TABLES and tail is None:
            tail = "/%s/section" % FOLDER[name]
        super().__init__(name, tail, length, **options)

    def config(self, **changes):
        config = {
            key: value for key, value in super(describe_helpers.CaseSite, self).config().items()
            if not key.startswith("p01_n6") and key not in ("availability", "count_request_bytes")
        }
        return {**config, **case_keys(self.name), **changes}

    def recorder(self, result=describe_helpers.OK, output=None, raises=None):
        if self.name in TABLES and output is None:
            output = RESULT[self.name]
        return super().recorder(result, output, raises)

    def run(self, scope=None, result=describe_helpers.OK, output=None, raises=None, **changes):
        if self.name in TABLES:
            scope = scope or TAG[COMMAND[self.name]] + "03"
            scope = PLANS.get(scope, scope)
        return super().run(scope, result, output, raises, **changes)


def scopes_of(name):
    if name in TABLES:
        return tuple(TAG[COMMAND[name]] + number for number in ("02", "03"))
    return ("D02", "D03") if name in describe_helpers.NAMES else ("R02", "R03")


def command_of(name):
    if name in TABLES:
        return COMMAND[name]
    return "describe" if name in describe_helpers.NAMES else "count"


def case_of(name):
    return pins.approved_table_case(name) if name in TABLES else describe_helpers.case_of(name)


def changed(name, act):
    """The correct result of a case with a changed payload, canonical again."""

    document = json.loads(RESULT[name])
    act(document["payload"])
    return canonical(document)


__all__ = (
    "ALL", "BUNDLE", "COMMAND", "DATA", "FOLDER", "LIMIT", "NUMBER", "PLANS", "REPORTS",
    "REQUEST", "RESULT", "TABLES", "TAG", "CaseSite", "canonical", "case_keys", "case_of",
    "changed", "command_of", "containers", "digest", "scopes_of",
)
