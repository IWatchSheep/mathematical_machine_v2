# P01.count extension: governing passages

**Status: Assignment 48 citation record.** The source is the original README, 541,060 bytes, SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. Line numbers are positions in that file. Text inside a block is the source. A note after a block is not part of the quotation.

## G.1 scalar kinds, line 831

```
| `POS` | JSON integer ≥ 1 | `int` | |
```

**Note.** `n` is a positive integer. There is no upper limit in this row.

## G.4.4 worked example 1, job `count`, lines 1424–1433

```
**Worked example 1: PROJECT-01, job `count`** (operation P01.OP.COUNT)

| Section | Owner | Role | Writers | Instance |
|---|---|---|---|---|
| `project01.io` / CountRequest | P01 | input | fixture, I-xx (none planned) | the fixture document's SHA |
| `project01.io` / CountResult | P01 | output | [P01] | run r1 |

1. The tagged input is one **scalar** record `CountRequest.n` = 6, writer fixture. The sorter checks that the writer is allowed, sorts it into the input section, and verifies it complete.
2. P01 runs P01.OP.COUNT.
3. It returns the result record CountResult {n=6}: partitions = 32, equal_partitions = 4, written by P01 run r1.
```

**Note.** n = 6 is the example. The passage does not restrict the operation to 6.

## G.5.1 command `count`, line 1624

```
| `count` | `n` POS | `counts`: CountResult | OP.COUNT |
```

## G.5.1 table CountResult, line 1633

```
- `P01.T.CountResult`: `n` POS PK · `partitions` POS (= 2^(n−1)) · `equal_partitions` POS (= τ(n)).
```

## G.5.1 operation OP.COUNT, line 1648

```
| OP.COUNT | 2^(n−1); τ(n) | `count_partitions`, `count_equal_partitions` |
```

## G.5.1 check P01.V8, line 1661

```
| P01.V8 | **count:** `partitions` = the number of enumerated cut sets; `equal_partitions` = the number of divisors (exhaustive oracles; accepted tests for n ≤ 8) |
```

**Note.** The bound n ≤ 8 describes the exhaustive tests. It is not a limit of the input domain. n = 12 is outside it, so this package supplies its own enumeration for 12.

## G.6 edge I-20, line 2146

```
| **I-20** | P01 CountResult(partitions, equal_partitions) | P09 `CorrespondRequest.counts` | `counts` | n equal (AR-20) |
```

**Note.** The consumer is PROJECT-09. The edge stays pending.

## 06 §8, primes, line 2735

```
| $N$ prime ⟺ exactly two of each of the above | **Equivalence** |
```

**Note.** The rows above it count cut sets, equal partitions, and affine endings. "Exactly two" applies to the equal partitions and affine endings. A prime N has 2^(N − 1) ordered partitions, as the first row says.

## 03 Definition 1.1 and Fact 1.2, divisors, lines 3671–3673

```
**Definition 1.1.** For positive integers $a$ and $n$, **$a$ divides $n$** ($a\mid n$) if $n=ab$ for some positive integer $b$. The **divisor set** is $D(n)=\{a: a\mid n\}$, and the **divisor count** is $\tau(n)=|D(n)|$.

**Fact 1.2.** $\tau$ is **multiplicative**: $\tau(mn)=\tau(m)\tau(n)$ when $\gcd(m,n)=1$. If $n=\prod p^{a_p}$, then $\tau(n)=\prod(a_p+1)$.
```

## 03 Definition 2.1, prime and composite, line 3682

```
**Definition 2.1.** An integer $N\ge2$ is **prime** if $\tau(N)=2$, so $D(N)=\{1,N\}$. It is **composite** if $\tau(N)\ge3$.
```

## 03 Fact 3.1, the number 1, line 3692

```
**Fact 3.1.** $1$ is neither prime nor composite. $D(1)=\{1\}$, $\tau(1)=1$, and $1$ divides every integer. Excluding $1$ from the primes is what makes the factorization in Fact 2.2 unique.
```

## 05 Definition 1.1, unit chain, line 4315

```
**Definition 1.1.** For $N\ge1$, the **unit chain** $[N]$ is the sequence of units $1,2,\dots,N$ in order. It has $N-1$ **internal cut positions** $\{1,\dots,N-1\}$, where cut $k$ lies between units $k$ and $k+1$. A **segmented chain** is a pair $(N,K)$ with $K\subseteq\{1,\dots,N-1\}$.
```

**Note.** The domain is N ≥ 1.

## 05 Bijection 2.1, ordered partitions, lines 4329–4335

```
**Bijection 2.1.** The following three sets are in bijection:
- segmented chains $(N,K)$;
- **compositions** of $N$, meaning sequences of positive integers summing to $N$;
- subsets of $\{1,\dots,N-1\}$.

There are $2^{N-1}$ of each.
*Proof.* A composition $(c_1,\dots,c_J)$ corresponds to the cut set $K=\{c_1,\ c_1+c_2,\ \dots,\ c_1+\cdots+c_{J-1}\}$. The block lengths are recovered as the differences of consecutive cuts. ∎
```

## 05 Bijection 3.1, equal partitions, line 4343

```
**Bijection 3.1.** Equal partitions of $[N]$ correspond to the divisors $d$ of $N$, where $d$ is the block length and the cut set is $K_d=\{d,2d,\dots\}\cap\{1,\dots,N-1\}$. There are $\tau(N)$ of them. *(03 Prop. 4.1; 04a M7.)*
```

The execution, manifest, store, and report passages that govern the accepted n = 6 binding are quoted in [`../p01_binding_design/GOVERNING_PASSAGES.md`](../p01_binding_design/GOVERNING_PASSAGES.md). They apply here unchanged.
