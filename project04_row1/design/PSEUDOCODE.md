# PROJECT-04 pseudocode

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

The step names S1, S2, … are cited in `core.py`. "refuse" means malformed or unsupported input, exit 2. Every other outcome is an answer.

```
S1  lattice and piece:
      start_abs = index of the piece start; end_abs = index of the piece end
      either is off the lattice          -> refuse                   # E-6
      count = end_abs - start_abs; above 5000 -> refuse, unsupported size
S2  finish:
      given -> that time
      else exactly one phase-B row       -> the end of its last group   # A4, AR-4
      else                               -> refuse
      finish_abs = its index; off the lattice -> refuse              # P04.V4
S3  for each row, for both kinds (group, sound), for each boundary time t:
      t outside the piece                -> refuse                   # E1
      required = the kind belongs to the fit mode
      index = index of t
      required and off the lattice       -> refuse                   # P04.V2
      record t unchanged, required, and the index or "non-aligned"
S4  for each group: its span, absolute and piece indices             # I-06
      piece index = absolute index - start_abs                       # AR-14
S5  terminal, the first that applies:
      no end given                       -> absent
      start given and not the finish     -> not-at-finish
      start or end off the lattice       -> off-grid
      end not after start                -> invalid-span
      start before or end after the piece -> outside-piece
      else valid, N1 = end index - start index
```
