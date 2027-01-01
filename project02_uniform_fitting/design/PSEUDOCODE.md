# PROJECT-02 pseudocode

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

The step names S1, S2, … are cited in `core.py`. "refuse" means malformed or unsupported input, exit 2. Every other outcome is an answer.

```
S1  boundaries(row, mode):                       # P02.OP.BOUNDARIES; 02 Def. 7
      mode is not G or S            -> refuse    # E-5: no default
      source = group spans if mode is G, else all sounds
      return the distinct starts and ends of source, increasing

S2  fit(points):                                 # P02.OP.FIT; 02 Prop. 2
      a point is not exact          -> refuse    # unsupported, not impossible
      points are not increasing     -> refuse    # P02.E2
      fewer than 2 points           -> Unconstrained(points, reason)
S3    gaps  = differences of neighbours
      width = rational gcd of the gaps           # Cor. 2.1: the coarsest
      lattice = (points[0] mod width, width)     # E-3
      return lattice, the index of each point, gaps, gap / width

      index_of(t):                               # P02.OP.INDEX; U1
        q = (t - offset) / width
        return q when its denominator is 1, else OffGrid(t)      # never rounded

S4  skeleton(row):                               # P02.OP.SKELETON; R2-3
      lattice = fit(boundaries(row, G))
      reached = index of the first span start
      for each span in order:
        start, end = its indices
        if start > reached: add a gap block of start - reached
        add a group block of end - start
        reached = end
      return the block lengths as a PROJECT-01 chain, and the blocks
```

A `RowData` refuses an empty row, an empty group, a sound whose end is not after its start, and overlapping groups before any step runs (P02.E1).
