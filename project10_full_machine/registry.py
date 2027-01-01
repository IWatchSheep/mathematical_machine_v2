"""The trusted identities: rule documents, edge rules, and programs.

``rules/programs.txt`` pins every component. The documents themselves are read
from the component folders and refused unless their digests are the pinned
ones. No component code is imported, so the coordinator holds no mathematics.
"""

import hashlib
from dataclasses import dataclass
from pathlib import Path

from machine_sorter.container import open_container
from machine_sorter.support import Container

from project10_full_machine import pins
from project10_full_machine.edges import EdgeFault, Shape, check, parse

ROOT = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent / "rules"
COUNTABLE = (1, 4, 6, 12)
PROGRAM_COLUMNS = (
    "component", "folder", "stem", "rules_sha256", "architecture_sha256", "schema", "schema_version",
    "interface_version", "artifact_version", "program", "manifest_sha256",
)


class ConfigurationFault(ValueError):
    """The trusted configuration is broken. The machine ends with exit 1."""


@dataclass(frozen=True)
class Program:
    """One accepted or candidate program, by identity. It is never searched for."""

    component: str
    folder: str
    stem: str
    rules_sha256: str
    architecture_sha256: str
    schema: str
    schema_version: str
    interface_version: str
    artifact_version: str
    program: str
    manifest_sha256: str

    def documents(self):
        folder = ROOT / self.folder
        try:
            return tuple((folder / ("%s.%s.json" % (self.stem, kind))).read_bytes() for kind in ("rules", "architecture"))
        except OSError as fault:
            raise ConfigurationFault("the rule documents of %s cannot be read" % self.stem) from fault

    def container(self):
        found = open_container(*self.documents(), self.rules_sha256, self.architecture_sha256)
        if type(found) is not Container:
            raise ConfigurationFault("the rule documents of %s are not the pinned ones" % self.stem)
        return found


def _programs(text):
    found = {}
    for line in text.splitlines():
        cells = line.split("#", 1)[0].split()
        if cells:
            if len(cells) != len(PROGRAM_COLUMNS):
                raise ConfigurationFault("a program line has %d cells" % len(cells))
            row = Program(*cells)
            found[row.stem] = row
    return found


def _pinned(name, digest):
    try:
        data = (HERE / name).read_bytes()
    except OSError as fault:
        raise ConfigurationFault("the rule text %s cannot be read" % name) from fault
    if hashlib.sha256(data).hexdigest() != digest:
        raise ConfigurationFault("the rule text %s is not the pinned one" % name)
    return data


class Registry:
    """Everything the machine trusts, opened and checked once."""

    def __init__(self, programs=None, edges=None):
        self.edge_bytes = _pinned("edges.txt", pins.EDGES_SHA256) if edges is None else edges
        self.edges_sha256 = hashlib.sha256(self.edge_bytes).hexdigest()
        text = _pinned("programs.txt", pins.PROGRAMS_SHA256).decode("utf-8") if programs is None else programs
        self._programs = _programs(text)
        self._containers, self._shapes = {}, {}
        try:
            self.edges, self.lineages = parse(self.edge_bytes.decode("utf-8"))
        except (EdgeFault, UnicodeDecodeError) as fault:
            raise ConfigurationFault(str(fault)) from fault
        problems = check(self.edges, self.lineages, lambda name: self.shape(name, 6))
        if problems:
            raise ConfigurationFault("edge rules: " + "; ".join(problems))

    def open_all(self):
        """Every pinned rule document, also those that this run does not need. Before any write."""

        for row in self._programs.values():
            n = int(row.stem[5:]) if row.component == "P01" else None
            index = self.container(row.component, n).index
            if (index["schema"], index["schema_version"]) != (row.schema, row.schema_version):
                raise ConfigurationFault("the rule documents of %s have another schema" % row.stem)
        return self

    def program(self, component, n=None):
        """PROJECT-01 has one rule pin for each approved n. Others have one."""

        stem = "p01.n%s" % n if component == "P01" else component.lower()
        if stem not in self._programs:
            raise ConfigurationFault("no program is pinned for " + stem)
        return self._programs[stem]

    def container(self, component, n=None):
        program = self.program(component, n)
        if program.stem not in self._containers:
            self._containers[program.stem] = program.container()
        return self._containers[program.stem]

    def shape(self, component, n=None):
        program = self.program(component, n)
        if program.stem not in self._shapes:
            self._shapes[program.stem] = Shape(self.container(component, n))
        return self._shapes[program.stem]

    def bundles(self, component, command):
        row = self.container(component, COUNTABLE[0]).index["commands"][command]
        return row["request_bundle"], row["result_bundle"]

    def command_of(self, component, bundle, side):
        for command, row in self.container(component, COUNTABLE[0]).index["commands"].items():
            if row[side + "_bundle"] == bundle:
                return command
        raise ConfigurationFault("no command of %s has %s" % (component, bundle))
