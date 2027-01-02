# PROJECT-09 interface

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Interface version 1.0.0, schema `project09.io` 1.0.0.

## Python

`from project09_common_language import …`: `Reading`, `FullObject`, `project(reading)`, `differences(a, b)`, `enumerated_compositions(n)`, `losses(a, b)`, `not_compared(a, b)`, `polygon_class(parts)`, `READINGS`, `PROPERTIES`, `SKELETON_PROPERTIES`, `ENUMERATION_LIMIT`.

The functions take `int` and `fractions.Fraction`. `ValueError` and `TypeError` report malformed arguments. A mathematical absence is a returned value.

## Program

    project09 <command> --input <dir>/input.json --output <dir>/output.json.partial

The working directory is `<dir>`, and its name is the 32-hex run identifier. From source: `python -m project09_common_language.cli`.

| Exit | Meaning | Files written |
|---|---|---|
| 0 | the answer, also when it says that something does not exist | `output.json.partial` |
| 2 | malformed or unsupported input | `output.json.partial` with the error report, `problems.csv` |
| 1 | a wrong call, or a defect of the program | nothing, or an error report |

An answer is published only after every check P09.V passed on its own rows. The program reads and writes canonical documents of the accepted exchange, at most 1 MiB.

## Commands

| Command | Request | Result |
|---|---|---|
| `project` | `ProjectRequest` | `ProjectResult` |
| `correspond` | `CorrespondRequest` | `CorrespondResult` |
| `losses` | `LossesRequest` | `LossesResult` |

### `ProjectRequest`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `readings` | `FixtureReading` | R | 1.. |
| `episodes` | `FixtureEpisode` | R | 1.. |
| `chains` | `FixtureChain` | R | 1.. |
| `phases` | `FixturePhase` | R | 2.. |
| `unions` | `FixtureUnion` | O | 0.. |

### `ProjectResult`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `readings` | `FixtureReading` | R | 1.. |
| `projections` | `Projection` | R | 3.. |
| `chains` | `Chain` | R | 3.. |
| `witnesses` | `Witness` | R | 0.. |

### `CorrespondRequest`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `n` | POS | R |  |
| `counts` | `Count` | R | 1..1 |
| `census` | `CensusRow` | R | 4..4 |
| `integers` | `Integer` | R | 1.. |
| `classes` | `Class` | R | 1.. |
| `coprime_pairs` | `CoprimePair` | R | 1.. |
| `factor_pairs` | `FactorPair` | R | 1.. |
| `square_factors` | `SquareFactor` | R | 1.. |

### `CorrespondResult`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `correspondences` | `Correspondence` | R | 5..5 |

### `LossesRequest`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `readings` | `FixtureReading` | R | 2..2 |
| `episodes` | `FixtureEpisode` | R | 2..2 |
| `chains` | `FixtureChain` | R | 2..2 |
| `phases` | `FixturePhase` | R | 4.. |
| `sounds` | `FixtureSound` | R | 2.. |
| `row1` | `FixtureRow1` | R | 2..2 |
| `journeys` | `FixtureJourney` | R | 2..2 |
| `states` | `FixtureState` | R | 2.. |
| `edges` | `FixtureEdge` | R | 0.. |
| `goals` | `FixtureGoal` | R | 2.. |
| `outcomes` | `FixtureOutcome` | R | 2..2 |

### `LossesResult`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `readings` | `FixtureReading` | R | 2..2 |
| `losses` | `Loss` | R | 15..15 |

Every bundle may also carry `sources`, the source references of README §G.1.4.

## Tables

R required, O optional, C conditional, PK part of the key. `—` is dimensionless.

### `FixtureReading` — P09.T.FixtureReading

one row = one fixture to be read.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `fixture_id` | ID | — | R PK |  |
| `composition` | LIST⟨POS⟩ | cols1 | R | nonempty-list |

### `FixtureEpisode` — P07.T.Episode

one row = the completed episode of one fixture.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `fixture_id` | ID | — | R PK |  |
| `episode_id` | ID | — | R PK |  |
| `n2` | POS | cols1 | R |  |
| `n3` | POS | cols1 | R |  |
| `n1` | POS | cols1 | R |  |
| `skeleton_chain_id` | ID | — | R |  |

### `FixtureChain` — P01.T.Chain

one row = one chain of one fixture.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `fixture_id` | ID | — | R PK |  |
| `chain_id` | ID | — | R PK |  |
| `n` | POS | cols1 | R |  |
| `cuts` | LIST⟨NAT⟩ | cols1 | R | strictly-increasing |

### `FixturePhase` — P07.T.Phase

one row = one step of one fixture on Row 1.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `fixture_id` | ID | — | R PK |  |
| `step` | POS | step | R PK |  |
| `phase` | ENUM(A, B) | — | R |  |
| `start_abs` | INT | abs1 | R |  |
| `end_abs` | INT | abs1 | R |  |

### `FixtureUnion` — P03.T.Union

one row = the boundary union of one fixture.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `fixture_id` | ID | — | R PK |  |
| `start` | TIME | u | R PK |  |
| `chain_id` | ID | — | R |  |
| `uniform` | BOOL | — | R |  |

### `FixtureSound` — P02.T.Sound

one row = one sound of one fixture.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `fixture_id` | ID | — | R PK |  |
| `row_id` | ID | — | R PK |  |
| `group_index` | NAT | — | R PK |  |
| `sound_index` | NAT | — | R PK |  |
| `start` | TIME | u | R |  |
| `end` | TIME | u | R |  |
| `attribute` | TEXT | — | O |  |

### `FixtureRow1` — P04.T.Row1

one row = Row 1 of one fixture.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `fixture_id` | ID | — | R PK |  |
| `row1_id` | ID | — | R PK |  |
| `fit_mode` | ENUM(G, S) | — | R |  |
| `start_abs` | INT | abs1 | R |  |
| `column_count` | POS | cols1 | R |  |
| `width` | RAT | u | R | nonneg, nonzero |
| `offset` | RAT | u | R | nonneg |

### `FixtureJourney` — P07.T.Journey

one row = the journey of one fixture.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `fixture_id` | ID | — | R PK |  |
| `journey_id` | ID | — | R PK |  |
| `status` | ENUM(main-journey, not-first-arrival, not-arrived) | — | R |  |

### `FixtureState` — P07.T.State

one row = one story state of one fixture.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `fixture_id` | ID | — | R PK |  |
| `state` | ID | — | R PK |  |

### `FixtureEdge` — P07.T.Edge

one row = one allowed step of one fixture.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `fixture_id` | ID | — | R PK |  |
| `from_state` | ID | — | R PK |  |
| `to_state` | ID | — | R PK |  |

### `FixtureGoal` — P07.T.Goal

one row = one goal state of one fixture.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `fixture_id` | ID | — | R PK |  |
| `state` | ID | — | R PK |  |

### `FixtureOutcome` — P08.T.Outcome

one row = the outcome of one fixture.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `fixture_id` | ID | — | R PK |  |
| `evaluation` | ENUM(evaluated, not-evaluated) | — | R PK |  |
| `outcome` | ENUM(incomplete, success, disappointment) | — | C |  |
| `shape` | ENUM(affine, convex, concave, mixed) | — | O |  |

### `Count` — P01.T.CountResult

one row = the partition counts of one n.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `n` | POS | — | R PK |  |
| `partitions` | POS | — | R |  |
| `equal_partitions` | POS | — | R |  |

### `CensusRow` — P05.T.CensusRow

one row = the number of polygon structures of one class.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `n` | POS | cols1 | R PK |  |
| `class` | ENUM(affine, convex, concave, mixed) | — | R PK |  |
| `count` | NAT | — | R |  |

### `Integer` — P06.T.Integer

one row = one positive integer and its role.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `integer_id` | ID | — | R PK |  |
| `value` | POS | — | R |  |
| `role` | ENUM(terminal-count, cycle-count, row-units, other) | — | R |  |

### `Class` — P06.T.Class

one row = the class and counts of one integer.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `integer_id` | ID | — | R PK |  |
| `class` | ENUM(unit, prime, composite) | — | R |  |
| `tau` | POS | — | R |  |
| `omega` | NAT | — | R |  |
| `B` | POS | — | R |  |
| `squarefree` | BOOL | — | R |  |

### `CoprimePair` — P06.T.CoprimePair

one row = one ordered coprime factor pair.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `integer_id` | ID | — | R PK |  |
| `a` | POS | — | R PK |  |
| `b` | POS | — | R |  |

### `FactorPair` — P06.T.FactorPair

one row = one ordered factor pair.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `integer_id` | ID | — | R PK |  |
| `a` | POS | — | R PK |  |
| `b` | POS | — | R |  |

### `SquareFactor` — P06.T.SquareFactor

one row = one (d, u, v) with d*d*u*v the value.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `integer_id` | ID | — | R PK |  |
| `d` | POS | — | R PK |  |
| `u` | POS | — | R PK |  |
| `v` | POS | — | R |  |

### `Projection` — P09.T.Projection

one row = one reading of one fixture as a chain.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `fixture_id` | ID | — | R PK |  |
| `reading` | ENUM(row1-columns, arithmetic, story-steps, boundary-union) | — | R PK |  |
| `chain_id` | ID | — | R |  |
| `unit` | ENUM(cols1, unit(n), step) | — | R |  |
| `equals_row1` | BOOL | — | R |  |

### `Chain` — P01.T.Chain

one row = one projected chain, in the unit of its projection.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `chain_id` | ID | — | R PK |  |
| `n` | POS | — | R |  |
| `cuts` | LIST⟨NAT⟩ | — | R | strictly-increasing |

### `Witness` — P09.T.Witness

one row = two fixtures compared.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `witness_id` | ID | — | R PK |  |
| `fixture_a` | ID | — | R |  |
| `fixture_b` | ID | — | R |  |
| `same_skeleton` | BOOL | — | R |  |
| `differs_in` | LIST⟨ID⟩ | — | R | unique-elements |
| `not_compared` | LIST⟨ID⟩ | — | R | unique-elements |

### `Correspondence` — P09.T.Correspondence

one row = one counted correspondence.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `name` | ENUM(cuts-compositions, equal-divisors, affine-divisors, coprime-subsets, factor-square) | — | R PK |  |
| `n` | POS | — | R PK |  |
| `left_count` | NAT | — | R |  |
| `right_count` | NAT | — | R |  |
| `method` | TEXT | — | R |  |
| `holds` | BOOL | — | R |  |

### `Loss` — P09.T.Loss

one row = one property of one pair of fixtures.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `fixture_pair` | ID | — | R PK |  |
| `property` | ENUM(n, block-order, block-lengths, equality, cuts, w1, durations, sound-attributes, heights, offsets, fit-mode, states, graph, goal, valence) | — | R PK |  |
| `differs` | BOOL | — | R |  |
| `status` | ENUM(preserved, forgotten) | — | R |  |

## References and conditions

- `FixtureEpisode` (fixture_id) → `FixtureReading`
- `FixtureEpisode` (fixture_id, skeleton_chain_id) → `FixtureChain`
- `FixtureChain` (fixture_id) → `FixtureReading`
- `FixturePhase` (fixture_id) → `FixtureReading`
- `FixtureUnion` (fixture_id, chain_id) → `FixtureChain`
- `FixtureSound` (fixture_id) → `FixtureReading`
- `FixtureRow1` (fixture_id) → `FixtureReading`
- `FixtureJourney` (fixture_id) → `FixtureReading`
- `FixtureState` (fixture_id) → `FixtureReading`
- `FixtureEdge` (fixture_id) → `FixtureReading`
- `FixtureEdge` (fixture_id, from_state) → `FixtureState`
- `FixtureEdge` (fixture_id, to_state) → `FixtureState`
- `FixtureGoal` (fixture_id, state) → `FixtureState`
- `FixtureOutcome` (fixture_id) → `FixtureReading`
- `Class` (integer_id) → `Integer`
- `CoprimePair` (integer_id) → `Integer`
- `FactorPair` (integer_id) → `Integer`
- `SquareFactor` (integer_id) → `Integer`
- `Projection` (fixture_id) → `FixtureReading`
- `Projection` (chain_id) → `Chain`
- `Witness` (fixture_a) → `FixtureReading`
- `Witness` (fixture_b) → `FixtureReading`
- `FixtureOutcome.outcome` is present exactly when `evaluation` is evaluated
- `FixtureSound`: start < end
- `FixtureRow1`: offset < width

## Limits and names

`correspond` for n up to 16. `losses` for exactly two fixtures with a completed and evaluated episode. A fixture identifier has at most 49 characters with a union and 51 without. Two identifiers together have at most 63 for `losses`.

- Chains are named `<fixture>.<reading>`, witnesses `w1`, `w2`, … in identifier order, pairs `<a>.<b>`.
