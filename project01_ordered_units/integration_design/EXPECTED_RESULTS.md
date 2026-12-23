# PROJECT-01 integration expected results

**Status: Assignment 19B expected results, unchanged for Assignment 20 and Assignment 20A.** These values come from a second construction. They are not outputs of `project01_ordered_units.core` and they are not regenerated from wrapper output. The construction script is review-only: `review/construct_design_19a.py`. It imports the accepted INFRA-01 codec and INFRA-03 CHECK, GENERATE, TAG, and SORT. It does not import the core. The wrapper is accepted only when it matches this file. This file is not revised to match a later program.

The frozen mathematical listings remain those of [`../design/EXPECTED_RESULTS.md`](../design/EXPECTED_RESULTS.md). This construction reproduced both digests.

Assignment 19 witnesses, including result documents that contained `sources: []`, are preserved in [`previous/assignment-19/witnesses/`](previous/assignment-19/witnesses/). Assignment 19A design originals are preserved in [`previous/assignment-19a/`](previous/assignment-19a/). The revised identities below omit empty `sources`. Request bytes of the original eight cases are unchanged. Assignment 19B does not change any witness identity.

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

G.4.4 worked example 1 is the row `n = 6`. That is also the first real coordinator command `P01.count`, container `p01.n6`. A later real publication of that request must match the CountResult witness below. A labeled fixture must not fill that slot.

Independent digit lengths: `2^332` has 100 digits; `2^333` has 101 digits. Count `n = 333` is representable. Count `n = 334` would be exit 1 after preflight if a labeled test-only pin existed for that `n`. Under the four production pins, `n = 333` and `n = 334` are unsupported trusted-container scope, exit 2. Those huge core loops are not executed as probes.

## 3. Command cases

### count, n = 6

Request: `CountRequest.n = 6`. Container `p01.n6`.

Result row `Count`: `n = 6`, `partitions = 32`, `equal_partitions = 4`. Exit 0. Canonical result omits `sources`. `n` carries `unit(6)`. `partitions` and `equal_partitions` are dimensionless.

### count, n = 1

Result row `Count`: `n = 1`, `partitions = 1`, `equal_partitions = 1`. Exit 0. Container `p01.n1`.

### describe, N = 4, cuts {2}, chain_id `c.4.2`

| Table | Rows |
|---|---|
| Chain | `c.4.2`, n 4, cuts `[2]` |
| Block | (`c.4.2`, 0) start 0 length 2; (`c.4.2`, 1) start 2 length 2 |
| ChainProperties | block_count 2, is_equal true, block_length 2, composition `[2, 2]` |

### describe, composition (3, 1), chain_id `c.4.31`

Sum 4. The trusted pin is `p01.n4`. Cuts `[3]`. Blocks: start 0 length 3; start 3 length 1. Properties: block_count 2, is_equal false, block_length absent, composition `[3, 1]`. Unequal is a successful result.

### equal-partitions, n = 6, d absent

Four chains, IDs `eq.6.1`, `eq.6.2`, `eq.6.3`, `eq.6.6`, sorted by `chain_id`. Cuts: `{1,2,3,4,5}`, `{2,4}`, `{3}`, empty. `absences` empty. Exit 0.

### equal-partitions, n = 4, d = 3

3 does not divide 4. Exit 0. Empty chains, blocks, and properties. One absence row: n 4, d 3, status `no-equal-partition`, reason `d does not divide n`. This is legitimate non-existence, not P01.E1. The remainder 4 modulo 3 is 1, so materialization is not required. The accepted core still determines the absence.

### equal-partitions, n = 12, d = 1, preflight only

12 divides, and `12/1 - 1 = 11` cuts. The derived ID `eq.12.1` has length 7. Both checks pass before `equal_partition` would be called. This is a design predicate. It is not a new witness.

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

JoinMeet row: pair `p12`, join_id `join.p12`, meet_id `meet.p12`. Result chains are sorted by `chain_id`: `join.p12`, `k3`, `k4`, `meet.p12`. The Boolean join is not equal. Exit 0.

### join-meet with fixture SourceRefs, structural only

`joinmeet_n12_src` carries fixture SourceRefs for `k3` and `k4`. The digest is sixty-four `b` characters, a placeholder. No source fixture bytes are pinned. TAG/SORT accepted that pair. Changing the digest to sixty-four zeroes and the original key to `not-in-request` is still SORT-accepted. That is expected sorter behavior, not source authentication.

Under the Assignment 19B no-source pilot, a later library wrapper refuses this request as unsupported nonempty SourceRefs, exit 2. The witness remains structural SORT evidence. It is not a wrapper success. Mathematical join and meet rows of the result remain the same as `joinmeet_n12`.

M-A4 skeletons, `(1, 1)` on `[2]` and `(1, 1, 1, 1)` on `[4]`, remain PROJECT-02 acceptance values that use PROJECT-01 mathematics. They are not a `P01.count` publication.

## 4. Malformed input, exit 2

These are errors. They are not absence rows.

| Case | Kind |
|---|---|
| `count` with `n = 0` or `n` negative | P01.E1, `fault("type-constraint", "/payload/n", message="n must be positive")` |
| `count` with `n` written as `6.0` or `true` | P01.E2 |
| `count` with JSON `null` | P01.E2 |
| `describe` cuts `[0]` or `[4]` for n = 4 | P01.E1 |
| `describe` cuts `[1, 1]` | P01.E1 |
| `describe` compositions parts `[]` or a part 0 | P01.E1 |
| `describe` with both `chains` and `compositions`, including a present empty list | P01.E1 |
| `equal-partitions` with `d = 0` | P01.E1, not absence |
| `refine` or `join-meet` pair of different n | P01.E1 |
| integer with 101 digits | P01.E2 |
| unknown command | exit 2 |
| derived `join.` ID of length 69 | exit 2, not truncated |
| `eq.` ID of length 105 | exit 2, not truncated |
| mixed n in one describe request | exit 2, unsupported trusted-container scope |
| `n = 333` or `n = 334` under the four production pins | exit 2, unsupported trusted-container scope |
| nonempty SourceRef, including `joinmeet_n12_src` | exit 2, no-source pilot |
| upstream SourceRef on a P01 request | exit 2 |
| substituted source digest or missing original key | exit 2 under the no-source pilot; SORT alone still accepts |

`d = 3` with `n = 4` is not in this table.

Malformed argv, including four tokens after the executable, exits 1 and writes nothing trusted. The accepted runner supplies five tokens after the executable.

A later library wrapper returns the rejection. It does not write files.

## 5. Resource and representability, exit 1

These cases apply only when `n` is a supported pinned `n`. An unpinned `n` is exit 2 before resource use.

| Case | Outcome |
|---|---|
| count `n = 334` with a labeled test-only pin | exit 1, no core call, not absence |
| equal-partitions `d` absent and `n > 333` with a labeled test-only pin | exit 1 |
| equal-partitions divisor with `n/d - 1 > 10000` | exit 1, `equal_partition` not called |
| result document over 1,048,576 bytes, including later nonempty sources | exit 1 |
| encode digit-size Rejection or RegistryFault | exit 1 |
| failed CHECK or pin digest | exit 1 |
| later CLI failure writing the error document or CSV | exit 1, not claimed as exit 2 |

A positive nondivisor with a large admitted `n` remains EqualAbsence, exit 0, when the sparse result fits the byte limit.

## 6. Canonical witnesses

Canonical bytes have no added newline. Request documents have no provenance. Result documents carry provenance producer `P01`, versions `1.0.0`, and input `input.json` hashed from the matching request witness. Empty `sources` are omitted. Assignment 19B does not change these identities.

| Witness | Bytes | SHA-256 |
|---|---|---|
| `count_n6.request.json` | 143 | `a57f3138a8b629f232350520482e23a793c7a1350c7801d9568e9c32160b3216` |
| `count_n6.result.json` | 417 | `36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590` |
| `count_n1.request.json` | 143 | `d7b0dd48ab1f6fe8dd9245c63759c07363e212ba682a54a93616e62c4a10d96c` |
| `count_n1.result.json` | 416 | `79253de753e6d49663568fdd1ca6375997c9a609c8bfe2259ab3a8a9b4cf9460` |
| `describe_n4_cut2.request.json` | 204 | `ff559ce8a147956712c21d3a9e711712eac970446f2a1fa918b76ec973bffaa5` |
| `describe_n4_cut2.result.json` | 700 | `ec14ee9bcf3081030839c23a3c079387a4822a08c94f250a35f8af5ca879089b` |
| `describe_comp_31.request.json` | 214 | `6396c17b16cb87884b75050d4068d15d2ed7cc8a49a2d149fb352b2392708840` |
| `describe_comp_31.result.json` | 688 | `a8a63a23a9194dbf0f9f6661c7032a7add055293975edfd68a816e8c33f35ac4` |
| `equal_n6.request.json` | 153 | `cd15fcb4a17d06ca44a44a722cb5769514b060e880a5bd868d2752c17267a96c` |
| `equal_n6.result.json` | 1992 | `5322c239c3269cb0cbdee7b3ce043fc13dbbd60b5525fd62fa01242572a450a7` |
| `equal_n4_d3.request.json` | 159 | `b5fc6554fa675eadd59f6f4557631e96db1c2dfa889189fb198b55fbd8fed00f` |
| `equal_n4_d3.result.json` | 506 | `4bdd3430068bc2433be2103be9ae75d89347ade154f1e771f041e9554fcd6417` |
| `refine_n4.request.json` | 355 | `8b6ee48159dd1aa100d10e5b2f7934730a50136ebffb8a78891e2876b102ff37` |
| `refine_n4.result.json` | 439 | `7ea6b17b18430032e7e4575f1e76d05c242b3079545eabbf272eef7a4b76ce77` |
| `joinmeet_n12.request.json` | 342 | `a6201859ae7aaac47ae706d94c011c4f2c9a03994546864181596a53ea9c6ec7` |
| `joinmeet_n12.result.json` | 680 | `ef8284ecd0ced9f599a9e0f7ae7397ca34f810c3751ed8611848bb9bbcf73e9e` |
| `joinmeet_n12_src.request.json` | 1040 | `08503bf9cc280339a80a909b30d885bb41f13f7b55c5bc5051a1861629c76b15` |
| `joinmeet_n12_src.result.json` | 2790 | `bca9f92686097cab6d4849f0b82b3c30919531da7660f2526bb12be94a64f860` |

`IDENTITIES.json` SHA-256 remains `2fc609a6601b844a88b1c5342e29f34223fddb7e0f0438a247770ce8ce39d0fd`.

TAG/SORT of all ten bundles for the eight original cases, and of the SourceRef pair as a structural specimen, is recorded in `review/DESIGN_DATA_19A.txt`. STORE normalization of each local result passed after empty `sources` were omitted. Offering `sources: []` is `normalization-mismatch`. Empty invocation `run_id` is refused. Two nonempty normalization markers yield identical payload bytes.

The witness files are in `witnesses/` and `review/witnesses_19a/`. A reviewer recomputes the constructions and the digests. A mismatch stops acceptance until the disagreement is explained from the governing passages.

## 7. Normalization context

The library local marker is `ffffffffffffffffffffffffffffffff`. It is not a runner `run_id`. A later CLI uses the work-directory basename, which the runner chooses as 32 lowercase hex digits. STORE uses the coordinator sealed invocation. The local marker is never recorded as a real invocation identity.

## 8. Coordinator expectations that are not yet runnable

T01 remains: ten positions `not-run`, `P01.count` reason `not-integrated`, `MachineStatus` `incomplete`. That fixture is not replaced.

A later real `P01.count` of the n = 6 request must publish the CountResult witness. The full-machine report stays incomplete while other components are unavailable.

I-20 remains pending. Checkpoint A and §F.8 are not claimed.

## 9. Checks not run because this assignment is design only

Wrapper unit tests, command-line acceptance, executable acceptance, real subprocess invocation, and I-20 connection tests were not run. That absence is not a pass. CHECK, GENERATE, TAG, and SORT of the design-data witnesses were run. That is not wrapper acceptance.
