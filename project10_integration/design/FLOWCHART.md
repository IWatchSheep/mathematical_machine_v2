# PROJECT-10 — independent flowchart, Assignment 16

Derived from the original governing README (541060 bytes, SHA-256 7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78), §F.2.6, F.3–F.8, G.1.4–6, G.3, G.4.3–4, G.4.4.13–14, G.5.10, G.6–8. Prior acceptance is not V2 acceptance. These charts prescribe behavior, not a new mathematical algorithm. Engineering gates (E) are proposed for the Author's PROJECT-10-first order; no new wire enum is implied.

## C1 — Admit a machine run

```mermaid
flowchart TD
 A[Read trusted configuration and artifact pins] --> B{Trusted configuration valid?}
 B -->|No| C[Internal failure exit 1; no launch]
 B -->|Yes| D[Strict exchange admission of MachineRequest and fixture identities]
 D --> E{Valid request and bound plan?}
 E -->|No| F[Input rejection per common command contract; no launch]
 E -->|Yes| G[Bind each planned stage to approved command and every carrying edge]
 G --> H{Coverage, endpoints, fixture scope and DAG valid?}
 H -->|No| F
 H -->|Yes| I[Topological schedule; DATA only; deterministic tie order E]
 I --> J[Check next stage C2]
 J --> K{More stages?}
 K -->|Yes| J
 K -->|No| L[Aggregate report C5]
```

Trusted configuration includes rule and architecture pins, checked containers and call manifest. BUNDLED is version/deployment evidence, VERIFY is checkpoint testing, not a carrying dependency. Fixture and real contexts never substitute for each other (E). One stage means one planned command, not one project number: a project may have multiple commands. A full fixture M plan must cover the master examples, not merely nine labels.

## C2 — Decide whether to invoke (G.5.10 A/B)

```mermaid
flowchart TD
 A[Collect all requirements of next stage] --> B{Any actual dependency defect?}
 B -->|Yes| C[not-run; identify prerequisite and reason; no run ID]
 B -->|No| D[Resolve completed producers through C3; retain optional blocked absences]
 D --> E{Any required contribution routing defect?}
 E -->|Yes| F[routing-error; no invocation]
 E -->|No| G{Required mathematical absence?}
 G -->|Yes| H[blocked; identify producer; no run ID]
 G -->|No| I{Accepted artifact available in selected mode? E}
 I -->|No| J[not-run; unavailable; no run ID]
 I -->|Yes| K[Assemble and SORT complete request]
 K --> L{All required inputs accepted?}
 L -->|No| F
 L -->|Yes| M[Store input; verify immediately; C4]
```

Optional *blocked* omits the field and records the specified note. Optional failed, routing-error or not-run stops the consumer. Never omit an actual defect. A required edge may itself return blocked even though its producer completed (N-4). A mixed defect/absence cannot be treated as a complete mathematical run. Exact precedence and evidence for multiple causes must be specified. Availability is an engineering gate; when unavailable no fabricated upstream publication or EdgeCheck is permitted.

## C3 — Route each approved DATA contribution (AR-13, G.6, S.OP.ROUTE/ASSEMBLE)

```mermaid
flowchart TD
 A[Actual published producer output and trusted run identity] --> B[LOAD verified section and trusted ledger head]
 B --> C{Intact and authorized?}
 C -->|No| X[Routing defect; no invented producer]
 C -->|Yes| D[ROUTE approved edge over single producer]
 D --> E[Check X.V1 V2 V3 V4 plus version units assumptions]
 E --> F{All applicable checks pass?}
 F -->|No| G[Record routing-error and actual failed checks]
 F -->|Yes| H{Edge outcome}
 H -->|blocked| I[Record mathematical absence and reason]
 H -->|routed| J[Retain contribution and original source identities]
 H -->|routing-error| G
 J --> K[ASSEMBLE with each trusted WriterContext and fixture contribution]
 K --> L[Full SORT; verify actual sources and copied values]
```

EdgeCheck row only for an actual attempt with an actual published from_run; seven check items truthfully show what was checked. Never promote a SourceRef claim to verification. Check correct source phases, row identity, typed keys, exact copied values, compatible versions, units, assumptions. No calculation or missing-value synthesis. I-06 copies TerminalSpan and GroupSpan from P04 only; P07 computes Phase. I-16 aggregates runs; no mathematical edge mapping. Route outcomes and consumer schedule are distinct.

## C4 — Execute and publish (F.2.6, G.4.4.13, G.5.10)

```mermaid
flowchart TD
 A[Accepted stored canonical request] --> B[Runner prepare pinned artifact in fresh directory]
 B --> C{Invocation prepared?}
 C -->|No| D[Report refusal without inventing run ID; resolve mapping before implementation]
 C -->|Yes| E[Attach to_run to routed actual edges]
 E --> F[Runner execute verifies artifact and input; timeout and cleanup]
 F --> G{Execution ok and output exact?}
 G -->|No| H[failed with actual run ID and execution/publication evidence]
 G -->|Yes| I[Validate output structure and actual provenance]
 I --> J{Valid?}
 J -->|No| H
 J -->|Yes| K[Sorter STORE invokes accepted runner.publish; no overwrite]
 K --> L{Publication and committed ledger read-back accepted?}
 L -->|No| H
 L -->|Yes| M[Preserve trusted ledger head externally; verify LOAD]
 M --> N{Evidence intact?}
 N -->|No| O[Do not mark completed; report integrity/configuration failure]
 N -->|Yes| P[completed; actual ID/status/publication]
```

The runner owns manifests, isolation and exit evidence; sorter owns section publication and ledger. No second replacement policy or invented exit code. Prepare failure and post-prepare/pre-execution refusal are distinct cases: use actual accepted API and resolve mapping explicitly. A completed stage must have intact published bytes. Fixture invocation uses only explicitly authorized fixture artifacts (E), and cannot satisfy real integration.

## C5 — Report and recover

```mermaid
flowchart TD
 A[All planned stages resolved] --> B[Count five schedule values]
 B --> C{Any defect or unavailable stage?}
 C -->|Yes| D[incomplete]
 C -->|No| E{Any mathematical blocked or optional absence?}
 E -->|Yes| F[complete-with-nonexistence]
 E -->|No| G[complete]
 D --> H[Report stages contributions edges A1-A6 limitations and provenance]
 F --> H
 G --> H
 H --> I[Validate canonical MachineReport; exit 0 unless trusted configuration/internal failure]
 R[Restart] --> S[Read independently trusted head and verify chain and files via LOAD]
 S --> T{Matches anchor?}
 T -->|No| U[Refuse trusted reuse; no auto repair]
 T -->|Yes| V[Read verified prior evidence; new invocations get new IDs]
```

Unanchored LOAD must disclose tail-truncation limit; an interrupted store must not become accepted; never remove stale lock or orphan automatically. Preserve anchor separately (CR-17); no silent rollback or promotion of crash residue. Report source/fixture mode distinctly. Final acceptance requires actual accepted and backed-up exes, complete master and negative fixtures, checkpoints, repetition in fresh processes and stated platform limits (§F.8); a synthetic completion is not that acceptance.

## Assignment 16A revision notes

The original chart bytes above are unchanged. SHA-256 of those original bytes is `b6ca4c004c32208cb0a34135ad7f17dcc15e7644851cc6a5453338692ff52e40`. These notes do not redraw the charts.

C1 request versus configuration: a broken trusted configuration is a configuration refusal. A malformed MachineRequest or StagePlan is an input rejection. Both schedule no stage and launch nothing.

C1 coverage: binding is a command-level DAG. One stage is one planned command. The planned architecture inventory is distinct from runtime artifacts. A known unavailable command is not an unknown command.

C2 availability: all-unavailable stages report their own absence. A dependant of an eligible unavailable producer is not-run with blocked_by that producer. Defect wins over mathematical absence. Every present eligible route is evaluated before the consumer schedule is chosen.

C3: route is accepted only when RouteOutcome.complete is true and every applicable check passed. EdgeCheck is recorded after final classification. A blocked outcome requires verified producer identity and bytes.

C4 prepare mapping: CallerFault before allocation invents no run_id. Prepared with invocation None is not executed. The stage is not-run with reason prepare-refused. Stage.run_id is absent. The consumed allocation id and findings are kept in a separate attempt diagnostic. Sealed non-ok execution is failed with publication refused.

C4 STORE: input STORE rederives from original contributor bytes. Output STORE calls the accepted publish. The coordinator reads ordinary output bytes and compares them with the sealed digest before STORE.

C5: complete-with-nonexistence includes a completed stage that omitted an optional input because of mathematical non-existence. N-11 with every input routed is complete. Restart uses the independently held trusted head. An unanchored LOAD is not consumed.


## Assignment 16B revision notes

The original chart bytes and the Assignment 16A notes above are unchanged. SHA-256 of the original chart bytes is `b6ca4c004c32208cb0a34135ad7f17dcc15e7644851cc6a5453338692ff52e40`. These notes do not redraw the charts.

C2 ED-12 override: own unavailability is decided before prerequisite effects. An unavailable stage reports its own absence. It is not marked blocked, and it is not given blocked_by an earlier stage. Only an available consumer evaluates prerequisites. The original C2 chart remains the governing README reading; this note records the V2 availability gate.

C2 mixed causes: every eligible completed producer is routed before the consumer schedule is chosen. A producer schedule blocked together with another producer's route defect is a defect, not a mathematical block. After those routes are free of defect, a required producer whose schedule is blocked makes the available consumer blocked.

C3 direct fixtures: a direct fixture contribution is not an edge. It creates no EdgeCheck and no from_run. assemble uses fixture PresentSource records. route.complete is not a finished request.

C4 API: call_record raises CallerFault. assemble returns SortOutcome. store output uses keywords. Output bytes are read from work_directory/output.json. SourceRefs are verified before STORE.

C4/C5 trust: the current head is verified before STORE. The append and read-back are verified before the external anchor advances. A trust failure returns TrustRefusal and does not emit a completed MachineReport.


## Assignment 16C revision notes

The original chart bytes and the Assignment 16A and 16B notes above are unchanged. SHA-256 of the original chart bytes is `b6ca4c004c32208cb0a34135ad7f17dcc15e7644851cc6a5453338692ff52e40`. These notes do not redraw the charts.

C1 planned identities: command and bundle names follow §G.4.3 `<Command>Request` / `<Command>Result` and the §G.5.1–9 command tables. P02 is `fit-rows` / `FitRowsRequest` / `FitRowsResult`. P05 `trajectory` is `TrajectoryRequest` / `TrajectoryResult` and produces curves, knots, samples, and shapes, not CensusRow. P05 `census` is `CensusRequest` / `CensusResult`. P06 is `arithmetic` / `ArithmeticRequest` / `ArithmeticResult`. I-13 originates from P05 `census`. Project numbers are distinct from invocation-position stage identities. T01 plans ten invocation positions, including P05 trajectory and P05 census, all not-run, with I-13, I-14, and I-20 bound to P09 `correspond`. T01 is not a full master fixture. The planned-inventory bytes are verified against an independently held trusted digest before admission. A one-byte inventory change is refused even when `request.edges` is rewritten to match the changed bytes. No runtime containers are opened for unavailable components.

C2 registry handoff: admission uses the accepted decoded rule Document, `registries = generate(rule_document)`, and `registry_for(registries, "MachineRequest")`. The same handoff is used for MachineReport. `generate(...)[bundle]` is a schema record, not a registry. Exact Document is required before any field read. RegistryFault from trusted configuration is a configuration refusal.

C3 realizable fixtures: T28 names F1.ARequest, F1.DRequest, and F1.ORequest. ORequest seed is a fixture field. E-AO carries token only. A missing O fixture is rejected before launch. T05 and T26 use A→O. T07 and T07b are injected scheduler-state unit tests because A is a root. T12 is a direct ASSEMBLE or stub fault-injection case, distinct from the T11 binding refusal. T08 remains the actual completed-producer edge-precedence case.

C4 fail-closed trust: accepted ordinary-file, ancestor, no-link, no-hard-link, and path admission checks run before any ledger read. Trust uses the accepted ledger snapshot and load checks. Decode and load failures are TrustRefusal. A non-accepted STORE result, including not-accepted after a final-section hard link, re-verifies prior state. ledger-mismatch and ledger-busy are distinct. If intact prior state cannot be established, the result is TrustRefusal, with no completed report and no further invocation. Evidence is not deleted or repaired. The same check applies to input STORE, output STORE, and a last-stage STORE. The coordinator owns one exclusive section root and is the single writer. Pre-check and post-check do not claim protection against an uncontrolled concurrent writer.


## Assignment 17 implementation clarifications

The original chart bytes and the Assignment 16A, 16B, and 16C notes above are unchanged. SHA-256 of the original chart bytes is `b6ca4c004c32208cb0a34135ad7f17dcc15e7644851cc6a5453338692ff52e40`. These notes do not redraw the charts. The Author accepted the PROJECT-10 design, including ChatGPT's two binding implementation clarifications, on 2026-12-22 and authorized Assignment 17.

C2 registry API: `machine_sorter.generate` is an exported function with no `registry_for` attribute. The successful calls are `from machine_sorter.generate import registry_for`, `registries = machine_sorter.generate(rule_document)`, and `registry = registry_for(registries, bundle)`. `RegistryFault` is a returned record, not an Exception. Return types are handled before field reads. `ConfigurationRefusal` is propagated through `run_machine`. Fixture containers generate only their actual bundles, not MachineRequest or MachineReport.

C4 exclusive-root verification: before STORE and on refusal, ordinary directories versus ordinary files, safe ancestors, no links or hard links, and lock absence are validated. `verify_ledger_snapshot` returns a mapping, None on an invalid chain, or a path status string. None is mismatch. The lock is checked before the ledger read. Sequence and head are derived from the verified mapping. Committed-section files and contributor siblings are validated. Unexpected or orphan final sections, entries, or siblings, leftover temps, and stale locks are TrustRefusal. Evidence is not reused, deleted, or repaired. Accepted STORE verifies the candidate full snapshot and exactly one append, LOAD against the candidate head, then persists the anchor. An unanchored current head is not adopted. An unchanged ledger with an orphan final section is TrustRefusal.
