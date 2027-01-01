# P01.describe integration: mathematics

**Status: Assignment 61, proposed. Written by Claude, 2026-12-28.** The passages are quoted in [`GOVERNING_PASSAGES.md`](GOVERNING_PASSAGES.md). There is no unresolved mathematical question. A passing check is not a proof.

## 1. Definitions

For `N ≥ 1`, the unit chain `[N]` has `N − 1` internal cut positions `1, …, N − 1` (05 Definition 1.1). A segmented chain is `(N, K)` with `K` a subset of these positions. A composition of `N` is a sequence of positive integers with sum `N`.

**From cuts to composition.** Write `K = {k₁ < … < k_m}`, and set `k₀ = 0`, `k_{m+1} = N`. The block lengths are `c_j = k_j − k_{j−1}` for `j = 1, …, m + 1` (OP.DESCRIBE).

**From composition to cuts.** `N = c₁ + … + c_J`, and `K` holds the partial sums `c₁, c₁ + c₂, …, c₁ + … + c_{J−1}`. The last sum is `N`. It is not a cut.

## 2. Why the round trips are identities (P01.V3)

- **Cuts to composition to cuts.** The partial sums of the differences telescope: `c₁ + … + c_j = k_j − k₀ = k_j`. Leaving out the last sum `N` returns `K`.
- **Composition to cuts to composition.** The difference of two consecutive partial sums is the part between them. So every part returns, in order.

This is Bijection 2.1. The order of a composition matters: (3, 1) has cuts `{3}`, and (1, 3) has cuts `{1}`.

## 3. The checks V1, V2, and V4

- **V1.** `0 = k₀ < k₁ < … < N`, so every difference is at least 1. The differences telescope to `N`.
- **V2.** Block `j` starts at the sum of the earlier lengths. The first start is 0, and each next start is the start plus the length before it.
- **V4.** If all lengths equal `d` and there are `b` blocks, then `b · d = N`, so `d` divides `N`. If the lengths are not all equal, no single block length exists, so the field is absent. This is a property of the partition and not an error.

## 4. All segmented chains for N = 4

There are `2³ = 8`. The divisors of 4 are 1, 2, and 4, so three are equal (Bijection 3.1). This agrees with the accepted count for `n = 4`: 8 and 3.

| Cuts | Composition | Starts | Equal | Block length |
|---|---|---|---|---|
| `{}` | (4) | 0 | yes | 4 |
| `{1}` | (1, 3) | 0, 1 | no | none |
| **`{2}`** | **(2, 2)** | **0, 2** | **yes** | **2** |
| **`{3}`** | **(3, 1)** | **0, 3** | **no** | **none** |
| `{1, 2}` | (1, 1, 2) | 0, 1, 2 | no | none |
| `{1, 3}` | (1, 2, 1) | 0, 1, 3 | no | none |
| `{2, 3}` | (2, 1, 1) | 0, 2, 3 | no | none |
| `{1, 2, 3}` | (1, 1, 1, 1) | 0, 1, 2, 3 | yes | 1 |

The two bold rows are the cases of this design.

## 5. The two cases by hand

**`describe_n4_cut2`.** `n = 4`, `K = {2}`. The marks are 0, 2, 4. The lengths are `2 − 0 = 2` and `4 − 2 = 2`. The starts are 0 and 2. Both lengths are 2, so it is equal with block length 2, and 2 divides 4. Back: the partial sums of (2, 2) are 2 and 4, so `K = {2}`.

**`describe_comp_31`.** The parts are 3 and 1, so `n = 3 + 1 = 4`. The partial sums are 3 and 4, so `K = {3}`. The marks are 0, 3, 4. The lengths are 3 and 1, and the starts are 0 and 3. The lengths differ, so it is unequal and has no block length. Back: `K = {3}` gives (3, 1).

## 6. Malformed input is something else

These are P01.E1 or E2 errors and not answers: `n < 1`; a cut below 1 or above `n − 1`; a repeated or falling cut; no part; a part below 1; a Boolean, fraction, or text in place of an integer. An unequal partition is none of these.

## 7. How the values were established

`review/derive_describe_61.py` uses sections 1 and 3 only. It imports no project module and reads no witness. For every `N` from 1 to 8 it lists the cut sets, and lists the compositions separately by recursion. It confirmed the counts, both round trips, and V1, V2, and V4 on all of them, and it refused 20 malformed inputs. It then built the request and result bytes of the two cases.

Only after that were the bytes compared with the accepted PROJECT-01 witnesses, and with the accepted Python core and wrapper. All were equal. That comparison did not define any value. Claude had already seen the witnesses while studying the repository, so the independence is in the calculation and not in Claude's knowledge. ChatGPT's own derivation is still needed.
