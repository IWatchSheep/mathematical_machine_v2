import hashlib, importlib, json, unittest
from machine_sorter import meta
from machine_sorter.tests.test_assignment_14d import _bodies, _mixed
from machine_sorter.tests.test_sorter import pair
from machine_sorter import tag, sort
from machine_sorter.container import read_rules
from machine_sorter.support import freeze
m=meta.meta_documents()
docs={}
for name, body in _bodies():
    p=pair(body)
    for side, d in zip(("rules","arch"),p[:2]): docs[hashlib.sha256(d).hexdigest()]=(name+"-"+side,d)
for name,d in (("mixed-rules",_mixed("MIXED_RULES.json")),("mixed-arch",_mixed("MIXED_ARCHITECTURE.json")),("meta-rules",m[0]),("meta-arch",m[1])):
    docs[hashlib.sha256(d).hexdigest()]=(name,d)
print("explicit corpus",len(docs),flush=True)
# Use the actual runtime CHECK path to collect each valid rules and architecture
# encountered in the pre-14D sorter test suite.
cm=importlib.import_module("machine_sorter.check")
ct=importlib.import_module("machine_sorter.container")
orig=cm.check_rules
def observed(r,a):
    result=orig(r,a)
    if result.passed:
        for d in (r,a):
            b=meta.canonical_rules_bytes(d.payload)
            if isinstance(b, bytes):
                h=hashlib.sha256(b).hexdigest()
                docs.setdefault(h, ("observed-"+h[:12], b))
    return result
cm.check_rules=observed
if getattr(ct,"check_rules",None) is orig: ct.check_rules=observed
suite=unittest.TestSuite()
for name in ("test_sorter","test_assignment_14a","test_assignment_14b","test_assignment_14c"):
    suite.addTests(unittest.defaultTestLoader.loadTestsFromName("machine_sorter.tests."+name))
result=unittest.TextTestRunner().run(suite)
assert result.wasSuccessful()
cm.check_rules=orig
if getattr(ct,"check_rules",None) is observed: ct.check_rules=orig
print("total distinct checked source payloads",len(docs),flush=True)
for h,(label,d) in docs.items():
    p=meta.project_rules(d); assert p.accepted,(label,p)
    b=meta.encode_projection(p.payload,*m)
    t=tag(b,*m,"MetaRuleset")
    s=sort(t,meta.meta_writer(m[2]),*m)
    assert s.accepted,(label,s)
    i=meta.invert(s.payload); assert i.accepted,(label,i)
    out=meta.canonical_rules_bytes(i.payload)
    # Compare original JSON payload structure including exact types and list order
    # using Python's independent JSON serialization, not the meta round-trip flag.
    def plain(raw):
        return json.dumps(json.loads(raw)["payload"],sort_keys=True,ensure_ascii=False,separators=(",",":"))
    assert plain(d)==plain(out),label
    print("PASS",label,h,flush=True)
print("all",len(docs),"payloads independently equal",flush=True)
