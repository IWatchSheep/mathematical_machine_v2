"""The process contract of every component executable.

    projectNN <command> --input <dir>/input.json --output <dir>/output.json.partial

The working directory is <dir>, and its name is the 32-hex run id. Exit 0 is a
computed answer, 2 a refused input with ``output.json.partial`` holding the
error report and ``problems.csv`` beside it, 1 a handled internal failure.
README §F.2.6 E-B and E-C; the same contract as the accepted PROJECT-01
program. A call that breaks the contract itself returns 1 and writes nothing.
"""

import os
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from machine_component.adapter import LOCAL_RUN, Component, handle
from machine_exchange import BYTE_LIMIT
from machine_runner.paths import (
    DIRECTORY, ORDINARY, UNKNOWN, create_exclusive, file_identity, inspect_path,
    lexical_absolute, open_ordinary, parent_path, read_ordinary, walk_ancestors,
)

EXIT = {"success": 0, "input-refusal": 2, "internal-failure": 1}


@dataclass(frozen=True)
class Place:
    directory: str
    source: str
    partial: str
    final: str
    problems: str
    identity: object


def _place(source, partial, cwd):
    """Bind the call to one ordinary, unused run directory, or refuse it."""

    here = cwd.replace("\\", "/") if os.name == "nt" else cwd
    if any(type(path) is not str or lexical_absolute(path) is None for path in (source, partial, here)):
        return None
    run_id = here.rstrip("/").rsplit("/", 1)[-1]
    if re.fullmatch(r"[0-9a-f]{32}", run_id) is None or run_id == LOCAL_RUN:
        return None
    if not source.endswith("/input.json") or not partial.endswith("/output.json.partial"):
        return None
    folders = (here, parent_path(source), parent_path(partial))
    if any(folder is None or inspect_path(folder) != DIRECTORY for folder in folders):
        return None
    marks = [file_identity(folder) for folder in folders]
    if any(mark is None or mark is UNKNOWN or mark != marks[0] for mark in marks):
        return None
    place = Place(here, source, partial, folders[1] + "/output.json", folders[1] + "/problems.csv", marks[0])
    return place if _unused(place, place.partial, place.final, place.problems) else None


def _unused(place, *absent):
    """The same directory, reached through no link, and nothing in the way."""

    return (
        file_identity(place.directory) == place.identity
        and all(walk_ancestors(path) is None for path in (place.source, place.partial, place.final, place.problems))
        and not any(os.path.lexists(path) for path in absent)
    )


def _write(path, data):
    try:
        return create_exclusive(path, data) is None
    except OSError:
        return False


def run_command(component, argv, cwd):
    """Run one call. Returns the exit status."""

    if len(argv) != 6 or argv[2] != "--input" or argv[4] != "--output":
        return 1
    place = _place(argv[3], argv[5], cwd)
    if place is None or open_ordinary(place.source) != ORDINARY:
        return 1
    kind, data = read_ordinary(place.source, BYTE_LIMIT + 1)
    if kind != ORDINARY or type(data) is not bytes:
        return 1
    outcome = handle(component, argv[1], data, place.directory.rstrip("/").rsplit("/", 1)[-1])
    if not _unused(place, place.partial, place.final, place.problems):
        return 1
    if outcome.status == "success":
        return 0 if _write(place.partial, outcome.result) else 1
    if not _write(place.partial, outcome.error):
        return 1
    if outcome.status == "input-refusal" and not (_unused(place, place.final, place.problems) and _write(place.problems, outcome.csv)):
        return 1
    return EXIT[outcome.status]


def load(module_file, stem):
    """The two generated rule documents in the ``rules`` folder beside a module."""

    folder = Path(module_file).resolve().parent / "rules"
    return tuple((folder / (stem + "." + kind + ".json")).read_bytes() for kind in ("rules", "architecture"))


def main(component: Component, argv=None):
    raise SystemExit(run_command(component, list(sys.argv if argv is None else argv), os.getcwd()))
