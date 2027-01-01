"""Real P01.count availability, trusted configuration, and installed identity.

ED-37-6, ED-37-7, ED-37B-1, ED-37B-2, ED-37B-3. Everything here only reads.
The cases n = 1, 4, and 12 follow p01_count_extension_design.
"""

import hashlib
import os

from machine_exchange import Document
from machine_runner import Call, CallerFault, Runner, call_digest, call_record
from machine_runner.paths import (
    ABSENT,
    DIRECTORY,
    ORDINARY,
    UNKNOWN,
    file_identity,
    inside_root,
    inspect_stat,
    lexical_absolute,
    parent_path,
    same_identity,
)
from machine_sorter import check
from machine_sorter.container import index_rules, open_container, read_rules
from machine_sorter.support import Container

from project10_integration import real_pins as pins
from project10_integration.config import (
    decode_exact,
    generated_registry,
    open_configuration,
    refuse_configuration,
    sha256,
)
from project10_integration.real_describe import (
    describe_request_problem,
    table_request_problem,
)
from project10_integration.records import ConfigurationRefusal
from project10_integration.registry import real_unavailability
from project10_integration.report import payload_of
from project10_integration.verify import _kind, _listdir

BOUND = "bound"
UNBOUND = "unbound"

_ALLOWED = {
    None: frozenset({"integrated", "not-integrated", "unavailable", "fixture-only"}),
    "real": frozenset({"integrated", "not-integrated", "unavailable"}),
    "fixture": frozenset({"fixture-only", "unavailable"}),
}


def normalize_real_availability(table):
    """The decision of one operation, ``unbound``, or ConfigurationRefusal.

    Read once, before any pin.
    """

    if type(table) is not dict:
        return refuse_configuration("malformed availability")
    plain = {}
    real = {}
    for key, value in table.items():
        if (
            type(key) is not tuple
            or len(key) not in (2, 3)
            or any(type(part) is not str for part in key)
        ):
            return refuse_configuration("malformed availability")
        qualifier = key[2] if len(key) == 3 else None
        if len(key) == 3 and qualifier not in ("real", "fixture"):
            return refuse_configuration("malformed availability")
        if type(value) is not str or value not in _ALLOWED[qualifier]:
            return refuse_configuration("malformed availability")
        if qualifier is None:
            plain[key] = value
        elif qualifier == "real":
            real[key[:2]] = value
    if any(plain.get(key, value) != value for key, value in real.items()):
        return refuse_configuration("conflicting availability keys")
    if any(value == "integrated" and key not in real for key, value in plain.items()):
        return refuse_configuration("legacy availability cannot bind")
    own = (pins.COMPONENT, pins.COMMAND)
    integrated = {key for key, value in real.items() if value == "integrated"}
    # One run has one operation. Both together are refused. AM-61-1.
    for decision, command in pins.commands_by_decision().items():
        if decision != BOUND and integrated == {(pins.COMPONENT, command)}:
            return decision
    if integrated - {own}:
        return refuse_configuration("foreign integrated command")
    # An absent key is an ordinary answer. ED-37C-1.
    return BOUND if real.get(own) == "integrated" else UNBOUND


def real_availability(stage, decision):
    """Scheduling gate. It uses the one decision and does not read the table."""

    command = pins.commands_by_decision().get(decision)
    if command is not None and (stage["component"], stage["command"]) == (
        pins.COMPONENT, command,
    ):
        return "proceed", None
    return "not-run", real_unavailability(stage["component"])


_FIELDS = {
    "mode": str,
    "availability": dict,
    "timeout_ms": int,
    "work_root": str,
    "section_root": str,
    "anchor_path": str,
    "reserved_roots": tuple,
    "coordinator_rule_bytes": bytes,
    "coordinator_architecture_bytes": bytes,
    "inventory_bytes": bytes,
    "count_request_bytes": bytes,
}
# The container keys select the case. Exactly one pair is given. ED-48-3.
_CASE_KEYS = {
    name: (pins.approved_case(name).rule_key, pins.approved_case(name).architecture_key)
    for name in pins.CASE_NAMES
}
_CONTAINER_FIELDS = {key: bytes for keys in _CASE_KEYS.values() for key in keys}
_HELD = {"trusted_seq": int, "trusted_head": str}
# A describe configuration names its case, because p01.n4 also serves a count. ED-61-6.
_DESCRIBE_FIELDS = {
    **{name: kind for name, kind in _FIELDS.items() if name != "count_request_bytes"},
    "describe_case": str, "describe_request_bytes": bytes,
    "p01_n4_rule_bytes": bytes, "p01_n4_architecture_bytes": bytes,
}
# The other three operations name their case too. The container is that of its n. ED-67-2.
_TABLE_FIELDS = {
    **{name: kind for name, kind in _FIELDS.items() if name != "count_request_bytes"},
    "operation_case": str, "operation_request_bytes": bytes,
}
_PASSED = (
    "mode", "availability", "timeout_ms", "section_root", "anchor_path",
    "coordinator_rule_bytes", "coordinator_architecture_bytes", "inventory_bytes",
)


def _named_configuration_problem(config, fields):
    """Closed key set and exact types of a configuration that names its case."""

    present = set(config)
    if present - set(fields) - set(_HELD):
        return refuse_configuration("unexpected trusted configuration field")
    if set(fields) - present or len(present & set(_HELD)) == 1:
        return refuse_configuration("incomplete trusted configuration")
    for name, kind in list(fields.items()) + list(_HELD.items()):
        if name in config and type(config[name]) is not kind:
            return refuse_configuration("malformed trusted configuration")
    if any(type(root) is not str for root in config["reserved_roots"]):
        return refuse_configuration("malformed trusted configuration")
    return None


def closed_describe_configuration(config):
    """The named describe case, or ConfigurationRefusal. ED-61-6."""

    refused = _named_configuration_problem(config, _DESCRIBE_FIELDS)
    if refused is not None:
        return refused
    case = pins.approved_describe_case(config["describe_case"])
    if case is None:
        return refuse_configuration("unknown describe case")
    return case


def closed_table_configuration(config):
    """The named case of one of the three other operations, or the refusal. ED-67-2.

    An unknown name is refused after the plain keys and before the container keys,
    because only a known case says which container belongs to it.
    """

    name = config.get("operation_case")
    if "operation_case" in config and type(name) is not str:
        return refuse_configuration("malformed trusted configuration")
    case = pins.approved_table_case(name)
    if case is None:
        if "operation_case" not in config:
            return refuse_configuration("incomplete trusted configuration")
        return refuse_configuration("unknown operation case")
    refused = _named_configuration_problem(
        config, {**_TABLE_FIELDS, case.rule_key: bytes, case.architecture_key: bytes},
    )
    return case if refused is None else refused


def closed_configuration(config):
    """The selected case, or ConfigurationRefusal. Closed key set and exact types."""

    if type(config) is not dict:
        return refuse_configuration("incomplete trusted configuration")
    if "describe_case" in config or "describe_request_bytes" in config:
        return closed_describe_configuration(config)
    if "operation_case" in config or "operation_request_bytes" in config:
        return closed_table_configuration(config)
    present = set(config)
    if present - set(_FIELDS) - set(_CONTAINER_FIELDS) - set(_HELD):
        return refuse_configuration("unexpected trusted configuration field")
    touched = [name for name, keys in _CASE_KEYS.items() if present & set(keys)]
    if len(touched) > 1:
        return refuse_configuration("unexpected trusted configuration field")
    if not touched or set(_CASE_KEYS[touched[0]]) - present:
        return refuse_configuration("incomplete trusted configuration")
    if set(_FIELDS) - present or len(present & set(_HELD)) == 1:
        return refuse_configuration("incomplete trusted configuration")
    for name, kind in (
        list(_FIELDS.items()) + list(_CONTAINER_FIELDS.items()) + list(_HELD.items())
    ):
        if name in config and type(config[name]) is not kind:
            return refuse_configuration("malformed trusted configuration")
    if any(type(root) is not str for root in config["reserved_roots"]):
        return refuse_configuration("malformed trusted configuration")
    return pins.approved_case(touched[0])


class RealContainerView:
    """Byte-bearing view of one case, for inspection and recovery. ED-37B-1.

    The sorter's Container carries no rule bytes and no architecture bytes.
    """

    __slots__ = (
        "rule_bytes", "architecture_bytes", "rules_sha256",
        "architecture_sha256", "index", "ruleset_id",
    )

    def __init__(self, case, rule_bytes, architecture_bytes, index):
        self.rule_bytes = rule_bytes
        self.architecture_bytes = architecture_bytes
        self.rules_sha256 = case.rules_sha256
        self.architecture_sha256 = case.architecture_sha256
        self.index = index
        self.ruleset_id = case.ruleset_id


def container_arguments(view):
    """The four container arguments of the accepted sorter operations."""

    return {
        "rule_bytes": view.rule_bytes,
        "architecture_bytes": view.architecture_bytes,
        "rules_sha256": view.rules_sha256,
        "architecture_sha256": view.architecture_sha256,
    }


def count_container_view(case, rule_bytes, architecture_bytes):
    """The view of an approved case, or ConfigurationRefusal. ED-48-9."""

    if not pins.is_approved(case):
        return refuse_configuration("wrong container")
    if type(rule_bytes) is not bytes or type(architecture_bytes) is not bytes:
        return refuse_configuration("rule document rejected")
    if (
        sha256(rule_bytes) != case.rules_sha256
        or sha256(architecture_bytes) != case.architecture_sha256
    ):
        return refuse_configuration("ruleset-not-approved")
    container = open_container(
        rule_bytes, architecture_bytes, case.rules_sha256, case.architecture_sha256,
    )
    if type(container) is not Container:
        return refuse_configuration("rule check failed")
    index = container.index
    if (
        index["ruleset_id"] != case.ruleset_id
        or container.rules_sha256 != case.rules_sha256
        or container.architecture_sha256 != case.architecture_sha256
    ):
        return refuse_configuration("wrong container")
    op = pins.operation_of(case)
    for bundle, role in ((op.request_bundle, "input"), (op.result_bundle, "output")):
        section = index["sections"].get(bundle)
        if (
            section is None
            or section["role"] != role
            or section["owner"] != pins.COMPONENT
            or section["command"] != op.command
        ):
            return refuse_configuration("wrong container")
    return RealContainerView(case, rule_bytes, architecture_bytes, index)


def _same_index(approved, found):
    """Same exact types, values, and order at every depth.

    The depth is limited by ``approved``, so a malformed ``found`` always ends.
    """

    if type(approved) is not type(found):
        return False
    if type(approved) is dict:
        return len(approved) == len(found) and all(
            _same_index(one, two) for one, two in zip(approved.items(), found.items())
        )
    if type(approved) is tuple:
        return len(approved) == len(found) and all(map(_same_index, approved, found))
    return approved == found


def approved_view(case, view):
    """A private copy of the view when it is exactly the approved one, or None. D49-01.

    The actual bytes are checked, not only the recorded digests. The index is read
    again from the approved bytes. Nothing in the copy is shared with ``view``
    except the bytes, which cannot change.
    """

    if not pins.is_approved(case) or type(view) is not RealContainerView:
        return None
    found = {name: getattr(view, name, None) for name in RealContainerView.__slots__}
    for name in ("rule_bytes", "architecture_bytes"):
        if type(found[name]) is not bytes:
            return None
    for name, value in (
        ("ruleset_id", found["ruleset_id"]),
        ("rules_sha256", found["rules_sha256"]),
        ("architecture_sha256", found["architecture_sha256"]),
        ("rules_sha256", sha256(found["rule_bytes"])),
        ("architecture_sha256", sha256(found["architecture_bytes"])),
    ):
        if type(value) is not str or value != getattr(case, name):
            return None
    index = index_rules(read_rules(found["rule_bytes"]))
    if not _same_index(index, found["index"]):
        return None
    return RealContainerView(case, found["rule_bytes"], found["architecture_bytes"], index)


def p01_n6_container_view(rule_bytes, architecture_bytes):
    """Accepted n = 6 entry point. The bound path does not call it. ED-48-9."""

    return count_container_view(pins.approved_case("n6"), rule_bytes, architecture_bytes)


def _is_filesystem_root(path):
    """``/``, or a Windows drive root such as ``C:/``."""

    return parent_path(path) == path


def _contains(root, path):
    """Lexical containment, equality included.

    Accepted ``inside_root`` never treats a filesystem root as a container.
    Here a filesystem root contains every path on it. ED-38A-2.
    """

    if same_identity(path, root) or inside_root(path, root):
        return True
    if not _is_filesystem_root(root):
        return False
    top = path
    while not _is_filesystem_root(top):
        top = parent_path(top)
    return same_identity(top, root)


def _physical(path):
    """``(leaf kind, identities)``, or None when the path is unsafe. ED-38A-3.

    Root-down, without following a link. Every existing ancestor must be an
    ordinary directory. Absence is allowed from the first missing segment on.
    ``identities`` has one entry for the path and for each ancestor. An absent
    entry is the last existing identity and the missing segments.
    """

    chain = [path]
    while not _is_filesystem_root(chain[-1]):
        chain.append(parent_path(chain[-1]))
    chain.reverse()
    identities = []
    existing = None
    missing = ()
    kind = ABSENT
    for current in chain:
        if not missing:
            try:
                kind = inspect_stat(os.lstat(current))
            except FileNotFoundError:
                kind = ABSENT
            except OSError:
                return None
        if kind == ABSENT:
            name = current.rpartition("/")[2] or current
            missing += (name.lower() if os.name == "nt" else name,)
            identities.append((identities[-1][0] if identities else None, missing))
            continue
        # A link, a reparse point, a hard link, or a special file.
        if kind != DIRECTORY and (kind != ORDINARY or current != path):
            return None
        identity = file_identity(current)
        if identity is None or identity is UNKNOWN:
            return None
        identities.append((identity, ()))
        existing = current
    if existing is not None:
        # Another spelling of the same place, such as a substituted drive.
        try:
            real = os.path.realpath(existing, strict=True).replace("\\", "/")
        except OSError:
            return None
        if not same_identity(real, existing):
            return None
    return kind, identities


def _overlaps(left, right, physical):
    """Equal or nested in either direction, by spelling or by file identity."""

    if _contains(left, right) or _contains(right, left):
        return True
    one, two = physical[left][1], physical[right][1]
    return one[-1] in two or two[-1] in one


def _parts(path):
    return path.lower().split("/")


def store_owner_problem(case, section_root, anchor_path):
    """The path names the case that owns the store. ED-48A-1, ED-48A-2, ED-61-10.

    ``anchor_path`` is None in recovery. None is returned when the paths belong
    to the case. This holds for an empty store, before any ledger entry exists.
    """

    if not pins.is_approved(case):
        return "store owner"
    # The folder of every other case is foreign, whatever its operation. AM-61-2, AM-67-1.
    folders = pins.case_folders()
    if case.name == "n6":
        # Accepted n = 6 stores keep any other name.
        foreign = folders - {case.folder}
        used = _parts(section_root) + ([] if anchor_path is None else _parts(anchor_path))
        return "store owner" if foreign & set(used) else None
    folder, _, leaf = section_root.rpartition("/")
    above, _, name = folder.rpartition("/")
    if leaf != "section" or name != case.folder:
        return "store owner"
    if anchor_path is not None and anchor_path != folder + "/anchor.json":
        return "store owner"
    if folders & set(_parts(above)):
        return "store owner"
    # Inside another store, this folder would also make that store refuse.
    while True:
        base = folder.rstrip("/")
        if any(os.path.lexists(base + "/" + entry) for entry in ("ledger", "sections")):
            return "store owner"
        if _is_filesystem_root(folder):
            return None
        folder = parent_path(folder)


def case_layout_problem(case, work_root, section_root, anchor_path, reserved_roots):
    """The ED-37-6 root layout. None when it is admitted. Nothing is created."""

    if not pins.is_approved(case):
        return "store owner"
    version_root = work_root + pins.VERSION_ROOT
    paths = (work_root, section_root, anchor_path, version_root) + reserved_roots
    if any(lexical_absolute(path) is None for path in paths):
        return "path spelling"
    # The authorized work root is the ignored dist directory. ED-38A-1.
    if not same_identity(work_root, work_root.rpartition("/")[0] + "/" + pins.WORK_ROOT_NAME):
        return "work root is not dist"
    if len(section_root) > case.section_root_limit or len(work_root) > pins.WORK_ROOT_LIMIT:
        return "path length"
    physical = {path: _physical(path) for path in paths}
    if any(found is None for found in physical.values()):
        return "unsafe physical path"
    problem = store_owner_problem(case, section_root, anchor_path)
    if problem is not None:
        return problem
    # An anchor around the work root also surrounds the version root.
    for left, right in (
        (section_root, work_root), (section_root, anchor_path), (anchor_path, version_root),
    ):
        if _overlaps(left, right, physical):
            return "overlapping roots"
    for reserved in reserved_roots:
        if any(
            _overlaps(path, reserved, physical)
            for path in (work_root, section_root, anchor_path)
        ):
            return "reserved root"
    # Existing ordinary directories. _physical has admitted their ancestors.
    for path in (work_root, version_root, section_root):
        if physical[path][0] != DIRECTORY:
            return "not an ordinary directory"
    if _kind(parent_path(anchor_path)) != DIRECTORY:
        return "not an ordinary directory"
    if physical[anchor_path][0] == DIRECTORY:
        return "anchor is a directory"
    return None


def layout_problem(work_root, section_root, anchor_path, reserved_roots):
    """Accepted n = 6 entry point. The bound path does not call it. ED-48-9."""

    return case_layout_problem(
        pins.approved_case("n6"), work_root, section_root, anchor_path, reserved_roots,
    )


def _membership(root):
    """Relative directories, and files with their size and digest. None if unsafe."""

    folders = set()
    files = {}
    stack = [""]
    while stack:
        current = stack.pop()
        names = _listdir(root + current)
        if names is None:
            return None
        for name in names:
            relative = current + "/" + name
            kind = _kind(root + relative)
            if kind == DIRECTORY:
                folders.add(relative[1:])
                stack.append(relative)
                continue
            read_kind, identity = _hashed(root + relative)
            if read_kind != ORDINARY:
                return None
            files[relative[1:]] = identity
    return folders, files


def _hashed(path):
    """``(kind, (size, digest))``. Artifact files may exceed the store read limit."""

    if _kind(path) != ORDINARY:
        return "unsafe-path", None
    native = path.replace("/", os.sep)
    digest = hashlib.sha256()
    size = 0
    try:
        if os.stat(native).st_nlink != 1:
            return "hard-link", None
        with open(native, "rb") as handle:
            while True:
                block = handle.read(1048576)
                if not block:
                    break
                digest.update(block)
                size += len(block)
    except OSError:
        return "unsafe-path", None
    return ORDINARY, (size, digest.hexdigest())


def installed_problem(op, runner, call, work_root):
    """Exact installed identity. None when intact. ED-37B-7. Never repairs.

    ``record`` when the call record is not the approved one. ED-64B-1, ED-66-1.
    The runner has just used the record. All eleven fields are compared again
    before anything else is taken from it. The folder that is read comes from the
    admitted work root, never from the record.
    """

    findings = runner.verify_artifact(call)
    if len(findings) != 0:
        return "artifact"
    if call_problem(op, call, work_root) is not None:
        return "record"
    return version_folder_problem(work_root + pins.VERSION_ROOT)


def version_folder_problem(version_root):
    """The accepted check of the whole version folder. None when intact."""

    members = _membership(version_root)
    if members is None:
        return "membership"
    folders, files = members
    prefix = pins.ARTIFACT_FOLDER + "/"
    artifact = {
        name[len(prefix):]: value for name, value in files.items()
        if name.startswith(prefix)
    }
    if (
        folders != pins.DIRECTORIES
        or len(artifact) != pins.ARTIFACT_FILES
        or set(files) != {pins.MANIFEST} | {prefix + name for name in artifact}
    ):
        return "membership"
    if files[pins.MANIFEST] != (pins.MANIFEST_SIZE, pins.MANIFEST_SHA256):
        return "manifest"
    if artifact.get(pins.EXECUTABLE) != (pins.EXECUTABLE_SIZE, pins.EXECUTABLE_SHA256):
        return "executable"
    rows = ",".join(
        '{"path":"%s","sha256":"%s","size":%d}' % (name, artifact[name][1], artifact[name][0])
        for name in sorted(artifact)
    )
    if sha256(("[" + rows + "]").encode("utf-8")) != pins.FOLDER_SHA256:
        return "folder digest"
    return None


def expected_call(op, work_root):
    """The eleven approved fields of a call. Constants and the work root. ED-64A-1."""

    version_root = work_root + pins.VERSION_ROOT
    return {
        "approved_root": work_root,
        "artifact_path": version_root + "/" + pins.ARTIFACT_FOLDER,
        "artifact_version": pins.ARTIFACT_VERSION,
        "command": op.command,
        "component": pins.COMPONENT,
        "executable_path": pins.EXECUTABLE,
        "interface_version": pins.COMPONENT_INTERFACE_VERSION,
        "manifest_path": version_root + "/" + pins.MANIFEST,
        "manifest_sha256": pins.MANIFEST_SHA256,
        "schema": pins.SCHEMA,
        "schema_version": pins.SCHEMA_VERSION,
    }


def exact_call_fields(call):
    """A copy of the fields of an exact, complete call record, or None. ED-64A-2."""

    if type(call) is not Call:
        return None
    fields = getattr(call, "_fields", None)
    if type(fields) is not dict:
        return None
    copied = dict(fields)
    if any(type(name) is not str or type(value) is not str for name, value in copied.items()):
        return None
    if set(copied) != set(expected_call(pins.count_operation(), "")):
        return None
    return copied


def call_problem(op, call, work_root):
    """``record``, the first field that is not approved, or None."""

    fields = exact_call_fields(call)
    if fields is None:
        return "record"
    for name, value in expected_call(op, work_root).items():
        if fields[name] != value:
            return name
    return None


def private_call(op, work_root):
    """A new record of the approved fields, for one use by the runner. ED-66-3."""

    return call_record(**expected_call(op, work_root))


def request_problem(case, payload):
    """True unless the payload is the request of a case with tables."""

    if type(case) is pins.TableCase:
        return table_request_problem(case, payload)
    return describe_request_problem(case, payload)


class RealOpened:
    """Admitted bound configuration. ``base`` is the accepted Opened record."""

    __slots__ = (
        "base", "config", "view", "request_registry", "result_registry",
        "runner", "call", "digest", "request_bytes", "case", "timeout_ms",
    )


def open_real_configuration(config):
    """RealOpened, or ConfigurationRefusal before any write or launch."""

    case = closed_configuration(config)
    if type(case) is ConfigurationRefusal:
        return case
    op = pins.operation_of(case)
    counting = type(case) is pins.CountCase
    derived = {name: config[name] for name in _PASSED}
    derived.update({name: config[name] for name in _HELD if name in config})
    # Accepted open_configuration requires these two keys to exist. The bound
    # path never reads them.
    derived.update({
        "coordinator_rules_sha256": pins.COORDINATOR_RULES_SHA256,
        "coordinator_architecture_sha256": pins.COORDINATOR_ARCHITECTURE_SHA256,
        "inventory_sha256": pins.INVENTORY_SHA256,
        "calls": {},
        "runner": None,
    })
    base = open_configuration(derived)
    if type(base) is ConfigurationRefusal:
        return base

    rule_bytes = config[case.rule_key]
    architecture_bytes = config[case.architecture_key]
    if (
        sha256(rule_bytes) != case.rules_sha256
        or sha256(architecture_bytes) != case.architecture_sha256
    ):
        return refuse_configuration("ruleset-not-approved")
    checks = check(rule_bytes, architecture_bytes)
    if type(checks).__name__ != "CheckReport" or checks.passed is not True:
        return refuse_configuration("rule check failed")
    rules = read_rules(rule_bytes)
    if type(rules) is not Document:
        return refuse_configuration("rule document rejected")
    view = count_container_view(case, rule_bytes, architecture_bytes)
    if type(view) is ConfigurationRefusal:
        return view
    request_registry = generated_registry(rules, op.request_bundle)
    if type(request_registry) is ConfigurationRefusal:
        return request_registry
    result_registry = generated_registry(rules, op.result_bundle)
    if type(result_registry) is ConfigurationRefusal:
        return result_registry

    request_bytes = config[{
        pins.CountCase: "count_request_bytes", pins.DescribeCase: "describe_request_bytes",
        pins.TableCase: "operation_request_bytes",
    }[type(case)]]
    if sha256(request_bytes) != case.request_sha256:
        return refuse_configuration(op.reason_pin)
    decoded = decode_exact(request_bytes, request_registry)
    if type(decoded) is ConfigurationRefusal:
        return decoded
    if type(decoded) is not Document:
        return refuse_configuration(op.reason_rejected)
    payload = payload_of(decoded)
    if counting:
        if payload.get("n") != case.n:
            return refuse_configuration(op.reason_pin)
        if payload.get("sources"):
            return refuse_configuration("nonempty SourceRefs not admitted")
    elif request_problem(case, payload):
        return refuse_configuration(op.reason_pin)

    work_root = config["work_root"]
    section_root = config["section_root"]
    if case_layout_problem(
        case, work_root, section_root, config["anchor_path"], config["reserved_roots"],
    ) is not None:
        return refuse_configuration("unsafe path")
    try:
        # The coordinator owns the real Runner. ED-37B-3.
        runner = Runner(result_registry, [work_root, section_root])
        call = private_call(op, work_root)
        # The runner gets a record of its own, also here. The kept one is never
        # given away. ED-70-4.
        private = private_call(op, work_root)
    except CallerFault:
        return refuse_configuration("substituted call metadata")
    # Before a record is used for anything. ED-64A-1.
    if any(call_problem(op, one, work_root) is not None for one in (call, private)):
        return refuse_configuration("substituted call metadata")
    problem = installed_problem(op, runner, private, work_root)
    if problem == "record" or (
        problem != "artifact" and call_problem(op, call, work_root) is not None
    ):
        # Changed while the installed program was checked. ED-64B-2.
        return refuse_configuration("substituted call metadata")
    if problem is not None:
        return refuse_configuration("artifact not approved")
    # Again, before its digest is made.
    if call_problem(op, call, work_root) is not None:
        return refuse_configuration("substituted call metadata")

    opened = RealOpened()
    opened.base = base
    opened.config = config
    opened.view = view
    opened.request_registry = request_registry
    opened.result_registry = result_registry
    opened.runner = runner
    opened.call = call
    opened.digest = call_digest(call)
    opened.request_bytes = request_bytes
    opened.case = case
    # The number that was checked. The configuration can change later. ED-66-2.
    opened.timeout_ms = derived["timeout_ms"]
    return opened
