"""Every test of the repository in fresh processes. README §F.2.3, §F.8.5.

    python run_all_checks.py [--jobs 8] [--repeat 2] [--only PART,PART] [--record FILE]

Each test class runs in a process of its own. --only keeps the modules whose
name starts with one of the parts. The fingerprint is that of the mathematics
(master_example/fingerprint.py) and can be compared between environments; the
numbers of skipped tests differ between systems and are only reported.
Exit 0: every discovered test ran, none failed, and all repeats agree.
"""

import argparse
import hashlib
import platform
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DISCOVER = """
import collections, unittest
def cases(suite):
    for item in suite:
        if isinstance(item, unittest.TestSuite): yield from cases(item)
        else: yield item
every = {c.id(): c for c in cases(unittest.defaultTestLoader.discover("."))}  # a class that another test module imports is found twice
found = collections.Counter(type(c).__module__ + "." + type(c).__name__ for c in every.values())
for name, number in sorted(found.items()): print(name, number)
"""


def start(*words):
    return subprocess.run([sys.executable, "-B", *words], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")


def once(number, jobs, parts, say):
    listed = start("-c", DISCOVER)
    groups = [(name, int(count)) for name, count in (line.split() for line in listed.stdout.splitlines())]
    broken = [name for name, _count in groups if name.startswith("unittest.loader")]
    if listed.returncode or broken:
        raise SystemExit("discovery failed: %s %s" % (broken, listed.stderr[-500:]))
    groups = [(name, count) for name, count in groups if not parts or name.startswith(parts)]
    began = time.monotonic()

    def run(group):
        done = start("-m", "unittest", group[0])
        ran = re.findall(r"^Ran (\d+) test", done.stderr, re.M)
        skipped = re.findall(r"skipped=(\d+)", done.stderr)
        return (*group, done.returncode, int(ran[-1]) if ran else 0, int(skipped[-1]) if skipped else 0, done.stderr)

    with ThreadPoolExecutor(jobs) as pool:
        made = pool.submit(start, "-m", "master_example.fingerprint")
        rows = list(pool.map(run, groups))
        answer = made.result()
    bad = [row for row in rows if row[2] != 0 or row[1] != row[3]]
    mark = re.findall(r"^fingerprint (\S+)$", answer.stdout, re.M)
    say("run %d: %d classes, %d tests, %d skipped, %d classes failed, %d seconds" % (
        number, len(rows), sum(row[3] for row in rows), sum(row[4] for row in rows), len(bad), time.monotonic() - began))
    say("run %d: fingerprint of the mathematics %s%s" % (number, mark[0] if mark else "missing", "" if answer.returncode == 0 else ", FAILED"))
    say("run %d: fingerprint of the test list %s" % (number, hashlib.sha256("".join("%s %d\n" % group for group in groups).encode("utf-8")).hexdigest()))
    if number == 1:
        for row in rows:
            say("class %s ran %d skipped %d exit %d" % (row[0], row[3], row[4], row[2]))
    for row in bad:
        say("FAILED %s: exit %d, ran %d of %d\n%s" % (row[0], row[2], row[3], row[1], row[5][-3000:]))
    return not bad and answer.returncode == 0 and bool(rows), (mark, [row[:5] for row in rows])


def main():
    words = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    words.add_argument("--jobs", type=int, default=8)
    words.add_argument("--repeat", type=int, default=2)
    words.add_argument("--only", default="")
    words.add_argument("--record")
    chosen = words.parse_args()
    record = open(chosen.record, "x", encoding="utf-8", newline="\n") if chosen.record else None

    def say(text):
        text = text.replace(str(ROOT), "<root>").replace(str(Path.home()), "<home>")
        print(text, flush=True)
        if record:
            record.write(text + "\n")
            record.flush()

    say("%s, CPython %s" % (platform.platform(), platform.python_version()))
    found = [once(number, chosen.jobs, tuple(part for part in chosen.only.split(",") if part), say) for number in range(1, chosen.repeat + 1)]
    same = all(result == found[0][1] for _good, result in found)
    good = all(ok for ok, _result in found) and same
    say("repeats agree: %s" % same)
    say("ALL CHECKS PASSED" if good else "CHECKS FAILED")
    return 0 if good else 1


if __name__ == "__main__":
    raise SystemExit(main())
