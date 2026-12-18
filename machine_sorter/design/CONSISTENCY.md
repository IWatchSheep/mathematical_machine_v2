# Independent consistency review — Assignment 13
Decision: architecture accepted in principle; design not frozen. All proposals below are V2 engineering decisions or explicit consistency repairs, not recovered historical code.

## A-1 / A-2 / relation
- A-1: prefer `invocation` in SectionWriter ENUM and conditional fields, because F-10 explicitly adopts the later S.K11 paragraph. Reject `job` rather than silently supporting two aliases. WriterContext remains separate; exact owner, command, result bundle, ruleset and run identity are mandatory. This is a proposed V2 spelling resolution, not a claim about the old implementation.
- A-2: classify a failed edge contribution's checks 3–6 or internal duplicate as `routing-error` with the original structured rejections. `blocked` only from a status rule; `routed` only with validated records. Fixture validation may return the structured rejection without pretending to be an edge. No partial contribution. Specify mixed blocked/unknown status precedence independently of iteration order (propose unknown first within the same status step; preserve ordered steps).
- Relation: approve the labeled engineering reading that only two valid, available operands trigger a relation check. A rejected cell counts as present but is not a valid operand. Absence allowed by presence rules is not a relation violation; missing required values get their own rejection. Same principle for rejected controllers and invalid FK operands.

## C-1: SORT operational completeness (§5, S.V2–6)
Pseudocode step 11 encodes before sorting; reverse the order. Step 8 must count key values supplied in key, not require key cell records. Step 10 currently uses rows/empty-table for all required fields: distinguish scalar presence and table cardinality. Step 9 omits required FK with all referencing columns absent; specify rejection without cascade when missing-required already accounts for it. Define duplicate empty-table and record_id treatment; retain full sources, including unreferenced valid source rows required by S.V2. Explicitly check SourceRef identity/uniqueness, references and allowed record shapes. Separate present, valid, and ambiguous cells and evaluate acyclic conditions in dependency order. Resolve decode vs digest precedence: strict decode first before accessing untrusted fields, then trusted rules and document digest/id/version, then writer; align §13 and pseudocode. Define exact deterministic rejection ordering. For E-S6 instantiate actual rows including valid companion columns and demonstrate precisely eight rejections, rather than counting eight labels.

## C-2: trusted derivation and assembly (§14 F-17, N-1–5, V-1–3)
Define an approved container as canonical rule and architecture bytes with both trusted digests and passing CHECK; rederive checked rules and generated registry at use, not a caller-supplied checked flag or substituted registry. Specify concrete bootstrap/Arch* field definitions and complete public record validation matrix before freezing. Route must bind producer bytes, approved edge, source identity and authorized reader before pipeline. Assemble must validate each present contribution independently, rederive from verified source/context, bind destination ruleset/bundle/stage and handle blocked/error outcomes before union. Missing required contributors means no complete request, not permission to ignore a bad present contributor. Specify collisions for scalar fields as well as cells, empty-table markers with real rows, and deterministic pipeline iteration. Verify copied values against approved edge maps and source bytes; distinguish identity_only from complete. Bind plan-level obligations to later P10 without implementing P10 now.

## C-3: STORE derivation and runner boundary (§13 N-1–5)
store_input pseudocode takes canonical_request_bytes and writer context without rederiving SORT/ASSEMBLE. Canonical bytes alone do not establish approved structure or provenance. Require rederivation from verified fixture/edge inputs, equality of offered bytes with the derived request, and bind ledger metadata to trusted inputs. For outputs derive writer identity from expected invocation and validate equality against result, not a separately substituted writer_context. Specify how the runner-approved destination root contains staging paths, and how the accepted four-argument publish is called with actual bytes. Preserve original bytes and publication evidence; never publish to final section using replace.

## C-4: append/restart and concurrency (SS-1–7)
Current append releases lock before committed-entry read-back; LOAD prose promises only accepted entries but algorithm does not establish acceptance after restart. Specify on-disk acceptance evidence or explicit restart re-verification rule; handle interruption between link and unlink (temporary hard link count >1), entry link and read-back, and stale lock. Do not treat a successfully linked but unverified entry as accepted. Propose hold own lock through committed-entry read-back, use a stable snapshot or fail closed when reading a changing ledger, and define LOAD behavior with lock present. Protect previous accepted bytes. Resolve simultaneous STORE to same name vs lock contention: final-link loser must be section-exists; distinct-path concurrent append may be ledger-busy and leave unrecorded file. Clarify whether prechecking/locking can avoid predictable orphan files, without claiming rollback after creation. Specify exact canonical ledger/contributor encoding, digest coverage, seq/path/name uniqueness, safe-path ordinary-file checks, temporary ownership and cleanup. Test every interruption boundary; distinguish transient intentional hard links from ordinary-file policy for accepted files. No durability claim against power loss.

## C-5: incorrect truncation example
EXPECTED_RESULTS §5 says deleting the last entry creates a gap and returns ledger-mismatch. This contradicts §G.4.4.13: deleting the final entry leaves a contiguous prefix. With no anchor and a request for a surviving section, chain-intact-unanchored; request for removed entry -> section-unrecorded under stated LOAD order. With old anchor and surviving section -> ledger-mismatch. Deleting a middle entry while a later entry remains is a gap -> ledger-mismatch. Fix fixture, retain stated trust limitation. Define empty ledger/head and canonical decimal filenames.

## Completion scope
Update all five design documents; preserve original independent flowchart bytes and append revisions. Provide actual independent expected fixtures and exact canonical hashes where encoding is decided. Existing nine operations, source verification, rule language 1.1.0, immutable approved components, no mathematics in sorter. No production Python, commit or push. All unresolved implementation tests remain obligations, not passes.

## Resolution recorded in Assignment 13A

The findings above are unchanged. The completed design answers them as follows.

- A-1 is ED-16. Output SectionWriter kind is `invocation`. The token `job` is rejected.
- A-2 is ED-18. A failed contribution check is `routing-error` and the structured rows are kept. A fixture returns those rows and is not given an edge outcome. Unknown status is judged before blocked inside one status step.
- The relation reading is ED-17.
- C-1 is REQUIREMENTS §17.3 and §17.4. Decode is first. Rows are sorted before they are encoded. E-S6 names eight records and eight rejections.
- C-2 is ED-19 and §17.5. The container is rederived on every use. Plan-level StagePlan coverage stays with PROJECT-10.
- C-3 is §17.6. Output identity comes from the expected invocation. Input bytes are rederived. `publish` uses the accepted four-argument signature and a staging path.
- C-4 is ED-14 and §17.6. The lock is held through the committed-entry read-back. Restart acceptance is re-verification. A linked entry that fails read-back is not accepted.
- C-5 is corrected in EXPECTED_RESULTS §5. Tail deletion leaves a contiguous prefix. A middle gap is `ledger-mismatch`.
- Bootstrap fields and the public-record matrix are §17.2, ED-21. The ledger canonical bytes and their SHA-256 are in EXPECTED_RESULTS. That encoding is ED-20.
- No production Python is in this package. Unresolved implementation tests remain obligations.

## Resolution recorded in Assignment 14

The findings above are unchanged. ChatGPT substantially accepted the Assignment 13A resolutions. The remaining amendment is S-01, S-02, and S-03.

- S-01 is ED-22. The input procedure now matches §17.6: offered document bytes must equal the derived canonical request. The S.V2 payload comparison remains a separate earlier comparison. Output storage remains ED-12.
- S-02 is ED-23. The concurrent expected result that called the other caller `section-exists` before the destination existed is corrected. An existing lock is `ledger-busy`. An existing destination under the lock is `section-exists`.
- S-03 is ED-24. A changing ledger is `ledger-mismatch`. Entry schema, canonical bytes, sequence, previous digest, path, uniqueness, and ordinary-file checks are explicit. Unanchored tail truncation is not claimed to be detected. Interruption remains the re-verification trust model.
- ED-1 through ED-21 and the approved mathematics are not reopened.

