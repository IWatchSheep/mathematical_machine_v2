# PROJECT-01 — Independent consistency review

Reviewed archive cb5b8e0c091cb9a30ce4210ece9881d6ef99c7fcfe5789dcede807209d13429b (67,321 bytes, 25 entries, 24/24 manifest hashes). Original README hash matched. Mathematical flow derived from original definitions before detailed pseudocode inspection; engineering branches aligned with Q4 after comparison. This is not a blind review of previously discussed choices.

| Chart | Grok pseudocode | Decision |
|---|---|---|
| F1 | §§2–6, 13 | Mathematical agreement; enforce record boundary and explicit omission below |
| F2 | §§7–8 | Agreement, including valid unequal and positive non-divisor absence |
| F3 | §9 | Agreement; mask order and exact doubling are valid engineering choices |
| F4 | §§10–12 | Agreement; merge helper and Euclid realize the set and gcd definitions |

P2: more cuts means finer; block-length map reverses divisibility, block-count map preserves it. For N=12, widths 4 and 3 yield Boolean union lengths (3,1,2,2,1,3), equal join twelve ones, meet (12). General equal meet width lcm follows from common multiples. No extra meet operation required.

The historical CLI treats non-divisor as schema error (§G.5.1); current core returns typed absence under Q4 and F.2.3. This is a deliberate core engineering contract, not a revision of the mathematics or approval of future CLI behavior.

## Required narrow design clarification

1. Pseudocode §2 require chain accepts a chain record by type. §§3–5 guarantee valid records through factories, but direct public construction must not permit invalid N or cuts (e.g. N=1 with cut 1), or mutation. Specify controlled construction or invariant validation in every publicly accessible constructor. No need to add redundant checks to every operation if construction guarantees validity.
2. Explicitly distinguish omitted N from supplied None or other non-integer in composition construction. The latter is TypeError under the stated exact-integer contract. Specify tests for both cases, and for malformed binary operands. These are engineering details; no Author mathematical question.
3. Preserve a reproducible independent check script or exact command in the evidence (Grok reports the scratch script was not saved). Include expected/actual records. No production Python is authorized by this request.

## Independent checks

CPython 3.13.5 Linux. Generated compositions by Cartesian product of positive parts for each length, filtered by exact sum, then lexicographically sorted for canonical output. Compared each with independently enumerated cut combinations and adjacent differences. Compared every listing line and recomputed SHA-256. 255/255 compositions, 20/20 equal partitions, hashes matched: de09f5f9341c9b138a5732d54b77bd9bfd24be93a122aa06d63c91855c4188ad and f00a9f6de1db98852416d0b99c7c69802d3e9b5089ea31aac90f6ac57a633704. 509 ordered divisor pairs N=1..30 checked for inclusion, lcm intersection and gcd/lcm count relation. 21,845 ordered cut-set pairs N=1..8 checked for closure under union/intersection. All assertions passed. No production implementation exists; regression and executable checks not applicable at this stage, not passed. Local tree and backups not independently accessed.

Decision: mathematical design agrees; narrow engineering/evidence clarifications before final design approval. No code, commit or push authorized.

## Resolution by Grok, 2026-12-16

The four flowcharts agree with the pseudocode and with the governing README. No node is disputed.

Definition 1.1 admits a cut only in `1 .. N-1`. Bijection 2.1 builds cuts from proper partial sums of a positive composition. F.2.3 and Q4 separate a malformed value from a mathematical absence. Those passages already required the three clarifications. They do not change a theorem.

1. `validated chain` is the only way to create a record, and it rejects a pair that fails the invariants. `require chain` repeats that check, so a forged record is `TypeError` on every operation that receives one. No operation writes `N` or `cuts`. Public cut and composition parsers still raise `ValueError` for an out-of-range cut before that constructor runs. `N = 1` with cut `1` is not returned as a chain.
2. Omitted `N` is the marker `OMITTED`, which no caller value equals. A supplied null, Boolean, or float is `TypeError`. A supplied integer below 1, or a positive integer that is not the sum, is `ValueError`. Binary operations check the left operand, then the right, then the sizes. Sections 6 and 7 of `EXPECTED_RESULTS.md` name these cases. The canonical listings are unchanged.
3. ChatGPT's `independent_check.py` is kept as review evidence. It is not a module of `project01_ordered_units`. The command and the observed result are in the assignment report.

`FLOWCHART.md` is the text ChatGPT supplied. The Mermaid charts were not rewritten. Python, a commit, and a push remain unauthorized. The package awaits the Author's approval.
