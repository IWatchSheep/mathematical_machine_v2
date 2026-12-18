"""Section store. No overwrite, no stale-lock removal, no rollback."""

import errno
import hashlib
import os
import secrets

from machine_exchange import (
    BYTE_LIMIT,
    Document,
    Rejection,
    decode_document,
    encode_document,
    incoming,
    tagged,
)
from machine_runner.paths import (
    ABSENT,
    DIRECTORY,
    ORDINARY,
    UNKNOWN,
    file_identity,
    inspect_path,
    inside_root,
    join_relative,
    lexical_absolute,
    open_ordinary,
    parent_path,
    read_ordinary,
    walk_ancestors,
)

from machine_sorter.container import open_container
from machine_sorter.generate import registry_for
from machine_sorter.route import PresentSource, StageContext, assemble
from machine_sorter.schemas import (
    CONTRIBUTORS_ID,
    CONTRIBUTORS_VERSION,
    LEDGER_ID,
    LEDGER_VERSION,
    contributor_schema,
    ledger_schema,
    tagged_schema,
)
from machine_sorter.sort import (
    encode_tagged,
    payload_bytes,
    sort_tagged,
    tag_payload,
)
from machine_sorter.support import (
    RejectionRow,
    WriterContext,
    freeze,
    rejection_csv,
    rows_of,
)

TRUNCATION = (
    "an unanchored chain cannot show that its final entries were removed"
)


class StoreOutcome:
    __slots__ = (
        "status", "scope", "publication", "seq", "sha256", "size", "head",
        "rejections", "csv_bytes", "document", "truncation",
    )

    def __init__(self, status, scope="", publication=None, seq=None,
                 sha256="", size=None, head="", rejections=(), csv_bytes=b"",
                 document=None, truncation=""):
        self.status = status
        self.scope = scope
        self.publication = publication
        self.seq = seq
        self.sha256 = sha256
        self.size = size
        self.head = head
        self.rejections = rejections
        self.csv_bytes = csv_bytes
        self.document = document
        self.truncation = truncation


def store_output(runner, result, offered_bytes, expected_invocation,
                 section_root, rule_bytes, architecture_bytes,
                 rules_sha256, architecture_sha256):
    container = open_container(
        rule_bytes, architecture_bytes, rules_sha256, architecture_sha256,
    )
    if not _ready(container):
        return container
    context = WriterContext(
        "invocation", rules_sha256,
        component=expected_invocation.component,
        command=expected_invocation.command,
        run_id=expected_invocation.run_id,
    )
    if (
        result.component != expected_invocation.component
        or result.command != expected_invocation.command
        or result.run_id != expected_invocation.run_id
        or not _output_writer(container, context)
    ):
        return _simple("unauthorized-writer")
    bundle = _result_bundle(container, context.command)
    section = None if bundle is None else container.index["sections"].get(bundle)
    if section is None or section["role"] != "output":
        return _simple("unauthorized-writer")
    compared = _output_normalization(
        offered_bytes, container, bundle, context,
    )
    if compared is not None:
        return compared
    if hashlib.sha256(offered_bytes).hexdigest() != result.output_sha256:
        publication = runner.publish(
            result, offered_bytes, _unused_destination(section_root),
            expected_invocation,
        )
        return StoreOutcome("publication", publication=publication)
    return _commit(
        section_root, container, bundle, expected_invocation.run_id,
        offered_bytes, context, runner=runner, result=result,
        expected_invocation=expected_invocation,
    )


def store_input(fixture_or_edge_bytes, source_context, offered_bytes,
                section_root, rule_bytes, architecture_bytes,
                rules_sha256, architecture_sha256, derived=None,
                contributions=None):
    """Input STORE. The section role is input. The request is rederived.

    ``contributions`` supplies the original ``(WriterContext, bytes)``
    pairs, or ``PresentSource`` values, when an assembled section has
    more than one contributor. When it is omitted and there is one
    contributor, ``fixture_or_edge_bytes`` is that contributor's bytes.
    A fixture request is derived by SORT. An edge request is derived by
    ASSEMBLE of the producer bytes, and the stored writer remains that
    edge context. The parameter names the verified inputs the frozen
    procedure already requires. It does not accept a substituted request
    in their place.
    """

    container = open_container(
        rule_bytes, architecture_bytes, rules_sha256, architecture_sha256,
    )
    if not _ready(container):
        return container
    # The caller does not supply the request. §17.6 derives it.
    # Direction is judged before that derivation. N-5.
    del derived
    section = _input_section(source_context, container)
    if section is None:
        return _simple("unauthorized-writer")
    bundle = section["bundle"]
    context = source_context
    fixture_sha = ""
    if source_context.kind == "assembled":
        derived_outcome = _assemble_input(
            source_context, fixture_or_edge_bytes, contributions,
            container, section, rule_bytes, architecture_bytes,
            rules_sha256, architecture_sha256,
        )
        if type(derived_outcome) is tuple:
            derived_outcome, context = derived_outcome
        if not getattr(derived_outcome, "accepted", False):
            return derived_outcome
        request_bytes = derived_outcome.document_bytes
    elif source_context.kind == "edge":
        # N-1. The producer bytes are routed. A destination document
        # supplied in their place is not sorted as the request.
        derived_outcome = _derive_edge_input(
            source_context, fixture_or_edge_bytes, section,
            rule_bytes, architecture_bytes, rules_sha256, architecture_sha256,
        )
        if not getattr(derived_outcome, "accepted", False):
            return derived_outcome
        request_bytes = derived_outcome.document_bytes
    else:
        if type(fixture_or_edge_bytes) is not bytes:
            return _simple("not-accepted")
        fixture_sha = hashlib.sha256(fixture_or_edge_bytes).hexdigest()
        if source_context.fixture_document_sha256 != fixture_sha:
            return _simple("not-accepted")
        derived_outcome = _derive_request(
            fixture_or_edge_bytes, source_context, container, bundle,
        )
        if not getattr(derived_outcome, "accepted", False):
            return derived_outcome
        request_bytes = derived_outcome.document_bytes
    registry = registry_for(container.registry, bundle)
    if offered_bytes is not None:
        offered_payload = payload_bytes(offered_bytes, registry)
        derived_payload = payload_bytes(request_bytes, registry)
        if offered_payload is None or derived_payload is None or offered_payload != derived_payload:
            return _simple("normalization-mismatch", scope="payload")
        if offered_bytes != request_bytes:
            return _simple("normalization-mismatch", scope="document")
    instance_id = "in-" + secrets.token_hex(16)
    return _commit(
        section_root, container, bundle, instance_id, request_bytes,
        context, fixture_sha=fixture_sha,
    )


def _derive_edge_input(context, data, section, rule_bytes, architecture_bytes,
                       rules_sha, arch_sha):
    """ASSEMBLE one authorized edge. The stored context stays that edge."""

    if type(data) is not bytes or not context.edge_id:
        return _simple("not-accepted")
    source = PresentSource(
        context.edge_id, "edge", context, data, edge_id=context.edge_id,
    )
    stage = StageContext(section["bundle"], section["owner"], section["command"])
    return assemble(
        (source,), (context.edge_id,), rule_bytes, architecture_bytes,
        rules_sha, arch_sha, stage,
    )


def _derive_request(data, context, container, bundle):
    """SORT the verified fixture bytes. The request is that result."""

    registry = registry_for(container.registry, bundle)
    document = decode_document(data, registry)
    if type(document) is Document:
        records, sources = tag_payload(document, container, bundle)
        encoded = encode_tagged(container, bundle, records, sources)
        if type(encoded) is not bytes:
            return encoded
        tagged_document = decode_document(encoded, tagged_schema())
        if type(tagged_document) is not Document:
            return tagged_document
        return sort_tagged(freeze(tagged_document.payload), context, container)
    tagged_document = decode_document(data, tagged_schema())
    if type(tagged_document) is not Document:
        return document
    return sort_tagged(freeze(tagged_document.payload), context, container)


def _input_section(context, container):
    """The input section this writer may fill. Output kinds are refused."""

    if type(context) is not WriterContext:
        return None
    if context.kind not in {"fixture", "edge", "assembled"}:
        return None
    if context.ruleset_sha256 != container.rules_sha256:
        return None
    command = context.command
    if context.kind == "assembled":
        if not context.contributors:
            return None
        commands = []
        for item in context.contributors:
            if type(item) is not WriterContext or item.kind not in {"fixture", "edge"}:
                return None
            if not item.command:
                return None
            commands.append(item.command)
        if len(set(commands)) != 1:
            return None
        command = commands[0]
    elif not command:
        return None
    from machine_sorter.sort import _writer_permitted
    for section in container.index["sections"].values():
        if section["role"] != "input" or section["command"] != command:
            continue
        if _writer_permitted(context, section, container.index, container):
            return section
    return None


def _assemble_input(context, data, contributions, container, section,
                    rule_bytes, architecture_bytes, rules_sha, arch_sha):
    """Rederive the request from the contributor bytes. N-1 through N-4."""

    pairs = _bound_contributions(context, data, contributions)
    if pairs is None:
        return _simple("not-accepted")
    sources = []
    verified = []
    for index, item in enumerate(pairs, start=1):
        supplied = item if type(item) is PresentSource else None
        if supplied is not None:
            writer = supplied.context
            blob = supplied.producer_bytes
        elif type(item) is tuple and len(item) == 2:
            writer, blob = item
        else:
            return _simple("not-accepted")
        if type(writer) is not WriterContext or type(blob) is not bytes:
            return _simple("not-accepted")
        if writer.kind == "fixture":
            if hashlib.sha256(blob).hexdigest() != writer.fixture_document_sha256:
                return _simple("not-accepted")
            if supplied is None:
                ident = writer.fixture_id or ("c%d" % index)
                supplied = PresentSource(ident, "fixture", writer, blob)
        elif writer.kind == "edge" and writer.edge_id:
            if supplied is None:
                supplied = PresentSource(
                    writer.edge_id, "edge", writer, blob, edge_id=writer.edge_id,
                )
        else:
            return _simple("unauthorized-writer")
        # A supplied source keeps its own kind. ASSEMBLE refuses a
        # mismatch. This path does not relabel it.
        sources.append(supplied)
        verified.append(writer)
    stage = StageContext(section["bundle"], section["owner"], section["command"])
    required = tuple(source.contributor_id for source in sources)
    outcome = assemble(
        tuple(sources), required, rule_bytes, architecture_bytes,
        rules_sha, arch_sha, stage,
    )
    if not getattr(outcome, "accepted", False):
        return outcome
    bound = WriterContext(
        "assembled", container.rules_sha256, command=section["command"],
        contributors=tuple(verified),
    )
    return outcome, bound


def _bound_contributions(context, data, contributions):
    if contributions is not None:
        pairs = []
        for item in contributions:
            if type(item) is PresentSource:
                pairs.append(item)
            elif type(item) is tuple and len(item) == 2:
                pairs.append(item)
            else:
                return None
        if len(pairs) != len(context.contributors):
            return None
        for got, expected in zip(pairs, context.contributors):
            writer = got.context if type(got) is PresentSource else got[0]
            if writer is not expected and not _same_writer(writer, expected):
                return None
        return tuple(pairs)
    if len(context.contributors) == 1 and type(data) is bytes:
        return ((context.contributors[0], data),)
    return None


def _same_writer(left, right):
    if type(left) is not WriterContext or type(right) is not WriterContext:
        return False
    return (
        left.kind == right.kind
        and left.ruleset_sha256 == right.ruleset_sha256
        and left.command == right.command
        and left.component == right.component
        and left.edge_id == right.edge_id
        and left.fixture_id == right.fixture_id
        and left.fixture_document_sha256 == right.fixture_document_sha256
        and left.from_run == right.from_run
    )


def _bundle_of(context, container):
    if context.kind == "invocation":
        command = container.index["commands"].get(context.command)
        if command is not None:
            return command["result_bundle"]
    for section in container.index["sections"].values():
        if section["role"] == "input" and section["command"] == context.command:
            return section["bundle"]
    for section in container.index["sections"].values():
        if section["role"] == "input":
            return section["bundle"]
    return next(iter(container.index["sections"]))


def _output_writer(container, context):
    from machine_sorter.sort import _writer_permitted
    command = container.index["commands"].get(context.command)
    if command is None:
        return False
    section = container.index["sections"].get(command["result_bundle"])
    return section is not None and _writer_permitted(
        context, section, container.index, container,
    )


def _result_bundle(container, command):
    row = container.index["commands"].get(command)
    if row is None:
        return None
    return row["result_bundle"]


def _output_normalization(offered_bytes, container, bundle, context):
    registry = registry_for(container.registry, bundle)
    document = decode_document(offered_bytes, registry)
    if type(document) is not Document:
        return document
    records, sources = tag_payload(document, container, bundle)
    encoded = encode_tagged(container, bundle, records, sources)
    if type(encoded) is not bytes:
        return encoded
    tagged_document = decode_document(encoded, tagged_schema())
    if type(tagged_document) is not Document:
        return tagged_document
    outcome = sort_tagged(freeze(tagged_document.payload), context, container)
    if not outcome.accepted:
        return outcome
    if payload_bytes(offered_bytes, registry) != payload_bytes(outcome.document_bytes, registry):
        return _simple("normalization-mismatch", scope="payload")
    return None


def _unused_destination(section_root):
    return section_root + "/ledger/refused-" + secrets.token_hex(8) + ".json"


def _store_preflight(section_root, final, staging):
    """Refuse before create. A missing suffix under a real directory may be created later."""

    paths = (
        section_root,
        section_root + "/sections",
        section_root + "/ledger",
        section_root + "/ledger/.lock",
        final.rsplit("/", 1)[0],
        final,
    )
    if staging is not None:
        paths = paths + (staging.rsplit("/", 1)[0], staging)
    for path in paths:
        finding = _path_finding(path)
        if finding is not None:
            return finding
    return None


def _path_finding(path):
    """Runner classification of one lexical path. Missing suffixes are allowed."""

    if lexical_absolute(path) is None:
        return "unsafe-path"
    current = path
    while current is not None:
        if not os.path.lexists(_os(current)):
            parent = parent_path(current)
            if parent is None or parent == current:
                return "unsafe-path"
            current = parent
            continue
        kind = inspect_path(_os(current))
        if kind == "link-entry":
            return "link-entry"
        if kind == "special-file":
            return "special-file"
        if kind == DIRECTORY:
            probe = current + "/keep"
            if lexical_absolute(probe) is None:
                return "unsafe-path"
            return walk_ancestors(probe)
        if current == path and kind == ORDINARY:
            return walk_ancestors(path)
        if kind == "hard-link":
            return "hard-link"
        return "unsafe-path"
    return "unsafe-path"


def _ensure_real_directory(path):
    """Create a missing directory suffix. An existing link is not followed."""

    finding = _path_finding(path)
    if finding is not None:
        return finding
    if os.path.lexists(_os(path)):
        kind = inspect_path(_os(path))
        if kind == DIRECTORY:
            return None
        if kind in {"link-entry", "hard-link", "special-file"}:
            return kind
        return "unsafe-path"
    missing = []
    current = path
    while not os.path.lexists(_os(current)):
        missing.append(current)
        parent = parent_path(current)
        if parent is None or parent == current:
            return "unsafe-path"
        current = parent
    for directory in reversed(missing):
        parent = parent_path(directory)
        parent_kind = inspect_path(_os(parent))
        if parent_kind != DIRECTORY:
            return "link-entry" if parent_kind == "link-entry" else "unsafe-path"
        try:
            os.mkdir(_os(directory))
        except FileExistsError:
            pass
        except OSError:
            return "store-unsupported"
        kind = inspect_path(_os(directory))
        if kind != DIRECTORY:
            if kind in {"link-entry", "hard-link", "special-file"}:
                return kind
            return "unsafe-path"
    return None


def _commit(section_root, container, bundle, instance_id, payload_bytes_value,
            context, runner=None, result=None, expected_invocation=None,
            fixture_sha=""):
    if lexical_absolute(section_root) is None:
        return _simple("unsafe-path")
    relative = "sections/" + container.index["ruleset_id"] + "/" + bundle + "/" + instance_id + ".json"
    final = join_relative(section_root, relative)
    if final is None or not inside_root(final, section_root):
        return _simple("unsafe-path")
    staging = None
    if runner is not None:
        staging = join_relative(
            section_root,
            "sections/" + container.index["ruleset_id"] + "/" + bundle
            + "/." + secrets.token_hex(8) + ".staging",
        )
        if staging is None or not inside_root(staging, section_root):
            return _simple("unsafe-path")
    # ED-10. Refuse a link or an unsafe ancestor before any directory,
    # lock, temporary, hard link, or entry is created.
    finding = _store_preflight(section_root, final, staging)
    if finding is not None:
        return _simple(finding)
    lock = _acquire(section_root)
    if type(lock) is str:
        return _simple(lock)
    if lock is None:
        return _simple("ledger-busy")
    release = True
    try:
        if os.path.lexists(_os(final)):
            return _simple("section-exists")
        snapshot = verify_ledger_snapshot(section_root)
        if snapshot is None:
            return _simple("ledger-mismatch")
        if type(snapshot) is str:
            return _simple(snapshot)
        # ED-24. An identity already in the snapshot is not a new section,
        # even when the final file has been removed.
        if _find_instance(
            snapshot, container.index["ruleset_id"], bundle, instance_id,
        ) is not None:
            return _simple("section-exists")
        parent = final.rsplit("/", 1)[0]
        made = _ensure_real_directory(parent)
        if made is not None:
            return _simple(made)
        stored = payload_bytes_value
        if runner is not None:
            publication = runner.publish(
                result, payload_bytes_value, staging, expected_invocation,
            )
            if not publication.accepted:
                _remove(_os(staging))
                return StoreOutcome("publication", publication=publication)
            kind, body = read_ordinary(staging, BYTE_LIMIT)
            if kind != ORDINARY or hashlib.sha256(body).hexdigest() != result.output_sha256:
                _remove(_os(staging))
                return _simple("not-accepted")
            stored = body
            linked = _link(_os(staging), _os(final))
            _remove(_os(staging))
            if linked is not None:
                return _simple(linked)
        else:
            temporary = final + ".tmp-" + secrets.token_hex(8)
            _write_fsync(_os(temporary), stored)
            linked = _link(_os(temporary), _os(final))
            _remove(_os(temporary))
            if linked is not None:
                return _simple(linked)
        if os.stat(_os(final)).st_nlink != 1:
            return _simple("hard-link")
        kind, body = read_ordinary(final, BYTE_LIMIT)
        if kind != ORDINARY or body != stored:
            return _simple("not-accepted")
        built = _entry_bytes(
            container, bundle, instance_id, relative, body, context, snapshot,
            fixture_sha=fixture_sha,
        )
        if built is None:
            return _simple("not-accepted")
        entry_bytes, sibling = built
        if type(entry_bytes) is not bytes:
            return _simple("not-accepted")
        appended = append_entry(section_root, entry_bytes, snapshot, sibling)
        if appended is None:
            return _simple("not-accepted")
        if type(appended) is str:
            return _simple(appended)
        return StoreOutcome(
            "accepted", seq=appended[0], sha256=hashlib.sha256(body).hexdigest(),
            size=len(body), head=appended[1],
        )
    except Exception:
        release = False
        raise
    finally:
        if release:
            _release(lock)


def load(ruleset_id, bundle, instance_id, section_root, trusted_head=None,
         rule_bytes=None, architecture_bytes=None, rules_sha256=None,
         architecture_sha256=None):
    if lexical_absolute(section_root) is None:
        return _simple("unsafe-path")
    lock_path = section_root + "/ledger/.lock"
    if os.path.lexists(_os(lock_path)):
        return _simple("ledger-busy")
    snapshot = verify_ledger_snapshot(section_root)
    if snapshot is None:
        return _simple("ledger-mismatch")
    if type(snapshot) is str:
        return _simple(snapshot)
    if not snapshot:
        if trusted_head is not None:
            return _simple("ledger-mismatch")
        return _simple("section-unrecorded")
    head_name = max(snapshot, key=lambda name: int(name[:-5]))
    head_bytes = snapshot[head_name][1]
    head_digest = hashlib.sha256(head_bytes).hexdigest()
    if trusted_head is not None and trusted_head != head_digest:
        return _simple("ledger-mismatch")
    entry = _find_instance(snapshot, ruleset_id, bundle, instance_id)
    if entry is None:
        return _simple("section-unrecorded")
    relative = entry["path"]
    path = join_relative(section_root, relative)
    if path is None:
        return _simple("unsafe-path")
    kind = open_ordinary(path)
    if kind != ORDINARY:
        return _simple(kind if kind != ABSENT else "section-unrecorded")
    if os.stat(_os(path)).st_nlink != 1:
        return _simple("hard-link")
    read_kind, body = read_ordinary(path, BYTE_LIMIT)
    if read_kind != ORDINARY:
        return _simple(read_kind)
    if (
        hashlib.sha256(body).hexdigest() != entry["sha256"]
        or len(body) != entry["size"]
    ):
        return _simple("section-modified")
    document = body
    if rule_bytes is not None:
        container = open_container(
            rule_bytes, architecture_bytes, rules_sha256, architecture_sha256,
        )
        if not _ready(container):
            return container
        if not _entry_matches_container(entry, container, bundle):
            return _simple("not-accepted")
        registry = registry_for(container.registry, bundle)
        decoded = decode_document(body, registry)
        if type(decoded) is not Document:
            return decoded
        document = decoded
    if trusted_head is None:
        return StoreOutcome(
            "chain-intact-unanchored", document=document, head=head_digest,
            truncation=TRUNCATION,
        )
    return StoreOutcome("accepted", document=document, head=head_digest)


def verify_ledger_snapshot(section_root):
    first = _capture(section_root)
    second = _capture(section_root)
    if first is None or second is None or first != second:
        return None
    found, siblings = first
    entries = {}
    previous = None
    expected = 1
    seen = set()
    for name in sorted(found, key=lambda item: int(item[:-5])):
        kind, data, ident = found[name]
        if ident is UNKNOWN or ident is None:
            return None
        if kind != ORDINARY:
            return kind
        if os.stat(_os(section_root + "/ledger/" + name)).st_nlink != 1:
            return "hard-link"
        decoded = decode_document(data, ledger_schema())
        if type(decoded) is not Document:
            return None
        if decoded.canonical != data:
            return None
        seq = decoded.payload.get("seq")
        if name != str(seq) + ".json" or seq != expected:
            return None
        previous_digest = None
        try:
            previous_digest = decoded.payload.get("previous_entry_sha256")
        except KeyError:
            previous_digest = None
        if seq == 1 and previous_digest is not None:
            return None
        if seq > 1:
            if previous is None or previous_digest != hashlib.sha256(previous).hexdigest():
                return None
        identity = (
            decoded.payload.get("ruleset_id"),
            decoded.payload.get("bundle"),
            decoded.payload.get("instance_id"),
        )
        if identity in seen:
            return None
        seen.add(identity)
        path = decoded.payload.get("path")
        expected_path = (
            "sections/" + identity[0] + "/" + identity[1] + "/" + identity[2] + ".json"
        )
        if path != expected_path:
            return None
        sibling_status = _contributor_evidence(
            section_root, siblings, seq, decoded.payload,
        )
        if sibling_status is None:
            return None
        if sibling_status is not False:
            return sibling_status
        entries[name] = (kind, data, ident, freeze(decoded.payload))
        previous = data
        expected += 1
    return {name: entries[name] for name in entries}


def _entry_matches_container(entry, container, bundle):
    """The ledger row belongs to this approved container. Schema compatibility is not identity."""

    section = container.index["sections"].get(bundle)
    if section is None or section.get("bundle") != bundle:
        return False
    if entry.get("ruleset_id") != container.index["ruleset_id"]:
        return False
    if entry.get("ruleset_sha256") != container.rules_sha256:
        return False
    if entry.get("bundle") != bundle:
        return False
    if entry.get("command") != section["command"]:
        return False
    if entry.get("component") != section["owner"]:
        return False
    if container.index.get("schema") in (None, ""):
        return False
    kind = entry.get("writer_kind")
    if section["role"] == "output":
        return kind == "invocation"
    if section["role"] == "input":
        return kind in {"fixture", "edge", "assembled"}
    return False


def _contributor_evidence(section_root, siblings, seq, payload):
    """A committed contributors_sha256 is evidence. A damaged sibling is not accepted."""

    try:
        digest = payload.get("contributors_sha256")
    except KeyError:
        digest = None
    if digest is None:
        return False
    sibling_name = str(seq) + ".contributors.json"
    found = siblings.get(sibling_name)
    if found is None:
        return None
    kind, data, ident = found
    if ident is UNKNOWN or ident is None:
        return None
    if kind != ORDINARY:
        return kind
    path = section_root + "/ledger/" + sibling_name
    if os.stat(_os(path)).st_nlink != 1:
        return "hard-link"
    if hashlib.sha256(data).hexdigest() != digest:
        return None
    decoded = decode_document(data, contributor_schema())
    if type(decoded) is not Document or decoded.canonical != data:
        return None
    rows = rows_of(decoded.payload, "contributors")
    if not rows:
        return None
    for index, row in enumerate(rows, start=1):
        if row.get("contributor_index") != index or row.get("seq") != seq:
            return None
        if row.get("kind") not in {"fixture", "edge"}:
            return None
    return False


def _capture(section_root):
    ledger = section_root + "/ledger"
    if not os.path.lexists(_os(ledger)):
        return {}, {}
    if open_ordinary(ledger) not in {ABSENT} and not os.path.isdir(_os(ledger)):
        return None
    found = {}
    siblings = {}
    try:
        names = os.listdir(_os(ledger))
    except OSError:
        return None
    for name in names:
        path = ledger + "/" + name
        if _canonical_entry_name(name):
            target = found
        elif _contributor_name(name):
            target = siblings
        else:
            continue
        kind = open_ordinary(path)
        ident = file_identity(path)
        data = b""
        if kind == ORDINARY:
            kind, data = read_ordinary(path, BYTE_LIMIT)
        target[name] = (kind, data, ident)
    return found, siblings


def _contributor_name(name):
    marker = ".contributors.json"
    if not name.endswith(marker):
        return False
    return _canonical_entry_name(name[:-len(marker)] + ".json")


def _canonical_entry_name(name):
    if not name.endswith(".json"):
        return False
    stem = name[:-5]
    if not stem.isdigit():
        return False
    if len(stem) > 1 and stem.startswith("0"):
        return False
    return int(stem) >= 1


def _find_instance(snapshot, ruleset_id, bundle, instance_id):
    for value in snapshot.values():
        payload = value[3]
        if (
            payload.get("ruleset_id") == ruleset_id
            and payload.get("bundle") == bundle
            and payload.get("instance_id") == instance_id
        ):
            return payload
    return None


def append_entry(section_root, entry_bytes, snapshot, sibling=None):
    seq = 1 if not snapshot else max(int(name[:-5]) for name in snapshot) + 1
    sibling_name = None
    if sibling is not None:
        # Not a canonical entry name. _capture ignores this sibling.
        sibling_name = section_root + "/ledger/" + str(seq) + ".contributors.json"
        placed = _place_file(section_root, sibling_name, sibling)
        if placed is not None:
            return placed
    name = section_root + "/ledger/" + str(seq) + ".json"
    placed = _place_file(section_root, name, entry_bytes)
    if placed is not None:
        if sibling_name is not None:
            _remove(_os(sibling_name))
        return placed
    return seq, hashlib.sha256(entry_bytes).hexdigest()


def _place_file(section_root, name, data):
    temporary = section_root + "/ledger/." + secrets.token_hex(8) + ".entry"
    _write_fsync(_os(temporary), data)
    kind, body = read_ordinary(temporary, BYTE_LIMIT)
    if kind != ORDINARY or body != data:
        _remove(_os(temporary))
        return "not-accepted"
    linked = _link(_os(temporary), _os(name))
    _remove(_os(temporary))
    if linked is not None:
        return linked
    if os.stat(_os(name)).st_nlink != 1:
        return "not-accepted"
    kind, body = read_ordinary(name, BYTE_LIMIT)
    if kind != ORDINARY or body != data:
        return "not-accepted"
    return None


def _entry_bytes(container, bundle, instance_id, relative, body, context, snapshot,
                 fixture_sha=""):
    seq = 1 if not snapshot else max(int(name[:-5]) for name in snapshot) + 1
    section = container.index["sections"][bundle]
    fields = {
        "bundle": bundle,
        "command": section["command"],
        "component": section["owner"],
        "instance_id": instance_id,
        "path": relative,
        "ruleset_id": container.index["ruleset_id"],
        "ruleset_sha256": container.rules_sha256,
        "seq": seq,
        "sha256": hashlib.sha256(body).hexdigest(),
        "size": len(body),
        "writer_kind": context.kind if context.kind != "assembled" else "assembled",
    }
    if context.kind == "invocation" and context.run_id:
        fields["run_id"] = context.run_id
    if seq > 1:
        head_name = str(seq - 1) + ".json"
        fields["previous_entry_sha256"] = hashlib.sha256(snapshot[head_name][1]).hexdigest()
    sibling = None
    if context.kind == "assembled" and context.contributors:
        digest, sibling = _contributors(context, seq)
        if type(sibling) is not bytes:
            return None
        fields["contributors_sha256"] = digest
    if fixture_sha:
        fields["fixture_sha256"] = fixture_sha
    if context.to_stage:
        fields["stage"] = context.to_stage
    spelled = encode_document(incoming(
        LEDGER_ID, LEDGER_VERSION, tagged("SectionRecord", fields),
    ), ledger_schema())
    if type(spelled) is not bytes:
        return None
    return spelled, sibling


def _contributors(context, seq):
    rows = []
    index = 1
    for item in context.contributors:
        body = {
            "contributor_index": index,
            "kind": "edge" if item.kind == "edge" else "fixture",
            "seq": seq,
        }
        if item.edge_id:
            body["edge_id"] = item.edge_id
        if item.from_run:
            body["from_run"] = item.from_run
        if item.to_stage:
            body["to_stage"] = item.to_stage
        if item.fixture_id:
            body["fixture_id"] = item.fixture_id
        rows.append(tagged("Contributor", body))
        index += 1
    spelled = encode_document(incoming(
        CONTRIBUTORS_ID, CONTRIBUTORS_VERSION,
        tagged("ContributorList", {"contributors": tuple(rows)}),
    ), contributor_schema())
    if type(spelled) is not bytes:
        return "", None
    return hashlib.sha256(spelled).hexdigest(), spelled


def _acquire(section_root):
    ledger = section_root + "/ledger"
    made = _ensure_real_directory(ledger)
    if made is not None:
        return made
    path = ledger + "/.lock"
    flags = os.O_CREAT | os.O_EXCL | os.O_RDWR
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    try:
        fd = os.open(_os(path), flags)
    except FileExistsError:
        return None
    except OSError as exc:
        if exc.errno == errno.EEXIST or getattr(exc, "winerror", None) in {80, 183}:
            return None
        raise
    return fd, path


def _release(lock):
    fd, path = lock
    os.close(fd)
    _remove(_os(path))


def _link(source, destination):
    try:
        os.link(source, destination)
    except FileExistsError:
        return "section-exists"
    except OSError as exc:
        if exc.errno == errno.EEXIST or getattr(exc, "winerror", None) == 183:
            return "section-exists"
        return "store-unsupported"
    return None


def _write_fsync(path, data):
    flags = os.O_CREAT | os.O_EXCL | os.O_RDWR
    if hasattr(os, "O_BINARY"):
        flags |= os.O_BINARY
    fd = os.open(path, flags)
    try:
        os.write(fd, data)
        os.fsync(fd)
    finally:
        os.close(fd)


def _remove(path):
    try:
        os.remove(path)
    except OSError:
        return


def _os(path):
    return path


def _ready(container):
    return type(container).__name__ == "Container"


def _simple(status, scope=""):
    row = RejectionRow(status, reason=scope)
    return StoreOutcome(status, scope=scope, rejections=(row,), csv_bytes=rejection_csv((row,)))
