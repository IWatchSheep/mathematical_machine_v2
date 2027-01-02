# PROJECT-05 interface

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Interface version 1.0.0, schema `project05.io` 1.0.0.

## Python

`from project05_trajectories import …`: `Trajectory`, `composition(parts)`, `knots(parts)`, `polygon(parts)`, `staircase(parts)`, `second_differences(heights)`, `classify(heights)`, `trajectory(parts)`, `refine(parts, factor)`, `census(n)`, `CENSUS_LIMIT`, `SAMPLE_LIMIT`.

The functions take `int` and `fractions.Fraction`. `ValueError` and `TypeError` report malformed arguments. A mathematical absence is a returned value.

## Program

    project05 <command> --input <dir>/input.json --output <dir>/output.json.partial

The working directory is `<dir>`, and its name is the 32-hex run identifier. From source: `python -m project05_trajectories.cli`.

| Exit | Meaning | Files written |
|---|---|---|
| 0 | the answer, also when it says that something does not exist | `output.json.partial` |
| 2 | malformed or unsupported input | `output.json.partial` with the error report, `problems.csv` |
| 1 | a wrong call, or a defect of the program | nothing, or an error report |

An answer is published only after every check P05.V passed on its own rows. The program reads and writes canonical documents of the accepted exchange, at most 1 MiB.

## Commands

| Command | Request | Result |
|---|---|---|
| `trajectory` | `TrajectoryRequest` | `TrajectoryResult` |
| `refine` | `RefineRequest` | `RefineResult` |
| `census` | `CensusRequest` | `CensusResult` |

### `TrajectoryRequest`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `curves` | `Curve` | R | 1.. |

### `TrajectoryResult`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `curves` | `Curve` | R | 1.. |
| `knots` | `Knot` | R | 2.. |
| `samples` | `Sample` | R | 4.. |
| `second_differences` | `SecondDifference` | R | 0.. |
| `shapes` | `Shape` | R | 2.. |

### `RefineRequest`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `curve` | `Curve` | R | 1..1 |
| `factor` | POS | R |  |

### `RefineResult`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `curves` | `Curve` | R | 2..2 |
| `knots` | `Knot` | R | 4.. |
| `samples` | `Sample` | R | 8.. |
| `shapes` | `Shape` | R | 4..4 |
| `refined` | `Refined` | R | 1..1 |

### `CensusRequest`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `n` | POS | R |  |

### `CensusResult`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `census` | `CensusRow` | R | 4..4 |

Every bundle may also carry `sources`, the source references of README §G.1.4.

## Tables

R required, O optional, C conditional, PK part of the key. `—` is dimensionless.

### `Curve` — P05.T.Curve

one row = one terminal transition structure.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `curve_id` | ID | — | R PK |  |
| `n1` | POS | cols1 | R |  |
| `composition` | LIST⟨POS⟩ | cols1 | R | nonempty-list |

### `Knot` — P05.T.Knot

one row = one knot of one curve.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `curve_id` | ID | — | R PK |  |
| `j` | NAT | level | R PK |  |
| `column` | NAT | term | R |  |
| `height` | HEIGHT | — | R |  |

### `Sample` — P05.T.Sample

one row = one height at one terminal column line.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `curve_id` | ID | — | R PK |  |
| `representation` | ENUM(polygon, staircase) | — | R PK |  |
| `k` | NAT | term | R PK |  |
| `height` | HEIGHT | — | R |  |

### `SecondDifference` — P05.T.SecondDifference

one row = one second difference.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `curve_id` | ID | — | R PK |  |
| `representation` | ENUM(polygon, staircase) | — | R PK |  |
| `k` | NAT | term | R PK |  |
| `value` | RAT | — | R |  |

### `Shape` — P05.T.Shape

one row = the class of one curve in one representation.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `curve_id` | ID | — | R PK |  |
| `representation` | ENUM(polygon, staircase) | — | R PK |  |
| `class` | ENUM(affine, convex, concave, mixed) | — | R |  |

### `CensusRow` — P05.T.CensusRow

one row = the number of polygon structures of one class.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `n` | POS | cols1 | R PK |  |
| `class` | ENUM(affine, convex, concave, mixed) | — | R PK |  |
| `count` | NAT | — | R |  |

### `Refined` — P05.T.Refined

one row = one curve and its refinement.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `curve_id` | ID | — | R PK |  |
| `factor` | POS | — | R PK |  |
| `refined_curve_id` | ID | — | R |  |
| `polygon_class_same` | BOOL | — | R |  |
| `staircase_class_same` | BOOL | — | R |  |

## References and conditions

- `Knot` (curve_id) → `Curve`
- `Sample` (curve_id) → `Curve`
- `SecondDifference` (curve_id) → `Curve`
- `Shape` (curve_id) → `Curve`
- `Refined` (curve_id) → `Curve`
- `Refined` (refined_curve_id) → `Curve`

## Limits and names

A curve of at most 2,000 columns; a census of n up to 16, because it enumerates 2^(n−1) structures.

- The refined curve is named `<curve>.x<factor>`.
- The census enumerates; it does not use the counting theorem, which P05.V5 checks.
