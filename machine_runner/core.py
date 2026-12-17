"""INFRA-02 process runner.

Translation of the frozen pseudocode in design/PSEUDOCODE.md.
Observable decisions follow design/FLOWCHART.md, including the
Assignment 10A, 10B, and 11 revision notes.

Interface version 1 of this repository. The approved design is the
contract. This module does not interpret a mathematical payload.
"""

import hashlib
import hmac
import json
import os
import secrets

from machine_exchange import (
    Document,
    RegistryFault,
    decode_document,
    field,
    list_of,
    object_of,
    object_type,
    scalar,
    schema,
    take_registry,
)
from machine_runner.paths import (
    ABSENT,
    DIRECTORY,
    ORDINARY,
    STREAM_CAP,
    UNKNOWN,
    create_exclusive,
    directory_allowed,
    file_identity,
    inside_root,
    inspect_path,
    inspect_stat,
    join_relative,
    lexical_absolute,
    lexical_relative,
    open_ordinary,
    parent_path,
    read_ordinary,
    same_identity,
    segment_ok,
    walk_ancestors,
)
from machine_runner.process import Outcome, run_process

INTERFACE_VERSION = "1"
RECORD_VERSION = "1"
ERROR_SCHEMA = "machine-exchange.error"
ERROR_SCHEMA_VERSION = "1.0.0"
_DOMAIN = b"MMV2-INFRA-02"
_STATUSES = frozenset({
    "ok", "artifact-refused", "stale-output", "start-failed", "timeout",
    "abnormal-termination", "input-error", "internal-error",
    "missing-output", "invalid-output",
})
_ID = __import__("re").compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
_HEX64 = __import__("re").compile(r"^[0-9a-f]{64}$")
_RUN = __import__("re").compile(r"^[0-9a-f]{32}$")
_VER = __import__("re").compile(
    r"^(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})\.(0|[1-9][0-9]{0,8})$"
)
_COMMIT = _HEX64
_CALL_FIELDS = (
    "approved_root", "artifact_path", "artifact_version", "command",
    "component", "executable_path", "interface_version", "manifest_path",
    "manifest_sha256", "schema", "schema_version",
)
_INVOCATION_FIELDS = (
    "artifact_path", "artifact_version", "call_manifest_sha256", "command",
    "component", "executable_path", "input_sha256", "interface_version",
    "manifest_path", "manifest_sha256", "record_version", "run_id",
    "schema", "schema_version", "timeout_ms", "work_directory",
)
_RESULT_REQUIRED = _INVOCATION_FIELDS + (
    "recording_completed", "status", "verification_completed",
)
_RESULT_OPTIONAL = ("exit_code", "output_sha256")
_MANIFEST_KEYS = frozenset({
    "artifact_version", "build_recipe", "bundled", "component", "files",
    "interface_version", "packaging_tool_version", "python_version",
    "source_commit", "verification_results",
})
_FILE_KEYS = frozenset({"path", "sha256", "size"})
_COMPARE_FIELDS = (
    "run_id", "component", "interface_version", "artifact_version",
    "command", "call_manifest_sha256", "manifest_sha256", "input_sha256",
    "schema", "schema_version", "invocation_seal", "result_seal",
    "record_sha256", "status", "exit_code", "verification_completed",
    "recording_completed", "output_sha256", "output_schema",
    "output_schema_version", "output_producer", "output_inputs",
    "canonical_output",
)
_TOKEN = object()


class CallerFault(Exception):
    """The caller record is unusable. No run identifier is allocated."""


class Call:
    """Immutable caller record. Construct it with ``call_record``."""

    __slots__ = ("_fields", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("use call_record")

    def __setattr__(self, name, value):
        raise AttributeError("a call record cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a call record cannot be changed")

    def __getattr__(self, name):
        fields = object.__getattribute__(self, "_fields")
        if name in fields:
            return fields[name]
        raise AttributeError(name)


class Invocation:
    """Sealed invocation. ``seal`` is stored beside the hashed bytes."""

    __slots__ = ("_fields", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("use seal_record")

    def __setattr__(self, name, value):
        raise AttributeError("a sealed record cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a sealed record cannot be changed")

    def __getattr__(self, name):
        fields = object.__getattribute__(self, "_fields")
        if name in fields:
            return fields[name]
        raise AttributeError(name)


class Result:
    """Sealed terminal result. Omitted fields are absent, not None."""

    __slots__ = ("_fields", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("use seal_record")

    def __setattr__(self, name, value):
        raise AttributeError("a sealed record cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a sealed record cannot be changed")

    def __getattr__(self, name):
        fields = object.__getattribute__(self, "_fields")
        if name in fields:
            return fields[name]
        raise AttributeError(name)


class Finding:
    """One numbered finding. ``source`` is artifact, run, or publication."""

    __slots__ = ("number", "kind", "source", "path", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("findings are returned by the runner")

    def __setattr__(self, name, value):
        raise AttributeError("a finding cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a finding cannot be changed")


class Comparison:
    """One of the twenty-three publication rows."""

    __slots__ = ("number", "field", "expected", "actual", "match", "reason", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("comparisons are returned by the runner")

    def __setattr__(self, name, value):
        raise AttributeError("a comparison cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a comparison cannot be changed")


class Prepared:
    """One prepare. ``invocation`` is None when the run was not sealed."""

    __slots__ = ("run_id", "invocation", "findings", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("prepare returns a prepared record")

    def __setattr__(self, name, value):
        raise AttributeError("a prepared record cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a prepared record cannot be changed")


class Publication:
    """Publication evidence. ``rows`` has exactly twenty-three comparisons."""

    __slots__ = (
        "accepted", "rows", "findings", "csv", "destination_unchanged", "_token",
    )

    def __init__(self, *args, **kwargs):
        raise TypeError("publish returns a publication record")

    def __setattr__(self, name, value):
        raise AttributeError("a publication record cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a publication record cannot be changed")


def _install(cls, fields):
    record = object.__new__(cls)
    object.__setattr__(record, "_fields", dict(fields))
    object.__setattr__(record, "_token", _TOKEN)
    return record


def _install_finding(number, kind, source, path):
    record = object.__new__(Finding)
    object.__setattr__(record, "number", number)
    object.__setattr__(record, "kind", kind)
    object.__setattr__(record, "source", source)
    object.__setattr__(record, "path", path)
    object.__setattr__(record, "_token", _TOKEN)
    return record


def _install_comparison(number, field_name, expected, actual, match, reason):
    record = object.__new__(Comparison)
    object.__setattr__(record, "number", number)
    object.__setattr__(record, "field", field_name)
    object.__setattr__(record, "expected", expected)
    object.__setattr__(record, "actual", actual)
    object.__setattr__(record, "match", match)
    object.__setattr__(record, "reason", reason)
    object.__setattr__(record, "_token", _TOKEN)
    return record


def _number(rows):
    return tuple(
        _install_finding(index, kind, source, path)
        for index, (kind, source, path) in enumerate(rows, 1)
    )


def _fault(message):
    raise CallerFault(message)


def _text(value, pattern=None):
    if type(value) is not str:
        return False
    if pattern is not None and pattern.fullmatch(value) is None:
        return False
    return True


def canonical_json(mapping):
    """UTF-8 JSON, sorted keys, no insignificant whitespace."""

    if type(mapping) is not dict:
        _fault("a record is an object")
    for value in mapping.values():
        if type(value) is bool or type(value) is str:
            continue
        if type(value) is int:
            continue
        _fault("a record value is a string, boolean, or integer")
    try:
        encoded = json.dumps(
            mapping, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        ).encode("utf-8")
    except (TypeError, ValueError, UnicodeError):
        _fault("a record is not canonical JSON")
    return encoded


def _decode_tag(text):
    if not _text(text, _HEX64):
        return None
    try:
        raw = bytes.fromhex(text)
    except ValueError:
        return None
    if raw.hex() != text or len(raw) != 32:
        return None
    return raw


def tags_equal(left, right):
    """Compare all 32 bytes. Do not stop at the first difference."""

    if type(left) is not bytes or type(right) is not bytes:
        return False
    if len(left) != 32 or len(right) != 32:
        return False
    accumulator = 0
    for index in range(32):
        accumulator |= left[index] ^ right[index]
    return accumulator == 0


def _hmac(key, domain, signed):
    message = _DOMAIN + b"\x00" + domain.encode("ascii") + b"\x00" + canonical_json(signed)
    return hmac.new(key, message, hashlib.sha256).digest()


def seal_record(key, domain, fields):
    """Seal one invocation or result. The key is not written into the record."""

    if type(key) is not bytes or len(key) != 32:
        _fault("the seal key is 32 bytes")
    if domain not in ("invocation", "result"):
        _fault("the seal domain is invocation or result")
    if type(fields) is not dict:
        _fault("a record is an object")
    if "seal" in fields or "record_sha256" in fields:
        _fault("seal and record_sha256 are not caller fields")
    body = _checked_body(domain, fields)
    record_sha = hashlib.sha256(canonical_json(body)).hexdigest()
    signed = dict(body)
    signed["record_sha256"] = record_sha
    tag = _hmac(key, domain, signed)
    signed["seal"] = tag.hex()
    cls = Invocation if domain == "invocation" else Result
    return _install(cls, signed)


def _checked_body(domain, fields):
    if domain == "invocation":
        required = _INVOCATION_FIELDS
        optional = ()
    else:
        required = _RESULT_REQUIRED
        optional = _RESULT_OPTIONAL
    allowed = set(required) | set(optional)
    if not set(required) <= set(fields) or not set(fields) <= allowed:
        _fault("a sealed record is incomplete or has an unknown field")
    body = {}
    for name in required:
        body[name] = fields[name]
    for name in optional:
        if name in fields:
            body[name] = fields[name]
    if body["record_version"] != RECORD_VERSION:
        _fault("record_version is 1")
    if not _text(body["run_id"], _RUN):
        _fault("run_id is 32 lowercase hex digits")
    for name in (
        "call_manifest_sha256", "manifest_sha256", "input_sha256",
    ):
        if not _text(body[name], _HEX64):
            _fault("a digest is 64 lowercase hex digits")
    for name in ("interface_version", "artifact_version", "schema_version"):
        if not _text(body[name], _VER):
            _fault("a version is X.Y.Z")
    for name in ("command", "component", "schema"):
        if not _text(body[name], _ID):
            _fault("an identifier is not legal")
    for name in (
        "artifact_path", "manifest_path", "executable_path", "work_directory",
    ):
        if type(body[name]) is not str or body[name] == "":
            _fault("a path is a string")
    timeout = body["timeout_ms"]
    if type(timeout) is not int or not 1 <= timeout <= 86400000:
        _fault("timeout_ms is an integer from 1 through 86400000")
    if domain == "result":
        if body["status"] not in _STATUSES:
            _fault("status is not one of the ten")
        if type(body["verification_completed"]) is not bool:
            _fault("verification_completed is a boolean")
        if type(body["recording_completed"]) is not bool:
            _fault("recording_completed is a boolean")
        if "exit_code" in body:
            code = body["exit_code"]
            if type(code) is not int or not 0 <= code <= 4294967295:
                _fault("exit_code is an integer from 0 through 4294967295")
        if "output_sha256" in body and not _text(body["output_sha256"], _HEX64):
            _fault("output_sha256 is 64 lowercase hex digits")
    return body


def call_record(**fields):
    """Copy the caller's fields into an immutable call record."""

    if set(fields) != set(_CALL_FIELDS):
        _fault("a call record is incomplete or has an unknown field")
    if type(fields["approved_root"]) is not str or lexical_absolute(fields["approved_root"]) is None:
        _fault("approved_root is not an absolute path")
    if lexical_absolute(fields["artifact_path"]) is None:
        _fault("artifact_path is not an absolute path")
    if lexical_absolute(fields["manifest_path"]) is None:
        _fault("manifest_path is not an absolute path")
    if lexical_relative(fields["executable_path"]) is None:
        _fault("executable_path is not a relative path")
    for name in ("artifact_version", "interface_version", "schema_version"):
        if not _text(fields[name], _VER):
            _fault("a version is X.Y.Z")
    for name in ("command", "component", "schema"):
        if not _text(fields[name], _ID):
            _fault("an identifier is not legal")
    if not _text(fields["manifest_sha256"], _HEX64):
        _fault("manifest_sha256 is 64 lowercase hex digits")
    copied = {name: fields[name] for name in _CALL_FIELDS}
    return _install(Call, copied)


def call_digest(call):
    """SHA-256 of the canonical call fields. The digest is not inside them."""

    if type(call) is not Call:
        _fault("a call record is required")
    mapping = {name: call._fields[name] for name in _CALL_FIELDS}
    return hashlib.sha256(canonical_json(mapping)).hexdigest()


def _record_bytes(record):
    data = {
        key: value
        for key, value in record._fields.items()
        if key != "seal"
    }
    return canonical_json(data)


def _same_member(left, right):
    if type(left) is not type(right):
        return False
    left_tag = _decode_tag(left.seal)
    right_tag = _decode_tag(right.seal)
    if not tags_equal(left_tag, right_tag):
        return False
    return _record_bytes(left) == _record_bytes(right)


def _spell(value):
    if value is None:
        return ""
    if value is True:
        return "true"
    if value is False:
        return "false"
    if type(value) is int:
        return str(value)
    if type(value) is str:
        return value
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _row(number, field_name, expected, actual):
    if expected is None or actual is None:
        return _install_comparison(
            number, field_name,
            "" if expected is None else expected,
            "" if actual is None else actual,
            False, "unavailable",
        )
    matched = expected == actual
    return _install_comparison(
        number, field_name, expected, actual, matched,
        "match" if matched else "mismatch",
    )


def _csv_cell(text):
    if any(char in text for char in ',"'):
        return '"' + text.replace('"', '""') + '"'
    return text


def comparison_csv(rows):
    lines = ["field,expected,actual,match,reason"]
    for item in rows:
        cells = (
            item.field, item.expected, item.actual,
            "true" if item.match else "false", item.reason,
        )
        lines.append(",".join(_csv_cell(cell) for cell in cells))
    return "\n".join(lines) + "\n"


def _snapshot_document(snapshot, registry):
    if type(snapshot) is not bytes:
        return None
    decoded = decode_document(snapshot, registry)
    if type(decoded) is not Document or decoded.canonical != snapshot:
        return None
    return decoded


def comparison_rows(key, ledger_invocation, ledger_result, presented_result,
                    offered, snapshot, registry):
    """The twenty-three rows. Membership is not one of them."""

    if type(key) is not bytes or len(key) != 32:
        _fault("the seal key is 32 bytes")
    if type(presented_result) is not Result:
        _fault("a result record is required")
    if type(offered) is not bytes:
        _fault("offered bytes are bytes")
    if ledger_invocation is not None and type(ledger_invocation) is not Invocation:
        _fault("an invocation record is required")
    if ledger_result is not None and type(ledger_result) is not Result:
        _fault("a result record is required")
    rows = []
    for name in _COMPARE_FIELDS[:10]:
        actual = presented_result._fields.get(name)
        if ledger_invocation is None or name not in ledger_invocation._fields:
            expected = None
            actual_spelled = None if actual is None else _spell(actual)
        else:
            expected = _spell(ledger_invocation._fields[name])
            actual_spelled = _spell(actual) if actual is not None else None
        rows.append((name, expected, actual_spelled))
    if ledger_invocation is None:
        rows.append(("invocation_seal", None, None))
    else:
        signed = {
            key_name: value
            for key_name, value in ledger_invocation._fields.items()
            if key_name != "seal"
        }
        expected = _hmac(key, "invocation", signed).hex()
        rows.append(("invocation_seal", expected, ledger_invocation.seal))
    if ledger_result is None:
        rows.append(("result_seal", None, None))
    else:
        signed = {
            key_name: value
            for key_name, value in ledger_result._fields.items()
            if key_name != "seal"
        }
        expected = _hmac(key, "result", signed).hex()
        rows.append(("result_seal", expected, ledger_result.seal))
    body = {
        key_name: value
        for key_name, value in presented_result._fields.items()
        if key_name not in ("seal", "record_sha256")
    }
    rows.append((
        "record_sha256",
        hashlib.sha256(canonical_json(body)).hexdigest(),
        presented_result.record_sha256,
    ))
    rows.append(("status", "ok", _spell(presented_result.status)))
    if "exit_code" in presented_result._fields:
        rows.append(("exit_code", "0", _spell(presented_result.exit_code)))
    else:
        rows.append(("exit_code", "0", None))
    rows.append((
        "verification_completed", "true",
        _spell(presented_result.verification_completed),
    ))
    rows.append((
        "recording_completed", "true",
        _spell(presented_result.recording_completed),
    ))
    offered_digest = hashlib.sha256(offered).hexdigest()
    if type(snapshot) is bytes:
        rows.append((
            "output_sha256", hashlib.sha256(snapshot).hexdigest(), offered_digest,
        ))
    else:
        rows.append(("output_sha256", None, offered_digest))
    document = _snapshot_document(snapshot, registry) if ledger_invocation is not None else None
    if ledger_invocation is None:
        for name in (
            "output_schema", "output_schema_version",
            "output_producer", "output_inputs",
        ):
            rows.append((name, None, None))
    else:
        schema_actual = None if document is None else document.schema
        version_actual = None if document is None else document.schema_version
        rows.append(("output_schema", ledger_invocation.schema, schema_actual))
        rows.append((
            "output_schema_version", ledger_invocation.schema_version, version_actual,
        ))
        expected_producer = _spell([
            ledger_invocation.component,
            ledger_invocation.interface_version,
            ledger_invocation.artifact_version,
        ])
        expected_inputs = _spell([
            ["input.json", ledger_invocation.input_sha256],
        ])
        if document is None or document.provenance is None:
            rows.append(("output_producer", expected_producer, None))
            rows.append(("output_inputs", expected_inputs, None))
        else:
            producer = document.provenance
            rows.append((
                "output_producer", expected_producer,
                _spell([
                    producer.component, producer.interface_version,
                    producer.artifact_version,
                ]),
            ))
            rows.append((
                "output_inputs", expected_inputs,
                _spell([
                    [item.name, item.sha256] for item in producer.inputs
                ]),
            ))
    if type(snapshot) is bytes and offered == snapshot:
        rows.append(("canonical_output", "true", "true"))
    else:
        rows.append(("canonical_output", "true", "false"))
    if len(rows) != 23:
        _fault("publication evidence has 23 rows")
    return tuple(
        _row(index, name, expected, actual)
        for index, (name, expected, actual) in enumerate(rows, 1)
    )


def decide_status(outcome):
    """Map a reaped process onto a status before any output file is read.

    Returns ``(status, exit_code or None)``. A ``None`` status means the
    exit is 0, 1, or 2 and the output may be judged. Timeout omits the
    exit code, including when the kill is reported as a signal.
    """

    if type(outcome) is not Outcome:
        _fault("a process outcome is required")
    if outcome.start_failed:
        return "start-failed", None
    if outcome.timed_out:
        return "timeout", None
    code = outcome.exit_code
    observed = code if type(code) is int else None
    if outcome.cleanup_incomplete:
        if outcome.signaled:
            return "abnormal-termination", None
        return "abnormal-termination", observed
    if outcome.signaled or observed is None:
        return "abnormal-termination", None
    if observed not in (0, 1, 2):
        return "abnormal-termination", observed
    return None, observed


def _error_registry():
    error = object_type("Error", [
        field("category", "required", scalar("TEXT")),
        field("kind", "required", scalar("TEXT")),
        field("message", "required", scalar("TEXT")),
        field("location", "required", scalar("TEXT")),
        field("line", "optional", scalar("INT")),
        field("column", "optional", scalar("INT")),
    ])
    report = object_type("ErrorReport", [
        field("errors", "required", list_of(object_of("Error"))),
    ])
    return [schema(
        ERROR_SCHEMA, ERROR_SCHEMA_VERSION, "ErrorReport", [report, error],
    )]


def _reject_constant(name):
    raise ValueError(name)


def _strict_json(data):
    if type(data) is not bytes or len(data) > STREAM_CAP:
        return None
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return None

    def pairs(items):
        obj = {}
        for key, value in items:
            if type(key) is not str or key in obj:
                raise ValueError("duplicate")
            obj[key] = value
        return obj

    try:
        value = json.loads(
            text, object_pairs_hook=pairs, parse_constant=_reject_constant,
        )
    except (ValueError, json.JSONDecodeError, UnicodeError):
        return None
    if _bad_json(value) or type(value) is not dict:
        return None
    try:
        canonical = json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
        ).encode("utf-8")
    except (TypeError, ValueError, UnicodeError):
        return None
    if canonical != data:
        return None
    return value


def _bad_json(value):
    if value is None or type(value) is float or type(value) is bool:
        return True
    if type(value) is str or type(value) is int:
        return False
    if type(value) is list:
        return any(_bad_json(item) for item in value)
    if type(value) is dict:
        return any(_bad_json(item) for item in value.values())
    return True


def _hash_file(path):
    kind = open_ordinary(path)
    if kind != ORDINARY:
        return kind, None
    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    digest = hashlib.sha256()
    try:
        fd = os.open(path, flags)
    except OSError:
        return "filesystem", None
    try:
        while True:
            block = os.read(fd, 1024 * 1024)
            if not block:
                break
            digest.update(block)
    except OSError:
        return "filesystem", None
    finally:
        os.close(fd)
    return ORDINARY, digest.hexdigest()


def _fold_path(path):
    return "/".join(
        "".join(
            chr(ord(char) + 32) if 65 <= ord(char) <= 90 else char
            for char in segment
        )
        for segment in path.split("/")
    )


def _list_tree(artifact_path):
    records = []

    def walk(directory, prefix):
        try:
            iterator = os.scandir(directory)
        except OSError:
            return False
        with iterator:
            names = sorted((entry.name, entry) for entry in iterator)
            children = []
            for name, entry in names:
                if not segment_ok(name):
                    records.append((
                        name if prefix == "" else prefix + "/" + name,
                        "link-entry", 0,
                    ))
                    continue
                rel = name if prefix == "" else prefix + "/" + name
                try:
                    kind = inspect_stat(entry.stat(follow_symlinks=False))
                    size = entry.stat(follow_symlinks=False).st_size
                except OSError:
                    kind = "link-entry"
                    size = 0
                records.append((rel, kind, size))
                if kind == DIRECTORY:
                    children.append(rel)
        for rel in children:
            if walk(artifact_path + "/" + rel, rel) is False:
                return False
        return True

    if walk(artifact_path, "") is False:
        return None
    records.sort(key=lambda item: item[0])
    return records


def _file_identities(directory):
    if lexical_absolute(directory) is None:
        return None
    if not os.path.lexists(directory):
        return set()
    if inspect_path(directory) != DIRECTORY:
        return None
    found = set()
    stack = [directory]
    while stack:
        current = stack.pop()
        try:
            iterator = os.scandir(current)
        except OSError:
            return None
        with iterator:
            entries = list(iterator)
        for entry in entries:
            if not segment_ok(entry.name):
                return None
            path = current + "/" + entry.name
            try:
                kind = inspect_stat(entry.stat(follow_symlinks=False))
            except OSError:
                return None
            if kind == DIRECTORY:
                stack.append(path)
            elif kind in (ORDINARY, "hard-link"):
                identity = file_identity(path)
                if identity is None or identity is UNKNOWN:
                    return None
                found.add(identity)
    return found


class Runner:
    """One runner instance. Its key is not accepted from the caller."""

    def __init__(self, registry, roots):
        snapshot = take_registry(registry)
        if type(snapshot) is RegistryFault:
            _fault("the registry is not usable")
        error_snapshot = take_registry(_error_registry())
        if type(error_snapshot) is RegistryFault:
            _fault("the error registry is not usable")
        if type(roots) is not list and type(roots) is not tuple:
            _fault("approved roots are a list or a tuple")
        if len(roots) == 0:
            _fault("an approved root is required")
        copied = []
        for root in roots:
            if type(root) is not str or lexical_absolute(root) is None:
                _fault("an approved root is an absolute path")
            if lexical_absolute(root)[3 if os.name == "nt" else 1:] == "":
                _fault("an approved root has a segment")
            copied.append(root)
        try:
            key = secrets.token_bytes(32)
        except Exception:
            _fault("the random source cannot provide a key")
        if type(key) is not bytes or len(key) != 32:
            _fault("the random source cannot provide a key")
        self._key = key
        self._registry = snapshot
        self._error_registry = error_snapshot
        self._roots = tuple(copied)
        self._allocated = set()
        self._calls = {}
        self._invocations = {}
        self._results = {}
        self._snapshots = {}
        self._evidence = {}
        self._findings = {}
        self._attempted = set()

    def evidence(self, run_id):
        """Error-document bytes retained as evidence, or None."""

        self._known(run_id)
        return self._evidence.get(run_id)

    def findings(self, run_id):
        """Numbered findings stored for one allocated run."""

        self._known(run_id)
        return self._findings.get(run_id, ())

    def _known(self, run_id):
        if not _text(run_id, _RUN) or run_id not in self._allocated:
            _fault("run_id is not an identifier of this runner")

    def verify_artifact(self, call):
        """E-E.2. Any finding refuses the launch."""

        if type(call) is not Call:
            _fault("a call record is required")
        return _number(self._verify(call))

    def _verify(self, call):
        rows = []
        if (
            lexical_absolute(call.manifest_path) is None
            or lexical_absolute(call.artifact_path) is None
        ):
            rows.append(("unsafe-path", "artifact", call.manifest_path))
            return rows
        if not any(inside_root(call.manifest_path, root) for root in self._roots):
            rows.append(("unsafe-path", "artifact", call.manifest_path))
            return rows
        parent = parent_path(call.manifest_path)
        if parent is None or not directory_allowed(parent, self._roots):
            rows.append(("unsafe-path", "artifact", parent or ""))
            return rows
        if not any(inside_root(call.artifact_path, root) for root in self._roots):
            rows.append(("unsafe-path", "artifact", call.artifact_path))
            return rows
        if not same_identity(call.approved_root, call.approved_root):
            rows.append(("unsafe-path", "artifact", call.approved_root))
            return rows
        opened = open_ordinary(call.manifest_path)
        if opened != ORDINARY:
            kind = "missing-file" if opened == ABSENT else opened
            if opened == ABSENT:
                kind = "unsafe-path"
            rows.append((kind if opened != ABSENT else "unsafe-path", "artifact", call.manifest_path))
            return rows
        try:
            size = os.lstat(call.manifest_path).st_size
        except OSError:
            rows.append(("filesystem", "artifact", call.manifest_path))
            return rows
        if size > STREAM_CAP:
            kind, digest = _hash_file(call.manifest_path)
            if kind != ORDINARY:
                rows.append((kind, "artifact", call.manifest_path))
                return rows
            if digest != call.manifest_sha256:
                rows.append(("manifest-digest-mismatch", "artifact", call.manifest_path))
                return rows
            rows.append(("manifest-record", "artifact", call.manifest_path))
            return rows
        kind, payload = read_ordinary(call.manifest_path, STREAM_CAP)
        if kind != ORDINARY or payload is None:
            rows.append((kind if kind != ORDINARY else "filesystem", "artifact", call.manifest_path))
            return rows
        digest = hashlib.sha256(payload).hexdigest()
        if not tags_equal(_decode_tag(digest), _decode_tag(call.manifest_sha256)):
            rows.append(("manifest-digest-mismatch", "artifact", call.manifest_path))
            return rows
        value = _strict_json(payload)
        parsed = _parse_manifest(value)
        if parsed is None:
            rows.append(("manifest-record", "artifact", call.manifest_path))
            return rows
        listed, early = parsed
        rows.extend(early)
        if value["artifact_version"] != call.artifact_version:
            rows.append(("wrong-artifact-version", "artifact", call.manifest_path))
        if value["component"] != call.component:
            rows.append(("manifest-record", "artifact", call.manifest_path))
        if value["interface_version"] != call.interface_version:
            rows.append(("interface-version-mismatch", "artifact", call.manifest_path))
        if inspect_path(call.artifact_path) == "link-entry":
            rows.append(("link-entry", "artifact", call.artifact_path))
            return rows
        if inspect_path(call.artifact_path) != DIRECTORY:
            rows.append(("unsafe-path", "artifact", call.artifact_path))
            return rows
        if walk_ancestors(call.artifact_path + "/marker") is not None:
            rows.append(("unsafe-path", "artifact", call.artifact_path))
            return rows
        tree = _list_tree(call.artifact_path)
        if tree is None:
            rows.append(("filesystem", "artifact", call.artifact_path))
            return rows
        seen = set()
        modified = set()
        matched = set()
        for rel, entry_kind, entry_size in tree:
            if entry_kind == DIRECTORY:
                continue
            seen.add(rel)
            if entry_kind != ORDINARY:
                rows.append((entry_kind, "artifact", rel))
                continue
            if rel not in listed:
                rows.append(("unexpected-file", "artifact", rel))
                continue
            declared_size, declared_hash = listed[rel]
            if entry_size != declared_size:
                rows.append(("modified-file", "artifact", rel))
                modified.add(rel)
                continue
            file_kind, file_hash = _hash_file(call.artifact_path + "/" + rel)
            if file_kind != ORDINARY or file_hash != declared_hash:
                if file_kind != ORDINARY and file_kind != "filesystem":
                    rows.append((file_kind, "artifact", rel))
                elif file_kind == "filesystem":
                    rows.append(("filesystem", "artifact", rel))
                else:
                    rows.append(("modified-file", "artifact", rel))
                    modified.add(rel)
                continue
            matched.add(rel)
        for rel in sorted(listed):
            if rel not in seen:
                rows.append(("missing-file", "artifact", rel))
        executable = call.executable_path
        if executable not in matched and executable not in modified:
            rows.append(("missing-exe", "artifact", executable))
        return rows

    def prepare(self, call, input_bytes, timeout_ms, supplied_digest):
        """Allocate one run, or refuse the caller before allocation."""

        if type(call) is not Call:
            _fault("a call record is required")
        if type(input_bytes) is not bytes:
            _fault("input bytes are bytes")
        if type(timeout_ms) is not int or not 1 <= timeout_ms <= 86400000:
            _fault("timeout_ms is an integer from 1 through 86400000")
        if not _text(supplied_digest, _HEX64):
            _fault("the call digest is 64 lowercase hex digits")
        digest = call_digest(call)
        if not tags_equal(_decode_tag(digest), _decode_tag(supplied_digest)):
            _fault("the call digest does not match the call record")
        if not any(same_identity(call.approved_root, root) for root in self._roots):
            _fault("approved_root is not a root of this runner")
        if not any(
            entry.schema_id == call.schema and entry.version == call.schema_version
            for entry in self._registry
        ):
            _fault("the success schema is not in the registry")
        try:
            raw = secrets.token_bytes(16)
        except Exception:
            _fault("the random source cannot provide a run id")
        run_id = raw.hex()
        if (
            len(raw) != 16
            or run_id in self._allocated
            or run_id in self._invocations
            or run_id in self._results
        ):
            _fault("run_id collision")
        self._allocated.add(run_id)
        problems = self._verify(call)
        if problems:
            findings = _number(problems)
            self._findings[run_id] = findings
            return _prepared(run_id, None, findings)
        work = call.approved_root + "/" + run_id
        if lexical_absolute(work) is None or not any(
            inside_root(work, root) for root in self._roots
        ):
            findings = _number([("unsafe-path", "run", work)])
            self._findings[run_id] = findings
            return _prepared(run_id, None, findings)
        if walk_ancestors(work) is not None or inspect_path(call.approved_root) != DIRECTORY:
            findings = _number([("unsafe-path", "run", work)])
            self._findings[run_id] = findings
            return _prepared(run_id, None, findings)
        try:
            os.mkdir(work)
        except FileExistsError:
            findings = _number([("stale-output", "run", work)])
            self._findings[run_id] = findings
            return _prepared(run_id, None, findings)
        except OSError:
            findings = _number([("filesystem", "run", work)])
            self._findings[run_id] = findings
            return _prepared(run_id, None, findings)
        input_path = work + "/input.json"
        created = create_exclusive(input_path, input_bytes)
        if created is not None:
            findings = _number([(created, "run", input_path)])
            self._findings[run_id] = findings
            return _prepared(run_id, None, findings)
        if open_ordinary(input_path) != ORDINARY:
            kind = open_ordinary(input_path)
            findings = _number([(kind, "run", input_path)])
            self._findings[run_id] = findings
            return _prepared(run_id, None, findings)
        invocation = seal_record(self._key, "invocation", {
            "record_version": RECORD_VERSION,
            "run_id": run_id,
            "component": call.component,
            "interface_version": call.interface_version,
            "artifact_version": call.artifact_version,
            "command": call.command,
            "schema": call.schema,
            "schema_version": call.schema_version,
            "call_manifest_sha256": digest,
            "manifest_sha256": call.manifest_sha256,
            "input_sha256": hashlib.sha256(input_bytes).hexdigest(),
            "timeout_ms": timeout_ms,
            "artifact_path": call.artifact_path,
            "manifest_path": call.manifest_path,
            "executable_path": call.executable_path,
            "work_directory": work,
        })
        self._calls[run_id] = call
        self._invocations[run_id] = invocation
        findings = _number(())
        self._findings[run_id] = findings
        return _prepared(run_id, invocation, findings)

    def execute(self, run_id):
        """One attempt. A second call does not launch."""

        if not _text(run_id, _RUN) or run_id not in self._invocations:
            _fault("execute needs a sealed invocation of this runner")
        if run_id in self._attempted or run_id in self._results:
            _fault("an invocation is attempted once")
        self._attempted.add(run_id)
        invocation = self._invocations[run_id]
        call = self._calls[run_id]
        problems = self._verify(call)
        if problems:
            return self._finish(invocation, "artifact-refused", problems, None, None, None)
        work = invocation.work_directory
        input_path = work + "/input.json"
        partial = work + "/output.json.partial"
        final = work + "/output.json"
        if (
            walk_ancestors(input_path) is not None
            or inspect_path(work) != DIRECTORY
        ):
            return self._finish(
                invocation, "stale-output",
                [("unsafe-path", "run", work)], None, None, None,
            )
        kind, digest = _hash_file(input_path)
        if kind == ABSENT or (kind == ORDINARY and digest != invocation.input_sha256):
            return self._finish(
                invocation, "stale-output",
                [("input-changed", "run", input_path)], None, None, None,
            )
        if kind != ORDINARY:
            return self._finish(
                invocation, "stale-output",
                [(kind, "run", input_path)], None, None, None,
            )
        if os.path.lexists(partial) or os.path.lexists(final):
            return self._finish(
                invocation, "stale-output",
                [("stale-output", "run", final if os.path.lexists(final) else partial)],
                None, None, None,
            )
        executable = join_relative(call.artifact_path, call.executable_path)
        exe_kind = open_ordinary(executable) if executable is not None else "unsafe-path"
        if exe_kind != ORDINARY:
            return self._finish(
                invocation, "artifact-refused",
                [(exe_kind, "run", executable or call.executable_path)],
                None, None, None,
            )
        outcome = run_process(
            executable,
            [
                executable, call.command, "--input", input_path,
                "--output", partial,
            ],
            work, invocation.timeout_ms,
        )
        notes = []
        if outcome.stdout_truncated:
            notes.append(("capture-truncated", "run", "stdout"))
        if outcome.stderr_truncated:
            notes.append(("capture-truncated", "run", "stderr"))
        status, code = decide_status(outcome)
        if outcome.cleanup_incomplete:
            notes.append(("cleanup-incomplete", "run", work))
        if status == "timeout":
            notes.append(("timeout", "run", work))
        if status == "start-failed":
            notes.append(("start-failed", "run", executable))
        if status == "abnormal-termination":
            notes.append(("abnormal-termination", "run", executable))
        if status is not None:
            return self._finish(invocation, status, notes, code, None, None)
        bound = self._bound_input(input_path, invocation.input_sha256)
        if bound is not None:
            notes.append((bound, "run", input_path))
            return self._finish(invocation, "invalid-output", notes, code, None, None)
        if code == 2:
            return self._judge_error(invocation, partial, final, notes, True, code)
        if code == 1:
            return self._judge_error(invocation, partial, final, notes, False, code)
        return self._judge_success(invocation, partial, final, notes)

    def _bound_input(self, path, expected):
        kind, digest = _hash_file(path)
        if kind == ABSENT:
            return "input-changed"
        if kind != ORDINARY:
            return kind
        if digest != expected:
            return "input-changed"
        return None

    def _judge_error(self, invocation, partial, final, notes, required, code):
        if os.path.lexists(final):
            notes.append(("unexpected-final", "run", final))
            return self._finish(invocation, "invalid-output", notes, code, None, None)
        kind = open_ordinary(partial)
        if kind != ABSENT and kind != ORDINARY:
            notes.append((kind, "run", partial))
            return self._finish(invocation, "invalid-output", notes, code, None, None)
        if kind == ABSENT:
            if required:
                notes.append(("error-report-rejected", "run", partial))
                return self._finish(invocation, "invalid-output", notes, code, None, None)
            return self._finish(invocation, "internal-error", notes, code, None, None)
        read_kind, payload = read_ordinary(partial, STREAM_CAP)
        if read_kind != ORDINARY or payload is None:
            notes.append(("filesystem" if read_kind == ORDINARY else read_kind, "run", partial))
            return self._finish(invocation, "invalid-output", notes, code, None, None)
        decoded = decode_document(payload, self._error_registry)
        if (
            type(decoded) is Document
            and decoded.schema == ERROR_SCHEMA
            and decoded.schema_version == ERROR_SCHEMA_VERSION
            and decoded.canonical == payload
        ):
            self._evidence[invocation.run_id] = payload
            status = "input-error" if required else "internal-error"
            return self._finish(invocation, status, notes, code, None, None)
        notes.append(("error-report-rejected", "run", partial))
        return self._finish(invocation, "invalid-output", notes, code, None, None)

    def _judge_success(self, invocation, partial, final, notes):
        if os.path.lexists(final):
            notes.append(("unexpected-final", "run", final))
            return self._finish(invocation, "invalid-output", notes, 0, None, None)
        kind = open_ordinary(partial)
        if kind != ABSENT and kind != ORDINARY:
            notes.append((kind, "run", partial))
            return self._finish(invocation, "invalid-output", notes, 0, None, None)
        if kind == ABSENT:
            notes.append(("missing-output", "run", partial))
            return self._finish(invocation, "missing-output", notes, 0, None, None)
        read_kind, payload = read_ordinary(partial, STREAM_CAP)
        if read_kind != ORDINARY or payload is None or len(payload) > STREAM_CAP:
            notes.append(("filesystem", "run", partial))
            return self._finish(invocation, "invalid-output", notes, 0, None, None)
        decoded = decode_document(payload, self._registry)
        if type(decoded) is not Document or decoded.canonical != payload:
            notes.append(("invalid-output", "run", partial))
            return self._finish(invocation, "invalid-output", notes, 0, None, None)
        if (
            decoded.schema != invocation.schema
            or decoded.schema_version != invocation.schema_version
        ):
            notes.append(("incompatible-schema-version", "run", partial))
            return self._finish(invocation, "invalid-output", notes, 0, None, None)
        provenance = decoded.provenance
        expected_inputs = (("input.json", invocation.input_sha256),)
        if provenance is None:
            notes.append(("provenance-mismatch", "run", partial))
            return self._finish(invocation, "invalid-output", notes, 0, None, None)
        actual_inputs = tuple(
            (item.name, item.sha256) for item in provenance.inputs
        )
        if (
            provenance.component != invocation.component
            or provenance.interface_version != invocation.interface_version
            or provenance.artifact_version != invocation.artifact_version
            or actual_inputs != expected_inputs
        ):
            notes.append(("provenance-mismatch", "run", partial))
            return self._finish(invocation, "invalid-output", notes, 0, None, None)
        if os.path.lexists(final):
            notes.append(("unexpected-final", "run", final))
            return self._finish(invocation, "invalid-output", notes, 0, None, None)
        try:
            os.replace(partial, final)
        except OSError:
            notes.append(("filesystem", "run", final))
            return self._finish(invocation, "invalid-output", notes, 0, None, None)
        if open_ordinary(final) != ORDINARY:
            notes.append(("filesystem", "run", final))
            return self._finish(invocation, "invalid-output", notes, 0, None, None)
        digest = hashlib.sha256(payload).hexdigest()
        return self._finish(invocation, "ok", notes, 0, digest, payload)

    def _finish(self, invocation, status, notes, exit_code, output_sha, snapshot):
        fields = {
            key: value
            for key, value in invocation._fields.items()
            if key not in ("seal", "record_sha256")
        }
        fields["status"] = status
        fields["verification_completed"] = status == "ok"
        fields["recording_completed"] = True
        if exit_code is not None:
            fields["exit_code"] = exit_code
        if output_sha is not None:
            fields["output_sha256"] = output_sha
        result = seal_record(self._key, "result", fields)
        self._results[invocation.run_id] = result
        self._findings[invocation.run_id] = _number(notes)
        if status == "ok" and snapshot is not None:
            self._snapshots[invocation.run_id] = snapshot
        return result

    def publish(self, result, offered, destination, expected_invocation):
        """Write only a ledger member whose twenty-three rows all match."""

        if type(result) is not Result or type(expected_invocation) is not Invocation:
            _fault("publish needs an invocation and a result")
        if type(offered) is not bytes or type(destination) is not str:
            _fault("destination publication needs bytes and a path")
        run_id = expected_invocation.run_id if _text(
            getattr(expected_invocation, "run_id", ""), _RUN,
        ) else ""
        ledger_invocation = self._invocations.get(run_id)
        ledger_result = self._results.get(run_id)
        member = (
            ledger_invocation is not None
            and ledger_result is not None
            and _same_member(expected_invocation, ledger_invocation)
            and _same_member(result, ledger_result)
        )
        snapshot = self._snapshots.get(run_id)
        rows = comparison_rows(
            self._key, ledger_invocation, ledger_result, result,
            offered, snapshot, self._registry,
        )
        findings = []
        if not member:
            findings.append(("ledger-mismatch", "publication", destination))
            return _publication(False, rows, _number(findings), True)
        if not all(item.match for item in rows):
            return _publication(False, rows, _number(()), True)
        guard = self._protected(destination, ledger_invocation)
        if guard is not None:
            findings.append((guard, "publication", destination))
            return _publication(False, rows, _number(findings), True)
        existing = open_ordinary(destination)
        if existing != ABSENT and existing != ORDINARY:
            findings.append((existing, "publication", destination))
            return _publication(False, rows, _number(findings), True)
        parent = parent_path(destination)
        temp = None if parent is None else parent + "/." + run_id + ".publish-partial"
        if (
            temp is None
            or lexical_absolute(temp) is None
            or os.path.lexists(temp)
            or self._protected(temp, ledger_invocation) is not None
        ):
            findings.append(("unsafe-path", "publication", temp or destination))
            return _publication(False, rows, _number(findings), True)
        created = create_exclusive(temp, offered)
        if created is not None or open_ordinary(temp) != ORDINARY:
            self._remove(temp)
            kind = created or open_ordinary(temp)
            findings.append((kind, "publication", temp))
            return _publication(False, rows, _number(findings), True)
        try:
            os.replace(temp, destination)
        except OSError:
            self._remove(temp)
            findings.append(("filesystem", "publication", destination))
            return _publication(False, rows, _number(findings), True)
        if open_ordinary(destination) != ORDINARY:
            findings.append(("publication-evidence", "publication", destination))
            return _publication(False, rows, _number(findings), False)
        kind, payload = read_ordinary(destination, STREAM_CAP)
        if kind != ORDINARY or payload != snapshot:
            findings.append(("publication-evidence", "publication", destination))
            return _publication(False, rows, _number(findings), False)
        return _publication(True, rows, _number(()), False)

    def _protected(self, destination, invocation):
        if lexical_absolute(destination) is None:
            return "unsafe-path"
        if not any(inside_root(destination, root) for root in self._roots):
            return "unsafe-path"
        artifact = invocation.artifact_path
        work = invocation.work_directory
        manifest = invocation.manifest_path
        if same_identity(destination, manifest):
            return "unsafe-path"
        if same_identity(destination, artifact) or inside_root(destination, artifact):
            return "unsafe-path"
        if same_identity(destination, work) or inside_root(destination, work):
            return "unsafe-path"
        destination_id = file_identity(destination)
        if destination_id is UNKNOWN:
            return "unsafe-path"
        if destination_id is None:
            return None
        manifest_id = file_identity(manifest)
        if manifest_id is UNKNOWN:
            return "unsafe-path"
        if manifest_id is not None and destination_id == manifest_id:
            return "unsafe-path"
        for directory in (artifact, work):
            identities = _file_identities(directory)
            if identities is None:
                return "unsafe-path"
            if destination_id in identities:
                return "unsafe-path"
        return None

    @staticmethod
    def _remove(path):
        try:
            os.unlink(path)
        except OSError:
            pass


def _parse_manifest(value):
    if type(value) is not dict or set(value) != _MANIFEST_KEYS:
        return None
    for name in (
        "build_recipe", "packaging_tool_version", "python_version",
        "verification_results",
    ):
        if type(value[name]) is not str:
            return None
    if not _text(value["source_commit"], _COMMIT):
        return None
    if not _text(value["component"], _ID):
        return None
    for name in ("artifact_version", "interface_version"):
        if not _text(value[name], _VER):
            return None
    bundled = value["bundled"]
    if type(bundled) is not list:
        return None
    for item in bundled:
        if (
            type(item) is not list
            or len(item) != 2
            or not _text(item[0], _ID)
            or not _text(item[1], _VER)
        ):
            return None
    files = value["files"]
    if type(files) is not list:
        return None
    listed = {}
    early = []
    seen = set()
    folded = {}
    for item in files:
        if type(item) is not dict or set(item) != _FILE_KEYS:
            return None
        path = item["path"]
        digest = item["sha256"]
        size = item["size"]
        if type(path) is not str or not _text(digest, _HEX64):
            return None
        if type(size) is not int or size < 0:
            return None
        if path in seen:
            early.append(("duplicate-path", "artifact", path))
        seen.add(path)
        fold = _fold_path(path)
        if fold in folded and folded[fold] != path:
            early.append(("case-collision", "artifact", path))
        else:
            folded[fold] = path
        if lexical_relative(path) is None:
            early.append(("unsafe-path", "artifact", path))
            continue
        listed[path] = (size, digest)
    return listed, early


def _prepared(run_id, invocation, findings):
    record = object.__new__(Prepared)
    object.__setattr__(record, "run_id", run_id)
    object.__setattr__(record, "invocation", invocation)
    object.__setattr__(record, "findings", findings)
    object.__setattr__(record, "_token", _TOKEN)
    return record


def _publication(accepted, rows, findings, unchanged):
    record = object.__new__(Publication)
    object.__setattr__(record, "accepted", accepted)
    object.__setattr__(record, "rows", rows)
    object.__setattr__(record, "findings", findings)
    object.__setattr__(record, "csv", comparison_csv(rows))
    object.__setattr__(record, "destination_unchanged", unchanged)
    object.__setattr__(record, "_token", _TOKEN)
    return record
