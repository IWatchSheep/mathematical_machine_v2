# PROJECT-10 real-mode P01.count binding traceability

**Status: Assignment 37C design traceability.** Each requirement cites a governing or accepted passage. The earlier originals are preserved in [`previous/assignment-37/`](previous/assignment-37/), [`previous/assignment-37a/`](previous/assignment-37a/), and [`previous/assignment-37b/`](previous/assignment-37b/).

| ID | Requirement | Source |
|---|---|---|
| B37.1 | Coordinator schedules and invokes; it performs no mathematics | §G.5.10 G; PROJECT-10 REQUIREMENTS §2 |
| B37.2 | First real invocation is P01.count, n = 6, CountRequest / CountResult | §G.5.1; integration REQUIREMENTS §8 |
| B37.3 | Expected counts 32 and 4 | §G.5.1 B and P01.V8 |
| B37.4 | Separate process, fresh directory, validate before pass | §F.2.6 E-B |
| B37.5 | Call manifest pins path, versions, and manifest digest | §F.2.6 E-E |
| B37.6 | Final manifest digest, not the original candidate digest | Assignment 36 placement; packaging contract |
| B37.7 | T01 remains unbound baseline | ED-4; ED-23; COORDINATOR_EXTENSION item 1 |
| B37.8 | Real request is not a synthetic fixture | COORDINATOR_EXTENSION; §G.5.10 fixtures |
| B37.9 | No fake SourceRefs; SORT is not authentication | §G.1.4; integration REQUIREMENTS §5 |
| B37.10 | Contribution.source remains edge or fixture | Frozen coordinator rules; Assignment 37 forbids rules-language change |
| B37.11 | ED-37-4 empty contributions and pinned request | Engineering decision requiring Author approval |
| B37.12 | ED-37-5 approved p01.n6 fixture writer for CountRequest | p01.n6 architecture; STORE input kinds; Author approval required |
| B37.13 | generate then registry_for; exact Document; KeyError is not RegistryFault | ED-25; clarification 1; D37-01 |
| B37.14 | Wrong pin refuses before launch | §F.2.6 E-E.2; ED-37-7 |
| B37.15 | Path policy unchanged; explicit root layout | Accepted runner path policy; ED-37-6; D37-02 |
| B37.16 | STORE uses sealed run_id | COORDINATOR_EXTENSION; ED-19B-9 |
| B37.17 | Trust transaction before and after STORE | ED-18; clarification 2; D37-03 |
| B37.18 | Invocation failure, TrustRefusal, and stage failed stay distinct | ED-15; ED-18; §G.5.10 |
| B37.19 | Full ten-position report stays incomplete | §G.5.10 status; COORDINATOR_EXTENSION item 7 |
| B37.20 | Subset complete is not full-machine complete | PROJECT-10 REQUIREMENTS §12; D37-05 |
| B37.21 | P05 has two planned positions | Planned inventory; CONTAINER.md |
| B37.22 | I-20 pending until P09 | §G.6; integration REQUIREMENTS §9 |
| B37.23 | Progressive four test kinds preserved | ED-16; PROGRESSIVE_VERIFICATION.md |
| B37.24 | §F.6 A and §F.8 not accepted early | §F.6; §F.8 |
| B37.25 | No implementation in this assignment | Author authorization of Assignment 37C |
| B37.26 | Bound requests limited to exact R02 and R03 identities | ED-37-8; D37-01; Author approval required |
| B37.27 | Coordinator owns Runner with generated CountResult registry | D37-01; accepted Runner constructor |
| B37.28 | Mode-qualified availability key; conflicting fallback refused | D37-01; D37A-03; ED-37B-2, which replaces ED-37A-1 |
| B37.29 | Version-root membership includes all ancestor directories | D37-02; Assignment 36 first verifier error |
| B37.30 | Input and output STORE expected identities independently specified | D37-03; accepted inspect_store_outcome |
| B37.31 | Published result is the 417-byte native witness, not SORT bytes | D37-04; accepted store_output |
| B37.32 | Report is encoded, not a third ledger commit | D37-05; accepted encode_report |
| B37.33 | recover of real records uses the p01.n6 container | D37-05; accepted recover |
| B37.34 | Failed executed stage keeps the actual run_id | §G.5.10; D37-05 |
| B37.35 | ED-6 records plan scope so R03 complete is not full-machine complete | ED-6; D37-05 |
| B37.36 | Inspection and recovery receive a byte-bearing `p01.n6` view | D37A-01; ED-37B-1; accepted `verify_append_and_readback` and `recover` |
| B37.37 | Candidate metadata and absent fields are proved before the anchor moves | D37A-02; ED-37B-4; ED-18 |
| B37.38 | `contributors` key omitted; absence proved separately | D37A-02; accepted `verify_append_and_readback` |
| B37.39 | Every prior real entry verified in full at admission | D37A-02; ED-37B-4 |
| B37.40 | Held state rechecked before STORE, after refusal, and before return | D37A-02; ED-37B-4; ED-37B-7 |
| B37.41 | One availability decision before the bound or unbound choice | D37A-03; ED-37B-2 |
| B37.42 | Closed configuration; no caller runner, call, or digest | D37A-03; ED-37B-3; ED-5 |
| B37.43 | Section root and anchor parent exist beforehand | accepted `admit_section_paths`; ED-37-6 |
| B37.44 | Every negative row has fixed fields, reason, and counts | D37A-04; ED-37B-5; frozen `Stage` conditions |
| B37.45 | Attempt and observed launch recorded separately | D37A-04; ED-37B-6; accepted `Runner.execute` |
| B37.46 | Publication rows recorded only where exposed | D37A-04; ED-37B-6; accepted `StoreOutcome` |
| B37.47 | Broken trust at the final check replaces any report | D37A-04; ED-37B-7; ED-18 |
| B37.48 | Admission result type checked before unpacking; no plan binding with a refusal | D37B-01; ED-37C-1; accepted `admit_request` |
| B37.49 | Absent availability key is `unbound` and raises nothing | D37B-01; ED-37B-2 |
| B37.50 | `read_anchor` `None` is `malformed anchor` at every read | D37B-02; ED-37C-2; accepted `read_anchor` |
| B37.51 | Anchor evidence admitted before its contents are used | D37B-02; ED-37C-2; accepted `admit_anchor_evidence` |
| B37.52 | Final check without an established pair invents, repairs, and reports nothing | D37B-02; ED-37C-2; ED-37B-7 |
| B37.53 | First `TrustRefusal` reason and evidence kept | D37B-02; ED-37C-2 |
| B37.54 | Attempt record initialized from the admitted plan | D37B-03; ED-37C-3 |
| B37.55 | STORE status and publication captured from the original `StoreOutcome` | D37B-03; ED-37C-3; accepted `StoreOutcome` |
| B37.56 | `not-proven` when `execute` raises | D37B-03; ED-37C-3 |
| B37.57 | STORE claim separate from verified ledger identity | D37B-03; ED-37C-3 |
