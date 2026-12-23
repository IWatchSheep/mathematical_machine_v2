# PROJECT-10 Integrated Coordinator — pseudocode

**Status: approved design for Assignment 17, including ChatGPT's two binding implementation clarifications.** The Author accepted the PROJECT-10 design on 2026-12-22 and authorized Assignment 17. ChatGPT's flowchart is an independent reading of the README. It is not derived from this file. The Assignment 16 pseudocode is preserved in [`previous/assignment-16/PSEUDOCODE.md`](previous/assignment-16/PSEUDOCODE.md). The Assignment 16A pseudocode is preserved in [`previous/assignment-16a/PSEUDOCODE.md`](previous/assignment-16a/PSEUDOCODE.md). The Assignment 16B pseudocode is preserved in [`previous/assignment-16b/PSEUDOCODE.md`](previous/assignment-16b/PSEUDOCODE.md). The Assignment 16C pseudocode is preserved in [`previous/assignment-16c/PSEUDOCODE.md`](previous/assignment-16c/PSEUDOCODE.md). The Assignment 17 registry-handoff and C4 snapshot amendments below are the frozen implementation contract. This file does not authorize a commit, a push, a command-line program, or an executable.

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
   # B3. C4. Engineering decision ED-18.
   # No completed MachineReport. Scheduling stops. Evidence is preserved.
   return TrustRefusal(reason, evidence)

schedule values are exactly:
   completed, blocked, not-run, routing-error, failed
   # §G.5.10 B.

a blocked, not-run, or routing-error stage has no Stage.run_id.
   # P10.V4.
```

## Registry handoff

```
PROCEDURE generated_registry(rule_document, bundle):
   # C2. Accepted generate and registry_for. Engineering decision ED-25.
   # Assignment 17 clarification 1. machine_sorter.generate is an exported
   # function. It has no registry_for attribute.
   IF type of rule_document is not Document:
      return refuse_configuration("trusted rule document is not Document")
   registries = machine_sorter.generate(rule_document)
   IF type of registries is RegistryFault:
      return refuse_configuration("trusted registry fault")
   IF type of registries is not a mapping OR bundle is absent from registries:
      return refuse_configuration("trusted registry fault")
   registry = registry_for(registries, bundle)
   # registry_for is imported from machine_sorter.generate.
   # generate(...)[bundle] is a schema record, not a registry.
   # registry_for returns the accepted decoded-rule registry tuple.
   IF type of registry is RegistryFault:
      return refuse_configuration("trusted registry fault")
   return registry

PROCEDURE decode_exact(document_bytes, registry):
   decoded = machine_exchange.decode_document(document_bytes, registry)
   IF type of decoded is RegistryFault:
      return refuse_configuration("trusted registry fault")
   IF type of decoded is not Document:
      return decoded
   return decoded
```

A `RegistryFault` is a returned record, not an Exception subclass. It is not caught as an exception. Return types are handled before any field is read. A `RegistryFault` from trusted configuration is a configuration refusal. It is not a malformed user request. `ConfigurationRefusal` is propagated through `run_machine`. No field of a decoded document is read until the value is exactly `Document`. Coordinator request and report schemas belong to the coordinator container. Fixture-mode generate produces only the actual test-only bundles. It does not request nonexistent `MachineRequest` or `MachineReport` bundles from the test-only container.

## Open configuration

```
PROCEDURE open_configuration(config):
   # Engineering decision ED-5, ED-19, ED-24. §F.2.6 E-E. F-17. C1.
   IF config is missing a required trusted field:
      return refuse_configuration("incomplete trusted configuration")
   IF timeout_ms is not an integer from 1 through 86400000:
      return refuse_configuration("timeout")
   IF section_root fails the runner lexical check:
      return refuse_configuration("unsafe section root")
   rules = machine_sorter.read_rules(coordinator_rule_bytes)
   IF type of rules is not Document:
      return refuse_configuration("rule document rejected")
   architecture = machine_sorter.read_rules(coordinator_architecture_bytes)
   IF type of architecture is not Document:
      return refuse_configuration("architecture document rejected")
   IF SHA-256 of either coordinator document ≠ its trusted digest:
      return refuse_configuration("ruleset-not-approved")
   checks = machine_sorter.check(coordinator_rule_bytes, coordinator_architecture_bytes)
   IF checks did not pass:
      return refuse_configuration("rule check failed")
   request_registry = generated_registry(rules, "MachineRequest")
   report_registry = generated_registry(rules, "MachineReport")
   IF either registry is ConfigurationRefusal:
      return that refusal
   IF mode = fixture:
      repeat the same pin and check steps for the test-only container
      generate the test-only registries for the actual fixture bundles only
      # The test-only container has no MachineRequest or MachineReport bundle.
   IF the planned architecture inventory is missing:
      return refuse_configuration("planned inventory missing")
   IF SHA-256 of the actual planned-inventory bytes ≠ trusted inventory digest:
      return refuse_configuration("planned inventory not approved")
   # A one-byte inventory change is refused even when request.edges is
   # rewritten to match the changed bytes. The trusted digest is external.
   # T01 does not decode absent PROJECT-02 through PROJECT-09 containers.
   return opened configuration
```

## Admit the request

```
PROCEDURE admit_request(request_bytes, config):
   # C1. C2. §G.4.3. §G.5.10. Engineering decision ED-13, ED-25.
   decoded = decode_exact(request_bytes, request_registry)
   IF decoded is ConfigurationRefusal:
      return that refusal
   IF type of decoded is not Document:
      return reject_input("malformed MachineRequest")
   # Field reads begin only after the exact Document check.
   IF request.edges SHA ≠ trusted edge-rule SHA:
      return reject_input("edge rule set not approved")
   # Real mode: trusted edge-rule SHA is the trusted inventory digest,
   # not a digest recomputed from possibly mutated inventory bytes.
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
   # CR-16, F-7, F-18. P10-D01. B1. C1. C3.
   # Engineering decision ED-7, ED-14, ED-19, ED-22, ED-23.
   IF plan is empty:
      return reject_input("empty StagePlan")
   IF a StagePlan or StageRequirement primary key is duplicated:
      return reject_input("duplicate key")
   FOR each StagePlan row:
      IF component or command is absent from the planned architecture inventory:
         return reject_input("unknown command")
      IF stage_id does not name that one planned command:
         return reject_input("stage identity mismatch")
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
      # An available fixture command still requires every required field.
      # T28 O requires F1.ORequest seed. E-AO carries token only.
      # A missing O fixture is rejected here, before launch. It is not invented.
      IF two contributors claim the same field:
         return reject_input("duplicate contributor")
      IF a fixture contributor is offered for a required real upstream run:
         return reject_input("fixture cannot replace real upstream")
   IF the requirement graph is not a command-level DAG subset of §F.1.1 / §G.3 / §G.6:
      return reject_input("plan violates dependency graph")
   # I-16 is not a carrying edge. BUNDLED is a manifest prerequisite.
   # VERIFY is never scheduled as DATA.
   # Applicability comes from the approved architecture, not caller choice.
   # Project numbers are not stage identities. P05 trajectory and P05 census
   # are distinct planned commands.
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

## Path admission and ledger snapshot

```
PROCEDURE admit_section_paths(section_root):
   # C4. Assignment 17 clarification 2. ED-18. ED-27.
   # These checks run before STORE and again on STORE refusal.
   # Ordinary directories versus ordinary files, safe ancestors,
   # no links or hard links, and lock absence.
   IF section_root fails the runner lexical check:
      return refuse_trust("unsafe-path", evidence)
   walk every ancestor of section_root and of ledger/, sections/, and needed files
   IF any entry is a link, a hard link, a special file, or otherwise not ordinary:
      return refuse_trust(actual path status, evidence)
   IF ledger/.lock exists:
      return refuse_trust("ledger-busy", evidence)
   return proceed

PROCEDURE load_trusted_snapshot(section_root, trusted_seq, trusted_head):
   # C4. Use accepted verify_ledger_snapshot / load checks.
   # Do not parse trust text from a single head file.
   # verify_ledger_snapshot returns a mapping, None on an invalid chain,
   # or a path status string. It does not detect an orphan section or a lock.
   refuse = admit_section_paths(section_root)
   IF refuse: return refuse
   snapshot = accepted verify_ledger_snapshot(section_root)
   # No new public sorter operation is invented. Trust is not parsed from a single head file.
   IF snapshot is None:
      return refuse_trust("ledger-mismatch", evidence)
   IF snapshot is a path status string:
      return refuse_trust(actual status, evidence)
   IF snapshot is not a mapping:
      return refuse_trust("unable to verify store", evidence)
   derive current sequence and head from the verified mapping
   validate each committed-section file against ledger path, length, and digest
   validate each committed contributor sibling against its ledger reference
   enumerate ordinary final files and ledger evidence in the exclusive root
   IF an unexpected or orphan final section, entry, or sibling is present:
      return refuse_trust("orphan or unexpected store evidence", evidence)
   IF leftover temporary files or a stale lock are present:
      return refuse_trust("untrusted leftover evidence", evidence)
      # Leftovers are not reused, deleted, or repaired.
   IF trusted record is empty genesis:
      IF snapshot is nonempty OR any final section file exists:
         return refuse_trust("unexpected store", evidence)
      return proceed, empty snapshot
   IF snapshot sequence ≠ trusted_seq OR snapshot head ≠ trusted_head:
      return refuse_trust("stale truncated or unanchored store", evidence)
   return proceed, snapshot
```

Decode and load failures map to `TrustRefusal`. The coordinator does not adopt an unanchored disk head. Sequence and head equality alone is not the C4 trust boundary. An unchanged ledger with an orphan final section is `TrustRefusal`. Safe directory creation alone is not a successful section commit.

## Load

```
PROCEDURE load_section(ruleset_id, bundle, instance_id, trusted_head, container):
   # §G.4.4.13. CR-17. ED-10. P10-D06. C4.
   refuse = admit_section_paths(section_root)
   IF refuse: return refuse
   outcome = machine_sorter.load(ruleset_id, bundle, instance_id, section_root,
                                 trusted_head, rule_bytes, architecture_bytes,
                                 rules_sha256, architecture_sha256)
   IF outcome is not StoreOutcome with status accepted:
      return refuse_trust(actual load status or decode failure, evidence)
   IF outcome.head ≠ trusted_head:
      return refuse_trust("head mismatch", evidence)
   IF type of outcome.document is not Document:
      return refuse_trust("load decode failure", evidence)
   return outcome.document.canonical
```

## Trust transaction

```
PROCEDURE verify_head_before_store(section_root, trusted_seq, trusted_head):
   # B3. C4. ED-18.
   return load_trusted_snapshot(section_root, trusted_seq, trusted_head)

PROCEDURE inspect_store_outcome(stored, previous_seq, previous_head, container):
   # C4. A non-accepted STORE result does not bypass trust verification.
   # Accepted STORE can return not-accepted after a final-section hard link.
   # ledger-mismatch and ledger-busy are distinct outcomes.
   IF stored is an exception OR stored is not a classified STORE result:
      re-verify = load_trusted_snapshot(...)
      return refuse_trust("uncertain STORE", evidence)
   IF stored is StoreOutcome AND stored.status = accepted:
      return verify_append_and_readback(stored, previous_seq, previous_head, container)
   # Ordinary routing or publication refusal, including publication, not-accepted,
   # section-exists, hard-link, ledger-mismatch, and ledger-busy.
   re-verify = load_trusted_snapshot(section_root, previous_seq, previous_head)
   IF re-verify cannot establish the intact prior sequence and head:
      # uncertain append, orphan section or entry, unexpected sibling,
      # missing or modified committed file, I/O exception,
      # busy ledger preventing verification, or head mismatch
      return refuse_trust("prior state not intact", evidence)
   # Prior trusted state is intact. The ordinary refusal may be classified.
   # Do not delete or repair evidence.
   # An unchanged ledger with an orphan final section is TrustRefusal,
   # not an ordinary refusal. No completed report. No subsequent invocation.
   return the classified ordinary refusal

PROCEDURE verify_append_and_readback(stored, previous_seq, previous_head, container):
   # B3. C4. ED-18. Assignment 17 clarification 2.
   snapshot = load_trusted_snapshot after the accepted STORE, using stored.head
   # The candidate snapshot is verified in full. Exactly one append is required.
   entry = ledger entry at stored.seq from the verified snapshot
   IF stored.seq ≠ previous_seq + 1:
      return refuse_trust("unexpected sequence", evidence)
   IF entry hash ≠ stored.head:
      return refuse_trust("head mismatch", evidence)
   IF previous_head is genesis:
      require previous_entry_sha256 absent
   ELSE require previous_entry_sha256 = previous_head
   require expected bundle, ruleset, writer, digest, size, instance identity
   bytes = load_section(..., entry.instance_id, stored.head, container)
   IF bytes is TrustRefusal:
      return bytes
   IF SHA-256(bytes) ≠ stored.sha256:
      return refuse_trust("read-back mismatch", evidence)
   persist the external trust record only now
   IF the anchor write fails:
      return refuse_trust("anchor persistence failed", evidence)
   update in-memory head and sequence
   # Do not adopt an unanchored current head.
   return bytes
```

The same transaction is used for input STORE and output STORE, including a last-stage STORE. There is no later STORE that can mask a missing check.

**Engineering decision ED-18.** The coordinator owns one isolated section root and is the single writer. Pre-check and post-check verify that exclusive root. They do not claim protection against an uncontrolled concurrent writer.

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
   # P10-D05. B2. C4. Accepted assemble and store signatures.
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
   inspected = inspect_store_outcome(stored, previous_seq, previous_head, container)
   IF inspected is TrustRefusal: return inspected
   IF inspected is an ordinary refusal: return routing-error
   return inspected
```

A destination request offered as the original contributor bytes is refused. STORE rederives the request. When every edge is optional and absent, `present_sources` contains only the eligible direct fixture input. Required data that is absent is a refusal. T28 assembles `ORequest` from fixture seed and routed token. T05 assembles `ORequest` from fixture seed alone after optional `E-AO` is blocked.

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
   inspected = inspect_store_outcome(stored, previous_seq, previous_head, container)
   IF inspected is TrustRefusal:
      stop; do not mark completed; return the refusal
   IF inspected is an ordinary refusal:
      stage schedule = failed; execution ok; publication refused; return
   bytes = inspected
   stage schedule = completed
   execution = ok
   publication = accepted
```

STORE calls `runner.publish`. The coordinator does not publish to the final section. A post-ok pre-publication defect is `failed` with execution `ok` and publication `refused` only after prior trusted state is re-verified. If that prior state cannot be established, the result is `TrustRefusal`.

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
   # The last stage has no later STORE. Its STORE path was already verified.
   status = machine_status(recorded)
      # incomplete if any defect or unavailable not-run
      # complete-with-nonexistence if blocked or optional absence and no defect
      # complete if every stage completed and no optional absence
   report.assumptions = full A1–A6 statements
   report.limitations = abstract model; no audio; no narrative; no RH claim;
                        fixture mode is not real integration;
                        coordinator acceptance is not F.8
   encoded = encode MachineReport
   decoded = decode_exact(encoded, report_registry)
   IF type of decoded is not Document: refuse
   sort the canonical report
   return MachineReport
```

## Restart

```
PROCEDURE recover(section_root, trusted_head, container):
   # C5. CR-17. SS-3, SS-6. C4.
   refuse = admit_section_paths(section_root)
   IF refuse: return refuse
   IF trusted_head is absent:
      return refusal
   snapshot = load_trusted_snapshot(...)
   IF snapshot is TrustRefusal: return that refusal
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

It does not call `project01_ordered_units`. It does not compute a mathematical result. It does not invent a `run_id` for a stage that did not seal an invocation. It does not treat a fixture report as §F.8 acceptance. It does not change an accepted infrastructure interface. It does not treat `call_record` as returning `CallerFault`. It does not treat `assemble` as returning `RouteOutcome.complete`. It does not pass `generate(...)["MachineRequest"]` to `decode_document`. It does not call `machine_sorter.generate.registry_for`. It does not catch `RegistryFault` as an exception. It does not invent a missing `ORequest` fixture. It does not parse trust from a single head file. It does not treat sequence and head equality as proof that no orphan section exists. It does not reuse, delete, or repair leftover temps, stale locks, or orphan sections.
