# INFRA-03 universal sorter and section store — pseudocode

**Status: amended in Assignment 14 and frozen for implementation.** Not an acceptance of a program. Where §17 and §18 differ, §18 governs.

Each step cites a governing passage or is marked **Engineering decision** with the ED number from `REQUIREMENTS.md`. Where an Assignment 13 paragraph and §17 differ, §17 governs. ChatGPT's flowchart is an independent reading of the README. It is not derived from this file. The diagrams are preserved at the start of `FLOWCHART.md`.

The sorter does not perform a mathematical operation, convert a unit, guess a missing value, or overwrite a conflicting record. The sorter is permanent. The rule container varies. The rule language is `machine-sorter.rules` 1.1.0.

Names of procedures are the operation ids in §G.4.4.5 and §G.4.4.13.

## Shared values

```
PROCEDURE open_container(rule_bytes, architecture_bytes,
                         trusted_rules_sha256, trusted_architecture_sha256):
   # Engineering decision ED-19. F-17. N-1 through N-5.
   # The caller does not supply a registry, a checked flag, or a rule object.
   rules = read_rules(rule_bytes, bootstrap_registry)
   IF rules is an exchange rejection:
      return that rejection and stop
   architecture = read_rules(architecture_bytes, bootstrap_registry)
   IF architecture is an exchange rejection:
      return that rejection and stop
   IF SHA-256(canonical bytes of rules) ≠ trusted_rules_sha256
      OR SHA-256(canonical bytes of architecture) ≠ trusted_architecture_sha256:
      return ruleset-not-approved and stop
   checks = check_rules(rules, architecture, trusted_architecture_sha256)
   IF any check failed:
      return the CSV and stop
   registry = generate(rules)
   return rules, architecture, registry, both trusted digests

approved container = that result.
   Every later operation calls open_container on the bytes it was given.
   A substituted registry is not an input.

rejection(check, record, table, key, column, rule_id, expected, actual, reason)
   is one S.T.Rejection row. §G.4.4.8.
   The neutralized CSV has those columns in that order.
   Engineering decision ED-4: return the rows and the CSV. Do not exit.

section_root is one approved runner root supplied with the call.
   Engineering decision ED-10. The runner's containment rules apply inside it.
```

## Typed order

```
PROCEDURE compare(left, right, value_kind):
   # §G.4.4.6 S.V3. Engineering decision ED-7 for kinds S.V3 does not name.
   IF value_kind is INT, NAT, or POS:
      compare the integers numerically
   ELSE IF value_kind is RAT, TIME, WIDTH, or HEIGHT:
      compare the rational values numerically
   ELSE IF value_kind is BOOL:
      false is before true
   ELSE IF value_kind is TEXT, ID, ENUM, SHA, RUN, or VER:
      compare Unicode code points from the first scalar
   ELSE:
      # OFFSET is not a column type. §G.4.4.2.
      refuse with constraint applicability, S.K2
   Equal values compare equal.
   Exact equality of exchange values is the equality used by
   duplicate, conflict, and S.C.unique-elements.
   Engineering decision ED-7.
```

```
PROCEDURE compare_keys(left_key, right_key):
   # S.V3: key parts in key order. The first difference decides.
   FOR each part index in order:
      result = compare(left_key[index], right_key[index], that column's kind)
      IF result is not equal:
         return result
   return equal
```

```
PROCEDURE order_rejections(rows):
   # REQUIREMENTS §17.4. This is the CSV order.
   Sort by step number,
      then record_id by Unicode code point, with an empty id last,
      then the check spelling,
      then the table,
      then the canonical key spelling,
      then the column.
   return that order
```

## S.OP.READ

```
PROCEDURE read_rules(bytes, bootstrap_registry):
   # §G.4.4.2. The bootstrap registry is hand-written.
   # Schema id machine-sorter.rules, version 1.1.0.
   # It does not call CHECK, GENERATE, or SORT.
   # S-1: INFRA-01 errors are returned with their paths, unchanged.
   return decode_document(bytes, bootstrap_registry)
```

## S.OP.CHECK

```
PROCEDURE check_rules(rule_document, architecture_reference, trusted_reference_sha):
   # §G.4.4.7. F-5: compare with the architecture reference.
   # F-17: approval needs both digests and a passing check.
   # The bootstrap decode has already succeeded (S.OP.READ).
   # Engineering decision ED-21: Arch* columns are REQUIREMENTS §17.2.
   # H-1 through H-9 are not reconstructed.

   checks = empty list

   # S.K1, widened by F-9.
   FOR each rule table:
      refuse repeated primary keys
   refuse a repeated tag or rule_id
   refuse an orphan row whose parent key is absent
   refuse a table name that equals a bundle name          # F-2, name-collision
   refuse reserved names KeyPart, SourceRef, sources
      except the bundle field sources required by F-12

   # S.K2.
   FOR each ColumnRule:
      IF column_type is OFFSET:
         refuse                                          # §G.4.4.2
      IF column_type, list item type, unit, or constraint id
         is outside its closed list:
         refuse
      IF a numeric constraint is on a non-numeric type:
         refuse
      IF a list constraint is on a non-LIST type:
         refuse
      IF presence is conditional and no ConditionRule exists:
         the condition checks below refuse it           # S.K5

   # S.K3 and F-9.
   FOR each TableRule:
      key_columns is non-empty
      each key column exists, is required, is not LIST,
         and has is_key true
      each is_key column is in key_columns
      refuse BOOL, LIST, and KEY as a key column

   # S.K4.
   FOR each ForeignKeyRule:
      referencing columns exist in the stated order
      target_columns equal the target's key_columns in order
      types and units are equal pairwise
      presence is required or optional
      scope is same-bundle, upstream, or either

   # S.K5.
   Build the column-condition graph.
   FOR each ConditionRule:
      when_column is in the same table and is ENUM or BOOL
      when_values are members of that column
      the dependent column has presence conditional
   IF the graph has a cycle:
      refuse

   # S.K6, including the field-condition codes in §G.4.4.2.
   FOR each BundleRule:
      the field is a table or a scalar, not both
      a table appears in at most one field of its bundle
      scalar types and units are valid when the field is a scalar
      IF max_rows is present:
         min_rows ≤ max_rows
   FOR each FieldConditionRule:
      the field's presence is conditional
         otherwise not-conditional-field
      the controller exists
         otherwise unknown-controller
      a missing FieldConditionRule for a conditional field
         is missing-field-condition
      a table controller has max_rows 1
         otherwise controller-not-singleton
      the controller type is ENUM or BOOL
         otherwise bad-controller-type
      when_values are members
         otherwise bad-controller-value
   IF the field-condition graph has a cycle:
      refuse field-condition-cycle

   # S.K7, F-6.
   FOR each RelationRule:
      both columns exist
      both types are in {RAT, TIME, WIDTH, HEIGHT}
      both types are equal and both units are equal
      op is lt or le

   # S.K8, F-8, F-11.
   FOR each Edge:
      from_bundle is exactly one producer bundle
      the (rule set, command) graph of edges is acyclic
      FOR each pipeline, steps in step order:
         start and join tables belong to that producer bundle
         no table is repeated in the pipeline
         a step's columns are columns of tables already in the tuples
         join pairs have equal types and units
         status ok_values and blocked_values are disjoint
      FOR each EdgeMap:
         the pipeline's last expect has a suitable cardinality
            any cardinality for a table destination
            exactly-one or zero-or-one for a scalar destination
         source and destination types and units are equal
   At rule level, every required consumer field has at least one
      contributor among the edges and the fixture.
   # F-7, F-18: planned-stage coverage stays with PROJECT-10.
   # Do not invent a StagePlan check here.

   # S.K9 and S.K10, against architecture_reference. ED-21.
   FOR each rule row in the comparison columns of §17.2:
      an equal Arch row exists
      otherwise the S.K9 or S.K10 mismatch for that table
   FOR each Arch row in those columns:
      an equal rule row exists
   A mismatch on ArchFieldCondition is field-condition-mismatch.
   FOR each command in the reference:
      exactly one request bundle and one result bundle

   # S.K11. Engineering decision ED-16. F-10.
   FOR each bundle in BundleRule:
      exactly one SectionRule exists
      its command is one of the rule set's Command rows
      no two commands share a section
      every listed operation exists in the architecture reference
         for that executable
      IF role is output:
         there is exactly one SectionWriter
         its kind is invocation
         the token job is a failed check, not an alias
         its component equals owner
         its command equals the section command
         owner equals the rule set's executable
      IF role is input:
         every writer is fixture, or an edge whose to_bundle is this bundle

   # F-19: producers and consumers name executables that exist.
   # A consumer that is not listed is unauthorized-reader.

   IF any check failed:
      return the CSV and do not offer the rule-set SHA for approval
   return the passing CSV
```

An output section whose SectionWriter kind is `invocation`, with the equalities above, passes S.K11. Kind `job` fails S.K11.

## S.OP.GENERATE

```
PROCEDURE generate(checked_rule_set):
   # §G.4.4.5. S.V8: per-field structure and value kinds only.
   # REQUIREMENTS §12 states the mapping.
   # Conditional and optional fields are registry presence optional.
   FOR each table:
      emit an object type with fields in position order
   FOR each bundle:
      emit an object type
      table fields are lists of the row type
      the sources field is an optional list of SourceRef     # F-12
   emit the KeyPart object type                               # §G.1.4
   return schema(schema id, schema version, bundle name, types)
   # Do not call take_registry on a schema that failed CHECK.
```

## S.OP.TAG

```
PROCEDURE tag(payload, checked_rules, bundle_name):
   # §G.4.4.5 S.OP.TAG. S.V4.
   records = empty
   FOR each present table field:
      IF the table has zero rows:
         emit one empty-table record
      FOR each row:
         emit one cell record per present non-key cell
         IF the table's columns are all key columns,
            OR the row has no present non-key cell:
            emit one row record
   FOR each present scalar field:
      emit one scalar record
   # Absent optional fields emit nothing. §G.4.4.3.
   return records
```

## S.OP.SORT

```
PROCEDURE sort(tagged_bytes, writer_context, container_bytes, trusted_digests):
   # §G.4.4.5 steps, in the order REQUIREMENTS §17.3 requires.
   # No partial bundle. S.V6.
   # The tagged schema is machine-sorter.tagged 1.0.0, hand-written.

   container = open_container(container_bytes, trusted_digests)
   IF container is a refusal:
      return that refusal and stop

   # Decode before any untrusted field is read. §17.3. §13 row 1.
   decoded = decode_document(tagged_bytes, tagged_schema)
   IF decoded is an exchange rejection:
      return that rejection unchanged and stop

   # Trusted identity, only from the decoded document.
   IF decoded.ruleset_sha256 ≠ container.rules_sha256
      OR decoded.ruleset_id ≠ container.ruleset_id
      OR decoded.ruleset_version ≠ container.version:
      return [rejection(ruleset-not-approved)] and stop

   # Step 3a. §G.4.4.12. The context is the argument, never a SourceRef.
   IF NOT writer_permitted(writer_context, section_rule):
      return [rejection(unauthorized-writer)] and stop

   rejections = empty
   admitted = empty
   seen_record_ids = empty

   FOR each record in submission order:
      IF record.record_id was already seen:
         add duplicate
         # The second record is not admitted. §17.3.
         continue
      remember record.record_id
      # Steps 3 and 4. A failure here admits nothing. No cascade.
      IF the tag does not resolve to a rule of this kind:
         add unknown-tag
         continue
      IF kind is cell AND the column is a key column:
         add key-tagged
         continue
      IF kind is cell or row:
         IF key names, order, or value kinds differ from key_columns:
            add bad-key
            continue
      admit the record

   # SourceRef shape. Valid rows are retained, including unreferenced ones.
   # S.V2. A failure here is a rejection and the row is not retained.
   FOR each SourceRef:
      IF ref_id is repeated OR the full tuple is repeated:
         add duplicate
      IF origin is upstream AND source_run is absent:
         add condition
      IF origin is not upstream AND source_run is present:
         add condition

   # Steps 5 and 6, on admitted cell and scalar records.
   # A cell rejected here still counts as present for step 8.
   FOR each admitted cell or scalar:
      IF the value field count is not exactly one,
         OR the present field's kind is not the rule's kind:
         add wrong-type
         mark the cell rejected
      ELSE IF the type is ENUM AND the value is not a member:
         add bad-enum
         mark the cell rejected
      ELSE IF an S.C constraint fails:
         add constraint
         mark the cell rejected
      IF the unit is present when the rule's unit is —,
         OR absent when the rule's unit is not —,
         OR different from the rule's unit:
         add wrong-unit
         mark the cell rejected
      # No unit conversion. §G.4.4.5 step 6.

   # Step 7.
   Group admitted cell, row, and scalar records by (table, key)
      or by the scalar field.
   IF two empty-table records name one table:
      add duplicate
      # Do not admit the second empty-table record.
   IF the same cell identity appears twice with equal values:
      add duplicate
      mark those cells rejected
   IF the same cell identity appears twice with different values:
      add conflict
      mark those cells rejected
      # Do not overwrite. §G.4.4.5 step 7.
   IF the same scalar appears twice:
      the same two spellings, duplicate or conflict
      mark the scalar rejected

   # Step 8. Key columns come from the record key, not from key cells.
   # A cell rejected in steps 5–7 still counts as present.
   FOR each grouped row:
      FOR each required non-key column:
         IF no cell was admitted for it:
            add missing-required
      Apply ConditionRule in dependency order.
         The graph is acyclic because CHECK refused a cycle.
         A rejected controller is not judged again.
         An ambiguous controller is condition.
         Present when it must be absent, or absent when it must be present:
         add condition
      FOR each RelationRule on this table:
         # Engineering decision ED-17.
         IF both operands are present AND both are valid:
            compare them numerically under op lt or le
            IF the comparison fails:
               add relation
         # An allowed absence is not a relation rejection.
         # A missing required value stays missing-required.
         # A rejected operand is not compared.

   # Step 9. Whole tuple. §G.4.4.2 worked example, E-S9. ED-17.
   FOR each foreign key:
      Classify each referencing column as absent, present-and-valid,
         or present-and-rejected.
      A key column is read from the key.
      IF any referencing column is present-and-rejected:
         do not compare the tuple
      ELSE IF every referencing column is absent:
         IF presence is optional:
            skip
         ELSE IF missing-required has already named those columns:
            skip
         ELSE:
            add missing-reference
      ELSE IF some referencing column is absent:
         add bad-reference
      ELSE:
         Look for one target row whose key equals the whole tuple.
         Scope same-bundle searches this document.
         Scope upstream requires a SourceRef claim of that table and typed key.
            # F-20. The bytes are not opened here.
         Scope either accepts either place.
         IF no target:
            add missing-reference
   FOR each source_refs id on an admitted record:
      IF no retained SourceRef has that ref_id:
         add bad-reference

   # Step 10. Scalar presence is not table cardinality. §17.3.
   FOR each bundle field:
      Apply FieldConditionRule as §G.4.4.2 states it.
      A missing or ambiguous controller is condition,
         except a correctly absent conditional controller,
         which makes the dependent field absent.
      A rejected controller is not judged again.
      IF the field is a scalar:
         IF it is required AND no scalar record was admitted:
            add cardinality
         # An optional scalar that is absent has no record.
      IF the field is a table:
         IF an empty-table record exists AND the table has a row:
            add cardinality
            # A duplicate empty-table rejection from step 7 is also kept.
         IF it is required AND it has neither rows nor an empty-table record:
            add cardinality
         IF the field is present AND the row count is outside [min_rows, max_rows]:
            add cardinality
   # Combined conditions are not computed. §G.4.4.2.

   IF rejections is not empty:
      return order_rejections(rejections)
      # No payload. S.V6.

   # Step 11. Sort, then encode. §17.3.
   Attach every retained SourceRef, including one no record cites.
   Sort each table's rows with compare_keys.          # S.V3
   Encode the payload canonically through container.registry.
   # Leave scalars, empty tables, absent optionals,
   # SourceRef rows, and list contents unchanged.     # S.V2
   placements = one placement per admitted record     # Engineering decision ED-6
   return payload, placements, sources
```

```
PROCEDURE writer_permitted(context, section_rule):
   # §G.4.4.12 output check and input check.
   # WriterContext.kind is a different ENUM from SectionWriter.kind.
   IF section_rule.role is output:
      require context.kind = invocation
      require context.invocation.component = section_rule.owner
      require context.invocation.command = section_rule.command
      require the bundle is that command's result bundle
      require context.ruleset_sha256 = approved digest
      require context.invocation.run_id is present
   ELSE:
      IF context.kind is fixture:
         require a fixture SectionWriter
      ELSE IF context.kind is edge:
         require that edge_id among the writers
         require the edge's to_bundle = this bundle
         require to_stage's command = the section command
      ELSE IF context.kind is assembled:
         # §G.4.4.5 ASSEMBLE and §G.4.4.13.
         require every contributor is fixture or edge
         require every contributor already authorized
      ELSE:
         return false
   return true
```

## S.OP.ROUTE

```
PROCEDURE route(producer_bytes, edge_id, source_context,
                container_bytes, trusted_digests, caller):
   # §G.4.4.4. REQUIREMENTS §17.5.
   # One producer. Several pipelines, each over that bundle.

   container = open_container(container_bytes, trusted_digests)
   IF container is a refusal:
      return that refusal and stop
   edge = the Edge whose edge_id equals the argument
   IF edge is absent
      OR edge.from_bundle ≠ the producer bundle
      OR caller is not an approved reader of the destination:
      return unauthorized-reader and stop
      # Nothing is mapped. F-19.

   producer = the decoded producer document
   # Copied values are compared with these bytes and the approved maps.
   # A comparison that cannot be performed is identity_only. §17.5.

   contributions = empty
   # Pipelines run in Unicode code-point order of pipeline id.
   FOR each pipeline in that order:
      tuples = empty
      FOR each step in ascending step number:
         IF op is start:
            tuples = rows of step.table in the producer payload
         IF op is join:
            tuples = pairs where on_right equals on_left
         IF op is filter:
            keep tuples whose column value is in values
         IF op is expect:
            IF the count does not match the cardinality:
               return outcome routing-error and stop this edge
         IF op is status:
            # Unknown is judged before blocked, for the whole step.
            # Engineering decision ED-18. Tuple order does not matter.
            IF any tuple's status is in neither list:
               return outcome routing-error and stop this edge
            IF any tuple's status is in blocked_values:
               return outcome blocked and stop this edge
      IF the final tuple count is 0
         AND the last expect is zero-or-more or zero-or-one
         AND the destination is a table field:
         emit one empty-table record
      FOR each EdgeMap of this pipeline:
         FOR each tuple:
            build the destination cell or scalar by copying
            IF to_key is same-key:
               copy the source key
            IF to_key is from-columns:
               build the key from the named columns
            IF to_key is fixture-qualified:
               prepend the producing stage's fixture_id
                  from source_context, not the consumer's fixture
               IF that id disagrees with the SourceRef chain:
                  return outcome routing-error
            IF this destination cell or scalar was already emitted:
               return outcome routing-error    # map-collision, even if equal
            emit the record
            emit a SourceRef: origin upstream, the run, the source table,
               the source key, the document SHA, and the map's role
            compare the copied value with producer_bytes and the map
            IF the source bytes were not supplied:
               record identity_only
            ELSE IF the value differs:
               record a problem
   # Contribution-level SORT checks 3 through 6, and no duplicate
   # cell within the contribution. §G.4.4.4.
   record_rejections = those checks
   IF record_rejections is not empty:
      # Engineering decision ED-18.
      return outcome routing-error, order_rejections(record_rejections)
      # No partial contribution. Not blocked. Not routed.
   IF problems is not empty OR identity_only is not empty:
      # complete is false. §17.5. V-1 through V-3.
      return those lists with the records
   return outcome routed, records, source refs
```

I-01 is this procedure on the nine-step table in §G.4.4.4. The phase filter runs before the Fit cardinality check. I-04 is three independent pipelines.

A fixture document that fails checks 3 through 6 returns `order_rejections` of those rows. It is not given an edge outcome. ED-18.

## S.OP.ASSEMBLE

```
PROCEDURE assemble(present_sources, section_rule, container_bytes,
                   trusted_digests, stage_context):
   # §G.4.4.5. Engineering decision ED-8. REQUIREMENTS §17.5.
   container = open_container(container_bytes, trusted_digests)
   IF container is a refusal:
      return that refusal and stop
   # Destination rule set, bundle, and stage come from the container
   # and the trusted stage context. A substituted record list is not used.

   derived = empty
   FOR each present contribution:
      derived_records = route or sort of its verified source bytes
      IF the caller also supplied a record list
         AND that list differs from derived_records:
         do not use the supplied list
      remember the derived outcome and records

   # Classify every present contribution before waiting.
   IF any derived outcome is routing-error:
      return routing-error and the structured rows of every present failure
      # A blocked contribution's rows are kept beside that outcome.
      # A missing required contributor does not hide this result.
   IF any derived outcome is blocked:
      return blocked and those rows
      # Do not wait. Do not sort.

   IF a required contributor of the planned stage is absent:
      return waiting
      # E-S7e. Do not sort. This is not a rejection.

   # Class 1.
   FOR each derived contribution:
      IF NOT writer_permitted(contribution.context, section_rule):
         add unauthorized-writer for that contribution
   IF any unauthorized-writer was added:
      return those rejections

   # Class 2.
   IF any destination cell is claimed by two contributions:
      return contribution-conflict
   IF any destination scalar is claimed by two contributions:
      return contribution-conflict
   IF one contribution has an empty-table record for a table
      AND another contribution has a row of that table:
      return contribution-conflict
      # Always, including equal values. §G.4.4.4.

   # Class 3.
   union = all derived records, with every contribution's SourceRefs kept
   context = assembled WriterContext listing every contributor
   return sort(union, context, container_bytes, trusted_digests)
```

The caller stores a successful request with that assembled context (§G.4.4.13). The caller prepares and executes the consumer only after this SORT succeeds (§G.4.4.4). Plan-level StagePlan coverage stays with PROJECT-10.

## Source verification

```
PROCEDURE verify_sources(document, loaded_sources, edge_maps):
   # V-1, V-2, V-3. X.V1 through X.V4. N-1: re-derive from verified bytes.
   problems = empty
   identity_only = empty
   FOR each SourceRef:
      IF origin is upstream:
         IF no approved edge map from that producer bundle
            matches this reference:
            add to problems
         ELSE:
            compare the loaded published bytes
      IF origin is fixture:
         compare the fixture bytes
      X.V1: the document SHA-256 equals source_document_sha256
      X.V2: the source table exists and exactly one row has source_key
      X.V3: each copied value equals the source value
      X.V4: each KeyPart kind matches the source key column
      A comparison that cannot be performed because the source
         bytes were not supplied is identity_only, not a silent pass
   complete = (problems is empty AND identity_only is empty)
   return problems, identity_only, complete
```

## S.OP.STORE

```
PROCEDURE store_output(runner, result, offered_bytes, expected_invocation,
                       container_bytes, trusted_digests):
   # §G.4.4.13. REQUIREMENTS §17.6. The WriterContext is not an argument.

   container = open_container(container_bytes, trusted_digests)
   IF container is a refusal:
      return that refusal
      # Nothing is written.

   context = WriterContext built from expected_invocation
   context.kind = invocation
   context.component = expected_invocation.component
   context.command = expected_invocation.command
   context.run_id = expected_invocation.run_id
   IF result.component ≠ expected_invocation.component
      OR result.command ≠ expected_invocation.command
      OR result.run_id ≠ expected_invocation.run_id
      OR NOT writer_permitted(context, output_section):
      return unauthorized-writer
      # Do not publish.

   IF offered_bytes are not the bytes result identifies as the output:
      return the runner publication refusal
      # Identity matched and publish will not be asked to store other bytes.
      # ED-13. No new sorter spelling.

   # Normalization. Engineering decision ED-12. S.V2.
   tagged = tag(payload of offered_bytes, container.rules, result bundle)
   sorted = sort(encode the tagged document, context, container_bytes, trusted_digests)
   IF sorted is a rejection:
      return that rejection
   IF canonical payload bytes of sorted ≠ canonical payload bytes
      of offered_bytes:
      return normalization-mismatch
      # Nothing is stored. The stored file, when storage proceeds,
      # remains the original verified document.

   final = section_root / sections / ruleset_id / bundle / run_id.json
   staging = a new ordinary name in that section folder, absent now
   IF the lexical or containment check fails:
      return the runner finding kind for that fact
      # ED-10. No file is created.

   # The lock is acquired before publish and before the final name exists.
   # A busy caller creates no file. §17.6.
   locked = acquire_ledger_lock()
   IF locked is ledger-busy:
      return ledger-busy

   IF an entry of any kind exists at final:
      release the lock
      return section-exists
   chain = verify_ledger_chain()
   IF chain is not intact:
      release the lock
      return ledger-mismatch

   publication = runner.publish(result, offered_bytes, staging,
                                expected_invocation)
   # The accepted four-argument signature. ED-5.
   # staging is not the final path. os.replace is not used on the final name.
   IF publication is not accepted:
      remove staging if this call created it
      release the lock
      return the publication record                 # ED-13

   IF SHA-256(staging bytes) ≠ result.output_sha256:
      remove staging
      release the lock
      return not accepted                           # ED-13

   TRY os.link(staging, final)
   ON file-exists:
      remove staging
      release the lock
      return section-exists                         # ED-11
   ON any other link failure:
      remove staging
      release the lock
      return store-unsupported                      # ED-11
   # Until staging is removed, the link count is 2.
   # That interval is not an accepted file.
   remove staging

   read final back under the ordinary-file rule
   IF the link count is not 1:
      # Do not append. The runner finding is hard-link.
      release the lock
      return hard-link
   IF the bytes differ from offered_bytes:
      # The final name exists and has no ledger entry.
      # Do not delete it. SS-3. ED-13.
      release the lock
      return not accepted
      # A later LOAD, once the lock is gone, is section-unrecorded.

   entry = the SectionRecord for this file          # ED-20
   appended = append_entry(entry)                   # the lock is already held
   # Read the committed entry back before releasing the lock.
   IF appended is not accepted:
      release the lock
      return not accepted
      # No rollback of the final name.
   release the lock
   return accepted, seq, sha256, size, head digest
```

```
PROCEDURE store_input(fixture_or_edge_bytes, source_context, offered_bytes,
                      container_bytes, trusted_digests):
   # §G.4.4.13 input sections. No runner.publish.
   # Canonical bytes alone are not the request. §17.6.
   container = open_container(container_bytes, trusted_digests)
   derived = SORT or ASSEMBLE of the verified fixture or edge bytes
   IF derived is a refusal:
      return that refusal
      # Nothing is stored.
   request_bytes = the canonical document of that derived request
   IF offered_bytes were supplied:
      # Engineering decision ED-22. §18.1. Two comparisons.
      IF their canonical payload bytes ≠ the derived payload bytes:
         return normalization-mismatch, scope payload
         # Nothing is stored. S.V2 compares payloads, not envelopes.
      IF offered_bytes ≠ request_bytes:
         return normalization-mismatch, scope document
         # The payloads match. The envelope or the provenance differs.
         # Nothing is stored.
   # When offered_bytes are absent, the stored bytes are request_bytes.
   context = the fixture, edge, or assembled context of that derivation
   IF NOT writer_permitted(context, input_section):
      return unauthorized-writer
   instance_id = "in-" + 32 lowercase hex digits     # ED-9
   # Then the same lock, absent-path, link, read-back,
   # and ledger steps as store_output.
   # The stored bytes are request_bytes.
   IF context.kind is assembled:
      record contributors_sha256 of the canonical ContributorList
      and the Contributor rows
```

```
PROCEDURE acquire_ledger_lock():
   # SS-1. Engineering decision ED-14.
   TRY create ledger/.lock with O_EXCL
   ON already exists:
      return ledger-busy
      # Do not remove the lock. Do not create a final file.
```

```
PROCEDURE append_entry(entry):
   # Called only while this call holds ledger/.lock. SS-2. ED-20.
   # The chain was verified by the caller under the same lock.
   entry.seq = head.seq + 1, or 1 when the ledger is empty
   IF seq > 1:
      entry.previous_entry_sha256 = SHA-256(canonical bytes of the head)
   # Optional columns are omitted when absent.
   # The document schema is machine-sorter.ledger 1.0.0, root SectionRecord.
   Write the canonical document to a unique temporary file.
   fsync it.
   Read it back.
   IF the read-back differs:
      remove the temporary
      return not accepted
      # The temporary is not a committed entry. The lock stays held
      # until the caller releases it.
   name = ledger / canonical-decimal(seq) + ".json"
   # ledger/01.json is not seq 1.
   TRY os.link(temporary, name)
   ON file-exists or other link failure:
      remove the temporary
      return section-exists or store-unsupported, as ED-11
   remove the temporary
   Read the committed entry back.
   IF it differs OR its link count is not 1:
      # Linked and not accepted. Do not roll the name back.
      return not accepted
   return accepted
```

If the process stops after `os.link` of the section and before the entry is appended, the lock remains. A later call receives `ledger-busy` and creates no file. This procedure does not break that lock and does not delete the final file. After a person removes the lock, LOAD of that final file is `section-unrecorded`.

Concurrent STORE uses ED-23. A caller that finds the ledger lock receives `ledger-busy` and creates no final file. After the lock is acquired, an existing final destination is `section-exists`. After the lock is acquired and the destination is absent, verification continues. `os.link` raising file-exists is also `section-exists` and is not an overwrite. There is no automatic stale-lock removal and no rollback of a created final section. After an accepted STORE releases the lock, a later STORE of that path is `section-exists` and the accepted bytes stay. A second STORE of a different new path, while the lock is held, receives `ledger-busy` and creates no final file.

No durability against power loss is claimed. Restart acceptance is this re-verification. HMAC is not an input. A stored accepted bit is not an input.


```
PROCEDURE verify_ledger_snapshot():
   # Engineering decision ED-24. §18.3. Called under the lock,
   # or by LOAD after observing that no lock exists.
   first = names, bytes, and file identities of the canonical entries
   second = the same read again
   IF first differs from second in names, bytes, or identities:
      return ledger-mismatch
      # Do not append. Do not decode a section.
   FOR each entry in that stable snapshot:
      IF the file is not an ordinary single-link file:
         return the runner finding for that fact
      IF the bytes do not decode as machine-sorter.ledger 1.0.0:
         return ledger-mismatch
      IF the canonical bytes differ from the file bytes:
         return ledger-mismatch
      IF the filename is not ledger / canonical-decimal(seq) + ".json":
         return ledger-mismatch
      IF seq is 1 AND previous_entry_sha256 is present:
         return ledger-mismatch
      IF seq > 1 AND previous_entry_sha256 ≠
         SHA-256(canonical bytes of the previous entry):
         return ledger-mismatch
      IF the instance triple (ruleset_id, bundle, instance_id) repeats:
         return ledger-mismatch
      IF path ≠ sections / ruleset_id / bundle / instance_id + ".json":
         return ledger-mismatch
   IF the sequence numbers are not exactly 1, 2, …, maximum:
      return ledger-mismatch
      # A missing middle entry is a gap.
      # Deleting the highest sequence leaves a contiguous prefix.
      # This procedure does not claim to detect that deletion
      # when no trusted head is supplied.
   return the snapshot and its head
```

## S.OP.LOAD

```
PROCEDURE load(ruleset_id, bundle, instance_id, trusted_head):
   # §G.4.4.13. LOAD never writes.
   # trusted_head is optional. Absence is not the empty digest.

   IF ledger/.lock exists:
      return ledger-busy
      # Do not decode. Do not remove the lock. §17.6.

   snapshot = verify_ledger_snapshot()          # ED-24
   IF snapshot is a refusal:
      return that refusal
      # Do not decode a section.
   entries = the snapshot entries
   # ledger/01.json is not an entry. ED-9. ED-20.

   IF entries is empty:
      # The chain has no link to break. The chain check passes.
      # Next STORE sequence is 1.
      IF trusted_head was supplied:
         return ledger-mismatch
         # Do not decode.
      return section-unrecorded
      # Do not report chain-intact-unanchored for a missing section.

   IF the sequence numbers are not exactly 1, 2, …, maximum:
      return ledger-mismatch
      # A missing middle entry is a gap. Do not look up the section.
      # Deleting the highest sequence is not this case:
      # the surviving names are still 1 through the new maximum.

   IF any seq > 1 has previous_entry_sha256 different from
      SHA-256(canonical bytes of entry seq - 1):
      return ledger-mismatch
      # Do not decode the section. E-S21.

   head = the entry with the greatest seq
   IF trusted_head was supplied
      AND trusted_head ≠ SHA-256(canonical bytes of head):
      return ledger-mismatch
      # A trusted head that names a deleted tail does not match
      # the surviving head. Do not decode.

   entry = the committed entry for this instance
   IF entry is absent:
      return section-unrecorded
      # The prefix may be intact. The status is not
      # chain-intact-unanchored.

   Read the section file under the ordinary-file rule.   # ED-10
   IF the path check fails:
      return that runner finding kind
   IF the link count is not 1:
      return hard-link
   IF SHA-256(file) ≠ entry.sha256 OR size ≠ entry.size:
      return section-modified
      # Do not decode.

   IF trusted_head was supplied:
      return decode_document(file bytes)
   # Engineering decision ED-15. SS-6.
   return chain-intact-unanchored,
      the truncation limit stated in the trust-model paragraph,
      and decode_document(file bytes)
```

Deleting the highest entry leaves a contiguous prefix. With no trusted head, LOAD of a surviving section is `chain-intact-unanchored` and then the document. LOAD of the removed instance is `section-unrecorded`. With the old head digest and a surviving section, LOAD is `ledger-mismatch`. Deleting a middle entry while a later entry remains is `ledger-mismatch` before the instance is looked up.

A section whose state is `file-created` or `ledger-recorded` but not `accepted` is not returned for use (SS-4). An entry that failed its own read-back is not `accepted`.

## Normalize

```
PROCEDURE normalize(payload, rules):
   # S.V2. Sort each table by compare_keys.
   # Leave every other part unchanged.
   return that payload
```

SORT(TAG(payload)) equals normalize(payload) for a payload the rules accept. For a payload already in that order, the canonical payload bytes are equal. The exchange envelope may differ. Callers that need a digest of a published output hash the stored document, which is the original verified bytes (ED-12), not the regenerated envelope.
