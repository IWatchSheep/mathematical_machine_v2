# Roadmap

**Status in this repository: the Author and ChatGPT accepted the PROJECT-01 mathematical core on 2026-12-17.** It is published as commit `8929d52f3692a9f23b22ecc32fa18d39d8fdd529`, with the reproducibility correction `5840e1a9927460993178adb9d2cbfa02b7cfff4b`. On the same day ChatGPT and the Author accepted the INFRA-01 exact exchange, and the Author authorized its publication. That publication commit adds `machine_exchange/` and its parent is `5840e1a9927460993178adb9d2cbfa02b7cfff4b`. PROJECT-02 through PROJECT-09 are not started. The process runner is accepted and published. The publication commit adds `machine_runner/` and its parent is `c7d63887af2b6ad21c2684f767e96224d0cd72c5`. The Author approved the Assignment 14 amendment and authorized the INFRA-03 implementation on 2026-12-17. Assignment 14C corrects the direct-edge and contribution-kind boundaries from the Assignment 14B review. The Author approved the ED-25 amendment, including the four engineering clarifications, and authorized Assignment 14D on 2026-12-18. On 2026-12-18 ChatGPT recommended acceptance of the INFRA-03 implementation, archive 473 entries, 1,429,371 bytes, SHA-256 `5fb3758acdac33501a79392bc7d7f33c6bbf4bc7bd4dd8bc7fcdef69cc10db9f`, and the Author accepted it. INFRA-03 is published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50`, parent `59ab6b891e69b81302906a5c113db6144f41e15d`, tree `41670119748be61c330b94569e29c3f6242c0050`. ChatGPT independently confirmed that publication. The PROJECT-01 command-line program and the PROJECT-01 v1.0.0 executable were authorized and accepted later, each in its own stage. The executable is accepted for its approved pilot scope only and is not in Git. PROJECT-02 is not authorized. On 2026-12-22 the Author authorized Assignment 16, the PROJECT-10 design, Assignment 16A, the design revision, Assignment 16B, the contract closure, and Assignment 16C, the final design corrections. On the same day the Author accepted the PROJECT-10 design, including ChatGPT's two binding implementation clarifications, and authorized Assignment 17. On 2026-12-22 the Author authorized Assignment 17A, the PROJECT-10 implementation corrections. On 2026-12-22 the Author authorized Assignment 17B, the comprehensive trusted-anchor correction. On 2026-12-22 the Author authorized Assignment 17C, the final trusted-anchor boundary corrections. On 2026-12-22 ChatGPT recommended technical acceptance of the PROJECT-10 Integrated Coordinator implementation as the reviewed fixture-verified coordinator, archive 914 entries, 2,967,332 bytes, SHA-256 `b830cf5f356ee5175cbd5ea79df518cfba7b547bfc0caba920a44c92e9157bd2`. The Author accepted that implementation the same day and authorized Assignment 18, the acceptance and publication proposal. The coordinator is published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`. Fixture verification is not real integration.

On 2026-12-27 the Author accepted native real-mode `P01.count` for `n = 6` through the PROJECT-10 coordinator. It is published as commit `0b58b3299a796190ae7e795804c3b7eeecc9597d`, with the PROJECT-01 source checkpoint `57aff58a95b369b340f45418852e412027b819ae` as its parent. On 2026-12-28 the Author accepted it also for `n` = 1, 4, and 12. That extension was published on 2026-12-28 as commit `eb4ecde1e820e8c9dfe264dd77f6dcc47b089827`, followed by its documentation correction, commit `4b600412dd95fb78eb8b0a1e8445abcba63b5cc0`. On 2026-12-31 the Author accepted native results for ten named inputs of all five PROJECT-01 commands, one of them through the command `machine`: [`../docs/PROJECT_10_WITH_PROJECT_01.md`](../docs/PROJECT_10_WITH_PROJECT_01.md). No other native integration is accepted. PROJECT-10 is not complete. See [`../docs/PROJECT_10_P01_COUNT_INTEGRATION.md`](../docs/PROJECT_10_P01_COUNT_INTEGRATION.md) and [`../docs/PROJECT_10_P01_COUNT_EXTENSION.md`](../docs/PROJECT_10_P01_COUNT_EXTENSION.md).

## Shared infrastructure

Original README §F.0 places this engineering after the PROJECT-01 core and before PROJECT-02. It is not an eleventh mathematical project. Where §G differs from §F, §G governs. The build order is:

1. Exact exchange, `machine_exchange/`. Documents, exact numbers, canonical form, and fingerprints. ChatGPT and the Author accepted the implementation on 2026-12-17. The five approved design documents are unchanged. `core.py` follows them.
2. Safe process runner, `machine_runner/`. Manifest check and process isolation. The Author approved the path-policy amendment and authorized the implementation on 2026-12-17. ChatGPT and the Author accepted that implementation the same day. The frozen design is in [`../machine_runner/design/`](../machine_runner/design/). `FLOWCHART.md` begins with ChatGPT's independent diagrams. The five design documents are unchanged.
3. Universal sorter and section store, `machine_sorter/`. The Author approved the Assignment 14 amendment and authorized the implementation on 2026-12-17. The five design documents were frozen before that program. The Author accepted the implementation on 2026-12-18. It is published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50`.
4. A PROJECT-01 command-line program and executable, with the accepted core unchanged. The command-line source is accepted and published in commit `57aff58a95b369b340f45418852e412027b819ae`. The PROJECT-01 v1.0.0 executable is accepted for its approved pilot scope only. It is kept in ignored `dist/`, not in Git.
5. PROJECT-02, only after that pattern.

Historical "Done" records and commit identifiers in the original README belong to the original machine. They are not files in this repository.

On 2026-12-17 the Author adopted this V2 development order. It does not modify the original governing README or the approved mathematics. Complete, verify, accept, and publish INFRA-03. Then design, implement, verify, accept, and publish PROJECT-10 as a completed Integrated Coordinator. Then restructure PROJECT-01 to fit that architecture, preserving the accepted mathematical core. Then verify, integrate, package, and back up PROJECT-01. Then develop and integrate PROJECT-02 through PROJECT-09, one project at a time, preserving their governing dependency order. Then perform final integrated verification. An unavailable component stays not-run: no fabricated run id and no fabricated mathematical rows. Coordinator acceptance is not final acceptance of all nine mathematical components. Coordinator-first construction and fixture verification are not final real mathematical integration. On 2026-12-22 the Author authorized Assignment 16, the PROJECT-10 design, Assignment 16A, the design revision, Assignment 16B, the contract closure, and Assignment 16C, the final design corrections. On the same day the Author accepted the PROJECT-10 design, including ChatGPT's two binding implementation clarifications, and authorized Assignment 17. On 2026-12-22 the Author authorized Assignment 17A, the PROJECT-10 implementation corrections. On 2026-12-22 the Author authorized Assignment 17B, the comprehensive trusted-anchor correction. On 2026-12-22 the Author authorized Assignment 17C, the final trusted-anchor boundary corrections. On 2026-12-22 ChatGPT recommended technical acceptance of the PROJECT-10 Integrated Coordinator implementation as the reviewed fixture-verified coordinator, archive 914 entries, 2,967,332 bytes, SHA-256 `b830cf5f356ee5175cbd5ea79df518cfba7b547bfc0caba920a44c92e9157bd2`. The Author accepted that implementation the same day and authorized Assignment 18, the acceptance and publication proposal. The coordinator is published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`. Fixture verification is not real integration.

The ten projects below are the active plan's sequence. Each row's source, dependency, and gate are the plan's. Publication commits named in the old candidate belong to that candidate's history. They are not commits of this repository, and they do not accept code that has not been written here.

A project starts only after every project it depends on has been accepted here. The dependency names mean projects in this repository.

## PROJECT-01 — Ordered units and partitions

- **Here:** the approved design in [`../project01_ordered_units/design/`](../project01_ordered_units/design/) and the accepted implementation in [`../project01_ordered_units/`](../project01_ordered_units/). The reading guide is [`PROJECT_01_MATHEMATICS.md`](PROJECT_01_MATHEMATICS.md). ChatGPT's independent technical acceptance and the Author's acceptance are registered in the completion record.
- **Source named in section C:** 06 §§1, 8; 05 §§2–3.
- **Depends on:** none.
- **Inputs:** a positive integer `N` and an internal cut set, or a positive composition of `N`.
- **Outputs named in section C:** ordered consecutive block lengths, the inverse cut set, equal-partition classification, the refinement relation.
- **Invariants:** cuts in `1 .. N − 1`; positive lengths summing to `N`; inverse maps round-trip; `2^(N − 1)` partitions; `tau(N)` equal partitions.
- **Gate:** documented interface, standalone demonstration, the independent checks in [`../docs/VERIFICATION.md`](../docs/VERIFICATION.md), limitations recorded, source and evidence reviewed, Author accepts the component.

## PROJECT-02 — Independent uniform column fitting

**PROJECT-02 to PROJECT-10 here:** version 1.0.0, accepted on 2027-01-01: [`../docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). Checkpoints A to F passed on 2027-01-01, and the Author accepted the complete abstract machine on 2027-01-02: [`../docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). See also [`../docs/RELEASE_80.md`](../docs/RELEASE_80.md) and [`../docs/VERIFICATION_81.md`](../docs/VERIFICATION_81.md). The reviewed candidate 0.3.0 before it: [`../docs/CANDIDATE_79.md`](../docs/CANDIDATE_79.md).

- **Here:** not started.
- **Source:** 06 §3; 02 Props. 2–4; 02a.
- **Depends on:** 01, for the finite unit representation only.
- **Gate:** the same kind of gate as PROJECT-01, using its own independent divisor and scaling checks. Rational exact fitting only. No inference of rhythm.

## PROJECT-03 — Common subdivisions and cycles

- **Here:** not started.
- **Source:** 06 §§3, 8; 02 Props. 7–10; 05 Prop. 6.1.
- **Depends on:** 01, 02.
- This is the project that reads the two joins as the historical boundary union, M1, and M2. Those names are not given to PROJECT-01.

## PROJECT-04 — Row 1 and boundary preservation

- **Here:** not started.
- **Source:** 06 §3; 02 Def. 14, Prop. 11; 02a K4–K5.
- **Depends on:** 02, 03.
- Coverage stays distinct from occupancy. Source coordinates are not altered.

## PROJECT-05 — Polygon and staircase trajectories

- **Here:** not started.
- **Source:** 06 §4; 02 Props. 12–18; 02a; 03a L1.
- **Depends on:** 01, 04.
- Affine, convex, concave, and mixed are properties of the trajectory representations, not of PROJECT-01's equal-partition test.

## PROJECT-06 — Divisibility and counting identities

- **Here:** not started.
- **Source:** 06 §§5–6; 03, 03a; 04a M11.
- **Depends on:** 01, 05.
- Prime classification, factor pairs, coprime pairs, and the square-factor decomposition live here. Infinite zeta identities are reference, not a finite test and not a claim about the Riemann hypothesis.

## PROJECT-07 — Main and terminal journeys

- **Here:** not started.
- **Source:** 06 §7; 04, 04a.
- **Depends on:** 01, 04, 05.
- The component validates a supplied path. It does not generate stories.

## PROJECT-08 — Goals, outcomes and catalogue logic

- **Here:** not started.
- **Source:** 06 §7; 04a M4–M6; 05 §11, 05a P5.
- **Depends on:** 05, 07.
- Outcome and shape stay independent unless a later definition links them. A catalogue implication is not a universal truth.

## PROJECT-09 — Common mathematical representations

- **Here:** not started.
- **Source:** 06 §§8–9; 05, 05a.
- **Depends on:** 01–08.
- Skeleton bijections stay distinct from many-to-one projections of full objects.

## PROJECT-10 — Integration of verified components

- **Here:** The Author accepted the fixture-verified PROJECT-10 Integrated Coordinator on 2026-12-22 and authorized Assignment 18, the acceptance and publication proposal. The coordinator is published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`. On 2026-12-28, in real mode only `P01.count` was integrated, for `n = 6`, accepted on 2026-12-27 and published as commit `0b58b3299a796190ae7e795804c3b7eeecc9597d`, and for `n` = 1, 4, and 12, accepted on 2026-12-28 and published the same day as commit `eb4ecde1e820e8c9dfe264dd77f6dcc47b089827`. On 2026-12-31 the Author accepted native results for ten named inputs of all five PROJECT-01 commands, one of them through the command `machine`: [`../docs/PROJECT_10_WITH_PROJECT_01.md`](../docs/PROJECT_10_WITH_PROJECT_01.md). Every other real-mode input is unavailable, and PROJECT-10 is not complete. Fixture verification is not real integration. The frozen design is in [`../project10_integration/design/`](../project10_integration/design/).
- **Source:** 06 §§3–10 and 13–16; the corrected study documents.
- **Depends on:** 01–09 accepted in this repository.
- Integration consumes the documented interfaces. It does not rewrite an accepted component without a reviewed change. Its scope is the abstract model. Audio, narrative meaning, and further engineering need a separate approved scope.

## What this roadmap refuses

Rewriting PROJECT-01 through PROJECT-10 in one pass. Treating the old candidate's Stage 2 preparation as work to resume here. Copying the old source tree in as the starting code.
