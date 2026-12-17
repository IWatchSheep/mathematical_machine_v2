# Assignment 10 — independent consistency review
Decision: initial architecture agrees; design incomplete. No production authorization.

## Agreements
E-A.4/E-E.1–5: whole artifact verification, exact path/version/digest, no executable discovery. E-B: fresh directory, stale guard, output validation. E-C: only validated exit zero is success; mathematical nonexistence is not a crash. G.4.2/G.4.4.13: sealed invocation/result, in-process HMAC, ledger, 23 comparisons and CSV, replace publication. Section-store no-overwrite policy stays separate. No mathematical change.

## Proposed engineering decisions (not recovered historical text)
1. Ten statuses: ok, artifact-refused, stale-output, start-failed, timeout, abnormal-termination, input-error, internal-error, missing-output, invalid-output. Distinguish findings from status; invalid-output includes schema/provenance failures. Define precedence, filesystem failures and killed-process classification. Every allocated invocation reaches one terminal recorded outcome; optional exit code omitted when unavailable, never fabricated. Prepare refusal with no invocation is separate evidence. No second launch after any attempt, including timeout with no output. Track all allocated IDs, not merely successful ledger entries.
2. Propose 23 publication comparisons below. Define typed expected and actual values from independently trusted invocation/ledger and verified bytes, never compare a field with itself. A refusal must preserve destination and record CSV evidence (including unavailable values explicitly). Define schema, order, escaping and exact match semantics. The list is a V2 engineering proposal, not historical reconstruction.
3. HMAC-SHA256, 32 random bytes per runner instance within process; domain separation for invocation/result; canonical serialization of all record fields except seal, including optional-field omission, record version and identity. Explicit record digest excludes itself and seal; result seal covers digest. Constant-time tag comparison; ledger equality required. Define deterministic test vectors using test-only key, never persist live keys. No security sandbox claim.
4. Safe paths: approved absolute roots, relative manifest entries with portable slash-separated nonempty segments, reject dot/dotdot, absolute/drive/UNC paths, backslashes, alternate streams, reserved Windows names, trailing dot/space and case collisions. Reject symlinks, junctions/reparse points, hard-linked regular files, special files and linked ancestors within approved scope; directory link counts are not file hard-link checks. Fail closed on unsupported checks. Distinguish traversed directories from listed regular files. No resolution-before-link-check shortcut. Recheck before use; disclose concurrent hostile mutation/TOCTOU limits. Define destination root and prevent publication onto protected artifact/input/evidence paths. Existing ordinary person-named destination may be replaced.
5. Bind input bytes, timeout, command, exact paths and expected schemas to invocation or immutable ledger context. Rehash input before launch and before acceptance; check full expected provenance input list, not merely existence of one matching pair. Validate manifest duplicates/unknowns/types, exact canonical encoding and bounds; recompute call manifest digest instead of trusting supplied spelling. Define command allowlist and argv without shell, absolute executable path, environment policy, bounded stdout/stderr, timeout limits and cleanup. On Windows/Linux specify descendant policy: supported process-tree cleanup or explicit limitation and refusal of unsupported launch mode; never assume onedir eliminates children. No trust after timeout.
6. Actual pseudocode checks success schema before handling exit 1/2, so valid error documents with their own schema cannot be retained. Branch by exit class first, validate error schema independently, never accept a success document as error evidence. Exit 1 missing error is allowed, exit 2 missing/malformed error is a reporting failure. Specify whether canonical input is required (currently intentionally delegated to child). Handle read/write/rename/hash exceptions as controlled findings, not successful output. Reject final output created unexpectedly during run, and links in output path. Bind published bytes to validated snapshot, not a later unchecked reread.

## Proposed 23 comparisons
Ordered fields (expected source → actual):
1 run_id (expected invocation → result)
2 component (invocation → result)
3 interface_version (invocation → result)
4 artifact_version (invocation → result)
5 command (invocation → result)
6 call_manifest_sha256 (invocation → result)
7 manifest_sha256 (invocation → result)
8 input_sha256 (invocation → result)
9 schema (invocation → result)
10 schema_version (invocation → result)
11 invocation_seal (ledger → expected invocation)
12 result_seal (recomputed → result)
13 record_sha256 (recomputed → result)
14 status (ok → result)
15 exit_code (0 → result)
16 verification_completed (true → result)
17 recording_completed (true → result)
18 output_sha256 (ledger → SHA256 bytes to write)
19 output_schema (invocation → decoded output)
20 output_schema_version (invocation → decoded output)
21 output_producer (component/interface/artifact tuple from invocation → provenance)
22 output_inputs (exact expected name/digest tuple → provenance)
23 canonical_output (true → canonical byte equality)
Additionally compare complete result and invocation against ledger and verify safe destination. If Grok proposes better 23 fields, explain coverage and tradeoffs. Not an authorization to implement.
