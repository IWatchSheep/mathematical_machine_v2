# Development procedure

**Status: permanent procedure.** ChatGPT accepted the technical setup on 2026-12-16. That acceptance is not the Author's approval of a design or of Python. On 2026-12-17 the Author approved the PROJECT-01 design and authorized its implementation. On the same day ChatGPT gave independent technical acceptance of the mathematical core, and the Author accepted that core. Nothing in this file authorizes a commit or a push.

## Roles

- The Author authorizes each stage, each commit, and each push.
- The implementing agent is whichever agent the Author explicitly authorizes. It reads the governing sources, writes the authorized design and the authorized implementation, and labels every engineering choice.
- Grok was the original design and implementation agent. Claude has continued the development from Assignment 37B. Each agent's work keeps its own attribution.
- ChatGPT interprets and reviews the mathematics independently, constructs the flowchart from the governing statements, compares it with the pseudocode, and verifies and reviews the evidence. ChatGPT's review does not replace the Author's approval.
- An earlier implementation's acceptance, including a frozen interface version in another repository, is history. It is not a review of files written here.

## Gate before any component code

**Technical setup.** ChatGPT accepted the setup on 2026-12-16. The ten setup questions are closed. They are not reopened as a fresh questionnaire. Selecting physical backup destinations stays deferred until a backup is needed. ChatGPT's technical acceptance is not the Author's approval of a design, of Python, of a commit, or of a push.

**Design gate.** Python for a component is written only after the Author approves that component's complete design package: requirements, pseudocode, ChatGPT's independent flowchart, the consistency comparison, and the expected results. The five PROJECT-01 design documents are in `project01_ordered_units/design/`. ChatGPT wrote `FLOWCHART.md` from the governing README. `CONSISTENCY.md` records the comparison. The Author approved that package on 2026-12-17. The approved bytes are unchanged. The PROJECT-01 implementation follows them. ChatGPT and the Author accepted that mathematical core on 2026-12-17.

## One project at a time

The mathematical dependency order is PROJECT-01, then PROJECT-02, and so on through PROJECT-09, then PROJECT-10. A later mathematical project starts after the earlier one has a documented interface, exact checks, a completion record, independent review, and the Author's acceptance. The V2 construction order below places PROJECT-10 coordinator design before PROJECT-01 integration. That construction order does not waive the mathematical dependencies for real execution.

Dependencies import a finished component. They do not copy its body. PROJECT-01 has no dependency inside this repository.

Shared infrastructure for process execution and packaging is supporting engineering from the active plan. It is not an eleventh mathematical project, and it is not part of the first slice. The mathematical core is accepted before any command-line wrapper, executable, or shared codec. That sequencing is the engineering decision recorded as Q5.

The mathematical core is published. The exact exchange in `machine_exchange/` is accepted and published. The Author approved the INFRA-02 path amendment and authorized the process-runner implementation on 2026-12-17. ChatGPT and the Author accepted that implementation the same day. It is published from parent `c7d63887af2b6ad21c2684f767e96224d0cd72c5`. On 2026-12-17 the Author approved the Assignment 14 amendment and authorized the INFRA-03 implementation. Assignment 14C corrects the direct-edge and contribution-kind boundaries from the Assignment 14B review. The Author approved the ED-25 amendment, including the four engineering clarifications, and authorized Assignment 14D on 2026-12-18. On 2026-12-18 ChatGPT recommended acceptance of the INFRA-03 implementation, archive 473 entries, 1,429,371 bytes, SHA-256 `5fb3758acdac33501a79392bc7d7f33c6bbf4bc7bd4dd8bc7fcdef69cc10db9f`, and the Author accepted it. INFRA-03 is published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50`, parent `59ab6b891e69b81302906a5c113db6144f41e15d`, tree `41670119748be61c330b94569e29c3f6242c0050`. ChatGPT independently confirmed that publication. The Author adopted this development order: finish and publish INFRA-03; then design and publish PROJECT-10 as the Integrated Coordinator; then fit PROJECT-01 into that architecture without changing its accepted mathematical core; then verify, integrate, package, and back up PROJECT-01; then develop PROJECT-02 through PROJECT-09 one at a time; then final integrated verification. This is a V2 engineering amendment. It does not change the original README or the approved mathematics. The dependency order PROJECT-01 then PROJECT-02 through PROJECT-09 stays. An unavailable component is not-run. On 2026-12-22 the Author authorized Assignment 16, the PROJECT-10 design, Assignment 16A, the design revision, Assignment 16B, the contract closure, and Assignment 16C, the final design corrections. The Author approved the progressive integration verification design. On the same day the Author accepted the PROJECT-10 design, including ChatGPT's two binding implementation clarifications, and authorized Assignment 17, the PROJECT-10 coordinator implementation. On 2026-12-22 the Author authorized Assignment 17A, the PROJECT-10 implementation corrections. On 2026-12-22 the Author authorized Assignment 17B, the comprehensive trusted-anchor correction. On 2026-12-22 the Author authorized Assignment 17C, the final trusted-anchor boundary corrections. On 2026-12-22 ChatGPT recommended technical acceptance of the PROJECT-10 Integrated Coordinator implementation as the reviewed fixture-verified coordinator, archive 914 entries, 2,967,332 bytes, SHA-256 `b830cf5f356ee5175cbd5ea79df518cfba7b547bfc0caba920a44c92e9157bd2`. The Author accepted that implementation the same day and authorized Assignment 18, the acceptance and publication proposal. The coordinator is published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`. Coordinator-first construction and fixture verification are not final real mathematical integration. On 2026-12-28, in real mode only `P01.count` was integrated, for `n = 6`, accepted on 2026-12-27 and published as commit `0b58b3299a796190ae7e795804c3b7eeecc9597d`, and for `n` = 1, 4, and 12, accepted on 2026-12-28 and published the same day as commit `eb4ecde1e820e8c9dfe264dd77f6dcc47b089827`. On 2026-12-31 the Author accepted native results for ten named inputs of all five PROJECT-01 commands, one of them through the command `machine`: [`PROJECT_10_WITH_PROJECT_01.md`](PROJECT_10_WITH_PROJECT_01.md). No other PROJECT-01 input is integrated. §F.8 remains a later gate.

## Design before code

**Status: permanent procedure, stated by the Author and ChatGPT on 2026-12-16 and accepted by ChatGPT in the technical setup.** It applies to every Mathematical Machine V2 component. The implementing agent the Author authorizes writes the design and the later implementation. ChatGPT reviews the mathematics independently and constructs the flowchart. The Author approves the design, and later approves the component.

The pseudocode is detailed enough that another programmer could implement it without guessing the mathematics. It is written from the governing README, not recovered from the original implementation. Historical acceptance is not a design for this repository.

1. Read the governing mathematical statements and corrected documents in the original README, in the order in [`../reference/GOVERNING_SOURCES.md`](../reference/GOVERNING_SOURCES.md).
2. Identify the mathematical requirements, assumptions, inputs, outputs, invariants, and edge cases.
3. Produce a complete commented pseudocode specification before any Python implementation.
4. Explain which mathematical requirement each pseudocode operation satisfies.
5. Submit the pseudocode to ChatGPT for independent mathematical review and flowchart construction.
6. Compare the README, the pseudocode, and the flowcharts for consistency.
7. Establish independent expected results and acceptance conditions before implementation.
8. Obtain the Author's design approval.
9. Translate the approved design into Python.
10. Independently verify that the actual code follows the approved pseudocode, flowcharts, and mathematical requirements.
11. Preserve the approved design documents with the implementation and the completion record.

Where a mathematical problem cannot be resolved confidently, stop this sequence and use the Mathematical Fallback and Return Method below. Do not write past the unresolved step.

### Additions accepted with this method

ChatGPT accepted these eight additions with the technical setup. They are permanent.

- **The flowchart is an independent reading.** ChatGPT builds it from the governing statements, then it is compared with the pseudocode. A chart traced from the pseudocode cannot show a shared mistake.
- **An open mathematical point stays visible.** The pseudocode stops at that point, names the README passages that conflict, and does not choose a behavior. An engineering choice is labeled **Engineering decision** and does not change a statement.
- **Malformed input and a well-formed mathematical "no" stay separate.** Unequal partitions, and any other result the statements allow, are ordinary results. Rejection is only for input the statements exclude.
- **Every operation carries a citation.** A comment names the README section, definition, proposition, or correction it carries out, or it is marked as an engineering decision.
- **Expected results belong to the design package.** They are fixed in step 7 by a second construction, for the acceptance cases named in the active plan, and they are not revised to match the later program.
- **The flowchart has a text form.** Mermaid, or an equivalent decision list, is the specification that is hashed and reviewed. A drawing may sit beside that text. The drawing alone is not the specification.
- **The approved design is the implementation contract.** Python adds no mathematical behavior. A mismatch found in step 10 fails acceptance even when a numerical check passes. Changing the design returns to steps 5 through 8 before the code changes.
- **One component.** Pseudocode for a later project waits until the current component is accepted.

The design package for a component is `REQUIREMENTS.md`, `PSEUDOCODE.md`, `FLOWCHART.md`, `CONSISTENCY.md`, and `EXPECTED_RESULTS.md`. For PROJECT-01, all five are in `project01_ordered_units/design/`. The flowchart is ChatGPT's text. The consistency record includes the comparison and the engineering clarifications adopted from it.

## Resolve questions from the README

The original README was written to answer the mathematical and development questions of this work. Follow its Section A. The same rule is in [`../AGENTS.md`](../AGENTS.md).

1. Search the complete original README.
2. Read the relevant original statements.
3. Read the subsequent clarifications and corrections.
4. Read the final mathematical summary.
5. Examine the active specification and the component contracts.
6. Resolve the question from the governing passages.
7. Record the answer, the reasoning, and the citations.
8. Submit that record to ChatGPT.

An engineering choice is proposed and labeled. It does not change a theorem or a source statement. Where alternatives remain, compare them and label a conjectural interpretation "I guess". Use the Mathematical Fallback and Return Method when the problem cannot be resolved confidently. Do not ask the Author to answer a question the README already answers. A genuine unresolved mathematical blocker is the exception, and it is recorded as unresolved.

## Independent review and regression

Original README §B is permanent here. Every new independent review archive, including a documentation-only revision, gets archive-integrity verification and complete independent regression testing of whatever that stage requires. Record the actual environment, the commands, the passes, the failures, the skips, and the checks that were not run. Compare the mathematical results between reviewers. Required verification that is incomplete blocks final acceptance. Before Python exists, the regression of an implementation is recorded as not run, because there is no implementation. That statement is part of the record. It blocks calling an implementation accepted. It does not pretend a missing suite passed. PROJECT-01's mathematical core is accepted. Its suite has been run, including the acceptance rerun recorded in `project01_ordered_units/evidence/ACCEPTANCE_SUITE.txt`. That pass is not a proof of the study's theorems.

## How a change is made

1. Name the project and the governing sections.
2. Carry out [Design before code](#design-before-code) through the Author's design approval.
3. Translate that approved design into Python with integers, and with `fractions.Fraction` when a later project introduces commensurable ratios.
4. Check it by the procedure in [`VERIFICATION.md`](VERIFICATION.md), including conformance to the approved pseudocode and flowchart.
5. Fill a completion record from [`COMPLETION_RECORD_TEMPLATE.md`](COMPLETION_RECORD_TEMPLATE.md).
6. Stop for ChatGPT's review before a commit, unless the Author has already asked for that commit.
7. Commit and push only when the Author explicitly says to.

## Arithmetic

- PROJECT-01 receives positive integers and integer cuts. Engineering decision, accepted with Q4: reject `bool`, `float`, `str`, and other non-`int` values. In Python, `bool` is a subclass of `int`, so an unguarded annotation would accept `True` as `1`. Rejecting `bool` keeps the mathematical input set equal to the positive integers.
- A well-formed unequal partition is a result, not an error.
- A non-positive `N`, a cut outside `1 .. N-1`, a repeated cut in a sequence, or a composition that is not a sequence of positive integers summing to `N`, is malformed input.
- No third-party package is assumed. The interpreter for this setup is CPython 3.15.2 in the project virtual environment. A future dependency needs the Author's approval, stated on its own.

## Labels

Use these words in interfaces, records, and reviews.

| Label | Use |
|---|---|
| Definition | A formal meaning taken from the study |
| Fact | Established mathematics the study relies on |
| Proposition / Theorem | Proved in the study under its definitions |
| Conditional theorem | Proved only with the extra assumptions named |
| Engineering decision | A representation, name, error type, or file layout this repository chooses |
| Analogy | A likeness the study does not claim as a bijection |
| Hypothesis | An untested claim of the Author |
| Ambiguity | A point the sources do not settle; left open |
| Historical | An earlier repository's record; not an instruction to rebuild it here |

## Mathematical fallback and return

When an engineering problem cannot be resolved confidently:

1. Stop changing the affected implementation.
2. Preserve the last verified version.
3. Record the precise problem and any reproducible failure.
4. Remove unnecessary implementation detail.
5. State the problem with the mathematical definitions and relations.
6. Investigate it with examples, proofs, and counterexamples.
7. Separate established results from conjectures.
8. Obtain independent mathematical review.
9. Translate the mathematical answer into a specification.
10. Return to the implementation.
11. Verify that the implementation meets that specification.
12. Keep the investigation in the component's documentation.

If the investigation does not resolve the problem, record it as unresolved.

During the design stage, before Python exists, steps 1 and 10 apply to the pseudocode, and step 9's specification is the corrected pseudocode. The sequence then returns to design steps 5 through 8.

This method supplements ordinary debugging. It does not replace a record of the interpreter, the command, and the observed result.

## ChatGPT review handover

Every assignment that asks for ChatGPT's review ends with one `CHATGPT_REVIEW.zip` in the repository root. The Author uploads that file and no other archive. The contents, the retention of the previous zip, and the checks before handover are the standing procedure in [`CHATGPT_REVIEW_HANDOVER.md`](CHATGPT_REVIEW_HANDOVER.md).

## Git

- The Author authorizes every commit and every push.
- Unrelated files are not staged.
- Virtual environments, IDE metadata, zip archives, build output, and credentials stay out of the commit.
- A hook is not skipped, and history is not rewritten, unless the Author explicitly asks for that operation.
- The remote is `https://github.com/IWatchSheep/mathematical_machine_v2`. Presence of the remote is not permission to push.

## Changing a component after it has been accepted

Record the reason, obtain independent review, raise the interface version when the change breaks callers, and rerun that component's checks and the checks of every component that depends on it. An accepted executable, once any later stage creates one, is not overwritten. A replacement is a new version directory. The 2026-12-16 setup created no executable. The PROJECT-01 v1.0.0 executable was built and accepted later, in separately authorized stages.
