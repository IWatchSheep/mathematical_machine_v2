# PROJECT-10 real-mode P01.count binding pseudocode

**Status: Assignment 37 design proposal. Not approved. Not Python.** Each step cites a governing passage or is marked **Engineering decision**. The frozen coordinator pseudocode remains [`../design/PSEUDOCODE.md`](../design/PSEUDOCODE.md). This file records the proposed real-mode deltas. It does not edit production code. `FLOWCHART.md` is ChatGPT's independent reading of the governing statements.

The coordinator performs no mathematical operation. Math stays in the accepted executable. The sorter performs no mathematical computation. The runner executes. The coordinator schedules.

## Shared values

```
# Frozen PROJECT-10 schedule values remain:
#   completed, blocked, not-run, routing-error, failed
# A blocked, not-run, or routing-error stage has no Stage.run_id.
# ED-37-3. First real scope is P01.count, n = 6, p01.n6, source-free.

STANDIN_RUN = "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
# Design-data stand-in only. Not a live runner allocation.
LOCAL_NORMALIZATION = "ffffffffffffffffffffffffffffffff"
# Library marker. Never a runner run_id.
```

## Open real configuration

```
PROCEDURE open_real_configuration(config):
   # ED-5, ED-19, ED-24, ED-37-6, ED-37-7. §F.2.6 E-E. F-17.
   opened = open_configuration(config)
   # Frozen open_configuration still checks coordinator pins, CHECK,
   # MachineRequest/MachineReport registries, and the planned-inventory digest.
   IF opened is ConfigurationRefusal:
      return opened
   IF config.mode is not "real":
      return the frozen fixture path unchanged
   IF availability of (P01, count, real) is not "integrated":
      return opened
      # T01 unbound path. No p01.n6 runtime container is required. ED-23.
   # Bound path. Every pin below is independently held.
   FOR each required bound field:
      IF the field is missing:
         return refuse_configuration("incomplete trusted configuration")
   IF SHA-256(p01_n6_rule_bytes) ≠ trusted p01.n6 rules digest:
      return refuse_configuration("ruleset-not-approved")
   IF SHA-256(p01_n6_architecture_bytes) ≠ trusted p01.n6 architecture digest:
      return refuse_configuration("ruleset-not-approved")
   checks = check(p01_n6_rule_bytes, p01_n6_architecture_bytes)
   IF checks did not pass:
      return refuse_configuration("rule check failed")
   rules_document = read_rules(p01_n6_rule_bytes)
   IF type of rules_document is not Document:
      return refuse_configuration("rule document rejected")
   registries = generate(rules_document)
   IF registries is RegistryFault:
      return refuse_configuration("trusted registry fault")
   count_request_registry = registry_for(registries, "CountRequest")
   count_result_registry = registry_for(registries, "CountResult")
   IF either registry is RegistryFault:
      return refuse_configuration("trusted registry fault")
   IF SHA-256(count_request_bytes) ≠ trusted CountRequest digest:
      return refuse_configuration("count request pin mismatch")
   decoded_request = decode_document(count_request_bytes, count_request_registry)
   IF type of decoded_request is not Document:
      return refuse_configuration("count request rejected")
   IF decoded_request.payload.n ≠ 6:
      return refuse_configuration("count request pin mismatch")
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
   IF any derived path fails lexical or physical admission:
      return refuse_configuration("unsafe path")
   IF work root, section root, or anchor is inside the version root,
      staging, or a backup designation:
      return refuse_configuration("unsafe path")
   IF anchor is inside the section root:
      return refuse_configuration("unsafe path")
   findings = runner.verify_artifact(call)
   # verify_artifact returns a tuple. Empty findings means accept.
   # Use len(findings) == 0. A finding is recorded. prepare remains
   # the authoritative launch check. A wrong or old pin still refuses
   # here, before launch.
   IF len(findings) ≠ 0:
      return refuse_configuration("artifact not approved")
   return opened real configuration
```

Call fields, keywords only, accepted `call_record`:

```
approved_root        = trusted work root, not the version root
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

The Runner lists the work root and the section root. STORE output publishes under the section root. The call `approved_root` remains the work root. Work directory is `approved_root + "/" + run_id`, outside the version root.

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
      IF the plan names an unauthorized N, command, or unpinned container:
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
         return reject_input("missing contributor")
      IF a fixture contributor is offered for this real request:
         return reject_input("fixture cannot replace real request")
      IF a nonempty SourceRef is present:
         return reject_input("nonempty SourceRefs not admitted")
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
   # ED-4, ED-12, ED-37-7.
   IF mode is real AND state ≠ integrated:
      return not-run, real_unavailability(component)
      # P01: not-integrated. Others: unavailable. No run_id.
   IF mode is real AND state = integrated AND configuration is broken:
      return ConfigurationRefusal
      # Bound-broken is not T01 unavailability.
   return proceed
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
   inspect_store_outcome(...)
   # After STORE, re-verify exclusive root, snapshot, and held head.
   # Accepted STORE: seq = previous + 1, entry hash = returned head,
   # expected bundle CountRequest, ruleset p01.n6, writer kind fixture,
   # content digest = CountRequest digest, then LOAD against candidate head,
   # then persist the anchor.
   # Non-accepted STORE with intact prior state: routing-error.
   # Uncertain append, orphan, busy ledger, or head mismatch: TrustRefusal.
   # Never overwrite a conflict.
```

The bytes later given to `prepare` are the verified canonical read-back bytes whose SHA-256 equals the STORE digest.

## Invoke

```
PROCEDURE invoke_real_count(...):
   # ED-15. §F.2.6 E-B. Frozen invoke_stage fixture checks are not used.
   call = call_record(eleven trusted fields)
   IF call is CallerFault:
      return TrustRefusal or ConfigurationRefusal as the cause requires
   digest = call_digest(call)
   findings = runner.verify_artifact(call)
   record findings in ED-6 attempts
   prepared = runner.prepare(call, input_bytes, timeout_ms, digest)
   IF prepared.invocation is None:
      return not-run, reason prepare-refused
      # Allocation id consumed. Stage.run_id absent. No execute.
   result = runner.execute(prepared.run_id)
   IF result.status ≠ "ok":
      return failed, actual run_id, actual execution, publication refused
   offered = read ordinary work_directory/output.json
   IF offered unreadable OR SHA-256(offered) ≠ result.output_sha256:
      return failed, execution ok, publication refused
   decoded = decode_document(offered, count_result_registry)
   IF type of decoded is not Document:
      return failed, execution ok, publication refused
   IF decoded is not the expected CountResult witness:
      return failed, reason substituted result
   IF provenance producer ≠ P01 / 1.0.0 / 1.0.0:
      return failed
   IF provenance input digest ≠ CountRequest digest:
      return failed
   IF Count row ≠ n 6, partitions 32, equal_partitions 4:
      return failed
   IF result SourceRefs present:
      return failed, reason forged output SourceRef
   # CountResult has no sources table in this pilot.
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
      runner=runner,
      result=result,
      offered_bytes=offered,
      expected_invocation=prepared.invocation,
      section_root=section_root,
      rule_bytes=p01.n6 rule bytes,
      architecture_bytes=p01.n6 architecture bytes,
      rules_sha256=p01.n6 rules digest,
      architecture_sha256=p01.n6 architecture digest)
   # STORE itself calls accepted four-argument publish.
   # Destination stays strictly inside an approved root.
   # The coordinator does not invent the twenty-three comparison CSV.
   inspect_store_outcome with expected:
      bundle CountResult
      ruleset_id p01.n6
      writer_kind invocation
      component P01
      command count
      run_id = prepared.run_id
      stage P01.count
      sha256 = canonical CountResult digest
   # After accepted STORE: read-back, LOAD, persist anchor.
   # TrustRefusal: no completed report, no further launch.
   # Ordinary publication refusal with intact prior state: stage failed.
   record Stage.run_id only after publication and the trust transaction
   never record LOCAL_NORMALIZATION as Stage.run_id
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
# Report SORT still uses invocation writer P10 / machine / "0"*32,
# which is the frozen report writer, not a component run_id.
```

## Restart

```
# Frozen recover contract remains.
# Restart uses the independently held head.
# A truncated ledger or coherent unanchored replacement is refused.
# A new machine execution uses new input instance ids and new run_id values.
# Earlier accepted sections stay byte-for-byte unchanged.
# Component sections use the p01.n6 container. Report sections use the
# coordinator container. The two containers are not mixed.
```

## Immutable version-root post-check

```
AFTER a real run, including a refusal:
   re-read the 25 artifact files, sibling final manifest, folder digest,
   and executable digest
   require the version root still contains only manifest.json and
   project01_v1.0.0/
   require no work directory and no output inside the version root
   a changed installed byte is a failed post-check, not a repair
```

## What this pseudocode does not do

It does not write Python. It does not change INFRA-01, INFRA-02, INFRA-03, the accepted core, or the frozen coordinator design. It does not expand the four-N domain. It does not implement I-20. It does not fabricate P02–P09 data. It does not claim §F.8.
