"""Test-only helpers. Not coordinator production code."""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile

from machine_runner import Runner
from machine_sorter.generate import registry_for
from machine_sorter.container import open_container

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA = os.path.join(ROOT, "project10_integration", "design", "data")
SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fixture_child.c")


def lexical(path):
    return os.path.abspath(path).replace("\\", "/")


def read_data(name):
    with open(os.path.join(DATA, name), "rb") as handle:
        return handle.read()


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def compile_fixture(directory):
    gcc = shutil.which("gcc")
    if gcc is None:
        return None
    name = "child.exe" if os.name == "nt" else "child"
    executable = os.path.join(directory, "artifact", name)
    os.makedirs(os.path.dirname(executable), exist_ok=True)
    compiled = subprocess.run(
        [gcc, "-O2", "-o", executable, SOURCE], capture_output=True,
    )
    if compiled.returncode != 0:
        return None
    with open(executable, "rb") as handle:
        image = handle.read()
    return name, image, executable


def manifest_bytes(component, name, image):
    document = {
        "artifact_version": "1.0.0",
        "build_recipe": "fixture",
        "bundled": [],
        "component": component,
        "files": [{
            "path": name,
            "sha256": sha256(image),
            "size": len(image),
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


COMMANDS = (
    ("FA", "emit_a", "AResult"),
    ("FD", "emit_d", "DResult"),
    ("FB", "take_b", "BResult"),
    ("FC", "join_c", "CResult"),
    ("FE", "pair_e", "EResult"),
    ("FO", "opt_o", "OResult"),
)


def encode_machine_request(fixtures, plan, requirements, edges=None):
    from machine_exchange import encode_document, incoming, tagged
    from machine_sorter import generate
    from machine_sorter.container import read_rules
    from machine_sorter.generate import registry_for

    rules = read_rules(read_data("p10.coordinator.rules.json"))
    registry = registry_for(generate(rules), "MachineRequest")
    payload = tagged("MachineRequest", {
        "edges": edges or sha256(read_data("p10-test.rules.json")),
        "fixtures": tuple(
            tagged("FixtureRef", {
                "document_sha256": digest,
                "fixture_id": fixture_id,
            })
            for fixture_id, digest in fixtures
        ),
        "plan": tuple(
            tagged("StagePlan", {
                "command": command,
                "component": component,
                "fixture_id": fixture_id,
                "stage_id": stage_id,
            })
            for fixture_id, stage_id, component, command in plan
        ),
        "requirements": tuple(
            tagged("StageRequirement", {
                "edge_id": edge_id,
                "fixture_id": fixture_id,
                "mode": mode,
                "requires_stage": requires_stage,
                "stage_id": stage_id,
            })
            for fixture_id, stage_id, requires_stage, edge_id, mode in requirements
        ),
    })
    encoded = encode_document(
        incoming("p10.coordinator.schema", "1.0.0", payload), registry,
    )
    if type(encoded) is not bytes:
        raise RuntimeError("request encode failed")
    return encoded


def fixture_config(temp, compiled):
    root = lexical(temp)
    section = root + "/sections-root"
    os.makedirs(section.replace("/", os.sep), exist_ok=True)
    name, image, executable = compiled
    packed = (
        read_data("p10-test.rules.json"),
        read_data("p10-test.architecture.json"),
        sha256(read_data("p10-test.rules.json")),
        sha256(read_data("p10-test.architecture.json")),
    )
    container = open_container(*packed)
    registries = []
    calls = {}
    availability = {}
    for component, command, bundle in COMMANDS:
        folder = root + "/" + component
        os.makedirs((folder + "/artifact").replace("/", os.sep), exist_ok=True)
        target = folder + "/artifact/" + name
        shutil.copy2(executable, target.replace("/", os.sep))
        manifest = manifest_bytes(component, name, image)
        manifest_path = folder + "/manifest.json"
        with open(manifest_path.replace("/", os.sep), "wb") as handle:
            handle.write(manifest)
        calls[(component, command)] = {
            "approved_root": folder,
            "artifact_path": folder + "/artifact",
            "artifact_version": "1.0.0",
            "command": command,
            "component": component,
            "executable_path": name,
            "interface_version": "1.0.0",
            "manifest_path": manifest_path,
            "manifest_sha256": sha256(manifest),
            "schema": "p10-test.schema",
            "schema_version": "1.0.0",
        }
        availability[(component, command, "fixture")] = "fixture-only"
        registries.append(container.registry[bundle])
    runners = {}
    for component, command, bundle in COMMANDS:
        # STORE output publishes under the coordinator section root.
        # The call approved_root stays the component folder, which remains
        # a listed root of that Runner.
        runners[(component, command)] = Runner(
            [container.registry[bundle]],
            [root + "/" + component, section],
        )
    runner = runners[("FA", "emit_a")]
    documents = {}
    for filename in (
        "F1.ARequest.json", "F1.DRequest.json", "F1.ORequest.json",
        "F2.ARequest.json",
    ):
        body = read_data(filename)
        documents[sha256(body)] = body
    return {
        "mode": "fixture",
        "timeout_ms": 8000,
        "section_root": section,
        "anchor_path": root + "/anchor.json",
        "coordinator_rule_bytes": read_data("p10.coordinator.rules.json"),
        "coordinator_architecture_bytes": read_data("p10.coordinator.architecture.json"),
        "coordinator_rules_sha256": sha256(read_data("p10.coordinator.rules.json")),
        "coordinator_architecture_sha256": sha256(
            read_data("p10.coordinator.architecture.json")
        ),
        "inventory_bytes": read_data("p10.planned-inventory.json"),
        "inventory_sha256": sha256(read_data("p10.planned-inventory.json")),
        "test_rule_bytes": packed[0],
        "test_architecture_bytes": packed[1],
        "test_rules_sha256": packed[2],
        "test_architecture_sha256": packed[3],
        "availability": availability,
        "calls": calls,
        "runner": runner,
        "runners": runners,
        "fixture_documents": documents,
        "trusted_seq": 0,
        "trusted_head": "",
    }


def real_config(temp):
    root = lexical(temp)
    section = root + "/sections-root"
    os.makedirs(section.replace("/", os.sep), exist_ok=True)
    runner = Runner(
        [registry_for(
            open_container(
                read_data("p10.coordinator.rules.json"),
                read_data("p10.coordinator.architecture.json"),
                sha256(read_data("p10.coordinator.rules.json")),
                sha256(read_data("p10.coordinator.architecture.json")),
            ).registry,
            "MachineReport",
        )[0]],
        [root],
    )
    availability = {}
    for component, command in (
        ("P01", "count"), ("P02", "fit-rows"), ("P03", "merge"),
        ("P04", "row1"), ("P05", "trajectory"), ("P05", "census"),
        ("P06", "arithmetic"), ("P07", "journey"), ("P08", "outcome"),
        ("P09", "correspond"),
    ):
        availability[(component, command, "real")] = (
            "not-integrated" if component == "P01" else "unavailable"
        )
    return {
        "mode": "real",
        "timeout_ms": 8000,
        "section_root": section,
        "anchor_path": root + "/anchor.json",
        "coordinator_rule_bytes": read_data("p10.coordinator.rules.json"),
        "coordinator_architecture_bytes": read_data("p10.coordinator.architecture.json"),
        "coordinator_rules_sha256": sha256(read_data("p10.coordinator.rules.json")),
        "coordinator_architecture_sha256": sha256(
            read_data("p10.coordinator.architecture.json")
        ),
        "inventory_bytes": read_data("p10.planned-inventory.json"),
        "inventory_sha256": sha256(read_data("p10.planned-inventory.json")),
        "availability": availability,
        "calls": {},
        "runner": runner,
        "fixture_documents": {},
        "trusted_seq": 0,
        "trusted_head": "",
    }
