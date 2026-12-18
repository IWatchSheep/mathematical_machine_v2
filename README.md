# Mathematical Machine

**Status: the PROJECT-01 mathematical core is published.** The publication commit is `8929d52f3692a9f23b22ecc32fa18d39d8fdd529`. The reproducibility correction is `5840e1a9927460993178adb9d2cbfa02b7cfff4b` on `main`. The five design documents are unchanged in [`project01_ordered_units/design/`](project01_ordered_units/design/). The accepted core, tests, and demonstration are in [`project01_ordered_units/`](project01_ordered_units/). The interface version is `1` of this repository. Acceptance records in the original Mathematical Machine are not acceptance of this repository. The INFRA-01 exact exchange is accepted and published in [`machine_exchange/`](machine_exchange/). ChatGPT gave independent technical acceptance on 2026-12-17, and the Author accepted that implementation the same day. The publication commit adds that directory and its parent is `5840e1a9927460993178adb9d2cbfa02b7cfff4b`. The file list is [`docs/INFRA_01_PUBLICATION.md`](docs/INFRA_01_PUBLICATION.md). The Author approved the INFRA-02 path-policy amendment and authorized the process-runner implementation on 2026-12-17. ChatGPT gave independent technical acceptance on 2026-12-17, and the Author accepted that implementation the same day. The publication commit adds [`machine_runner/`](machine_runner/) and its parent is `c7d63887af2b6ad21c2684f767e96224d0cd72c5`. The frozen design is in [`machine_runner/design/`](machine_runner/design/). The file list is [`docs/INFRA_02_PUBLICATION.md`](docs/INFRA_02_PUBLICATION.md). The Author approved the Assignment 14 amendment and authorized the INFRA-03 implementation on 2026-12-17. Assignment 14C corrects the direct-edge and contribution-kind boundaries from the Assignment 14B review. The Author approved the ED-25 amendment, including the four engineering clarifications, and authorized Assignment 14D on 2026-12-18. On 2026-12-18 ChatGPT recommended acceptance of the INFRA-03 implementation, archive 473 entries, 1,429,371 bytes, SHA-256 `5fb3758acdac33501a79392bc7d7f33c6bbf4bc7bd4dd8bc7fcdef69cc10db9f`, and the Author accepted it. Publication is proposed from parent `59ab6b891e69b81302906a5c113db6144f41e15d` and is not yet a commit. The Author adopted the PROJECT-10-first order the same day. PROJECT-10 is not started. This file does not authorize a commit, a push, a command-line program, an executable, or PROJECT-02.

This repository is a new history. It is a place to rebuild the mathematical machine one project at a time, starting with PROJECT-01, from the governing statements. The mathematics already recorded in the study is the reference. Historical acceptance of an earlier implementation is not acceptance of code written here.

## How to read this repository

1. [`AGENTS.md`](AGENTS.md) — permanent authority, the Section A research rule, and working boundaries.
2. [`reference/SETUP_DECISIONS.md`](reference/SETUP_DECISIONS.md) — the setup answers ChatGPT accepted. They are not an open questionnaire.
3. [`reference/PROJECT_01_GOVERNING_PASSAGES.md`](reference/PROJECT_01_GOVERNING_PASSAGES.md) — verbatim governing passages, with source identity.
4. [`reference/GOVERNING_SOURCES.md`](reference/GOVERNING_SOURCES.md) — reading order, which later wording governs, and how labels are used.
5. [`reference/PROJECT_01_MATHEMATICS.md`](reference/PROJECT_01_MATHEMATICS.md) — the reading of the first project's contract.
6. [`project01_ordered_units/design/`](project01_ordered_units/design/) — `REQUIREMENTS.md`, `PSEUDOCODE.md`, `FLOWCHART.md`, `CONSISTENCY.md`, and `EXPECTED_RESULTS.md`.
7. [`reference/ROADMAP.md`](reference/ROADMAP.md) — PROJECT-01 through PROJECT-10, then the infrastructure order. PROJECT-01's mathematical core is accepted. The exact exchange is accepted. The process runner is accepted. The Author adopted a PROJECT-10-first development order on 2026-12-17. PROJECT-10 is not started. PROJECT-02 through PROJECT-09 are not started.
8. [`docs/REPOSITORY_LAYOUT.md`](docs/REPOSITORY_LAYOUT.md) — files present now, and the commit boundary.
9. [`docs/CHATGPT_REVIEW_HANDOVER.md`](docs/CHATGPT_REVIEW_HANDOVER.md) — standing rule for every ChatGPT review: one zip, what it contains, how the previous zip is kept, and how it is checked.
10. [`docs/DEVELOPMENT.md`](docs/DEVELOPMENT.md) — design before code, then implementation after approval.
11. [`docs/VERIFICATION.md`](docs/VERIFICATION.md) — what must be checked, including the direct composition enumeration, and what a passing test does not prove.
12. [`docs/BACKUP.md`](docs/BACKUP.md) — what is already preserved, and how backups of this repository will be arranged.
13. [`docs/COMPLETION_RECORD_TEMPLATE.md`](docs/COMPLETION_RECORD_TEMPLATE.md) — the blank template. The PROJECT-01 record is [`project01_ordered_units/COMPLETION_RECORD.md`](project01_ordered_units/COMPLETION_RECORD.md). It registers the acceptance of the mathematical core and the published commit. It does not authorize a further commit.

## Authority

- The Author owns the mathematics, decides what the statements mean, and authorizes every implementation stage, commit, and push.
- The Grok session in this project writes the implementation the Author authorizes and explains it from the governing statements.
- ChatGPT reviews findings, evidence, interpretations, and proposed changes independently. One reviewer's acceptance does not replace the other's examination, and neither replaces the Author's approval.

## Scope of the work that is authorized now

Repository structure, documentation, mathematical reference material for the first project, development procedure, verification procedure, backup arrangements, the approved PROJECT-01 design, and the PROJECT-01 mathematical core authorized on 2026-12-17.

The published slice remains the PROJECT-01 mathematical core: ordered units and partitions, with a small interface, exact checks, and a record of what was verified. That core is commit `8929d52f3692a9f23b22ecc32fa18d39d8fdd529`. The file list of that commit is [`docs/PUBLICATION_PROPOSAL.md`](docs/PUBLICATION_PROPOSAL.md). The reproducibility correction is commit `5840e1a9927460993178adb9d2cbfa02b7cfff4b`. The exact exchange is accepted and published with that core. Its file list is [`docs/INFRA_01_PUBLICATION.md`](docs/INFRA_01_PUBLICATION.md). The process runner is accepted and published with that core. Its file list is [`docs/INFRA_02_PUBLICATION.md`](docs/INFRA_02_PUBLICATION.md). The Author approved the Assignment 14 amendment and authorized the INFRA-03 implementation on 2026-12-17. Assignment 14C corrects the direct-edge and contribution-kind boundaries from the Assignment 14B review. The Author approved the ED-25 amendment, including the four engineering clarifications, and authorized Assignment 14D on 2026-12-18. On 2026-12-18 ChatGPT recommended acceptance of the INFRA-03 implementation, archive 473 entries, 1,429,371 bytes, SHA-256 `5fb3758acdac33501a79392bc7d7f33c6bbf4bc7bd4dd8bc7fcdef69cc10db9f`, and the Author accepted it. Publication is proposed from parent `59ab6b891e69b81302906a5c113db6144f41e15d` and is not yet a commit. The Author adopted the PROJECT-10-first order the same day. PROJECT-10 is not started. A command-line program, an executable, and PROJECT-02 are not authorized.

## Working rules carried forward

These restate the active plan. They are rules for this repository.

- Build one small project at a time. Finish it, including its documented interface and exact checks, before a dependent project begins.
- Use Python integers for the finite counts and cut positions in PROJECT-01. Exact rational arithmetic is the rule for later coordinates that are commensurable. A floating-point value is not proof of exact equality.
- Separate definitions, theorems, engineering decisions, analogies, and untested hypotheses. An engineering choice is labeled and does not change a theorem or a source statement.
- Where the sources leave a real ambiguity, record it. Do not invent a resolution.
- A passing test is not a proof. Acceptance needs an independent expected result, a review of the actual source and evidence, and the Author's acceptance.
- No audio ingestion, storytelling system, graphical interface, or claim about the Riemann hypothesis is in scope.

## What stays untouched

The original Mathematical Machine, its history, its executables, its evidence, and both permanent backup designations stay as they are. This repository does not copy their implementation. Paths and the rule are in [`docs/BACKUP.md`](docs/BACKUP.md).
