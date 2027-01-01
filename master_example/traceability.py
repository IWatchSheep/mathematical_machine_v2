"""The traceability table of README §G.12: one line for each ID of the architecture.

    python -m master_example.traceability [--write]

IDs come from the quoted governing passages, not from the code: operations
Pnn.OP.X, verifications Pnn.Vk, errors Pnn.Ek and non-existence Pnn.Nk of §G.5,
the fixtures N-k of §G.8, and the values M-Xk of §F.5.2. An ID counts as
implemented or tested when the code, or a test of that project, names it.
--write replaces docs/TRACEABILITY_79.csv. The exit status is 1 when an ID is
missing in the traceability document of its project. That document names the code
and the tests, and review/make_docs_79.py looked up every one of those names.
"""

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "docs/TRACEABILITY_79.csv"


def spelled(identity):
    """Forms in which a test may name an ID: M-A1 is ``m_a1`` in a function name."""

    return {identity, identity.lower().replace("-", "_").replace(".", "_")}


def wanted():
    """(project number, ID) from the quoted passages of each project."""

    found = []
    for path in sorted((ROOT / "reference").glob("PROJECT_*_GOVERNING_PASSAGES.md")):
        number = path.name[8:10]
        if number not in ("02", "03", "04", "05", "06", "07", "08", "09", "10"):
            continue
        text = path.read_text(encoding="utf-8")
        start = text.find("G.5.%d " % int(number))
        section = text[start:] if start >= 0 else text
        for name in re.findall(r"P%s\.[VEN]\d+" % number, section):
            found.append((number, name))
        for name in re.findall(r"P%s\.[VEN]\d+–[VEN]?(\d+)" % number, section):
            found += [(number, "P%s.N%d" % (number, k)) for k in range(1, int(name) + 1) if "P%s.N1–N%s" % (number, name) in section]
        for row in re.findall(r"^\| (OP\.[A-Z0-9-]+) \|", section, re.M) + re.findall(r"(?<![\w.])(OP\.[A-Z0-9-]+) \(", section):
            found.append((number, "P%s.%s" % (number, row)))
    for number, letter, last in (("02", "A", 4), ("03", "B", 5), ("04", "C", 5), ("05", "D", 7), ("06", "E", 4), ("07", "F", 4), ("08", "G", 5), ("09", "H", 4)):
        found += [(number, "M-%s%d" % (letter, k)) for k in range(1, last + 1)]
    for number, names in {
        "02": ("N-2", "N-3"), "03": ("N-1", "N-12", "M-0"), "04": ("N-4", "N-5a", "N-5b", "M-C2s"), "05": ("N-8",),
        "07": ("N-6", "N-7", "N-11"), "08": ("N-9", "N-10"), "10": ("S-1", "S-2"),
    }.items():
        found += [(number, name) for name in names]
    return list(dict.fromkeys(found))


def texts(number):
    folder = ROOT / "project10_full_machine" if number == "10" else next(ROOT.glob("project%s_*" % number))
    code = "\n".join(path.read_text(encoding="utf-8") for path in sorted(folder.glob("*.py")) + sorted((folder / "rules").glob("*.txt")))
    tests = "\n".join(path.read_text(encoding="utf-8") for path in sorted((folder / "tests").glob("*.py")))
    document = (folder / "TRACEABILITY.md").read_text(encoding="utf-8")
    for before, low, high in re.findall(r"(P\d\d\.[VEN]|M-[A-H])(\d+) to (?:P\d\d\.[VEN]|M-[A-H])(\d+)", document):
        document += "".join(" %s%d " % (before, k) for k in range(int(low), int(high) + 1))
    return code, tests, document


def rows():
    cache = {}
    for number, identity in wanted():
        code, tests, document = cache.setdefault(number, texts(number))
        short = identity.split(".", 1)[1] if identity.startswith("P") else identity
        in_code = identity in code or re.search(r"\bdef %s\b" % short.lower(), code) is not None
        in_tests = any(re.search(r"(?<![A-Za-z0-9])%s(?![0-9])" % re.escape(form), tests) for form in spelled(identity))
        yield number, identity, in_code, in_tests, identity in document


def main(argv):
    table = [("project", "id", "named in code", "named in tests", "in TRACEABILITY.md")]
    missing = []
    for number, identity, *where in rows():
        table.append(("PROJECT-" + number, identity, *("yes" if value else "no" for value in where)))
        if not where[2]:
            missing.append(identity)
    if "--write" in argv:
        with open(TARGET, "w", encoding="utf-8", newline="") as out:
            csv.writer(out, lineterminator="\n").writerows(table)
    print(len(table) - 1, "IDs; not in the traceability document:", missing)
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
