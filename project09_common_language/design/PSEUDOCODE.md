# PROJECT-09 pseudocode

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

The step names S1, S2, … are cited in `core.py`. "refuse" means malformed or unsupported input, exit 2. Every other outcome is an answer.

```
S1  row1-columns:  the episode's skeleton chain, unit cols1
S2  arithmetic:    the chain of (n2, n3, N1), unit unit(n)
S3  story-steps:   the chain of (number of A steps, number of B steps), unit step
S4  boundary-union: the supplied union chain, unit cols1; absent when there is none
      for each: equals_row1 = the same n and cuts as S1
S5  witness for each two fixtures: same skeleton?
      differs_in   = those of the five skeleton properties, heights, story-steps,
                     and boundary-union (only when both are supplied) that differ
      not_compared = w1, durations, sound attributes, offsets, fit mode, states,
                     graph, goal, valence; and boundary-union when one is missing
S6  correspond(n): n above 16 -> refuse, unsupported size
      exactly one integer row, role terminal-count, value n, else refuse     # D77-03
      omega different primes divide n, so 2^omega <= n: judged by the size of n,
        before any power is made                                              # D78-01
      class, tau, omega, B, squarefree agree: B = 2^omega <= tau; squarefree iff B = tau;
        unit / prime / composite iff tau is 1 / 2 / more; n = 1 iff tau = 1
      factor pairs: a*b = n, symmetric, with 1, tau of them
      coprime pairs: exactly the factor pairs with gcd 1, B of them
      square-factor triples: d*d*u*v = n, gcd(u, v) = 1, symmetric, tau of them;
        squarefree iff every d = 1
      the census counts add up to the partitions
      counts from one document, census from one, arithmetic from one; all name a published source or none does
      P01 partitions            = compositions of n listed here
      P01 equal partitions      = P06 tau
      P05 affine census         = P06 tau
      number of P06 coprime pairs = 2^omega
      number of P06 factor pairs  = number of square-factor triples
      two different sides -> refuse: the supplied rows contradict a theorem
S7  losses(a, b): for each of the 15 properties
      differs   = the full values differ
      forgotten = differs and the two skeleton chains are equal
```

Before any step the episode's three counts must be the blocks of its chain, the composition must sum to N₁, and both phases must occur. The steps are 1, 2, 3, …, A before B, contiguous, as long as n₂ and n₃. A union has its own chain, and its flag says whether the blocks are equal. For `losses` the shape is the class of the composition, and the episode lies inside its Row 1. The rows of one fixture that one edge carries have one source document.

`holds` is a statement about the supplied rows. Rows written by hand can be false and still agree with each other. References do not change that, also when they are complete: this program never sees the documents they name. So `method` always ends with "compares the supplied rows, does not authenticate their sources" (D78-01). In the full machine the coordinator reads the published documents, and its report says so in the checks X.V1 to X.V3 of the three edges into `correspond`. Neither is a proof for other n.
