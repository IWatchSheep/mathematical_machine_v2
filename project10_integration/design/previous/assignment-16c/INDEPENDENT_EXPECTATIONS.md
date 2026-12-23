# Independent design-level expectations (fixed before Python)

Source: G.5.10, G.6, G.1.4, F.2.6, F.8 and the V2 authorized order. These are not executed coordinator tests. Symbols A/B/C denote distinct planned commands in one fixture with approved carrying edges; not invented mathematical component output. IDs R_A etc stand for actual allocated and sealed run identities, not literal fabricated IDs. For each row assert the five schedule counts and no extra invocation. 'absent' means omitted, not null. Stage reason/blocked_by/notes follow the adopted typed schema. Exact diagnostics where the original text leaves engineering details must be fixed in 16A.

| Case | Setup | Expected |
|---|---|---|
| T01 | Nine known unavailable real planned positions, properly bound plan; no runtime containers | 0 completed,0 blocked,9 not-run,0 routing-error,0 failed; incomplete; no launches, output sections, EdgeCheck from/to IDs or math rows |
| T02 | Available fixture A, unavailable B; C depends on B | A completed; B,C not-run; incomplete; one actual invocation; A's output preserved; no fabricated B/C source |
| T03 | A→B required, A completed and routed, B completed | 2 completed; complete; actual A/B run IDs; edge from R_A, to R_B after prepare only; seven successful applicable checks |
| T04 | A completed, valid required edge blocked; B blocked; C also requires B | A completed, B,C blocked; complete-with-nonexistence; B/C no invocation; edge from R_A with no to_run |
| T05 | A completed with legitimate blocked optional edge to B, B otherwise valid | Both completed; complete-with-nonexistence; B field absent and note; blocked edge no to_run |
| T06 | A failed, B optionally depends on A | A failed, B not-run; incomplete; B no invocation, no attempt to route failed output |
| T07 | A blocked, C failed, B depends on both, optional or required C | B not-run, not blocked; incomplete; defect retained |
| T08 | Two completed producers, one required route blocked and other route has copied-value mismatch | consumer routing-error (defect wins); no invocation; preserve both actual outcomes; reverse order produces same classification |
| T09 | routed with nonempty problems or identity_only | routing-error; never accepted request/store/launch |
| T10 | blocked edge based on modified bytes or wrong producer | routing-error, not legitimate mathematical block |
| T11 | wrong fixture, exact known producer component but wrong command, missing producer, duplicate requirement, unknown or mismatched edge, downgraded required mode | admission or binding refusal as explicitly fixed in 16A; no affected invocation; no unresolved schedule/key lookup |
| T12 | Two contributions conflict on cell or PK | routing-error; no output or substitution |
| T13 | prepare allocated but unsealed | no execute, no to_run; under proposed D03 policy not-run with separate consumed ID/findings; no invented runner status |
| T14 | Sealed prepare then artifact tamper; execute artifact-refused | failed, actual run_id, execution artifact-refused; no publication trusted; dependants not-run |
| T15 | publication refused / normalization mismatch after sealed ok | failed with execution ok; refused publication, real run_id; no trusted downstream |
| T16 | stored input/original producer bytes substituted with destination request | refusal; no invocation; accepted sorter 14C contract |
| T17 | trusted head H0, input STORE H1, output STORE H2, next LOAD | correct verified head H2 advances only through accepted append; stale H0/H1 refused |
| T18 | restart with H2 but ledger truncated to H1; also coherent unanchored replacement | refuse consumption, no anchor adoption, no overwrite |
| T19 | crash after file before ledger, or after append before anchor preservation; stale lock | no automatic trust or repair, preserve evidence, stop on mismatch/lock |
| T20 | direct fixture input copied into producer; subsequently route producer output in fixture mode | direct reference origin fixture without source_run; actual routed output origin upstream with actual R_A, digest, exact typed key; fixture mode remains separate |
| T21 | try fixture output/context against real registry with otherwise valid digest and schema | refused, no real completion |
| T22 | two fixtures with same stage names and different inputs | independent PKs and lineage, no cross-fixture reads, deterministic order |
| T23 | repeat identical synthetic run | schedule and payload projections equal excluding fresh IDs/digests tied to identity; prior sections untouched, no byte-for-byte report equality claimed |
| T24 | N-4 shape: off-grid P04 output; P05 required I-05; P07 optional I-07 with valid I-06 | P04 completed; P05 blocked; P07 completed, episode terminal-not-valid only if stub fixed to that output; complete-with-nonexistence in this restricted plan |
| T25 | N-11 restricted P07/P08; P07 not-arrived, P08 incomplete; all required and optional inputs routed | both completed; scheduling status complete; no episode/outcome invented |
| T26 | N-11 variant with legitimate optional P05 absence | complete-with-nonexistence when no defect; payload incomplete remains a separate value |
| T27 | empty or invalid request / broken trusted pins | defined input rejection versus configuration refusal; zero launches |
| T28 | complete labeled synthetic multi-command/multi-producer graph | every applicable EdgeCheck passes and stages completed; complete fixture report only, cannot establish real F.8 |

All counts are derived from the table, not from future code. Test-only fixture documents/rules should be transcribed and fixed by Grok in 16A. Need actual accepted-source, repeat and recovery tests later. P10.D01–09 are review findings even if all current regressions pass. No final real mathematical result is established.
