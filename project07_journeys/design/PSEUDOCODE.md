# PROJECT-07 pseudocode

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

The step names S1, S2, … are cited in `core.py`. "refuse" means malformed or unsupported input, exit 2. Every other outcome is an answer.

```
S1  path empty, goal empty or unknown, a state unknown, a pair that is no edge -> refuse
S2  first = first index with a goal state
      none          -> not-arrived
      first = last  -> main-journey
      else          -> not-first-arrival; prefix = states 0 .. first
S0  the supplied rows agree, else refuse:                     # D77-01
      group spans: end - start > 0 on both axes; time = a + w * column for one w > 0
                   and one a with 0 <= a < w; column - piece column is one number;
                   indices 0, 1, 2, ... in each row; one phase in each row;
                   groups of the same row do not overlap
      terminal:    the same w, a, and piece start; its status is the one that its
                   own times and indices say (valid, absent, not-at-finish,
                   off-grid, invalid-span, outside-piece); N1 = end - start
      curve:       only with a valid terminal; composition of N1;
                   knot j at column C_j and height j / J
      sources:     spans and terminal from one document; curve and knots from one
S3  phases: steps 1 .. first, or all steps when not arrived
      each has exactly one group, and no other step has one, else refuse
      (phase, start, end) = that group's row on Row 1
      a phase A step after a phase B step -> refuse
      a step that does not start where the one before it ended -> refuse
      a main journey without both phases  -> refuse
S4  episode, only for a main journey with a valid terminal:
      the last step ends at the finish, else refuse
      the curve's composition sums to N1 and the knots are its partial sums, else refuse
      terminal steps: level j at the absolute index finish + C_j
S5  n2, n3 = total length of the A and of the B steps
      skeleton = PROJECT-01 chain of (n2, n3, N1)
      otherwise the episode status says why there is none:
      not-arrived, journey-not-main, no-terminal-supplied, terminal-not-valid
```
