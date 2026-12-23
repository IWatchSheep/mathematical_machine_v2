"""Open trusted configuration. ED-5. ED-19. ED-24. ED-25. Clarification 1."""

import hashlib
import json

from machine_exchange import Document, RegistryFault, decode_document
from machine_runner.paths import lexical_absolute
from machine_sorter import check, generate, read_rules
from machine_sorter.generate import registry_for

from project10_integration.records import ConfigurationRefusal


def refuse_configuration(reason):
    return ConfigurationRefusal(reason)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def generated_registry(rule_document, bundle):
    """C2. generate then registry_for. RegistryFault is a returned record."""

    if type(rule_document) is not Document:
        return refuse_configuration("trusted rule document is not Document")
    registries = generate(rule_document)
    if type(registries) is RegistryFault:
        return refuse_configuration("trusted registry fault")
    if type(registries) is not dict or bundle not in registries:
        return refuse_configuration("trusted registry fault")
    registry = registry_for(registries, bundle)
    if type(registry) is RegistryFault:
        return refuse_configuration("trusted registry fault")
    return registry


def decode_exact(document_bytes, registry):
    decoded = decode_document(document_bytes, registry)
    if type(decoded) is RegistryFault:
        return refuse_configuration("trusted registry fault")
    return decoded


class Opened:
    __slots__ = (
        "config", "rules", "architecture", "request_registry", "report_registry",
        "test_rules", "test_architecture", "test_registries", "inventory",
        "rule_bytes", "architecture_bytes", "rules_sha256", "architecture_sha256",
        "test_rule_bytes", "test_architecture_bytes", "test_rules_sha256",
        "test_architecture_sha256",
    )


def _required(config, name):
    return name in config and config[name] not in (None, "")


def open_configuration(config):
    if type(config) is not dict:
        return refuse_configuration("incomplete trusted configuration")
    needed = (
        "mode", "timeout_ms", "section_root", "anchor_path",
        "coordinator_rule_bytes", "coordinator_architecture_bytes",
        "coordinator_rules_sha256", "coordinator_architecture_sha256",
        "inventory_bytes", "inventory_sha256", "availability", "calls",
        "runner",
    )
    if config.get("mode") == "fixture" and "runners" not in config:
        # One runner per result schema. The exchange registry admits one
        # schema identity. Fixture commands share p10-test.schema.
        pass
    for name in needed:
        if name not in config:
            return refuse_configuration("incomplete trusted configuration")
    timeout = config["timeout_ms"]
    if type(timeout) is not int or isinstance(timeout, bool) or not 1 <= timeout <= 86400000:
        return refuse_configuration("timeout")
    if lexical_absolute(config["section_root"]) is None:
        return refuse_configuration("unsafe section root")
    if lexical_absolute(config["anchor_path"]) is None:
        return refuse_configuration("unsafe anchor path")
    if config["mode"] not in {"real", "fixture"}:
        return refuse_configuration("incomplete trusted configuration")
    rules = read_rules(config["coordinator_rule_bytes"])
    if type(rules) is not Document:
        return refuse_configuration("rule document rejected")
    architecture = read_rules(config["coordinator_architecture_bytes"])
    if type(architecture) is not Document:
        return refuse_configuration("architecture document rejected")
    if (
        sha256(config["coordinator_rule_bytes"]) != config["coordinator_rules_sha256"]
        or sha256(config["coordinator_architecture_bytes"])
        != config["coordinator_architecture_sha256"]
    ):
        return refuse_configuration("ruleset-not-approved")
    checks = check(
        config["coordinator_rule_bytes"], config["coordinator_architecture_bytes"],
    )
    if type(checks).__name__ != "CheckReport" or not checks.passed:
        return refuse_configuration("rule check failed")
    request_registry = generated_registry(rules, "MachineRequest")
    report_registry = generated_registry(rules, "MachineReport")
    if type(request_registry) is ConfigurationRefusal:
        return request_registry
    if type(report_registry) is ConfigurationRefusal:
        return report_registry
    opened = Opened()
    opened.config = config
    opened.rules = rules
    opened.architecture = architecture
    opened.request_registry = request_registry
    opened.report_registry = report_registry
    opened.rule_bytes = config["coordinator_rule_bytes"]
    opened.architecture_bytes = config["coordinator_architecture_bytes"]
    opened.rules_sha256 = config["coordinator_rules_sha256"]
    opened.architecture_sha256 = config["coordinator_architecture_sha256"]
    opened.test_rules = None
    opened.test_architecture = None
    opened.test_registries = {}
    opened.test_rule_bytes = b""
    opened.test_architecture_bytes = b""
    opened.test_rules_sha256 = ""
    opened.test_architecture_sha256 = ""
    if config["mode"] == "fixture":
        for name in (
            "test_rule_bytes", "test_architecture_bytes",
            "test_rules_sha256", "test_architecture_sha256",
        ):
            if name not in config:
                return refuse_configuration("incomplete trusted configuration")
        test_rules = read_rules(config["test_rule_bytes"])
        if type(test_rules) is not Document:
            return refuse_configuration("rule document rejected")
        test_architecture = read_rules(config["test_architecture_bytes"])
        if type(test_architecture) is not Document:
            return refuse_configuration("architecture document rejected")
        if (
            sha256(config["test_rule_bytes"]) != config["test_rules_sha256"]
            or sha256(config["test_architecture_bytes"])
            != config["test_architecture_sha256"]
        ):
            return refuse_configuration("ruleset-not-approved")
        test_checks = check(
            config["test_rule_bytes"], config["test_architecture_bytes"],
        )
        if type(test_checks).__name__ != "CheckReport" or not test_checks.passed:
            return refuse_configuration("rule check failed")
        generated = generate(test_rules)
        if type(generated) is not dict:
            return refuse_configuration("trusted registry fault")
        opened.test_rules = test_rules
        opened.test_architecture = test_architecture
        opened.test_registries = generated
        opened.test_rule_bytes = config["test_rule_bytes"]
        opened.test_architecture_bytes = config["test_architecture_bytes"]
        opened.test_rules_sha256 = config["test_rules_sha256"]
        opened.test_architecture_sha256 = config["test_architecture_sha256"]
    inventory_bytes = config["inventory_bytes"]
    if type(inventory_bytes) is not bytes or not inventory_bytes:
        return refuse_configuration("planned inventory missing")
    if sha256(inventory_bytes) != config["inventory_sha256"]:
        return refuse_configuration("planned inventory not approved")
    try:
        inventory = json.loads(inventory_bytes.decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError):
        return refuse_configuration("planned inventory missing")
    opened.inventory = inventory
    return opened
