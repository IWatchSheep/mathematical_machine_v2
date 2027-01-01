"""The command ``machine``. README G.2, G.4.3, and G.5.10 F. ED-68-1 to ED-68-5.

    python -m project10_integration machine --config C --input D/input.json --output D/output.json

Exit codes, F.2.6 E-C and G.5.10 F:

    0  a MachineReport was written, also when a stage failed or did not run
    2  the MachineRequest was refused; an error document and problems.csv were written
    1  the trusted configuration or the trusted store is broken, or an internal
       failure; an error document was written if that was possible

Nothing is written, and only a message is given, unless the folder of the request is
proved to be a separate one: no program, store, anchor, reserved root, source, or
configuration is in it, around it, or above it. ED-70-6.

The configuration belongs to the operator, not to the request. It names one approved
case and some places. It carries no document, no digest, and no program: those are
held by this package. Nothing here is mathematics.
"""

import json
import os
import sys
import traceback
from pathlib import Path

from machine_exchange import encode_document, field, incoming, list_of, object_of
from machine_exchange import object_type, scalar, schema, tagged
from machine_runner.core import ERROR_SCHEMA, ERROR_SCHEMA_VERSION
from machine_runner.paths import (
    DIRECTORY, ORDINARY, create_exclusive, lexical_absolute, parent_path, read_ordinary,
)
from machine_sorter.support import RejectionRow, rejection_csv

from project10_integration import real_pins as pins
from project10_integration.config import refuse_configuration
from project10_integration.coordinator import run_machine
from project10_integration.real_config import _overlaps, _physical
from project10_integration.records import ConfigurationRefusal, InputRejection, MachineRun
from project10_integration.verify import READ_LIMIT

_HERE = Path(__file__).resolve().parent
_CONTAINERS = _HERE.parent / "project01_ordered_units" / "integration_design" / "data"
CONFIGURATION_LIMIT = 65536
_KEYS = {
    "interface_version": str, "case": (str, type(None)), "timeout_ms": int,
    "section_root": str, "anchor_path": str,
}
_BOUND_KEYS = {"work_root": str, "reserved_roots": list}
_HELD_KEYS = {"trusted_seq": int, "trusted_head": str}


def request_files():
    """case name: (operation key, request file). The bytes are pinned elsewhere. ED-68-2."""

    count = _HERE / "p01_count_extension_design" / "data"
    describe = _HERE / "p01_describe_design" / "data"
    table = _HERE / "p01_operations_design" / "data"
    found = {name: count / ("count_%s.request.json" % name) for name in pins.CASE_NAMES}
    found["n4_cut2"] = describe / "describe_n4_cut2.request.json"
    found["comp_31"] = describe / "describe_comp_31.request.json"
    found.update({name: table / (name + ".request.json") for name in pins.TABLE_CASE_NAMES})
    return found


def _any_case(name):
    return (
        pins.approved_case(name) or pins.approved_describe_case(name)
        or pins.approved_table_case(name)
    )


def _no_duplicates(pairs):
    found = dict(pairs)
    if len(found) != len(pairs):
        raise ValueError("duplicate key")
    return found


def _no_number(_text):
    raise ValueError("only integers are allowed")


def _held_document(path):
    """Exact bytes held by the package. A changed file fails at its pin."""

    return Path(path).read_bytes()


def read_configuration(body):
    """The configuration of ``run_machine``, or ConfigurationRefusal. ED-68-2."""

    document = parse_configuration(body)
    return document if type(document) is ConfigurationRefusal else configuration_of(document)


def parse_configuration(body):
    """The operator's document with the exact keys and types, or the refusal.

    Only after this are the places known that the command must keep away from.
    """

    malformed = refuse_configuration("malformed configuration document")
    try:
        document = json.loads(
            body.decode("utf-8"), object_pairs_hook=_no_duplicates,
            parse_float=_no_number, parse_constant=_no_number,
        )
    except (ValueError, RecursionError):
        return malformed
    if type(document) is not dict:
        return malformed
    kinds = {**_KEYS, **(_BOUND_KEYS if document.get("case") is not None else {})}
    present = set(document)
    held = present & set(_HELD_KEYS)
    if present - set(kinds) - set(_HELD_KEYS) or set(kinds) - present or len(held) == 1:
        return malformed
    for name, value in document.items():
        kind = kinds.get(name) or _HELD_KEYS[name]
        if type(value) not in (kind if type(kind) is tuple else (kind,)):
            return malformed
    if any(type(root) is not str for root in document.get("reserved_roots", ())):
        return malformed
    if document["interface_version"] != "1":
        return refuse_configuration("unsupported interface version")
    return document


def configuration_of(document):
    """The configuration of ``run_machine`` from a parsed document, or the refusal."""

    held = set(document) & set(_HELD_KEYS)
    design = _HERE / "design" / "data"
    config = {
        "mode": "real", "availability": {}, "timeout_ms": document["timeout_ms"],
        "section_root": document["section_root"], "anchor_path": document["anchor_path"],
        "coordinator_rule_bytes": _held_document(design / "p10.coordinator.rules.json"),
        "coordinator_architecture_bytes": _held_document(
            design / "p10.coordinator.architecture.json"),
        "inventory_bytes": _held_document(design / "p10.planned-inventory.json"),
        **{name: document[name] for name in held},
    }
    if document["case"] is None:
        # A real run without a bound operation. Every stage is then not-run.
        config.update({
            "coordinator_rules_sha256": pins.COORDINATOR_RULES_SHA256,
            "coordinator_architecture_sha256": pins.COORDINATOR_ARCHITECTURE_SHA256,
            "inventory_sha256": pins.INVENTORY_SHA256, "calls": {}, "runner": None,
        })
        return config
    case = _any_case(document["case"])
    if case is None:
        return refuse_configuration("unknown case")
    op = pins.operation_of(case)
    config["availability"] = {(pins.COMPONENT, op.command, "real"): "integrated"}
    config["work_root"] = document["work_root"]
    config["reserved_roots"] = tuple(document["reserved_roots"])
    config[case.rule_key] = _held_document(_CONTAINERS / (case.ruleset_id + ".rules.json"))
    config[case.architecture_key] = _held_document(
        _CONTAINERS / (case.ruleset_id + ".architecture.json"))
    request = _held_document(request_files()[case.name])
    if type(case) is pins.CountCase:
        config["count_request_bytes"] = request
    elif type(case) is pins.DescribeCase:
        config.update(describe_case=case.name, describe_request_bytes=request)
    else:
        config.update(operation_case=case.name, operation_request_bytes=request)
    return config


def _error_registry():
    """The accepted error document of the machine, as INFRA-02 reads it."""

    names = ("category", "kind", "message", "location")
    return [schema(ERROR_SCHEMA, ERROR_SCHEMA_VERSION, "ErrorReport", [
        object_type("ErrorReport", [field("errors", "required", list_of(object_of("Error")))]),
        object_type("Error", [field(name, "required", scalar("TEXT")) for name in names] + [
            field(name, "optional", scalar("INT")) for name in ("line", "column")]),
    ])]


def error_document(category, kind, message, location):
    row = {"category": category, "kind": kind, "message": message, "location": location}
    return encode_document(incoming(
        ERROR_SCHEMA, ERROR_SCHEMA_VERSION,
        tagged("ErrorReport", {"errors": (tagged("Error", row),)}),
    ), _error_registry())


def _plain(value):
    """Evidence as JSON values. It is not an exchange document. ED-6, ED-68-4."""

    if type(value) is dict:
        return {str(key): _plain(item) for key, item in value.items()}
    if type(value) in (tuple, list):
        return [_plain(item) for item in value]
    if value is None or type(value) in (str, int, bool):
        return value
    return {name: _plain(getattr(value, name)) for name in getattr(value, "__slots__", ())} \
        or repr(type(value).__name__)


def _places(input_path, output_path):
    """The one folder that both paths name, or None. ED-68-5."""

    spelled = [path.replace("\\", "/") if os.name == "nt" else path
               for path in (input_path, output_path)]
    if any(lexical_absolute(path) is None for path in spelled):
        return None
    folder = parent_path(spelled[0])
    if folder is None or spelled != [folder + "/input.json", folder + "/output.json"]:
        return None
    return folder


def _protected(config_path, document):
    """Every place that the command must keep away from. ED-70-6."""

    # The folder of this program holds its source, records, evidence, and dist.
    places = [_HERE.parent.as_posix(), parent_path(config_path)]
    places += [document["section_root"], document["anchor_path"]]
    store = parent_path(document["section_root"])
    if store is not None and store.rpartition("/")[2].lower() in pins.case_folders():
        places.append(store)
    return places + [document.get("work_root")] * ("work_root" in document) \
        + list(document.get("reserved_roots", ()))


def _marked(folder):
    """The folder, or one above it, looks like a store or an installed program."""

    while True:
        base = folder.rstrip("/") + "/"
        if any(os.path.lexists(base + name) for name in ("ledger", "sections", pins.EXECUTABLE)):
            return True
        if all(os.path.lexists(base + name) for name in (pins.MANIFEST, pins.ARTIFACT_FOLDER)):
            return True
        if parent_path(folder) == folder:
            return False
        folder = parent_path(folder)


def unsafe_folder(folder, config_path, document):
    """Why nothing may be written into the folder, or None. It changes nothing. ED-70-6."""

    places = _protected(config_path, document)
    if any(lexical_absolute(place) is None for place in places):
        return "a protected place has no exact absolute path"
    physical = {place: _physical(place) for place in [folder] + places}
    if physical[folder] is None or physical[folder][0] != DIRECTORY:
        return "it is not an ordinary folder"
    if None in physical.values():
        return "a protected place cannot be judged"
    for place in places:
        if _overlaps(folder, place, physical):
            return "it is not separate from a protected place"
    if _marked(folder):
        return "it belongs to a store or an installed program"
    try:
        names = os.listdir(folder)
    except OSError:
        return "it cannot be listed"
    if set(names) - {"input.json"}:
        return "it holds more than input.json"
    return None


def _link_name(partial, final):
    """Give the finished file its name. It fails when the name exists."""

    os.link(partial, final)
    os.unlink(partial)


class _Folder:
    """A folder that was proved safe, and its identity at that moment."""

    __slots__ = ("path", "identity")

    def __init__(self, path):
        self.path = path
        self.identity = _physical(path)

    def create(self, name, body):
        """A new file, or False. It never replaces one, and never follows an exchange."""

        return (
            type(body) is bytes and self.identity is not None
            and _physical(self.path) == self.identity
            and create_exclusive(self.path + "/" + name, body) is None
        )

    def publish(self, body):
        """A temporary name first, then the name that is trusted. E-B.2, ED-70-7."""

        partial, final = self.path + "/output.json.partial", self.path + "/output.json"
        if not self.create("output.json.partial", body) or os.path.lexists(final):
            return False
        try:
            # On Windows a rename fails when the name exists. Elsewhere it would replace.
            (os.rename if os.name == "nt" else _link_name)(partial, final)
        except OSError:
            return False
        return True


def _answer(folder, category, result):
    """Files of a refusal. The exit code comes from the caller."""

    evidence = getattr(result, "evidence", None)
    if evidence:
        folder.create("evidence.json", _json(evidence))
    kind = type(result).__name__
    if category == "input":
        rows = (RejectionRow(kind, table="MachineRequest", reason=result.reason),)
        if not folder.create("problems.csv", rejection_csv(rows)):
            return False
    location = "input.json" if category == "input" else "configuration"
    return folder.publish(error_document(category, kind, result.reason, location))


def _json(value):
    return json.dumps(_plain(value), sort_keys=True, indent=1, ensure_ascii=False).encode("utf-8")


def _nothing(reason):
    """Exit 1 with a message only. No place is known where a file may be written. ED-70-6."""

    print("machine: " + reason + ". Nothing was written.", file=sys.stderr)
    return 1


def machine(config_path, input_path, output_path):
    """One run of the coordinator from files to files. The exit code."""

    path = _places(input_path, output_path)
    if path is None:
        return _nothing("input.json and a new output.json in one folder, as absolute paths")
    if os.name == "nt":
        config_path = config_path.replace("\\", "/")
    kind, body = None, None
    if lexical_absolute(config_path) is not None:
        kind, body = read_ordinary(config_path, CONFIGURATION_LIMIT)
    if kind != ORDINARY or body is None or len(body) > CONFIGURATION_LIMIT:
        return _nothing("configuration unreadable")
    document = parse_configuration(body)
    if type(document) is ConfigurationRefusal:
        return _nothing(document.reason)
    problem = unsafe_folder(path, config_path, document)
    if problem is not None:
        return _nothing("the folder of the request is refused: " + problem)
    folder = _Folder(path)
    config = configuration_of(document)
    if type(config) is ConfigurationRefusal:
        _answer(folder, "configuration", config)
        return 1
    kind, request = read_ordinary(path + "/input.json", READ_LIMIT)
    if kind != ORDINARY or request is None or len(request) > READ_LIMIT:
        return 2 if _answer(folder, "input", InputRejection("request unreadable")) else 1
    result = run_machine(request, config)
    if type(result) is MachineRun:
        if not folder.create("evidence.json", _json(result.evidence)):
            return 1
        return 0 if folder.publish(result.report_bytes) else 1
    if type(result) is InputRejection:
        return 2 if _answer(folder, "input", result) else 1
    _answer(folder, "configuration" if type(result) is ConfigurationRefusal else "trust", result)
    return 1


def main(argv):
    """``argv`` without the program name. An unexpected exception is exit 1, and is shown."""

    if (
        len(argv) != 7 or argv[0] != "machine"
        or (argv[1], argv[3], argv[5]) != ("--config", "--input", "--output")
    ):
        print("usage: machine --config FILE --input DIR/input.json --output DIR/output.json",
              file=sys.stderr)
        return 1
    try:
        return machine(argv[2], argv[4], argv[6])
    except Exception:
        traceback.print_exc()
        return 1
