# PROJECT-10 real-mode P01.count binding traceability

**Status: Assignment 37 design traceability.** Each requirement cites a governing or accepted passage.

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
| B37.13 | generate then registry_for; exact Document | ED-25; clarification 1 |
| B37.14 | Wrong pin refuses before launch | §F.2.6 E-E.2; ED-37-7 |
| B37.15 | Path policy unchanged | Accepted runner path policy; ED-37-6 |
| B37.16 | STORE uses sealed run_id | COORDINATOR_EXTENSION; ED-19B-9 |
| B37.17 | Trust transaction before and after STORE | ED-18; clarification 2 |
| B37.18 | Invocation failure, TrustRefusal, and stage failed stay distinct | ED-15; ED-18; §G.5.10 |
| B37.19 | Full ten-position report stays incomplete | §G.5.10 status; COORDINATOR_EXTENSION item 7 |
| B37.20 | Subset complete is not full-machine complete | PROJECT-10 REQUIREMENTS §12 |
| B37.21 | P05 has two planned positions | Planned inventory; CONTAINER.md |
| B37.22 | I-20 pending until P09 | §G.6; integration REQUIREMENTS §9 |
| B37.23 | Progressive four test kinds preserved | ED-16; PROGRESSIVE_VERIFICATION.md |
| B37.24 | §F.6 A and §F.8 not accepted early | §F.6; §F.8 |
| B37.25 | No implementation in this assignment | Author authorization of Assignment 37 |
