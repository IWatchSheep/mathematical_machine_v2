"""Test-only helpers for native P01.count with n = 1, 4, 6, and 12. Not production code.

The approved executable is never launched. The expected bytes are the frozen
witnesses of p01_count_extension_design. They are not computed from the binding.
"""

import contextlib
import json
import shutil
import sys
from pathlib import Path
from unittest import mock

from machine_runner import Runner

from project10_integration import real_config, real_count, real_pins as pins
from project10_integration.tests import real_helpers
from project10_integration.tests.real_helpers import (
    CONTAINER, REQUESTS, ROOT, Site, after_execute, digest, padded, store_seam,
)

EXTENSION = Path(ROOT) / "project10_integration" / "p01_count_extension_design"
NUMBERS = (1, 4, 6, 12)
NEW = (1, 4, 12)


class Doc:
    """The frozen documents and values of one case."""

    def __init__(self, n):
        self.n = n
        self.name = "n%d" % n
        self.pin = "p01.n%d" % n
        self.folder = "p01-n%d" % n
        self.request = (EXTENSION / "data" / ("count_n%d.request.json" % n)).read_bytes()
        self.result = (EXTENSION / "data" / ("count_n%d.result.json" % n)).read_bytes()
        self.rules = (CONTAINER / (self.pin + ".rules.json")).read_bytes()
        self.architecture = (CONTAINER / (self.pin + ".architecture.json")).read_bytes()
        self.rule_key = "p01_n%d_rule_bytes" % n
        self.architecture_key = "p01_n%d_architecture_bytes" % n
        self.limit = 108 if n == 12 else 109
        self.row = json.loads(self.result)["payload"]["counts"][0]

    def keys(self):
        return {self.rule_key: self.rules, self.architecture_key: self.architecture}

    def view(self):
        return real_config.count_container_view(
            pins.approved_case(self.name), self.rules, self.architecture)

    def changed(self, **values):
        """The result with other values in its one row, canonical again."""

        document = json.loads(self.result)
        document["payload"]["counts"][0].update(values)
        return canonical(document)

    def with_rows(self, count):
        document = json.loads(self.result)
        document["payload"]["counts"] = document["payload"]["counts"] * count
        return canonical(document)


def canonical(document):
    return json.dumps(document, sort_keys=True, separators=(",", ":")).encode("utf-8")


DOCS = {n: Doc(n) for n in NUMBERS}


class CaseSite(Site):
    """A disposable site in the approved folder of one case."""

    def __init__(self, n, section_length=None, **options):
        super().__init__(**options)
        self.doc = DOCS[n]
        if n == 6 and section_length is None:
            return
        tail = "/%s/section" % self.doc.folder
        if section_length is None:
            self.section = Path(self.base.as_posix() + tail)
        else:
            self.section = Path(padded(self.base.as_posix(), section_length, tail))
        self.section.mkdir(parents=True)
        self.anchor = self.section.parent / "anchor.json"

    def config(self, **changes):
        config = super().config()
        for key in DOCS[6].keys():
            del config[key]
        config.update(self.doc.keys())
        config["count_request_bytes"] = self.doc.request
        config.update(changes)
        return config

    def run(self, scope="R02", result=real_helpers.OK, output=None, raises=None, **changes):
        # b"" is an empty output. None means the correct one. False means no file.
        body = self.doc.result if output is None else output
        return super().run(scope, result, None if body is False else body, raises, **changes)

    def view(self):
        return self.doc.view()

    def files(self):
        """Section, ledger, and anchor bytes, by names that do not depend on the folder."""

        found = {}
        for path in self.section.rglob("*"):
            if path.is_file():
                found["section/" + path.relative_to(self.section).as_posix()] = path.read_bytes()
        for path in self.anchor.parent.iterdir():
            if path.is_file():
                found[path.name] = path.read_bytes()
        return found

    def entries(self):
        return sum(name.startswith("section/ledger/") for name in self.files())

    def adopt(self, other):
        """Copy another site's ledger, sections, and anchor into this one."""

        for part in ("ledger", "sections"):
            shutil.copytree(other.section / part, self.section / part)
        shutil.copyfile(other.anchor, self.anchor)


def fabricated(case):
    """Approved in every field but one."""

    return case._replace(partitions=case.partitions + 1)


# Where a case can be exchanged during a run, with what has happened before the
# next binding check: (process requests, verified ledger entries). BC-48A-1.
POINTS = {
    "before plan binding": (0, 0),
    "before routing": (0, 0),
    "before input STORE": (0, 0),
    "before prepare": (0, 1),
    "after prepare": (0, 1),
    "before execute": (0, 1),
    "after execute": (1, 1),
    "before output STORE": (1, 1),
    "after output STORE": (1, 2),
    "during the final check": (1, 2),
    "during report encoding": (1, 2),
}


@contextlib.contextmanager
def at(point, act):
    """Call ``act(opened)`` at one point of a bound run."""

    held = []
    real_open = real_count.open_real_configuration

    def opening(config):
        held.append(real_open(config))
        return held[-1]

    def then(function, only=1):
        calls = []

        def replaced(*args, **kwargs):
            value = function(*args, **kwargs)
            calls.append(1)
            if len(calls) == only:
                act(held[-1])
            return value
        return replaced

    def seam(side):
        def stored(call, _kwargs):
            value = call()
            act(held[-1])
            return value
        return store_seam(side, stored)

    names = {
        "before plan binding": "admit_real_request", "before routing": "admit_real_ledger",
        "before input STORE": "route_real_count", "before execute": "sealed_problem",
        "before output STORE": "output_problem", "during the final check": "_final_check",
        "during report encoding": "encode_report",
    }
    if point in names:
        change = mock.patch.object(real_count, names[point], then(getattr(real_count, names[point])))
    elif point == "before prepare":
        change = seam("input")
    elif point == "after output STORE":
        change = seam("output")
    elif point == "after prepare":
        change = mock.patch.object(Runner, "prepare", then(Runner.prepare))
    else:
        change = after_execute(lambda _work: act(held[-1]))
    with mock.patch.object(real_count, "open_real_configuration", opening), change:
        yield


_opened = []
_listening = []


def _hook(event, args):
    if _listening and event == "open" and type(args[0]) is str:
        _opened.append(args[0].replace("\\", "/"))


@contextlib.contextmanager
def opened_paths():
    """Every path that is opened while the block runs."""

    if not getattr(_hook, "added", False):
        sys.addaudithook(_hook)
        _hook.added = True
    _opened.clear()
    _listening.append(1)
    try:
        yield _opened
    finally:
        _listening.clear()


__all__ = (
    "DOCS", "EXTENSION", "NEW", "NUMBERS", "POINTS", "REQUESTS", "CaseSite", "at",
    "canonical", "digest", "fabricated", "opened_paths",
)
