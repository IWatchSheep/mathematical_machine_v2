# Independent PROJECT-10 first real binding flowchart — Assignment 37 review

Status: proposed corrected design, not approved or implemented. Governing G.5.10, G.5.1 count, G.1.4 source references, G.6 I-20, F.2.6 E-B/E-E, F.6/F.8; accepted P10 ED-6/15/18/23/27 and P01 COORDINATOR_EXTENSION. No mathematical operations in coordinator.

```mermaid
flowchart TD
 A[Open trusted mode and coordinator pins] --> B{Configuration valid?}
 B -- No --> CR[ConfigurationRefusal]
 B -- Yes --> C{Mode}
 C -- fixture --> F[Frozen fixture path unchanged]
 C -- real --> D{P01.count explicitly bound?}
 D -- no --> U[Unbound T01 path]
 D -- yes --> P[Validate exact trusted artifact, p01.n6, count witness, call and generated registries]
 P --> Q{Pins, paths, mode and configuration valid?}
 Q -- no --> CR
 Q -- yes --> M[Admit MachineRequest and approved plan; no real fixture rows]
 U --> M
 M --> N{Request and plan valid?}
 N -- no --> IR[InputRejection]
 N -- yes --> H[Admit exclusive root and anchor before ledger reads; verify held snapshot]
 H --> T{Trust intact?}
 T -- no --> TR[TrustRefusal; preserve evidence; no completed report]
 T -- yes --> S[Schedule planned positions in accepted order]
 S --> V{Stage available?}
 V -- no --> NR[not-run; no run ID]
 V -- yes --> W[Select P01.count real path; no incoming DATA edge]
 W --> I[Use pinned source-free CountRequest; TAG and SORT with p01.n6 input writer]
 I --> J{Input accepted?}
 J -- no --> RE[routing-error; no run ID]
 J -- yes --> L[Trust transaction: STORE input, verify append, LOAD, persist anchor]
 L --> K{Verified accepted STORE?}
 K -- trust uncertain --> TR
 K -- intact ordinary refusal --> RE
 K -- yes --> PP[Runner.prepare canonical read-back bytes and pinned call digest]
 PP --> Z{Sealed invocation?}
 Z -- no --> PR[not-run prepare-refused; allocation ID diagnostic only]
 Z -- yes --> E[Runner.execute actual sealed ID]
 E --> O{Execution ok and canonical output and provenance match?}
 O -- no --> FL[failed; actual run ID; publication refused]
 O -- yes --> OS[Trust transaction: STORE output calls Runner.publish using actual result and expected invocation]
 OS --> OT{Exact read-back, append and anchor verified?}
 OT -- trust uncertain --> TR
 OT -- intact ordinary refusal --> FL
 OT -- yes --> CO[completed; actual run ID; record output evidence]
 NR --> NX{More planned positions?}
 RE --> NX
 PR --> NX
 FL --> NX
 CO --> NX
 NX -- yes --> S
 NX -- no --> G[Reverify root, anchor and installed artifact identity before report]
 G --> GT{Intact?}
 GT -- no --> TR
 GT -- yes --> R[Encode and TAG/SORT MachineReport using coordinator container; not component STORE]
 R --> RT{Report admitted?}
 RT -- no --> CR
 RT -- yes --> MR[MachineRun plus ED-6 evidence and declared plan scope]
```

Branch notes:
- Fixture mode unchanged; independent trusted real roots/anchors and admission. Unbound T01 ten not-run, no component STORE, incomplete.
- ED-37-4/5 together require Author approval: pinned locally supplied CountRequest is not a coordinator fixture or edge. INFRA-03 literal fixture writer is only storage authorization. ED-6 captures mode, request hash, input section and real scope. No fake SourceRef or contribution.
- On genesis success exactly two component section commits: CountRequest and CountResult. Advance one independently held sequence per accepted STORE. Input commit may remain after refused prepare/execute/publication; never rollback or claim no writes. Uncertain trust returns TrustRefusal. Capture actual executed ID on failed stage, no ID on unavailable/not-run/routing-error.
- Full 417-byte provenance-bearing native result is not the SORT document; STORE checks normalized payload and publishes original full bytes. Output ledger instance identity = sealed run_id; stage field absent. Report separately encoded with approved coordinator container, not third ledger commit.
- Full ten-position report incomplete, 1 completed / 9 not-run on success. Declared subset complete only for one position; scope in supplementary evidence. Report SORT sentinel is not runner allocation.
- Restart independently held head + p01.n6 container for real records. No mixing fixture chain or reconstruction of lost anchor. New execution allocates new IDs.
- Final integrity admission gates return of MachineRun. Apply bound artifact post-check on refusal paths as well. No overwrite or repair.
- Component math, native invocation, connection checks when both endpoints exist, cumulative regression. I-20 pending; F.6 checkpoint A and F.8 later. No PROJECT-02 through PROJECT-09.

## Assignment 37A revision notes

The mermaid diagram and every earlier independent byte above are unchanged. SHA-256 of the adopted Assignment 37 flowchart bytes is `2e9bf8a1d35d694a0805efa1fbf093e428ca52c3cf7c8f515a4e488c79bdf6ad`. These notes do not redraw the chart. The Assignment 37 originals are preserved in `previous/assignment-37/`.

On 2026-12-24 the Author authorized Assignment 37A, PROJECT-10 Real-Mode P01.count Integration Design Corrections ONLY. ChatGPT withheld Assignment 37 design approval pending D37-01 through D37-05. This revision records the proposed closures. It does not approve the design and does not authorize Python.

D37-01: bound admission uses exact Document, exact dict, exact CheckReport, and the accepted `generated_registry` pattern. `registry_for` KeyError is a configuration refusal. The coordinator owns the real Runner with the generated CountResult registry. Bound requests are the exact R02 and R03 identities of ED-37-8. Foreign `fixture_id`, duplicate logical `P01.count`, fixture rows, and foreign integrated commands are refused. N and SourceRefs belong to the pinned CountRequest.

D37-02: the work root is ignored `dist/`. The exclusive real section root and the real anchor are distinct from fixture roots. Artifact and manifest lie strictly inside an approved root. Version-root membership includes all four directories. Mode purpose is identified before ledger reads. A changed installed identity after admission is TrustRefusal.

D37-03: STORE inspection uses the `p01.n6` container view. Input expected identity includes the 143-byte request, fixture writer, stage `P01.count`, and a STORE-allocated `in-` instance id. Output expected identity uses the sealed run id for both `instance_id` and `run_id`, with ledger stage absent. Ordinary STORE refusal is distinct from TrustRefusal.

D37-04: the published result is the 417-byte native witness. SORT bytes are not published. A second `verify_artifact` after input STORE stops on findings. Prepare refusal leaves no `Stage.run_id`. A failed executed stage keeps the actual `run_id`. Input already committed is retained.

D37-05: the report is encoded with the coordinator container and is not a third ledger entry. Real recovery uses the `p01.n6` container. ED-6 records plan scope so R03 `complete` is not full-machine `complete`.

These notes do not authorize implementation, a rebuild, an executable launch, I-20, PROJECT-02, a commit, or a push.

## Assignment 37B revision notes

Every earlier byte of this file is unchanged. The Assignment 37A file is 7,030 bytes, SHA-256 `7e3a213e350f91c9484f980fa0b9beb618217d4a796b44e6488f0208be16d1fb`, and is preserved in `previous/assignment-37a/`.

ChatGPT's Assignment 37A review supplied the flowchart clarification below. It is reproduced here byte for byte. Its SHA-256 is `f564b469ac36469e7f686b2abde03e64f74119caba354be3108f51ca177b2ef8`.

<!-- BEGIN FLOWCHART_37A_REVIEW.md -->
# Independent review flowchart clarification
Supplement, not replacement for Assignment 37's independent FLOWCHART.md. Proposed corrections only, not design approval.

```mermaid
flowchart TD
  A[Open trusted configuration] --> B{Mode}
  B -- fixture --> F[Frozen fixture path]
  B -- real --> C[Validate all real availability and independent pins before selection]
  C --> D{Conflict or foreign integrated key?}
  D -- yes --> CR[ConfigurationRefusal]
  D -- no --> E{P01.count integrated explicitly?}
  E -- no --> U[Unbound T01 path]
  E -- yes --> V[Create owned Runner and validated byte-bearing p01.n6 view]
  V --> R[Admit exact R02 or R03 and mode-specific roots and anchor]
  R --> S[Verify prior trust and STORE using correct writer]
  S --> T{STORE accepted?}
  T -- no --> N[Check prior ledger and anchor unchanged]
  T -- yes --> K[Validate candidate entry and absence fields before anchor advancement]
  K --> L{Metadata and candidate trust valid?}
  L -- no --> X[TrustRefusal preserve evidence; no advance]
  L -- yes --> M[Inspect with byte-bearing view; LOAD and verify, persist anchor]
  M --> H[After input: verify artifact, prepare, validate sealed identity, attempt execution]
  H --> O{Exact native result and evidence valid?}
  O -- yes --> P[Output STORE then same pre-anchor trust transaction]
  O -- no --> G[Record precise refusal/failure and actual attempted identity]
  N --> G
  P --> G
  G --> J{Final installed identity, ledger, and anchor intact?}
  J -- no --> X
  J -- yes --> Q[Encode canonical report and ED-6 scope; no report STORE]
```

The diagram abstracts the two STORE operations; it does not mean that output STORE is followed by another execution. All uncertain trust branches return TrustRefusal and retain evidence. Distinct input rejection and initial configuration refusal remain as in the frozen design. Preserve the original chart bytes and append reviewed clarification.
<!-- END FLOWCHART_37A_REVIEW.md -->

How the revised pseudocode follows that chart:

| Chart node | Pseudocode |
|---|---|
| B, C, D, E | `run_real_machine`, `normalize_real_availability`. Availability is decided before any pin is opened. Pins are validated inside the bound branch, because an unbound T01 configuration has no `p01.n6` pins to validate |
| V | `open_real_configuration`, `p01_n6_container_view` |
| R | `admit_real_request`, `bind_real_stage_plan`, `admit_real_ledger` |
| S, T, N, K, L, M | `store_transaction`, `held_state`, `entry_problem` |
| H, O | `invoke_real_count` |
| P | `store_real_count_output`, through the same `store_transaction` |
| G, J, Q, X | `finish_bound_run` |

One difference in placement needs review. Node C reads "validate all real availability and independent pins before selection". This design validates all availability before selection and all pins immediately after a `bound` decision, still before any write or launch.

These notes do not approve the design and do not authorize implementation, a rebuild, an executable launch, I-20, PROJECT-02, a commit, or a push.

## Assignment 37C revision notes

Every earlier byte of this file is unchanged. The Assignment 37B file is 10,555 bytes, SHA-256 `6d219961ae6dc57d9bc6fe459b4942791eb00ff6d0e9a96ae58be93e4abf2ae9`, and is preserved in `previous/assignment-37b/`.

This supplement was drawn by Claude Code from the revised pseudocode. It is not ChatGPT's independent chart and does not replace one. It covers only the paths corrected for D37B-01 through D37B-03.

```mermaid
flowchart TD
  A[admit_request returns] --> B{Exact type?}
  B -- InputRejection or ConfigurationRefusal --> R1[Return it unchanged; no plan binding]
  B -- pair --> C[Unpack; bound identity checks; bind stage plan]
  C --> D{Refusal?}
  D -- yes --> R2[Return it unchanged]
  D -- no --> E[New attempt record from plan row: attempted false, launch no; pair NOT ESTABLISHED]
  E --> F[Admit anchor location, leftovers, canonical form]
  F --> G{Admitted?}
  G -- no --> X[First TrustRefusal]
  G -- yes --> H{read_anchor is None?}
  H -- yes --> X
  H -- no --> I[Candidate pair: held pair agrees, ledger verifies, anchor unchanged, every entry exact]
  I --> J{All pass?}
  J -- no --> X
  J -- yes --> K[Pair ESTABLISHED]
  K --> L[STORE called: capture status, claim, publication from original StoreOutcome]
  L --> M{Whole transaction verified?}
  M -- yes --> N[Verified identity recorded; pair advanced]
  M -- ordinary refusal, held state intact --> O[Stage result]
  M -- otherwise --> X2[TrustRefusal; claim kept, identity None]
  N --> P[Before execute: attempted true, launch not-proven]
  P --> Q{execute returns?}
  Q -- raises --> X2
  Q -- yes --> S[Launch from status; stage result or output STORE]
  X --> T[Final check: installed identity and anchor evidence only; held state not-established; no pair invented; no repair]
  T --> U[Same reason and evidence plus bound_run; no MachineReport]
  X2 --> V[Final check with established pair]
  O --> V
  S --> V
  V --> W{Already TrustRefusal?}
  W -- yes --> U
  W -- no --> Y{Intact?}
  Y -- no --> Z[TrustRefusal; no MachineReport]
  Y -- yes --> AA[Report and ED-6 evidence]
```

The chart shows L through N once. The same transaction is used for the input STORE and, after a verified execution result, for the output STORE. `execute` follows only the input STORE.

These notes do not approve the design and do not authorize implementation, a rebuild, an executable launch, I-20, PROJECT-02, a commit, or a push.
