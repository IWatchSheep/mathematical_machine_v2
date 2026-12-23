# PROJECT-10 progressive integration verification

**Status: approved progressive verification design. Assignment 17 implements the coordinator fixture suite only.** The Author proposed this system on 2026-12-22 as part of the PROJECT-10 design and approved the progressive integration verification design when authorizing Assignment 16B. Assignment 16C kept that procedure. On 2026-12-22 the Author accepted the PROJECT-10 design and authorized Assignment 17. Real PROJECT-01 through PROJECT-09 integration remains a later gate. The governing authority is the original README, particularly §F.5, §F.6, §F.7, §F.8, and §G.6. This file does not authorize a command-line program, an executable, a commit, or a push. Fixture complete is not real complete.

The Assignment 16A text is preserved in [`previous/assignment-16a/PROGRESSIVE_VERIFICATION.md`](previous/assignment-16a/PROGRESSIVE_VERIFICATION.md). The Assignment 16B text is preserved in [`previous/assignment-16b/PROGRESSIVE_VERIFICATION.md`](previous/assignment-16b/PROGRESSIVE_VERIFICATION.md).

**Engineering decision ED-16.** The V2 construction order places PROJECT-10 first, then PROJECT-01 integration, then PROJECT-02 through PROJECT-09 one at a time. Each newly integrated mathematical project is verified through PROJECT-10 before the next project begins. That ladder does not replace §F.8.

## 1. Why this belongs in the coordinator design

PROJECT-10 holds the mathematical components. After the coordinator exists, each later project is added to that coordinator. A component that passes its own tests can still fail when PROJECT-10 invokes it, and a successful invocation can still fail when a DATA edge copies the wrong row. The verification system therefore has four kinds of test for each mathematical project, and a permanent suite that grows only by accepted tests.

Synthetic fixture verification of the coordinator is a separate class. It does not satisfy real mathematical integration and it does not satisfy §F.8.

## 2. Four test kinds for each mathematical project

| Kind | What it checks | Authority |
|---|---|---|
| Independent mathematical tests | The component's own contract, independently fixed expected results, counterexamples, and small exhaustive cases | §B; §C; the component's design package |
| Connection tests | Each approved DATA edge of that component: X.V1–X.V4, versions, units, assumptions, and the §G.6 precondition | §G.6; §G.1.4 |
| Coordinator invocation tests | PROJECT-10 schedules the component, invokes it through INFRA-02, stores the result through INFRA-03, and reports the published rows | §F.2.6; §G.5.10 |
| Cumulative integration regression | Every previously accepted component suite, connection suite, and coordinator invocation suite, plus the new project's tests | §F.6 rule 2 |

PROJECT-01 has no incoming DATA edge from another mathematical project. Its connection tests begin when a later project consumes I-20, and its coordinator invocation tests begin when PROJECT-01 is integrated. I-20 is added when PROJECT-09 is integrated.

## 3. The progressive order

1. PROJECT-10 coordinator implementation, when authorized, is verified with labeled fixture processes. That verification is not real integration.
2. When PROJECT-01 is integrated, run PROJECT-01's mathematical tests, PROJECT-01 coordinator invocation tests, and the cumulative suite. PROJECT-01's accepted core stays unchanged.
3. When PROJECT-02 is added, run PROJECT-02's mathematical tests, PROJECT-02 connection tests, PROJECT-02 coordinator invocation tests, then repeat PROJECT-01's verification.
4. Continue the same pattern through PROJECT-09. A later project starts only after every project it depends on has been accepted and the cumulative suite has passed.
5. After PROJECT-09, the complete suite includes every accepted test. §F.6 checkpoints A–F and §F.8 remain the final integrated gates. Checkpoint A still waits until PROJECT-01 and PROJECT-02 are individually accepted and published.

The mathematical dependency order is preserved for real execution. An unavailable component is `not-run`. The coordinator does not fabricate a missing project's rows so that a later test can pass.

## 4. Permanent regression

Every accepted test becomes part of the permanent regression suite. A later change reruns that suite. A passing test is not a proof.

A failure keeps the failed evidence, identifies whether the component, the connection, the coordinator, or the test is wrong, and stops progression until the failure is independently reviewed and resolved (§F.6 rule 3; §F.7). A checkpoint failure while the component suites pass is treated as a contract mismatch. The component is not patched to satisfy the test.

## 5. Permanent test entry points

These are library entry points of the later verification design. They are not a command-line program. No CLI is authorized.

| Entry point | Scope |
|---|---|
| `verify_component(component_id)` | That component's independent mathematical tests |
| `verify_connection(edge_id)` | That approved DATA edge |
| `verify_integrated()` | Every currently integrated component, its connections, and its coordinator invocation tests |
| `verify_complete()` | The complete permanent suite, including PROJECT-10 coordinator tests and, when those gates are in force, the §F.6 and §F.8 checks that the current acceptance state allows |

`verify_complete()` does not claim §F.8 until every §F.8 item holds. Until then it reports which gates are not yet applicable.

## 6. Gate record

Each integration gate reports:

- the exact artifact identity and interface version;
- the accepted rule and architecture pins;
- proof of actual invocation, publication, and copied rows;
- that every required test ran;
- connections added only when both endpoints are available;
- future checks left explicitly pending.

A stage-subset `complete` is not full-machine `complete`. A test that passed is distinct from a test that was not applicable or skipped. An empty or silent unsupported result is not a pass. PROJECT-10 readiness is not §F.8.

Earlier accepted integrations, including accepted infrastructure tests and fixture coordinator tests, are rerun. An unexplained failure stops progression.

## 7. Fixture verification and real integration

| Class | May use | May not claim |
|---|---|---|
| Coordinator fixture verification | Labeled fixture processes and test-only containers | Real PROJECT-01 through PROJECT-09 results; §F.8 |
| Real progressive integration | Accepted mathematical artifacts invoked through PROJECT-10 | A later project's mathematics before that project is accepted |
| Final integrated machine | §F.5 master example, §F.5.3 negatives, checkpoints A–F, §F.8 | A fixture report with status `complete` |

T01–T28 remain coordinator design cases. T01 is a ten-position real-mode unavailability case. It is not a full master fixture. T07 and T07b are injected scheduler-state unit tests. T12 is a direct ASSEMBLE or stub fault-injection case. None of these cases is a substitute for §F.5.2 values. When real integration begins, the expected mathematical rows are the independently calculated §F.5 and §G.7 values, produced by the components. Fixture completion is not counted as a real mathematical integration.

## 8. What this proposal does not do

It does not start PROJECT-10 implementation. It does not restructure PROJECT-01. It does not start PROJECT-02 through PROJECT-09. It does not authorize `run_all_checks.py` or any other command-line program. The historical §F.8 name `run_all_checks.py` is the original machine's complete suite. V2 entry-point names are the four library operations above until the Author authorizes a command-line program.
