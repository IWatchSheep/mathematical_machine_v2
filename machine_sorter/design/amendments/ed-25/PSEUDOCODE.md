# ED-25 pseudocode

**Status: proposed. Not implemented.** Each step cites the frozen requirement or is labeled ED-25. This file does not change `design/PSEUDOCODE.md`.

```
PROCEDURE project_rules(document_bytes):
   # S.V10. ED-25. The trusted reader is the bootstrap registry.
   decoded = bootstrap_decode(document_bytes)          # machine-sorter.rules 1.1.0
   IF decoded is a refusal:
      return that refusal
      # Do not try the generated meta registry.

   root = decoded.payload
   projection = empty MetaRuleset
   copy ruleset_id, version, schema, schema_version
   copy description when it is present                 # absent stays absent

   FOR each collection_id in the closed catalogue of 26:
      IF the field is absent:
         presence = absent
         rows = empty
      ELSE IF the list is empty:
         presence = empty
         rows = empty
      ELSE:
         presence = nonempty
         rows = that list, in source order
      emit one MetaCollection row (collection_id, presence)

      table = the normal or Arch table named for collection_id
      ordinal = 1
      FOR each source row in rows:
         projected = project_row(root, source row, ordinal)   # ED-25
         IF projected is a refusal:
            return that refusal
         emit projected into table
         ordinal = ordinal + 1
   return projection


PROCEDURE project_row(root, source, ordinal):
   # §5.2 keys. Optional scalars stay optional. ED-25.
   row = the semantic key columns, including ruleset_id and version
      where §5.2 puts them in the key
   row.source_ordinal = ordinal
   IF this table's key does not include ruleset_id:
      row.ruleset_id = root.ruleset_id
      row.version = root.version
      # The inverse rejects a mismatch with the root.
   FOR each other bootstrap field that is a scalar, bool, enum,
      or list of scalars:
      IF the field is absent:
         omit the column
      ELSE:
         copy the value without converting it
         # false and 0 stay present. A rational is not text.
         # An empty list stays an empty list.
   IF the table is EdgeStep:
      FOR slot in (values, ok_values, blocked_values):
         row.(slot + "_presence") = absent, empty, or nonempty
         IF nonempty:
            emit EdgeStepLiteral or ArchEdgeStepLiteral rows
            ordinals 1..length, one value column, kind matching it
            parent key is edge_id, pipeline, step
   IF two rows in one table share a semantic key:
      return refusal, duplicate-key
   return row


PROCEDURE sv10_round_trip(document_bytes, meta_rules, meta_architecture):
   # Cross-check only. REQUIREMENTS §12. Not the trusted path.
   container = open_container(meta_rules, meta_architecture,
      their trusted digests)                         # ED-19
   IF container is a refusal:
      return that refusal
   projected = project_rules(document_bytes)
   IF projected is a refusal:
      return that refusal
   sorted = SORT(TAG(projected), meta writer, container)
   IF sorted is a refusal:
      return that refusal
   rebuilt = invert(sorted payload)                  # ED-25
   IF rebuilt is a refusal:
      return that refusal
   # Independent of project_rules: encode the rebuilt payload
   # with the bootstrap registry and compare payload bytes.
   IF canonical payload of rebuilt ≠ canonical payload of
      bootstrap_decode(document_bytes):
      return refusal, payload-mismatch
   return accepted


PROCEDURE invert(sorted_payload):
   # Read the root before any collection. ED-25.
   root = MetaRuleset scalars
   collections = the MetaCollection rows
   IF their ids are not exactly the catalogue, once each:
      return refusal, collection-identity
   FOR each collection whose presence is nonempty:
      rows = that table's rows
      IF source_ordinal is not 1..n without gaps or duplicates:
         return refusal, ordinal
      IF a semantic key is duplicated:
         return refusal, duplicate-key
      rebuild objects in source_ordinal order
      FOR each EdgeStep:
         children = literals for that parent key and slot
         IF presence is nonempty AND ordinals are not 1..n:
            return refusal, literal-ordinal
         IF presence is not nonempty AND any child exists:
            return refusal, literal-presence
         IF a child has two value columns, none, or a kind
            that does not name its value column:
            return refusal, literal-variant
         IF a child parent key is missing:
            return refusal, literal-parent
         write the list, or an empty list, or omit the field
   IF any projected field cannot be placed:
      return refusal, data-loss
   return the rebuilt Rules payload
```

SHUFFLE of projection rows, when keys and `source_ordinal` values stay the same, is the same SORT result. Changing one literal value, kind, or ordinal is a different payload or a refusal. The inverse does not consult `project_rules`.
