# P01.count extension: mathematical derivations

**Status: Assignment 48 design proposal, written by Claude.** The statements are the source's. The derivations restate its proofs for the counts used here. The passages are in [`GOVERNING_PASSAGES.md`](GOVERNING_PASSAGES.md).

## 1. Domain

The unit chain `[N]` is defined for every integer `N ≥ 1` (05 Definition 1.1). The smallest input is 1. There is no largest one. 0, negative numbers, and values that are not integers have no unit chain and are invalid.

## 2. Ordered partitions: 2^(N − 1)

An ordered partition of `[N]` is chosen by its set of cuts, a subset of the `N − 1` positions 1 to `N − 1` (05 Bijection 2.1). Each position is cut or not cut, independently. So there are `2^(N − 1)`. For `N = 1` there is no position and one subset, the empty one: `2^0 = 1`.

Order matters: `(1, 3)` and `(3, 1)` are different. This is not the partition function `p(N)`.

## 3. Equal partitions: τ(N)

If every block has length `d`, then `d` divides `N`, and each divisor `d` gives exactly one such partition, with cuts `d, 2d, ...` below `N` (05 Bijection 3.1). So there are `τ(N)`, the number of positive divisors.

If `N` is the product of prime powers `p^a`, then `τ(N)` is the product of the numbers `a + 1` (03 Fact 1.2):

- `τ(4) = τ(2^2) = 3`
- `τ(6) = τ(2·3) = 2·2 = 4`
- `τ(12) = τ(2^2·3) = 3·2 = 6`

## 4. The number 1, primes, and composites

| Kind | Definition in the source | Equal partitions | Ordered partitions |
|---|---|---|---|
| 1 | Neither prime nor composite (03 Fact 3.1) | 1 | 1 |
| Prime | `N ≥ 2` and `τ(N) = 2` (03 Definition 2.1) | Exactly 2: one block, or `N` single units | `2^(N − 1)` |
| Composite | `τ(N) ≥ 3` | At least 3 | `2^(N − 1)` |

For `N = 1`, "one block" and "all single units" are the same partition, so the count is 1, not 2.

`P01.count` does not say whether `n` is prime. That classification belongs to PROJECT-06.

## 5. Table

Two enumerations were made for each `n` from 1 to 12: the ordered sums, built from the first part, and the cut sets, built one position at a time. They correspond one to one for every row. The equal partitions found by enumeration match the divisors, and their number matches the prime-power formula.

| n | Kind | Ordered partitions | Equal partitions | Block lengths | Native support now |
|---|---|---|---|---|---|
| 1 | unit | 1 | 1 | 1 | in the executable; proposed |
| 2 | prime | 2 | 2 | 1, 2 | no |
| 3 | prime | 4 | 2 | 1, 3 | no |
| 4 | composite | 8 | 3 | 1, 2, 4 | in the executable; proposed |
| 5 | prime | 16 | 2 | 1, 5 | no |
| 6 | composite | 32 | 4 | 1, 2, 3, 6 | **accepted** |
| 7 | prime | 64 | 2 | 1, 7 | no |
| 8 | composite | 128 | 4 | 1, 2, 4, 8 | no |
| 9 | composite | 256 | 3 | 1, 3, 9 | no |
| 10 | composite | 512 | 4 | 1, 2, 5, 10 | no |
| 11 | prime | 1,024 | 2 | 1, 11 | no |
| 12 | composite | 2,048 | 6 | 1, 2, 3, 4, 6, 12 | in the executable; proposed |

The rows without native support are correct mathematics. They are not proposed inputs.

## 6. Computational limits

The exchange format admits integers of at most 100 digits. `2^332` has 100 digits, and `2^333` has 101. So a count can be written for `n ≤ 333` only. This is a limit of the format, not of the mathematics. No count in this design comes near it.

## 7. Open mathematical questions

None. The passages settle every value used here.
