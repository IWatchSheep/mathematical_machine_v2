"""INFRA-01 exact exchange.

Translation of the approved pseudocode in design/PSEUDOCODE.md.
Observable decisions follow design/FLOWCHART.md nodes F1 through F5,
including the Assignment 07A and 07B revision notes.

Interface version 1 of this repository. That label is an engineering
decision. It is not the wire format version 1.0.0.

This module adds no mathematical branch and no project schema.
"""

from math import gcd
import hashlib
import re

# Engineering decision: this repository's interface version.
# Distinct from the wire literal format_version 1.0.0.
INTERFACE_VERSION = "1"

BYTE_LIMIT = 1048576
MAX_DEPTH = 32
MAX_DIGITS = 100
_DIGIT_BOUND = 10**100

FORMAT_NAME = "machine_exchange"
FORMAT_VERSION = "1.0.0"
ERROR_SCHEMA = "machine-exchange.error"
ERROR_SCHEMA_VERSION = "1.0.0"

_OK = object()

_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,63}$")
_RUN = re.compile(r"^[0-9a-f]{32}$")
_SHA = re.compile(r"^[0-9a-f]{64}$")
_VER = re.compile(r"^(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)$")
_FRAC = re.compile(r"^[+-]?[0-9]+(/[+-]?[0-9]+)?$")
_INT_TOKEN = re.compile(r"-?(0|[1-9][0-9]*)$")
_JSON_NUMBER = re.compile(
    r"-?(0|[1-9][0-9]*)(\.[0-9]+)?([eE][+-]?[0-9]+)?$"
)

_SCALARS = frozenset({
    "INT", "NAT", "POS", "RAT", "TIME", "WIDTH", "HEIGHT", "OFFSET",
    "BOOL", "TEXT", "ID", "SHA", "RUN", "VER",
})
_RATIONAL_SCALARS = frozenset({"RAT", "TIME", "WIDTH", "HEIGHT", "OFFSET"})
_INTEGER_SCALARS = frozenset({"INT", "NAT", "POS"})
_PATTERN_SCALARS = {"ID": _ID, "SHA": _SHA, "RUN": _RUN, "VER": _VER}

_ENVELOPE = frozenset({
    "format", "format_version", "schema", "schema_version",
    "payload", "provenance",
})
_ENVELOPE_REQUIRED = (
    "format", "format_version", "schema", "schema_version", "payload",
)
_PROVENANCE_REQUIRED = ("producer", "inputs")
_PRODUCER_FIELDS = ("component", "interface_version", "artifact_version")
_INPUT_FIELDS = ("name", "sha256")

# Internal class → wire kind, category, default role, default message.
# Pseudocode §4. Engineering vocabulary, not a README list.
_WIRE = {
    "invalid-utf8": (
        "invalid-utf8", "InputError", "document",
        "The input is not UTF-8.",
    ),
    "invalid-json": (
        "invalid-json", "InputError", "document",
        "The input is not one JSON object.",
    ),
    "unpaired-surrogate": (
        "invalid-json", "InputError", "value",
        "A string escape is not one Unicode scalar.",
    ),
    "resource-limit": (
        "invalid-json", "InputError", "document",
        "The input exceeds 1048576 bytes.",
    ),
    "json-float": (
        "json-float", "UnsupportedInput", "value",
        "A JSON float is not an exact integer.",
    ),
    "nan": (
        "nonfinite-number", "UnsupportedInput", "value",
        "A non-finite number is not an exact value.",
    ),
    "infinity": (
        "nonfinite-number", "UnsupportedInput", "value",
        "A non-finite number is not an exact value.",
    ),
    "duplicate-key": (
        "duplicate-key", "InputError", "key",
        "An object key is repeated.",
    ),
    "json-null": (
        "json-null", "InputError", "value",
        "JSON null is not a value.",
    ),
    "malformed-fraction": (
        "malformed-fraction", "InputError", "value",
        "The fraction spelling is not a decimal candidate.",
    ),
    "zero-denominator": (
        "zero-denominator", "InputError", "value",
        "The fraction has a zero denominator.",
    ),
    "noncanonical-fraction": (
        "noncanonical-fraction", "InputError", "value",
        "The fraction spelling is not canonical.",
    ),
    "bool-for-integer": (
        "bool-for-integer", "InputError", "value",
        "A Boolean is not an integer.",
    ),
    "unknown-field": (
        "schema", "InputError", "key",
        "The field is not declared.",
    ),
    "missing-field": (
        "schema", "InputError", "missing",
        "The required field is absent.",
    ),
    "type-constraint": (
        "schema", "InputError", "value",
        "The value is outside the type constraint.",
    ),
    "wrong-type": (
        "wrong-type", "InputError", "value",
        "The JSON kind is not the kind required by the field.",
    ),
    "unknown-schema": (
        "unknown-schema", "InputError", "document",
        "The schema is not in the registry.",
    ),
    "format-mismatch": (
        "format-mismatch", "InputError", "document",
        "The format or format version is not the exchange format.",
    ),
    "registry": ("", "", "", ""),
}

MSG_BYTE = "The input exceeds 1048576 bytes."
MSG_CANON = "The canonical document exceeds 1048576 bytes."
MSG_DEPTH = "The input exceeds depth 32."
MSG_DIGITS = "The input exceeds 100 digits."


def _summary_message(count):
    return "The rejection report omits " + str(count) + " faults."


class Fault:
    """One located defect. Pseudocode §1.

    ``kind`` and ``category`` are the wire mapping in pseudocode §4.
    ``class_name`` is the internal class. Line and column are 1-based,
    or absent when no token locates the fault.
    """

    __slots__ = (
        "class_name", "location", "line", "column", "text",
        "message", "role", "kind", "category", "_token",
    )

    def __init__(self, *args, **kwargs):
        raise TypeError("use fault")

    def __setattr__(self, name, value):
        raise AttributeError("a fault record cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a fault record cannot be changed")

    def __eq__(self, other):
        if type(other) is not Fault:
            return NotImplemented
        return (
            self.class_name == other.class_name
            and self.location == other.location
            and self.line == other.line
            and self.column == other.column
            and self.text == other.text
            and self.message == other.message
            and self.role == other.role
        )

    def __repr__(self):
        return (
            f"Fault({self.class_name!r}, {self.location!r}, "
            f"line={self.line!r}, column={self.column!r})"
        )


def _new_fault(class_name, location, message, role, line, column, text):
    kind, category, default_role, default_message = _WIRE[class_name]
    if message is None:
        message = default_message
    if role is None:
        role = default_role
    record = object.__new__(Fault)
    object.__setattr__(record, "class_name", class_name)
    object.__setattr__(record, "location", location)
    object.__setattr__(record, "line", line)
    object.__setattr__(record, "column", column)
    object.__setattr__(record, "text", text)
    object.__setattr__(record, "message", message)
    object.__setattr__(record, "role", role)
    object.__setattr__(record, "kind", kind)
    object.__setattr__(record, "category", category)
    object.__setattr__(record, "_token", _OK)
    return record


def fault(class_name, location, *, message=None, role=None,
          line=None, column=None, text=""):
    """Build one fault for ``rejection_package``.

    The wire kind and category come from the approved mapping.
    A registry fault is not a document fault; pass it to
    ``rejection_package`` and that function returns ``RegistryFault``.
    """

    if type(class_name) is not str or class_name not in _WIRE:
        raise TypeError("unknown fault class")
    if type(location) is not str or type(text) is not str:
        raise TypeError("location and text must be strings")
    if message is not None and type(message) is not str:
        raise TypeError("message must be a string")
    if role is not None and type(role) is not str:
        raise TypeError("role must be a string")
    if not _coordinate(line):
        raise TypeError("line must be a 1-based integer")
    if not _coordinate(column):
        raise TypeError("column must be a 1-based integer")
    if class_name == "registry":
        raise TypeError("a registry fault is not a document fault")
    return _new_fault(class_name, location, message, role, line, column, text)


class RegistryFault:
    """Caller registry is ill-formed. Pseudocode §2.

    No error document and no problems CSV are produced.
    """

    __slots__ = ("message", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("registry faults are returned by the codec")

    def __setattr__(self, name, value):
        raise AttributeError("a registry fault cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a registry fault cannot be changed")

    def __repr__(self):
        return f"RegistryFault({self.message!r})"


def _registry_fault(message):
    record = object.__new__(RegistryFault)
    object.__setattr__(record, "message", message)
    object.__setattr__(record, "_token", _OK)
    return record


class Rejection:
    """A document rejection. Pseudocode §8.

    ``error_bytes`` is the error document. ``csv_bytes`` is the problems
    CSV of those same rows. Neither is a successful document, and neither
    is a fingerprint or a payload of the rejected input.
    """

    __slots__ = ("faults", "error_bytes", "csv_bytes", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("rejections are returned by the codec")

    def __setattr__(self, name, value):
        raise AttributeError("a rejection record cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a rejection record cannot be changed")

    def __repr__(self):
        return f"Rejection(faults={len(self.faults)})"


def _new_rejection(faults, error_bytes, csv_bytes):
    record = object.__new__(Rejection)
    object.__setattr__(record, "faults", faults)
    object.__setattr__(record, "error_bytes", error_bytes)
    object.__setattr__(record, "csv_bytes", csv_bytes)
    object.__setattr__(record, "_token", _OK)
    return record


class Rational:
    """Exact rational already in lowest terms, denominator positive.

    The public constructor is ``rational``. A forged record is rechecked
    at encode. Pseudocode §1 and §3.
    """

    __slots__ = ("numerator", "denominator", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("use rational")

    def __setattr__(self, name, value):
        raise AttributeError("a rational cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a rational cannot be changed")

    def __eq__(self, other):
        if type(other) is not Rational:
            return NotImplemented
        return (
            self.numerator == other.numerator
            and self.denominator == other.denominator
        )

    def __hash__(self):
        return hash((self.numerator, self.denominator))

    def __repr__(self):
        return f"Rational({self.numerator}, {self.denominator})"


def _install_rational(numerator, denominator):
    record = object.__new__(Rational)
    object.__setattr__(record, "numerator", numerator)
    object.__setattr__(record, "denominator", denominator)
    object.__setattr__(record, "_token", _OK)
    return record


def rational(numerator, denominator=1):
    """Reduce an exact integer ratio.

    A Boolean or a subclass of ``int`` is ``TypeError``. A zero
    denominator is ``ValueError``. Encode still rechecks a forged
    unreduced record. Flowchart F3.
    """

    if type(numerator) is not int or type(denominator) is not int:
        raise TypeError("a rational is a ratio of exact integers")
    if denominator == 0:
        raise ValueError("a rational denominator is not zero")
    divisor = gcd(abs(numerator), abs(denominator))
    numerator //= divisor
    denominator //= divisor
    if denominator < 0:
        numerator = -numerator
        denominator = -denominator
    return _install_rational(numerator, denominator)


class Tagged:
    """Immutable tagged object. The ``type`` name is not a field."""

    __slots__ = ("type_name", "fields", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("use tagged")

    def __setattr__(self, name, value):
        raise AttributeError("a tagged object cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a tagged object cannot be changed")

    def get(self, name):
        for key, value in self.fields:
            if key == name:
                return value
        raise KeyError(name)

    def __eq__(self, other):
        if type(other) is not Tagged:
            return NotImplemented
        return self.type_name == other.type_name and self.fields == other.fields

    def __repr__(self):
        return f"Tagged({self.type_name!r}, {self.fields!r})"


def _install_tagged(type_name, fields):
    record = object.__new__(Tagged)
    object.__setattr__(record, "type_name", type_name)
    object.__setattr__(record, "fields", fields)
    object.__setattr__(record, "_token", _OK)
    return record


def _freeze_typed(value):
    """Copy a caller value into an immutable exact value.

    A Boolean is kept as a Boolean. A subclass of int, str, list, or
    Rational is not an exact value.
    """

    if type(value) is bool or type(value) is int or type(value) is str:
        return value
    if type(value) is Rational:
        return value
    if type(value) is Tagged:
        return value
    if type(value) is tuple or type(value) is list:
        return tuple(_freeze_typed(item) for item in value)
    raise TypeError("a typed value has an exact kind")


def tagged(type_name, fields):
    """Build a tagged object. Field order is stored by Unicode code point.

    The name ``type`` is not a field. A Boolean may be stored; encode
    rejects it where an integer is required.
    """

    if type(type_name) is not str:
        raise TypeError("a type name is a string")
    if type(fields) is dict:
        pairs = list(fields.items())
    elif type(fields) is list or type(fields) is tuple:
        pairs = []
        for item in fields:
            if type(item) is tuple and len(item) == 2:
                pairs.append(item)
            elif type(item) is list and len(item) == 2:
                pairs.append((item[0], item[1]))
            else:
                raise TypeError("a field is a name and a value")
    else:
        raise TypeError("fields must be a dict, list, or tuple")
    copied = []
    seen = set()
    for name, value in pairs:
        if type(name) is not str:
            raise TypeError("a field name is a string")
        if name == "type" or name in seen:
            raise TypeError("a field name is reserved or repeated")
        seen.add(name)
        copied.append((name, _freeze_typed(value)))
    copied.sort(key=lambda item: item[0])
    return _install_tagged(type_name, tuple(copied))


class InputItem:
    """One provenance input, in the caller's order."""

    __slots__ = ("name", "sha256", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("use input_item")

    def __setattr__(self, name, value):
        raise AttributeError("an input item cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("an input item cannot be changed")

    def __eq__(self, other):
        if type(other) is not InputItem:
            return NotImplemented
        return self.name == other.name and self.sha256 == other.sha256

    def __repr__(self):
        return f"InputItem({self.name!r})"


def input_item(name, sha256):
    if type(name) is not str or type(sha256) is not str:
        raise TypeError("an input item is two strings")
    record = object.__new__(InputItem)
    object.__setattr__(record, "name", name)
    object.__setattr__(record, "sha256", sha256)
    object.__setattr__(record, "_token", _OK)
    return record


class Provenance:
    """Fixed provenance shape. §G.4.1. No ``type`` tag."""

    __slots__ = (
        "component", "interface_version", "artifact_version",
        "inputs", "_token",
    )

    def __init__(self, *args, **kwargs):
        raise TypeError("use provenance")

    def __setattr__(self, name, value):
        raise AttributeError("a provenance record cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a provenance record cannot be changed")

    def __eq__(self, other):
        if type(other) is not Provenance:
            return NotImplemented
        return (
            self.component == other.component
            and self.interface_version == other.interface_version
            and self.artifact_version == other.artifact_version
            and self.inputs == other.inputs
        )

    def __repr__(self):
        return f"Provenance({self.component!r})"


def provenance(component, interface_version, artifact_version, inputs):
    if (
        type(component) is not str
        or type(interface_version) is not str
        or type(artifact_version) is not str
    ):
        raise TypeError("producer fields are strings")
    if type(inputs) is not list and type(inputs) is not tuple:
        raise TypeError("inputs must be a list or a tuple")
    copied = []
    for item in inputs:
        if type(item) is not InputItem:
            raise TypeError("each input must be an input item")
        copied.append(item)
    record = object.__new__(Provenance)
    object.__setattr__(record, "component", component)
    object.__setattr__(record, "interface_version", interface_version)
    object.__setattr__(record, "artifact_version", artifact_version)
    object.__setattr__(record, "inputs", tuple(copied))
    object.__setattr__(record, "_token", _OK)
    return record


class Incoming:
    """Typed document to encode. Format literals are supplied by encode."""

    __slots__ = (
        "schema_id", "schema_version", "payload", "provenance", "_token",
    )

    def __init__(self, *args, **kwargs):
        raise TypeError("use incoming")

    def __setattr__(self, name, value):
        raise AttributeError("an incoming record cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("an incoming record cannot be changed")

    def __repr__(self):
        return f"Incoming({self.schema_id!r}, {self.schema_version!r})"


def incoming(schema_id, schema_version, payload, provenance=None):
    if type(schema_id) is not str or type(schema_version) is not str:
        raise TypeError("schema identity must be strings")
    if type(payload) is not Tagged:
        raise TypeError("payload must be a tagged object")
    if provenance is not None and type(provenance) is not Provenance:
        raise TypeError("provenance must be a provenance record")
    record = object.__new__(Incoming)
    object.__setattr__(record, "schema_id", schema_id)
    object.__setattr__(record, "schema_version", schema_version)
    object.__setattr__(record, "payload", payload)
    object.__setattr__(record, "provenance", provenance)
    object.__setattr__(record, "_token", _OK)
    return record


class Document:
    """Immutable accepted document. Pseudocode §1 and §5.

    The only successful creation path is ``decode_document`` or the
    encode path's internal acceptance. Calling ``Document(...)`` raises
    ``TypeError``.
    """

    __slots__ = (
        "format", "format_version", "schema", "schema_version",
        "payload", "provenance", "canonical", "_schema", "_token",
    )

    def __init__(self, *args, **kwargs):
        raise TypeError("use decode_document")

    def __setattr__(self, name, value):
        raise AttributeError("a document cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a document cannot be changed")

    def __eq__(self, other):
        if type(other) is not Document:
            return NotImplemented
        return (
            self.schema == other.schema
            and self.schema_version == other.schema_version
            and self.payload == other.payload
            and self.provenance == other.provenance
            and self.canonical == other.canonical
        )

    def __repr__(self):
        return f"Document({self.schema!r}, {self.schema_version!r})"


def _install_document(schema, schema_version, payload, provenance,
                      canonical, schema_entry):
    record = object.__new__(Document)
    object.__setattr__(record, "format", FORMAT_NAME)
    object.__setattr__(record, "format_version", FORMAT_VERSION)
    object.__setattr__(record, "schema", schema)
    object.__setattr__(record, "schema_version", schema_version)
    object.__setattr__(record, "payload", payload)
    object.__setattr__(record, "provenance", provenance)
    object.__setattr__(record, "canonical", canonical)
    object.__setattr__(record, "_schema", schema_entry)
    object.__setattr__(record, "_token", _OK)
    return record


class Scalar:
    """A §G.1.2 scalar name."""

    __slots__ = ("name", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("use scalar")

    def __setattr__(self, name, value):
        raise AttributeError("a type descriptor cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a type descriptor cannot be changed")

    def __repr__(self):
        return f"Scalar({self.name!r})"


class EnumType:
    """Closed list of strings."""

    __slots__ = ("values", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("use enumeration")

    def __setattr__(self, name, value):
        raise AttributeError("a type descriptor cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a type descriptor cannot be changed")

    def __repr__(self):
        return f"EnumType({self.values!r})"


class ListType:
    """LIST of one descriptor."""

    __slots__ = ("item", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("use list_of")

    def __setattr__(self, name, value):
        raise AttributeError("a type descriptor cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a type descriptor cannot be changed")

    def __repr__(self):
        return "ListType(...)"


class ObjectRef:
    """OBJECT of a name in the same schema."""

    __slots__ = ("name", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("use object_of")

    def __setattr__(self, name, value):
        raise AttributeError("a type descriptor cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a type descriptor cannot be changed")

    def __repr__(self):
        return f"ObjectRef({self.name!r})"


class Field:
    """One registry field. The name ``type`` is rejected when the registry is taken."""

    __slots__ = ("name", "presence", "type", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("use field")

    def __setattr__(self, name, value):
        raise AttributeError("a field record cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a field record cannot be changed")

    def __repr__(self):
        return f"Field({self.name!r}, {self.presence!r})"


class ObjectType:
    """Named object type. Field order is the registry order."""

    __slots__ = ("name", "fields", "_token")

    def __init__(self, *args, **kwargs):
        raise TypeError("use object_type")

    def __setattr__(self, name, value):
        raise AttributeError("an object type cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("an object type cannot be changed")

    def __repr__(self):
        return f"ObjectType({self.name!r})"


class Schema:
    """One versioned registry entry. E-D.1."""

    __slots__ = (
        "schema_id", "version", "root", "types", "_by_name", "_token",
    )

    def __init__(self, *args, **kwargs):
        raise TypeError("use schema")

    def __setattr__(self, name, value):
        raise AttributeError("a schema record cannot be changed")

    def __delattr__(self, name):
        raise AttributeError("a schema record cannot be changed")

    def __repr__(self):
        return f"Schema({self.schema_id!r}, {self.version!r})"


def _descriptor(value):
    return (
        type(value) is Scalar
        or type(value) is EnumType
        or type(value) is ListType
        or type(value) is ObjectRef
    )


def scalar(name):
    if type(name) is not str or name not in _SCALARS:
        raise TypeError("unknown scalar")
    record = object.__new__(Scalar)
    object.__setattr__(record, "name", name)
    object.__setattr__(record, "_token", _OK)
    return record


def enumeration(values):
    if type(values) is not list and type(values) is not tuple:
        raise TypeError("an enumeration is a list or a tuple of strings")
    copied = []
    for item in values:
        if type(item) is not str:
            raise TypeError("an enumeration value is a string")
        copied.append(item)
    record = object.__new__(EnumType)
    object.__setattr__(record, "values", tuple(copied))
    object.__setattr__(record, "_token", _OK)
    return record


def list_of(item):
    if not _descriptor(item):
        raise TypeError("a list needs a type descriptor")
    record = object.__new__(ListType)
    object.__setattr__(record, "item", item)
    object.__setattr__(record, "_token", _OK)
    return record


def object_of(name):
    if type(name) is not str:
        raise TypeError("an object reference needs a name")
    record = object.__new__(ObjectRef)
    object.__setattr__(record, "name", name)
    object.__setattr__(record, "_token", _OK)
    return record


def field(name, presence, type_desc):
    if type(name) is not str or type(presence) is not str:
        raise TypeError("a field name and presence are strings")
    if not _descriptor(type_desc):
        raise TypeError("a field needs a type descriptor")
    record = object.__new__(Field)
    object.__setattr__(record, "name", name)
    object.__setattr__(record, "presence", presence)
    object.__setattr__(record, "type", type_desc)
    object.__setattr__(record, "_token", _OK)
    return record


def object_type(name, fields):
    if type(name) is not str:
        raise TypeError("an object type name is a string")
    if type(fields) is not list and type(fields) is not tuple:
        raise TypeError("fields must be a list or a tuple")
    copied = []
    for item in fields:
        if type(item) is not Field:
            raise TypeError("each field must be a field record")
        copied.append(item)
    record = object.__new__(ObjectType)
    object.__setattr__(record, "name", name)
    object.__setattr__(record, "fields", tuple(copied))
    object.__setattr__(record, "_token", _OK)
    return record


def schema(schema_id, version, root, types):
    if (
        type(schema_id) is not str
        or type(version) is not str
        or type(root) is not str
    ):
        raise TypeError("schema identity is strings")
    if type(types) is not list and type(types) is not tuple:
        raise TypeError("object types must be a list or a tuple")
    copied = []
    for item in types:
        if type(item) is not ObjectType:
            raise TypeError("each object type must be an object type")
        copied.append(item)
    record = object.__new__(Schema)
    object.__setattr__(record, "schema_id", schema_id)
    object.__setattr__(record, "version", version)
    object.__setattr__(record, "root", root)
    object.__setattr__(record, "types", tuple(copied))
    object.__setattr__(record, "_by_name", None)
    object.__setattr__(record, "_token", _OK)
    return record


_ABSENT = object()


def _read(record, name):
    """Read one slot. A missing slot is not an exception for the caller."""

    try:
        return object.__getattribute__(record, name)
    except AttributeError:
        return _ABSENT


def _copy_descriptor(desc, visiting=None):
    if visiting is None:
        visiting = set()
    if id(desc) in visiting:
        return None
    if type(desc) is Scalar:
        name = _read(desc, "name")
        if type(name) is not str or name not in _SCALARS:
            return None
        return scalar(name)
    if type(desc) is EnumType:
        values = _read(desc, "values")
        if type(values) is not tuple:
            return None
        copied = []
        for item in values:
            if type(item) is not str:
                return None
            copied.append(item)
        return enumeration(tuple(copied))
    if type(desc) is ListType:
        visiting.add(id(desc))
        item = _copy_descriptor(_read(desc, "item"), visiting)
        visiting.discard(id(desc))
        if item is None:
            return None
        return list_of(item)
    if type(desc) is ObjectRef:
        name = _read(desc, "name")
        if type(name) is not str:
            return None
        return object_of(name)
    return None


def _copy_schema(entry):
    if type(entry) is not Schema:
        return None
    schema_id = _read(entry, "schema_id")
    version = _read(entry, "version")
    root = _read(entry, "root")
    types = _read(entry, "types")
    if (
        type(schema_id) is not str
        or type(version) is not str
        or type(root) is not str
        or type(types) is not tuple
    ):
        return None
    copied_types = []
    for obj in types:
        if type(obj) is not ObjectType:
            return None
        name = _read(obj, "name")
        fields = _read(obj, "fields")
        if type(name) is not str or type(fields) is not tuple:
            return None
        copied_fields = []
        for item in fields:
            if type(item) is not Field:
                return None
            field_name = _read(item, "name")
            presence = _read(item, "presence")
            if type(field_name) is not str or type(presence) is not str:
                return None
            copied = _copy_descriptor(_read(item, "type"))
            if copied is None:
                return None
            copied_fields.append(field(field_name, presence, copied))
        copied_types.append(object_type(name, tuple(copied_fields)))
    return schema(schema_id, version, root, tuple(copied_types))


def _surrogate_escape(text):
    """Source-escape spelling of the first unpaired surrogate, or None.

    A Python string stores a surrogate as one code point. That code point
    is not a Unicode scalar. The escape keeps later records UTF-8.
    """

    if type(text) is not str:
        return None
    for char in text:
        code = ord(char)
        if 0xD800 <= code <= 0xDFFF:
            return "\\u" + format(code, "04x")
    return None


def _surrogate_fault(text, location, role):
    escape = _surrogate_escape(text)
    if escape is None:
        return None
    return _new_fault(
        "unpaired-surrogate", location, None, role, None, None, escape,
    )


def _descriptor_well_formed(desc, names):
    if type(desc) is Scalar:
        return desc.name in _SCALARS
    if type(desc) is EnumType:
        if type(desc.values) is not tuple or len(desc.values) == 0:
            return False
        seen = set()
        for item in desc.values:
            if type(item) is not str or _surrogate_escape(item) is not None or item in seen:
                return False
            seen.add(item)
        return True
    if type(desc) is ListType:
        return _descriptor_well_formed(desc.item, names)
    if type(desc) is ObjectRef:
        return _surrogate_escape(desc.name) is None and desc.name in names
    return False


def _schema_well_formed(entry):
    if _surrogate_escape(entry.schema_id) is not None or _ID.fullmatch(entry.schema_id) is None:
        return False
    if _surrogate_escape(entry.version) is not None or _VER.fullmatch(entry.version) is None:
        return False
    if _surrogate_escape(entry.root) is not None:
        return False
    names = []
    for obj in entry.types:
        if _surrogate_escape(obj.name) is not None or obj.name in names:
            return False
        names.append(obj.name)
    if entry.root not in names:
        return False
    name_set = set(names)
    for obj in entry.types:
        seen = set()
        for item in obj.fields:
            if (
                _surrogate_escape(item.name) is not None
                or item.name == "type"
                or item.name in seen
            ):
                return False
            if item.presence != "required" and item.presence != "optional":
                return False
            if not _descriptor_well_formed(item.type, name_set):
                return False
            seen.add(item.name)
    return True


def _index_schema(entry):
    by_name = {}
    for obj in entry.types:
        field_map = {}
        for item in obj.fields:
            field_map[item.name] = item
        by_name[obj.name] = (obj, field_map)
    object.__setattr__(entry, "_by_name", by_name)
    return entry


def take_registry(registry):
    """Copy the registry, then check the copy. Pseudocode §2.

    A list or tuple subclass is ill-formed. A schema subclass is
    ill-formed. The document bytes are not read.
    """

    if type(registry) is not list and type(registry) is not tuple:
        return _registry_fault("The registry is not a list or a tuple.")
    copied = []
    for entry in registry:
        snapshot = _copy_schema(entry)
        if snapshot is None:
            return _registry_fault("A registry entry is not an exact schema.")
        copied.append(snapshot)
    seen = set()
    for entry in copied:
        if not _schema_well_formed(entry):
            return _registry_fault("The registry is not well formed.")
        pair = (entry.schema_id, entry.version)
        if pair in seen:
            return _registry_fault("A schema identity is repeated.")
        seen.add(pair)
        _index_schema(entry)
    return tuple(copied)


def _lookup(snapshot, schema_id, version):
    for entry in snapshot:
        if type(entry) is not Schema:
            continue
        if (
            _read(entry, "schema_id") == schema_id
            and _read(entry, "version") == version
        ):
            return entry
    return None


def _spell_integer(number):
    if number == 0:
        return "0"
    if number < 0:
        return "-" + str(-number)
    return str(number)


def _spell_fraction(numerator, denominator):
    """Pseudocode §3. The value is already reduced and the denominator is positive."""

    if numerator == 0:
        return "0"
    if denominator == 1:
        return _spell_integer(numerator)
    return _spell_integer(numerator) + "/" + _spell_integer(denominator)


def _stored_spell(numerator, denominator):
    if denominator == 1:
        return _spell_integer(numerator)
    return _spell_integer(numerator) + "/" + _spell_integer(denominator)


def _digit_run(part):
    if part[0] in "+-":
        return part[1:]
    return part


def _parse_fraction(text):
    """Pseudocode §3. More than 100 digits returns before conversion."""

    if type(text) is not str or _FRAC.fullmatch(text) is None:
        return "malformed-fraction", None
    if "/" in text:
        left, right = text.split("/", 1)
    else:
        left, right = text, None
    if len(_digit_run(left)) > MAX_DIGITS:
        return "resource-limit", None
    if right is not None and len(_digit_run(right)) > MAX_DIGITS:
        return "resource-limit", None
    if right is not None and int(right) == 0:
        return "zero-denominator", None
    numerator = int(left)
    denominator = 1 if right is None else int(right)
    divisor = gcd(abs(numerator), abs(denominator))
    numerator //= divisor
    denominator //= divisor
    if denominator < 0:
        numerator = -numerator
        denominator = -denominator
    if _spell_fraction(numerator, denominator) != text:
        return "noncanonical-fraction", None
    return "ok", _install_rational(numerator, denominator)


def _too_many_digits(number):
    if type(number) is not int:
        return False
    if number < 0:
        number = -number
    return number >= _DIGIT_BOUND


def _coordinate(value):
    """A present line or column is 1-based and has at most 100 digits."""

    if value is None:
        return True
    if type(value) is not int or value < 1 or _too_many_digits(value):
        return False
    return True


def _escape_pointer(key):
    return key.replace("~", "~0").replace("/", "~1")


def _join(parent, key):
    return parent + "/" + _escape_pointer(key)


def _canon_string(text):
    """Requirements §7. Controls are ``\\u`` and four lowercase hex digits."""

    parts = ['"']
    for char in text:
        code = ord(char)
        if char == '"' or char == "\\":
            parts.append("\\")
            parts.append(char)
        elif code < 0x20:
            parts.append("\\u")
            parts.append(f"{code:04x}")
        else:
            parts.append(char)
    parts.append('"')
    return "".join(parts)


def _canon(value):
    """Canonical JSON spelling. Booleans are tested before integers."""

    if type(value) is bool:
        return "true" if value else "false"
    if type(value) is int:
        return str(value)
    if type(value) is str:
        return _canon_string(value)
    if type(value) is list or type(value) is tuple:
        return "[" + ",".join(_canon(item) for item in value) + "]"
    if type(value) is dict:
        keys = sorted(value)
        body = ",".join(
            _canon_string(key) + ":" + _canon(value[key]) for key in keys
        )
        return "{" + body + "}"
    raise TypeError("a canonical value has an exact kind")


def _spell_typed(value):
    if type(value) is bool or type(value) is int or type(value) is str:
        return value
    if type(value) is Rational:
        numerator = _read(value, "numerator")
        denominator = _read(value, "denominator")
        if type(numerator) is not int or type(denominator) is not int:
            raise TypeError("invalid typed value")
        return _spell_fraction(numerator, denominator)
    if type(value) is tuple or type(value) is list:
        return [_spell_typed(item) for item in value]
    if type(value) is Tagged:
        type_name = _read(value, "type_name")
        fields = _read(value, "fields")
        if type(type_name) is not str or type(fields) not in (tuple, list):
            raise TypeError("invalid typed value")
        spelled = {"type": type_name}
        for pair in fields:
            if type(pair) is not tuple or len(pair) != 2:
                raise TypeError("invalid typed value")
            name, item = pair
            spelled[name] = _spell_typed(item)
        return spelled
    if type(value) is Provenance:
        inputs = _read(value, "inputs")
        if type(inputs) not in (tuple, list):
            raise TypeError("invalid typed value")
        producer = {}
        for name in ("artifact_version", "component", "interface_version"):
            text = _read(value, name)
            if type(text) is not str:
                raise TypeError("invalid typed value")
            producer[name] = text
        rows = []
        for item in inputs:
            if type(item) is not InputItem:
                raise TypeError("invalid typed value")
            item_name = _read(item, "name")
            digest = _read(item, "sha256")
            if type(item_name) is not str or type(digest) is not str:
                raise TypeError("invalid typed value")
            rows.append({"name": item_name, "sha256": digest})
        return {"inputs": rows, "producer": producer}
    raise TypeError("a typed value has an exact kind")


def _document_spelling(schema_id, schema_version, payload, provenance,
                       format_name=FORMAT_NAME, format_version=FORMAT_VERSION):
    """Spell one accepted document. The stored literals are not replaced."""

    if format_name != FORMAT_NAME or format_version != FORMAT_VERSION:
        raise TypeError("invalid document")
    spelled = {
        "format": format_name,
        "format_version": format_version,
        "payload": _spell_typed(payload),
        "schema": schema_id,
        "schema_version": schema_version,
    }
    if provenance is not None:
        spelled["provenance"] = _spell_typed(provenance)
    return _canon(spelled).encode("utf-8")


def _csv_cell(text):
    if text and text[0] in "=\t\r+-@":
        text = "'" + text
    if any(char in text for char in ',"\r\n'):
        return '"' + text.replace('"', '""') + '"'
    return text


def _csv_bytes(rows):
    lines = ["role,kind,line,column,path,text,message"]
    for item in rows:
        line = "" if item.line is None else str(item.line)
        column = "" if item.column is None else str(item.column)
        cells = (
            item.role, item.kind, line, column,
            item.location, item.text, item.message,
        )
        lines.append(",".join(_csv_cell(cell) for cell in cells))
    return ("\n".join(lines) + "\n").encode("utf-8")


def _error_object(item):
    obj = {
        "category": item.category,
        "kind": item.kind,
        "location": item.location,
        "message": item.message,
        "type": "Error",
    }
    if type(item.line) is int:
        obj["line"] = item.line
    if type(item.column) is int:
        obj["column"] = item.column
    return obj


def _report_bytes(rows):
    spelled = {
        "format": FORMAT_NAME,
        "format_version": FORMAT_VERSION,
        "payload": {
            "errors": [_error_object(item) for item in rows],
            "type": "ErrorReport",
        },
        "schema": ERROR_SCHEMA,
        "schema_version": ERROR_SCHEMA_VERSION,
    }
    return _canon(spelled).encode("utf-8")


def _summary_fault(count):
    return _new_fault(
        "resource-limit", "", _summary_message(count), "document",
        None, None, "",
    )


def _fault_complete(item):
    """Every fault slot is present, and the wire kind is the approved mapping."""

    if type(item) is not Fault or _read(item, "_token") is not _OK:
        return False
    class_name = _read(item, "class_name")
    if type(class_name) is not str or class_name not in _WIRE or class_name == "registry":
        return False
    kind, category, _role, _message = _WIRE[class_name]
    for name in ("location", "text", "message", "role", "kind", "category"):
        value = _read(item, name)
        if type(value) is not str or _surrogate_escape(value) is not None:
            return False
    if _read(item, "kind") != kind or _read(item, "category") != category:
        return False
    for name in ("line", "column"):
        if not _coordinate(_read(item, name)):
            return False
    return True


def rejection_package(faults):
    """Package document faults. Pseudocode §8. F5.

    The packager does not decode the report and does not build a second
    report. A lone need for a registry result is ``RegistryFault``.
    """

    if type(faults) is not list and type(faults) is not tuple:
        raise TypeError("faults must be a list or a tuple")
    rows = []
    for item in faults:
        if not _fault_complete(item):
            raise TypeError("each fault must be a fault record")
        rows.append(item)
    if len(rows) == 0:
        raise TypeError("a rejection needs at least one fault")
    full = _report_bytes(rows)
    if len(full) <= BYTE_LIMIT:
        chosen = tuple(rows)
        return _new_rejection(chosen, full, _csv_bytes(chosen))
    # Greatest prefix that fits with one summary. k may be 0.
    low = 0
    high = len(rows) - 1
    best = 0
    while low <= high:
        mid = (low + high) // 2
        omitted = len(rows) - mid
        trial = rows[:mid] + [_summary_fault(omitted)]
        if len(_report_bytes(trial)) <= BYTE_LIMIT:
            best = mid
            low = mid + 1
        else:
            high = mid - 1
    omitted = len(rows) - best
    chosen_list = rows[:best] + [_summary_fault(omitted)]
    chosen = tuple(chosen_list)
    packed = _report_bytes(chosen)
    return _new_rejection(chosen, packed, _csv_bytes(chosen))


# --- parser -----------------------------------------------------------------

class _ScalarNode:
    __slots__ = ("kind", "value", "line", "column", "lexeme", "source")

    def __init__(self, kind, value, line, column, lexeme, source="wire"):
        self.kind = kind
        self.value = value
        self.line = line
        self.column = column
        self.lexeme = lexeme
        self.source = source


class _ListNode:
    __slots__ = ("kind", "items", "line", "column")

    def __init__(self, items, line, column):
        self.kind = "list"
        self.items = items
        self.line = line
        self.column = column


class _ObjectNode:
    __slots__ = ("kind", "pairs", "line", "column")

    def __init__(self, pairs, line, column):
        self.kind = "obj"
        self.pairs = pairs
        self.line = line
        self.column = column


def _node_lexeme(node):
    if type(node) is _ScalarNode:
        return node.lexeme
    if type(node) is _ListNode:
        return "["
    if type(node) is _ObjectNode:
        return "{"
    return ""


class _Parser:
    """Recursive-descent admission. Flowchart F1. First fault stops."""

    def __init__(self, text):
        self.text = text
        self.n = len(text)
        self.i = 0
        self.line = 1
        self.col = 1

    def _peek(self):
        if self.i >= self.n:
            return ""
        return self.text[self.i]

    def _bump(self):
        self.i += 1
        self.col += 1

    def _skip(self):
        while self.i < self.n:
            char = self.text[self.i]
            if char == " " or char == "\t":
                self._bump()
            elif char == "\r":
                self.i += 1
                if self.i < self.n and self.text[self.i] == "\n":
                    self.i += 1
                    self.line += 1
                    self.col = 1
                else:
                    self.col += 1
            elif char == "\n":
                self.i += 1
                self.line += 1
                self.col = 1
            else:
                return

    def _ident(self, char):
        return (
            "A" <= char <= "Z"
            or "a" <= char <= "z"
            or "0" <= char <= "9"
            or char == "_"
        )

    def _invalid(self, line, column, location, lexeme):
        return _new_fault(
            "invalid-json", location, None, "document",
            line, column, lexeme,
        )

    def _keyword(self, word):
        if not self.text.startswith(word, self.i):
            return None
        end = self.i + len(word)
        if end < self.n and self._ident(self.text[end]):
            return None
        line, column = self.line, self.col
        self.i = end
        self.col += len(word)
        return line, column

    def _bad_atom(self, location):
        line, column = self.line, self.col
        start = self.i
        if self.i < self.n and self._ident(self.text[self.i]):
            while self.i < self.n and self._ident(self.text[self.i]):
                self._bump()
        elif self.i < self.n:
            self._bump()
        lexeme = self.text[start:self.i]
        return self._invalid(line, column, location, lexeme)

    def parse_value(self, depth, location):
        # F1 / 07B: the depth test is before the value is read.
        if depth > MAX_DEPTH:
            self._skip()
            if self.i >= self.n:
                return self._invalid(self.line, self.col, location, "")
            return _new_fault(
                "resource-limit", location, MSG_DEPTH, "value",
                self.line, self.col, "",
            )
        self._skip()
        if self.i >= self.n:
            return self._invalid(self.line, self.col, location, "")
        char = self.text[self.i]
        if char == '"':
            return self._string(location, "value")
        if char == "{":
            return self._object(depth, location)
        if char == "[":
            return self._array(depth, location)
        if char == "t":
            found = self._keyword("true")
            if found is None:
                return self._bad_atom(location)
            return _ScalarNode("bool", True, found[0], found[1], "true")
        if char == "f":
            found = self._keyword("false")
            if found is None:
                return self._bad_atom(location)
            return _ScalarNode("bool", False, found[0], found[1], "false")
        if char == "n":
            found = self._keyword("null")
            if found is None:
                return self._bad_atom(location)
            return _new_fault(
                "json-null", location, None, "value",
                found[0], found[1], "null",
            )
        if char == "N":
            found = self._keyword("NaN")
            if found is None:
                return self._bad_atom(location)
            return _new_fault(
                "nan", location, None, "value", found[0], found[1], "NaN",
            )
        if char == "I":
            found = self._keyword("Infinity")
            if found is None:
                return self._bad_atom(location)
            return _new_fault(
                "infinity", location, None, "value",
                found[0], found[1], "Infinity",
            )
        if char == "-":
            found = self._keyword("-Infinity")
            if found is not None:
                return _new_fault(
                    "infinity", location, None, "value",
                    found[0], found[1], "-Infinity",
                )
            return self._number(location)
        if "0" <= char <= "9":
            return self._number(location)
        return self._bad_atom(location)

    def _string(self, location, role):
        line, column = self.line, self.col
        self._bump()
        chars = []
        while self.i < self.n:
            char = self.text[self.i]
            if char == '"':
                self._bump()
                text = "".join(chars)
                return _ScalarNode("str", text, line, column, text)
            if char == "\\":
                fault = self._escape(chars, location, role, line, column)
                if fault is not None:
                    return fault
                continue
            if ord(char) < 0x20:
                return self._invalid(line, column, location, "")
            chars.append(char)
            self._bump()
        return self._invalid(line, column, location, "")

    def _escape(self, chars, location, role, line, column):
        self._bump()
        if self.i >= self.n:
            return self._invalid(line, column, location, "")
        char = self.text[self.i]
        simple = {
            '"': '"', "\\": "\\", "/": "/",
            "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t",
        }
        if char in simple:
            chars.append(simple[char])
            self._bump()
            return None
        if char != "u":
            return self._invalid(line, column, location, "")
        self._bump()
        if self.i + 4 > self.n:
            return self._invalid(line, column, location, "")
        hexdigits = self.text[self.i:self.i + 4]
        if any(item not in "0123456789abcdefABCDEF" for item in hexdigits):
            return self._invalid(line, column, location, "")
        self.i += 4
        self.col += 4
        code = int(hexdigits, 16)
        if 0xD800 <= code <= 0xDBFF:
            if self._take_low(code, chars):
                return None
            return _new_fault(
                "unpaired-surrogate", location, None, role,
                line, column, "\\u" + hexdigits,
            )
        if 0xDC00 <= code <= 0xDFFF:
            return _new_fault(
                "unpaired-surrogate", location, None, role,
                line, column, "\\u" + hexdigits,
            )
        chars.append(chr(code))
        return None

    def _take_low(self, high, chars):
        if self.i + 6 > self.n:
            return False
        if self.text[self.i] != "\\" or self.text[self.i + 1] != "u":
            return False
        hexdigits = self.text[self.i + 2:self.i + 6]
        if any(item not in "0123456789abcdefABCDEF" for item in hexdigits):
            return False
        low = int(hexdigits, 16)
        if not (0xDC00 <= low <= 0xDFFF):
            return False
        self.i += 6
        self.col += 6
        scalar = 0x10000 + ((high - 0xD800) << 10) + (low - 0xDC00)
        chars.append(chr(scalar))
        return True

    def _number(self, location):
        line, column = self.line, self.col
        start = self.i
        if self._peek() == "-":
            self._bump()
        if self.i >= self.n or not ("0" <= self.text[self.i] <= "9"):
            lexeme = self.text[start:self.i] or self._peek()
            if self.i < self.n and not ("0" <= self.text[self.i] <= "9"):
                if self.i == start:
                    self._bump()
                    lexeme = self.text[start:self.i]
            return self._invalid(line, column, location, lexeme)
        while self.i < self.n and "0" <= self.text[self.i] <= "9":
            self._bump()
        if self._peek() == ".":
            self._bump()
            while self.i < self.n and "0" <= self.text[self.i] <= "9":
                self._bump()
        if self._peek() == "e" or self._peek() == "E":
            self._bump()
            if self._peek() == "+" or self._peek() == "-":
                self._bump()
            while self.i < self.n and "0" <= self.text[self.i] <= "9":
                self._bump()
        token = self.text[start:self.i]
        digits = 0
        for char in token:
            if "0" <= char <= "9":
                digits += 1
        if digits > MAX_DIGITS:
            return _new_fault(
                "resource-limit", location, MSG_DIGITS, "value",
                line, column, token,
            )
        if _INT_TOKEN.fullmatch(token) is not None:
            # The token "-0" is the integer 0. Do not keep a negative zero.
            if token == "-0":
                value = 0
            else:
                value = int(token)
            return _ScalarNode("int", value, line, column, token)
        if _JSON_NUMBER.fullmatch(token) is not None:
            return _new_fault(
                "json-float", location, None, "value",
                line, column, token,
            )
        return self._invalid(line, column, location, token)

    def _object(self, depth, location):
        line, column = self.line, self.col
        self._bump()
        self._skip()
        pairs = []
        seen = set()
        if self._peek() == "}":
            self._bump()
            return _ObjectNode(pairs, line, column)
        while True:
            if self._peek() != '"':
                return self._invalid(self.line, self.col, location, self._peek())
            key_node = self._string(location, "key")
            if type(key_node) is Fault:
                return key_node
            self._skip()
            if self._peek() != ":":
                return self._invalid(self.line, self.col, location, self._peek())
            self._bump()
            child_path = _join(location, key_node.value)
            child = self.parse_value(depth + 1, child_path)
            if type(child) is Fault:
                return child
            if key_node.value in seen:
                return _new_fault(
                    "duplicate-key", child_path, None, "key",
                    key_node.line, key_node.column, key_node.value,
                )
            seen.add(key_node.value)
            pairs.append((
                key_node.value, child, key_node.line, key_node.column,
            ))
            self._skip()
            if self._peek() == ",":
                comma_line, comma_col = self.line, self.col
                self._bump()
                self._skip()
                if self._peek() == "}":
                    return self._invalid(comma_line, comma_col, location, ",")
                continue
            if self._peek() == "}":
                self._bump()
                return _ObjectNode(pairs, line, column)
            return self._invalid(self.line, self.col, location, self._peek())

    def _array(self, depth, location):
        line, column = self.line, self.col
        self._bump()
        self._skip()
        items = []
        if self._peek() == "]":
            self._bump()
            return _ListNode(items, line, column)
        while True:
            child_path = location + "/" + str(len(items))
            child = self.parse_value(depth + 1, child_path)
            if type(child) is Fault:
                return child
            items.append(child)
            self._skip()
            if self._peek() == ",":
                comma_line, comma_col = self.line, self.col
                self._bump()
                self._skip()
                if self._peek() == "]":
                    return self._invalid(comma_line, comma_col, location, ",")
                continue
            if self._peek() == "]":
                self._bump()
                return _ListNode(items, line, column)
            return self._invalid(self.line, self.col, location, self._peek())


def _admit(text):
    """F1. A non-object root is invalid-json and does not continue."""

    if text.startswith("\ufeff"):
        return _new_fault(
            "invalid-json", "", None, "document", 1, 1, "\ufeff",
        )
    parser = _Parser(text)
    value = parser.parse_value(1, "")
    if type(value) is Fault:
        return value
    parser._skip()
    if parser.i < parser.n:
        return parser._invalid(parser.line, parser.col, "", parser._peek())
    if type(value) is not _ObjectNode:
        return _new_fault(
            "invalid-json", "", None, "document",
            value.line, value.column, _node_lexeme(value),
        )
    return value


# --- schema check -----------------------------------------------------------

def _at(class_name, location, node, role=None, message=None):
    line = node.line if node is not None else None
    column = node.column if node is not None else None
    text = _node_lexeme(node) if node is not None else ""
    return _new_fault(class_name, location, message, role, line, column, text)


def _missing(location, parent):
    line = parent.line if parent is not None else None
    column = parent.column if parent is not None else None
    return _new_fault(
        "missing-field", location, None, "missing", line, column, "",
    )


def _check_bounds(name, ratio):
    numerator = ratio.numerator
    denominator = ratio.denominator
    if name == "WIDTH":
        return numerator > 0
    if name == "HEIGHT":
        return numerator >= 0 and numerator <= denominator
    if name == "OFFSET":
        return numerator >= 0
    return True


def _check_rational_value(ratio, location, line, column):
    """Typed rational. Digit bound first, then zero, then spelling."""

    numerator = ratio.numerator
    denominator = ratio.denominator
    if type(numerator) is not int or type(denominator) is not int:
        return _new_fault(
            "wrong-type", location, None, "value", line, column, "",
        ), None
    if _too_many_digits(numerator) or _too_many_digits(denominator):
        return _new_fault(
            "resource-limit", location, MSG_DIGITS, "value",
            line, column, "",
        ), None
    if denominator == 0:
        return _new_fault(
            "zero-denominator", location, None, "value", line, column, "",
        ), None
    divisor = gcd(abs(numerator), abs(denominator))
    reduced_n = numerator // divisor
    reduced_d = denominator // divisor
    if reduced_d < 0:
        reduced_n = -reduced_n
        reduced_d = -reduced_d
    if _stored_spell(numerator, denominator) != _spell_fraction(reduced_n, reduced_d):
        return _new_fault(
            "noncanonical-fraction", location, None, "value",
            line, column, _stored_spell(numerator, denominator),
        ), None
    return None, _install_rational(reduced_n, reduced_d)


def _check_type(node, desc, location, entry, faults):
    """Flowchart F3. A Boolean is tested before an integer. A wrong kind does not descend."""

    if type(desc) is Scalar and desc.name in _INTEGER_SCALARS:
        if type(node) is _ScalarNode and node.kind == "bool":
            faults.append(_at("bool-for-integer", location, node))
            return
        if type(node) is not _ScalarNode or node.kind != "int":
            faults.append(_at("wrong-type", location, node))
            return
        if desc.name == "NAT" and node.value < 0:
            faults.append(_at("type-constraint", location, node))
        elif desc.name == "POS" and node.value < 1:
            faults.append(_at("type-constraint", location, node))
        return
    if type(desc) is Scalar and desc.name in _RATIONAL_SCALARS:
        if (
            type(node) is _ScalarNode
            and node.kind == "str"
            and node.source == "wire"
        ):
            status, ratio = _parse_fraction(node.value)
            if status == "resource-limit":
                faults.append(_new_fault(
                    "resource-limit", location, MSG_DIGITS, "value",
                    node.line, node.column, node.lexeme,
                ))
                return
            if status != "ok":
                faults.append(_at(status, location, node))
                return
            if not _check_bounds(desc.name, ratio):
                faults.append(_at("type-constraint", location, node))
            return
        if type(node) is _ScalarNode and node.kind == "rat":
            fault, ratio = _check_rational_value(
                node.value, location, node.line, node.column,
            )
            if fault is not None:
                faults.append(fault)
                return
            if not _check_bounds(desc.name, ratio):
                faults.append(_at("type-constraint", location, node))
            return
        faults.append(_at("wrong-type", location, node))
        return
    if type(desc) is Scalar and desc.name == "BOOL":
        if type(node) is not _ScalarNode or node.kind != "bool":
            faults.append(_at("wrong-type", location, node))
        return
    if type(desc) is Scalar and desc.name == "TEXT":
        if type(node) is not _ScalarNode or node.kind != "str":
            faults.append(_at("wrong-type", location, node))
        return
    if type(desc) is Scalar and desc.name in _PATTERN_SCALARS:
        if type(node) is not _ScalarNode or node.kind != "str":
            faults.append(_at("wrong-type", location, node))
            return
        if _PATTERN_SCALARS[desc.name].fullmatch(node.value) is None:
            faults.append(_at("type-constraint", location, node))
        return
    if type(desc) is EnumType:
        if type(node) is not _ScalarNode or node.kind != "str":
            faults.append(_at("wrong-type", location, node))
            return
        if node.value not in desc.values:
            faults.append(_at("type-constraint", location, node))
        return
    if type(desc) is ListType:
        if type(node) is not _ListNode:
            faults.append(_at("wrong-type", location, node))
            return
        for index, item in enumerate(node.items):
            _check_type(
                item, desc.item, location + "/" + str(index), entry, faults,
            )
        return
    if type(desc) is ObjectRef:
        _check_object(node, desc.name, location, entry, faults)
        return
    faults.append(_at("wrong-type", location, node))


def _reject_key(key, location, key_line, key_col, faults):
    """A key that is not one Unicode scalar. Do not put it in a path."""

    if type(key) is str:
        escape = _surrogate_escape(key)
        if escape is None:
            return False
        faults.append(_new_fault(
            "unpaired-surrogate", location, None, "key",
            key_line, key_col, escape,
        ))
        return True
    faults.append(_new_fault(
        "wrong-type", location, None, "key", key_line, key_col, "",
    ))
    return True


def _check_object(node, type_name, location, entry, faults):
    if type(node) is not _ObjectNode:
        faults.append(_at("wrong-type", location, node))
        return
    by_name = _read(entry, "_by_name")
    found = by_name.get(type_name) if type(by_name) is dict else None
    if type(found) is not tuple or len(found) != 2:
        faults.append(_at("wrong-type", location, node))
        return
    obj, field_map = found
    if type(obj) is not ObjectType or type(field_map) is not dict:
        faults.append(_at("wrong-type", location, node))
        return
    seen = set()
    for key, child, key_line, key_col in node.pairs:
        if _reject_key(key, location, key_line, key_col, faults):
            continue
        child_path = _join(location, key)
        key_node = _ScalarNode("str", key, key_line, key_col, key)
        if key in seen:
            faults.append(_at("duplicate-key", child_path, key_node, "key"))
            continue
        seen.add(key)
        if key == "type":
            if (
                type(child) is not _ScalarNode
                or child.kind != "str"
                or child.value != type_name
            ):
                faults.append(_at("wrong-type", child_path, child))
        elif key not in field_map:
            faults.append(_at("unknown-field", child_path, key_node, "key"))
        else:
            desc = field_map[key]
            desc_type = _read(desc, "type") if type(desc) is Field else _ABSENT
            if desc_type is _ABSENT:
                faults.append(_at("wrong-type", child_path, child))
            else:
                _check_type(child, desc_type, child_path, entry, faults)
    if "type" not in seen:
        faults.append(_missing(location + "/type", node))
    fields = _read(obj, "fields")
    if type(fields) is not tuple:
        faults.append(_at("wrong-type", location, node))
        return
    for item in fields:
        presence = _read(item, "presence")
        field_name = _read(item, "name")
        if presence == "required" and type(field_name) is str and field_name not in seen:
            faults.append(_missing(_join(location, field_name), node))


def _check_pattern_string(node, location, pattern, faults):
    if type(node) is not _ScalarNode or node.kind != "str":
        faults.append(_at("wrong-type", location, node))
        return False
    if pattern.fullmatch(node.value) is None:
        faults.append(_at("type-constraint", location, node))
        return False
    return True


def _check_closed_object(node, location, fields, patterns, faults):
    """Object with no ``type`` tag. Unknown keys, then missing names in order."""

    if type(node) is not _ObjectNode:
        faults.append(_at("wrong-type", location, node))
        return
    seen = set()
    allowed = set(fields)
    for key, child, key_line, key_col in node.pairs:
        if _reject_key(key, location, key_line, key_col, faults):
            continue
        child_path = _join(location, key)
        if key in seen:
            key_node = _ScalarNode("str", key, key_line, key_col, key)
            faults.append(_at("duplicate-key", child_path, key_node, "key"))
            continue
        seen.add(key)
        if key not in allowed:
            key_node = _ScalarNode("str", key, key_line, key_col, key)
            faults.append(_at("unknown-field", child_path, key_node, "key"))
            continue
        seen.add(key)
        kind = patterns[key]
        if kind == "TEXT":
            if type(child) is not _ScalarNode or child.kind != "str":
                faults.append(_at("wrong-type", child_path, child))
        elif kind == "ID":
            _check_pattern_string(child, child_path, _ID, faults)
        elif kind == "VER":
            _check_pattern_string(child, child_path, _VER, faults)
        elif kind == "SHA":
            _check_pattern_string(child, child_path, _SHA, faults)
        elif kind == "object":
            _check_closed_object(
                child, child_path, _PRODUCER_FIELDS,
                {
                    "component": "ID",
                    "interface_version": "VER",
                    "artifact_version": "VER",
                },
                faults,
            )
        elif kind == "inputs":
            _check_inputs(child, child_path, faults)
    for name in fields:
        if name not in seen:
            faults.append(_missing(_join(location, name), node))


def _check_inputs(node, location, faults):
    if type(node) is not _ListNode:
        faults.append(_at("wrong-type", location, node))
        return
    for index, item in enumerate(node.items):
        _check_closed_object(
            item, location + "/" + str(index), _INPUT_FIELDS,
            {"name": "TEXT", "sha256": "SHA"}, faults,
        )


def _check_provenance(node, faults):
    _check_closed_object(
        node, "/provenance", _PROVENANCE_REQUIRED,
        {"producer": "object", "inputs": "inputs"}, faults,
    )


def _check_envelope(pairs_node, snapshot):
    """Flowchart F2. Collect schema faults. Do not return a partial document."""

    faults = []
    present = {}
    for key, child, key_line, key_col in pairs_node.pairs:
        path = _join("", key)
        key_node = _ScalarNode("str", key, key_line, key_col, key)
        if key not in _ENVELOPE:
            faults.append(_at("unknown-field", path, key_node, "key"))
            continue
        present[key] = child
        if key == "format" or key == "format_version":
            expected = FORMAT_NAME if key == "format" else FORMAT_VERSION
            if type(child) is not _ScalarNode or child.kind != "str":
                faults.append(_at("wrong-type", path, child))
            elif child.value != expected:
                faults.append(_at("format-mismatch", path, child, "document"))
        elif key == "schema":
            _check_pattern_string(child, path, _ID, faults)
        elif key == "schema_version":
            _check_pattern_string(child, path, _VER, faults)
    for name in _ENVELOPE_REQUIRED:
        if name not in present:
            faults.append(_missing(_join("", name), pairs_node))
    selected = None
    schema_node = present.get("schema")
    version_node = present.get("schema_version")
    schema_ok = (
        schema_node is not None
        and type(schema_node) is _ScalarNode
        and schema_node.kind == "str"
        and _ID.fullmatch(schema_node.value) is not None
    )
    version_ok = (
        version_node is not None
        and type(version_node) is _ScalarNode
        and version_node.kind == "str"
        and _VER.fullmatch(version_node.value) is not None
    )
    if schema_ok and version_ok:
        selected = _lookup(snapshot, schema_node.value, version_node.value)
        if selected is None:
            faults.append(_at(
                "unknown-schema", "/schema", schema_node, "document",
            ))
    if selected is not None and "payload" in present:
        payload = present["payload"]
        if type(payload) is not _ObjectNode:
            faults.append(_at("wrong-type", "/payload", payload))
        else:
            _check_object(payload, selected.root, "/payload", selected, faults)
    if "provenance" in present:
        _check_provenance(present["provenance"], faults)
    return faults, selected


def _extract(node, desc, entry):
    if type(desc) is Scalar and desc.name in _INTEGER_SCALARS:
        return node.value
    if type(desc) is Scalar and desc.name == "BOOL":
        return node.value
    if type(desc) is Scalar and (
        desc.name == "TEXT" or desc.name in _PATTERN_SCALARS
    ):
        return node.value
    if type(desc) is EnumType:
        return node.value
    if type(desc) is Scalar and desc.name in _RATIONAL_SCALARS:
        if node.kind == "rat":
            found, ratio = _check_rational_value(
                node.value, "", node.line, node.column,
            )
            if found is not None or ratio is None:
                raise TypeError("a checked rational failed to extract")
            return ratio
        status, ratio = _parse_fraction(node.value)
        if status != "ok":
            raise TypeError("a checked fraction failed to extract")
        return ratio
    if type(desc) is ListType:
        return tuple(
            _extract(item, desc.item, entry) for item in node.items
        )
    if type(desc) is ObjectRef:
        return _extract_object(node, desc.name, entry)
    raise TypeError("a checked value failed to extract")


def _extract_object(node, type_name, entry):
    obj, field_map = entry._by_name[type_name]
    fields = []
    for key, child, _key_line, _key_col in node.pairs:
        if key == "type":
            continue
        fields.append((key, _extract(child, field_map[key].type, entry)))
    fields.sort(key=lambda item: item[0])
    return _install_tagged(type_name, tuple(fields))


def _extract_provenance(node):
    producer = None
    inputs = None
    for key, child, _line, _col in node.pairs:
        if key == "producer":
            producer = child
        elif key == "inputs":
            inputs = child
    component = interface_version = artifact_version = None
    for key, child, _line, _col in producer.pairs:
        if key == "component":
            component = child.value
        elif key == "interface_version":
            interface_version = child.value
        elif key == "artifact_version":
            artifact_version = child.value
    copied = []
    for item in inputs.items:
        name = sha = None
        for key, child, _line, _col in item.pairs:
            if key == "name":
                name = child.value
            elif key == "sha256":
                sha = child.value
        copied.append(input_item(name, sha))
    return provenance(
        component, interface_version, artifact_version, tuple(copied),
    )


def _freeze_tagged_from_node(node, entry):
    return _extract_object(node, entry.root, entry)


# --- typed projection -------------------------------------------------------

def _typed_node(value):
    if type(value) is bool:
        text = "true" if value else "false"
        return _ScalarNode("bool", value, None, None, text)
    if type(value) is int:
        return _ScalarNode("int", value, None, None, "")
    if type(value) is str:
        return _ScalarNode("str", value, None, None, value, "typed")
    if type(value) is Rational:
        return _ScalarNode("rat", value, None, None, "")
    if type(value) is tuple or type(value) is list:
        return _ListNode(
            [_typed_node(item) for item in value], None, None,
        )
    if type(value) is Tagged:
        type_name = _read(value, "type_name")
        fields = _read(value, "fields")
        if type(type_name) is not str or type(fields) not in (tuple, list):
            return _ScalarNode("bad", value, None, None, "")
        pairs = [("type", _ScalarNode(
            "str", type_name, None, None, type_name,
        ))]
        for pair in fields:
            if type(pair) is not tuple or len(pair) != 2 or type(pair[0]) is not str:
                return _ScalarNode("bad", value, None, None, "")
            name, item = pair
            pairs.append((name, _typed_node(item)))
        pairs.sort(key=lambda item: item[0])
        stored = [
            (key, child, None, None) for key, child in pairs
        ]
        return _ObjectNode(stored, None, None)
    if type(value) is Provenance:
        return _typed_provenance(value)
    return _ScalarNode("bad", value, None, None, "")


def _typed_provenance(value):
    producer_pairs = []
    for name in ("artifact_version", "component", "interface_version"):
        text = _read(value, name)
        if type(text) is not str:
            return _ScalarNode("bad", value, None, None, "")
        producer_pairs.append((
            name, _ScalarNode("str", text, None, None, text), None, None,
        ))
    producer = _ObjectNode(producer_pairs, None, None)
    inputs = _read(value, "inputs")
    if type(inputs) not in (tuple, list):
        return _ScalarNode("bad", value, None, None, "")
    items = []
    for item in inputs:
        if type(item) is not InputItem:
            items.append(_ScalarNode("bad", item, None, None, ""))
            continue
        item_name = _read(item, "name")
        digest = _read(item, "sha256")
        if type(item_name) is not str or type(digest) is not str:
            items.append(_ScalarNode("bad", item, None, None, ""))
            continue
        items.append(_ObjectNode([
            ("name", _ScalarNode("str", item_name, None, None, item_name), None, None),
            ("sha256", _ScalarNode(
                "str", digest, None, None, digest,
            ), None, None),
        ], None, None))
    inputs = _ListNode(items, None, None)
    return _ObjectNode([
        ("inputs", inputs, None, None),
        ("producer", producer, None, None),
    ], None, None)


def _literal_node(value):
    """One envelope literal. A non-string stays a bad node and is not rewritten."""

    if type(value) is str:
        return _ScalarNode("str", value, None, None, value, "typed")
    return _ScalarNode("bad", value, None, None, "")


def _typed_envelope(value, format_name=FORMAT_NAME, format_version=FORMAT_VERSION):
    pairs = [
        ("format", _literal_node(format_name)),
        ("format_version", _literal_node(format_version)),
        ("schema", _literal_node(value.schema_id)),
        ("schema_version", _literal_node(value.schema_version)),
        ("payload", _typed_node(value.payload)),
    ]
    if value.provenance is not None:
        pairs.append((
            "provenance", _typed_node(value.provenance), None, None,
        ))
    else:
        # format rows above are 2-tuples. Normalize below.
        pass
    normalized = []
    for item in pairs:
        if len(item) == 2:
            normalized.append((item[0], item[1], None, None))
        else:
            normalized.append(item)
    normalized.sort(key=lambda item: item[0])
    return _ObjectNode(normalized, None, None)


def _structural_fault(location, role="value"):
    return _new_fault("wrong-type", location, None, role, None, None, "")


def _resource_walk(value, depth, location):
    """Typed depth, digit, and Unicode-scalar bounds. The first fault stops.

    F1 and F4, 07B. A string that contains a surrogate is not a scalar.
    Field names are checked before they are placed in a path.
    """

    if depth > MAX_DEPTH:
        return _new_fault(
            "resource-limit", location, MSG_DEPTH, "value", None, None, "",
        )
    if type(value) is bool:
        return None
    if type(value) is int:
        if _too_many_digits(value):
            return _new_fault(
                "resource-limit", location, MSG_DIGITS, "value",
                None, None, "",
            )
        return None
    if type(value) is Rational:
        numerator = _read(value, "numerator")
        denominator = _read(value, "denominator")
        if type(numerator) is not int or type(denominator) is not int:
            return _structural_fault(location)
        if _too_many_digits(numerator) or _too_many_digits(denominator):
            return _new_fault(
                "resource-limit", location, MSG_DIGITS, "value",
                None, None, "",
            )
        return None
    if type(value) is str:
        return _surrogate_fault(value, location, "value")
    if type(value) is tuple or type(value) is list:
        for index, item in enumerate(value):
            found = _resource_walk(
                item, depth + 1, location + "/" + str(index),
            )
            if found is not None:
                return found
        return None
    if type(value) is Tagged:
        type_name = _read(value, "type_name")
        fields = _read(value, "fields")
        if type(type_name) is not str or (
            type(fields) is not tuple and type(fields) is not list
        ):
            return _structural_fault(location)
        found = _surrogate_fault(type_name, _join(location, "type"), "value")
        if found is not None:
            return found
        children = [("type", type_name)]
        for pair in fields:
            if type(pair) is not tuple or len(pair) != 2:
                return _structural_fault(location)
            name, item = pair
            if type(name) is not str:
                return _structural_fault(location, "key")
            found = _surrogate_fault(name, location, "key")
            if found is not None:
                return found
            children.append((name, item))
        children.sort(key=lambda item: item[0])
        for name, item in children:
            found = _resource_walk(item, depth + 1, _join(location, name))
            if found is not None:
                return found
        return None
    if type(value) is Provenance:
        # Code-point order: inputs, then producer.
        inputs = _read(value, "inputs")
        if type(inputs) is not tuple and type(inputs) is not list:
            return _structural_fault(location + "/inputs")
        found = _resource_walk(inputs, depth + 1, location + "/inputs")
        if found is not None:
            return found
        for name in ("artifact_version", "component", "interface_version"):
            item = _read(value, name)
            child = _join(location + "/producer", name)
            if type(item) is not str:
                return _structural_fault(child)
            found = _resource_walk(item, depth + 2, child)
            if found is not None:
                return found
        return None
    if type(value) is InputItem:
        name = _read(value, "name")
        digest = _read(value, "sha256")
        if type(name) is not str:
            return _structural_fault(location + "/name")
        found = _resource_walk(name, depth + 1, location + "/name")
        if found is not None:
            return found
        if type(digest) is not str:
            return _structural_fault(location + "/sha256")
        return _resource_walk(digest, depth + 1, location + "/sha256")
    return None


def _resource_incoming(value, format_name=FORMAT_NAME, format_version=FORMAT_VERSION):
    """Walk the stored literals. Encode does not substitute the constants."""

    children = [
        ("format", format_name),
        ("format_version", format_version),
        ("payload", value.payload),
        ("schema", value.schema_id),
        ("schema_version", value.schema_version),
    ]
    if value.provenance is not None:
        children.append(("provenance", value.provenance))
    children.sort(key=lambda item: item[0])
    for name, item in children:
        found = _resource_walk(item, 2, _join("", name))
        if found is not None:
            return found
    return None


_DOCUMENT_SLOTS = (
    "format", "format_version", "schema", "schema_version",
    "payload", "provenance", "canonical", "_schema", "_token",
)


def _stored_tuples(value, seen=None):
    """Stored lists and field tables are tuples. A caller list is copied first."""

    if seen is None:
        seen = set()
    if type(value) is list:
        return False
    if id(value) in seen:
        return True
    if type(value) is not tuple and type(value) is not Tagged and type(value) is not Provenance:
        return True
    seen.add(id(value))
    try:
        if type(value) is tuple:
            for item in value:
                if not _stored_tuples(item, seen):
                    return False
            return True
        if type(value) is Tagged:
            fields = _read(value, "fields")
            if type(fields) is list:
                return False
            if type(fields) is tuple:
                return _stored_tuples(fields, seen)
            return True
        inputs = _read(value, "inputs")
        if type(inputs) is list:
            return False
        if type(inputs) is tuple:
            return _stored_tuples(inputs, seen)
        return True
    finally:
        seen.discard(id(value))


def _document_view(document):
    """Every slot of a document record. A missing slot is refusal."""

    if type(document) is not Document:
        raise TypeError("invalid document")
    slots = {}
    for name in _DOCUMENT_SLOTS:
        slots[name] = _read(document, name)
        if slots[name] is _ABSENT:
            raise TypeError("invalid document")
    if slots["_token"] is not _OK:
        raise TypeError("invalid document")
    if type(slots["schema"]) is not str or type(slots["schema_version"]) is not str:
        raise TypeError("invalid document")
    if type(slots["payload"]) is not Tagged:
        raise TypeError("invalid document")
    if slots["provenance"] is not None and type(slots["provenance"]) is not Provenance:
        raise TypeError("invalid document")
    if type(slots["canonical"]) is not bytes:
        raise TypeError("invalid document")
    if not _stored_tuples(slots["payload"]):
        raise TypeError("invalid document")
    if slots["provenance"] is not None and not _stored_tuples(slots["provenance"]):
        raise TypeError("invalid document")
    return slots


def _complete_descriptor(desc, seen):
    """One type descriptor. A cycle or a missing slot is not a snapshot."""

    if desc is _ABSENT or id(desc) in seen:
        return False
    if type(desc) is Scalar:
        name = _read(desc, "name")
        return type(name) is str and name in _SCALARS and _surrogate_escape(name) is None
    if type(desc) is EnumType:
        values = _read(desc, "values")
        if type(values) is not tuple or len(values) == 0:
            return False
        found = set()
        for item in values:
            if type(item) is not str or _surrogate_escape(item) is not None or item in found:
                return False
            found.add(item)
        return True
    if type(desc) is ListType:
        seen.add(id(desc))
        item = _complete_descriptor(_read(desc, "item"), seen)
        seen.discard(id(desc))
        return item
    if type(desc) is ObjectRef:
        name = _read(desc, "name")
        return type(name) is str and _surrogate_escape(name) is None
    return False


def _descriptor_names(desc, names, seen):
    """Object references name a type in this schema. A list cycle does not."""

    if desc is _ABSENT or id(desc) in seen:
        return False
    if type(desc) is ObjectRef:
        return _read(desc, "name") in names
    if type(desc) is ListType:
        seen.add(id(desc))
        item = _descriptor_names(_read(desc, "item"), names, seen)
        seen.discard(id(desc))
        return item
    return True


def _schema_complete(entry, schema_id, schema_version):
    """The stored schema is a complete indexed snapshot for this identity.

    A missing slot, a cyclic list, or an index that does not point at
    these objects is refused before a field is read for spelling.
    """

    if type(entry) is not Schema:
        return False
    if type(schema_id) is not str or type(schema_version) is not str:
        return False
    if _read(entry, "schema_id") != schema_id or _read(entry, "version") != schema_version:
        return False
    root = _read(entry, "root")
    types = _read(entry, "types")
    by_name = _read(entry, "_by_name")
    if (
        type(root) is not str
        or type(types) is not tuple
        or type(by_name) is not dict
        or _surrogate_escape(root) is not None
        or _surrogate_escape(schema_id) is not None
        or _surrogate_escape(schema_version) is not None
        or _ID.fullmatch(schema_id) is None
        or _VER.fullmatch(schema_version) is None
    ):
        return False
    names = []
    copied = []
    for obj in types:
        if type(obj) is not ObjectType:
            return False
        name = _read(obj, "name")
        fields = _read(obj, "fields")
        if type(name) is not str or type(fields) is not tuple:
            return False
        if _surrogate_escape(name) is not None or name in names:
            return False
        seen = set()
        checked = []
        for item in fields:
            if type(item) is not Field:
                return False
            field_name = _read(item, "name")
            presence = _read(item, "presence")
            desc = _read(item, "type")
            if type(field_name) is not str or type(presence) is not str:
                return False
            if (
                _surrogate_escape(field_name) is not None
                or field_name == "type"
                or field_name in seen
                or (presence != "required" and presence != "optional")
                or not _complete_descriptor(desc, set())
            ):
                return False
            seen.add(field_name)
            checked.append((field_name, item))
        names.append(name)
        copied.append((obj, name, checked))
    if root not in names:
        return False
    name_set = set(names)
    if set(by_name) != name_set:
        return False
    for obj, name, checked in copied:
        found = by_name.get(name)
        if type(found) is not tuple or len(found) != 2:
            return False
        mapped, field_map = found
        if mapped is not obj or type(field_map) is not dict:
            return False
        if set(field_map) != {field_name for field_name, _item in checked}:
            return False
        for field_name, item in checked:
            if field_map.get(field_name) is not item:
                return False
            desc = _read(item, "type")
            if not _descriptor_names(desc, name_set, set()):
                return False
    return True


def _require_incoming(value):
    """A missing incoming slot is refusal, not an attribute error."""

    if _read(value, "_token") is not _OK:
        raise TypeError("invalid incoming record")
    schema_id = _read(value, "schema_id")
    schema_version = _read(value, "schema_version")
    payload = _read(value, "payload")
    provenance_value = _read(value, "provenance")
    if (
        schema_id is _ABSENT
        or schema_version is _ABSENT
        or payload is _ABSENT
        or provenance_value is _ABSENT
        or type(schema_id) is not str
        or type(schema_version) is not str
    ):
        raise TypeError("invalid incoming record")
    if provenance_value is not None and type(provenance_value) is not Provenance:
        raise TypeError("invalid incoming record")
    if type(payload) is not Tagged:
        raise TypeError("invalid incoming record")
    if not _stored_tuples(payload):
        raise TypeError("invalid incoming record")
    if provenance_value is not None and not _stored_tuples(provenance_value):
        raise TypeError("invalid incoming record")


def _document_to_incoming(document):
    slots = _document_view(document)
    return incoming(
        slots["schema"], slots["schema_version"],
        slots["payload"], slots["provenance"],
    )


# --- public operations ------------------------------------------------------

def fingerprint_of_bytes(data):
    """SHA-256 of the exact bytes. This does not accept a document. E-D.5."""

    if type(data) is not bytes:
        raise TypeError("raw bytes must be bytes")
    return hashlib.sha256(data).hexdigest()


def canonical_bytes(document):
    """UTF-8 canonical spelling of an accepted document. F4.

    The stored spelling is not trusted. Digit, depth, Unicode-scalar,
    schema, and canonical-length checks run again. Any failure refuses
    the document, and fingerprint refuses it by calling this function.
    """

    slots = _document_view(document)
    if not _schema_complete(slots["_schema"], slots["schema"], slots["schema_version"]):
        raise TypeError("invalid document")
    value = incoming(
        slots["schema"], slots["schema_version"],
        slots["payload"], slots["provenance"],
    )
    if _resource_incoming(value, slots["format"], slots["format_version"]) is not None:
        raise TypeError("invalid document")
    faults, _selected = _check_envelope(
        _typed_envelope(value, slots["format"], slots["format_version"]),
        (slots["_schema"],),
    )
    if faults:
        raise TypeError("invalid document")
    try:
        spelled = _document_spelling(
            value.schema_id, value.schema_version, value.payload, value.provenance,
            slots["format"], slots["format_version"],
        )
    except UnicodeEncodeError:
        raise TypeError("invalid document") from None
    stored = _read(document, "canonical")
    if type(stored) is not bytes or spelled != stored or len(spelled) > BYTE_LIMIT:
        raise TypeError("invalid document")
    return spelled


def fingerprint(document):
    """Lowercase SHA-256 of the canonical bytes. E-D.6."""

    return hashlib.sha256(canonical_bytes(document)).hexdigest()


def decode_document(data, registry):
    """Decode one document. Pseudocode §5. F1 then F2.

    An ill-formed registry is returned without reading ``data``.
    A rejection carries no successful document bytes.
    """

    snapshot = take_registry(registry)
    if type(snapshot) is RegistryFault:
        return snapshot
    if type(data) is not bytes:
        raise TypeError("document bytes must be bytes")
    if len(data) > BYTE_LIMIT:
        return rejection_package((
            _new_fault(
                "resource-limit", "", MSG_BYTE, "document", None, None, "",
            ),
        ))
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return rejection_package((
            _new_fault(
                "invalid-utf8", "", None, "document", None, None, "",
            ),
        ))
    admitted = _admit(text)
    if type(admitted) is Fault:
        return rejection_package((admitted,))
    faults, selected = _check_envelope(admitted, snapshot)
    if faults or selected is None:
        if not faults:
            faults = [_new_fault(
                "unknown-schema", "/schema", None, "document", None, None, "",
            )]
        return rejection_package(tuple(faults))
    schema_node = None
    version_node = None
    payload_node = None
    provenance_node = None
    for key, child, _line, _col in admitted.pairs:
        if key == "schema":
            schema_node = child
        elif key == "schema_version":
            version_node = child
        elif key == "payload":
            payload_node = child
        elif key == "provenance":
            provenance_node = child
    payload = _extract_object(payload_node, selected.root, selected)
    provenance_value = None
    if provenance_node is not None:
        provenance_value = _extract_provenance(provenance_node)
    spelled = _document_spelling(
        schema_node.value, version_node.value, payload, provenance_value,
    )
    if len(spelled) > BYTE_LIMIT:
        return rejection_package((
            _new_fault(
                "resource-limit", "", MSG_CANON, "document", None, None, "",
            ),
        ))
    return _install_document(
        schema_node.value, version_node.value, payload, provenance_value,
        spelled, selected,
    )


def encode_document(value, registry):
    """Encode a typed record or re-encode a document. Pseudocode §7. F4.

    Any fault writes no successful document bytes. A Boolean is not an
    integer. Rational digit bounds are applied before reduction.
    """

    snapshot = take_registry(registry)
    if type(snapshot) is RegistryFault:
        return snapshot
    format_name = FORMAT_NAME
    format_version = FORMAT_VERSION
    if type(value) is Document:
        slots = _document_view(value)
        if not _schema_complete(slots["_schema"], slots["schema"], slots["schema_version"]):
            raise TypeError("invalid document")
        format_name = slots["format"]
        format_version = slots["format_version"]
        value = incoming(
            slots["schema"], slots["schema_version"],
            slots["payload"], slots["provenance"],
        )
    elif type(value) is not Incoming:
        raise TypeError("expected an incoming record or a document")
    else:
        _require_incoming(value)
    found = _resource_incoming(value, format_name, format_version)
    if found is not None:
        return rejection_package((found,))
    faults, selected = _check_envelope(
        _typed_envelope(value, format_name, format_version), snapshot,
    )
    if faults or selected is None:
        if not faults:
            faults = [_new_fault(
                "unknown-schema", "/schema", None, "document", None, None, "",
            )]
        return rejection_package(tuple(faults))
    spelled = _document_spelling(
        value.schema_id, value.schema_version, value.payload, value.provenance,
        format_name, format_version,
    )
    if len(spelled) > BYTE_LIMIT:
        return rejection_package((
            _new_fault(
                "resource-limit", "", MSG_CANON, "document", None, None, "",
            ),
        ))
    return spelled

