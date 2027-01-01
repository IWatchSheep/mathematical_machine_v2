"""Run one machine request: schedule, route, check, launch, report. README §G.5.10.

The coordinator computes nothing mathematical. Every number in a report is a
count of stages. A mathematical non-existence blocks what depends on it; a
defect stops it. Neither is ever turned into the other.
"""

import hashlib
import re
from dataclasses import dataclass, field

from machine_component.adapter import admit, plain
from machine_exchange import encode_document, incoming, input_item, provenance, tagged
from machine_sorter.generate import registry_for
from machine_sorter.support import WriterContext

from project10_full_machine.plan import (
    PAIR_STAGES, PlanFault, order, requirements, stage_rows, stages_of,
)
from project10_full_machine.recheck import text, whole
from project10_full_machine.registry import COUNTABLE, ConfigurationFault
from project10_full_machine.routing import (
    CHECKS, Producer, RoutingFault, assemble, assumption_check, check_lineage,
    check_routed, evaluate, key_problem, matches, version_check, wanted, _raw,
)
from project10_integration.report import ASSUMPTIONS
from project10_integration.schedule import requirement_effect

LOCAL_RUN = "f" * 32
LIMITATIONS = (
    ("L1", "abstract model only"), ("L2", "no audio"), ("L3", "no narrative meaning"),
    ("L4", "no Riemann-hypothesis claim"),
    ("L5", "PROJECT-01 accepts n = 1, 4, 6, 12 only, so `correspond` is limited to them"),
    ("L6", "each assembled request is sorted under the writer kind `fixture`; its real contributors are the contribution rows"),
    ("L7", "a completed run is not an acceptance of this program under README F.8"),
    ("L8", "the phases of an arrived path are required for its steps up to the first arrival; a phase after it is refused"),
    ("L9", "`correspond` compares the supplied rows and authenticates no source; that they are the rows of published results is what the passed checks X.V1 to X.V3 of its incoming edges show; it is not a proof for other n"),
    ("L10", "a witness names the properties that its rows cannot compare; those are not shown to be equal"),
    ("L11", "folders are judged before each write, but another process could exchange one between the check and the write"),
)


@dataclass
class Launched:
    """What a launcher reports about one invocation."""

    run_id: str
    execution: str
    publication: str
    output: bytes | None = None
    reason: str = ""


@dataclass
class Stage:
    row: dict
    schedule: str = ""
    run: Launched | None = None
    request: bytes = b""
    producer: Producer | None = None
    blocked_by: str = ""
    reason: str = ""


@dataclass
class Machine:
    """One run. ``launcher(program, command, bundles, container, request)`` starts programs."""

    registry: object
    launcher: object
    fixtures: dict
    pairs: list = field(default_factory=list)
    plan: list = field(default_factory=list)
    stages: dict = field(default_factory=dict)
    contributions: list = field(default_factory=list)
    edges: list = field(default_factory=list)
    items: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    known: dict = field(default_factory=dict)

    def __post_init__(self):
        for made in self.fixtures.values():
            self.known[made.sha256] = (None, _raw(made.data), self.registry.shape("P10"))

    def setting(self, fixture_id):
        return self.fixtures[fixture_id].fields["setting"][0]

    def count_n(self, fixture_id):
        return self.setting(fixture_id).get("correspond_n") or COUNTABLE[0] if fixture_id in self.fixtures else COUNTABLE[0]

    def run(self, needed):
        rows = {(row["fixture_id"], row["stage_id"]): row for row in self.plan}
        for key in order(self.plan, needed):
            stage = Stage(rows[key])
            self._stage(stage, [row for row in needed if (row["fixture_id"], row["stage_id"]) == key])
            self.stages[key] = stage

    def _stage(self, stage, needed):
        row, routed = stage.row, []
        effects = [(need, requirement_effect(need["mode"], self.stages[need["requires_fixture"], need["requires_stage"]].schedule)) for need in needed]
        stopped = [need for need, effect in effects if effect == "not-run"]
        if stopped:
            first = stopped[0]
            stage.schedule, stage.blocked_by = "not-run", first["requires_stage"]
            stage.reason = "%s of %s did not complete" % (first["requires_stage"], first["requires_fixture"])
            return
        blocked = None
        for need, effect in effects:
            if effect in ("proceed", "proceed-with-input"):
                made = self._route(row, need)
                routed.append(made)
                if made.outcome == "blocked" and need["mode"] == "required":
                    blocked = blocked or (need, made.reason)
                elif made.outcome == "blocked":
                    self._note(row, need, made.reason)
            elif effect == "blocked":
                blocked = blocked or (need, "no mathematical result exists to route")
            else:
                self._note(row, need, "the producer is blocked")
        for name in self._fixtures_of(row):
            routed.append(self._from_fixture(row, name))
        self._lineage(routed)
        self._request(stage, routed, blocked)
        self._record(row, routed, stage)

    def _fixtures_of(self, row):
        pair = next((p for p in self.pairs if p["pair_id"] == row["fixture_id"]), None)
        return (pair["fixture_a"], pair["fixture_b"]) if pair else (row["fixture_id"],)

    def _bundle(self, row):
        return self.registry.bundles(row["component"], row["command"])[0]

    def _shapes(self, edge, producer, row):
        source = self.registry.shape(edge.producer, self.count_n(producer.fixture_id))
        return source, self.registry.shape(edge.consumer, self.count_n(row["fixture_id"]))

    def _route(self, row, need):
        edge = next(e for e in self.registry.edges if (e.edge_id, e.consumer, e.to_bundle) == (need["edge_id"], row["component"], self._bundle(row)))
        producer = self.stages[need["requires_fixture"], need["requires_stage"]].producer
        paired = row["fixture_id"] not in self.fixtures
        name = "%s.%s" % (edge.edge_id, producer.fixture_id) if paired else edge.edge_id
        good, detail = version_check(producer)
        made = evaluate(edge, producer, *self._shapes(edge, producer, row), self.setting(producer.fixture_id)["fit_mode"], name)
        if not good:
            made.outcome, made.reason = "routing-error", "version: " + detail
        return made

    def _from_fixture(self, row, name):
        edge = next((e for e in self.registry.edges if (e.edge_id, e.consumer, e.to_bundle) == ("fixture", row["component"], self._bundle(row))), None)
        producer = self.fixtures[name]
        paired = row["fixture_id"] not in self.fixtures
        return evaluate(edge, producer, *self._shapes(edge, producer, row), self.setting(name)["fit_mode"], "fixture.%s" % name if paired else "fixture") if edge else None

    def _lineage(self, routed):
        routed[:] = [made for made in routed if made is not None]
        for made in routed:
            for line in self.registry.lineages:
                if line.edge_id == made.edge.edge_id and made.outcome == "routed":
                    problem = check_lineage(line, made, routed)
                    if problem:
                        made.outcome, made.reason = "routing-error", problem

    def _note(self, row, need, reason):
        self.notes.append({
            "fixture_id": row["fixture_id"], "stage_id": row["stage_id"],
            "note_id": "%s.%s" % (need["edge_id"], need["requires_fixture"]),
            "text": "optional input absent: blocked by %s (%s)" % (need["requires_stage"], reason),
        })

    def _request(self, stage, routed, blocked):
        """Assemble, check, and launch; or say why nothing was launched."""

        row, broken = stage.row, next((made for made in routed if made.outcome == "routing-error"), None)
        if broken is not None:
            stage.schedule, stage.reason = "routing-error", "%s: %s" % (broken.contribution_id, broken.reason)
            return
        if blocked is not None:
            need, reason = blocked
            stage.schedule, stage.blocked_by, stage.reason = "blocked", need["requires_stage"], "%s: %s" % (need["edge_id"], reason)
            return
        ready = [made for made in routed if made.outcome == "routed"]
        n = self.count_n(row["fixture_id"])
        program, container = self.registry.program(row["component"], n), self.registry.container(row["component"], n)
        bundles = self.registry.bundles(row["component"], row["command"])
        try:
            request = assemble(ready, program, container, self.registry.shape(row["component"], n), bundles[0], row["stage_id"])
        except RoutingFault as fault:
            stage.schedule, stage.reason = "routing-error", str(fault)
            return
        for made in ready:
            checks = check_routed(made, request, *self._shapes(made.edge, made.producer, row), self._asked_mode(made.producer.fixture_id))
            made.checks = checks
            failed = [name for name in CHECKS if not checks[name][0]]
            if failed:
                made.outcome, made.reason = "routing-error", "failed " + ", ".join(failed)
                stage.schedule, stage.reason = "routing-error", "%s: %s" % (made.contribution_id, made.reason)
        if stage.schedule:
            return
        problems = whole(
            _raw(request), [wanted(made, *self._shapes(made.edge, made.producer, row), self._asked_mode(made.producer.fixture_id)) for made in ready],
            program, bundles[0], self.registry.shape(row["component"], n),
        ) + source_problems(_raw(request), self.registry.shape(row["component"], n), self.known)
        if problems:
            stage.schedule, stage.reason = "routing-error", "request: " + problems[0]
            return
        stage.request = request
        stage.run = self.launcher(program, row["command"], bundles, container, request)
        if (stage.run.execution, stage.run.publication) != ("ok", "accepted"):
            stage.schedule, stage.reason = "failed", stage.run.reason or stage.run.execution
            return
        try:
            stage.producer = Producer(
                row["component"], bundles[1], stage.run.output, row["fixture_id"], container, program, stage.run.run_id, row["stage_id"],
            )
            stage.reason = self._unbound(stage, program)
        except RoutingFault as fault:
            stage.reason = str(fault)
        if stage.reason:
            stage.producer, stage.run.publication, stage.schedule = None, "refused", "failed"
            return
        stage.schedule = "completed"
        self.known[stage.producer.sha256] = (stage.run.run_id, _raw(stage.producer.data), self.registry.shape(row["component"], n))

    def _asked_mode(self, fixture_id):
        """The requested fit mode, read from the fixture's own bytes. §G.6 I-01."""

        return _raw(self.fixtures[fixture_id].data)["payload"]["setting"][0]["fit_mode"]

    def _unbound(self, stage, program):
        """Why a result cannot be accepted, also when nothing is routed from it.

        It must name the pinned producer and this request, belong to a run of its
        own, and trace each row to a source that this request had.
        """

        document, run_id = _raw(stage.producer.data), stage.run.run_id
        if type(run_id) is not str or not re.fullmatch("[0-9a-f]{32}", run_id) or run_id in {
                other.run.run_id for other in self.stages.values() if other.run is not None}:
            return "the result has no run of its own"
        good, detail = version_check(stage.producer)
        if not good:
            return "the result names another program than " + detail
        given = [(row["name"], row["sha256"]) for row in document["provenance"]["inputs"]]
        if given != [("input.json", hashlib.sha256(stage.request).hexdigest())]:
            return "the result names another input document"
        shape = self.registry.shape(program.component, self.count_n(stage.row["fixture_id"]))
        problems = source_problems(document, shape, self.known, _raw(stage.request))
        return problems[0] if problems else ""

    def _record(self, row, routed, stage):
        """Contribution, EdgeCheck, and EdgeCheckItem rows of one stage."""

        for made in routed:
            key = {"fixture_id": row["fixture_id"], "to_stage": row["stage_id"]}
            upstream = made.producer.run_id is not None
            reason = made.reason if made.outcome != "routed" else None
            checked = getattr(made, "checks", None)
            self.contributions.append(dict(
                key, checks_passed=None if checked is None else sum(checked[name][0] for name in CHECKS), contribution_id=made.contribution_id, source="edge" if upstream else "fixture",
                edge_id=made.edge.edge_id if upstream else None, from_run=made.producer.run_id, outcome=made.outcome, reason=reason,
            ))
            if not upstream:
                continue
            key.update(from_fixture=made.producer.fixture_id, edge_id=made.edge.edge_id)
            self.edges.append(dict(
                key, from_run=made.producer.run_id, outcome=made.outcome, reason=reason,
                to_run=stage.run.run_id if stage.run is not None else None,
            ))
            checks = dict.fromkeys(CHECKS, (False, "not-performed"))
            checks.update(version=version_check(made.producer), assumptions=assumption_check(made.edge))
            checks.update(getattr(made, "checks", {}))
            self.items += [dict(key, check=name, passed=checks[name][0], detail=checks[name][1]) for name in CHECKS]


def machine_status(stages, notes):
    """(status, counts). §G.5.10 B, P10.T.MachineStatus."""

    counts = dict.fromkeys(("completed", "blocked", "not-run", "routing-error", "failed"), 0)
    for stage in stages:
        counts[stage.schedule] += 1
    if counts["not-run"] or counts["routing-error"] or counts["failed"]:
        return "incomplete", counts
    return "complete-with-nonexistence" if counts["blocked"] or notes else "complete", counts


def report_fields(machine):
    status, counts = machine_status(machine.stages.values(), machine.notes)
    stages = []
    for stage in machine.stages.values():
        row = {"fixture_id": stage.row["fixture_id"], "stage_id": stage.row["stage_id"], "schedule": stage.schedule}
        if stage.run is not None:
            row.update(run_id=stage.run.run_id, execution=stage.run.execution, publication=stage.run.publication,
                       input_sha256=hashlib.sha256(stage.request).hexdigest())
        if stage.schedule == "completed":
            row["output_sha256"] = stage.producer.sha256
        else:
            row["reason"] = stage.reason
        if stage.blocked_by:
            row["blocked_by"] = stage.blocked_by
        stages.append(row)
    return {
        "stages": stages, "contributions": machine.contributions, "edges": machine.edges, "edge_items": machine.items,
        "notes": machine.notes, "status": [dict(
            {"status_id": "machine", "status": status}, **{name.replace("-", "_"): number for name, number in counts.items()})],
        "assumptions": [{"assumption_id": a, "statement": b} for a, b in ASSUMPTIONS],
        "limitations": [{"limitation_id": a, "statement": b} for a, b in LIMITATIONS],
    }


def _source(ref):
    """What a reference names: document, run, table, and typed key."""

    return text([ref.get(name) for name in ("origin", "source_document_sha256", "source_run", "source_table", "source_key")])


def source_problems(document, shape, known, request=None):
    """Each source reference names one row of a known document, and is about one row here.

    Both keys are complete and typed as their tables say. For a result,
    ``request`` is its request: a result may only name sources its request had.
    """

    problems = []
    given = None if request is None else {_source(ref) for ref in request["payload"].get("sources", ())}
    for ref in document["payload"].get("sources", ()):
        run, source, source_shape = known.get(ref["source_document_sha256"], (None, None, None))
        if (
            source is None or ref.get("source_run") != run or ref["origin"] != ("fixture" if run is None else "upstream")
            or key_problem(source_shape, ref["source_table"], ref["source_key"]) or len(matches(source, ref["source_table"], ref["source_key"])) != 1
        ):
            problems.append("reference %s does not name one row of a known document" % ref["ref_id"])
        elif given is not None and _source(ref) not in given:
            problems.append("reference %s names a source that the request did not have" % ref["ref_id"])
        if key_problem(shape, ref["derived_table"], ref["derived_key"]) or len(matches(document, ref["derived_table"], ref["derived_key"])) != 1:
            problems.append("reference %s is about no row" % ref["ref_id"])
    return problems


def audit(machine, reload=None):
    """Every source reference of every document resolves to exactly one row.

    Returns the problems and the number of references followed. ``reload`` gives
    the published bytes from the store again, when there is one.
    """

    problems, followed = [], 0
    for stage in machine.stages.values():
        if stage.schedule != "completed":
            continue
        if reload is not None and reload(stage) != stage.producer.data:
            problems.append("the stored result of %s differs" % stage.row["stage_id"])
        shape = machine.registry.shape(stage.row["component"], machine.count_n(stage.row["fixture_id"]))
        request = _raw(stage.request)
        for document, given in ((request, None), (_raw(stage.producer.data), request)):
            followed += len(document["payload"].get("sources", ()))
            problems += ["%s: %s" % (stage.row["stage_id"], problem) for problem in source_problems(document, shape, machine.known, given)]
    return problems, followed


def verify_report(fields, problems):
    """P10.V1 to P10.V5 from the report rows. Returns the failed identifiers."""

    stages = {(row["fixture_id"], row["stage_id"]): row for row in fields["stages"]}
    failed = []
    if problems or any(row["schedule"] == "completed" and (row["execution"], row["publication"]) != ("ok", "accepted") for row in stages.values()):
        failed.append("P10.V1")
    passed = {}
    for row in fields["edge_items"]:
        passed.setdefault((row["fixture_id"], row["from_fixture"], row["edge_id"], row["to_stage"]), []).append(row["passed"])
    for row in fields["edges"]:
        key = (row["fixture_id"], row["from_fixture"], row["edge_id"], row["to_stage"])
        if row["outcome"] == "routed" and stages[key[0], key[3]].get("run_id") and not (len(passed[key]) == 7 and all(passed[key])):
            failed.append("P10.V2")
    if any(row["outcome"] == "routed" and stages[row["fixture_id"], row["to_stage"]].get("run_id") and row.get("checks_passed") != len(CHECKS) for row in fields["contributions"]):
        failed.append("P10.V2")
    blocked = {(row["fixture_id"], row["to_stage"]) for row in fields["edges"] if row["outcome"] == "blocked"}
    for key, row in stages.items():
        if row["schedule"] == "blocked" and row.get("run_id") or key in blocked and row["schedule"] == "failed" and row["execution"] != "input-error":
            failed.append("P10.V3")
        if (row["schedule"] in ("blocked", "not-run", "routing-error")) == ("run_id" in row):
            failed.append("P10.V4")
    if any(row.get("to_run") and stages[row["fixture_id"], row["to_stage"]].get("run_id") != row["to_run"] for row in fields["edges"]):
        failed.append("P10.V4")
    if [row["assumption_id"] for row in fields["assumptions"]] != ["A1", "A2", "A3", "A4", "A5", "A6"] or not fields["limitations"]:
        failed.append("P10.V5")
    return sorted(set(failed))


def document(registry, bundle, fields, run_id=LOCAL_RUN, inputs=None, context=None):
    """Encode, sort, and encode one P10 document. PlanFault when it is refused."""

    program, container = registry.program("P10"), registry.container("P10")
    from machine_component.adapter import tagged_fields
    wanted = registry_for(container.registry, bundle)
    header = (program.schema, program.schema_version)
    data = encode_document(incoming(*header, tagged(bundle, tagged_fields(container, bundle, fields))), wanted)
    if type(data) is not bytes:
        raise PlanFault("not encodable: %s" % [(f.location, f.message) for f in data.faults][:3])
    payload, refused = admit(container, bundle, data, context or WriterContext(
        "invocation", container.rules_sha256, component="P10", command="machine", run_id=run_id,
    ))
    if payload is None:
        raise PlanFault("refused: %s" % [(getattr(f, "location", ""), getattr(f, "message", "")) for f in refused][:3])
    origin = () if inputs is None else (provenance("P10", program.interface_version, program.artifact_version, inputs),)
    return encode_document(incoming(*header, payload, *origin), wanted)


def fixture_document(registry, fields):
    """The bytes of one FixtureDocument from plain rows, in sorted order."""

    return document(registry, "FixtureDocument", fields, context=WriterContext(
        "fixture", registry.container("P10").rules_sha256, command="plan", fixture_document_sha256="0" * 64, to_stage="P10.plan",
    ))


def _input(bundle, registry, data, command):
    container = registry.container("P10")
    payload, refused = admit(container, bundle, data, WriterContext(
        "fixture", container.rules_sha256, command=command,
        fixture_document_sha256=hashlib.sha256(data).hexdigest(), to_stage="P10." + command,
    ))
    if payload is None:
        raise PlanFault("%s: %s" % (bundle, [(getattr(f, "location", ""), getattr(f, "message", "")) for f in getattr(refused, "faults", refused)][:3]))
    return {name: plain(value) for name, value in payload.fields}


def fixture_producer(registry, data):
    """Admit one fixture document."""

    fields = _input("FixtureDocument", registry, data, "plan")
    name = fields["setting"][0]["fixture_id"]
    if len(name) > 24:
        raise PlanFault("a fixture identifier has at most 24 characters")
    return Producer("P10", "FixtureDocument", data, name, registry.container("P10"), registry.program("P10"))


def fixture_plan(registry, producer):
    plan = stage_rows(producer.fixture_id, stages_of(producer.fields))
    return plan, requirements(plan, [], registry)


def machine_request(registry, documents, pairs=()):
    """The complete MachineRequest for these fixture documents and pairs of names."""

    found = [fixture_producer(registry, data) for data in documents]
    rows = [{"pair_id": "%s-%s" % pair, "fixture_a": pair[0], "fixture_b": pair[1]} for pair in map(tuple, pairs)]
    plan = [row for made in found for row in fixture_plan(registry, made)[0]]
    for row in rows:
        plan += stage_rows(row["pair_id"], PAIR_STAGES)
    fields = {
        "fixtures": [{"fixture_id": made.fixture_id, "document_sha256": made.sha256} for made in found],
        "plan": plan, "requirements": requirements(plan, rows, registry), "edges": registry.edges_sha256,
    }
    if rows:
        fields["pairs"] = rows
    context = WriterContext("fixture", registry.container("P10").rules_sha256, command="machine", fixture_document_sha256="0" * 64, to_stage="P10.machine")
    return document(registry, "MachineRequest", fields, context=context)


@dataclass
class Planned:
    """A request that was accepted whole. Nothing was started and nothing was written for it."""

    registry: object
    request: bytes
    fields: dict
    fixtures: dict
    pairs: list
    plan: list
    needed: list

    def programs(self):
        """The pinned programs of the planned stages, each once."""

        machine = Machine(self.registry, None, self.fixtures, self.pairs, self.plan)
        found = {}
        for row in self.plan:
            program = self.registry.program(row["component"], machine.count_n(row["fixture_id"]))
            found.setdefault(program.program, program)
        return list(found.values())


def prepare(registry, request_bytes, documents):
    """Judge a request. ``documents``: sha256 -> bytes. PlanFault is a refused request (exit 2)."""

    fields = _input("MachineRequest", registry, request_bytes, "machine")
    if fields["edges"] != registry.edges_sha256:
        raise PlanFault("the request names another edge rule set")
    fixtures, pairs = {}, list(fields.get("pairs") or ())
    for row in fields["fixtures"]:
        data = documents.get(row["document_sha256"])
        if data is None or hashlib.sha256(data).hexdigest() != row["document_sha256"]:
            raise PlanFault("the fixture document %s is not supplied" % row["document_sha256"])
        made = fixture_producer(registry, data)
        if made.fixture_id != row["fixture_id"]:
            raise PlanFault("the document names another fixture than " + row["fixture_id"])
        fixtures[made.fixture_id] = made
    for row in pairs:
        if row["pair_id"] in fixtures or row["fixture_a"] == row["fixture_b"] or not {row["fixture_a"], row["fixture_b"]} <= set(fixtures):
            raise PlanFault("the pair %s does not name two fixtures" % row["pair_id"])
    plan = list(fields["plan"])
    for row in plan:
        allowed = stages_of(fixtures[row["fixture_id"]].fields) if row["fixture_id"] in fixtures else PAIR_STAGES
        known = row["fixture_id"] in fixtures or any(p["pair_id"] == row["fixture_id"] for p in pairs)
        if not known or (row["component"], row["command"]) not in allowed or row["stage_id"] != "%(component)s.%(command)s" % row:
            raise PlanFault("stage %s of %s cannot be planned from the fixtures" % (row["stage_id"], row["fixture_id"]))
    needed = requirements(plan, pairs, registry)
    def rows(items):
        return sorted(tuple(sorted(item.items())) for item in items)
    if rows(needed) != rows(fields["requirements"]):
        raise PlanFault("the requirements are not the edges between the planned stages")
    return Planned(registry, request_bytes, fields, fixtures, pairs, plan, needed)


def execute(planned, launcher, run_id=LOCAL_RUN, reload=None):
    """OP.SCHEDULE to the report. Returns (report bytes, Machine).

    ConfigurationFault is broken trust (exit 1).
    """

    registry, fields = planned.registry, planned.fields
    machine = Machine(registry, launcher, planned.fixtures, planned.pairs, planned.plan)
    machine.run(planned.needed)
    made = report_fields(machine)
    problems, machine.followed = audit(machine, reload)
    failed = verify_report(made, problems)
    if failed:
        raise ConfigurationFault("verification failed: %s %s" % (", ".join(failed), "; ".join(problems[:3])))
    inputs = [input_item("input.json", hashlib.sha256(planned.request).hexdigest())]
    inputs += [input_item("fixture-%d.json" % k, row["document_sha256"]) for k, row in enumerate(fields["fixtures"], 1)]
    return document(registry, "MachineReport", made, run_id, inputs), machine


def run_machine(registry, launcher, request_bytes, documents, run_id=LOCAL_RUN, reload=None):
    """``prepare`` and ``execute`` together."""

    return execute(prepare(registry, request_bytes, documents), launcher, run_id, reload)
