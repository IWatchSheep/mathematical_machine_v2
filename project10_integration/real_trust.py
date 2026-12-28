"""Held state, exact ledger entries, and one STORE transaction for p01.n6.

ED-18, ED-27, ED-37B-4, ED-37C-2, ED-37C-3. No repair, removal, or rollback.
"""

import hashlib
import os
import re

from machine_sorter.store import StoreOutcome

from project10_integration import real_pins as pins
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
_KEYS = {
    pins.REQUEST_BUNDLE: _COMMON | {"fixture_sha256", "stage"},
    pins.RESULT_BUNDLE: _COMMON | {"run_id"},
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


class RunState:
    """Held pair of one run. ``pair`` is None until admission establishes it."""

    __slots__ = ("section_root", "anchor_path", "pair")

    def __init__(self, section_root, anchor_path):
        self.section_root = section_root
        self.anchor_path = anchor_path
        self.pair = None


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


def entry_problem(row, seq, previous_digest, sealed_run=None):
    """The exact-entry rule. Exact key equality proves the absent fields."""

    bundle = row.get("bundle")
    if type(bundle) is not str or bundle not in _KEYS:
        return "bundle"
    wanted = _KEYS[bundle] | ({"previous_entry_sha256"} if seq > 1 else frozenset())
    if set(row) != wanted:
        return "keys"
    is_input = bundle == pins.REQUEST_BUNDLE
    exact = {
        "ruleset_id": pins.RULESET_ID,
        "ruleset_sha256": pins.RULES_SHA256,
        "component": pins.COMPONENT,
        "command": pins.COMMAND,
        "writer_kind": "fixture" if is_input else "invocation",
        "size": pins.REQUEST_SIZE if is_input else pins.RESULT_SIZE,
        "sha256": pins.REQUEST_SHA256 if is_input else pins.RESULT_SHA256,
        "seq": seq,
        "path": "sections/%s/%s/%s.json" % (pins.RULESET_ID, bundle, row["instance_id"]),
    }
    if is_input:
        exact["stage"] = pins.STAGE_ID
        exact["fixture_sha256"] = pins.REQUEST_SHA256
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


def admit_real_ledger(section_root, anchor_path, supplied):
    """``(seq, head)`` once every check has passed, or the first TrustRefusal.

    ``supplied`` is the optional held pair of the configuration.
    """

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
    previous_digest = None
    previous_bundle = None
    for seq in range(1, len(snapshot) + 1):
        entry = snapshot[str(seq) + ".json"]
        problem = entry_problem(entry[3], seq, previous_digest)
        bundle = entry[3].get("bundle")
        if (
            problem is None
            and bundle == pins.RESULT_BUNDLE
            and previous_bundle != pins.REQUEST_BUNDLE
        ):
            problem = "result without its request"
        if problem is not None:
            return refuse_trust("cross-mode or foreign ledger", {
                "entry": seq, "field": problem,
            })
        previous_digest = hashlib.sha256(entry[1]).hexdigest()
        previous_bundle = bundle
    return anchor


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


def candidate_problem(stored, state, before, bundle, sealed_run):
    """Every check the accepted inspector does not make. None when it passes.

    The inspector persists the anchor when it succeeds, so these come first.
    """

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
        problem = entry_problem(row, stored.seq, head, sealed_run)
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


def store_transaction(call_store, state, view, bundle, expected, pinned, sealed_run,
                      attempt, side):
    """One STORE and its trust transaction.

    ``call_store`` is deferred. It is not called until the held state has been
    verified. Returns the verified read-back bytes, an ordinary refused
    StoreOutcome with the held state intact, or TrustRefusal.
    """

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
        refused = candidate_problem(stored, state, before, bundle, sealed_run)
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
