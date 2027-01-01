# PROJECT-06 pseudocode

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

The step names S1, S2, … are cited in `core.py`. "refuse" means malformed or unsupported input, exit 2. Every other outcome is an answer.

```
S1  factorize(n):  n is not an exact integer, below 1, above 10^12 -> refuse
                   trial division by 2, 3, 5, 7, ... while p * p <= the rest
                   the rest above 1 is the last prime
S2  divisors:      all products p^k, 0 <= k <= e, increasing
                   more than 240 -> refuse, unsupported size
S3  coprime pairs: each whole p^e goes to the left or to the right
S4  square factors: for each d made of p^k with 2k <= e:
                   for each coprime pair (u, v) of n / d^2 : (d, u, v)
                   class: 1 unit; one prime with exponent 1 prime; else composite
                   B = 2^omega; squarefree = every exponent is 1
S5  pair(m, n):    coprime = gcd is 1; product = m * n
                   a cycle-count row with that value -> is (m, n) one of its coprime pairs?
```
