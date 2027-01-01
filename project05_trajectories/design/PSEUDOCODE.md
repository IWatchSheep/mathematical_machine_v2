# PROJECT-05 pseudocode

**Status: version 1.0.0, provisional. ChatGPT's technical acceptance and the Author's acceptance are open. Not published.** Written by Claude in the same assignment as the code. The Author allowed this order for Assignments 77 to 79. ChatGPT reviewed version 0.3.0 in Assignment 79. Version 1.0.0 has the same mathematics, and its review is still to come.

The step names S1, S2, … are cited in `core.py`. "refuse" means malformed or unsupported input, exit 2. Every other outcome is an answer.

```
S1  composition(parts): PROJECT-01 checks it; empty or a part below 1 -> refuse
S2  knots:       (0, 0, 0), then (j, c_1 + ... + c_j, j / J)
S3  polygon:     inside transition j the height is (j-1)/J + step / (c_j * J)
    staircase:   inside transition j the height is (j-1)/J, and j/J at its last column
                 both for k = 0 .. N1; more than 2000 columns -> refuse
S4  classify:    d_k = y_(k+1) - 2 y_k + y_(k-1)
                 all 0 -> affine; all >= 0 -> convex; all <= 0 -> concave; else mixed
S5  refine(f):   every c_j * f; classify both again; compare the classes
S6  census(n):   n above 16 -> refuse, unsupported size
                 every chain of PROJECT-01 on [n] -> class of its polygon; count
```
