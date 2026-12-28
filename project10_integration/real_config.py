"""Real P01.count availability, trusted configuration, and installed identity.

ED-37-6, ED-37-7, ED-37B-1, ED-37B-2, ED-37B-3. Everything here only reads.
The cases n = 1, 4, and 12 follow p01_count_extension_design.
"""

import hashlib
import os

from machine_exchange import Document
from machine_runner import CallerFault, Runner, call_digest, call_record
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
    """``bound``, ``unbound``, or ConfigurationRefusal. Read once, before any pin."""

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
    if any(value == "integrated" and key != own for key, value in real.items()):
        return refuse_configuration("foreign integrated command")
    # An absent key is an ordinary answer. ED-37C-1.
    return BOUND if real.get(own) == "integrated" else UNBOUND


def real_availability(stage, decision):
    """Scheduling gate. It uses the one decision and does not read the table."""

    if decision == BOUND and (stage["component"], stage["command"]) == (
        pins.COMPONENT, pins.COMMAND,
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
_PASSED = (
    "mode", "availability", "timeout_ms", "section_root", "anchor_path",
    "coordinator_rule_bytes", "coordinator_architecture_bytes", "inventory_bytes",
)


def closed_configuration(config):
    """The selected case, or ConfigurationRefusal. Closed key set and exact types."""

    if type(config) is not dict:
        return refuse_configuration("incomplete trusted configuration")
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
    for bundle, role in ((pins.REQUEST_BUNDLE, "input"), (pins.RESULT_BUNDLE, "output")):
        section = index["sections"].get(bundle)
        if (
            section is None
            or section["role"] != role
            or section["owner"] != pins.COMPONENT
            or section["command"] != pins.COMMAND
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
    """The path names the case that owns the store. ED-48A-1, ED-48A-2.

    ``anchor_path`` is None in recovery. None is returned when the paths belong
    to the case. This holds for an empty store, before any ledger entry exists.
    """

    if not pins.is_approved(case):
        return "store owner"
    folders = {pins.approved_case(name).folder for name in pins.CASE_NAMES}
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


def installed_problem(runner, call):
    """Exact installed identity. None when intact. ED-37B-7. Never repairs."""

    findings = runner.verify_artifact(call)
    if len(findings) != 0:
        return "artifact"
    version_root = parent_path(call.artifact_path)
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


class RealOpened:
    """Admitted bound configuration. ``base`` is the accepted Opened record."""

    __slots__ = (
        "base", "config", "view", "request_registry", "result_registry",
        "runner", "call", "digest", "request_bytes", "case",
    )


def open_real_configuration(config):
    """RealOpened, or ConfigurationRefusal before any write or launch."""

    case = closed_configuration(config)
    if type(case) is ConfigurationRefusal:
        return case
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
    request_registry = generated_registry(rules, pins.REQUEST_BUNDLE)
    if type(request_registry) is ConfigurationRefusal:
        return request_registry
    result_registry = generated_registry(rules, pins.RESULT_BUNDLE)
    if type(result_registry) is ConfigurationRefusal:
        return result_registry

    request_bytes = config["count_request_bytes"]
    if sha256(request_bytes) != case.request_sha256:
        return refuse_configuration("count request pin mismatch")
    decoded = decode_exact(request_bytes, request_registry)
    if type(decoded) is ConfigurationRefusal:
        return decoded
    if type(decoded) is not Document:
        return refuse_configuration("count request rejected")
    payload = payload_of(decoded)
    if payload.get("n") != case.n:
        return refuse_configuration("count request pin mismatch")
    if payload.get("sources"):
        return refuse_configuration("nonempty SourceRefs not admitted")

    work_root = config["work_root"]
    section_root = config["section_root"]
    if case_layout_problem(
        case, work_root, section_root, config["anchor_path"], config["reserved_roots"],
    ) is not None:
        return refuse_configuration("unsafe path")
    version_root = work_root + pins.VERSION_ROOT
    try:
        # The coordinator owns the real Runner. ED-37B-3.
        runner = Runner(result_registry, [work_root, section_root])
        call = call_record(
            approved_root=work_root,
            artifact_path=version_root + "/" + pins.ARTIFACT_FOLDER,
            artifact_version=pins.ARTIFACT_VERSION,
            command=pins.COMMAND,
            component=pins.COMPONENT,
            executable_path=pins.EXECUTABLE,
            interface_version=pins.COMPONENT_INTERFACE_VERSION,
            manifest_path=version_root + "/" + pins.MANIFEST,
            manifest_sha256=pins.MANIFEST_SHA256,
            schema=pins.SCHEMA,
            schema_version=pins.SCHEMA_VERSION,
        )
    except CallerFault:
        return refuse_configuration("substituted call metadata")
    if installed_problem(runner, call) is not None:
        return refuse_configuration("artifact not approved")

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
    return opened
