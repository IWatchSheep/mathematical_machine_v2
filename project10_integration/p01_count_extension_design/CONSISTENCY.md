# CONSISTENCY.md — Independent comparison

**Author:** ChatGPT, Independent Reviewer

**Status:** Mathematical consistency confirmed. Engineering corrections required before recommending design approval.

| Requirement | Independent conclusion |
|---|---|
| E48.1 — Four supported cases | Consistent |
| E48.2 — Fixed fingerprints | Consistent, subject to D48-03 |
| E48.3 — Select one case | Consistent in principle |
| E48.4 — No case substitution | Corrections required |
| E48.5 — Installed identity checks | Consistent |
| E48.6 — Exact result verification | Consistent |
| E48.7 — Separate stores | Corrections required |
| E48.8 — No coordinator mathematics | Consistent |
| E48.9 — Preserve n = 6 behavior | Corrections required |
| E48.10 — Unchanged modes and interfaces | Consistent in principle |
| E48.11 — One launch per bound run | Consistent |
| E48.12 — Completion status | Consistent |
| E48.13 — Failure handling | Corrections required |
| E48.14 — Separate native verification | Consistent |

### D48-01 — Separate store ownership is not fully enforced

**Blocking**

I agree that each case should have its own section root and independently held anchor.

However, ED-48-12 relies on the operator supplying the other cases' protected paths in `reserved_roots`.

That protects the paths named by the operator, but it does not establish that the list is complete.

Moreover, an empty ledger has no case-specific entries. Ledger validation alone cannot determine which case owns an unused store.

The revised design must distinguish:

- Rejecting a populated ledger belonging to another case.
- Preventing access to another case's reserved but empty store.
- Preventing accidental reuse of another case's anchor.
- Independently establishing the approved root and anchor for each case.

Require an explicit, trusted operational ownership rule for those paths. Do not describe the existing optional protection mechanism as an unconditional guarantee of case separation.

Test omitted reserved roots, empty foreign stores, overlapping roots, and substituted anchors.

### D48-02 — Recovery does not always establish case identity

**Blocking**

The proposed design states that recovery with another case's container view always returns `TrustRefusal`.

I inspected the accepted `recover()` implementation. It verifies the ledger snapshot, then loads the requested sections by iterating over `needed`.

I reproduced the following counterexample using a temporary copy of the archived n = 6 native store and the approved n = 1 rules and architecture.

| Recovery request | Observed result |
|---|---|
| Wrong case with a section requested | `TrustRefusal('not-accepted')` |
| Wrong case with an empty `needed` list | Empty list returned successfully |

When `needed` is empty, the current function performs no case-specific section load.

Therefore, the proposed unconditional recovery guarantee is not established.

The revision must either:

- Introduce an explicitly approved case-aware recovery admission layer, or
- Define and enforce the precise preconditions for case-aware recovery.

The existing accepted recovery behavior must not be silently changed.

### D48-03 — Case propagation and trusted case construction

**Blocking**

The immutable case record is a sound approach.

However, ED-48-8 proposes optional internal case arguments defaulting to n = 6. Its justification says an omitted argument cannot accept another case.

That assertion is stronger than the design establishes. Some checks operate on shared identities or empty state and cannot detect a missing case argument.

Furthermore, the generalized `count_container_view(case, ...)` must not establish trusted fingerprints from an arbitrary constructed case record.

Require:

1. Validation that the selected case is one of the coordinator's independently approved immutable records.
2. Explicit case propagation through the generalized internal trust-sensitive helpers.
3. No fallback to n = 6 inside the generalized bound execution path.
4. Legacy n = 6 compatibility entry points where necessary.
5. Tests for omitted, substituted, fabricated and internally inconsistent case records.

Preserve compatibility without relying on accidental fingerprint mismatches to detect programming errors.

### D48-04 — Accepted refusal and evidence behavior needs explicit preservation

**Blocking**

The pseudocode is abbreviated in several places that matter to the accepted trust contract.

For example, the accepted `route_real_count()` returns:

- `TrustRefusal("count request pin mismatch", ...)` if the trusted request digest changes.
- An ordinary routing defect for certain other routing failures.

The proposed pseudocode groups request checks and routing failures together without explicitly preserving that distinction.

The revision must also retain the accepted:

- Nested `reserved_roots` type checks.
- Registry-generation refusal handling.
- Exact container and fingerprint checks.
- STORE claimed versus verified identities.
- `execute_attempted` and `launch_observed` evidence.
- `run_id` handling.
- First TrustRefusal reason and its original evidence.
- Special final integrity behavior when no trusted pair was established.
- Report-admission refusal and preservation of already committed sections.

Provide an exact list of case-dependent substitutions in every affected procedure, including:

- `route_real_count`
- `_expected`
- `sealed_problem`
- `_provenance_exact`
- `output_problem`
- Ledger admission and candidate validation
- Final evidence construction

These corrections concern the design's precision. They do not invalidate the already accepted n = 6 implementation.

### D48-05 — Path length derivation

**Non-blocking — confirmed**

I independently derived the temporary STORE file path lengths from the accepted sorter source.

| Case | Input temporary suffix | Output temporary suffix | Maximum section root |
|---|---:|---:|---:|
| n = 1 | 91 | 87 | 109 |
| n = 4 | 91 | 87 | 109 |
| n = 6 | 91 | 87 | 109 |
| n = 12 | 92 | 88 | 108 |

The path policy allows 200 characters.

The additional character in `p01.n12` justifies reducing its section root limit to 108 characters.

The proposed engineering decision is correct. Boundary tests for both STORE operations remain necessary.

### D48-06 — Corrected expected refusal results

**Non-blocking — confirmed**

Claude corrected two expected refusal outcomes after comparing the original draft with the accepted source.

I independently checked both:

1. The runner rejects a genuine result that names another case's request fingerprint before the coordinator's output validation.
2. A zero count fails the positive-integer schema constraint.

The accepted runner therefore reports `invalid-output` in both situations.

These are legitimate corrections to predicted engineering behavior. They do not change the mathematics or adjust a witness to accommodate an incorrect mathematical result.

I recommend retaining the corrected expected outcomes and the record of the original mistakes.
