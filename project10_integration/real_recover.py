"""Recovery of a store that proves its case first. ED-48A-6. D48-02. ED-61-14.

Accepted ``recover`` is not changed. With nothing requested it never looks at the
container, so its empty answer does not prove which case a store belongs to. A
store of n = 1, 4, or 12 is recovered only through ``recover_count``, and a describe
store only through ``recover_describe``. A store of the other three operations is
recovered only through ``recover_operation``. Read only.
"""

from project10_integration import real_pins as pins
from project10_integration.config import refuse_configuration
from project10_integration.real_config import count_container_view, store_owner_problem
from project10_integration.real_trust import ledger_problem
from project10_integration.records import ConfigurationRefusal, TrustRefusal
from project10_integration.recover import recover
from project10_integration.verify import (
    admit_section_paths,
    load_trusted_snapshot,
    refuse_trust,
)

_ITEM = {"ruleset_id", "bundle", "instance_id"}


def _needed_problem(case, needed):
    malformed = "malformed trusted configuration"
    if type(needed) is not list:
        return malformed
    op = pins.operation_of(case)
    for item in needed:
        if (
            type(item) is not dict or set(item) != _ITEM
            or any(type(value) is not str for value in item.values())
        ):
            return malformed
        if (
            item["ruleset_id"] != case.ruleset_id
            or item["bundle"] not in (op.request_bundle, op.result_bundle)
        ):
            return "wrong container"
    return None


def recover_count(case_name, section_root, trusted_seq, trusted_head,
                  rule_bytes, architecture_bytes, needed):
    """The requested sections, after the whole ledger was checked for the case."""

    case = pins.approved_case(case_name)
    if case is None:
        return refuse_configuration("wrong container")
    return _recover_case(
        case, section_root, trusted_seq, trusted_head, rule_bytes, architecture_bytes, needed,
    )


def recover_describe(case_name, section_root, trusted_seq, trusted_head,
                     rule_bytes, architecture_bytes, needed):
    """The same for a describe store. A store that is still empty has no head."""

    case = pins.approved_describe_case(case_name)
    if case is None:
        return refuse_configuration("unknown describe case")
    return _recover_case(
        case, section_root, trusted_seq, trusted_head, rule_bytes, architecture_bytes, needed,
    )


def recover_operation(case_name, section_root, trusted_seq, trusted_head,
                      rule_bytes, architecture_bytes, needed):
    """The same for a store of equal-partitions, refine, or join-meet. ED-67-5."""

    case = pins.approved_table_case(case_name)
    if case is None:
        return refuse_configuration("unknown operation case")
    return _recover_case(
        case, section_root, trusted_seq, trusted_head, rule_bytes, architecture_bytes, needed,
    )


def _recover_case(case, section_root, trusted_seq, trusted_head,
                  rule_bytes, architecture_bytes, needed):
    """The accepted steps in the accepted order, for one approved case."""

    view = count_container_view(case, rule_bytes, architecture_bytes)
    if type(view) is ConfigurationRefusal:
        return view
    problem = _needed_problem(case, needed)
    if problem is not None:
        return refuse_configuration(problem)
    refused = admit_section_paths(section_root)
    if refused is not None:
        return refused
    if store_owner_problem(case, section_root, None) is not None:
        return refuse_trust("unsafe-path", {"path": section_root})
    if not trusted_head:
        return refuse_trust("trusted head absent", {})
    snapshot = load_trusted_snapshot(section_root, trusted_seq, trusted_head)
    if type(snapshot) is TrustRefusal:
        return snapshot
    refused = ledger_problem(case, snapshot)
    if refused is not None:
        return refused
    return recover(section_root, trusted_seq, trusted_head, view, needed)
