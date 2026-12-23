"""Restart from the independently held head. C5. CR-17. C4."""

from project10_integration.records import TrustRefusal
from project10_integration.verify import (
    admit_section_paths,
    load_section,
    load_trusted_snapshot,
)


def recover(section_root, trusted_seq, trusted_head, container, needed):
    refused = admit_section_paths(section_root)
    if refused is not None:
        return refused
    if not trusted_head:
        return TrustRefusal("trusted head absent", {})
    snapshot = load_trusted_snapshot(section_root, trusted_seq, trusted_head)
    if type(snapshot) is TrustRefusal:
        return snapshot
    verified = []
    for item in needed:
        loaded = load_section(
            item["ruleset_id"], item["bundle"], item["instance_id"],
            section_root, trusted_head, container.rule_bytes,
            container.architecture_bytes, container.rules_sha256,
            container.architecture_sha256,
        )
        if type(loaded) is TrustRefusal:
            return loaded
        verified.append(loaded)
    return verified
