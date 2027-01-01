"""The traceability table of README §G.12: one line for each ID of the architecture.

    python -m master_example.traceability [--write]

IDs come from the quoted governing passages, not from the code: operations
Pnn.OP.X, verifications Pnn.Vk, errors Pnn.Ek and non-existence Pnn.Nk of §G.5,
the fixtures N-k of §G.8, and the values M-Xk of §F.5.2. TRACEABILITY.md of each
project names the code and the tests of each ID. This program runs those tests
and observes which functions ran in them. The column ``link`` says:

    exercised   every named test passed, and every named code unit ran in them
    partly      some named unit was not seen to run; the last column names it
    data        the row names a rule document or ``all``; the tests passed
    no test     no test is named, or one of them failed or was skipped

A unit without code of its own, such as a limit, ran when a function that uses
its name ran. Code in another process is not seen. ``named`` says whether the
tests or the code spell the ID itself. This shows that a test reaches the code.
It does not show that the test would notice every fault in it; the mutation
tests are about that, and neither is a proof.

--write replaces docs/TRACEABILITY_80.csv. The exit status is 1 when an ID has
no row, or a link is ``no test``.
"""

import csv
import json
import re
import subprocess
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "docs/TRACEABILITY_80.csv"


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


def folder_of(number):
    return ROOT / "project10_full_machine" if number == "10" else next(ROOT.glob("project%s_*" % number))


def table(number):
    """(requirement cell with every ID spelled out, code units, tests) of each row of TRACEABILITY.md."""

    found = []
    for line in (folder_of(number) / "TRACEABILITY.md").read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not line.startswith("|") or len(cells) != 3 or cells[0] in ("Requirement", "---"):
            continue
        for before, low, high in re.findall(r"(P\d\d\.[VEN]|M-[A-H])(\d+) to (?:P\d\d\.[VEN]|M-[A-H])(\d+)", cells[0]):
            cells[0] += "".join(" %s%d" % (before, k) for k in range(int(low), int(high) + 1))
        units = re.findall(r"`([^`]+)`", cells[1])
        if units == ["verify.v2", "v8"]:
            units = ["verify.v%d" % k for k in range(2, 9)]
        found.append([cells[0], units, re.findall(r"\b(test_\w+)", cells[2])])
    for row in found:  # P10.OP.CHECK-EDGE points to the tests of R5.
        if not row[2]:
            row[2] = next((other[2] for other in found if other[0] == "R5"), [])
    return found


def observe(number):
    """Run every named test of a project once. Test -> [passed, units that ran: file name, qualified name, and names used]."""

    wanted_tests = {name for _cell, _units, tests in table(number) for name in tests}
    folders = {folder_of(number).name}
    package, seen, answer = str(ROOT), set(), {}

    def every(suite):
        for item in suite:
            yield from every(item) if isinstance(item, unittest.TestSuite) else [item]

    def began(code, _offset):
        name = code.co_filename
        if name.startswith(package) and "tests" not in Path(name).parts:
            seen.add(code)
        return sys.monitoring.DISABLE

    places = sorted(folders | ({"packaging_candidates", "master_example", "machine_component"} if number == "10" else {"machine_component"}))
    tests = {}
    for place in places:
        for test in every(unittest.defaultTestLoader.discover(str(ROOT / place / "tests"), top_level_dir=str(ROOT))):
            if test._testMethodName in wanted_tests:
                tests.setdefault(test.id(), test)
    sys.monitoring.use_tool_id(3, "links")
    sys.monitoring.register_callback(3, sys.monitoring.events.PY_START, began)
    for test in tests.values():
        if type(test).__module__.split(".")[0] not in folders and any(name.split(".")[0] in folders and name.endswith("." + test._testMethodName) for name in tests):
            continue  # The project has a test of this name itself.
        seen.clear()
        sys.monitoring.set_events(3, sys.monitoring.events.PY_START)
        sys.monitoring.restart_events()
        result = unittest.TestResult()
        unittest.TestSuite([test]).run(result)
        sys.monitoring.set_events(3, 0)
        units = {(Path(code.co_filename).name, code.co_qualname, name) for code in seen for name in (None, *code.co_names)}
        good, before = result.wasSuccessful() and not result.skipped, answer.get(test._testMethodName, [True, []])
        answer[test._testMethodName] = [before[0] and good, sorted({*map(tuple, before[1]), *((a, b, c or "") for a, b, c in units)})]
    return answer


def ran(unit, seen):
    """Whether a code unit of a TRACEABILITY.md is among what ran. None: it names no code."""

    if unit == "all" or unit.startswith("rules/") or unit.endswith(".txt") or not re.fullmatch(r"[\w./]+", unit):
        return None
    if unit.endswith(".py"):
        return any(file == unit.rpartition("/")[2] for file, _name, _used in seen)
    file, _dot, name = unit.rpartition(".")
    for where, qualified, used in seen:
        if qualified == unit or qualified.startswith(unit + ".") or used == unit or (file and where == file + ".py" and (qualified == name or qualified.startswith(name + "."))):
            return True
        if file and used == name and qualified:
            return True
    return False


def links(number, observed):
    """(ID, requirement row, units, tests, link, units not seen) for each ID of a project."""

    rows = table(number)
    for identity in [name for project, name in wanted() if project == number]:
        mine = [row for row in rows if re.search(r"(?<![\w.-])%s(?![\w-])" % re.escape(identity), row[0])]
        units = list(dict.fromkeys(unit for row in mine for unit in row[1]))
        tests = list(dict.fromkeys(name for row in mine for name in row[2]))
        seen = {tuple(item) for name in tests if name in observed for item in observed[name][1]}
        judged = {unit: ran(unit, seen) for unit in units}
        if not tests or any(name not in observed or not observed[name][0] for name in tests):
            link = "no test"
        elif False in judged.values():
            link = "partly"
        else:
            link = "exercised" if True in judged.values() else "data"
        yield identity, bool(mine), units, tests, link, [unit for unit, value in judged.items() if value is False]


def named(number, identity):
    folder, short = folder_of(number), identity.split(".", 1)[1] if identity.startswith("P") else identity
    code = "\n".join(path.read_text(encoding="utf-8") for path in sorted(folder.glob("*.py")) + sorted((folder / "rules").glob("*.txt")))
    tests = "\n".join(path.read_text(encoding="utf-8") for path in sorted((folder / "tests").glob("*.py")))
    in_code = identity in code or re.search(r"\bdef %s\b" % short.lower(), code) is not None
    in_tests = any(re.search(r"(?<![A-Za-z0-9])%s(?![0-9])" % re.escape(form), tests) for form in spelled(identity))
    return " and ".join(name for name, found in (("code", in_code), ("tests", in_tests)) if found) or "neither"


def main(argv):
    if argv[:1] == ["observe"]:
        print(json.dumps(observe(argv[1])))
        return 0
    numbers = sorted({number for number, _name in wanted()})

    def start(number):
        done = subprocess.run([sys.executable, "-B", "-m", "master_example.traceability", "observe", number], cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        if done.returncode:
            raise SystemExit("PROJECT-%s: %s" % (number, done.stderr[-800:]))
        return json.loads(done.stdout.splitlines()[-1])

    with ThreadPoolExecutor(len(numbers)) as pool:
        observed = dict(zip(numbers, pool.map(start, numbers)))
    found = [("project", "id", "code", "tests", "link", "named", "not seen to run")]
    missing, count = [], {}
    for number in numbers:
        for identity, has_row, units, tests, link, unseen in links(number, observed[number]):
            found.append(("PROJECT-" + number, identity, "; ".join(units), "; ".join(tests), link, named(number, identity), "; ".join(unseen)))
            count[link] = count.get(link, 0) + 1
            if not has_row or link == "no test":
                missing.append(identity)
    if "--write" in argv:
        with open(TARGET, "w", encoding="utf-8", newline="") as out:
            csv.writer(out, lineterminator="\n").writerows(found)
    print(len(found) - 1, "IDs:", ", ".join("%s %d" % item for item in sorted(count.items())), "; without a row or a test:", missing)
    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
