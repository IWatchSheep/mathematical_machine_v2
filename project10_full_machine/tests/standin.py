"""A stand-in launcher: the components answer in this process.

It starts no program, so nothing that uses it is native evidence. PROJECT-01
answers with its accepted published result for n, which its program gave.
"""

import hashlib
import importlib
from functools import lru_cache
from pathlib import Path

from machine_component import handle
from master_example import fixtures
from project10_full_machine.machine import Launched, fixture_document, machine_request, run_machine
from project10_full_machine.registry import Registry

ROOT = Path(__file__).resolve().parents[2]
COUNTS = ROOT / "project10_integration/p01_count_extension_design/data"
FOLDERS = {path.name[7:9]: path.name for path in ROOT.glob("project0[2-9]_*")}


@lru_cache(None)
def registry():
    return Registry()


@lru_cache(None)
def component(name):
    return importlib.import_module(FOLDERS[name[1:]] + ".component").COMPONENT


@lru_cache(None)
def every():
    return dict(fixtures.variants(), M=fixtures.master(), Twin=fixtures.twin(), Other=fixtures.other())


class StandIn:
    """``change``: stage command -> function of the Launched answer, for fault tests."""

    def __init__(self, change=None):
        self.calls, self.change = [], change or {}

    def __call__(self, program, command, bundles, container, request):
        import json
        stage = program.component + "." + command
        self.calls.append(stage)
        run = hashlib.md5(b"%d" % len(self.calls) + request).hexdigest()
        if program.component == "P01":
            n = json.loads(request)["payload"]["n"]
            made = Launched(run, "ok", "accepted", (COUNTS / ("count_n%d.result.json" % n)).read_bytes())
        else:
            out = handle(component(program.component), command, request, run)
            made = Launched(run, "ok", "accepted", out.result) if out.status == "success" else Launched(
                run, {"input-refusal": "input-error"}.get(out.status, "internal-error"), "refused", None, out.message)
        return self.change[stage](made) if stage in self.change else made


def documents(*names):
    return [fixture_document(registry(), every()[name]) for name in names]


def machine(*names, pairs=(), launcher=None):
    """(report rows, Machine, launcher) of one stand-in run."""

    import json
    given, launcher = documents(*names), launcher or StandIn()
    report, made = run_machine(registry(), launcher, machine_request(registry(), given, pairs), {hashlib.sha256(d).hexdigest(): d for d in given})
    return json.loads(report)["payload"], made, launcher


@lru_cache(None)
def cached(*names, pairs=()):
    return machine(*names, pairs=pairs)


def table(made, fixture, stage, field):
    """Rows of one published result inside a run, JSON spelling without ``type``."""

    import json
    value = json.loads(made.stages[fixture, stage].producer.data)["payload"].get(field)
    return value and [{k: v for k, v in row.items() if k != "type"} for row in value]
