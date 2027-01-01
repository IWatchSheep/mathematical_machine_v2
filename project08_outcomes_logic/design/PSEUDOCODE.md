# PROJECT-08 pseudocode

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

The step names S1, S2, … are cited in `core.py`. "refuse" means malformed or unsupported input, exit 2. Every other outcome is an answer.

```
S1  outcome(status, c, valence, c*):
      not a main journey and a valence given       -> refuse      # N-10
      c* given without a terminal curve            -> refuse      # P08.E1
      not-first-arrival -> not-evaluated, with the reason
      not-arrived       -> incomplete
      no valence        -> refuse: it is never inferred           # N-10
S2    outcome = the valence; shape = the polygon class supplied by PROJECT-05
      training match = every c_j equals c*; no value when c* is absent
S3  catalogue: for every item and every complementary pair:
      both or neither attribute -> refuse                          # 05a P5
S4    shared = attributes of every item
      implication X => Y: having = items with all of X
                          failing = those without all of Y
                          valid = failing is empty; vacuous = having is empty
                          counterexample = the first failing item
```

Before S1, the supplied rows must agree (D77-02), else refuse:

```
S0  (journey status, episode status) is one of
      main-journey: produced, terminal-not-valid, no-terminal-supplied
      not-first-arrival: journey-not-main;   not-arrived: not-arrived
    first arrival: absent / = last / < last, as the status says; a main journey has >= 2 steps
    an episode row exactly when "produced"; its journey is the journey; one N1
    curve and shape: both or none; both when there is an episode
    class = affine when all c_j are equal, convex when none is greater than the one
            before, concave when none is smaller, else mixed             # 02a K6
    the valuation names the supplied episode, or "episode" when there is none
    journey and episode from one document; curve and shape from one document and curve
```

P08.V5 sees the rows and the references of this request. That the episode was built on exactly this curve is visible only with the producer's own sources, so PROJECT-10 checks it in the lineage of I-10 and I-11. A terminal curve without an episode is allowed (§G.5.8); it is checked, and no outcome is read from it.
