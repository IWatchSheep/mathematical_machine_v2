# PROJECT-02 interface

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Interface version 1.0.0, schema `project02.io` 1.0.0.

## Python

`from project02_uniform_fitting import …`: `FitMode`, `Interval`, `RowData`, `Lattice`, `OffGrid`, `Fitted`, `Unconstrained`, `Skeleton`, `SkeletonBlock`, `UnsupportedInput`, `rational_gcd`, `lattice_through`, `boundaries(row, mode)`, `fit(points)`, `skeleton(row)`.

The functions take `int` and `fractions.Fraction`. `ValueError` and `TypeError` report malformed arguments. A mathematical absence is a returned value.

## Program

    project02 <command> --input <dir>/input.json --output <dir>/output.json.partial

The working directory is `<dir>`, and its name is the 32-hex run identifier. From source: `python -m project02_uniform_fitting.cli`.

| Exit | Meaning | Files written |
|---|---|---|
| 0 | the answer, also when it says that something does not exist | `output.json.partial` |
| 2 | malformed or unsupported input | `output.json.partial` with the error report, `problems.csv` |
| 1 | a wrong call, or a defect of the program | nothing, or an error report |

An answer is published only after every check P02.V passed on its own rows. The program reads and writes canonical documents of the accepted exchange, at most 1 MiB.

## Commands

| Command | Request | Result |
|---|---|---|
| `fit-rows` | `FitRowsRequest` | `FitRowsResult` |
| `fit-set` | `FitSetRequest` | `FitSetResult` |
| `skeleton` | `SkeletonRequest` | `SkeletonResult` |

### `FitRowsRequest`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `rows` | `Row` | R | 1.. |
| `sounds` | `Sound` | R | 1.. |
| `modes` | LIST⟨ID⟩ | R |  |

### `FitRowsResult`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `rows` | `Row` | R | 1.. |
| `sounds` | `Sound` | R | 1.. |
| `groups` | `Group` | R | 1.. |
| `boundaries` | `Boundary` | R | 2.. |
| `fits` | `Fit` | R | 1.. |
| `lattices` | `Lattice` | R | 1.. |
| `memberships` | `Membership` | R | 2.. |
| `gaps` | `Gap` | R | 1.. |

### `FitSetRequest`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `sets` | `BoundarySet` | R | 1.. |

### `FitSetResult`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `fits` | `Fit` | R | 1.. |
| `boundaries` | `Boundary` | R | 0.. |
| `lattices` | `Lattice` | R | 0.. |
| `memberships` | `Membership` | R | 0.. |
| `gaps` | `Gap` | R | 0.. |

### `SkeletonRequest`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `rows` | `Row` | R | 1.. |
| `sounds` | `Sound` | R | 1.. |

### `SkeletonResult`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `skeletons` | `GroupSkeleton` | R | 1.. |
| `chains` | `Chain` | R | 1.. |
| `blocks` | `SkeletonBlock` | R | 1.. |

Every bundle may also carry `sources`, the source references of README §G.1.4.

## Tables

R required, O optional, C conditional, PK part of the key. `—` is dimensionless.

### `Row` — P02.T.Row

one row = one temporary row.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `row_id` | ID | — | R PK |  |
| `phase` | ENUM(A, B) | — | R |  |

### `Sound` — P02.T.Sound

one row = one sound of one group of one row.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `row_id` | ID | — | R PK |  |
| `group_index` | NAT | — | R PK |  |
| `sound_index` | NAT | — | R PK |  |
| `start` | TIME | u | R |  |
| `end` | TIME | u | R |  |
| `attribute` | TEXT | — | O |  |

### `BoundarySet` — P02.T.BoundarySet

one row = one directly given boundary set.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `set_id` | ID | — | R PK |  |
| `mode` | ENUM(G, S, given) | — | R |  |
| `points` | LIST⟨TIME⟩ | u | R |  |

### `Group` — P02.T.Group

one row = one group with its span.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `row_id` | ID | — | R PK |  |
| `group_index` | NAT | — | R PK |  |
| `span_start` | TIME | u | R |  |
| `span_end` | TIME | u | R |  |

### `Boundary` — P02.T.Boundary

one row = one point of one boundary set.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `set_id` | ID | — | R PK |  |
| `boundary_index` | NAT | — | R PK |  |
| `t` | TIME | u | R |  |

### `Fit` — P02.T.Fit

one row = the answer for one boundary set.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `set_id` | ID | — | R PK |  |
| `row_id` | ID | — | O |  |
| `mode` | ENUM(G, S, given) | — | R |  |
| `status` | ENUM(fitted, unconstrained) | — | R |  |
| `lattice_id` | ID | — | C |  |
| `reason` | TEXT | — | C |  |

### `Lattice` — P02.T.Lattice

one row = one uniform column lattice.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `lattice_id` | ID | — | R PK |  |
| `width` | RAT | u | R | nonneg, nonzero |
| `offset` | RAT | u | R | nonneg |

### `Membership` — P02.T.Membership

one row = one boundary point as a native index.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `set_id` | ID | — | R PK |  |
| `boundary_index` | NAT | — | R PK |  |
| `native_index` | INT | nat(L) | R |  |

### `Gap` — P02.T.Gap

one row = one gap between consecutive boundary points.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `set_id` | ID | — | R PK |  |
| `gap_index` | NAT | — | R PK |  |
| `gap` | RAT | u | R | nonneg, nonzero |
| `multiple` | POS | cols(L) | R |  |

### `GroupSkeleton` — P02.T.GroupSkeleton

one row = the skeleton of one row.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `row_id` | ID | — | R PK |  |
| `chain_id` | ID | — | R |  |

### `Chain` — P01.T.Chain

one row = one segmented chain.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `chain_id` | ID | — | R PK |  |
| `n` | POS | cols(L) | R |  |
| `cuts` | LIST⟨NAT⟩ | cols(L) | R | strictly-increasing |

### `SkeletonBlock` — P02.T.SkeletonBlock

one row = one block of one skeleton, in time order.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `row_id` | ID | — | R PK |  |
| `block_index` | NAT | — | R PK |  |
| `kind` | ENUM(group, gap) | — | R |  |
| `group_index` | NAT | — | C |  |
| `length` | POS | cols(L) | R |  |

## References and conditions

- `Sound` (row_id) → `Row`
- `Group` (row_id) → `Row`
- `Boundary` (set_id) → `Fit`
- `Fit` (row_id) → `Row`, optional
- `Fit` (lattice_id) → `Lattice`, optional
- `Membership` (set_id, boundary_index) → `Boundary`
- `Gap` (set_id) → `Fit`
- `GroupSkeleton` (chain_id) → `Chain`
- `SkeletonBlock` (row_id) → `GroupSkeleton`
- `Fit.lattice_id` is present exactly when `status` is fitted
- `Fit.reason` is present exactly when `status` is unconstrained
- `SkeletonBlock.group_index` is present exactly when `kind` is group
- `Lattice`: offset < width
- `Sound`: start < end
- `Group`: span_start < span_end

## Limits and names

Identifiers of at most 64 characters, because `<row_id>.<mode>` is one. A document has at most 1 MiB.

- `<row_id>.<mode>` names a fit and its lattice; `<row_id>.skeleton` names a chain.
- `skeleton` refuses two rows of the same phase (C5).
