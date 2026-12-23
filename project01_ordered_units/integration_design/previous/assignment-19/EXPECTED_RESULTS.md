# PROJECT-01 integration expected results

**Status: fixed before any wrapper implementation.** These values come from a second construction. They are not outputs of `project01_ordered_units.core`. The construction script is review-only: `review/construct_expected_19.py`. It imports the accepted INFRA-01 codec to spell canonical documents. It does not import the core. A later wrapper is accepted only when it matches this file. This file is not revised to match a later program.

The frozen mathematical listings remain those of [`../design/EXPECTED_RESULTS.md`](../design/EXPECTED_RESULTS.md). This construction reproduced both digests.

## 1. Independent constructions

**Composition recurrence.** The compositions of 0 are the empty sequence, used only as the recurrence base. For `n ≥ 1`, the compositions are `(c)` followed by a composition of `n - c`, for each first part `c` from 1 through `n`.

**Cuts.** The cuts of a composition are the proper partial sums.

**Divisors.** For `d` from 1 through `n`, keep `d` when `n` divided by `d` leaves remainder 0.

**Counts.** `partitions(n) = 2^(n-1)` by doubling. `equal_partitions(n) = τ(n)` by the divisor count.

**Join and meet.** Union and intersection of cut sets, then sort.

The listing of compositions for `N = 1` through `8` has 255 lines and SHA-256 `de09f5f9341c9b138a5732d54b77bd9bfd24be93a122aa06d63c91855c4188ad`. The equal-partition listing has 20 lines and SHA-256 `f00a9f6de1db98852416d0b99c7c69802d3e9b5089ea31aac90f6ac57a633704`.

## 2. Counts for n = 1 through 8

| n | partitions | equal_partitions | divisors |
|---|---|---|---|
| 1 | 1 | 1 | 1 |
| 2 | 2 | 2 | 1, 2 |
| 3 | 4 | 2 | 1, 3 |
| 4 | 8 | 3 | 1, 2, 4 |
| 5 | 16 | 2 | 1, 5 |
| 6 | 32 | 4 | 1, 2, 3, 6 |
| 7 | 64 | 2 | 1, 7 |
| 8 | 128 | 4 | 1, 2, 4, 8 |

G.4.4 worked example 1 is the row `n = 6`. That is also the first real coordinator command `P01.count`. A later real publication of that request must match the CountResult witness below. A labeled fixture must not fill that slot.

## 3. Command cases

### count, n = 6

Request: `CountRequest.n = 6`.

Result row `Count`: `n = 6`, `partitions = 32`, `equal_partitions = 4`. Exit 0.

### count, n = 1

Result row `Count`: `n = 1`, `partitions = 1`, `equal_partitions = 1`. Exit 0.

### describe, N = 4, cuts {2}, chain_id `c.4.2`

| Table | Rows |
|---|---|
| Chain | `c.4.2`, n 4, cuts `[2]` |
| Block | (`c.4.2`, 0) start 0 length 2; (`c.4.2`, 1) start 2 length 2 |
| ChainProperties | block_count 2, is_equal true, block_length 2, composition `[2, 2]` |

### describe, composition (3, 1), chain_id `c.4.31`

Sum 4. Cuts `[3]`. Blocks: start 0 length 3; start 3 length 1. Properties: block_count 2, is_equal false, block_length absent, composition `[3, 1]`. Unequal is a successful result.

### equal-partitions, n = 6, d absent

Four chains, IDs `eq.6.1`, `eq.6.2`, `eq.6.3`, `eq.6.6`, sorted by `chain_id`. Cuts: `{1,2,3,4,5}`, `{2,4}`, `{3}`, empty. `absences` empty. Exit 0.

### equal-partitions, n = 4, d = 3

3 does not divide 4. Exit 0. Empty chains, blocks, and properties. One absence row: n 4, d 3, status `no-equal-partition`, reason `d does not divide n`. This is legitimate non-existence, not P01.E1.

### refine, N = 4

Chain `a.fine` cuts `[1, 2, 3]`. Chain `b.coarse` cuts `[2]`. Pair `p1`. `a_refines_b` true, `b_refines_a` false. Exit 0.

### join-meet, N = 12

Chain `k4` cuts `[4, 8]`. Chain `k3` cuts `[3, 6, 9]`. Pair `p12`, a = `k4`, b = `k3`.

| Object | chain_id | cuts | composition |
|---|---|---|---|
| input | `k3` | 3, 6, 9 | 3, 3, 3, 3 |
| input | `k4` | 4, 8 | 4, 4, 4 |
| join | `join.p12` | 3, 4, 6, 8, 9 | 3, 1, 2, 2, 1, 3 |
| meet | `meet.p12` | empty | 12 |

JoinMeet row: pair `p12`, join_id `join.p12`, meet_id `meet.p12`. The Boolean join is not equal. Exit 0.

M-A4 skeletons, `(1, 1)` on `[2]` and `(1, 1, 1, 1)` on `[4]`, remain PROJECT-02 acceptance values that use PROJECT-01 mathematics. They are not a `P01.count` publication.

## 4. Malformed input, exit 2

These are errors. They are not absence rows.

| Case | Kind |
|---|---|
| `count` with `n = 0` or `n` negative | P01.E1 |
| `count` with `n` written as `6.0` or `true` | P01.E2 |
| `count` with JSON `null` | P01.E2 |
| `describe` cuts `[0]` or `[4]` for n = 4 | P01.E1 |
| `describe` cuts `[1, 1]` | P01.E1 |
| `describe` compositions parts `[]` or a part 0 | P01.E1 |
| `describe` with both `chains` and `compositions` | P01.E1 |
| `equal-partitions` with `d = 0` | P01.E1, not absence |
| `refine` or `join-meet` pair of different n | P01.E1 |
| integer with 101 digits | P01.E2 |
| unknown command | exit 2 |

`d = 3` with `n = 4` is not in this table.

## 5. Canonical witnesses

Canonical bytes have no added newline. Request documents have no provenance. Result documents carry provenance producer `P01`, versions `1.0.0`, and input `input.json` hashed from the matching request witness.

| Witness | Bytes | SHA-256 |
|---|---|---|
| `count_n6.request.json` | 143 | `a57f3138a8b629f232350520482e23a793c7a1350c7801d9568e9c32160b3216` |
| `count_n6.result.json` | 430 | `edbde1c592ac6b8627cab8554b3ba9f4af3b4d869c22df03ec4a1fc88cc3411e` |
| `count_n1.request.json` | 143 | `d7b0dd48ab1f6fe8dd9245c63759c07363e212ba682a54a93616e62c4a10d96c` |
| `count_n1.result.json` | 429 | `d03a29184d385bc3c4c2c799a9d680057369bf3a551a345521a0854b060ad22c` |
| `describe_n4_cut2.request.json` | 204 | `ff559ce8a147956712c21d3a9e711712eac970446f2a1fa918b76ec973bffaa5` |
| `describe_n4_cut2.result.json` | 713 | `743b247126fbe4bd152b76f71cb991a54c34322a4b3d2ee4d5e8cff6e9053f21` |
| `describe_comp_31.request.json` | 214 | `6396c17b16cb87884b75050d4068d15d2ed7cc8a49a2d149fb352b2392708840` |
| `describe_comp_31.result.json` | 701 | `773d7e4947ed887487db68b558bef629fd5a731a8dae690338b696118763ce87` |
| `equal_n6.request.json` | 153 | `cd15fcb4a17d06ca44a44a722cb5769514b060e880a5bd868d2752c17267a96c` |
| `equal_n6.result.json` | 2005 | `449b99ecea8a9602fbc5745015922c2c27a9d38ac228fc8070bc673ee5222486` |
| `equal_n4_d3.request.json` | 159 | `b5fc6554fa675eadd59f6f4557631e96db1c2dfa889189fb198b55fbd8fed00f` |
| `equal_n4_d3.result.json` | 519 | `0a815db9dc7c09b8fc35603fd1b719f36b07de09d61bec04e1833703000e73c3` |
| `refine_n4.request.json` | 355 | `8b6ee48159dd1aa100d10e5b2f7934730a50136ebffb8a78891e2876b102ff37` |
| `refine_n4.result.json` | 452 | `3867a4d72d7aeeb5e211ffb51a4e8d9ce18235da182a5f1bb116befe2b8bea80` |
| `joinmeet_n12.request.json` | 342 | `a6201859ae7aaac47ae706d94c011c4f2c9a03994546864181596a53ea9c6ec7` |
| `joinmeet_n12.result.json` | 693 | `61b788b707eb6e1d38cafae6cc7e3881fff8769c0a62d14997f97efff3eace36` |

The witness files are in `review/witnesses_19/`. A reviewer recomputes the constructions and the digests. A mismatch stops acceptance until the disagreement is explained from the governing passages.

## 6. Coordinator expectations that are not yet runnable

T01 remains: ten positions `not-run`, `P01.count` reason `not-integrated`, `MachineStatus` `incomplete`. That fixture is not replaced.

A later real `P01.count` of the n = 6 request must publish the CountResult witness, or a later request whose independently constructed counts match that request's `n`. The full-machine report stays incomplete while other components are unavailable.

I-20 remains pending. Checkpoint A and §F.8 are not claimed.

## 7. Checks not run because this assignment is design only

Wrapper unit tests, command-line acceptance, executable acceptance, real subprocess invocation, and I-20 connection tests were not run. That absence is not a pass.
