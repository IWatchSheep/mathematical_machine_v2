"""Independent Assignment 14A boundary probes. Run with PYTHONPATH=repo root.
Only disposable fixture data; no production paths or source edits.
"""
import hashlib
from pathlib import Path
from machine_sorter.tests.test_sorter import (
    StoreAndLedger, bundle_bytes, fixture, pair, count_rules, route_rules,
    producer_rows, OTHER, load, route, assemble, decode_document, open_container,
    ledger_schema, rat,
)
from machine_sorter.tests.builders import invocation
from machine_sorter.support import WriterContext
from machine_sorter.route import PresentSource, StageContext, verify_sources

failed = []
def test(name, ok, detail):
    print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
    if not ok:
        failed.append(name)

def with_case(fn):
    case = StoreAndLedger()
    case.setUp()
    case.context.fixture_document_sha256 = hashlib.sha256(case.request).hexdigest()
    try:
        fn(case)
    finally:
        case.tearDown()

def output_direction(t):
    ctx = invocation(t.packed[2], "P01", "count", "a"*32)
    data = bundle_bytes(t.packed, "CountResult", {"value":999})
    result = t.store_input(None,context=ctx,request=data)
    files=list(Path(t.root).rglob("*.json"))
    test("S14B-01", getattr(result,"status",None)!="accepted" and not files,
         f"status={getattr(result,'status',None)}, files={len(files)}")

def assembled_substitution(t):
    inner=fixture(t.packed,"count")
    inner.fixture_document_sha256=hashlib.sha256(t.request).hexdigest()
    ctx=WriterContext("assembled",t.packed[2],contributors=(inner,))
    substituted=bundle_bytes(t.packed,"CountRequest",{"n":999})
    result=t.store_input(None,context=ctx,request=substituted)
    test("S14B-02",getattr(result,"status",None)!="accepted" and not list(Path(t.root).rglob("*.json")),
         f"status={getattr(result,'status',None)}, substituted n=999; only original n=6 is identified")

def contributor_evidence(t):
    # Positive setup uses Assignment 14A's own assembled-store contract.
    # If that contract is replaced, adapt setup to verified original sources,
    # not the tampering oracle. Do not count a skipped setup as a pass.
    ctx=WriterContext("assembled",t.packed[2],contributors=(t.context,))
    stored=t.store_input(None,context=ctx)
    assert stored.status=="accepted", "adapt setup to the corrected verified assembly interface"
    entry=decode_document(Path(t._ledger(1)).read_bytes(),ledger_schema())
    ident=entry.payload.get("instance_id")
    sibling=Path(t.root,"ledger","1.contributors.json")
    original=sibling.read_bytes()
    assert hashlib.sha256(original).hexdigest()==entry.payload.get("contributors_sha256")
    assert load("project01.io","CountRequest",ident,t.root,stored.head).status=="accepted"
    sibling.write_bytes(b"changed")
    result=load("project01.io","CountRequest",ident,t.root,stored.head)
    test("S14B-03a",result.status!="accepted" and result.document is None,
         f"changed sibling, anchored LOAD={result.status}")
    sibling.unlink()
    result=load("project01.io","CountRequest",ident,t.root,stored.head)
    test("S14B-03b",result.status!="accepted" and result.document is None,
         f"missing sibling, anchored LOAD={result.status}")

def wrong_fixture_hash(t):
    ctx=fixture(t.packed,"count")
    ctx.fixture_document_sha256="c"*64
    source=PresentSource("fixture-a","fixture",ctx,t.request)
    r=assemble((source,),("fixture-a",),*t.packed,StageContext("CountRequest","P01","count"))
    test("S14B-04",not getattr(r,"accepted",False) and getattr(r,"outcome",None)!="waiting",
         f"accepted={getattr(r,'accepted',False)}, outcome={getattr(r,'outcome',None)}")

def wrong_load_rules(t):
    stored=t.store_input(None)
    assert stored.status=="accepted"
    entry=decode_document(Path(t._ledger(1)).read_bytes(),ledger_schema())
    body=count_rules();body["version"]="1.0.1"
    other=pair(body)
    assert other[2]!=t.packed[2]
    r=load("project01.io","CountRequest",entry.payload.get("instance_id"),
           t.root,stored.head,*other)
    test("S14B-05",getattr(r,"status",None)!="accepted",
         f"different approved digest, same schema, status={getattr(r,'status',None)}")

def source_verification():
    packed=pair(route_rules())
    data=bundle_bytes(packed,"FitRowsResult",producer_rows())
    ctx=fixture(packed,"merge");ctx.kind="edge";ctx.edge_id="I-01";ctx.from_run=OTHER
    r=route(data,"I-01",ctx,*packed,"P03")
    c=open_container(*packed)
    doc=decode_document(data,(c.registry["FitRowsResult"],))
    assert r.outcome=="routed"
    assert verify_sources(doc,r.sources,c.index["edge_maps"],data,c,r.records)[2]
    # An ordinary non-key column happens to identify a single row here.
    ref=dict(r.sources[0])
    ref["source_key"]=({"column":"width","rat":rat(2)},)
    problems,identity,complete=verify_sources(doc,(ref,),c.index["edge_maps"],data,c,r.records)
    test("S14B-06a",not complete and bool(problems),
         f"non-primary source key: {problems,identity,complete}")
    # Fixture references must compare actual copied values, or report
    # incomplete verification when the requisite binding is unavailable.
    ref=dict(r.sources[0]);ref["origin"]="fixture";ref.pop("source_run",None)
    record=dict(r.records[0]);record["_value"]="forged"
    problems,identity,complete=verify_sources(doc,(ref,),c.index["edge_maps"],data,c,(record,))
    test("S14B-06b",not complete and bool(problems or identity),
         f"fixture copied value forged: {problems,identity,complete}")

if __name__=="__main__":
    for fn in (output_direction,assembled_substitution,contributor_evidence,wrong_fixture_hash,wrong_load_rules):
        with_case(fn)
    source_verification()
    print("Failing probes:",len(failed),", ".join(failed))
    raise SystemExit(bool(failed))
