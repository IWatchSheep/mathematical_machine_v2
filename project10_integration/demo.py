"""Standalone demonstration of the coordinator. README C, completion gate. ED-68-6.

Run, from the repository root:

    python -m project10_integration.demo

It compiles the labeled test process with gcc in a temporary folder and shows three
things: a complete six-stage fixture run, a run in which an optional input does not
exist mathematically, and a real plan in which nothing is integrated. Fixture runs are
not real integration. No accepted program is started. The folder is removed at the end.
"""

import json
import os
import sys
import tempfile
from unittest import mock

from project10_integration import MachineRun, recover, run_machine
from project10_integration.route_stage import RuntimeContainer
from project10_integration.tests import helpers

EXPECTED = (
    # title, request, configuration, status, completed, blocked, not run
    ("six fixture stages", "T28.MachineRequest.json", "fixture", "complete", 6, 0, 0),
    ("an optional input that does not exist", "T05.MachineRequest.json", "fixture",
     "complete-with-nonexistence", 2, 0, 0),
    ("a real plan with nothing integrated", "T01.MachineRequest.json", "real", "incomplete", 0, 0, 10),
)


def show(title, result):
    """Print one report and return its MachineStatus row, or None."""

    print("\n" + title)
    if type(result) is not MachineRun:
        print("  refused: %r" % (result,))
        return None
    payload = json.loads(result.report_bytes)["payload"]
    for stage in payload["stages"]:
        print("  %-18s %-10s %s" % (stage["stage_id"], stage["schedule"], stage.get("reason", "")))
    for note in payload["notes"]:
        print("  note: " + note["text"])
    [status] = payload["status"]
    print("  status %s, processes %d, assumptions %d, limitations %d" % (
        status["status"], result.evidence["launches"], len(payload["assumptions"]),
        len(payload["limitations"])))
    return status


def recovered(result, config):
    """Every section of the run, read again from the store by its trusted head."""

    ledger = config["section_root"] + "/ledger"
    needed = []
    for number in range(1, result.evidence["seq"] + 1):
        with open("%s/%d.json" % (ledger, number), "rb") as handle:
            row = json.loads(handle.read())["payload"]
        needed.append({name: row[name] for name in ("ruleset_id", "bundle", "instance_id")})
    container = RuntimeContainer(_Opened(config))
    found = recover(config["section_root"], result.evidence["seq"], result.evidence["head"],
                    container, needed)
    return type(found) is list and len(found) == len(needed) and all(
        type(body) is bytes for body in found)


class _Opened:
    def __init__(self, config):
        for name in ("test_rule_bytes", "test_architecture_bytes", "test_rules_sha256",
                     "test_architecture_sha256"):
            setattr(self, name, config[name])


def main():
    print("PROJECT-10 coordinator demonstration. Fixture mode is not real integration.")
    good = True
    for title, request, mode, wanted, completed, blocked, not_run in EXPECTED:
        with tempfile.TemporaryDirectory() as temp:
            if mode == "fixture":
                compiled = helpers.compile_fixture(os.path.join(temp, "build"))
                if compiled is None:
                    print("The demonstration was not executed; gcc is not available")
                    return 2
                config = helpers.fixture_config(temp, compiled)
            else:
                config = helpers.real_config(temp)
            # The labeled test process answers "absent" for this plan. It is an answer.
            absent = {"P10_A_STATUS": "absent"} if request.startswith("T05") else {}
            with mock.patch.dict(os.environ, absent):
                result = run_machine(helpers.read_data(request), config)
            status = show(title, result)
            good = good and status is not None and status["status"] == wanted and all(
                value is None or status[name] == value for name, value in (
                    ("completed", completed), ("blocked", blocked), ("not_run", not_run),
                    ("failed", 0), ("routing_error", 0)))
            if good and mode == "fixture":
                again = recovered(result, config)
                print("  every stored section was read back: " + ("yes" if again else "no"))
                good = again
    print("\ndemonstration " + ("as expected" if good else "NOT as expected"))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
