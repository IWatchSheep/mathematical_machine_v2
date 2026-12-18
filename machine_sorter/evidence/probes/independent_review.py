"""Assignment 14 independent boundary probes. Run from repository root.
All writes stay inside TemporaryDirectory fixtures. No production edits.
Print observations; exit nonzero on a reproduced defect.
"""
import hashlib
import importlib
import os
from pathlib import Path
import tempfile
from threading import Event, Thread
from unittest import mock

from machine_sorter import assemble, load, route
from machine_sorter.route import PresentSource, StageContext
from machine_sorter.support import WriterContext
from machine_sorter.tests.test_sorter import (
    StoreAndLedger, fixture_context, SHA, OTHER, pair, route_rules,
    bundle_bytes, producer_rows, fixture, _token,
)

failures = []
def check(name, passed, detail):
    print(f"{'PASS' if passed else 'FAIL'} {name}: {detail}")
    if not passed:
        failures.append(name)

def run_case(fn):
    t = StoreAndLedger()
    t.setUp()
    t.context.fixture_document_sha256 = hashlib.sha256(t.request).hexdigest()
    try:
        fn(t)
    finally:
        t.tearDown()

def links(t):
    with tempfile.TemporaryDirectory() as outside:
        try:
            Path(t.root, "sections").symlink_to(outside, target_is_directory=True)
        except OSError as exc:
            print("SKIP linked-directory creation:", exc)
            return
        r = t.store_input(None)
        written = list(Path(outside).rglob("*"))
        check("S14-01", not written and r.status in ("unsafe-path", "link-entry"),
              f"status={r.status}, outside entries={len(written)}")

def assembled_writer(t):
    wrong = fixture_context(t.packed[2], "other", hashlib.sha256(t.request).hexdigest(), "stage-a")
    forged = WriterContext("assembled", t.packed[2], contributors=(wrong,))
    r = t.store_input(None, context=forged)
    status = getattr(r, "status", None)
    rejects = [x.check for x in r.rejections]
    check("S14-02", (status == "unauthorized-writer" or "unauthorized-writer" in rejects)
          and not list(Path(t.root).rglob("*.json")), f"status={status}, rows={rejects}")

def malformed_fixture(t):
    t.context.fixture_document_sha256 = hashlib.sha256(b"not JSON").hexdigest()
    bad = PresentSource("fixture-a", "fixture", t.context, b"not JSON")
    stage = StageContext("CountRequest", "P01", "count")
    for suffix, required in (("a", ("fixture-a", "fixture-b")), ("b", ("fixture-a",))):
        try:
            r = assemble((bad,), required, *t.packed, stage)
            out = getattr(r, "outcome", type(r).__name__)
            check("S14-03"+suffix, type(r).__name__ == "Rejection", f"result={out}")
        except Exception as exc:
            check("S14-03"+suffix, False, f"{type(exc).__name__}: {exc}")

def ledger_duplicate(t):
    with mock.patch("machine_sorter.store.secrets.token_hex", side_effect=_token):
        first = t.store_input(None)
        p = Path(t._section("in-"+"ab"*16))
        p.unlink()
        second = t.store_input(None)
        entries = len(list(Path(t.root, "ledger").glob("*.json")))
        check("S14-04", first.status == "accepted" and second.status != "accepted"
              and entries == 1 and not p.exists(),
              f"first={first.status}, second={second.status}, entries={entries}")

def fixture_digest(t):
    actual = hashlib.sha256(t.request).hexdigest()
    t.context.fixture_document_sha256 = SHA
    assert actual != t.context.fixture_document_sha256
    r = t.store_input(None)
    check("S14-05", getattr(r,"status",None) != "accepted" and not list(Path(t.root).rglob("*.json")),
          f"claimed={t.context.fixture_document_sha256}, actual={actual}, status={getattr(r,'status',None)}")

def load_checks(t):
    a = t.store_input(None)
    p = next(Path(t.root,"sections").rglob("*.json"))
    os.link(p, Path(t.root,"extra"))
    r = load("project01.io","CountRequest",p.stem,t.root)
    check("HARD-LINK", r.status == "hard-link", r.status)
    os.unlink(Path(t.root,"extra"))
    r = load("project01.io","CountRequest",p.stem,t.root,a.head,
             rule_bytes=b"bad",architecture_bytes=t.packed[1],
             rules_sha256=t.packed[2],architecture_sha256=t.packed[3])
    check("S14-06", getattr(r,"status",None) != "accepted",
          f"status={getattr(r,'status',None)}, document_type={type(getattr(r,'document',None)).__name__}")

def route_checks():
    p = pair(route_rules())
    data = bundle_bytes(p,"FitRowsResult",producer_rows())
    c = fixture(p,"merge")
    c.kind = "edge"
    c.edge_id = "I-01"
    c.from_run = OTHER
    r = route(data,"I-01",c,*p,"P03")
    keys = [x["column"] for x in r.sources[0]["source_key"]]
    check("S14-07a", keys == ["lattice_id"], f"source key columns={keys}")
    a = assemble((PresentSource("I-01","edge",c,data,edge_id="I-01"),),
                 ("I-01",),*p,StageContext("MergeRequest","P03","merge"))
    check("S14-07b", getattr(a,"accepted",False),
          f"accepted={getattr(a,'accepted',False)}, rows={[x.check for x in a.rejections]}")

def concurrent(t):
    s = importlib.import_module("machine_sorter.store")
    original = s.verify_ledger_snapshot
    entered, release = Event(), Event()
    results = []
    def pause(root):
        entered.set()
        if not release.wait(10):
            raise RuntimeError("test synchronization timeout")
        return original(root)
    with mock.patch.object(s,"verify_ledger_snapshot",side_effect=pause):
        th = Thread(target=lambda: results.append(t.store_input(None).status))
        th.start()
        try:
            assert entered.wait(10)
            other = t.store_input(None)
            n = len(list(Path(t.root,"sections").rglob("*.json")))
        finally:
            release.set()
            th.join(10)
    check("CONCURRENT", other.status=="ledger-busy" and n==0 and results==["accepted"],
          f"second={other.status}, final count while locked={n}, first={results}")

if __name__ == "__main__":
    for fn in (links, assembled_writer, malformed_fixture, ledger_duplicate,
               fixture_digest, load_checks, concurrent):
        run_case(fn)
    route_checks()
    print("Reproduced failing probes:", len(failures), ", ".join(failures))
    raise SystemExit(bool(failures))
