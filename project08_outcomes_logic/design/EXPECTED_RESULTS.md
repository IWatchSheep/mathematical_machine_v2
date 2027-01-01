# PROJECT-08 expected results

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come. The values come from README §F.5, §G.7, and §G.8 and were derived again by hand. None was taken from the program.

| ID | Input | Expected |
|---|---|---|
| M-G1 | (2, 2, 2), success, c* 2 | success, affine, match |
| M-G2 | E1 to E4 | success or disappointment with affine or convex: all four |
| M-G3, N-11 | not arrived, no valence | incomplete, no shape |
| M-G4 | (1⁶), c* 2 | affine, no match |
| N-9 | (3, 3, 3), c* 2 | affine, no match |
| N-6 | not first arrival | not-evaluated with a reason |
| N-10 | no valence; or a valence on E5 | refused |
| M-G5 | catalogue C | shared {completed}; success ⇒ affine fails at E2; affine ⇒ success fails at E3; incomplete ⇒ success valid and vacuous |

Independent oracle: for every catalogue of three different items over three attributes, and all pairs of attribute sets, validity is tested by its definition, and the larger-catalogue rule and Armstrong's rules are tested on the answers.
