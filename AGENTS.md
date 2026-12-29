# Agent rules

**Status: permanent working rules for Mathematical Machine V2.** ChatGPT accepted the technical setup, including these rules and [`reference/SETUP_DECISIONS.md`](reference/SETUP_DECISIONS.md), on 2026-12-16. That acceptance is not the Author's approval of a design or of an implementation. On 2026-12-17 the Author approved the PROJECT-01 design and authorized its implementation. On the same day ChatGPT gave independent technical acceptance of the mathematical core, and the Author accepted that core. That core is published as commit `8929d52f3692a9f23b22ecc32fa18d39d8fdd529`. The reproducibility correction is commit `5840e1a9927460993178adb9d2cbfa02b7cfff4b`. On 2026-12-17 ChatGPT gave independent technical acceptance of the INFRA-01 exact exchange, and the Author accepted that implementation and authorized its publication. The publication commit adds `machine_exchange/` and its parent is `5840e1a9927460993178adb9d2cbfa02b7cfff4b`. On 2026-12-17 the Author approved the INFRA-02 path-policy amendment and authorized Assignment 11, the process-runner implementation. ChatGPT gave independent technical acceptance on 2026-12-17, and the Author accepted that implementation and authorized its publication. The publication commit adds `machine_runner/` and its parent is `c7d63887af2b6ad21c2684f767e96224d0cd72c5`. The file list is [`docs/INFRA_02_PUBLICATION.md`](docs/INFRA_02_PUBLICATION.md). On 2026-12-17 the Author approved the Assignment 14 sorter amendment, authorized the INFRA-03 implementation, and adopted the PROJECT-10-first development order. The Author accepted the implementation on 2026-12-18. INFRA-03 is published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50`, parent `59ab6b891e69b81302906a5c113db6144f41e15d`, tree `41670119748be61c330b94569e29c3f6242c0050`. ChatGPT independently confirmed that publication. On 2026-12-22 the Author authorized Assignment 16, the PROJECT-10 Integrated Coordinator design. On the same day the Author authorized Assignment 16A, the PROJECT-10 design revision, Assignment 16B, the contract closure and design-data revision, and Assignment 16C, the final PROJECT-10 design corrections. The Author approved the progressive integration verification design. On 2026-12-22 the Author accepted the PROJECT-10 design, including ChatGPT's two binding implementation clarifications, and authorized Assignment 17, the PROJECT-10 coordinator implementation. That implementation was not yet accepted at that stage. On 2026-12-22 the Author authorized Assignment 17A, the PROJECT-10 implementation corrections. Those corrections were not yet accepted at that stage. On 2026-12-22 the Author authorized Assignment 17B, the comprehensive trusted-anchor correction. Those corrections were not yet accepted at that stage. On 2026-12-22 the Author authorized Assignment 17C, the final trusted-anchor boundary corrections. On 2026-12-22 ChatGPT recommended technical acceptance of the PROJECT-10 Integrated Coordinator implementation as the reviewed fixture-verified coordinator, archive 914 entries, 2,967,332 bytes, SHA-256 `b830cf5f356ee5175cbd5ea79df518cfba7b547bfc0caba920a44c92e9157bd2`. The Author accepted that implementation the same day and authorized Assignment 18, the acceptance and publication proposal. The coordinator is published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`. Fixture verification is not real integration. On 2026-12-27 the Author accepted native real-mode `P01.count` for `n = 6` through the PROJECT-10 coordinator. Its record is [`docs/PROJECT_10_P01_COUNT_INTEGRATION.md`](docs/PROJECT_10_P01_COUNT_INTEGRATION.md). That integration is published as commit `0b58b3299a796190ae7e795804c3b7eeecc9597d`, with the PROJECT-01 source checkpoint `57aff58a95b369b340f45418852e412027b819ae` as its parent. Both native launches authorized for it are used. On 2026-12-28 the Author accepted native real-mode `P01.count` for `n` = 1, 4, and 12. Its record is [`docs/PROJECT_10_P01_COUNT_EXTENSION.md`](docs/PROJECT_10_P01_COUNT_EXTENSION.md). Assignment 56 published it on `main` on 2026-12-28 as commit `eb4ecde1e820e8c9dfe264dd77f6dcc47b089827`, followed by its documentation correction, commit `4b600412dd95fb78eb8b0a1e8445abcba63b5cc0`. All six native launches authorized for it are used. No other PROJECT-01 operation or input is integrated, and PROJECT-10 is not complete. PROJECT-02 through PROJECT-09 are not started. §F.8 remains a later gate. This file does not authorize a commit, a push, a command-line program, an executable, or PROJECT-02.

## Authority

- The Author owns the mathematics, decides what the statements mean, and authorizes every design stage, implementation stage, commit, and push.
- The implementing agent is whichever agent the Author explicitly authorizes. It is responsible for the design and the implementation the Author authorizes. Each pseudocode step cites a governing passage or is labeled an engineering decision.
- Grok was the original design and implementation agent. Claude has continued the development from Assignment 37B. Each agent's work keeps its own attribution. A change of agent does not change these rules.
- ChatGPT interprets and reviews the mathematics independently, and constructs each flowchart from the governing README before comparing it with the pseudocode. It also makes the consistency comparison, the independent verification, and the technical review. ChatGPT's approval does not replace the Author's approval.
- Historical acceptance of the original Mathematical Machine is not acceptance of anything in this repository.

## Resolve questions from the README

The original README was written to answer the mathematical and development questions that arise in the work. Section A is the rule. Do not return a documented question to the Author for a fresh explanation.

For every question:

1. Search the complete original README.
2. Read the relevant original statements.
3. Read the subsequent clarifications and corrections.
4. Read the final mathematical summary.
5. Examine the active specification and the component contracts.
6. Resolve the question from the governing passages.
7. Record the answer, the reasoning, and the source references.
8. Submit that answer to ChatGPT for independent review.

Later clarifications govern earlier wording. The correction notes and the final summary govern their base documents. An engineering decision is proposed, justified, and labeled. It may choose a container, a name, an error type, or a file layout. It does not change a theorem or a source statement.

Where real alternatives remain, compare them and label a conjectural interpretation "I guess". A passing numerical check is not a reason to drop that label.

If the mathematics cannot be resolved confidently, use the Mathematical Fallback and Return Method in [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md). Keep an unresolved mathematical problem unresolved. Do not force a behavior into the pseudocode.

Bring the Author a genuine blocker that the governing documents and a mathematical investigation do not resolve. Do not bring an ordinary engineering choice, and do not bring a question the README already answers. The Author's approval of the resulting design, of implementation, of commits, and of pushes remains required.

## Boundaries

- Do not write Python for a component until that component's complete design package is approved by the Author.
- Do not copy the original implementation.
- Do not modify the original Mathematical Machine, its history, its executables, its evidence, or either permanent backup designation: `AUTHOR-BACKUP-DESIGNATION-2026-12-07-01` and `AUTHOR-BACKUP-DESIGNATION-2026-12-07-02`.
- Do not commit or push unless the Author explicitly authorizes that act.
- Do not put private local paths into documents proposed for commit. Those paths stay in the local review record, which is not committed.
- One component at a time. The PROJECT-01 directory name is `project01_ordered_units/`.
- The first code slice is the mathematical core. The PROJECT-01 command-line program and the PROJECT-01 v1.0.0 executable were authorized and accepted later, each in its own stage. The executable is accepted for its approved pilot scope only and is not in Git. No other command-line program or executable is authorized, and neither is a further launch or a rebuild. The exact exchange in `machine_exchange/` is accepted and published. The process runner in `machine_runner/` is accepted and published. The Author accepted the INFRA-03 implementation on 2026-12-18. INFRA-03 is published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50`. ChatGPT independently confirmed that publication. The Author adopted the PROJECT-10-first order on 2026-12-17. On 2026-12-22 the Author authorized Assignment 16, the PROJECT-10 design, Assignment 16A, the PROJECT-10 design revision, Assignment 16B, the contract closure, and Assignment 16C, the final design corrections. On 2026-12-22 the Author accepted the PROJECT-10 design, including ChatGPT's two binding implementation clarifications, and authorized Assignment 17. On 2026-12-22 the Author authorized Assignment 17A, the PROJECT-10 implementation corrections. On 2026-12-22 the Author authorized Assignment 17B, the comprehensive trusted-anchor correction. On 2026-12-22 the Author authorized Assignment 17C, the final trusted-anchor boundary corrections. On 2026-12-22 ChatGPT recommended technical acceptance of that fixture-verified coordinator, and the Author accepted it and authorized Assignment 18. The coordinator is published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`. PROJECT-02 is not authorized. Coordinator-first construction does not waive the mathematical dependency order for real execution. Fixture verification is not real integration.
- The standard library only, until the Author approves a dependency.
- A passing test is not a proof. A numerical pass does not excuse a deviation from the approved pseudocode or flowchart.

## Design before code

The permanent procedure is [Design before code](docs/DEVELOPMENT.md#design-before-code) in `docs/DEVELOPMENT.md`. The design package is five documents:

1. `REQUIREMENTS.md`
2. `PSEUDOCODE.md`
3. `FLOWCHART.md`
4. `CONSISTENCY.md`
5. `EXPECTED_RESULTS.md`

`FLOWCHART.md` is ChatGPT's independent reading of the governing statements. `CONSISTENCY.md` compares the README, the pseudocode, and the flowchart. Python follows the approved design and adds no mathematical behavior.

The approved development sequence is: mathematical requirements from the README; commented pseudocode by the implementing agent the Author authorizes; independent flowcharts by ChatGPT; comparison and independent expected results; the Author's design approval; Python implementation by that agent; independent verification and acceptance. That sequence is complete for the PROJECT-01 mathematical core, for the INFRA-01 exact exchange, and for the INFRA-02 process runner. The INFRA-02 design was frozen before the Assignment 11 implementation, and that implementation is the accepted publication. INFRA-03, the PROJECT-10 fixture-verified coordinator, the native `P01.count` binding for `n = 6`, and its extension to `n` = 1, 4, and 12 were accepted later, each after design approval and independent review. The Author approved the Assignment 14 amendment and authorized the INFRA-03 implementation on 2026-12-17. Assignment 14C corrects the direct-edge and contribution-kind boundaries from the Assignment 14B review. The Author approved the ED-25 amendment, including the four engineering clarifications, and authorized Assignment 14D on 2026-12-18. On 2026-12-18 ChatGPT recommended acceptance of the INFRA-03 implementation, archive 473 entries, 1,429,371 bytes, SHA-256 `5fb3758acdac33501a79392bc7d7f33c6bbf4bc7bd4dd8bc7fcdef69cc10db9f`, and the Author accepted it. INFRA-03 is published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50`, whose parent is `59ab6b891e69b81302906a5c113db6144f41e15d` and whose tree is `41670119748be61c330b94569e29c3f6242c0050`. ChatGPT independently confirmed that publication. On 2026-12-22 the Author authorized Assignment 16, the PROJECT-10 Integrated Coordinator design, Assignment 16A, the design revision, Assignment 16B, the contract closure, and Assignment 16C, the final design corrections. On 2026-12-22 the Author accepted that design, including ChatGPT's two binding implementation clarifications, and authorized Assignment 17. On 2026-12-22 the Author authorized Assignment 17A, the PROJECT-10 implementation corrections. On 2026-12-22 the Author authorized Assignment 17B, the comprehensive trusted-anchor correction. On 2026-12-22 the Author authorized Assignment 17C, the final trusted-anchor boundary corrections. On 2026-12-22 ChatGPT recommended technical acceptance of the PROJECT-10 Integrated Coordinator implementation as the reviewed fixture-verified coordinator, archive 914 entries, 2,967,332 bytes, SHA-256 `b830cf5f356ee5175cbd5ea79df518cfba7b547bfc0caba920a44c92e9157bd2`. The Author accepted that implementation the same day and authorized Assignment 18. The coordinator is published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`. The adopted PROJECT-10-first order does not waive the mathematical dependencies for real execution. Fixture verification is not real integration. This file does not authorize PROJECT-02.

## Independent review

Every new independent review archive, including a documentation-only revision, receives archive-integrity verification and the independent regression testing the original README §B requires. Record the environment, the commands, the passes, the failures, the skips, and every check that was not run. Independently verify the relevant mathematics and compare results between reviewers. Required verification that is incomplete blocks final acceptance. The PROJECT-01 mathematical core was accepted on 2026-12-17 after independent review and the Author's acceptance. A passing test remains not a proof. A later component still needs its own review and the Author's acceptance.

## Mathematics and engineering

Governing passages for PROJECT-01 are quoted in [`reference/PROJECT_01_GOVERNING_PASSAGES.md`](reference/PROJECT_01_GOVERNING_PASSAGES.md), identified by the original README's size and SHA-256. Correction 05a P2 and the final mathematical summary govern earlier wording where they differ.

An engineering decision is labeled. Where the sources do not settle a mathematical point, the pseudocode stops and names the passages. It does not choose a behavior.

## Review handover

Every assignment that asks for ChatGPT's review ends with one `CHATGPT_REVIEW.zip` in the repository root. The rule is `docs/CHATGPT_REVIEW_HANDOVER.md`. The Author uploads that one file.
