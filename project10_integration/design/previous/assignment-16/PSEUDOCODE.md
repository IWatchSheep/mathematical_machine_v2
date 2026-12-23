# PROJECT-10 Integrated Coordinator — pseudocode

**Status: proposed design for Assignment 16. Not an acceptance of a program.** No PROJECT-10 Python exists. ChatGPT's flowchart is an independent reading of the README. It is not derived from this file.

Each step cites a governing passage or is marked **Engineering decision** with the ED number from `REQUIREMENTS.md`. The coordinator performs no mathematical operation, converts no unit, guesses no missing value, and overwrites no conflicting record.

Names of operations follow §G.5.10 D, with INFRA-02 and INFRA-03 names as those accepted packages publish them.

## Shared values

```
PROCEDURE refuse_configuration(reason):
   # §G.5.10 F. Engineering decision ED-3.
   # Trusted configuration is broken. No stage is scheduled.
   # No run_id is allocated.
   return ConfigurationRefusal(reason)

availability of a component is one of:
   unavailable, not-integrated, fixture-only, integrated
   # Engineering decision ED-4, ED-9, ED-11.

mode is real or fixture.
   # Engineering decision ED-5, ED-11.

schedule values are exactly:
   completed, blocked, not-run, routing-error, failed
   # §G.5.10 B.

a blocked, not-run, or routing-error stage has no run_id.
   # P10.V4.
```

## Open configuration

```
PROCEDURE open_configuration(config):
   # Engineering decision ED-5. §F.2.6 E-E. F-17.
   IF config is missing a required trusted field:
      return refuse_configuration("incomplete trusted configuration")
   IF section_root fails the runner lexical check:
      return refuse_configuration("unsafe section root")
   rules = machine_sorter.read_rules(rule_bytes)
   IF rules is an exchange rejection:
      return refuse_configuration("rule document rejected")
   architecture = machine_sorter.read_rules(architecture_bytes)
   IF architecture is an exchange rejection:
      return refuse_configuration("architecture document rejected")
   IF SHA-256 of either document ≠ its trusted digest:
      return refuse_configuration("ruleset-not-approved")
   checks = machine_sorter.check(rule_bytes, architecture_bytes)
   IF checks did not pass:
      return refuse_configuration("rule check failed")
   IF request.edges SHA ≠ trusted edge-rule SHA:
      return refuse_configuration("edge rule set not approved")
   FOR each fixture document named by SHA in the request:
      IF fingerprint_of_bytes(fixture bytes) ≠ named SHA:
         return refuse_configuration("fixture identity mismatch")
      decoded = machine_exchange.decode_document(fixture bytes, registry)
      IF decoded is a Rejection:
         return refuse_configuration("malformed fixture")
   return opened configuration
```

## StagePlan binding

```
PROCEDURE bind_stage_plan(plan, requirements, edges, architecture):
   # CR-16, F-7, F-18. Engineering decision: this check lives in PROJECT-10.
   # INFRA-03 checks rule-level coverage only.
   IF plan is empty:
      return refuse_configuration("empty StagePlan")
   IF the requirement graph is not a subgraph of §F.1.1 / §G.3:
      return refuse_configuration("plan violates dependency graph")
      # Engineering decision ED-7.
   FOR each StagePlan row:
      IF component or command is absent from the architecture reference:
         mark that stage routing-error, reason "unknown command"
         CONTINUE
      FOR each required request field of that command:
         IF no fixture contributor and no StageRequirement edge supplies it:
            mark that stage routing-error, reason "missing contributor"
            # no run_id
      FOR each StageRequirement of that stage:
         IF edge_id is absent from the approved edge set:
            mark that stage routing-error, reason "unknown edge"
         IF the edge consumer command ≠ the planned command:
            mark that stage routing-error, reason "edge consumer mismatch"
   return the bound plan
```

## Schedule order

```
PROCEDURE schedule_order(plan, requirements):
   # §G.5.10 D OP.SCHEDULE. §F.1.1. §G.3.
   # Topological order. A producer stage precedes its consumer.
   # 06 and 07 do not depend on each other; either order is allowed
   # when the plan contains both and neither requires the other.
   return the ordered stage list
```

## Requirement evaluation

```
PROCEDURE requirement_effect(requirement, producer_schedule):
   # §G.5.10 optional-dependency table and required rules.
   IF requirement.mode = required:
      IF producer_schedule = blocked: return blocked
      IF producer_schedule in (not-run, routing-error, failed): return not-run
      IF producer_schedule = completed: return proceed
   IF requirement.mode = optional:
      IF producer_schedule = completed: return proceed-with-input
      IF producer_schedule = blocked: return proceed-without-input
      IF producer_schedule in (not-run, routing-error, failed): return not-run
   # Unavailability of the producer is recorded as not-run before this
   # procedure is asked. Engineering decision ED-9.

PROCEDURE apply_requirements(stage, recorded_schedules):
   effects = [requirement_effect(r, recorded_schedules[r.requires_stage])
              for r in requirements of stage]
   IF any effect = not-run: return not-run, blocked_by that producer
   IF any effect = blocked: return blocked, blocked_by that producer
   omitted = optional inputs whose effect is proceed-without-input
   return proceed, omitted
```

## Availability gate

```
PROCEDURE availability_gate(stage, mode, registry):
   # V2 order. §F.2.6. Assignment 16. Engineering decision ED-4, ED-9, ED-11.
   state = registry[stage.component]
   IF mode = real:
      IF state ≠ integrated:
         return not-run, reason unavailable or not-integrated
         # no run_id, no mathematical rows
   IF mode = fixture:
      IF state ≠ fixture-only:
         return not-run, reason "no fixture process registered"
      IF the registered process is not marked fixture:
         return refuse that registration
   return proceed
```

## Load a published producer

```
PROCEDURE load_producer(section, trusted_head, container):
   # §G.4.4.13 S.OP.LOAD. CR-17. SS-6. Engineering decision ED-10.
   outcome = machine_sorter.load(..., trusted_head=trusted_head, ...)
   IF outcome.status = chain-intact-unanchored:
      refuse consumption; reason "unanchored ledger"
   IF outcome.status in (section-modified, ledger-mismatch,
                         section-unrecorded, ledger-busy, unsafe-path):
      return routing-error, reason that status
   IF trusted_head is absent:
      refuse consumption; reason "trusted head required"
   return verified producer bytes
```

## Route, check, assemble, store input

```
PROCEDURE build_input(stage, contributions, omitted_optional, container):
   # §G.5.10 D OP.BUILD-INPUT and OP.CHECK-EDGE.
   # §G.4.4.5 ROUTE and ASSEMBLE. §G.1.4 X.V1–X.V4. §G.6. AR-7.
   routed = []
   FOR each carrying contribution not in omitted_optional:
      outcome = machine_sorter.route(edge, producer bytes, container)
      record EdgeCheck outcome routed, blocked, or routing-error
      IF outcome = routing-error:
         stage schedule = routing-error; no run_id; stop
      IF outcome = blocked AND the requirement is required:
         stage schedule = blocked; no run_id; stop
      IF outcome = blocked AND the requirement is optional:
         omit that field; record the optional-absence note
      IF outcome = routed:
         CHECK-EDGE:
            X.V1 source SHA and, for upstream, published run
            X.V2 source table and unique source key
            X.V3 copied values equal source values
            X.V4 KeyPart kinds match
            interface versions, units U1/U2, recorded assumptions
         IF any check failed:
            stage schedule = routing-error; no run_id; stop
         append the routed contribution
   assembled = machine_sorter.assemble(contributions, stage context, container)
   IF assembled is unauthorized-writer or contribution-conflict
      OR request-level SORT failed:
      stage schedule = routing-error; no run_id; stop
   stored = machine_sorter.store(role=input, offered assembled bytes, ...)
   IF stored.status ≠ accepted:
      stage schedule = routing-error; no run_id; stop
   return stored input bytes
```

## Invoke

```
PROCEDURE invoke_stage(stage, input_bytes, config):
   # §G.5.10 D OP.RUN. §F.2.6 E-B, E-C, E-E. INFRA-02 accepted interface.
   call = machine_runner.call_record(... from the call manifest ...)
   IF call is CallerFault:
      return refuse_configuration("unusable call record")
   findings = runner.verify_artifact(call)
   prepared = runner.prepare(call, input_bytes, timeout_ms, call_digest)
   IF prepared.invocation is None:
      # run_id was allocated and the run was not sealed
      stage schedule = failed; record run_id; stop
   record EdgeCheck.to_run = prepared.run_id
      # P10.V4: only after prepare
   result = runner.execute(prepared.run_id)
   IF result.status ≠ ok:
      stage schedule = failed; record execution status; stop
      # timeout, crash, stale-output, invalid-output, artifact-refused, ...
   stored = machine_sorter.store(role=output, runner, result,
                                 expected_invocation, ...)
   IF stored.status ≠ accepted:
      stage schedule = failed; publication refused; stop
   stage schedule = completed
   record run_id, execution ok, publication accepted
   return published output bytes
```

The coordinator does not inspect a mathematical payload except to pass verified bytes to INFRA-03. A defined mathematical non-existence is exit 0 from the component (§F.2.6 E-C). PROJECT-10 later classifies a required blocked route as `blocked` (P10.V3). The runner does not make that classification.

## One machine run

```
PROCEDURE run_machine(request, config):
   # §G.5.10 command machine. Engineering decision ED-3.
   opened = open_configuration(config)
   IF opened is ConfigurationRefusal: return that refusal
   bound = bind_stage_plan(...)
   IF bound is ConfigurationRefusal: return that refusal
   order = schedule_order(...)
   recorded = {}
   FOR each stage in order:
      IF bind_stage_plan already marked the stage routing-error:
         record that schedule; CONTINUE
      effect = apply_requirements(stage, recorded)
      IF effect is not-run or blocked:
         record that schedule, no run_id; CONTINUE
      gate = availability_gate(stage, mode, registry)
      IF gate is not-run:
         record not-run, no run_id; CONTINUE
      FOR each required producer section:
         bytes = load_producer(..., trusted_head from config or previous report)
         IF load refused: record routing-error; CONTINUE to record and stop dependants
      input = build_input(...)
      IF input failed: record that schedule; CONTINUE
      invoke_stage(...)
      recorded[stage] = schedule
   status = machine_status(recorded)
      # complete: every stage completed
      # complete-with-nonexistence: some blocked or optional absence
      #   only because of mathematical non-existence, and nothing failed
      # incomplete: any routing-error, failed, or not-run caused by a defect
      # unavailability and not-integrated are defects for this count
      # Engineering decision ED-9
   report.assumptions = A1, A2, A3, A4, A5, A6
   report.limitations = abstract model only; no audio; no narrative meaning;
                        no RH claim; coordinator acceptance is not F.8;
                        fixture mode is not real integration;
                        current V2 has no integrated mathematical artifact
   report.ledger_head = current section-ledger head digest
   report.mode = mode
   report.availability = the nine positions
   return MachineReport
```

## Restart

```
PROCEDURE recover(section_root, trusted_head, container):
   # §G.4.4.13 after a restart. CR-17. SS-3, SS-6.
   # HMAC keys of a previous process are not used.
   IF trusted_head is absent:
      return refusal; truncation cannot be detected
   FOR each section the coordinator needs:
      outcome = load_producer(section, trusted_head, container)
      IF refused: do not use the bytes
   leftover temps are untrusted and are not treated as sections
   a stale lock is ledger-busy and is not removed
   a section-unrecorded instance is not reused; a new run is required
   return verified sections or the refusal
```

## Fixture identity

```
PROCEDURE assert_fixture_identity(process, mode):
   # Assignment 16 item 5. Engineering decision ED-11.
   IF mode = real AND process is marked fixture:
      refuse; a fixture cannot satisfy real integration
   IF mode = fixture AND process is not marked fixture:
      refuse; a real artifact is not silently used as a fixture
   fixture outputs keep origin fixture in SourceRef
   fixture completions do not set availability to integrated
```

## What this pseudocode does not do

It does not call `project01_ordered_units`. It does not compute a fit, a merger, a trajectory, a divisor, a journey, an outcome, or a projection. It does not invent a `run_id` for a stage that did not run. It does not treat a fixture report as §F.8 acceptance. It does not change an accepted infrastructure interface.
