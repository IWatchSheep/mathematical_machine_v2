"""Independent ASCII witness verification, not production exchange code.
Usage: python witness_check.py path/to/CHATGPT_REVIEW.zip
Checks only six positive canonical documents and six explicit token positions.
"""
import hashlib
import json
import re
import sys
import zipfile

def sample(**values):
    return {"type": "Sample", **values}

def envelope(payload, schema="witness-sample.io", **extra):
    return {"schema_version": "1.0.0", "schema": schema,
            "format": "machine_exchange", "format_version": "1.0.0",
            "payload": payload, **extra}

def canonical(obj):
    # The six witnesses contain no characters requiring C0 or Unicode escape choices.
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")

w0 = envelope(sample(n=0, q="0"))
w1 = envelope(sample(n=2, q="3/2"))
w1hash = hashlib.sha256(canonical(w1)).hexdigest()
witnesses = [w0, w1,
    envelope(sample(n=2, q="-5/4", flag=False, label="row-a")),
    envelope(sample(n=2, q="3/2"), provenance={
        "producer": {"component": "witness", "interface_version": "1.0.0", "artifact_version": "1.0.0"},
        "inputs": [{"name": "input.json", "sha256": w1hash}]}),
    envelope({"type": "Bundle", "rows": [sample(n=1, q="0"), sample(n=2, q="3/2")]}, "witness-bundle.io"),
    envelope(sample(n=2, q="0", width="1/2", offset="3/2"))]
with zipfile.ZipFile(sys.argv[1]) as archive:
    text = archive.read("machine_exchange/design/EXPECTED_RESULTS.md").decode("utf-8").replace("\r\n", "\n")
section = text.split("## 2. Canonical documents", 1)[1].split("## 3.", 1)[0]
expected = re.findall(r"^\{.*\}$", section, re.M)
rows = re.findall(r"\| (\d+) \| `([a-f0-9]{64})` \|", section)
assert len(expected) == len(rows) == len(witnesses) == 6
for i, (obj, reference, (length, digest)) in enumerate(zip(witnesses, expected, rows), 1):
    b = canonical(obj)
    assert b == reference.encode("utf-8")
    assert len(b) == int(length)
    assert hashlib.sha256(b).hexdigest() == digest
    assert canonical(json.loads(b)) == b
    print(f"witness {i}: {len(b)} bytes {digest}")
rejections = text.split("## 5. Rejections", 1)[1]
lines = re.findall(r"^\{.*\}$", rejections, re.M)
for line, token, column, last in zip(lines[:6], ['"n":1.0','"n"','"6/4"','true','null','"extra"'], [70,72,76,70,73,66], [False,True,False,False,False,False]):
    pos = (line.rindex(token) if last else line.index(token)) + 1
    if token == '"n":1.0': pos += len('"n":')
    assert pos == column, (token, pos, column)
print("6/6 canonical witnesses and 6/6 explicit token positions match")
