# PROJECT-01 n-specific rule and architecture containers

**Status: Assignment 19B design data.** These containers are reviewed design data. They are not a wrapper implementation. The accepted sorter is not edited. Symbolic `unit(n)` is G.1.3 notation. The accepted checker admits only concrete `unit(N)` with `N` a positive integer.

## Why the containers are n-specific

G.5.1 writes `unit(n)` on chain coordinates. A rule document that writes the literal `unit(n)` fails S.K2 and S.K6. Substituting one concrete `unit(6)` is valid for that declared `N` only. It is not a general rule for arbitrary `n`.

The frozen sorter copies the rule unit onto tagged records. It does not compare a row's `n` value with the integer inside `unit(N)`. A CountRequest with `n = 6` therefore sorts under the `n = 4` container. The wrapper pin check is required: every scalar `n` and every Chain `n` must equal the declared `N` of the selected container. Mixed `n` in one request is outside every n-specific container.

The core domain remains every integer `N ≥ 1`. The supported trusted-container scope of this design is a request whose unit-bearing values share one declared `N` for which an independently pinned container exists. The proposed adapter scope is the four-pin pilot below. That scope is distinct from a future general command-line program.

## Pinned containers

Each pair is canonical `machine-sorter.rules` `1.1.0` bytes. CHECK passed S.K1 through S.K11. GENERATE produced all ten bundles. Schema identity remains `project01.io` `1.0.0`. Rule-set table `Count` is F-2. Bundle name remains `CountResult`. Result field remains `counts`.

| Declared N | Rule set | Rules bytes | Rules SHA-256 | Architecture bytes | Architecture SHA-256 |
|---|---|---|---|---|---|
| 1 | `p01.n1` | 13929 | `4ed8728253e2d95d960529ff6ec9609eef6b6a10b4fa34c7314fa95b5622c0a5` | 13969 | `6311cb60b8ecfba1e202396ece63488d59e986d766d2847ef0890e704db8e4a0` |
| 4 | `p01.n4` | 13929 | `2b7ee82c12ffc1289688604322a89a351a590a1f0d282ee4a17fd5838d4e88f4` | 13969 | `178e905e1bc63ca574950f48d5a4ad62d483d98ffc3a83969c227896b66e163b` |
| 6 | `p01.n6` | 13929 | `6421f9f09db02abd8263fbbbea59bb6f154723a800bf65a2d80c72af75b081ee` | 13969 | `8106058f0463d4ee508afd5445529140019f4e4388bf6dbfe0a07679efefb1bb` |
| 12 | `p01.n12` | 13941 | `1873cb80940eb3e2cc09172bb66c32c2af65c6ff164a94df8bc1df5e0c1cb385` | 13981 | `ae2852ce4854f695b8c2aa1612cb7122fe078fb48efb43f2e12dc3ae93142226` |

The files are `data/p01.nN.rules.json` and `data/p01.nN.architecture.json`. Approval of a later artifact needs both trusted digests and a passing CHECK (F-17). Architecture review is F-5.

The first real coordinator invocation uses `p01.n6` with CountRequest `n = 6`.

Pin selection is trusted and explicit. The wrapper does not infer the trusted pin from a request-supplied rule digest. A composition-only request uses the declared `N` of the supplied pin after the composition sum is known.

## General CLI strategy

A later command-line program, if authorized, selects the independently pinned container whose declared `N` equals the request `n`. If no pin exists for that `N`, the invocation is unsupported trusted-container scope, exit 2, and the core is not called. Adding a pin for another `N` is a later reviewed design-data act. It is not a silent dimensionless re-labeling, and it is not a sorter change.

Under the four production pins, `n = 333` and `n = 334` are unpinned and therefore exit 2. A labeled test-only pin may later exercise the representability bound. That test-only pin is not a production pin.

A separately reviewed rule-language change could later admit symbolic `unit(n)`. That change is not proposed as an edit of the frozen sorter in this assignment.

## Future I-20

I-20 sends `CountResult(partitions, equal_partitions)` to P09 with precondition `n` equal (AR-20). The Count row `n` carries `unit(N)` of the verified equal `n`. `partitions` and `equal_partitions` are dimensionless. The consumer must not compare counts of different `N`. I-20 remains pending until PROJECT-09 exists.

## Tables, keys, and writers

| Table | Architecture id | Key |
|---|---|---|
| Chain | `P01.T.Chain` | `chain_id` |
| Composition | `P01.T.Composition` | `chain_id` |
| Block | `P01.T.Block` | (`chain_id`, `block_index`) |
| ChainProperties | `P01.T.ChainProperties` | `chain_id` |
| Count | `P01.T.CountResult` | `n` |
| ChainPair | `P01.T.ChainPair` | `pair_id` |
| Refinement | `P01.T.Refinement` | `pair_id` |
| JoinMeet | `P01.T.JoinMeet` | `pair_id` |
| EqualAbsence | `P01.T.EqualAbsence` | (`n`, `d`) |

`block_length` is present iff `is_equal` is true. Request writers are fixture. Result writers are invocation of P01 for that command. PROJECT-01 has no incoming DATA edge, so these containers declare no edge writer.

This four-pin pilot admits no nonempty SourceRef. SORT of a SourceRef-bearing document is not source verification.

Construction and CHECK/GENERATE/TAG/SORT evidence is `review/DESIGN_DATA_19A.txt`. The construction script is review-only: `review/construct_design_19a.py`. Assignment 19B does not change the container bytes.
