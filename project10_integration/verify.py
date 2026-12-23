"""Exclusive-root trust checks. C4. ED-10. ED-18. ED-27. Assignment 17 clarification 2.

verify_ledger_snapshot is the accepted sorter check. It is imported and not
replaced. It returns a mapping, None, or a path status string. It does not
detect an orphan section or a lock.
"""

import hashlib
import json
import os
import secrets

from machine_exchange import Document, decode_document
from machine_runner.paths import (
    ABSENT,
    DIRECTORY,
    ORDINARY,
    inspect_path,
    inside_root,
    lexical_absolute,
    read_ordinary,
    same_identity,
    walk_ancestors,
)
from machine_sorter.schemas import contributor_schema
from machine_sorter.store import StoreOutcome, load, verify_ledger_snapshot

from project10_integration.records import TrustRefusal

READ_LIMIT = 8 * 1024 * 1024
ANCHOR_TEMP_PREFIX = ".anchor-tmp-"


def _os(path):
    if os.name == "nt":
        return path.replace("/", "\\")
    return path


def refuse_trust(reason, evidence=None):
    return TrustRefusal(reason, evidence)


def _kind(path):
    try:
        if not os.path.lexists(_os(path)):
            return ABSENT
        return inspect_path(_os(path))
    except OSError:
        return "unsafe-path"


def _anchor_inside_root(anchor_path, section_root):
    """Equal root or descendant, using accepted path identity."""

    if type(anchor_path) is not str or type(section_root) is not str:
        return False
    return same_identity(anchor_path, section_root) or inside_root(
        anchor_path, section_root,
    )


def admit_anchor_location(anchor_path, section_root):
    """Independently held anchor stays outside the exclusive section tree."""

    if type(anchor_path) is not str or lexical_absolute(anchor_path) is None:
        return refuse_trust("unsafe-path", {"path": anchor_path})
    if type(section_root) is str and _anchor_inside_root(anchor_path, section_root):
        return refuse_trust("anchor inside exclusive root", {"path": anchor_path})
    ancestor = walk_ancestors(anchor_path)
    if ancestor is not None:
        return refuse_trust(ancestor, {"path": anchor_path})
    return None


def _anchor_parent(anchor_path):
    return anchor_path.rsplit("/", 1)[0]


def _anchor_leftovers(anchor_path):
    parent = _anchor_parent(anchor_path)
    if _kind(parent) != DIRECTORY:
        return None
    names = _listdir(parent)
    if names is None:
        return refuse_trust("unable to verify store", {"path": parent})
    base = anchor_path.rsplit("/", 1)[-1]
    for name in names:
        if name == base + ".tmp" or name.startswith(ANCHOR_TEMP_PREFIX):
            return refuse_trust(
                "untrusted leftover evidence", {"path": parent + "/" + name},
            )
    return None


def admit_anchor_evidence(anchor_path, section_root=None):
    """Admit location, leftovers, and any existing canonical anchor."""

    refused = admit_anchor_location(anchor_path, section_root)
    if refused is not None:
        return refused
    leftover = _anchor_leftovers(anchor_path)
    if leftover is not None:
        return leftover
    dest_kind = _kind(anchor_path)
    if dest_kind == ABSENT:
        return None
    if dest_kind != ORDINARY:
        return refuse_trust(
            dest_kind if dest_kind != DIRECTORY else "unsafe-path",
            {"path": anchor_path},
        )
    parsed = read_anchor(anchor_path)
    if parsed is None:
        return refuse_trust("malformed anchor", {"path": anchor_path})
    return None


def _admit_tree(path):
    kind = _kind(path)
    if kind == ABSENT:
        return None
    if kind != DIRECTORY:
        return refuse_trust(kind if kind != ORDINARY else "unsafe-path",
                            {"path": path})
    nested = walk_ancestors(path + "/keep")
    if nested is not None:
        return refuse_trust(nested, {"path": path})
    names = _listdir(path)
    if names is None:
        return refuse_trust("unable to verify store", {"path": path})
    for name in names:
        child = path + "/" + name
        child_kind = _kind(child)
        if child_kind == DIRECTORY:
            refused = _admit_tree(child)
            if refused is not None:
                return refused
            continue
        if child_kind != ORDINARY:
            return refuse_trust(child_kind, {"path": child})
        try:
            if os.stat(_os(child)).st_nlink != 1:
                return refuse_trust("hard-link", {"path": child})
        except OSError:
            return refuse_trust("unsafe-path", {"path": child})
    return None


def admit_section_paths(section_root):
    """Ordinary directories versus files, safe ancestors, no links, lock absence."""

    if type(section_root) is not str or lexical_absolute(section_root) is None:
        return refuse_trust("unsafe-path", {"path": section_root})
    ancestor = walk_ancestors(section_root + "/keep")
    if ancestor is not None:
        return refuse_trust(ancestor, {"path": section_root})
    root_kind = _kind(section_root)
    if root_kind == ABSENT:
        return None
    if root_kind != DIRECTORY:
        return refuse_trust(root_kind if root_kind != ORDINARY else "unsafe-path",
                            {"path": section_root})
    for relative in ("ledger", "sections"):
        path = section_root + "/" + relative
        refused = _admit_tree(path)
        if refused is not None:
            return refused
    lock = section_root + "/ledger/.lock"
    if os.path.lexists(_os(lock)):
        return refuse_trust("ledger-busy", {"path": lock})
    return None


def _listdir(path):
    try:
        return os.listdir(_os(path))
    except OSError:
        return None


def _ordinary_bytes(path):
    kind = _kind(path)
    if kind != ORDINARY:
        return kind, None
    try:
        if os.stat(_os(path)).st_nlink != 1:
            return "hard-link", None
    except OSError:
        return "unsafe-path", None
    read_kind, body = read_ordinary(path.replace("\\", "/"), READ_LIMIT)
    if read_kind != ORDINARY or body is None:
        return read_kind if read_kind != ORDINARY else "unsafe-path", None
    if len(body) > READ_LIMIT:
        return "unsafe-path", None
    return ORDINARY, body


def _walk_files(root):
    found = []
    if _kind(root) != DIRECTORY:
        return found
    stack = [root]
    while stack:
        current = stack.pop()
        names = _listdir(current)
        if names is None:
            return None
        for name in names:
            path = current + "/" + name
            kind = _kind(path)
            if kind == DIRECTORY:
                stack.append(path)
                continue
            found.append((path, kind, name))
    return found


def _snapshot_entries(snapshot):
    entries = []
    for name in sorted(snapshot, key=lambda item: int(item[:-5])):
        payload = snapshot[name][3]
        entries.append(payload)
    return entries


def _head_of(snapshot):
    if not snapshot:
        return 0, ""
    head_name = max(snapshot, key=lambda name: int(name[:-5]))
    head_bytes = snapshot[head_name][1]
    return int(head_name[:-5]), hashlib.sha256(head_bytes).hexdigest()


def enumerate_root(section_root, snapshot):
    """Refuse orphan sections, unexpected ledger files, temps, and stale evidence."""

    expected_sections = set()
    expected_ledger = set()
    entries = _snapshot_entries(snapshot) if snapshot else []
    for payload in entries:
        relative = payload.get("path")
        if type(relative) is not str:
            return refuse_trust("unable to verify store", {"entry": payload})
        expected_sections.add(section_root + "/" + relative)
        expected_ledger.add(str(payload.get("seq")) + ".json")
        digest = None
        try:
            digest = payload.get("contributors_sha256")
        except Exception:
            digest = payload.get("contributors_sha256") if hasattr(payload, "get") else None
        if digest:
            expected_ledger.add(str(payload.get("seq")) + ".contributors.json")
        path = section_root + "/" + relative
        kind, body = _ordinary_bytes(path)
        if kind != ORDINARY or body is None:
            return refuse_trust(
                kind if kind != ORDINARY else "section-unrecorded",
                {"path": path},
            )
        if (
            hashlib.sha256(body).hexdigest() != payload.get("sha256")
            or len(body) != payload.get("size")
        ):
            return refuse_trust("section-modified", {"path": path})
    sections = section_root + "/sections"
    walked = _walk_files(sections) if _kind(sections) != ABSENT else []
    if walked is None:
        return refuse_trust("unable to verify store", {"path": sections})
    for path, kind, name in walked:
        if name.startswith(".") or ".tmp-" in name or name.endswith(".staging"):
            return refuse_trust("untrusted leftover evidence", {"path": path})
        if kind != ORDINARY:
            return refuse_trust(kind, {"path": path})
        if path not in expected_sections:
            return refuse_trust("orphan or unexpected store evidence", {"path": path})
    ledger = section_root + "/ledger"
    if _kind(ledger) == DIRECTORY:
        names = _listdir(ledger)
        if names is None:
            return refuse_trust("unable to verify store", {"path": ledger})
        for name in names:
            path = ledger + "/" + name
            if name == ".lock":
                return refuse_trust("ledger-busy", {"path": path})
            if name.startswith(".") or ".tmp-" in name or name.endswith(".entry"):
                return refuse_trust("untrusted leftover evidence", {"path": path})
            kind = _kind(path)
            if kind != ORDINARY:
                return refuse_trust(kind, {"path": path})
            if name not in expected_ledger:
                return refuse_trust(
                    "orphan or unexpected store evidence", {"path": path},
                )
            try:
                if os.stat(_os(path)).st_nlink != 1:
                    return refuse_trust("hard-link", {"path": path})
            except OSError:
                return refuse_trust("unsafe-path", {"path": path})
    elif _kind(ledger) not in {ABSENT, DIRECTORY}:
        return refuse_trust(_kind(ledger), {"path": ledger})
    root_names = _listdir(section_root) if _kind(section_root) == DIRECTORY else []
    if root_names is None:
        return refuse_trust("unable to verify store", {"path": section_root})
    for name in root_names:
        if name not in {"ledger", "sections"}:
            return refuse_trust(
                "orphan or unexpected store evidence",
                {"path": section_root + "/" + name},
            )
    return None


def load_trusted_snapshot(section_root, trusted_seq, trusted_head):
    """Admit paths, check the lock, then verify the snapshot and exclusive root."""

    try:
        refused = admit_section_paths(section_root)
        if refused is not None:
            return refused
        snapshot = verify_ledger_snapshot(section_root)
        if snapshot is None:
            return refuse_trust("ledger-mismatch", {"path": section_root})
        if type(snapshot) is str:
            return refuse_trust(snapshot, {"path": section_root})
        if type(snapshot) is not dict:
            return refuse_trust("unable to verify store", {"path": section_root})
        enumerated = enumerate_root(section_root, snapshot)
        if enumerated is not None:
            return enumerated
        seq, head = _head_of(snapshot)
        genesis = trusted_seq in (0, None) and not trusted_head
        if genesis:
            if snapshot or seq:
                return refuse_trust("unexpected store", {"seq": seq, "head": head})
            return snapshot
        if seq != trusted_seq or head != trusted_head:
            return refuse_trust(
                "stale truncated or unanchored store",
                {"seq": seq, "head": head, "trusted_seq": trusted_seq,
                 "trusted_head": trusted_head},
            )
        return snapshot
    except OSError as error:
        return refuse_trust("unable to verify store", {"error": str(error)})


def _canonical_anchor(seq, head):
    return ('{"head":"%s","seq":%d}\n' % (head, seq)).encode("utf-8")


def _canonical_anchor_grammar(text):
    """Bound the independently held anchor to its canonical grammar."""

    prefix = '{"head":"'
    marker = '","seq":'
    suffix = '}\n'
    if not text.startswith(prefix) or not text.endswith(suffix):
        return False
    inner = text[len(prefix):-len(suffix)]
    if inner.count(marker) != 1:
        return False
    head, seq_text = inner.split(marker, 1)
    if '"' in head or "\\" in head:
        return False
    if not seq_text.isdigit():
        return False
    if seq_text != "0" and seq_text.startswith("0"):
        return False
    return True


def _parse_anchor_bytes(body):
    if type(body) is not bytes:
        return None
    try:
        text = body.decode("utf-8")
    except UnicodeError:
        return None
    if not text.endswith("\n") or text.count("\n") != 1:
        return None
    if not _canonical_anchor_grammar(text):
        return None
    try:
        parsed = json.loads(text)
    except (
        json.JSONDecodeError, ValueError, TypeError, OverflowError, RecursionError,
    ):
        return None
    if type(parsed) is not dict or set(parsed) != {"head", "seq"}:
        return None
    seq = parsed["seq"]
    head = parsed["head"]
    if type(seq) is not int or isinstance(seq, bool) or seq < 0:
        return None
    if type(head) is not str:
        return None
    if seq == 0:
        if head != "":
            return None
    elif len(head) != 64 or any(char not in "0123456789abcdef" for char in head):
        return None
    try:
        canonical = _canonical_anchor(seq, head)
    except (ValueError, OverflowError):
        return None
    if body != canonical:
        return None
    return seq, head


def persist_anchor(anchor_path, seq, head, section_root=None,
                   previous_seq=None, previous_head=None):
    """Independently held progress evidence. Failure is TrustRefusal."""

    refused = admit_anchor_location(anchor_path, section_root)
    if refused is not None:
        return refused
    if type(seq) is not int or isinstance(seq, bool) or seq < 0:
        return refuse_trust("anchor persistence failed", {"seq": seq})
    if type(head) is not str:
        return refuse_trust("anchor persistence failed", {"head": head})
    body = _canonical_anchor(seq, head)
    parent = anchor_path.rsplit("/", 1)[0]
    try:
        parent_kind = _kind(parent)
        if parent_kind == ABSENT:
            os.makedirs(_os(parent), exist_ok=True)
            parent_kind = _kind(parent)
        if parent_kind != DIRECTORY:
            return refuse_trust("anchor persistence failed", {"path": parent})
        dest_kind = _kind(anchor_path)
        if dest_kind not in {ABSENT, ORDINARY}:
            return refuse_trust("anchor persistence failed", {"path": anchor_path})
        leftover = _anchor_leftovers(anchor_path)
        if leftover is not None:
            return leftover
        expected_previous = None
        if previous_seq is not None or previous_head is not None:
            expected_previous = (
                0 if previous_seq in (None, 0) else previous_seq,
                previous_head or "",
            )
        if dest_kind == ORDINARY:
            current_kind, current = _ordinary_bytes(anchor_path)
            if current_kind != ORDINARY or current is None:
                return refuse_trust("anchor persistence failed", {"path": anchor_path})
            parsed = _parse_anchor_bytes(current)
            if parsed is None:
                return refuse_trust("malformed anchor", {"path": anchor_path})
            if expected_previous is None or parsed != expected_previous:
                return refuse_trust(
                    "conflicting independently held anchor",
                    {"held": parsed, "previous": expected_previous},
                )
        elif expected_previous not in {None, (0, "")}:
            return refuse_trust(
                "missing independently held anchor",
                {"previous": expected_previous},
            )
        temporary = parent + "/" + ANCHOR_TEMP_PREFIX + secrets.token_hex(8)
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
        if hasattr(os, "O_NOFOLLOW"):
            flags |= os.O_NOFOLLOW
        if hasattr(os, "O_BINARY"):
            flags |= os.O_BINARY
        fd = os.open(_os(temporary), flags, 0o644)
        try:
            view = memoryview(body)
            while view:
                wrote = os.write(fd, view)
                if wrote <= 0:
                    return refuse_trust("anchor persistence failed", {"path": temporary})
                view = view[wrote:]
            os.fsync(fd)
        finally:
            os.close(fd)
        os.replace(_os(temporary), _os(anchor_path))
        written_kind, written = _ordinary_bytes(anchor_path)
        if written_kind != ORDINARY or written != body:
            return refuse_trust("anchor persistence failed", {"path": anchor_path})
        parsed = _parse_anchor_bytes(written)
        if parsed != (seq, head):
            return refuse_trust("anchor persistence failed", {"path": anchor_path})
    except OSError as error:
        return refuse_trust("anchor persistence failed", {"error": str(error)})
    return None


def read_anchor(anchor_path):
    if not anchor_path:
        return 0, ""
    try:
        if not os.path.lexists(_os(anchor_path)):
            return 0, ""
    except OSError:
        return None
    kind, body = _ordinary_bytes(anchor_path)
    if kind != ORDINARY or body is None:
        return None
    return _parse_anchor_bytes(body)


def load_section(ruleset_id, bundle, instance_id, section_root, trusted_head,
                 rule_bytes, architecture_bytes, rules_sha256, architecture_sha256):
    refused = admit_section_paths(section_root)
    if refused is not None:
        return refused
    outcome = load(
        ruleset_id, bundle, instance_id, section_root, trusted_head,
        rule_bytes, architecture_bytes, rules_sha256, architecture_sha256,
    )
    if type(outcome) is not StoreOutcome or outcome.status != "accepted":
        status = getattr(outcome, "status", "load decode failure")
        return refuse_trust(status, {"bundle": bundle, "instance_id": instance_id})
    if outcome.head != trusted_head:
        return refuse_trust("head mismatch", {"head": outcome.head})
    if type(outcome.document) is not Document:
        return refuse_trust("load decode failure", {"bundle": bundle})
    return outcome.document.canonical


def inspect_store_outcome(stored, section_root, previous_seq, previous_head,
                          container, anchor_path, expected):
    """One trust transaction for input STORE and output STORE."""

    if isinstance(stored, BaseException) or type(stored) is not StoreOutcome:
        load_trusted_snapshot(section_root, previous_seq, previous_head)
        return refuse_trust("uncertain STORE", {"stored": type(stored).__name__})
    if stored.status == "accepted":
        return verify_append_and_readback(
            stored, section_root, previous_seq, previous_head, container,
            anchor_path, expected,
        )
    prior = load_trusted_snapshot(section_root, previous_seq, previous_head)
    if type(prior) is TrustRefusal:
        return refuse_trust("prior state not intact", {
            "store_status": stored.status, "prior": prior.reason,
        })
    return stored


def _payload_get(payload, key):
    try:
        return payload.get(key)
    except Exception:
        try:
            return payload[key]
        except Exception:
            return None


def _read_contributors(section_root, seq):
    path = section_root + "/ledger/" + str(seq) + ".contributors.json"
    kind, body = _ordinary_bytes(path)
    if kind != ORDINARY or body is None:
        return None
    decoded = decode_document(body, contributor_schema())
    if type(decoded) is not Document:
        return None
    rows = []
    payload = decoded.payload
    contributors = _payload_get(payload, "contributors") or ()
    for item in contributors:
        rows.append({
            "kind": _payload_get(item, "kind"),
            "edge_id": _payload_get(item, "edge_id") or None,
            "from_run": _payload_get(item, "from_run") or None,
            "to_stage": _payload_get(item, "to_stage") or None,
            "fixture_id": _payload_get(item, "fixture_id") or None,
        })
    return rows


def verify_append_and_readback(stored, section_root, previous_seq, previous_head,
                               container, anchor_path, expected):
    snapshot = load_trusted_snapshot(section_root, stored.seq, stored.head)
    if type(snapshot) is TrustRefusal:
        return snapshot
    if stored.seq != (previous_seq or 0) + 1:
        return refuse_trust("unexpected sequence", {"seq": stored.seq})
    name = str(stored.seq) + ".json"
    if name not in snapshot:
        return refuse_trust("head mismatch", {"seq": stored.seq})
    entry_bytes = snapshot[name][1]
    if hashlib.sha256(entry_bytes).hexdigest() != stored.head:
        return refuse_trust("head mismatch", {"seq": stored.seq})
    payload = snapshot[name][3]
    previous = _payload_get(payload, "previous_entry_sha256")
    if previous_head:
        if previous != previous_head:
            return refuse_trust("head mismatch", {"previous": previous})
    elif previous is not None:
        return refuse_trust("head mismatch", {"previous": previous})
    expected = dict(expected or {})
    if "writer_kind" not in expected and "writer" in expected:
        expected["writer_kind"] = expected["writer"]
    required = (
        "bundle", "ruleset_id", "sha256", "writer_kind",
    )
    for key in required:
        if key not in expected:
            return refuse_trust("unexpected store", {"missing": key})
    comparisons = {
        "bundle": _payload_get(payload, "bundle"),
        "ruleset_id": _payload_get(payload, "ruleset_id"),
        "sha256": _payload_get(payload, "sha256"),
        "size": _payload_get(payload, "size"),
        "writer_kind": _payload_get(payload, "writer_kind"),
        "ruleset_sha256": _payload_get(payload, "ruleset_sha256"),
        "component": _payload_get(payload, "component"),
        "command": _payload_get(payload, "command"),
        "run_id": _payload_get(payload, "run_id"),
        "fixture_sha256": _payload_get(payload, "fixture_sha256"),
        "instance_id": _payload_get(payload, "instance_id"),
    }
    for key, actual in comparisons.items():
        if key in expected and actual != expected[key]:
            return refuse_trust("unexpected store", {key: actual})
    recorded_stage = _payload_get(payload, "stage")
    if expected.get("writer_kind") == "assembled":
        if recorded_stage not in {None, expected.get("stage")}:
            return refuse_trust("unexpected store", {"stage": recorded_stage})
    elif expected.get("writer_kind") != "invocation" and "stage" in expected:
        if recorded_stage != expected["stage"]:
            return refuse_trust("unexpected store", {"stage": recorded_stage})
    if _payload_get(payload, "sha256") != stored.sha256:
        return refuse_trust("read-back mismatch", {"seq": stored.seq})
    if _payload_get(payload, "size") != stored.size:
        return refuse_trust("read-back mismatch", {"seq": stored.seq})
    if expected.get("sha256") != stored.sha256:
        return refuse_trust("unexpected store", {"sha256": stored.sha256})
    if "contributors" in expected:
        actual_rows = _read_contributors(section_root, stored.seq)
        if actual_rows is None:
            return refuse_trust("unexpected store", {"contributors": None})
        wanted = []
        for item in expected["contributors"]:
            wanted.append({
                "kind": item.get("kind"),
                "edge_id": item.get("edge_id") or None,
                "from_run": item.get("from_run") or None,
                "to_stage": item.get("to_stage") or None,
                "fixture_id": item.get("fixture_id") or None,
            })
        if actual_rows != wanted:
            return refuse_trust("unexpected store", {"contributors": actual_rows})
        if expected.get("stage"):
            for item in actual_rows:
                if item.get("to_stage") != expected.get("stage"):
                    return refuse_trust("unexpected store", {"stage": item.get("to_stage")})
    loaded = load_section(
        container.index["ruleset_id"], _payload_get(payload, "bundle"),
        _payload_get(payload, "instance_id"), section_root, stored.head,
        container.rule_bytes, container.architecture_bytes,
        container.rules_sha256, container.architecture_sha256,
    )
    if type(loaded) is TrustRefusal:
        return loaded
    if hashlib.sha256(loaded).hexdigest() != stored.sha256:
        return refuse_trust("read-back mismatch", {"seq": stored.seq})
    if hashlib.sha256(loaded).hexdigest() != expected.get("sha256"):
        return refuse_trust("unexpected store", {"sha256": expected.get("sha256")})
    persisted = persist_anchor(
        anchor_path, stored.seq, stored.head, section_root,
        previous_seq, previous_head,
    )
    if persisted is not None:
        return persisted
    return loaded, stored.seq, stored.head, payload
