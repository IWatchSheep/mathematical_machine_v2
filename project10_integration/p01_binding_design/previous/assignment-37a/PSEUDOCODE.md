# PROJECT-10 real-mode P01.count binding pseudocode

**Status: Assignment 37A design correction. Not approved. Not Python.** Each step cites a governing passage or is marked **Engineering decision**. The frozen coordinator pseudocode remains [`../design/PSEUDOCODE.md`](../design/PSEUDOCODE.md). This file records the proposed real-mode deltas. It does not edit production code. `FLOWCHART.md` is ChatGPT's independent reading of the governing statements. The Assignment 37 originals are preserved in [`previous/assignment-37/`](previous/assignment-37/). Where Assignment 37 and this revision differ, this revision governs.

The coordinator performs no mathematical operation. Math stays in the accepted executable. The sorter performs no mathematical computation. The runner executes. The coordinator schedules.

## Shared values

```
# Frozen PROJECT-10 schedule values remain:
#   completed, blocked, not-run, routing-error, failed
# A blocked, not-run, or routing-error stage has no Stage.run_id.
# A completed stage records run_id only after publication and trust.
# A failed executed stage records the actual run_id even if publication fails.
# ED-37-3. First real scope is P01.count, n = 6, p01.n6, source-free.
# ED-37-8. Bound MachineRequest identities are exact R02 and R03 only.

STANDIN_RUN = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
# Design-data stand-in only. Not a live runner allocation.
LOCAL_NORMALIZATION = "ffffffffffffffffffffffffffffffff"
# Library marker. Never a runner run_id.
REPORT_SORT_SENTINEL = "0" * 32
# Frozen report writer identity. Not a runner allocation.
R02_REQUEST = 3258 bytes, SHA-256 db81af5f5e6d72daff0848eec54070cc0dc51ea0d6e8d6c14b2a739c2ec88bc2
R03_REQUEST = 365 bytes, SHA-256 72b6de14fcf915bb4de038f6b54aaba0ea2cb5188e9392dc3e96d7e13c5b6fed
COUNT_REQUEST = 143 bytes, SHA-256 a57f3138a8b629f232350520482e23a793c7a1350c7801d9568e9c32160b3216
COUNT_RESULT = 417 bytes, SHA-256 36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590
COUNT_RESULT_SORT = e93f6d71e02ceaefa5861d72f40ee2cc7b643fa0b37a36e780d1b78ba1c313ac
# SORT document digest. Not the published native result.
```

## Open real configuration

```
PROCEDURE generated_real_registry(rule_document, bundle):
   # C2. D37-01. Accepted generated_registry pattern.
   IF type of rule_document is not Document:
      return refuse_configuration("trusted rule document is not Document")
   registries = generate(rule_document)
   IF type of registries is RegistryFault:
      return refuse_configuration("trusted registry fault")
   IF type of registries is not dict:
      return refuse_configuration("trusted registry fault")
   IF bundle not in registries:
      return refuse_configuration("trusted registry fault")
      # registry_for indexes the mapping and raises KeyError.
      # It does not return RegistryFault.
   registry = registry_for(registries, bundle)
   IF type of registry is RegistryFault:
      return refuse_configuration("trusted registry fault")
   return registry

PROCEDURE open_real_configuration(config):
   # ED-5, ED-19, ED-24, ED-37-6, ED-37-7, ED-37A-1. §F.2.6 E-E. F-17.
   IF type of config is not dict:
      return refuse_configuration("incomplete trusted configuration")
   opened = open_configuration(config)
   # Frozen open_configuration still checks coordinator pins, CHECK,
   # MachineRequest/MachineReport registries, and the planned-inventory digest.
   IF opened is ConfigurationRefusal:
      return opened
   IF config.mode is not "real":
      return the frozen fixture path unchanged
   IF real availability of (P01, count, "real") is not "integrated":
      return opened
      # T01 unbound path. No p01.n6 runtime container is required. ED-23.
      # ED-37A-1. Do not use the two-tuple fallback on the bound path.
   # Bound path. Every pin below is independently held. D37-01.
   FOR each required bound field named in REQUIREMENTS §6:
      IF the field is missing:
         return refuse_configuration("incomplete trusted configuration")
   IF availability contains both ("P01", "count", "real") and ("P01", "count")
      AND those values disagree:
      return refuse_configuration("conflicting availability keys")
   IF any command other than P01.count is marked integrated:
      return refuse_configuration("foreign integrated command")
   IF SHA-256(p01_n6_rule_bytes) ≠ trusted p01.n6 rules digest:
      return refuse_configuration("ruleset-not-approved")
   IF SHA-256(p01_n6_architecture_bytes) ≠ trusted p01.n6 architecture digest:
      return refuse_configuration("ruleset-not-approved")
   checks = check(p01_n6_rule_bytes, p01_n6_architecture_bytes)
   IF type of checks is not CheckReport OR checks.passed is not true:
      return refuse_configuration("rule check failed")
   rules_document = read_rules(p01_n6_rule_bytes)
   IF type of rules_document is not Document:
      return refuse_configuration("rule document rejected")
   count_request_registry = generated_real_registry(rules_document, "CountRequest")
   count_result_registry = generated_real_registry(rules_document, "CountResult")
   IF either registry is ConfigurationRefusal:
      return that refusal
   IF SHA-256(count_request_bytes) ≠ trusted CountRequest digest:
      return refuse_configuration("count request pin mismatch")
   decoded_request = decode_document(count_request_bytes, count_request_registry)
   IF type of decoded_request is not Document:
      return refuse_configuration("count request rejected")
   IF decoded_request.payload.n ≠ 6:
      return refuse_configuration("count request pin mismatch")
      # MachineRequest has no n field. N belongs to the pinned CountRequest.
   IF sources is present and nonempty:
      return refuse_configuration("nonempty SourceRefs not admitted")
   IF manifest_sha256 ≠ final manifest digest:
      return refuse_configuration("manifest pin mismatch")
      # The original candidate digest is a wrong pin.
   IF artifact_version ≠ "1.0.0" OR interface_version ≠ "1.0.0":
      return refuse_configuration("substituted call metadata")
   IF schema ≠ "project01.io" OR schema_version ≠ "1.0.0":
      return refuse_configuration("substituted call metadata")
   IF component ≠ "P01" OR command ≠ "count":
      return refuse_configuration("substituted call metadata")
   IF executable relative path ≠ "project01.exe":
      return refuse_configuration("substituted call metadata")
   derive approved absolute paths from the trusted root
   # Never from a user request. No private path is a tracked pin.
   admit the ED-37-6 root layout:
      work root is ignored dist/, containing the version root
      exclusive real section root is distinct
      real anchor is distinct and outside the section root
      fixture roots and anchors stay distinct
      equal, nested, or alias protected roots refuse
   IF any derived path fails lexical or physical admission:
      return refuse_configuration("unsafe path")
   IF composed path lengths exceed MAX_PATH 200:
      return refuse_configuration("unsafe path")
   IF work root, section root, or anchor is inside the version root,
      staging, or a backup designation:
      return refuse_configuration("unsafe path")
   IF section root same_identity work root OR inside_root either direction:
      return refuse_configuration("unsafe path")
   IF anchor is inside the section root:
      return refuse_configuration("unsafe path")
   verify exact version-root membership:
      25 artifact files, sibling manifest, 26 files, 4 directories
      directories:
         project01_v1.0.0/
         project01_v1.0.0/_internal/
         project01_v1.0.0/_internal/integration_design/
         project01_v1.0.0/_internal/integration_design/data/
      top-level members only manifest.json and project01_v1.0.0/
      # A36 first verifier omitted _internal/integration_design/.
   construct owned_runner = Runner(count_result_registry, [work_root, section_root])
   # D37-01. The coordinator owns the real Runner.
   # A caller-substituted runner is refused.
   # prepare schema id/version does not prove the CountResult bundle.
   try:
      call = call_record(eleven trusted keyword fields)
   except CallerFault:
      return refuse_configuration("substituted call metadata")
      # CallerFault is an exception, not a returned record.
   digest = call_digest(call)
   findings = owned_runner.verify_artifact(call)
   # verify_artifact returns a tuple. Empty findings means accept.
   # Use len(findings) == 0. Artifact and manifest must lie strictly
   # inside an approved root. prepare remains the authoritative launch check.
   IF len(findings) ≠ 0:
      return refuse_configuration("artifact not approved")
   return opened real configuration, owned_runner, call, digest
```

Call fields, keywords only, accepted `call_record`:

```
approved_root        = trusted work root dist/, not the version root
artifact_path        = trusted version root + "/project01_v1.0.0"
artifact_version     = "1.0.0"
command              = "count"
component            = "P01"
executable_path      = "project01.exe"
interface_version    = "1.0.0"
manifest_path        = trusted version root + "/manifest.json"
manifest_sha256      = final manifest digest
schema               = "project01.io"
schema_version       = "1.0.0"
```

The Runner lists the work root and the section root. STORE output publishes under the section root. The call `approved_root` remains the work root. Work directory is `approved_root + "/" + run_id`, outside the version root, the section root, and the anchor.

## Admit the request

```
PROCEDURE admit_real_request(request_bytes, opened):
   # Frozen admit_request still decodes MachineRequest with the
   # coordinator registry and requires request.edges = trusted inventory digest.
   decoded, fixtures = admit_request(request_bytes, opened)
   IF that result is a refusal:
      return it
   IF opened.config.mode is "real" AND P01.count is integrated:
      IF fixtures is not empty:
         return reject_input("real source-free request is not a fixture")
         # ED-37-4. The CountRequest is not a MachineRequest.fixtures row.
      IF SHA-256(request_bytes) is neither R02_REQUEST nor R03_REQUEST:
         return reject_input("bound request identity not approved")
         # ED-37-8. Wider scope is not inferred.
      IF any plan row has fixture_id other than "real":
         return reject_input("foreign fixture_id")
      IF more than one plan row names P01.count:
         return reject_input("duplicate logical P01.count")
         # Distinct fixture_id values would otherwise pass the frozen key.
      IF the plan names an unauthorized command or unpinned container:
         return reject_input("unauthorized command or pin")
   return decoded, fixtures
```

## Bind the stage plan

```
PROCEDURE bind_real_stage_plan(...):
   # Frozen bind_stage_plan remains for fixture mode and for unbound real mode.
   # Proposed delta: replace the unconditional real-available rejection.
   IF mode is real AND the stage is available:
      IF the stage is not P01.count:
         return reject_input("unauthorized command")
         # Later commands need a separately scoped design.
      IF CountRequest pin is absent:
         return refuse_configuration("count request pin mismatch")
         # A missing trusted pin is a configuration fault, not a missing
         # request contributor. D37-01.
      IF a fixture contributor is offered for this real request:
         return reject_input("fixture cannot replace real request")
      # P01.count has no incoming carrying DATA edge.
      # I-20 is an outgoing edge to P09.correspond and is not a
      # P01.count contributor.
   # Unavailable real commands keep ED-23: no runtime container and
   # no fabricated fixture document.
   return the bound plan
```

## Availability

```
PROCEDURE real_availability(stage, registry):
   # ED-4, ED-12, ED-37-7, ED-37A-1.
   IF mode is real:
      state = availability.get((stage.component, stage.command, "real"))
      IF the two-tuple key is also present AND disagrees:
         return ConfigurationRefusal
   IF mode is real AND state ≠ integrated:
      return not-run, real_unavailability(component)
      # P01: not-integrated. Others: unavailable. No run_id.
   IF mode is real AND state = integrated AND configuration is broken:
      return ConfigurationRefusal
      # Bound-broken is not T01 unavailability.
   return proceed
```

## Mode and ledger admission

```
PROCEDURE admit_real_ledger(opened):
   # D37-02. Identify mode purpose before ledger reads.
   IF opened.config.mode is not "real":
      return the frozen fixture ledger path
   admit exclusive real section root and real anchor
   # Distinct from fixture roots and anchors.
   admit_anchor_evidence(anchor_path, section_root)
   snapshot = load_trusted_snapshot(section_root, held_seq, held_head)
   IF snapshot is TrustRefusal:
      return snapshot
   IF snapshot is empty genesis:
      return snapshot
   FOR each admitted ledger entry:
      IF ruleset_id ≠ "p01.n6":
         return TrustRefusal("cross-mode or foreign ledger")
      IF bundle not in {"CountRequest", "CountResult"}:
         return TrustRefusal("cross-mode or foreign ledger")
      IF CountRequest writer is not fixture OR CountResult writer is not invocation:
         return TrustRefusal("cross-mode or foreign ledger")
   # An anchored fixture ledger is not a real ledger because config says real.
   return snapshot
```

## Route and build the real CountRequest

```
PROCEDURE route_real_count(opened, stage):
   # P01.count has no incoming edge. route_contributions records no
   # EdgeCheck and no Contribution row. ED-37-4.
   # Do not call TEST_COMMANDS or test_registries.
   request_bytes = independently pinned CountRequest bytes
   IF SHA-256(request_bytes) ≠ trusted digest:
      return TrustRefusal("count request pin mismatch")
   decoded = decode_document(request_bytes, count_request_registry)
   IF type of decoded is not Document:
      return "routing-error"
   IF payload.n ≠ 6:
      return "routing-error"
   IF sources present and nonempty:
      return "routing-error"
   tagged_bytes = tag(request_bytes, p01.n6 rules, p01.n6 architecture,
                      p01.n6 rules digest, p01.n6 architecture digest,
                      "CountRequest")
   IF type of tagged_bytes is not bytes:
      return "routing-error"
   writer = WriterContext(
      "fixture", p01.n6 rules digest, command="count",
      fixture_document_sha256=trusted CountRequest digest,
      to_stage=stage.stage_id, fixture_id=stage.fixture_id)
   # ED-37-5. Approved p01.n6 writer in-count. Not a coordinator fixture.
   sorted_outcome = sort(tagged_bytes, writer, p01.n6 four container arguments)
   IF sorted_outcome is not accepted SortOutcome:
      return "routing-error"
   IF sorted_outcome.document_bytes ≠ pinned canonical CountRequest bytes:
      return "routing-error"
   return sorted_outcome.document_bytes, writer
```

## Input STORE

```
PROCEDURE p01_n6_container_view(opened):
   # D37-03. inspect_store_outcome needs index.ruleset_id and four pins.
   container = open_container(p01.n6 rule bytes, p01.n6 architecture bytes,
                              p01.n6 rules digest, p01.n6 architecture digest)
   IF container is not a ready Container:
      return TrustRefusal or ConfigurationRefusal as the cause requires
   return container

PROCEDURE store_real_count_input(...):
   # C4. ED-18. ED-27. Verify trust before STORE.
   admit section paths
   snapshot = load_trusted_snapshot(section_root, seq, head)
   IF snapshot is TrustRefusal:
      return snapshot
   stored = store(
      "input",
      fixture_or_edge_bytes=pinned CountRequest bytes,
      source_context=approved fixture WriterContext of ED-37-5,
      offered_bytes=sorted CountRequest bytes,
      section_root=section_root,
      rule_bytes=p01.n6 rule bytes,
      architecture_bytes=p01.n6 architecture bytes,
      rules_sha256=p01.n6 rules digest,
      architecture_sha256=p01.n6 architecture digest)
   inspected = inspect_store_outcome(
      stored, section_root, previous_seq, previous_head,
      p01_n6_container_view, anchor_path,
      expected={
         bundle: CountRequest,
         ruleset_id: p01.n6,
         ruleset_sha256: p01.n6 rules digest,
         size: 143,
         sha256: CountRequest digest,
         writer_kind: fixture,
         component: P01,
         command: count,
         fixture_sha256: CountRequest digest,
         stage: P01.count,
         run_id: absent,
         contributors: none
      })
   # STORE allocates instance_id "in-" + 32 hex. Record the actual id.
   # After STORE, re-verify exclusive root, snapshot, and held head.
   # Advance held seq/head only after accepted trust transaction.
   IF inspected is TrustRefusal:
      return inspected
      # Non-StoreOutcome, exception, or uncertain append.
   IF inspected is ordinary StoreOutcome refusal:
      reverify prior state
      IF prior state intact:
         return routing-error
      return TrustRefusal
   loaded = inspected loaded bytes
   IF loaded ≠ pinned CountRequest bytes:
      return TrustRefusal("read-back mismatch")
   pin loaded input bytes before execute
```

The bytes later given to `prepare` are the verified canonical read-back bytes whose SHA-256 equals the STORE digest.

## Invoke

```
PROCEDURE invoke_real_count(...):
   # ED-15. §F.2.6 E-B. Frozen invoke_stage fixture checks are not used.
   findings = owned_runner.verify_artifact(call)
   record findings in ED-6 attempts
   IF len(findings) ≠ 0:
      return TrustRefusal("changed trusted artifact")
      # Second verify after input STORE. Initial broken config already
      # refused before write. No further launch. D37-04.
   try:
      prepared = owned_runner.prepare(call, loaded_input_bytes, timeout_ms, digest)
   except CallerFault:
      return TrustRefusal("prepare fault")
   IF prepared.invocation is None:
      return not-run, reason prepare-refused
      # Allocation id consumed. Stage.run_id absent. No execute.
      # Input section may already be committed. Retain it.
   result = owned_runner.execute(prepared.run_id)
   IF result.status ≠ "ok":
      return failed, actual run_id, actual execution, publication refused
   offered = read ordinary work_directory/output.json
   IF offered unreadable OR SHA-256(offered) ≠ result.output_sha256:
      return failed, execution ok, publication refused
   IF offered ≠ COUNT_RESULT bytes OR len(offered) ≠ 417:
      return failed, reason substituted result
      # Exact full canonical witness. Not Document object identity.
      # Not the SORT document digest COUNT_RESULT_SORT.
   decoded = decode_document(offered, count_result_registry)
   IF type of decoded is not Document:
      return failed, execution ok, publication refused
   IF provenance producer ≠ P01 / 1.0.0 / 1.0.0:
      return failed
   IF provenance input name ≠ input.json:
      return failed
   IF provenance input digest ≠ CountRequest digest:
      return failed
   IF Count row ≠ n 6, partitions 32, equal_partitions 4:
      return failed
   IF result SourceRefs present:
      return failed, reason forged output SourceRef
   # CountResult has no sources table in this pilot.
   validate prepared and result sealed call, input, and output identities
   store output only after those checks
```

`verify_input_sources` for this first real invocation checks that the loaded CountRequest is the pinned source-free document. It does not treat SORT as authentication. It does not invent SourceRefs.

`verify_output_provenance` checks producer identity, input digest, Count row equality with the independently fixed witness, and absence of forged SourceRefs. The coordinator does not recompute 2^(n−1) or τ(n).

## Output STORE and publication

```
PROCEDURE store_real_count_output(...):
   verify trust before STORE
   stored = store(
      "output",
      runner=owned_runner,
      result=result,
      offered_bytes=offered,
      expected_invocation=prepared.invocation,
      section_root=section_root,
      rule_bytes=p01.n6 rule bytes,
      architecture_bytes=p01.n6 architecture bytes,
      rules_sha256=p01.n6 rules digest,
      architecture_sha256=p01.n6 architecture digest)
   # STORE itself calls accepted four-argument publish.
   # store_output compares normalized payload and publishes original full bytes.
   # Do not publish SORT bytes.
   # Destination stays strictly inside an approved root.
   # The coordinator does not invent the twenty-three comparison CSV.
   inspected = inspect_store_outcome(
      stored, section_root, previous_seq, previous_head,
      p01_n6_container_view, anchor_path,
      expected={
         bundle: CountResult,
         ruleset_id: p01.n6,
         ruleset_sha256: p01.n6 rules digest,
         size: 417,
         sha256: COUNT_RESULT digest,
         writer_kind: invocation,
         component: P01,
         command: count,
         run_id: prepared.run_id,
         instance_id: prepared.run_id,
         fixture_sha256: absent,
         contributors: none
      })
   # Invocation WriterContext has no to_stage. Ledger stage is absent.
   # Verify absence. Do not require stage == P01.count.
   # Bind stage via ED-6.
   IF inspected is TrustRefusal:
      return inspected
   IF inspected is ordinary refusal:
      reverify prior state
      IF prior state intact:
         return failed, actual run_id, publication refused
      return TrustRefusal
   # After accepted STORE: read-back, LOAD, persist anchor with prior identity.
   record Stage.run_id only after publication and the trust transaction
   never record LOCAL_NORMALIZATION, REPORT_SORT_SENTINEL, or STANDIN_RUN
      as Stage.run_id
```

## Remaining stages and report

```
# After P01.count, every other planned position remains unavailable.
# Own unavailability first. ED-12.
# P02–P09: not-run / unavailable. No run_id. No fabricated rows.
# P05.trajectory and P05.census remain distinct positions.
# I-20 is not routed. P09.correspond stays not-run / unavailable.
# Full ten-position MachineStatus is incomplete.
# A declared one-position subset may be complete only inside that subset.
# Subset complete is not full-machine complete.
# Report encoding still uses the coordinator container.
# Report SORT still uses invocation writer P10 / machine / REPORT_SORT_SENTINEL,
# which is the frozen report writer, not a component run_id.
# encode_report returns canonical sorted report bytes.
# run_machine returns MachineRun(report_bytes, report, ED-6).
# The report is not STOREd and is not Runner.publish.
# No dummy report STORE. No third ledger entry.
```

ED-6 real evidence, outside `MachineReport`:

```
interface_version 1
mode real
plan_scope R02 or R03
request_sha256
availability
stage P01.count
artifact digest and call digest
CountRequest digest
input instance_id, entry, head
sealed run_id when a stage executed
actual execution and publication statuses
publication checks
output instance_id, entry, head
attempts and launches
```

## Restart

```
# Frozen recover contract remains. Public API unchanged.
# recover(section_root, trusted_seq, trusted_head, container, needed)
# Real component recovery uses the p01.n6 container.
# Coordinator-container recovery of a p01.n6 ledger is TrustRefusal.
# needed records name ruleset_id p01.n6, bundle, and instance_id.
# Restart uses the independently held head.
# A truncated ledger or coherent unanchored replacement is refused.
# A new machine execution uses new input instance ids and new run_id values.
# Earlier accepted sections stay byte-for-byte unchanged.
# Component sections use the p01.n6 container. The report is not a
# component section. Fixture, coordinator, and report records are not
# mixed into the real component ledger.
# Future multi-container recovery is a separate gate.
```

## Immutable version-root post-check

```
AFTER a bound real run, including a refusal, failure, or TrustRefusal path:
   re-read the 25 artifact files, sibling final manifest, folder digest,
   executable digest, 26 files, and 4 directories including
   _internal/integration_design/
   require the version root still contains only manifest.json and
   project01_v1.0.0/
   require no work directory and no output inside the version root
   a changed installed byte is TrustRefusal, not a repair
   an initial missing or wrong pin remains ConfigurationRefusal
   never repair
```

## What this pseudocode does not do

It does not write Python. It does not change INFRA-01, INFRA-02, INFRA-03, the accepted core, or the frozen coordinator design. It does not expand the four-N domain. It does not implement I-20. It does not fabricate P02–P09 data. It does not claim §F.8. It does not approve ED-37-4, ED-37-5, or ED-37-8.
