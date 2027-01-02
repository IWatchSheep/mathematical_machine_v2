# Amendment AM-80-01, decided on 2027-01-01

**Status: approved by the Author.** The Author wrote: "i approve of Assignment 81 and Way A". Way A is this amendment, as Claude proposed it in [`RELEASE_80.md`](RELEASE_80.md) section 6 and ChatGPT recommended it in its review of Assignment 80.

> For version 1.0.0 of PROJECT-02 to PROJECT-10 only, the components may be accepted and published together in one step, each with its own completion record and its own decision. After that publication, checkpoints A, B, C, D, E, and F are run in this order on the published programs, each with every earlier suite and its negative examples, and each goes to independent review. A checkpoint that fails stops all later ones until the failure is understood under §F.7. The records say that the components were built and published together and not one after the other. No mathematical or verification criterion changes, and §F.8 is complete only after F.

It changes rule 1 of README §F.6 for this version, and nothing else. It accepts no component and authorizes no publication and no launch. The README is not changed.

## Open: one review for A to F

ChatGPT proposes a clarification: the records of A to F may be collected in order, each only after the one before has passed, and then go to **one** independent review together. A material failure stops the sequence at once. The Author's message does not name this clarification, so it is **not** taken as approved. Without it, each checkpoint goes to review on its own, as the text above says.
