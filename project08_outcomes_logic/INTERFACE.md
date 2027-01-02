# PROJECT-08 interface

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Interface version 1.0.0, schema `project08.io` 1.0.0.

## Python

`from project08_outcomes_logic import …`: `Outcome`, `Implication`, `outcome(journey_status, composition, valence, reference)`, `check_complements(items, complements)`, `shared(items)`, `implication(items, premise, conclusion)`, `polygon_class(parts)`.

The functions take `int` and `fractions.Fraction`. `ValueError` and `TypeError` report malformed arguments. A mathematical absence is a returned value.

## Program

    project08 <command> --input <dir>/input.json --output <dir>/output.json.partial

The working directory is `<dir>`, and its name is the 32-hex run identifier. From source: `python -m project08_outcomes_logic.cli`.

| Exit | Meaning | Files written |
|---|---|---|
| 0 | the answer, also when it says that something does not exist | `output.json.partial` |
| 2 | malformed or unsupported input | `output.json.partial` with the error report, `problems.csv` |
| 1 | a wrong call, or a defect of the program | nothing, or an error report |

An answer is published only after every check P08.V passed on its own rows. The program reads and writes canonical documents of the accepted exchange, at most 1 MiB.

## Commands

| Command | Request | Result |
|---|---|---|
| `outcome` | `OutcomeRequest` | `OutcomeResult` |
| `catalogue` | `CatalogueRequest` | `CatalogueResult` |

### `OutcomeRequest`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `journey` | `Journey` | R | 1..1 |
| `episode` | `Episode` | O | 0..1 |
| `curve` | `Curve` | O | 0..1 |
| `shape` | `Shape` | O | 0..1 |
| `valuation` | `Valuation` | R | 1..1 |

### `OutcomeResult`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `outcome` | `Outcome` | R | 1..1 |

### `CatalogueRequest`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `items` | `CatalogueItem` | R | 1.. |
| `complements` | `Complement` | O | 0.. |
| `implications` | `ImplicationRequest` | O | 0.. |

### `CatalogueResult`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `shared` | `Shared` | R | 0.. |
| `implications` | `Implication` | R | 0.. |

Every bundle may also carry `sources`, the source references of README §G.1.4.

## Tables

R required, O optional, C conditional, PK part of the key. `—` is dimensionless.

### `Journey` — P07.T.Journey

one row = the status of the path and of the episode.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `journey_id` | ID | — | R PK |  |
| `status` | ENUM(main-journey, not-first-arrival, not-arrived) | — | R |  |
| `first_arrival_index` | NAT | step | C |  |
| `last_index` | NAT | step | R |  |
| `episode_status` | ENUM(produced, journey-not-main, not-arrived, terminal-not-valid, no-terminal-supplied) | — | R |  |

### `Episode` — P07.T.Episode

one row = one completed episode.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `episode_id` | ID | — | R PK |  |
| `journey_id` | ID | — | R |  |
| `n2` | POS | cols1 | R |  |
| `n3` | POS | cols1 | R |  |
| `n1` | POS | cols1 | R |  |
| `skeleton_chain_id` | ID | — | R |  |

### `Curve` — P05.T.Curve

one row = the terminal transition structure.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `curve_id` | ID | — | R PK |  |
| `n1` | POS | cols1 | R |  |
| `composition` | LIST⟨POS⟩ | cols1 | R | nonempty-list |

### `Shape` — P05.T.Shape

one row = the class of the terminal curve in one representation.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `curve_id` | ID | — | R PK |  |
| `representation` | ENUM(polygon, staircase) | — | R PK |  |
| `class` | ENUM(affine, convex, concave, mixed) | — | R |  |

### `Valuation` — P08.T.Valuation

one row = the supplied valence and reference transition.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `episode_ref` | ID | — | R PK |  |
| `valence` | ENUM(success, disappointment) | — | O |  |
| `reference_c` | POS | cols1 | O |  |

### `Outcome` — P08.T.Outcome

one row = the outcome, or why there is no evaluation.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `evaluation` | ENUM(evaluated, not-evaluated) | — | R PK |  |
| `outcome` | ENUM(incomplete, success, disappointment) | — | C |  |
| `shape` | ENUM(affine, convex, concave, mixed) | — | O |  |
| `training_match` | BOOL | — | O |  |
| `reason` | TEXT | — | C |  |

### `CatalogueItem` — P08.T.CatalogueItem

one row = one attribute of one item.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `item_id` | ID | — | R PK |  |
| `attribute` | ID | — | R PK |  |

### `Complement` — P08.T.Complement

one row = one pair of complementary attributes.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `attribute` | ID | — | R PK |  |
| `complement` | ID | — | R PK |  |

### `ImplicationRequest` — P08.T.ImplicationRequest

one row = one implication to test.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `implication_id` | ID | — | R PK |  |
| `premise` | LIST⟨ID⟩ | — | R | unique-elements |
| `conclusion` | LIST⟨ID⟩ | — | R | unique-elements |

### `Shared` — P08.T.Shared

one row = one attribute every item has.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `attribute` | ID | — | R PK |  |

### `Implication` — P08.T.Implication

one row = one implication in this catalogue.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `implication_id` | ID | — | R PK |  |
| `valid` | BOOL | — | R |  |
| `vacuous` | BOOL | — | R |  |
| `counterexample` | ID | — | C |  |

## References and conditions

- `Episode` (journey_id) → `Journey`
- `Shape` (curve_id) → `Curve`
- `Journey.first_arrival_index` is present exactly when `status` is main-journey or not-first-arrival
- `Outcome.outcome` is present exactly when `evaluation` is evaluated
- `Outcome.reason` is present exactly when `evaluation` is not-evaluated
- `Implication.counterexample` is present exactly when `valid` is false

## Limits and names

None beyond the 1 MiB document.

- The counterexample is the first failing item in identifier order.
- `incomplete` is not in the catalogue of §G.7.1 as an item attribute; the vacuous implication uses it on purpose.
