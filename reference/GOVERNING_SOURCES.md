# Governing sources

**Status: reading guide for this repository.** The governing passages quoted for PROJECT-01 are in [`PROJECT_01_GOVERNING_PASSAGES.md`](PROJECT_01_GOVERNING_PASSAGES.md). The passages for the exact-exchange design are in [`INFRA_01_GOVERNING_PASSAGES.md`](INFRA_01_GOVERNING_PASSAGES.md). The passages for the accepted process-runner design are in [`INFRA_02_GOVERNING_PASSAGES.md`](INFRA_02_GOVERNING_PASSAGES.md). The passages for the INFRA-03 design are in [`INFRA_03_GOVERNING_PASSAGES.md`](INFRA_03_GOVERNING_PASSAGES.md). The passages for the PROJECT-10 design are in [`PROJECT_10_GOVERNING_PASSAGES.md`](PROJECT_10_GOVERNING_PASSAGES.md). The Author approved the Assignment 14 amendment and authorized the implementation. Assignment 14C corrects the direct-edge and contribution-kind boundaries from the Assignment 14B review. The Author approved the ED-25 amendment, including the four engineering clarifications, and authorized Assignment 14D on 2026-12-18. On 2026-12-18 ChatGPT recommended acceptance of the INFRA-03 implementation, archive 473 entries, 1,429,371 bytes, SHA-256 `5fb3758acdac33501a79392bc7d7f33c6bbf4bc7bd4dd8bc7fcdef69cc10db9f`, and the Author accepted it. INFRA-03 is published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50`. ChatGPT independently confirmed that publication. On 2026-12-22 the Author authorized Assignment 16, the PROJECT-10 design, Assignment 16A, the design revision, Assignment 16B, the contract closure, and Assignment 16C, the final design corrections. On the same day the Author accepted the PROJECT-10 design, including ChatGPT's two binding implementation clarifications, and authorized Assignment 17, the PROJECT-10 coordinator implementation. On 2026-12-22 the Author authorized Assignment 17A, the PROJECT-10 implementation corrections. On 2026-12-22 the Author authorized Assignment 17B, the comprehensive trusted-anchor correction. On 2026-12-22 the Author authorized Assignment 17C, the final trusted-anchor boundary corrections. On 2026-12-22 ChatGPT recommended technical acceptance of the PROJECT-10 Integrated Coordinator implementation as the reviewed fixture-verified coordinator, archive 914 entries, 2,967,332 bytes, SHA-256 `b830cf5f356ee5175cbd5ea79df518cfba7b547bfc0caba920a44c92e9157bd2`. The Author accepted that implementation the same day and authorized Assignment 18, the acceptance and publication proposal. The coordinator is published as commit `07d22b437ecfb104957cde2c5c331576dacc2d12`. On 2026-12-28, in real mode only `P01.count` was integrated, for `n = 6`, accepted on 2026-12-27 and published as commit `0b58b3299a796190ae7e795804c3b7eeecc9597d`, and for `n` = 1, 4, and 12, accepted on 2026-12-28 and published the same day as commit `eb4ecde1e820e8c9dfe264dd77f6dcc47b089827`. On 2026-12-31 the Author accepted native results for ten named inputs of all five PROJECT-01 commands, one of them through the command `machine`: [`../docs/PROJECT_10_WITH_PROJECT_01.md`](../docs/PROJECT_10_WITH_PROJECT_01.md). Fixture verification is not real integration. The rest of the study stays in the original Mathematical Machine README. It is not copied here.

## Where the text is

The independent reference is the original Mathematical Machine README supplied to ChatGPT.

| Identity | Value |
|---|---|
| Size | 541,060 bytes |
| SHA-256 | `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78` |

Setup Assignment 02 found no difference between that fingerprint and the local reference copy. The file was not modified. Local paths and commit checks for that copy are kept in the local review record, not in this guide.

A second local copy, the old candidate README, matches this file through line 970. From section H through the end, the embedded study is the same text. SHA-256 of that study portion: `8fc0bdf39bbbb91bde940d73247a780118ab52159d301e460ed6d16f1216e279`. The candidate is longer by 38 lines, all inside section G, from later PROJECT-10 notes. Those notes do not change the PROJECT-01 statements.

The published mathematical study at `9a514bd102e96cff7be01a06b848f616cc34263a` is a reference. That repository is not modified.

Historical acceptance recorded in the original README, including PROJECT-01 through PROJECT-09 and PROJECT-10 Stage 1, is the original machine's record. It is not acceptance of Mathematical Machine V2.

| Part | Role here |
|---|---|
| Sections A–D | How to read the specification, working rules, the ten-project roadmap, and the completion-record fields |
| Section C, PROJECT-01 row | The active contract for the first slice. Quoted in the passages file |
| Section F.3, PROJECT-01 paragraph | Names sources 05 §§1–3 and 05a P2. The sentence that an old interface is frozen is historical |
| Section G | Later integration architecture. Not a source of PROJECT-01's mathematics. Where the exact-exchange design or the process-runner design reads §F and §G together, §G governs, as §G states |
| 06 §§1 and 8 | Notation, and the common-language summary. Quoted in the passages file |
| 05 §§1–3 | The unit chain, compositions, equal partitions, and refinement. Quoted in the passages file |
| 05a P2 | The order correction. It governs the earlier "order isomorphism" wording. Quoted in the passages file |

Later original clarifications govern earlier wording. The mathematical correction notes and the final summary govern their base documents. Historical passages, old commands, and old approval instructions are reference. They are not instructions to execute in this repository.

The combined source list, the order of governance, and the container rules are recorded in [`SETUP_DECISIONS.md`](SETUP_DECISIONS.md).

## Reading order before any PROJECT-01 code

1. [`SETUP_DECISIONS.md`](SETUP_DECISIONS.md), then the verbatim passages.
2. Active plan, section C, the PROJECT-01 row, then sections A, B, and D for the rules around it.
3. Final summary, sections 1 and 8.
4. Study document 05, sections 2 and 3, after Definition 1.1 in section 1, because sections 2 and 3 are stated about the unit chain defined there.
5. Correction P2, wherever section 3 or the summary's phrase "order isomorphism" is in play.
6. Section F.3's PROJECT-01 paragraph, to see the interface the integration plan expected, and to keep the source-list difference visible.

## Which wording wins

When two mathematical wordings conflict, use this order:

1. The Author's source statements, with later clarifications governing earlier ones. Statements 23 and 28–30 govern earlier wording where they speak to the same point.
2. The correction notes and the final summary, where they correct the detailed study.
3. The detailed study.
4. Engineering decisions of this repository, which may choose names, error types, and file layout, and may not change a theorem or a source statement.

## The source-list difference

Two places in the active specification name PROJECT-01's sources, and they do not use the same list.

| Place | Sources named |
|---|---|
| Section C, PROJECT-01 | 06 §§1, 8; 05 §§2–3 |
| Section F.3, PROJECT-01 | 05 §§1–3; 05a P2 |

Section 8 of the final summary also contains correspondences that section C assigns to later projects: affine endings, coprime pairs, factor pairs, episodes, and the two-joins theorem (05 Proposition 6.1). Section C gives PROJECT-03 the two-joins theorem explicitly, and gives PROJECT-09 the whole of the common language.

ChatGPT accepted the combined reading on 2026-12-16: Definition 1.1, Bijection 2.1, Bijection 3.1, Definition 3.2, and Proposition 3.3 as corrected by P2, together with the notation and the order convention in 06 §§1 and 8. P2 and the final summary govern earlier wording. The musical names in 06 §8 for the two joins stay with PROJECT-03. The record is [`SETUP_DECISIONS.md`](SETUP_DECISIONS.md), Q1 and Q2. That technical acceptance is not the Author's approval of the PROJECT-01 design.

## Labels

| Label | Meaning in documents written here |
|---|---|
| Definition, Fact, Proposition, Theorem, Conditional theorem | Used as the study uses them. A restatement in this repository cites the study item and does not offer a second proof |
| Engineering decision | Chosen for this repository. It is not a theorem |
| Ambiguity | A gap or a conflict in the sources. Left open until the Author and the reviewer settle it |
| Historical | True of the earlier repository. Not a status of this one |
| I guess | A speculative interpretation. This setup does not add new ones. Where the study already marks a sentence "I guess", that mark stays |

Formalization in the study is not empirical validation. Nothing in this repository tests a claim about music, emotion, or stories.
