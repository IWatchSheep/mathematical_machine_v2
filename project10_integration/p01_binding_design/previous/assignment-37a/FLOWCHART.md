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
