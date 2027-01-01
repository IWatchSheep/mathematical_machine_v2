"""Held state, exact ledger entries, and one STORE transaction of one case.

ED-18, ED-27, ED-37B-4, ED-37C-2, ED-37C-3. No repair, removal, or rollback.
The case is always explicit. BC-48A-1 binds one case to one run. The case gives
the operation, count or describe. ED-61-2.
"""

import hashlib
import os
import re
from collections import namedtuple

from machine_runner import CallerFault, Runner, call_digest
from machine_sorter.store import StoreOutcome

from project10_integration import real_pins as pins
from project10_integration.config import Opened
from project10_integration.real_config import (
    RealContainerView,
    RealOpened,
    approved_view,
    call_problem,
    closed_configuration,
    exact_call_fields,
    private_call,
)
from project10_integration.records import TrustRefusal
from project10_integration.verify import (
    _os,
    admit_anchor_evidence,
    inspect_store_outcome,
    load_trusted_snapshot,
    read_anchor,
    refuse_trust,
)

_INPUT_ID = re.compile(r"in-[0-9a-f]{32}")
_RUN_ID = re.compile(r"[0-9a-f]{32}")
_COMMON = frozenset({
    "bundle", "command", "component", "instance_id", "path", "ruleset_id",
    "ruleset_sha256", "seq", "sha256", "size", "writer_kind",
})
# By role. The bundle names come from the case, not from this file. ED-61A-3.
_ROLE_KEYS = {
    "input": _COMMON | {"fixture_sha256", "stage"},
    "output": _COMMON | {"run_id"},
}

ATTEMPT_FIELDS = (
    "stage_id", "fixture_id",
    "input_store_called", "input_store_status", "input_store_claim",
    "input_instance_id", "input_seq", "input_head",
    "artifact_findings", "allocated_run_id", "prepare", "prepare_findings", "run_id",
    "execute_attempted", "launch_observed", "execution", "exit_code",
    "output_sha256", "runner_findings", "error_document_sha256",
    "output_store_called", "output_store_status", "output_store_claim",
    "publication_rows", "publication_accepted", "publication_findings",
    "publication_csv_sha256", "publication_destination_unchanged",
    "output_instance_id", "output_seq", "output_head",
)


# The case, request, and view selected when the run started. Immutable. BC-48A-1.
# The call record, its digest, and the time limit are bound too. ED-64A-3, ED-66-2.
RunBinding = namedtuple("RunBinding", (
    "case", "request_sha256", "ruleset_id", "rules_sha256", "architecture_sha256",
    "call", "call_digest", "timeout_ms",
))


# What the operator asked for, taken before the run is opened. ED-70-1.
AdmittedIdentity = namedtuple("AdmittedIdentity", (
    "case", "timeout_ms", "work_root", "section_root", "anchor_path", "supplied",
))


def admitted_identity(config):
    """The identity of the run from the operator's configuration, or None. ED-70-1.

    It is made before the opening and holds only values that cannot change. None
    means that the configuration is refused. The opening then gives the reason.
    """

    case = closed_configuration(config)
    if not pins.is_approved(case):
        return None
    supplied = None
    if "trusted_seq" in config:
        supplied = (config["trusted_seq"], config["trusted_head"])
    return AdmittedIdentity(
        case, config["timeout_ms"], config["work_root"], config["section_root"],
        config["anchor_path"], supplied,
    )


def identity_problem(identity, binding, config):
    """The refusal reason when the bound run is not the admitted one, or None. ED-70-2.

    ``binding`` has passed the accepted checks, so it agrees with the opened run.
    This comparison finds an exchange of both together.
    """

    if type(identity) is not AdmittedIdentity:
        return "wrong container"
    op = pins.operation_of(identity.case)
    if (
        not pins.same_case(binding.case, identity.case)
        or not pins.exact_same(binding.request_sha256, identity.case.request_sha256)
    ):
        return op.reason_pin
    approved = call_identity(private_call(op, identity.work_root))
    if (
        approved is None
        or not pins.exact_same(binding.call_digest, approved)
        or not pins.exact_same(binding.timeout_ms, identity.timeout_ms)
        or admitted_identity(config) != identity
    ):
        return "wrong container"
    return None


# What the opened run must be before one field of these is read. ED-71-1.
_OPENED = (
    ("base", (Opened,)), ("case", (pins.CountCase, pins.DescribeCase, pins.TableCase)),
    ("view", (RealContainerView,)),
)


def opened_problem(opened):
    """The refusal reason when the opened run has no base, case, or view, or None.

    Exact types only. A record of the right type with wrong values is left to the
    binding check, which has reasons of its own.
    """

    if type(opened) is not RealOpened:
        return "wrong container"
    for name, kinds in _OPENED:
        if type(getattr(opened, name, None)) not in kinds:
            return "wrong container"
    return None


def tools_problem(opened):
    """The refusal reason when the runner or a registry is not there, or None.

    Asked before the first write, after every older reason. ED-71-2.
    """

    if type(getattr(opened, "runner", None)) is not Runner:
        return "wrong container"
    if not hasattr(opened, "request_registry") or not hasattr(opened, "result_registry"):
        return "wrong container"
    return None


def bind_run(opened):
    """Called once, right after the configuration was opened. Never made again.

    None when there is nothing that could be bound. Every binding check refuses it.
    """

    if opened_problem(opened) is not None:
        return None
    # A missing value is refused by the binding check. ED-64A-3.
    return RunBinding(
        opened.case, opened.case.request_sha256,
        getattr(opened.view, "ruleset_id", None), getattr(opened.view, "rules_sha256", None),
        getattr(opened.view, "architecture_sha256", None),
        getattr(opened, "call", None), getattr(opened, "digest", None),
        getattr(opened, "timeout_ms", None),
    )


def call_identity(call):
    """The digest of an exact, complete call record, or None."""

    if exact_call_fields(call) is None:
        return None
    try:
        return call_digest(call)
    except CallerFault:
        # The accepted refusal of a text that has no canonical form. Nothing else is caught.
        return None


def intact_call(call, digest):
    """The record is complete and has exactly this digest. ED-64A-3."""

    found = call_identity(call)
    return found is not None and pins.exact_same(digest, found)


def binding_problem(binding, opened):
    """``(reason, evidence)`` when the run is not on its original case, or None.

    The order is part of the design. D61-01.
    """

    if type(binding) is not RunBinding or not pins.is_approved(binding.case):
        # Fixed words for both operations. Nothing in the object may choose one.
        return "count case not approved", {"field": "binding"}
    # The approved bound case gives the operation, never opened.case.
    op = pins.operation_of(binding.case)
    unapproved = op.reason_case
    mismatch = op.reason_pin
    # A field that is missing is like an empty one. ED-71-1.
    case = getattr(opened, "case", None)
    if not pins.is_approved(case):
        return unapproved, {"field": "case"}
    if not pins.same_case(case, binding.case):
        return mismatch, {"field": "case"}
    # The exact type too. An equal copy that can change is refused. D49A-01.
    request_bytes = getattr(opened, "request_bytes", None)
    if (
        type(request_bytes) is not bytes
        or hashlib.sha256(request_bytes).hexdigest() != binding.request_sha256
    ):
        return mismatch, {}
    for name in ("ruleset_id", "rules_sha256", "architecture_sha256"):
        if getattr(binding.case, name) != getattr(binding, name):
            return unapproved, {"field": "view"}
    # The actual bytes and the index, not only the recorded digests. D49-01.
    if approved_view(binding.case, getattr(opened, "view", None)) is None:
        return unapproved, {"field": "view"}
    # The call record and its digest. ED-64A-3, ED-66-1.
    if not intact_call(binding.call, binding.call_digest):
        return unapproved, {"field": "binding"}
    if call_identity(getattr(opened, "call", None)) != binding.call_digest:
        return unapproved, {"field": "call"}
    if not pins.exact_same(getattr(opened, "digest", None), binding.call_digest):
        return unapproved, {"field": "digest"}
    # The time limit, last. Also in the configuration, which it came from. ED-66-2.
    config = getattr(opened, "config", None)
    if (
        type(binding.timeout_ms) is not int
        or not pins.exact_same(getattr(opened, "timeout_ms", None), binding.timeout_ms)
        or type(config) is not dict
        or not pins.exact_same(config.get("timeout_ms"), binding.timeout_ms)
    ):
        return unapproved, {"field": "timeout_ms"}
    return None


def binding_refusal(binding, opened):
    """The TrustRefusal of ``binding_problem`` after admission, or None."""

    problem = binding_problem(binding, opened)
    return None if problem is None else refuse_trust(*problem)


def case_refusal(case):
    """A programming fault. No configuration reaches this reason. ED-48A-4."""

    if pins.is_approved(case):
        return None
    return refuse_trust("count case not approved", {"field": "case"})


class RunState:
    """Held pair of one run. ``pair`` is None until admission establishes it."""

    __slots__ = ("section_root", "anchor_path", "pair", "_binding", "_trusted")

    def __init__(self, section_root, anchor_path, binding=None):
        self.section_root = section_root
        self.anchor_path = anchor_path
        self.pair = None
        # Without a binding every binding check refuses. It never means n = 6.
        self._binding = binding
        # Of the first binding check: the operation, the record, its digest, the time
        # limit, and the admitted root as a text of its own. They stay here when the
        # held binding or the record is changed later. ED-64A-4, ED-64B-1.
        self._trusted = None
        if type(binding) is RunBinding:
            fields = exact_call_fields(binding.call) or {}
            self._trusted = (
                pins.operation_of(binding.case), binding.call, binding.call_digest,
                binding.timeout_ms, fields.get("approved_root", ""), binding.case,
            )

    @property
    def operation(self):
        return self._trusted[0]

    @property
    def intact(self):
        """The trusted record of the run still has its digest."""

        return self._trusted is not None and intact_call(*self._trusted[1:3])

    @property
    def digest(self):
        return self._trusted[2]

    @property
    def timeout_ms(self):
        return self._trusted[3]

    @property
    def root(self):
        return self._trusted[4]

    @property
    def case(self):
        """The case of the run. It stays when the held binding is changed. ED-70-3."""

        return self._trusted[5]

    @property
    def unchanged(self):
        """The held binding still has the case, request, digest, and limit of the run."""

        held = self._binding
        return (
            self.intact and type(held) is RunBinding
            and pins.same_case(held.case, self.case)
            and pins.exact_same(held.request_sha256, self.case.request_sha256)
            and pins.exact_same(held.call_digest, self.digest)
            and pins.exact_same(held.timeout_ms, self.timeout_ms)
        )

    def new_call(self):
        """A record for one use by the runner, or None when trust is lost.

        It is made from the constants and shares nothing with the run. A change of
        the run's own record cannot reach the runner. It is compared once more
        before the runner gets it. ED-66-3, ED-70-4.
        """

        if not self.intact:
            return None
        call = private_call(self.operation, self.root)
        return call if call_problem(self.operation, call, self.root) is None else None

    @property
    def binding(self):
        return self._binding


def finding_rows(findings):
    return tuple((item.number, item.kind, item.source, item.path) for item in findings)


def exception_evidence(error):
    """Exception evidence is always a mapping, so final evidence can be merged."""

    return {"error": type(error).__name__, "message": str(error)}


def new_attempt(row):
    """ED-37C-3. Created from the admitted plan, before any ledger read."""

    attempt = dict.fromkeys(ATTEMPT_FIELDS)
    attempt["stage_id"] = row["stage_id"]
    attempt["fixture_id"] = row["fixture_id"]
    attempt["input_store_called"] = False
    attempt["output_store_called"] = False
    attempt["execute_attempted"] = False
    attempt["launch_observed"] = "no"
    return attempt


def held_state(section_root, anchor_path, pair):
    """The verified snapshot at an established pair, or TrustRefusal.

    The pair is never None here. Accepted load_trusted_snapshot reads a None
    sequence with no head as a new, empty store.
    """

    if type(pair) is not tuple:
        return refuse_trust("trusted pair not established", {})
    refused = admit_anchor_evidence(anchor_path, section_root)
    if refused is not None:
        return refused
    snapshot = load_trusted_snapshot(section_root, pair[0], pair[1])
    if type(snapshot) is TrustRefusal:
        return snapshot
    anchor = read_anchor(anchor_path)
    if anchor is None:
        return refuse_trust("malformed anchor", {"path": anchor_path})
    if anchor != pair:
        return refuse_trust("stale truncated or unanchored store", {
            "held": anchor, "seq": pair[0], "head": pair[1],
        })
    return snapshot


def entry_role(op, bundle):
    """``input``, ``output``, or None for a bundle of another operation."""

    if type(bundle) is not str:
        return None
    if bundle == op.request_bundle:
        return "input"
    if bundle == op.result_bundle:
        return "output"
    return None


def case_entry_problem(case, row, seq, previous_digest, sealed_run=None):
    """The exact-entry rule. Exact key equality proves the absent fields."""

    if not pins.is_approved(case):
        return "ruleset_id"
    op = pins.operation_of(case)
    bundle = row.get("bundle")
    role = entry_role(op, bundle)
    if role is None:
        return "bundle"
    wanted = _ROLE_KEYS[role] | ({"previous_entry_sha256"} if seq > 1 else frozenset())
    if set(row) != wanted:
        return "keys"
    is_input = role == "input"
    exact = {
        "ruleset_id": case.ruleset_id,
        "ruleset_sha256": case.rules_sha256,
        "component": pins.COMPONENT,
        "command": op.command,
        "writer_kind": "fixture" if is_input else "invocation",
        "size": case.request_size if is_input else case.result_size,
        "sha256": case.request_sha256 if is_input else case.result_sha256,
        "seq": seq,
        "path": "sections/%s/%s/%s.json" % (case.ruleset_id, bundle, row["instance_id"]),
    }
    if is_input:
        exact["stage"] = op.stage_id
        exact["fixture_sha256"] = case.request_sha256
    if seq > 1:
        exact["previous_entry_sha256"] = previous_digest
    for name, value in exact.items():
        if type(row[name]) is not type(value) or row[name] != value:
            return name
    pattern = _INPUT_ID if is_input else _RUN_ID
    if type(row["instance_id"]) is not str or not pattern.fullmatch(row["instance_id"]):
        return "instance_id"
    if not is_input:
        if row["run_id"] != row["instance_id"]:
            return "run_id"
        if sealed_run is not None and row["run_id"] != sealed_run:
            return "sealed run_id"
    return None


def entry_problem(row, seq, previous_digest, sealed_run=None):
    """Accepted n = 6 entry point. The bound path does not call it. ED-48-9."""

    return case_entry_problem(
        pins.approved_case("n6"), row, seq, previous_digest, sealed_run,
    )


def ledger_problem(case, snapshot):
    """Every entry belongs to the case, or the first TrustRefusal. Read only."""

    refused = case_refusal(case)
    if refused is not None:
        return refused
    op = pins.operation_of(case)
    previous_digest = None
    previous_bundle = None
    for seq in range(1, len(snapshot) + 1):
        entry = snapshot[str(seq) + ".json"]
        problem = case_entry_problem(case, entry[3], seq, previous_digest)
        bundle = entry[3].get("bundle")
        if (
            problem is None
            and bundle == op.result_bundle
            and previous_bundle != op.request_bundle
        ):
            problem = "result without its request"
        if problem is not None:
            return refuse_trust("cross-mode or foreign ledger", {
                "entry": seq, "field": problem,
            })
        previous_digest = hashlib.sha256(entry[1]).hexdigest()
        previous_bundle = bundle
    return None


def admit_case_ledger(case, section_root, anchor_path, supplied):
    """``(seq, head)`` once every check has passed, or the first TrustRefusal.

    ``supplied`` is the optional held pair of the configuration.
    """

    refused = case_refusal(case)
    if refused is not None:
        return refused
    refused = admit_anchor_evidence(anchor_path, section_root)
    if refused is not None:
        return refused
    anchor = read_anchor(anchor_path)
    if anchor is None:
        # Changed or unreadable after it was admitted. Not (0, "").
        return refuse_trust("malformed anchor", {"path": anchor_path})
    if supplied is not None:
        evidence = {
            "held": anchor, "trusted_seq": supplied[0], "trusted_head": supplied[1],
        }
        if supplied[0] < 0:
            return refuse_trust("conflicting independently held records", evidence)
        if not os.path.lexists(_os(anchor_path)) and supplied != (0, ""):
            return refuse_trust("missing independently held anchor", evidence)
        if supplied != anchor:
            return refuse_trust("conflicting independently held records", evidence)
    snapshot = held_state(section_root, anchor_path, anchor)
    if type(snapshot) is TrustRefusal:
        return snapshot
    refused = ledger_problem(case, snapshot)
    if refused is not None:
        return refused
    return anchor


def admit_real_ledger(section_root, anchor_path, supplied):
    """Accepted n = 6 entry point. The bound path does not call it. ED-48-9."""

    return admit_case_ledger(
        pins.approved_case("n6"), section_root, anchor_path, supplied,
    )


def capture_store(attempt, side, stored):
    """Read the original StoreOutcome before any check or reduction. ED-37C-3."""

    if type(stored) is not StoreOutcome:
        return
    attempt[side + "_store_status"] = stored.status
    if stored.status == "accepted":
        # What STORE said. Unverified, and it carries no instance id.
        attempt[side + "_store_claim"] = {
            "seq": stored.seq, "head": stored.head,
            "sha256": stored.sha256, "size": stored.size,
        }
    if side != "output":
        return
    publication = stored.publication
    if publication is not None:
        attempt["publication_accepted"] = publication.accepted
        attempt["publication_rows"] = tuple(publication.rows)
        attempt["publication_findings"] = finding_rows(publication.findings)
        attempt["publication_csv_sha256"] = hashlib.sha256(
            publication.csv.encode("utf-8")
        ).hexdigest()
        attempt["publication_destination_unchanged"] = publication.destination_unchanged
    elif stored.status == "accepted":
        attempt["publication_rows"] = "not-exposed"


def candidate_problem(case, stored, state, before, bundle, sealed_run):
    """Every check the accepted inspector does not make. None when it passes.

    The inspector persists the anchor when it succeeds, so these come first.
    """

    refused = case_refusal(case)
    if refused is not None:
        return refused
    seq, head = state.pair
    if type(stored.seq) is not int or stored.seq != seq + 1:
        return refuse_trust("unexpected sequence", {"seq": stored.seq})
    after = load_trusted_snapshot(state.section_root, stored.seq, stored.head)
    if type(after) is TrustRefusal:
        return after
    name = str(stored.seq) + ".json"
    if (
        set(after) != set(before) | {name}
        or any(after[key][1] != before[key][1] for key in before)
    ):
        return refuse_trust("prior ledger prefix changed", {"entry": stored.seq})
    row = after[name][3]
    problem = "bundle"
    if row.get("bundle") == bundle:
        problem = case_entry_problem(case, row, stored.seq, head, sealed_run)
    if problem is not None:
        return refuse_trust("unexpected store", {"field": problem})
    sibling = "%s/ledger/%d.contributors.json" % (state.section_root, stored.seq)
    if os.path.lexists(_os(sibling)):
        return refuse_trust("unexpected store", {"field": "contributor sibling"})
    anchor = read_anchor(state.anchor_path)
    if anchor is None:
        return refuse_trust("malformed anchor", {"path": state.anchor_path})
    if anchor != (seq, head):
        return refuse_trust("conflicting independently held anchor", {"held": anchor})
    return None


def store_transaction(case, call_store, state, view, bundle, expected, pinned,
                      sealed_run, attempt, side):
    """One STORE and its trust transaction.

    ``call_store`` is deferred. It is not called until the held state has been
    verified. Returns the verified read-back bytes, an ordinary refused
    StoreOutcome with the held state intact, or TrustRefusal.
    """

    refused = case_refusal(case)
    if refused is not None:
        return refused
    before = held_state(state.section_root, state.anchor_path, state.pair)
    if type(before) is TrustRefusal:
        return before
    seq, head = state.pair
    attempt[side + "_store_called"] = True
    try:
        stored = call_store()
    except Exception as error:
        stored = error
    capture_store(attempt, side, stored)
    if type(stored) is StoreOutcome and stored.status == "accepted":
        refused = candidate_problem(case, stored, state, before, bundle, sealed_run)
        if refused is not None:
            return refused
    inspected = inspect_store_outcome(
        stored, state.section_root, seq, head, view, state.anchor_path, expected,
    )
    if type(inspected) is TrustRefusal:
        if isinstance(stored, Exception):
            return refuse_trust(inspected.reason, {
                **inspected.evidence, **exception_evidence(stored),
            })
        return inspected
    if type(inspected) is StoreOutcome:
        intact = held_state(state.section_root, state.anchor_path, state.pair)
        return intact if type(intact) is TrustRefusal else inspected
    loaded, new_seq, new_head, row = inspected
    if loaded != pinned:
        return refuse_trust("read-back mismatch", {"seq": new_seq})
    anchor = read_anchor(state.anchor_path)
    if anchor is None:
        return refuse_trust("malformed anchor", {"path": state.anchor_path})
    if anchor != (new_seq, new_head):
        return refuse_trust("anchor persistence failed", {"held": anchor})
    state.pair = (new_seq, new_head)
    # Verified identity. Set only here, after every check has passed.
    attempt[side + "_instance_id"] = row["instance_id"]
    attempt[side + "_seq"] = new_seq
    attempt[side + "_head"] = new_head
    return loaded
