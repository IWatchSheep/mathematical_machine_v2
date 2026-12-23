"""PROJECT-01 command-line adapter.

Assignment 22B. Source process adapter around the accepted wrapper.
No packaging, no executable, no coordinator call, and no core call.
The commented contract is cli_design/PSEUDOCODE.md, as amended by
ED-21A-5 and the Assignment 22 implementation-reading clarifications.
Assignment 22A corrects P22-01 through P22-03 at the existing
fail-closed boundaries. Assignment 22B completes the remaining
trusted-boundary checks for the error factory, four-pin declared N,
and internal-failure outcome shape.

Source invocation:
    python -m project01_ordered_units.cli <command> --input <abs> --output <abs>
"""

from __future__ import annotations

import hashlib
import os
import stat
import sys
from collections.abc import Mapping
from pathlib import Path

from machine_exchange import (
    BYTE_LIMIT,
    Document,
    RegistryFault,
    Rejection,
    Tagged,
    decode_document,
    fault,
    rejection_package,
)
from machine_runner.paths import (
    DIRECTORY,
    ORDINARY,
    UNKNOWN,
    create_exclusive,
    file_identity,
    inspect_path,
    lexical_absolute,
    open_ordinary,
    parent_path,
    walk_ancestors,
)
from machine_sorter import check, generate
from machine_sorter.container import read_rules
from machine_sorter.generate import registry_for
from machine_sorter.support import CheckReport
from project01_ordered_units.wrapper import (
    APPROVED_PINS,
    COMMANDS,
    LOCAL_MARKER,
    REQUEST_BUNDLES,
    NormalizationContext,
    TrustedPin,
    WrapperOutcome,
    wrap,
)

READ_CAP = BYTE_LIMIT + 1
PIN_DIR = Path(__file__).resolve().parent / "integration_design" / "data"
PIN_ORDER = ("p01.n1", "p01.n4", "p01.n6", "p01.n12")
PIN_DECLARED_N = {
    "p01.n1": 1,
    "p01.n4": 4,
    "p01.n6": 6,
    "p01.n12": 12,
}
INDEPENDENT_HASHES = {
    "p01.n1": (
        "4ed8728253e2d95d960529ff6ec9609eef6b6a10b4fa34c7314fa95b5622c0a5",
        "6311cb60b8ecfba1e202396ece63488d59e986d766d2847ef0890e704db8e4a0",
    ),
    "p01.n4": (
        "2b7ee82c12ffc1289688604322a89a351a590a1f0d282ee4a17fd5838d4e88f4",
        "178e905e1bc63ca574950f48d5a4ad62d483d98ffc3a83969c227896b66e163b",
    ),
    "p01.n6": (
        "6421f9f09db02abd8263fbbbea59bb6f154723a800bf65a2d80c72af75b081ee",
        "8106058f0463d4ee508afd5445529140019f4e4388bf6dbfe0a07679efefb1bb",
    ),
    "p01.n12": (
        "1873cb80940eb3e2cc09172bb66c32c2af65c6ff164a94df8bc1df5e0c1cb385",
        "ae2852ce4854f695b8c2aa1612cb7122fe078fb48efb43f2e12dc3ae93142226",
    ),
}
HEX = frozenset("0123456789abcdef")
INTERNAL_FAILURE = object()
LAST_READ_COUNT = 0


class Bound:
    """Accepted path context, including the original physical directory identity."""

    __slots__ = (
        "input_path",
        "output_path",
        "parent",
        "csv_path",
        "final_path",
        "cwd_spell",
        "directory_id",
    )

    def __init__(self, input_path, output_path, parent, csv_path, final_path, cwd_spell, directory_id):
        self.input_path = input_path
        self.output_path = output_path
        self.parent = parent
        self.csv_path = csv_path
        self.final_path = final_path
        self.cwd_spell = cwd_spell
        self.directory_id = directory_id


def _forward(path: str) -> str:
    return path.replace("\\", "/")


def _os_cwd_spell(cwd: str) -> str | None:
    """Admit the OS cwd spelling for identity. ED-21A-2; P22-01.

    Native Windows cwd typically contains backslashes. Only that Windows
    spelling is converted to forward slashes. On POSIX a backslash is a
    legal directory-name character, not a separator, so an unadmissible
    native spelling is refused rather than reinterpreted. Argv paths are
    not rewritten.
    """

    if type(cwd) is not str or cwd == "":
        return None
    if os.name == "nt":
        converted = _forward(cwd)
    else:
        if "\\" in cwd:
            return None
        converted = cwd
    if lexical_absolute(converted) is None:
        return None
    return converted


def _run_id_of(cwd: str) -> str | None:
    if type(cwd) is not str or cwd == "":
        return None
    if os.name == "nt":
        trimmed = cwd.rstrip("\\/")
        if trimmed == "":
            return None
        segment = trimmed.replace("\\", "/").rsplit("/", 1)[-1]
    else:
        trimmed = cwd.rstrip("/")
        if trimmed == "":
            return None
        segment = trimmed.rsplit("/", 1)[-1]
    if len(segment) != 32:
        return None
    for char in segment:
        if char not in HEX:
            return None
    return segment


def _basename(path: str) -> str:
    return path.rsplit("/", 1)[-1]


def _absent(path: str) -> bool:
    """True only for actual not-found. Unknown stat is not absence."""

    try:
        os.lstat(path)
    except FileNotFoundError:
        return True
    except OSError:
        return False
    return False


def _present(path: str) -> bool:
    return not _absent(path)


def _ordinary_directory(path: str) -> bool:
    if lexical_absolute(path) is None:
        return False
    if _absent(path):
        return False
    return inspect_path(path) == DIRECTORY


def _identity_ok(value) -> bool:
    return value is not None and value is not UNKNOWN


def _recheck_bound(bound: Bound) -> bool:
    if not _ordinary_directory(bound.cwd_spell):
        return False
    if not _ordinary_directory(bound.parent):
        return False
    cwd_id = file_identity(bound.cwd_spell)
    parent_id = file_identity(bound.parent)
    if not _identity_ok(cwd_id) or not _identity_ok(parent_id):
        return False
    if cwd_id != bound.directory_id or parent_id != bound.directory_id:
        return False
    if walk_ancestors(bound.input_path) is not None:
        return False
    if walk_ancestors(bound.output_path) is not None:
        return False
    if walk_ancestors(bound.csv_path) is not None:
        return False
    if walk_ancestors(bound.final_path) is not None:
        return False
    if not _absent(bound.final_path):
        return False
    return True


def _path_contract(input_path: str, output_path: str, cwd: str) -> Bound | None:
    if lexical_absolute(input_path) is None or lexical_absolute(output_path) is None:
        return None
    if _basename(input_path) != "input.json":
        return None
    if _basename(output_path) != "output.json.partial":
        return None
    cwd_spell = _os_cwd_spell(cwd)
    if cwd_spell is None:
        return None
    input_parent = parent_path(input_path)
    output_parent = parent_path(output_path)
    if input_parent is None or output_parent is None:
        return None
    if not _ordinary_directory(cwd_spell):
        return None
    if not _ordinary_directory(input_parent) or not _ordinary_directory(output_parent):
        return None
    cwd_id = file_identity(cwd_spell)
    in_id = file_identity(input_parent)
    out_id = file_identity(output_parent)
    if not _identity_ok(cwd_id) or not _identity_ok(in_id) or not _identity_ok(out_id):
        return None
    if cwd_id != in_id or cwd_id != out_id:
        return None
    if walk_ancestors(input_path) is not None or walk_ancestors(output_path) is not None:
        return None
    if open_ordinary(input_path) != ORDINARY:
        return None
    csv_path = input_parent + "/problems.csv"
    final_path = input_parent + "/output.json"
    if lexical_absolute(csv_path) is None or lexical_absolute(final_path) is None:
        return None
    if not _absent(output_path) or not _absent(final_path) or not _absent(csv_path):
        return None
    return Bound(
        input_path,
        output_path,
        input_parent,
        csv_path,
        final_path,
        cwd_spell,
        cwd_id,
    )


def _opened_ordinary(fd: int) -> bool:
    try:
        info = os.fstat(fd)
    except OSError:
        return False
    attrs = getattr(info, "st_file_attributes", 0) or 0
    flag = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400)
    if attrs & flag or stat.S_ISLNK(info.st_mode):
        return False
    if not stat.S_ISREG(info.st_mode):
        return False
    if info.st_nlink != 1:
        return False
    return True


def bounded_ordinary_read(path: str) -> bytes | None:
    """CLI-local length-limited read. Not read_ordinary. ED-21A-1."""

    global LAST_READ_COUNT
    LAST_READ_COUNT = 0
    if open_ordinary(path) != ORDINARY:
        return None
    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    try:
        fd = os.open(path, flags)
    except OSError:
        return None
    data = bytearray()
    failed = False
    try:
        if not _opened_ordinary(fd):
            failed = True
        else:
            while len(data) < READ_CAP:
                try:
                    chunk = os.read(fd, READ_CAP - len(data))
                except OSError:
                    failed = True
                    break
                if not chunk:
                    break
                data.extend(chunk)
                LAST_READ_COUNT += len(chunk)
    finally:
        try:
            os.close(fd)
        except OSError:
            failed = True
    if failed:
        return None
    return bytes(data)


def _lexical_from_os(path: Path) -> str | None:
    try:
        resolved = path.resolve()
    except OSError:
        return None
    spell = _forward(str(resolved))
    if lexical_absolute(spell) is None:
        return None
    return spell


def _read_trusted_file(path: Path) -> bytes | None:
    spell = _lexical_from_os(path)
    if spell is None:
        return None
    if open_ordinary(spell) != ORDINARY:
        return None
    return bounded_ordinary_read(spell)


def _load_pins() -> dict | None:
    pins = {}
    try:
        for rule_set in PIN_ORDER:
            approved = APPROVED_PINS[rule_set]
            expected_rules, expected_arch = INDEPENDENT_HASHES[rule_set]
            if approved["rules_sha256"] != expected_rules:
                return None
            if approved["architecture_sha256"] != expected_arch:
                return None
            rules = _read_trusted_file(PIN_DIR / (rule_set + ".rules.json"))
            architecture = _read_trusted_file(PIN_DIR / (rule_set + ".architecture.json"))
            if type(rules) is not bytes or type(architecture) is not bytes:
                return None
            if not rules or not architecture:
                return None
            rules_digest = hashlib.sha256(rules).hexdigest()
            architecture_digest = hashlib.sha256(architecture).hexdigest()
            if rules_digest != expected_rules or architecture_digest != expected_arch:
                return None
            report = check(rules, architecture)
            if not _check_report_passed(report):
                return None
            declared_n = approved["declared_n"]
            if type(declared_n) is not int or declared_n != PIN_DECLARED_N[rule_set]:
                return None
            pins[rule_set] = TrustedPin(
                rule_set,
                declared_n,
                rules,
                architecture,
                expected_rules,
                expected_arch,
            )
    except (OSError, KeyError, TypeError, ValueError, AttributeError):
        return None
    if set(pins) != set(PIN_ORDER):
        return None
    return pins


def _check_report_passed(report) -> bool:
    """Exact CheckReport with present slots and passed is True. P22-02."""

    if type(report) is not CheckReport:
        return False
    try:
        passed = report.passed
        report.rows
        report.csv_bytes
    except AttributeError:
        return False
    return passed is True


def _complete_rejection(value) -> bool:
    if type(value) is not Rejection:
        return False
    try:
        value.faults
        value.error_bytes
        value.csv_bytes
    except AttributeError:
        return False
    return True


def _document_payload(document):
    if type(document) is not Document:
        return None
    try:
        return document.payload
    except AttributeError:
        return None


def _tagged_type_name(payload):
    if type(payload) is not Tagged:
        return None
    try:
        name = payload.type_name
        payload.fields
    except AttributeError:
        return None
    if type(name) is not str:
        return None
    return name


def _field(tagged: Tagged, name: str):
    try:
        return tagged.get(name)
    except (KeyError, AttributeError, TypeError):
        return None


def _present_field(tagged: Tagged, name: str) -> bool:
    try:
        tagged.get(name)
    except (KeyError, AttributeError, TypeError):
        return False
    return True


def _rows(tagged: Tagged, name: str):
    value = _field(tagged, name)
    if type(value) is not list and type(value) is not tuple:
        return ()
    return value


def _positive_int(value) -> bool:
    return type(value) is int and value >= 1


def _distinct_n(command: str, payload: Tagged) -> set:
    values = set()
    if command in {"count", "equal-partitions"}:
        n = _field(payload, "n")
        if type(n) is int:
            values.add(n)
        return values
    if command == "describe" and _present_field(payload, "compositions"):
        for row in _rows(payload, "compositions"):
            if type(row) is not Tagged:
                continue
            parts = _field(row, "parts")
            if type(parts) is not list and type(parts) is not tuple:
                continue
            if not parts or not all(_positive_int(part) for part in parts):
                continue
            total = sum(parts)
            if len(str(total)) > 100:
                continue
            values.add(total)
    for row in _rows(payload, "chains"):
        if type(row) is not Tagged:
            continue
        n = _field(row, "n")
        if type(n) is int:
            values.add(n)
    return values


def _select_pin(command: str, request_bytes: bytes, pins: dict):
    try:
        bootstrap = pins["p01.n1"]
        rules = read_rules(bootstrap.rules_bytes)
        if type(rules) is not Document or _document_payload(rules) is None:
            return INTERNAL_FAILURE
        registries = generate(rules)
        if not isinstance(registries, Mapping):
            return INTERNAL_FAILURE
        bundle = REQUEST_BUNDLES[command]
        request_registry = registry_for(registries, bundle)
        if type(request_registry) is not tuple or len(request_registry) != 1:
            return INTERNAL_FAILURE
        decoded = decode_document(request_bytes, request_registry)
        if type(decoded) is Rejection:
            if not _complete_rejection(decoded):
                return INTERNAL_FAILURE
            return bootstrap
        if type(decoded) is RegistryFault or type(decoded) is not Document:
            return INTERNAL_FAILURE
        payload = _document_payload(decoded)
        type_name = _tagged_type_name(payload)
        if type_name is None:
            return INTERNAL_FAILURE
        if type_name != bundle:
            return INTERNAL_FAILURE
        values = _distinct_n(command, payload)
        if len(values) == 1:
            n = next(iter(values))
            for rule_set, pin in pins.items():
                if type(pin) is not TrustedPin:
                    return INTERNAL_FAILURE
                if type(pin.declared_n) is not int:
                    return INTERNAL_FAILURE
                if pin.declared_n != PIN_DECLARED_N.get(rule_set):
                    return INTERNAL_FAILURE
                if pin.declared_n == n:
                    return pin
        return bootstrap
    except (KeyError, TypeError, ValueError, OSError, AttributeError):
        return INTERNAL_FAILURE


def _nonempty_bytes(value) -> bool:
    return type(value) is bytes and len(value) > 0


def _absent_or_nonempty_bytes(value) -> bool:
    return value is None or _nonempty_bytes(value)


def _factory_rejection(packed):
    """Exact factory Rejection with present fields and nonempty error/CSV bytes."""

    if type(packed) is not Rejection:
        return None
    try:
        packed.faults
        error_bytes = packed.error_bytes
        csv_bytes = packed.csv_bytes
    except AttributeError:
        return None
    if not _nonempty_bytes(error_bytes) or not _nonempty_bytes(csv_bytes):
        return None
    return error_bytes, csv_bytes


def _outcome_shape_ok(status, result_bytes, error_bytes, csv_bytes) -> bool:
    """Required and optional WrapperOutcome fields for each supported status."""

    if status == "success":
        return (
            _nonempty_bytes(result_bytes)
            and error_bytes is None
            and csv_bytes is None
        )
    if status == "input-refusal":
        return (
            result_bytes is None
            and _nonempty_bytes(error_bytes)
            and _nonempty_bytes(csv_bytes)
        )
    if status == "internal-failure":
        return (
            result_bytes is None
            and _absent_or_nonempty_bytes(error_bytes)
            and _absent_or_nonempty_bytes(csv_bytes)
        )
    return False


def _exclusive_write(path: str, data: bytes) -> bool:
    try:
        created = create_exclusive(path, data)
    except OSError:
        return False
    return created is None


def _write_success(bound: Bound, result_bytes: bytes) -> int:
    if not _recheck_bound(bound):
        return 1
    if not _absent(bound.output_path) or not _absent(bound.csv_path):
        return 1
    if not _exclusive_write(bound.output_path, result_bytes):
        return 1
    return 0


def _write_refusal(bound: Bound, error_bytes: bytes, csv_bytes: bytes) -> int:
    if not _recheck_bound(bound):
        return 1
    if not _absent(bound.output_path) or not _absent(bound.csv_path):
        return 1
    if not _exclusive_write(bound.output_path, error_bytes):
        return 1
    if not _recheck_bound(bound):
        return 1
    if not _present(bound.output_path):
        return 1
    if not _absent(bound.csv_path) or not _absent(bound.final_path):
        return 1
    if not _exclusive_write(bound.csv_path, csv_bytes):
        return 1
    return 2


def _write_internal_bytes(bound: Bound, error_bytes: bytes) -> None:
    if not _recheck_bound(bound):
        return
    if not _absent(bound.output_path):
        return
    _exclusive_write(bound.output_path, error_bytes)


def _factory_outcome(message: str):
    try:
        packed = rejection_package([fault("type-constraint", "/cli", message=message)])
        fields = _factory_rejection(packed)
    except Exception:
        return None
    if fields is None:
        return None
    error_bytes, csv_bytes = fields
    return WrapperOutcome(
        "internal-failure",
        error_bytes=error_bytes,
        csv_bytes=csv_bytes,
    )


def _outcome_fields(outcome):
    """One guarded complete WrapperOutcome field read. P22-03."""

    try:
        status = outcome.status
        result_bytes = outcome.result_bytes
        error_bytes = outcome.error_bytes
        csv_bytes = outcome.csv_bytes
    except (AttributeError, TypeError):
        return None
    return status, result_bytes, error_bytes, csv_bytes


def write_outcome(outcome, bound: Bound, *, reporting: bool = False) -> int:
    if type(outcome) is not WrapperOutcome:
        if reporting:
            return 1
        return internal_failure(bound, "outcome shape invalid")
    fields = _outcome_fields(outcome)
    if fields is None:
        if reporting:
            return 1
        return internal_failure(bound, "outcome shape invalid")
    status, result_bytes, error_bytes, csv_bytes = fields
    if type(status) is not str or status not in {"success", "input-refusal", "internal-failure"}:
        if reporting:
            return 1
        return internal_failure(bound, "outcome shape invalid")
    if not _outcome_shape_ok(status, result_bytes, error_bytes, csv_bytes):
        if reporting:
            return 1
        return internal_failure(bound, "outcome shape invalid")
    if status == "success":
        return _write_success(bound, result_bytes)
    if status == "input-refusal":
        return _write_refusal(bound, error_bytes, csv_bytes)
    if error_bytes is None:
        return 1
    _write_internal_bytes(bound, error_bytes)
    return 1


def internal_failure(bound: Bound, message: str) -> int:
    packed = _factory_outcome(message)
    if packed is None:
        return 1
    return write_outcome(packed, bound, reporting=True)


def run_command(argv, cwd: str) -> int:
    """Run one CLI invocation. Returns the process exit code."""

    if type(argv) is not list and type(argv) is not tuple:
        return 1
    if len(argv) != 6:
        return 1
    command = argv[1]
    if argv[2] != "--input" or argv[4] != "--output":
        return 1
    input_path = argv[3]
    output_path = argv[5]
    if type(command) is not str or type(input_path) is not str or type(output_path) is not str:
        return 1
    run_id = _run_id_of(cwd)
    if run_id is None or run_id == LOCAL_MARKER:
        return 1
    bound = _path_contract(input_path, output_path, cwd)
    if bound is None:
        return 1
    if command not in COMMANDS:
        try:
            outcome = wrap(command, b"", None, None)
        except Exception:
            return internal_failure(bound, "outcome shape invalid")
        return write_outcome(outcome, bound)
    if not _recheck_bound(bound) or open_ordinary(bound.input_path) != ORDINARY:
        return 1
    request_bytes = bounded_ordinary_read(bound.input_path)
    if type(request_bytes) is not bytes:
        return internal_failure(bound, "input read failed")
    pins = _load_pins()
    if pins is None:
        return internal_failure(bound, "trusted pin inventory failed")
    selected = _select_pin(command, request_bytes, pins)
    if selected is INTERNAL_FAILURE or type(selected) is not TrustedPin:
        return internal_failure(bound, "bootstrap admission failed")
    try:
        outcome = wrap(command, request_bytes, selected, NormalizationContext(run_id))
    except Exception:
        return internal_failure(bound, "outcome shape invalid")
    return write_outcome(outcome, bound)


def main(argv=None) -> None:
    if argv is None:
        argv = sys.argv
    raise SystemExit(run_command(list(argv), os.getcwd()))


if __name__ == "__main__":
    main()
