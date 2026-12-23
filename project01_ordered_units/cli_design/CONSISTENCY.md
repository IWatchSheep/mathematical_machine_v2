# Assignment 21 independent consistency review
**Decision: design correction required, Assignment 21A proposed.** The architecture is sound and the four-pin/no-source restriction remains. No implementation acceptance; no CLI exists.

## Governing analysis
Original README SHA-256 7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78, 541060 bytes. E-B.1/2/3 and E-C require fresh process isolation, temporary output, validation and the 0/2/1 distinction. G.4.3 gives command contract, E-D exact wire admission and provenance, G.5.1 five commands. The Author-approved V2 EqualAbsence amendment remains authoritative; no claim of original-text precedence for the historical nondivisor conflict. The accepted wrapper remains the single mathematical adapter. The independent flowcharts show the intended corrected boundary, not a diagram representing every line of the current pseudocode as already approved.

## Consistent elements
- Exactly five tokens after executable; command set as G.5.1. No shell, no child final publication, no use of stdout as result.
- Fixed approved pins, exact exchange bootstrap without using request digests as authority. Independent recursive schema signatures agree for all five bundles across four pins, including all 21 object types, presence, scalar names, enum values, object refs and list descriptors. 23 exact canonical document/error+CSV comparisons across all four registries pass (includes nine reported witnesses and the upstream structural specimen). This is stronger than the submitted root-field/type-class comparison. The design can retain bootstrap pin selection without adding a general pin.
- Eight source-free witnesses and accepted wrapper unchanged; SourceRefs not authenticated. Output provenance hashes original raw request. Unsupported N remains exit 2, positive nondivisor exit 0. No core calls in the CLI.
- A malformed present row is not skipped for successful math; wrapper preflight remains authoritative. Spell out distinct N set, not number of rows; do not coercively parse inputs.
- Source process tests must precede packaging and actual executable acceptance, then separately authorized integration.

## D21-01 — bounded file admission and path API mapping (blocking)
REQUIREMENTS §4 and PSEUDOCODE §§2,4 promise at most 1,048,577 bytes. The accepted paths.read_ordinary(path, limit) loops while total <= limit and reads 1 MiB blocks; it does NOT guarantee that bound. Independent ordinary 2 MiB file with limit 1,048,576 returned 2,097,152 bytes. This is a mismatch in proposed reuse, not a request to modify the accepted runner. Slicing after the read does not meet a read bound. Specify CLI-local length-limited binary reading (read remaining up to BYTE_LIMIT+1, stop on EOF or cap, no other input reads), ordinary/no-follow check, checked opened file, close/error handling. Verify exact-limit, limit+1 and larger input with read-count evidence; original bytes for admitted requests, no truncated success. Preserve byte-limit input refusal for larger input.
The design says directory identity but does not map the exact accepted API; same_identity is lexical, not physical. file_identity returns tuple, None or UNKNOWN and expects a lexical_absolute string; Windows native cwd typically has backslashes. Specify obtaining a trusted OS cwd spelling for identity comparison (not rewriting rejected argv paths), exact accepted parent_path/file_identity checks, non-directory/reparse/unknown/absent refusal, same physical identity for both parents and cwd, preserve accepted path grammar. Derive problems.csv and final-name guard from verified parent using forward slashes, not unchecked native cwd concatenation. Check all generated paths. Explicitly treat any preexisting entry, including dangling links and hard links, as not absent; unknown stat outcomes fail closed. open_ordinary is only a pre-open check, and create_exclusive does not itself check ancestors; specify rechecks at actual read/write boundaries and the no-concurrent-untrusted-directory-mutation assumption of runner-controlled fresh directories; don't claim race-proof sandboxing. Tests for parent mismatch, native Windows cwd, case aliases, linked ancestors, stale dangling names, hard-linked input, identity unavailable, path length. No change to accepted runner paths.py.

## D21-02 — trusted pin selection failure path (blocking)
REQUIREMENTS §6 says failed CHECK of any pin is internal failure, but process pseudocode verifies only hashes for all four, CHECK for bootstrap, and then unconditionally invokes wrap after select pin returns "internal failure". Explicitly distinguish SelectedPin from internal failure, check returned types and stop before wrap on a trusted failure. Agree whether all four CHECKs are required (current requirements say yes); specify their exact result type and read_rules/generate/registry_for result shape. An actual RegistryFault is a caller-registry failure, not a malformed request: do not repeat admission after a RegistryFault and claim it necessarily yields the same outcome; report internal exit 1 with optional error evidence, no wrap. An authentic Rejection can still deliberately select bootstrap for one wrapper refusal. Check exact Document and expected Tagged before inspecting fields, and make failure of trusted schema/API admission internal. This is a design branch issue, not a defect reproduced in accepted codec/sorter. Tests: failed bootstrap and non-bootstrap CHECK, unknown or missing registry, RegistryFault, unexpected Document/payload; count wrap calls (zero on trusted faults, one on authentic input refusal/success). One observed result alone does not prove one wrap call. Keep no mathematical fallback; explicitly cover multirow same N, both describe alternative fields, empty list, oversized composition sum, mixed N, and unknown metadata fields. Unknown fields may be rejected by decode, not merely ignored; digest cannot select a pin.

## D21-03 — outcome writer and runner publication responsibilities (blocking design consistency)
API_MAPPING says Runner.publish later publishes output.json. The accepted Runner.execute calls _judge_success, verifies sealed input/current partial, canonical schema and provenance, promotes output.json.partial to work/output.json via os.replace and records OK. Runner.publish(result, offered, destination, expected_invocation) is later sealed snapshot publication to a separate permitted destination, and explicitly forbids work directory destinations. Fix mapping and all statements accordingly. Child success only writes partial; child exit 0 != runner OK. Neither runner method is called by the child.
Use the actual accepted create_exclusive return convention (None success, finding string otherwise) and report full write and close failure. On an error path do not overwrite a partial already created by a failed write or remove stale files. Unknown-command branch currently bypasses common outcome writer; the accepted wrap refuses unknown command before pin/context validation (confirmed), but use one guarded writer and verify exact status and byte fields before writing. Unexpected status or wrong/missing mandatory bytes are internal exit 1; internal-failure may have no error_bytes (e.g. RegistryFault). For pre-wrap internal failures define one concrete factory: rejection_package([fault("type-constraint","/cli",message=<stable safe text>)]) with exact Rejection handling; never call it with invented fault kind "registry"; fixed failure codes/text, no raw exception strings/unsafe paths required. No claim exit 2 unless both error and CSV writes succeeded. If CSV fails after error, preserve evidence and exit 1. A failed success write may leave incomplete bytes, never trusted by runner; no overwrite. Tests on malformed outcomes, error factory failure, write/close failure and stale entries, unknown command prior to read, both writes and preexisting evidence. These are design completeness checks, not execution failures of a non-existent CLI.

## D21-04 — local normalization marker distinction (clarification, retain fail-closed policy)
Runner.prepare chooses 16 random bytes without excluding ff...ff; all-ff is a valid RUN spelling under G.1.2 and may be produced by the accepted runner. The proposed child rejection is a new deliberate restriction (ED-21-2), not proof this value cannot be a runner identity. Retain early exit 1 with no writes for this reserved value as specified, document extremely rare valid runner allocation refused by this pilot and future compatibility decision. Test with controlled marker directory; no requirement to change the frozen runner. Distinguish a syntactically correct cwd name from a sealed invocation: child cannot authenticate runner ownership merely from basename. Actual runner ownership is external to child (later integration).

## Decision boundary
Correct only design artifacts and verification evidence. Accepted 20A wrapper/core, published 327 paths, integration-design and pin/witness data remain frozen. See REVIEW_AND_ASSIGNMENT_21A.md. User must authorize 21A; no CLI Python or executable yet.


## Assignment 21A notes

The comparison above is ChatGPT's Assignment 21 independent consistency review. It was adopted and not rewritten. The adopted bytes are 9,124 bytes, SHA-256 `044ccebc9816296e17cb4557c7316b647d0efd30755dfddc6cbc051f0debd546`.

On 2026-12-23 the Author authorized Assignment 21A. The design documents were revised for D21-01 through D21-04. No new mathematics and no new pins were added. Accepted wrapper, core, integration-design, pin, witness, and infrastructure bytes were not edited. The independent CLI design probe is reproduced unchanged. Its `read_ordinary` observation remains evidence of the CLI-local bound difference, not a runner defect.

These notes are not design approval. ChatGPT's independent review of the corrections is still required.

## Independent Assignment 21A review
D21-01 through D21-04 design corrections are sufficient subject to explicit ED-21A-5 amendment and implementation-reading clarifications in REVIEW_AND_ASSIGNMENT_22.md. Technical design acceptance recommended with that amendment; Author approval required. Accepted wrapper status for one composition sum exceeding 100 digits is internal-failure, not input-refusal; expected CLI exit 1, one wrap, no core, not exit 2. The additional probe verifies this distinction without CLI implementation. Add both-alternatives rejection vector. No accepted code changes. The flowchart's internal-failure branch applies unchanged. Proposed Assignment 22 is source CLI adapter only after Author approval. Packaging, executable, real coordinator integration, publication and PROJECT-02 are deferred.


## Assignment 22 notes

The comparison above is ChatGPT's Assignment 21 independent consistency review, the Assignment 21A notes, and ChatGPT's independent Assignment 21A review. Those received bytes were adopted and not rewritten. The adopted Assignment 21A review bytes are 10,727 bytes, SHA-256 `90f7908e1ccf24ff143149750eb4e5ae2970ecbf86ac78a2f1ee2b9f96e590d7`. The previous working consistency bytes were 9,905 bytes, SHA-256 `6cf610ae6a84328b0d38663ba228119fc655265293ba609809b9aa5c32007efb`, and are preserved in [`previous/assignment-21a/CONSISTENCY.md`](previous/assignment-21a/CONSISTENCY.md).

On 2026-12-23 the Author accepted the amended design, including ED-21A-5, and authorized Assignment 22. The expected overflow row is corrected to exit 1. Traceability is updated for the source adapter. Independent originals are unchanged. These notes are not implementation acceptance.

## Independent Assignment 22 review
# Assignment 22 independent implementation consistency appendix

Append after the previous consistency history; do not replace any approved design.

| Flowchart boundary | Assignment 22 review |
|---|---|
| argv and working directory, physical parent identity | P22-01: POSIX native literal backslash incorrectly converted to separator; refusal required |
| Trusted pin CHECK and bootstrap decode | P22-02: exact incomplete trusted records escape controlled exit 1; zero wrap remains necessary |
| Common outcome writer | P22-03: malformed exact outcome status not properly guarded; exit 1 required, no trusted success bytes |
| Eight source-free successful witnesses | Independently byte-identical through actual subprocesses |
| Original raw input provenance | Independent noncanonical spelling hash preserved |
| Cumulative regression | 382 passed, 3 platform skips, no failures in registered tests; independent probes expose missing coverage |

No new flowchart branch or mathematical change is required. These are implementation corrections to existing fail-closed branches. Acceptance withheld.

## Assignment 22A notes

The comparison above remains ChatGPT's Assignment 21 independent consistency review, the Assignment 21A notes, ChatGPT's independent Assignment 21A review, the Assignment 22 notes, and ChatGPT's Assignment 22 consistency appendix. Those earlier bytes were not rewritten. The Assignment 22 working consistency bytes were 11,620 bytes, SHA-256 8c00375eef6d6dc7aa16ad1947a44a5a7bec0b74b33485c7a5115d0f1b50784e, and are preserved in [previous/assignment-22/CONSISTENCY.md](previous/assignment-22/CONSISTENCY.md). ChatGPT's received appendix is 1,101 bytes, SHA-256 2f27eca470277beb12aa899cbda74fbbd15084f5f136368f8238e23fa0f6d773.

On 2026-12-23 the Author authorized Assignment 22A. P22-01 through P22-03 are implementation corrections to existing fail-closed branches. No new flowchart branch, pin, or mathematical result is added. Independent originals and the frozen design documents are unchanged. These notes are not implementation acceptance.

## Independent Assignment 22A review
# Assignment 22A independent consistency appendix

Append after prior notes. No frozen design edit or new flowchart branch required.

| Existing boundary | Result |
|---|---|
| Physical cwd/path identity | P22-01 closed; independent live POSIX test pass |
| Trusted CHECK/decode | P22-02 original probes closed; P22A-02 invalid declared-N metadata remains |
| Guarded outcome writer | P22-03 original probes closed; P22A-03 internal outcome incompatible fields remain |
| Error factory fail-closed | P22A-01 exact incomplete Rejection escapes guard |
| Byte-exact successful output and provenance | Eight independent subprocess witnesses and raw input digest pass |

The remaining faults are controlled injection cases, not live malformed-input failures. Technical acceptance withheld.

## Assignment 22B notes

The comparison above remains ChatGPT's Assignment 21 independent consistency review, the Assignment 21A notes, ChatGPT's independent Assignment 21A review, the Assignment 22 notes, ChatGPT's Assignment 22 consistency appendix, and the Assignment 22A notes. Those earlier bytes were not rewritten. The Assignment 22A working consistency bytes were 13,730 bytes, SHA-256 `0f59a6ea8630a2f9420e0f108b1c6496257839651b68663e93089eac51411b9a`, and are preserved in [previous/assignment-22a/CONSISTENCY.md](previous/assignment-22a/CONSISTENCY.md). ChatGPT's received Assignment 22A appendix is 786 bytes, SHA-256 `43654389b5c4a8d9d110b709314f1241a42c5b18ac43c5de598770c651afb2c5`.

On 2026-12-23 the Author authorized Assignment 22B. P22A-01 through P22A-03 are implementation corrections to existing fail-closed branches. No new flowchart branch, pin, or mathematical result is added. Independent originals and the frozen design documents are unchanged. These notes are not implementation acceptance.
