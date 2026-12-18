"""Independent Assignment 14B direct-edge probes. Run with PYTHONPATH=repo root."""
from pathlib import Path
import hashlib
import tempfile
from machine_sorter import store
from machine_sorter.tests.test_sorter import (
    pair, route_rules, bundle_bytes, producer_rows, fixture, OTHER,
)
from machine_sorter.route import PresentSource, StageContext, assemble

failed=[]
def check(name, condition, detail):
    print(f"{'PASS' if condition else 'FAIL'} {name}: {detail}")
    if not condition:
        failed.append(name)

def main():
    p=pair(route_rules())
    data=bundle_bytes(p,"FitRowsResult",producer_rows())
    c=fixture(p,"merge")
    c.kind="edge"
    c.edge_id="I-01"
    c.from_run=OTHER
    fake=bundle_bytes(p,"MergeRequest",{"lattice_a":"substituted"})
    assert type(fake) is bytes
    stage=StageContext("MergeRequest","P03","merge")
    actual=assemble((PresentSource("I-01","edge",c,data,edge_id="I-01"),),
                    ("I-01",),*p,stage)
    assert actual.accepted, actual.csv_bytes

    def direct(root, supplied, offered=None):
        return store("input",fixture_or_edge_bytes=supplied,source_context=c,
                     offered_bytes=offered,section_root=root,rule_bytes=p[0],
                     architecture_bytes=p[1],rules_sha256=p[2],architecture_sha256=p[3])

    with tempfile.TemporaryDirectory() as root:
        r=direct(root,fake)
        files=list(Path(root).rglob("*.json"))
        check("S14C-01a",getattr(r,"status",None)!="accepted" and not files,
              f"substituted destination bytes: status={getattr(r,'status',None)}, files={len(files)}")
    with tempfile.TemporaryDirectory() as root:
        r=direct(root,data)
        files=list(Path(root,"sections").rglob("*.json"))
        check("S14C-01b",getattr(r,"status",None)=="accepted" and len(files)==1
              and files[0].read_bytes()==actual.document_bytes,
              f"actual producer bytes: result={type(r).__name__}, status={getattr(r,'status',None)}, sections={len(files)}")
    c.fixture_document_sha256=hashlib.sha256(fake).hexdigest()
    r=assemble((PresentSource("I-01","fixture",c,fake),),("I-01",),*p,stage)
    check("S14C-02a",not getattr(r,"accepted",False),
          f"edge context disguised as fixture: accepted={getattr(r,'accepted',False)}")
    r=assemble((PresentSource("I-01","bogus",c,fake),),("I-01",),*p,stage)
    check("S14C-02b",not getattr(r,"accepted",False),
          f"unknown contribution kind: accepted={getattr(r,'accepted',False)}")
    print("Failing probes:",len(failed),", ".join(failed))
    return bool(failed)

if __name__=="__main__":
    raise SystemExit(main())
