# PROJECT-03 pseudocode

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

The step names S1, S2, … are cited in `core.py`. "refuse" means malformed or unsupported input, exit 2. Every other outcome is an answer.

```
S1  M1:      width  = rational gcd(w_a, w_b, phi_a - phi_b)      # 02 Prop. 7
             offset = phi_a mod width
S2  PERIOD:  lcm = w_a * w_b / gcd(w_a, w_b)                     # not a shared line
S3  M2:      g = gcd(w_a, w_b);  d = (phi_b - phi_a) / g         # 02 Prop. 8
             d is not an integer -> NoCommonCycle(reason)
             A = w_a / g;  B = w_b / g                           # coprime
             i = d * inverse(A) mod B                            # 0 when B = 1
             base = (phi_a + i * w_a) mod lcm
             units = lcm / width of M1
S4  CHECKS:  m = w_a / w1;  n = w_b / w1
             width-product: always applicable
             m1-product, coprime-units, cycle-units: only when M2 exists, else no value
             cycle_start given -> is it on a? is it on b?        # P02.OP.INDEX
S5  UNION:   M2 does not exist, or the given start is not shared -> no union
             more than 10000 cuts -> refuse, unsupported size
             on [units]: cuts at multiples of m join cuts at multiples of n    # PROJECT-01
             uniform = all blocks equal
             start = the given start, else base
```
