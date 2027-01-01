# PROJECT-08 requirements — Goals, outcomes and catalogue logic

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

Source: the original README, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`, quoted in [`reference/PROJECT_08_GOVERNING_PASSAGES.md`](../../reference/PROJECT_08_GOVERNING_PASSAGES.md). Later clarifications govern earlier wording, and §G governs §F.

## 1. What the component answers

What is the outcome of an episode whose valence was supplied? Which implications hold in a catalogue of episodes? 06 §7; 04 §6; 04a M4-M6, M10; 05 §11; 05a P5.

| ID | Requirement | Source | Label |
|---|---|---|---|
| R1 | Outcome is incomplete when the goal was not reached, else the supplied success or disappointment | 04 Def. 6.0 | Definition |
| R2 | The valence is never derived from the shape. Its absence for a completed journey, and its presence for an incomplete one, are refused | 04a M4; N-10 | Definition |
| R3 | A path that passes its goal is `not-evaluated` | §G.5.8 | Engineering decision |
| R4 | All four combinations of outcome and affine or not are admissible | 04a Prop. 6.1′ | Proposition |
| R5 | A training match means every c_j = c*. It implies affine; the converse needs N₁ = J·c* | 04a M6, Prop. 8.4′ | Theorem |
| R6 | X ⇒ Y is valid in C when every item with all of X has all of Y; vacuous when no item has X | 05 Def. 11.1; 05a P5 | Definition |
| R7 | Each item has exactly one of two complementary attributes | 05a P5 | Engineering decision |
| R9 | The supplied rows agree before an outcome is given: five of the fifteen pairs of journey and episode status exist; the arrival indices fit the status; the class is the class of the composition; the valuation names the episode | §G.5.7; §G.5.8 P08.V5; 02a K6 | Engineering decision (D77-02) |
| R10 | Journey and episode come from one document, curve and shape from one document and one curve | §G.6 I-10, I-11; P08.V5 | Engineering decision (D77-02) |
| R8 | Validity is a statement about this catalogue, not a law about music | 05 §11; 06 §13 | Scope |

## 2. Derivations

**R5.** If every c_j = c*, all parts are equal, so the polygon is affine (02 Prop. 13). Conversely an affine polygon has equal parts c with Jc = N₁; if also N₁ = J·c*, then c = c*. Without that, (3, 3, 3) with c* = 2 is affine and no match.

**R6, larger catalogues.** If C ⊆ C′, an implication valid in C′ is valid in C, because fewer items are tested. So adding items can only remove valid implications. Reflexivity, augmentation, and transitivity (Armstrong) follow from set inclusion item by item.

## 3. Out of scope

Statement 26 as a law (E2 and E3 refute it), any prediction, any emotion measured from sound.

## 4. Tables

The columns are those of §G.5.8. They are declared in [`rules/p08.tables.txt`](../rules/p08.tables.txt), and a test compares each with the quoted section. Additions of this design are listed in [`CONSISTENCY.md`](CONSISTENCY.md).
