# PROJECT-10 Integrated Coordinator — pseudocode

**Status: proposed design revision for Assignment 16A. Not an acceptance of a program.** No PROJECT-10 Python exists. ChatGPT's flowchart is an independent reading of the README. It is not derived from this file. The Assignment 16 pseudocode is preserved in [`previous/assignment-16/PSEUDOCODE.md`](previous/assignment-16/PSEUDOCODE.md).

Each step cites a governing passage or is marked **Engineering decision**. The coordinator performs no mathematical operation, converts no unit, guesses no missing value, and overwrites no conflicting record.

## Shared values

```
PROCEDURE refuse_configuration(reason):
   # §G.5.10 F. Engineering decision ED-3, ED-5.
   return ConfigurationRefusal(reason)

PROCEDURE reject_input(reason):
   # §G.4.3. Engineering decision ED-13.
   return InputRejection(reason)

schedule values are exactly:
   completed, blocked, not-run, routing-error, failed
   # §G.5.10 B.

a blocked, not-run, or routing-error stage has no Stage.run_id.
   # P10.V4.
```

## Open configuration

```
PROCEDURE open_configuration(config):
   # Engineering decision ED-5. §F.2.6 E-E. F-17.
   IF config is missing a required trusted field:
      return refuse_configuration("incomplete trusted configuration")
   IF timeout_ms is not an integer from 1 through 86400000:
      return refuse_configuration("timeout")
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
   IF the planned architecture inventory is missing:
      return refuse_configuration("planned inventory missing")
   return opened configuration
```

## Admit the request

```
PROCEDURE admit_request(request_bytes, config):
   # C1. §G.4.3. §G.5.10. Engineering decision ED-13.
   decoded = machine_exchange.decode_document(request_bytes, machine_request_registry)
   IF decoded is a Rejection:
      return reject_input("malformed MachineRequest")
   IF request.edges SHA ≠ trusted edge-rule SHA:
      return reject_input("edge rule set not approved")
   FOR each fixture document named by SHA:
      IF fingerprint_of_bytes(fixture bytes) ≠ named SHA:
         return reject_input("fixture identity mismatch")
      IF machine_exchange.decode_document(fixture bytes, registry) is a Rejection:
         return reject_input("malformed fixture")
   return decoded request
```

## StagePlan binding

```
PROCEDURE bind_stage_plan(plan, requirements, inventory, edges, mode):
   # CR-16, F-7, F-18. P10-D01. Engineering decision ED-7, ED-14.
   IF plan is empty:
      return reject_input("empty StagePlan")
   IF a StagePlan or StageRequirement primary key is duplicated:
      return reject_input("duplicate key")
   FOR each StagePlan row:
      IF component or command is absent from the planned architecture inventory:
         return reject_input("unknown command")
      IF mode of a fixture plan does not match the fixture registry:
         return reject_input("fixture scope")
   FOR each StageRequirement row:
      IF requires_stage is absent from the same plan and fixture_id:
         return reject_input("missing producer stage")
      IF edge_id is absent from the approved edge set:
         return reject_input("unknown edge")
      IF producer component, command, or bundle ≠ producer stage:
         return reject_input("producer endpoint mismatch")
      IF consumer command or bundle ≠ planned stage:
         return reject_input("edge consumer mismatch")
      IF requirement.mode ≠ approved edge policy:
         return reject_input("downgraded or mismatched mode")
   FOR each planned command:
      IF an applicable carrying edge, including optional, has no requirement
         and no authorized fixture contributor:
         return reject_input("missing contributor")
   IF the requirement graph is not a command-level DAG subset of §F.1.1 / §G.3 / §G.6:
      return reject_input("plan violates dependency graph")
   # I-16 is not a carrying edge. BUNDLED is a manifest prerequisite.
   # VERIFY is never scheduled as DATA.
   return the bound plan
```

## Schedule order

```
PROCEDURE schedule_order(plan, requirements):
   # §G.5.10 D. Engineering decision ED-14.
   # Topological order. Ready-stage ties: fixture_id, project number, command, stage_id.
   return the ordered stage list
```

## Requirement evaluation

```
PROCEDURE requirement_effect(requirement, producer_schedule):
   # §G.5.10 optional-dependency table.
   IF requirement.mode = required:
      IF producer_schedule = blocked: return blocked
      IF producer_schedule in (not-run, routing-error, failed): return not-run
      IF producer_schedule = completed: return proceed
   IF requirement.mode = optional:
      IF producer_schedule = completed: return proceed-with-input
      IF producer_schedule = blocked: return proceed-without-input
      IF producer_schedule in (not-run, routing-error, failed): return not-run

PROCEDURE apply_requirements(stage, recorded_schedules):
   # Evaluate every requirement. Defect wins over absence. ED-14.
   effects = every requirement_effect
   IF any effect = not-run: return not-run, blocked_by that producer
   IF any effect = blocked: return blocked, blocked_by that producer
   return proceed, omitted optional absences
```

## Availability gate

```
PROCEDURE availability_gate(stage, mode, registry, inventory):
   # ED-4, ED-9, ED-11, ED-12.
   IF command is absent from inventory:
      return reject_input("unknown command")
      # This path is already closed by bind_stage_plan.
   state = registry[stage.component, stage.command, mode]
   IF mode = real AND state ≠ integrated:
      return not-run, reason unavailable or not-integrated
   IF mode = fixture AND state ≠ fixture-only:
      return not-run, reason "no fixture process registered"
   return proceed
```

## Load

```
PROCEDURE load_section(ruleset_id, bundle, instance_id, trusted_head, container):
   # §G.4.4.13. CR-17. ED-10. P10-D06.
   outcome = machine_sorter.load(ruleset_id, bundle, instance_id, section_root,
                                 trusted_head, rule_bytes, architecture_bytes,
                                 rules_sha256, architecture_sha256)
   IF outcome is not StoreOutcome with status accepted:
      refuse consumption
   IF outcome.head ≠ trusted_head:
      refuse consumption
   return outcome.document.canonical
```

## Route every eligible contribution

```
PROCEDURE route_contributions(stage, producers, fixtures, container):
   # C3. P10-D04. G.6. X.V1–X.V4.
   outcomes = []
   FOR each carrying requirement or fixture contribution:
      bytes = verified producer or fixture bytes
      outcome = machine_sorter.route(bytes, edge_id, source_context,
                                     rule_bytes, architecture_bytes,
                                     rules_sha256, architecture_sha256, caller)
      record the actual outcome
      classify:
         routed only if RouteOutcome.complete and every applicable check passed
         blocked only if producer identity and bytes were verified
            and the mathematical precondition failed
         otherwise routing-error
      record EdgeCheck and seven EdgeCheckItem rows after that classification
      unperformed checks: passed false, detail "not-performed"
      outcomes.append(classified)
   # Evaluate every present eligible route before choosing the stage schedule.
   IF any required or optional route is routing-error:
      return routing-error
   IF any required route is blocked:
      return blocked
   omit optional blocked fields and record the note
   return routed contributions
```

## Assemble and store input

```
PROCEDURE build_input(stage, present_sources, required_ids, container):
   # P10-D05. Accepted assemble and store signatures.
   assembled = machine_sorter.assemble(present_sources, required_ids,
                                       rule_bytes, architecture_bytes,
                                       rules_sha256, architecture_sha256,
                                       StageContext(bundle, caller, command))
   IF assembled is not a complete routed Sort/Route outcome:
      return routing-error
   stored = machine_sorter.store("input",
                                 fixture_or_edge_bytes=original contributor bytes,
                                 source_context=trusted WriterContext,
                                 offered_bytes=None,
                                 section_root=section_root,
                                 rule_bytes, architecture_bytes,
                                 rules_sha256, architecture_sha256,
                                 contributions=original (context, bytes) pairs)
   IF stored.status ≠ accepted:
      return routing-error
   require current trusted head extends to stored.head
   persist the new trusted head
   instance_id = ledger entry of stored.seq
   bytes = load_section(..., instance_id, stored.head, container)
   IF SHA-256(bytes) ≠ stored.sha256:
      return routing-error
   return bytes
```

A destination request offered as the original contributor bytes is refused. STORE rederives the request.

## Invoke

```
PROCEDURE invoke_stage(stage, input_bytes, config):
   # C4. P10-D03. Accepted runner interface.
   call = machine_runner.call_record(... eleven fields from the call manifest ...)
   IF call is CallerFault:
      return refuse_configuration or reject_input according to the fault cause
   digest = machine_runner.call_digest(call)
   findings = runner.verify_artifact(call)
   record findings
   prepared = runner.prepare(call, input_bytes, timeout_ms, digest)
   IF prepared raises CallerFault:
      return refuse without inventing a run_id
   IF prepared.invocation is None:
      # ED-15. Do not execute. Do not invent a ten-status value.
      record attempt diagnostic: consumed allocation id, findings
      stage schedule = not-run
      reason = prepare-refused
      Stage.run_id absent
      no EdgeCheck.to_run
      return
   attach to_run to routed actual edges
   result = runner.execute(prepared.run_id)
   IF result.status ≠ ok:
      stage schedule = failed
      run_id = prepared.run_id
      execution = result.status
      publication = refused
      note: publication not attempted
      return
   offered = ordinary output bytes of the sealed result
   IF SHA-256(offered) ≠ result.output_sha256:
      stage schedule = failed; publication refused; return
   stored = machine_sorter.store("output",
                                 runner, result, offered, prepared.invocation,
                                 section_root, rule_bytes, architecture_bytes,
                                 rules_sha256, architecture_sha256)
   IF stored.status ≠ accepted:
      stage schedule = failed; execution ok; publication refused; return
   require stored.head extends the trusted head
   persist the new trusted head
   verify LOAD of the output instance
   verify output SourceRefs against original source rows
   stage schedule = completed
   execution = ok
   publication = accepted
```

STORE calls `runner.publish`. The coordinator does not publish to the final section.

## One machine run

```
PROCEDURE run_machine(request_bytes, config):
   opened = open_configuration(config)
   IF opened is ConfigurationRefusal: return that refusal
   request = admit_request(request_bytes, config)
   IF request is InputRejection: return that rejection
   bound = bind_stage_plan(...)
   IF bound is InputRejection: return that rejection
   order = schedule_order(...)
   recorded = {}
   FOR each stage in order:
      effect = apply_requirements(stage, recorded)
      IF effect is not-run or blocked:
         record that schedule; CONTINUE
      gate = availability_gate(...)
      IF gate is not-run:
         record own-absence reason; CONTINUE
      route_contributions(...)
      IF routing-error or blocked: record; CONTINUE
      input = build_input(...)
      IF input failed: record routing-error; CONTINUE
      invoke_stage(...)
      recorded[stage] = schedule
   status = machine_status(recorded)
      # incomplete if any defect or unavailable not-run
      # complete-with-nonexistence if blocked or optional absence and no defect
      # complete if every stage completed and no optional absence
   report.assumptions = full A1–A6 statements
   report.limitations = abstract model; no audio; no narrative; no RH claim;
                        fixture mode is not real integration;
                        coordinator acceptance is not F.8
   validate canonical MachineReport
   return MachineReport
```

## Restart

```
PROCEDURE recover(section_root, trusted_head, container):
   # C5. CR-17. SS-3, SS-6.
   IF trusted_head is absent:
      return refusal
   FOR each needed section:
      load_section(..., trusted_head, container)
      IF refused: do not use the bytes
   leftover temps are untrusted
   a stale lock is ledger-busy and is not removed
   a section-unrecorded instance is not reused
   return verified sections or the refusal
```

## Fixture identity

```
PROCEDURE assert_fixture_identity(process, mode, registry):
   # P10-D07. G.1.4.
   IF mode = real AND registry marks the process fixture:
      refuse
   IF mode = fixture AND registry does not mark the process fixture:
      refuse
   direct fixture input rows keep origin fixture and no source_run
   routed published outputs keep origin upstream, actual source_run, and digest
```

## What this pseudocode does not do

It does not call `project01_ordered_units`. It does not compute a mathematical result. It does not invent a `run_id` for a stage that did not seal an invocation. It does not treat a fixture report as §F.8 acceptance. It does not change an accepted infrastructure interface.
