# PROJECT-10 Integrated Coordinator — pseudocode

**Status: proposed design revision for Assignment 16B. Not an acceptance of a program.** No PROJECT-10 Python exists. ChatGPT's flowchart is an independent reading of the README. It is not derived from this file. The Assignment 16 pseudocode is preserved in [`previous/assignment-16/PSEUDOCODE.md`](previous/assignment-16/PSEUDOCODE.md). The Assignment 16A pseudocode is preserved in [`previous/assignment-16a/PSEUDOCODE.md`](previous/assignment-16a/PSEUDOCODE.md).

Each step cites a governing passage or is marked **Engineering decision**. The coordinator performs no mathematical operation, converts no unit, guesses no missing value, and overwrites no conflicting record.

## Shared values

```
PROCEDURE refuse_configuration(reason):
   # §G.5.10 F. Engineering decision ED-3, ED-5.
   return ConfigurationRefusal(reason)

PROCEDURE reject_input(reason):
   # §G.4.3. Engineering decision ED-13.
   return InputRejection(reason)

PROCEDURE refuse_trust(reason, evidence):
   # B3. Engineering decision ED-18.
   # No completed MachineReport. Scheduling stops.
   return TrustRefusal(reason, evidence)

schedule values are exactly:
   completed, blocked, not-run, routing-error, failed
   # §G.5.10 B.

a blocked, not-run, or routing-error stage has no Stage.run_id.
   # P10.V4.
```

## Open configuration

```
PROCEDURE open_configuration(config):
   # Engineering decision ED-5, ED-19. §F.2.6 E-E. F-17.
   IF config is missing a required trusted field:
      return refuse_configuration("incomplete trusted configuration")
   IF timeout_ms is not an integer from 1 through 86400000:
      return refuse_configuration("timeout")
   IF section_root fails the runner lexical check:
      return refuse_configuration("unsafe section root")
   rules = machine_sorter.read_rules(coordinator_rule_bytes)
   IF rules is an exchange rejection:
      return refuse_configuration("rule document rejected")
   architecture = machine_sorter.read_rules(coordinator_architecture_bytes)
   IF architecture is an exchange rejection:
      return refuse_configuration("architecture document rejected")
   IF SHA-256 of either coordinator document ≠ its trusted digest:
      return refuse_configuration("ruleset-not-approved")
   checks = machine_sorter.check(coordinator_rule_bytes, coordinator_architecture_bytes)
   IF checks did not pass:
      return refuse_configuration("rule check failed")
   IF mode = fixture:
      repeat the same pin and check steps for the test-only container
   IF the planned architecture inventory is missing:
      return refuse_configuration("planned inventory missing")
   # T01 does not decode absent PROJECT-02 through PROJECT-09 containers.
   return opened configuration
```

## Admit the request

```
PROCEDURE admit_request(request_bytes, config):
   # C1. §G.4.3. §G.5.10. Engineering decision ED-13.
   registry = machine_sorter.generate(coordinator rules)["MachineRequest"]
   decoded = machine_exchange.decode_document(request_bytes, registry)
   IF decoded is a Rejection:
      return reject_input("malformed MachineRequest")
   IF request.edges SHA ≠ trusted edge-rule SHA:
      return reject_input("edge rule set not approved")
   FOR each FixtureRef row:
      IF fingerprint_of_bytes(fixture bytes) ≠ document_sha256:
         return reject_input("fixture identity mismatch")
      IF the named fixture document is malformed:
         return reject_input("malformed fixture")
   # Real-mode T01 may have an empty fixtures table.
   return decoded request
```

## StagePlan binding

```
PROCEDURE bind_stage_plan(plan, requirements, inventory, edges, mode):
   # CR-16, F-7, F-18. P10-D01. B1. Engineering decision ED-7, ED-14, ED-19, ED-22.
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
      IF stage_id is absent from the same plan and fixture_id:
         return reject_input("missing consumer stage")
      IF requires_stage is absent from the same plan and fixture_id:
         return reject_input("missing producer stage")
      IF edge_id is absent from the approved edge set:
         return reject_input("unknown edge")
      IF producer component, command, or bundle ≠ producer stage:
         return reject_input("producer endpoint mismatch")
      IF consumer component, command, or bundle ≠ planned stage:
         return reject_input("edge consumer mismatch")
      IF requirement.mode ≠ approved edge policy:
         return reject_input("downgraded or mismatched mode")
      IF another requirement names the same fixture_id, edge_id, and consumer stage:
         return reject_input("duplicate carrying edge")
   FOR each planned command:
      applicable = carrying edges of that command from the approved architecture
      IF an applicable carrying edge, including optional, has no requirement
         and no authorized fixture contributor:
         return reject_input("missing contributor")
      IF the command is available AND a required field has no DATA edge
         and no authorized fixture contributor:
         return reject_input("missing contributor")
      # ED-23. An unavailable or not-integrated command does not require
      # a runtime container or a fabricated fixture document.
      IF two contributors claim the same field:
         return reject_input("duplicate contributor")
      IF a fixture contributor is offered for a required real upstream run:
         return reject_input("fixture cannot replace real upstream")
   IF the requirement graph is not a command-level DAG subset of §F.1.1 / §G.3 / §G.6:
      return reject_input("plan violates dependency graph")
   # I-16 is not a carrying edge. BUNDLED is a manifest prerequisite.
   # VERIFY is never scheduled as DATA.
   # Applicability comes from the approved architecture, not caller choice.
   return the bound plan
```

## Schedule order

```
PROCEDURE schedule_order(plan, requirements):
   # §G.5.10 D. Engineering decision ED-14.
   # Topological order. Ready-stage ties: fixture_id, project number, command, stage_id.
   return the ordered stage list
```

## Availability gate

```
PROCEDURE availability_gate(stage, mode, registry, inventory):
   # ED-4, ED-9, ED-11, ED-12. B1.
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

PROCEDURE apply_producer_defects(stage, recorded_schedules):
   # Evaluate every requirement. Defect wins over absence. ED-14. B1.
   # Called only after the consumer itself is available.
   effects = every requirement_effect
   IF any effect = not-run:
      blocked_by = first such producer in ED-14 order
      return not-run, blocked_by
   # A required producer whose schedule is blocked is not routed.
   # That mathematical block is applied only after every eligible route.
   return proceed, producers whose schedule is completed,
          required producers whose schedule is blocked,
          optional blocked absences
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

## Trust transaction

```
PROCEDURE verify_head_before_store(section_root, trusted_seq, trusted_head):
   # B3. ED-18. Accepted ledger schema and runner path policy.
   IF trusted record is empty genesis:
      IF any ledger entry exists OR an unanchored chain exists:
         return refuse_trust("unexpected store", evidence)
      return proceed
   decode committed ledger with machine_sorter.schemas.ledger_schema
   apply no-link, no-hard-link, no-special-file, forward-slash checks
   IF current seq ≠ trusted_seq OR current head ≠ trusted_head:
      return refuse_trust("stale truncated or unanchored store", evidence)
   return proceed

PROCEDURE verify_append_and_readback(stored, previous_seq, previous_head, container):
   # B3. ED-18.
   IF stored is not StoreOutcome OR stored.status ≠ accepted:
      return the classified refusal
   entry = ledger entry at stored.seq
   IF stored.seq ≠ previous_seq + 1:
      return refuse_trust("unexpected sequence", evidence)
   IF entry hash ≠ stored.head:
      return refuse_trust("head mismatch", evidence)
   IF previous_head is genesis:
      require previous_entry_sha256 absent
   ELSE require previous_entry_sha256 = previous_head
   require expected bundle, ruleset, writer, digest, size, instance identity
   bytes = load_section(..., entry.instance_id, stored.head, container)
   IF SHA-256(bytes) ≠ stored.sha256:
      return refuse_trust("read-back mismatch", evidence)
   persist the external trust record only now
   update in-memory head and sequence
   return bytes
```

## Route every eligible contribution

```
PROCEDURE route_contributions(stage, producers, fixtures, container):
   # C3. P10-D04. G.6. X.V1–X.V4. B1. B2.
   outcomes = []
   FOR each direct fixture contribution:
      validate fixture bytes and fixture WriterContext
      record Contribution outcome
      # No EdgeCheck. No from_run. Not an edge.
   FOR each carrying requirement whose producer completed:
      bytes = verified producer bytes
      outcome = machine_sorter.route(bytes, edge_id, source_context,
                                     rule_bytes, architecture_bytes,
                                     rules_sha256, architecture_sha256, caller)
      record the actual outcome
      classify:
         routed only if type is RouteOutcome AND RouteOutcome.complete
            AND every applicable G.6 check passed
         blocked only if producer identity and bytes were verified
            AND the approved edge condition failed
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
   return routed contributions and fixture contributions
```

## Assemble and store input

```
PROCEDURE build_input(stage, present_sources, required_ids, container):
   # P10-D05. B2. Accepted assemble and store signatures.
   assembled = machine_sorter.assemble(present_sources, required_ids,
                                       rule_bytes, architecture_bytes,
                                       rules_sha256, architecture_sha256,
                                       StageContext(bundle, caller, command))
   IF assembled is not SortOutcome OR assembled.accepted is not true:
      return routing-error
   # SortOutcome has document_bytes. It has no complete property.
   refuse = verify_head_before_store(...)
   IF refuse: return refuse
   IF one fixture contributor:
      context = fixture WriterContext
      contributions omitted
   ELSE IF one edge contributor:
      context = edge WriterContext
      contributions omitted
   ELSE:
      context = assembled WriterContext listing every contributor
      contributions = original (context, bytes) pairs or PresentSource values
   stored = machine_sorter.store(
      "input",
      fixture_or_edge_bytes=original contributor bytes,
      source_context=context,
      offered_bytes=assembled.document_bytes,
      section_root=section_root,
      rule_bytes=rule_bytes,
      architecture_bytes=architecture_bytes,
      rules_sha256=rules_sha256,
      architecture_sha256=architecture_sha256,
      contributions=contributions)
   IF stored is not StoreOutcome:
      return routing-error
   return verify_append_and_readback(stored, previous_seq, previous_head, container)
```

A destination request offered as the original contributor bytes is refused. STORE rederives the request. When every edge is optional and absent, `present_sources` contains only the eligible direct fixture input. Required data that is absent is a refusal.

## Invoke

```
PROCEDURE invoke_stage(stage, input_bytes, config):
   # C4. P10-D03. B2. Accepted runner interface.
   TRY:
      call = machine_runner.call_record(
         approved_root=..., artifact_path=..., artifact_version=...,
         command=..., component=..., executable_path=...,
         interface_version=..., manifest_path=..., manifest_sha256=...,
         schema=..., schema_version=...)
   EXCEPT CallerFault:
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
      # Non-ok results have no trusted output.
      return
   offered = ordinary bytes of prepared.invocation.work_directory + "/output.json"
   IF SHA-256(offered) ≠ result.output_sha256:
      stage schedule = failed; execution = ok; publication refused; return
   IF output SourceRefs do not match the original loaded rows:
      stage schedule = failed; execution = ok; publication refused; return
   refuse = verify_head_before_store(...)
   IF refuse: return refuse
   stored = machine_sorter.store(
      "output",
      runner=runner,
      result=result,
      offered_bytes=offered,
      expected_invocation=prepared.invocation,
      section_root=section_root,
      rule_bytes=rule_bytes,
      architecture_bytes=architecture_bytes,
      rules_sha256=rules_sha256,
      architecture_sha256=architecture_sha256)
   IF stored is StoreOutcome with status publication OR stored.status ≠ accepted:
      stage schedule = failed; execution ok; publication refused; return
   bytes = verify_append_and_readback(...)
   IF bytes is TrustRefusal:
      stop; do not mark completed; return the refusal
   stage schedule = completed
   execution = ok
   publication = accepted
```

STORE calls `runner.publish`. The coordinator does not publish to the final section. A post-ok pre-publication defect is `failed` with execution `ok` and publication `refused`.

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
      gate = availability_gate(...)
      IF gate is not-run:
         record own-absence reason; blocked_by absent; CONTINUE
      effect = apply_producer_defects(stage, recorded)
      IF effect is not-run:
         record not-run and blocked_by; CONTINUE
      routed = route_contributions(...)
      IF routed is routing-error: record; CONTINUE
      # Every eligible completed producer was routed first.
      # A required blocked producer schedule, or a required blocked route,
      # then makes the consumer blocked. Defect already won above.
      IF routed is blocked OR any required producer schedule is blocked:
         record blocked and blocked_by the first such producer in ED-14 order
         CONTINUE
      input = build_input(...)
      IF input is TrustRefusal: return that refusal
      IF input failed: record routing-error; CONTINUE
      result = invoke_stage(...)
      IF result is TrustRefusal: return that refusal
      recorded[stage] = schedule
   status = machine_status(recorded)
      # incomplete if any defect or unavailable not-run
      # complete-with-nonexistence if blocked or optional absence and no defect
      # complete if every stage completed and no optional absence
   report.assumptions = full A1–A6 statements
   report.limitations = abstract model; no audio; no narrative; no RH claim;
                        fixture mode is not real integration;
                        coordinator acceptance is not F.8
   validate canonical MachineReport by decode and sort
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

It does not call `project01_ordered_units`. It does not compute a mathematical result. It does not invent a `run_id` for a stage that did not seal an invocation. It does not treat a fixture report as §F.8 acceptance. It does not change an accepted infrastructure interface. It does not treat `call_record` as returning `CallerFault`. It does not treat `assemble` as returning `RouteOutcome.complete`.
