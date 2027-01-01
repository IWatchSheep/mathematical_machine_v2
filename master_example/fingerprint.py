"""One fingerprint of the mathematics: every result of every fixture. README §F.8.5.

    python -m master_example.fingerprint

The components answer in this process (the stand-in launcher), with run
identifiers made from the requests, so equal code gives equal bytes on every
system. The line for each fixture is the SHA-256 of its results in order. This
is a comparison between environments. It is not native evidence.
"""

import hashlib
import json

from master_example import expected
from project10_full_machine.tests.standin import every, machine

PAIRS = (("M", "Twin"), ("M", "Other"))


def results(made):
    return {key: json.loads(stage.producer.data)["payload"] for key, stage in made.stages.items() if stage.schedule == "completed"}


def main():
    total, wrong = hashlib.sha256(), []
    runs = [((name,), ()) for name in sorted(set(every()) - {"M", "Twin", "Other"})] + [(pair, (pair,)) for pair in PAIRS]
    for names, pairs in runs:
        report, made, _launcher = machine(*names, pairs=pairs)
        whole = hashlib.sha256()
        for key, stage in sorted(made.stages.items()):
            whole.update(("%s %s %s %s\n" % (*key, stage.schedule, stage.producer.sha256 if stage.producer else "-")).encode("utf-8"))
        line = "%s %s" % ("+".join(names), whole.hexdigest())
        print(line)
        total.update(line.encode("utf-8"))
        shown = list(names) + ["-".join(pair) for pair in pairs]
        wrong += expected.compare(results(made), shown)[1]
        for name in shown:
            if {s: row["schedule"] for s, row in ((r["stage_id"], r) for r in report["stages"] if r["fixture_id"] == name)} != expected.schedules(name):
                wrong.append("stages of " + name)
    for line in wrong:
        print("DIFFERENCE", line)
    print("fingerprint", total.hexdigest())
    return 1 if wrong else 0


if __name__ == "__main__":
    raise SystemExit(main())
