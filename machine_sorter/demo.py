"""Standalone demonstration of the universal sorter.

This is not a command-line program. It has no options. It checks one
test-only count rule set, sorts one scalar request, stores that request,
loads it without an anchor, and removes the temporary directory.

The publication path that uses the process runner is an acceptance test.
This demonstration does not compile a child and does not require gcc.

Run, from the repository root:

    python -m machine_sorter.demo
"""

import hashlib
import os
import sys
import tempfile

from machine_sorter import check, load, sort, store
from machine_sorter.store import TRUNCATION
from machine_sorter.tests.builders import (
    approved,
    bundle_scalar,
    command,
    fixture_context,
    rules,
    scalar_record,
    section,
    writer,
)


def _lexical(path):
    return os.path.abspath(path).replace("\\", "/")


def main():
    print("INFRA-03 universal sorter demonstration")
    packed = approved(rules(
        "project01.io", "1.0.0", "project01.schema", "1.0.0",
        commands=(command("count", "P01", "CountRequest", "CountResult"),),
        bundles=(
            bundle_scalar("CountRequest", "n", "POS", "required"),
            bundle_scalar("CountResult", "value", "NAT", "required"),
        ),
        sections=(
            section("CountRequest", "P01", ("read",), "input", "count"),
            section("CountResult", "P01", ("read",), "output", "count"),
        ),
        writers=(
            writer("CountRequest", "in", "fixture"),
            writer("CountResult", "out", "invocation", "P01", "count"),
        ),
    ))
    report = check(packed[0], packed[1])
    if not getattr(report, "passed", False):
        print("check failed")
        return 1
    context = fixture_context(packed[2], "count", "c" * 64, "stage-a")
    from machine_sorter.container import open_container
    from machine_sorter.sort import encode_tagged
    container = open_container(*packed)
    tagged = encode_tagged(container, "CountRequest", (
        scalar_record("n", "CountRequest.n", 6),
    ))
    outcome = sort(tagged, context, *packed)
    if not outcome.accepted or outcome.payload.get("n") != 6:
        print("sort failed")
        return 1
    context.fixture_document_sha256 = hashlib.sha256(outcome.document_bytes).hexdigest()
    temp = tempfile.TemporaryDirectory()
    try:
        root = _lexical(temp.name)
        stored = store(
            "input",
            fixture_or_edge_bytes=outcome.document_bytes,
            source_context=context,
            offered_bytes=None,
            section_root=root,
            rule_bytes=packed[0],
            architecture_bytes=packed[1],
            rules_sha256=packed[2],
            architecture_sha256=packed[3],
        )
        if stored.status != "accepted" or stored.seq != 1:
            print("store " + stored.status)
            return 1
        found = None
        section_dir = root + "/sections/project01.io/CountRequest"
        for name in os.listdir(section_dir):
            if name.endswith(".json"):
                found = name[:-5]
        loaded = load("project01.io", "CountRequest", found, root)
        print("check passed")
        print("sort n " + str(outcome.payload.get("n")))
        print("store " + stored.status)
        print("seq " + str(stored.seq))
        print("load " + loaded.status)
        print("truncation " + loaded.truncation)
        if (
            loaded.status != "chain-intact-unanchored"
            or loaded.truncation != TRUNCATION
        ):
            return 1
        return 0
    finally:
        temp.cleanup()


if __name__ == "__main__":
    sys.exit(main())
