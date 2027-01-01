"""The commands of the full machine.

    plan    --fixtures F1.json,F2.json [--pairs A-B] --output DIR
    machine --config C.json --input DIR/input.json --output DIR/output.json

``plan`` writes DIR/input.json (the MachineRequest) and the fixture documents by
digest. ``machine`` runs it. Exit 0: a MachineReport was written, also when a
stage was blocked or failed. Exit 2: the request was refused; output.json holds
the error report and problems.csv the same rows. Exit 1: the configuration, the
trusted rules, a path, or a program is broken. README §F.2.6 E-C and §G.5.10 F.

The flags stand in any order, each at most once. A flag given twice is a wrong
call, exit 1, and nothing is written or opened.

Every path is checked before anything is written (see ``places``): first the
paths, then the configuration, the rule pins, the request, and the programs.
Only then is the work root made. A refused call leaves no new file or folder,
except the two documents of exit 2.

The configuration is the operator's: {"programs": folder of the pinned programs,
"work_root": a new folder, "timeout_ms": integer}. It holds no digest; those are
inside this program. Every result carries a *candidate* version, 0.3.0.
"""

import json
import os
import sys
import traceback
from hashlib import sha256

from machine_exchange import fault, rejection_package

from project10_full_machine.launch import Native
from project10_full_machine.machine import execute, machine_request, prepare
from project10_full_machine.places import Folder, belongs, exact, own_folder, read, separate
from project10_full_machine.plan import PlanFault
from project10_full_machine.registry import ConfigurationFault, Registry

USAGE = (
    "usage: plan --fixtures F.json[,G.json] [--pairs A-B[,C-D]] --output DIR\n"
    "       machine --config C.json --input DIR/input.json --output DIR/output.json"
)

def _unique(pairs):
    found = dict(pairs)
    if len(found) != len(pairs):
        raise ConfigurationFault("the configuration has programs, work_root, and timeout_ms, each once")
    return found


def _configuration(path):
    try:
        found = json.loads(read(path).decode("utf-8"), object_pairs_hook=_unique)
    except (ValueError, RecursionError) as fault:
        raise ConfigurationFault("the configuration is no JSON document") if not isinstance(fault, ConfigurationFault) else fault
    kinds = {"programs": str, "work_root": str, "timeout_ms": int}
    if type(found) is not dict or set(found) != set(kinds) or any(type(found[key]) is not kind for key, kind in kinds.items()):
        raise ConfigurationFault("the configuration has programs, work_root, and timeout_ms, and nothing else")
    return found


def _refuse(folder, message):
    """Exit 2: the error report and the problems CSV. README §F.2.6 E-C."""

    packed = rejection_package([fault("type-constraint", "/payload", message=message)])
    folder.create("problems.csv", packed.csv_bytes)
    folder.publish("output.json", packed.error_bytes)
    return 2


def _own_place(folder):
    """A run folder is no installed program, no work root, and not this program's folder."""

    if belongs(folder.path):
        raise ConfigurationFault("the folder belongs to an installed program or to an earlier run: " + folder.path)
    separate(run_folder=folder.path, folder_of_this_program=own_folder())


def plan(fixtures, pairs, output):
    folder = Folder(output)
    _own_place(folder)
    if folder.names():
        raise ConfigurationFault("the output folder is not empty")
    documents = [read(name) for name in fixtures.split(",")]
    split = [tuple(pair.split("-")) for pair in pairs.split(",")] if pairs else []
    registry = Registry().open_all()
    try:
        if any(len(pair) != 2 for pair in split):
            raise PlanFault("a pair is two fixture names with one hyphen between them")
        request = machine_request(registry, documents, split)
    except PlanFault as refused:
        return _refuse(folder, str(refused))
    held = folder.folder("fixtures")
    for data in documents:
        held.create(sha256(data).hexdigest() + ".json", data)
    folder.publish("input.json", request)
    return 0


def _supplied_fixtures(folder):
    """digest -> bytes of every file in ``fixtures``. Another file there is refused."""

    if "fixtures" not in folder.names():
        return {}
    held, found = Folder(folder.path + "/fixtures"), {}
    for name in held.names():
        data = read(held.path + "/" + name)
        if name != sha256(data).hexdigest() + ".json":
            raise ConfigurationFault("fixtures/%s is not named by its digest" % name)
        found[name[:-5]] = data
    return found


def machine(config, source, output):
    source, output = exact(source), exact(output)
    path = source.rpartition("/")[0]
    if (source, output) != (path + "/input.json", path + "/output.json") or os.path.lexists(output):
        raise ConfigurationFault("input.json and a new output.json stand in one folder")
    folder = Folder(path)
    if "input.json" not in folder.names() or not set(folder.names()) <= {"input.json", "fixtures"}:
        raise ConfigurationFault("the run folder holds input.json and fixtures, and nothing else")
    settings = _configuration(config)
    _own_place(folder)
    separate(run_folder=path, work_root=settings["work_root"], program_folder=settings["programs"])
    separate(work_root=settings["work_root"], folder_of_this_program=own_folder())
    if belongs(exact(settings["work_root"]).rpartition("/")[0]):
        raise ConfigurationFault("the work root lies in an installed program or in an earlier run")
    launcher = Native(settings["programs"], settings["work_root"], settings["timeout_ms"])
    request, documents, registry = read(source), _supplied_fixtures(folder), Registry().open_all()
    try:
        planned = prepare(registry, request, documents)
    except PlanFault as refused:
        return _refuse(folder, str(refused))
    launcher.prepare(planned.programs())
    report, _machine = execute(planned, launcher, reload=launcher.reload)
    if type(report) is not bytes:
        raise ConfigurationFault("the report was refused by its own rules")
    folder.publish("output.json", report)
    return 0


def _flags(words):
    """flag -> value. A flag given twice is refused, so that no value is silently lost."""

    names = words[::2]
    for name in names:
        if names.count(name) > 1:
            raise ConfigurationFault("%s is given more than once" % name)
    return dict(zip(names, words[1::2])) if len(words) % 2 == 0 else {}


def main(argv):
    """The exit status. Anything unexpected is exit 1 and is shown."""

    try:
        words = _flags(argv[1:])
        if argv[:1] == ["plan"] and set(words) in ({"--fixtures", "--output"}, {"--fixtures", "--pairs", "--output"}):
            return plan(words["--fixtures"], words.get("--pairs"), words["--output"])
        if argv[:1] == ["machine"] and set(words) == {"--config", "--input", "--output"}:
            return machine(words["--config"], words["--input"], words["--output"])
        print(USAGE, file=sys.stderr)
    except ConfigurationFault as broken:
        print("machine: %s" % broken, file=sys.stderr)
    except Exception:  # noqa: BLE001  the one boundary of the program
        traceback.print_exc()
    return 1
