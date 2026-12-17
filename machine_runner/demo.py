"""Standalone demonstration of one accepted runner invocation.

This is not a command-line program. It has no options. It compiles the
test child in a temporary directory, runs one call, publishes the
verified bytes, and removes the temporary directory.

Run, from the repository root:

    python -m machine_runner.demo
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

from machine_exchange import (
    field,
    object_type,
    scalar,
    schema,
)
from machine_runner import Runner, call_digest, call_record

W1 = (
    '{"format":"machine_exchange","format_version":"1.0.0","payload":'
    '{"n":2,"q":"3/2","type":"Sample"},"schema":"witness-sample.io",'
    '"schema_version":"1.0.0"}'
)
OUTPUT = (
    '{"format":"machine_exchange","format_version":"1.0.0","payload":'
    '{"n":2,"q":"3/2","type":"Sample"},"provenance":{"inputs":'
    '[{"name":"input.json","sha256":'
    '"9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3"}],'
    '"producer":{"artifact_version":"1.0.0","component":"fixture",'
    '"interface_version":"1.0.0"}},"schema":"witness-sample.io",'
    '"schema_version":"1.0.0"}'
).encode("utf-8")
OUTPUT_SHA = "35316971acceffa1cf244297a91affd5d30eccb31a46c4a959b7674dd41dda46"


def _registry():
    sample = object_type("Sample", [
        field("n", "required", scalar("INT")),
        field("q", "required", scalar("RAT")),
    ])
    return [schema("witness-sample.io", "1.0.0", "Sample", [sample])]


def _lexical(path):
    return os.path.abspath(path).replace("\\", "/")


def _manifest(name, data):
    document = {
        "artifact_version": "1.0.0",
        "build_recipe": "fixture",
        "bundled": [],
        "component": "fixture",
        "files": [{
            "path": name,
            "sha256": hashlib.sha256(data).hexdigest(),
            "size": len(data),
        }],
        "interface_version": "1.0.0",
        "packaging_tool_version": "none",
        "python_version": "fixture",
        "source_commit": "0" * 64,
        "verification_results": "fixture",
    }
    return json.dumps(
        document, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
    ).encode("utf-8")


def main():
    print("INFRA-02 process runner demonstration")
    gcc = shutil.which("gcc")
    if gcc is None:
        print("The demonstration was not executed; gcc is not available")
        return 2
    source = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "tests", "fixture_child.c",
    )
    temp = tempfile.TemporaryDirectory()
    try:
        root = _lexical(temp.name)
        name = "child.exe" if os.name == "nt" else "child"
        executable = os.path.join(temp.name, "artifact", name)
        os.makedirs(os.path.dirname(executable), exist_ok=True)
        compiled = subprocess.run(
            [gcc, "-O2", "-o", executable, source],
            capture_output=True,
        )
        if compiled.returncode != 0:
            print("The demonstration was not executed; gcc failed")
            return 2
        with open(executable, "rb") as handle:
            image = handle.read()
        manifest = _manifest(name, image)
        manifest_path = os.path.join(temp.name, "manifest.json")
        with open(manifest_path, "wb") as handle:
            handle.write(manifest)
        body = os.path.join(temp.name, "body.bin")
        with open(body, "wb") as handle:
            handle.write(OUTPUT)
        os.environ["MMV2_BODY"] = body
        os.environ["MMV2_MARKER"] = os.path.join(temp.name, "marker")
        call = call_record(
            approved_root=root,
            artifact_path=root + "/artifact",
            artifact_version="1.0.0",
            command="ok",
            component="fixture",
            executable_path=name,
            interface_version="1.0.0",
            manifest_path=root + "/manifest.json",
            manifest_sha256=hashlib.sha256(manifest).hexdigest(),
            schema="witness-sample.io",
            schema_version="1.0.0",
        )
        runner = Runner(_registry(), [root])
        prepared = runner.prepare(
            call, W1.encode("utf-8"), 5000, call_digest(call),
        )
        if prepared.invocation is None:
            print("status refused")
            print("findings " + ",".join(item.kind for item in prepared.findings))
            return 1
        result = runner.execute(prepared.run_id)
        public = os.path.join(temp.name, "public")
        os.makedirs(public, exist_ok=True)
        published = runner.publish(
            result, OUTPUT, root + "/public/out.json", prepared.invocation,
        )
        print("status " + result.status)
        print("exit_code " + str(getattr(result, "exit_code", "")))
        print("output_sha256 " + getattr(result, "output_sha256", ""))
        print("publication " + ("accepted" if published.accepted else "refused"))
        print("rows " + str(len(published.rows)))
        if (
            result.status != "ok"
            or result.exit_code != 0
            or result.output_sha256 != OUTPUT_SHA
            or not published.accepted
            or len(published.rows) != 23
            or not all(item.match for item in published.rows)
        ):
            return 1
        with open(os.path.join(public, "out.json"), "rb") as handle:
            written = handle.read()
        if written != OUTPUT:
            print("read-back mismatch")
            return 1
        return 0
    finally:
        os.environ.pop("MMV2_BODY", None)
        os.environ.pop("MMV2_MARKER", None)
        temp.cleanup()


if __name__ == "__main__":
    sys.exit(main())
