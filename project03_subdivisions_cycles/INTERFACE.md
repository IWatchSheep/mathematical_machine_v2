# PROJECT-03 interface

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Interface version 1.0.0, schema `project03.io` 1.0.0.

## Python

`from project03_subdivisions_cycles import …`: `CommonCycle`, `NoCommonCycle`, `CycleCheck`, `Union`, `Merger`, `common_subdivision(a, b)`, `common_period(a, b)`, `common_cycle(a, b)`, `union_on_cycle(a, b, cycle, start)`, `merge(a, b, cycle_start=None)`, `UNION_LIMIT`.

The functions take `int` and `fractions.Fraction`. `ValueError` and `TypeError` report malformed arguments. A mathematical absence is a returned value.

## Program

    project03 <command> --input <dir>/input.json --output <dir>/output.json.partial

The working directory is `<dir>`, and its name is the 32-hex run identifier. From source: `python -m project03_subdivisions_cycles.cli`.

| Exit | Meaning | Files written |
|---|---|---|
| 0 | the answer, also when it says that something does not exist | `output.json.partial` |
| 2 | malformed or unsupported input | `output.json.partial` with the error report, `problems.csv` |
| 1 | a wrong call, or a defect of the program | nothing, or an error report |

An answer is published only after every check P03.V passed on its own rows. The program reads and writes canonical documents of the accepted exchange, at most 1 MiB.

## Commands

| Command | Request | Result |
|---|---|---|
| `merge` | `MergeRequest` | `MergeResult` |

### `MergeRequest`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `lattices` | `Lattice` | R | 2..2 |
| `lattice_a` | ID | R |  |
| `lattice_b` | ID | R |  |
| `cycle_start` | TIME | O |  |

### `MergeResult`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `m1` | `M1` | R | 1..1 |
| `period` | `Period` | R | 1..1 |
| `m2` | `M2` | R | 1..1 |
| `row_units` | `RowUnits` | R | 2..2 |
| `identities` | `Identity` | R | 4..4 |
| `union` | `Union` | O | 1..1 |
| `chains` | `Chain` | O | 1..1 |
| `cycle_check` | `CycleCheck` | O | 1..1 |

Every bundle may also carry `sources`, the source references of README §G.1.4.

## Tables

R required, O optional, C conditional, PK part of the key. `—` is dimensionless.

### `Lattice` — P02.T.Lattice

one row = one input lattice.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `lattice_id` | ID | — | R PK |  |
| `width` | RAT | u | R | nonneg, nonzero |
| `offset` | RAT | u | R | nonneg |

### `M1` — P03.T.M1

one row = the coarsest common subdivision.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `lattice_id` | ID | — | R PK |  |
| `width` | RAT | u | R | nonneg, nonzero |
| `offset` | RAT | u | R | nonneg |

### `Period` — P03.T.Period

one row = the common period of the two widths.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `lcm` | WIDTH | u | R PK |  |

### `M2` — P03.T.M2

one row = the common cycle, or that there is none.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `status` | ENUM(exists, no-common-cycle) | — | R PK |  |
| `base` | TIME | u | C |  |
| `period` | WIDTH | u | C |  |
| `cycle_units` | POS | cols1 | C |  |
| `reason` | TEXT | — | C |  |

### `RowUnits` — P03.T.RowUnits

one row = one input width in Row 1 columns.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `lattice` | ENUM(a, b) | — | R PK |  |
| `units` | POS | cols1 | R |  |

### `Identity` — P03.T.Identity

one row = one product or coprimality identity.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `identity` | ENUM(width-product, m1-product, coprime-units, cycle-units) | — | R PK |  |
| `applicable` | BOOL | — | R |  |
| `holds` | BOOL | — | C |  |

### `CycleCheck` — P03.T.CycleCheck

one row = one requested cycle start.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `cycle_start` | TIME | u | R PK |  |
| `on_a` | BOOL | — | R |  |
| `on_b` | BOOL | — | R |  |
| `status` | ENUM(shared, not-shared) | — | R |  |

### `Union` — P03.T.Union

one row = the boundary union over one cycle.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `start` | TIME | u | R PK |  |
| `chain_id` | ID | — | R |  |
| `uniform` | BOOL | — | R |  |

### `Chain` — P01.T.Chain

one row = one segmented chain.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `chain_id` | ID | — | R PK |  |
| `n` | POS | cols1 | R |  |
| `cuts` | LIST⟨NAT⟩ | cols1 | R | strictly-increasing |

## References and conditions

- `Union` (chain_id) → `Chain`
- `M2.base` is present exactly when `status` is exists
- `M2.period` is present exactly when `status` is exists
- `M2.cycle_units` is present exactly when `status` is exists
- `M2.reason` is present exactly when `status` is no-common-cycle
- `Identity.holds` is present exactly when `applicable` is true
- `Lattice`: offset < width
- `M1`: offset < width

## Limits and names

A union with m′ + n′ above 10,000 is an unsupported size (exit 2), not a mathematical absence.

- The M1 lattice is always named `m1` and the union chain `union`.
- P03.V6 recomputes the cuts only up to ℓ = 100,000; above it the blocks are not listed a second time. `UNION_LIMIT` bounds m′ + n′, so ℓ can be larger.
