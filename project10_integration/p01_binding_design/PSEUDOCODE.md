# PROJECT-10 real-mode P01.count binding pseudocode

**Status: Assignment 37C design correction. Not approved. Not Python.** Each step cites a governing passage or is marked **Engineering decision**. The frozen coordinator pseudocode remains [`../design/PSEUDOCODE.md`](../design/PSEUDOCODE.md). This file records the proposed real-mode deltas. It does not edit production code. `FLOWCHART.md` is ChatGPT's independent reading of the governing statements. The earlier originals are preserved in [`previous/assignment-37/`](previous/assignment-37/), [`previous/assignment-37a/`](previous/assignment-37a/), and [`previous/assignment-37b/`](previous/assignment-37b/). Where an earlier version and this revision differ, this revision governs.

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
PINS = the coordinator-held constants of REQUIREMENTS §6 and CONTAINER.md
# ED-37B-3. Not read from the caller's configuration.
```

## Whole bound run

```
PROCEDURE run_real_machine(request_bytes, config):
   # ED-37B-2, ED-37B-7. The public entry remains run_machine.
   IF config is not a dict, OR config.mode is not the exact str "real",
      OR the availability key is missing:
      return the accepted run_machine path unchanged
      # Fixture mode, or the accepted ConfigurationRefusal.
   decision = normalize_real_availability(config.availability)
   IF decision is ConfigurationRefusal:
      return it
   IF decision is "unbound":
      return the accepted run_machine path, with the caller's configuration
      # T01. The accepted lookup cannot reach an integrated value.
   opened = open_real_configuration(config)          # reads only
   IF opened is ConfigurationRefusal:
      return it
   admitted = admit_real_request(request_bytes, opened)
   IF type of admitted is InputRejection or ConfigurationRefusal:
      return admitted
      # ED-37C-1. Plan binding is never called with a refusal object.
   bound = bind_real_stage_plan(admitted, opened, decision)
   IF type of bound is InputRejection or ConfigurationRefusal:
      return bound
   attempt = new_attempt(the P01.count row of the bound plan)
   state.pair = NOT_ESTABLISHED              # ED-37C-2. Not (0, "").
   held = admit_real_ledger(opened)
   IF type of held is TrustRefusal:
      return finish_bound_run(opened, state, held, attempt)
   state.pair = held (seq, head)             # the only place it is first set
   outcome = P01.count through route, input STORE, invoke, output STORE
   # Nine other positions of R02 are not-run / unavailable. ED-12.
   return finish_bound_run(opened, state, outcome, attempt)

PROCEDURE new_attempt(plan_row):
   # ED-37C-3. Made after plan binding and before any ledger read.
   attempt = one record with every field of the table below set to None
   attempt.stage_id = plan_row.stage_id
   attempt.fixture_id = plan_row.fixture_id
   attempt.input_store_called = false
   attempt.output_store_called = false
   attempt.execute_attempted = false
   attempt.launch_observed = "no"
   return attempt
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
   # ED-5, ED-19, ED-24, ED-37-6, ED-37-7, ED-37B-1, ED-37B-3. §F.2.6 E-E. F-17.
   # Called only when normalize_real_availability returned "bound".
   IF type of config is not dict:
      return refuse_configuration("incomplete trusted configuration")
   IF config has any key outside the closed key set of REQUIREMENTS §6:
      return refuse_configuration("unexpected trusted configuration field")
      # Includes runner, runners, calls, fixture_documents, test_*, and
      # every digest key, even with the value None.
   IF a required key is missing OR exactly one of trusted_seq, trusted_head:
      return refuse_configuration("incomplete trusted configuration")
   IF any value is not of its exact type:
      return refuse_configuration("malformed trusted configuration")
      # bool is not int. bytearray is not bytes. list is not tuple.
   derived = new dict:
      mode, availability, timeout_ms, section_root, anchor_path,
      coordinator_rule_bytes, coordinator_architecture_bytes,
      inventory_bytes, and the held pair when present  FROM config
      coordinator_rules_sha256, coordinator_architecture_sha256,
      inventory_sha256                                 FROM PINS
      calls = {}, runner = None
      # Accepted open_configuration requires these two keys to exist.
      # The bound path never reads them.
   opened = open_configuration(derived)
   # Still checks coordinator pins, CHECK, MachineRequest and MachineReport
   # registries, the timeout, both paths, and the planned-inventory digest.
   IF opened is ConfigurationRefusal:
      return opened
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
   view = p01_n6_container_view(p01_n6_rule_bytes, p01_n6_architecture_bytes)
   IF view is ConfigurationRefusal:
      return view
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
   # The manifest digest, versions, schema, component, command, and
   # executable name of the call are PINS constants. The caller cannot
   # supply them. An old, candidate, or altered manifest on disk is found by
   # verify_artifact below.
   version_root = work_root + "/project01/v1.0.0"
   derive the artifact, manifest, and executable paths from version_root
   # Never from a user request. No private path is a tracked pin.
   admit the ED-37-6 root layout:
      work root is ignored dist/, containing the version root
      exclusive real section root is distinct
      real anchor is distinct and outside the section root
      fixture roots and anchors stay distinct
      equal, nested, or alias protected roots refuse
   IF any derived path fails lexical or physical admission:
      return refuse_configuration("unsafe path")
   IF len(section_root) > 109 OR len(work_root) > 106:
      # Longest generated suffixes are 91 and 94. MAX_PATH 200.
      return refuse_configuration("unsafe path")
   IF work root, section root, or anchor is inside the version root,
      staging, or a backup designation:
      return refuse_configuration("unsafe path")
   IF section root same_identity work root OR inside_root either direction:
      return refuse_configuration("unsafe path")
   IF anchor is inside the section root:
      return refuse_configuration("unsafe path")
   IF work_root, section_root, or anchor_path is equal to, inside, or
      around any entry of reserved_roots:
      return refuse_configuration("unsafe path")
   IF the section root or the anchor's parent is not an existing
      ordinary directory:
      return refuse_configuration("unsafe path")
      # Accepted admission refuses an absent section root. Not created here.
   verify exact version-root membership, folder digest, and executable digest:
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
   return opened real configuration, view, registries, owned_runner, call, digest
```

```
PROCEDURE p01_n6_container_view(rule_bytes, architecture_bytes):
   # ED-37B-1. D37A-01. Built once, before any write.
   IF either SHA-256 differs from its PINS value:
      return refuse_configuration("ruleset-not-approved")
   container = open_container(rule_bytes, architecture_bytes,
                              PINS rules digest, PINS architecture digest)
   IF type of container is not the sorter Container:
      return refuse_configuration("rule check failed")
   IF container.index.ruleset_id ≠ "p01.n6"
      OR container digests ≠ PINS
      OR CountRequest is not an input section of P01 count
      OR CountResult is not an output section of P01 count:
      return refuse_configuration("wrong container")
   return view with exactly:
      rule_bytes, architecture_bytes, rules_sha256, architecture_sha256,
      index = container.index, ruleset_id = "p01.n6"
   # The sorter Container has no rule_bytes and no architecture_bytes.
   # Accepted verify_append_and_readback and recover read both.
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
   result = admit_request(request_bytes, opened)
   IF type of result is InputRejection or ConfigurationRefusal:
      return result
      # ED-37C-1. D37B-01. The type is checked before unpacking. A refusal
      # object cannot be unpacked into two names.
   decoded, fixtures = result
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
PROCEDURE bind_real_stage_plan(admitted, opened, decision):
   # ED-37C-1. Called only with an admitted pair, never with a refusal.
   # decision is the one result of normalize_real_availability. The
   # availability table is not read again here.
   # Frozen bind_stage_plan remains for fixture mode and for unbound real mode.
   # Proposed delta: replace the unconditional real-available rejection.
   # The accepted endpoint, edge, and duplicate checks still run.
   IF decision is "bound" AND the stage is P01.count:
      # A foreign integrated command never reaches this point. It was
      # refused by normalize_real_availability.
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
PROCEDURE normalize_real_availability(table):
   # ED-4, ED-12, ED-37-7, ED-37B-2. D37A-03. Runs before every other step.
   IF type of table is not dict:
      return refuse_configuration("malformed availability")
   FOR each key, value:
      IF key is not a tuple of two or three str, exact types,
         OR a third item is neither "real" nor "fixture"
         OR value is not a str allowed for that kind of key:
         return refuse_configuration("malformed availability")
   # Type checks finish before any lookup.
   IF any command has a real key and a two-tuple key with different values:
      return refuse_configuration("conflicting availability keys")
   IF any two-tuple is "integrated" and that command has no real key:
      return refuse_configuration("legacy availability cannot bind")
   IF any real key other than P01.count is "integrated":
      return refuse_configuration("foreign integrated command")
   # Fixture keys are allowed and ignored after the shape check.
   state = table.get(("P01", "count", "real"), ABSENT)
   IF state is ABSENT:
      return "unbound"
      # ED-37C-1. An absent key is an ordinary answer, not a KeyError.
      # The same lookup form is used in the comparisons above.
   IF state = "integrated":
      return "bound"
   return "unbound"

PROCEDURE real_availability(stage, decision):
   # Scheduling uses the same decision. It does not read the table.
   IF decision is "bound" AND stage is P01.count:
      return proceed
   return not-run, real_unavailability(component)
   # P01: not-integrated. Others: unavailable. No run_id.
```

## Held state and ledger admission

```
PROCEDURE held_state(section_root, anchor_path, seq, head):
   # ED-37B-4. Used before each STORE, after each refusal, and before return.
   # seq and head are an established pair. Never call this without one:
   # accepted load_trusted_snapshot reads seq None as a new, empty store.
   refused = admit_anchor_evidence(anchor_path, section_root)
   IF refused is TrustRefusal:
      return refused
   snapshot = load_trusted_snapshot(section_root, seq, head)
   IF snapshot is TrustRefusal:
      return snapshot
   anchor = read_anchor(anchor_path)
   IF anchor is None:
      return TrustRefusal("malformed anchor")
      # ED-37C-2. None is unreadable or malformed. It is not (0, "").
   IF anchor ≠ (seq, head):
      return TrustRefusal("stale truncated or unanchored store")
      # An absent anchor file reads as (0, ""), so a deleted anchor differs.
   return snapshot

PROCEDURE entry_problem(row, seq, previous_digest, sealed_run or unknown):
   # The exact-entry rule of REQUIREMENTS §8.
   IF row.bundle is not CountRequest or CountResult:
      return "bundle"
   IF the key set of row ≠ the exact key set for that bundle and seq:
      return "keys"
      # Proves run_id, stage, fixture_sha256, and contributors_sha256 absent
      # where they must be absent.
   IF any fixed field differs in type or value:
      return that field
   IF instance_id does not match in- plus 32 lowercase hex, for an input,
      or 32 lowercase hex, for an output:
      return "instance_id"
   IF output AND run_id ≠ instance_id:
      return "run_id"
   IF output AND sealed_run is known AND run_id ≠ sealed_run:
      return "sealed run_id"
   return none

PROCEDURE admit_real_ledger(opened):
   # D37-02, D37A-02. The mode is known before this read.
   # ED-37C-2. D37B-02. Evidence is admitted before contents are used.
   refused = admit_anchor_evidence(anchor_path, section_root)
   IF refused is TrustRefusal:
      return refused                  # location, leftovers, malformed anchor
   anchor = read_anchor(anchor_path)
   IF anchor is None:
      return TrustRefusal("malformed anchor")
      # The file can change or become unreadable after it was admitted.
      # None is not unpacked and not replaced by (0, "").
   seq, head = anchor                 # a candidate, not yet trusted
   IF config holds trusted_seq and trusted_head:
      IF trusted_seq < 0:
         return TrustRefusal("conflicting independently held records")
      IF the anchor file is absent AND the held pair ≠ (0, ""):
         return TrustRefusal("missing independently held anchor")
      IF the held pair ≠ (seq, head):
         return TrustRefusal("conflicting independently held records")
      # Accepted run_machine rules and reasons.
   snapshot = held_state(section_root, anchor_path, seq, head)
   IF snapshot is TrustRefusal:
      return snapshot
   FOR each entry in seq order, starting at 1:
      IF entry_problem(entry, seq, digest of the entry before it, unknown):
         return TrustRefusal("cross-mode or foreign ledger")
      IF the entry is a CountResult AND the entry before it is not a CountRequest:
         return TrustRefusal("cross-mode or foreign ledger")
   return snapshot, seq, head
   # The caller establishes state.pair only from this successful return.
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
      return routing-error, reason "routing defect"
   IF payload.n ≠ 6:
      return routing-error, reason "routing defect"
   IF sources present and nonempty:
      return routing-error, reason "routing defect"
   tagged_bytes = tag(request_bytes, p01.n6 rules, p01.n6 architecture,
                      p01.n6 rules digest, p01.n6 architecture digest,
                      "CountRequest")
   IF type of tagged_bytes is not bytes:
      return routing-error, reason "routing defect"
   writer = WriterContext(
      "fixture", p01.n6 rules digest, command="count",
      fixture_document_sha256=trusted CountRequest digest,
      to_stage=stage.stage_id, fixture_id=stage.fixture_id)
   # ED-37-5. Approved p01.n6 writer in-count. Not a coordinator fixture.
   sorted_outcome = sort(tagged_bytes, writer, p01.n6 four container arguments)
   IF sorted_outcome is not accepted SortOutcome:
      return routing-error, reason "routing defect"
   IF sorted_outcome.document_bytes ≠ pinned canonical CountRequest bytes:
      return routing-error, reason "routing defect"
   return sorted_outcome.document_bytes, writer
```

## One STORE transaction

```
PROCEDURE store_transaction(call_store, bundle, expected, sealed_run,
                            attempt, side):
   # side is "input" or "output" and selects the attempt fields.
   # ED-18, ED-27, ED-37B-4. D37A-02. Used for the input and the output.
   before = held_state(section_root, anchor_path, seq, head)
   IF before is TrustRefusal:
      return before
   attempt.<side>_store_called = true
   try:
      stored = call_store()                          # exactly one STORE call
   except any exception as error:
      stored = error
   capture_store(attempt, side, stored)
   # ED-37C-3. D37B-03. Before any check, inspection, or reduction.
   IF type of stored is StoreOutcome AND stored.status = "accepted":
      # Coordinator checks. They finish before the inspector is called,
      # because the inspector persists the anchor when it succeeds.
      IF stored.seq ≠ seq + 1:
         return TrustRefusal("unexpected sequence")
      after = load_trusted_snapshot(section_root, stored.seq, stored.head)
      IF after is TrustRefusal:
         return after
         # Orphan, stale temporary, unrecorded sibling, wrong head.
      IF after does not contain exactly one entry more than before
         OR any earlier entry's bytes differ from before:
         return TrustRefusal("prior ledger prefix changed")
      row = after entry stored.seq
      IF row.bundle ≠ bundle OR entry_problem(row, stored.seq, head, sealed_run):
         return TrustRefusal("unexpected store", field)
      IF a contributor sibling file exists for stored.seq:
         return TrustRefusal("unexpected store", "contributor sibling")
      anchor = read_anchor(anchor_path)
      IF anchor is None:
         return TrustRefusal("malformed anchor")
      IF anchor ≠ (seq, head):
         return TrustRefusal("conflicting independently held anchor")
   inspected = inspect_store_outcome(
      stored, section_root, seq, head, view, anchor_path, expected)
   # Accepted function. It loads with the new head, compares, and persists.
   IF inspected is TrustRefusal:
      return inspected
      # Exception, non-StoreOutcome, uncertain append, or prior state broken.
   IF inspected is StoreOutcome:
      IF held_state(section_root, anchor_path, seq, head) is TrustRefusal:
         return that TrustRefusal
      return ordinary refusal inspected.status
   loaded, new_seq, new_head, row = inspected
   IF loaded ≠ the pinned bytes of bundle:
      return TrustRefusal("read-back mismatch")
   anchor = read_anchor(anchor_path)
   IF anchor is None:
      return TrustRefusal("malformed anchor")
   IF anchor ≠ (new_seq, new_head):
      return TrustRefusal("anchor persistence failed")
   state.pair = (new_seq, new_head)
   attempt.<side>_instance_id, _seq, _head = row.instance_id, new_seq, new_head
   # Verified identity. Set here only, after every check has passed.
   return loaded, row
   # A refusal leaves every file in place. No repair, no removal, no rollback.

PROCEDURE capture_store(attempt, side, stored):
   # ED-37C-3. Reads the original StoreOutcome, not a later result.
   IF type of stored is not StoreOutcome:
      return
      # Status and claim stay None. store_called is true, so this differs
      # from a STORE that was never called.
   attempt.<side>_store_status = stored.status
   IF stored.status = "accepted":
      attempt.<side>_store_claim = {seq, head, sha256, size} of stored
      # What STORE said. Unverified. It has no instance id.
   IF side is "output":
      publication = stored.publication
      IF publication is not None:
         attempt.publication_accepted = publication.accepted
         attempt.publication_rows = all twenty-three publication.rows
         attempt.publication_findings = publication.findings
         attempt.publication_csv_sha256 = SHA-256(publication.csv as UTF-8)
         attempt.publication_destination_unchanged =
            publication.destination_unchanged
      ELSE IF stored.status = "accepted":
         attempt.publication_rows = "not-exposed"
```

## Input STORE

```
PROCEDURE store_real_count_input(...):
   # C4. ED-37-5.
   expected = {
      bundle: CountRequest, ruleset_id: p01.n6,
      ruleset_sha256: p01.n6 rules digest,
      size: 143, sha256: CountRequest digest,
      writer_kind: fixture, component: P01, command: count,
      fixture_sha256: CountRequest digest,
      stage: P01.count, run_id: None }
   # The key contributors is omitted. Its presence, even with None, makes
   # the inspector read a sibling file and refuse. Absence is asserted by
   # entry_problem, not by the omission.
   result = store_transaction(
      store("input",
         fixture_or_edge_bytes=pinned CountRequest bytes,
         source_context=approved fixture WriterContext of ED-37-5,
         offered_bytes=sorted CountRequest bytes,
         section_root=section_root, four p01.n6 container arguments),
      CountRequest, expected, unknown, attempt, "input")
   IF result is TrustRefusal:
      return result
   IF result is an ordinary refusal:
      return routing-error, reason = the STORE status
   return loaded bytes
```

The bytes later given to `prepare` are the verified canonical read-back bytes whose SHA-256 equals the STORE digest.

## Invoke

```
PROCEDURE invoke_real_count(...):
   # ED-15. §F.2.6 E-B. ED-37B-5, ED-37B-6. Frozen fixture checks are not used.
   findings = owned_runner.verify_artifact(call)
   attempt.artifact_findings = findings
   IF len(findings) ≠ 0:
      return TrustRefusal("changed trusted artifact")
      # Second verify, after input STORE. D37-04. No launch.
   try:
      prepared = owned_runner.prepare(call, loaded_input_bytes, timeout_ms, digest)
   except any exception as error:               # CallerFault included
      attempt.prepare = "raised"
      return TrustRefusal("prepare fault", type name of error)
   attempt.allocated_run_id = prepared.run_id
   attempt.prepare_findings = prepared.findings
   IF prepared.invocation is None:
      attempt.prepare = "refused"
      return not-run, reason "prepare-refused"
      # Id consumed. Stage.run_id absent. No execute. Input retained.
   attempt.prepare = "sealed"
   IF the invocation differs from the trusted call, prepared.run_id, call
      digest, manifest digest, CountRequest digest, timeout_ms, or
      work_root + "/" + run_id:
      return TrustRefusal("sealed identity mismatch")
      # Checked before execute.
   attempt.run_id = prepared.run_id
   attempt.execute_attempted = true
   attempt.launch_observed = "not-proven"
   # ED-37C-3. Both are set immediately before the call. If execute raises,
   # nothing proves that a process did or did not start.
   try:
      result = owned_runner.execute(prepared.run_id)     # exactly once
   except any exception as error:               # CallerFault included
      return TrustRefusal("execute fault", type name of error)
      # execution stays None. run_id stays the sealed id. No second call.
   attempt.execution = result.status
   attempt.launch_observed = observed_launch(result.status)
   attempt.exit_code, attempt.output_sha256 = result fields when present
   attempt.runner_findings = owned_runner.findings(run_id)
   attempt.error_document_sha256 = SHA-256 of owned_runner.evidence(run_id),
                                   when it is not None
   IF the result differs from the sealed invocation values:
      return TrustRefusal("sealed identity mismatch")
   IF result.status ≠ "ok":
      return failed, run_id, result.status, refused, "publication not attempted"
   # Every return below is: failed, run_id, ok, refused, and the reason shown.
   offered = read ordinary work_directory/output.json
   IF offered is unreadable:                     "output unreadable"
   IF SHA-256(offered) ≠ result.output_sha256:   "output digest mismatch"
   decoded = decode_document(offered, count_result_registry)
   IF type of decoded is not Document:           "output decode failure"
      # CountResult has no sources field. A document that adds one is refused
      # here as an undeclared field.
   IF producer ≠ P01 / 1.0.0 / 1.0.0, or inputs ≠ input.json with the
      CountRequest digest:                       "output provenance mismatch"
   IF Count row ≠ n 6, partitions 32, equal_partitions 4:
                                                 "count row mismatch"
   IF offered ≠ COUNT_RESULT, 417 bytes:         "output witness mismatch"
      # Exact full canonical witness. Last, so that a more exact reason is
      # reported first. Not the SORT document digest COUNT_RESULT_SORT.
   store output only after those checks
   # The accepted runner already refuses noncanonical, undecodable, and
   # wrongly attributed output as invalid-output. Repeating those checks
   # here is defence in depth, so some reasons should never be seen.

PROCEDURE observed_launch(status):
   IF status is artifact-refused or stale-output:
      return "no"            # returned before the process function is called
   IF status is start-failed:
      return "not-proven"    # never created, or created and not controlled
   return "yes"
```

`verify_input_sources` for this first real invocation checks that the loaded CountRequest is the pinned source-free document. It does not treat SORT as authentication. It does not invent SourceRefs.

`verify_output_provenance` checks producer identity, input digest, Count row equality with the independently fixed witness, and absence of forged SourceRefs. The coordinator does not recompute 2^(n−1) or τ(n).

## Output STORE and publication

```
PROCEDURE store_real_count_output(...):
   expected = {
      bundle: CountResult, ruleset_id: p01.n6,
      ruleset_sha256: p01.n6 rules digest,
      size: 417, sha256: COUNT_RESULT digest,
      writer_kind: invocation, component: P01, command: count,
      run_id: prepared.run_id, instance_id: prepared.run_id,
      fixture_sha256: None }
   # contributors and stage are omitted. The inspector ignores stage for an
   # invocation writer, so entry_problem proves both absent.
   result = store_transaction(
      store("output",
         runner=owned_runner, result=result, offered_bytes=offered,
         expected_invocation=prepared.invocation,
         section_root=section_root, four p01.n6 container arguments),
      CountResult, expected, prepared.run_id, attempt, "output")
   # STORE itself calls accepted four-argument publish and publishes the
   # original 417 bytes, not SORT bytes. The coordinator does not publish.
   # STORE status, claim, and publication evidence were already captured
   # from the original StoreOutcome, so they survive a TrustRefusal.
   IF result is TrustRefusal:
      return result
   IF result is an ordinary refusal:
      return failed, run_id, ok, refused, reason = the STORE status
   return completed, run_id, ok, accepted
   # LOCAL_NORMALIZATION, REPORT_SORT_SENTINEL, and STANDIN_RUN are never
   # recorded as Stage.run_id.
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

ED-6 evidence of a bound run, outside `MachineReport`. ED-37B-6:

```
interface_version      "1"
mode                   "real"
plan_scope             "R02" or "R03"
request_sha256         SHA-256 of the admitted MachineRequest bytes
availability           "bound"
manifest_sha256        PINS value
call_digest            call_digest(call)
count_request_sha256   PINS value
timeout_ms             trusted timeout
seq, head              held pair after the final integrity check
status, counts         as reported
attempts               one attempt record, because one stage is available
launches               number of attempts whose launch_observed is "yes"
```

One attempt record. Six fields have a value from the start, set by `new_attempt`. For every other field `None` means that nothing was obtained at that point:

| Field | Initial | Source | Set when |
|---|---|---|---|
| `stage_id`, `fixture_id` | admitted plan row | plan row | at creation |
| `input_store_called` | `false` | coordinator | immediately before input STORE is called |
| `input_store_status` | `None` | original `StoreOutcome.status` | input STORE returned a `StoreOutcome` |
| `input_store_claim` | `None` | original `StoreOutcome` `seq`, `head`, `sha256`, `size` | that status is `accepted`; unverified |
| `input_instance_id`, `input_seq`, `input_head` | `None` | verified ledger row | the whole input transaction passed |
| `artifact_findings` | `None` | second `verify_artifact` | after the input transaction; an empty tuple means verified |
| `allocated_run_id`, `prepare_findings` | `None` | `Prepared` | `prepare` returned |
| `prepare` | `None` | `Prepared.invocation` | `refused`, `sealed`, or `raised` |
| `run_id` | `None` | sealed invocation | the invocation was sealed and matched the call |
| `execute_attempted` | `false` | coordinator | `true` immediately before `execute` is called |
| `launch_observed` | `no` | coordinator, then `observed_launch` | `not-proven` immediately before `execute`; replaced when `execute` returns |
| `execution` | `None` | `Result.status` | `execute` returned |
| `exit_code`, `output_sha256` | `None` | `Result` | the result carries that optional field |
| `runner_findings` | `None` | `Runner.findings` | `execute` returned |
| `error_document_sha256` | `None` | `Runner.evidence` | the runner retained an error document |
| `output_store_called` | `false` | coordinator | immediately before output STORE is called |
| `output_store_status` | `None` | original `StoreOutcome.status` | output STORE returned a `StoreOutcome` |
| `output_store_claim` | `None` | original `StoreOutcome` `seq`, `head`, `sha256`, `size` | that status is `accepted`; unverified |
| `publication_rows` | `None` | original `StoreOutcome.publication` | 23 rows when STORE returned a `Publication`; `not-exposed` when STORE accepted without one |
| `publication_accepted`, `publication_findings`, `publication_csv_sha256`, `publication_destination_unchanged` | `None` | the same `Publication` | STORE returned a `Publication` |
| `output_instance_id`, `output_seq`, `output_head` | `None` | verified ledger row | the whole output transaction passed |

A claim and a verified identity are never merged. A claim with no verified identity means that STORE reported success and the coordinator did not confirm it. A reader must not use a claim as a trusted head.

A `TrustRefusal` keeps its own reason and its own evidence keys. The coordinator adds one key, `bound_run`, defined below. The accepted evidence already uses keys such as `held`, `seq`, `head`, and `path`, so nothing is added beside them. In fixture mode and in unbound real mode the accepted evidence, including its accepted `launches` counter, is unchanged.

## Restart

```
# Frozen recover contract remains. Public API unchanged.
# recover(section_root, trusted_seq, trusted_head, container, needed)
# Real component recovery uses the p01.n6 view of ED-37B-1, the same
# object type that inspection receives. A raw sorter Container fails.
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

## Final integrity and return

```
PROCEDURE finish_bound_run(opened, state, outcome, attempt):
   # ED-37B-7, ED-37C-2. Every path after plan binding ends here, including
   # refused, not-run, routing-error, failed, and TrustRefusal.
   final.installed_identity = "intact", or the first failure of:
         verify_artifact(call) is empty
         sibling final manifest, folder digest, and executable digest match
         exactly 26 files and 4 directories including
         _internal/integration_design/, and only manifest.json and
         project01_v1.0.0/ at the top
         # So no work directory and no output is inside the version root.
   IF state.pair is NOT_ESTABLISHED:
      # outcome is always the TrustRefusal of ledger admission here.
      final.held_state = "not-established"
      final.anchor_evidence = "admitted", or the reason that
                              admit_anchor_evidence returns
      # Read-only diagnostics. held_state and load_trusted_snapshot are not
      # called, because there is no pair to give them. A pair is not taken
      # from the anchor, the ledger, or the configuration.
   ELSE:
      final.held_state = "intact", or the reason of
                         held_state(section_root, anchor_path, state.pair)
      # The artifact check does not replace this check.
   bound_run = { attempt, pair: state.pair or None, final,
                 replaced_result: None }
   IF type of outcome is TrustRefusal:
      return TrustRefusal(outcome.reason,
                          outcome.evidence plus the key bound_run)
      # First reason and every original evidence key unchanged. A final
      # failure is recorded in bound_run.final and does not replace them.
   IF state.pair is NOT_ESTABLISHED:
      return TrustRefusal("trusted pair not established", bound_run)
      # Unreachable by the order of run_real_machine. Kept fail-closed.
   IF installed_identity or held_state is not intact:
      bound_run.replaced_result = the stage schedule and reason
      return TrustRefusal(the first failing reason,
                          its evidence plus the key bound_run)
      # Replaces a completed, failed, not-run, or routing-error report.
   encoded = encode_report(P01.count row and the unavailable rows)
   IF encoded is not a report:
      return refuse_configuration("report admission failed")
      # Accepted behaviour. Committed sections are retained.
   return MachineRun(report bytes, report, ED-6 evidence)
   # Never repair or write the anchor here. An initial wrong pin remains
   # ConfigurationRefusal.
```

## What this pseudocode does not do

It does not write Python. It does not change INFRA-01, INFRA-02, INFRA-03, the accepted core, or the frozen coordinator design. It does not expand the four-N domain. It does not implement I-20. It does not fabricate P02–P09 data. It does not claim §F.8. It does not approve ED-37-4, ED-37-5, ED-37-8, ED-37B-1 through ED-37B-7, or ED-37C-1 through ED-37C-3.
