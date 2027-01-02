# PROJECT-07 interface

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Interface version 1.0.0, schema `project07.io` 1.0.0.

## Python

`from project07_journeys import …`: `StoryGraph`, `JourneyStatus`, `Phase`, `Episode`, `journey(graph, path, goals)`, `phases(status, step_groups, spans)`, `episode(found, finish_abs, n1, knot_columns)`, `check_spans(rows)`, `check_terminal(row, scale)`, `check_curve(curve, knots, terminal)`, `Scale`.

The functions take `int` and `fractions.Fraction`. `ValueError` and `TypeError` report malformed arguments. A mathematical absence is a returned value.

## Program

    project07 <command> --input <dir>/input.json --output <dir>/output.json.partial

The working directory is `<dir>`, and its name is the 32-hex run identifier. From source: `python -m project07_journeys.cli`.

| Exit | Meaning | Files written |
|---|---|---|
| 0 | the answer, also when it says that something does not exist | `output.json.partial` |
| 2 | malformed or unsupported input | `output.json.partial` with the error report, `problems.csv` |
| 1 | a wrong call, or a defect of the program | nothing, or an error report |

An answer is published only after every check P07.V passed on its own rows. The program reads and writes canonical documents of the accepted exchange, at most 1 MiB.

## Commands

| Command | Request | Result |
|---|---|---|
| `journey` | `JourneyRequest` | `JourneyResult` |

### `JourneyRequest`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `states` | `State` | R | 1.. |
| `edges` | `Edge` | R | 0.. |
| `goals` | `Goal` | R | 1.. |
| `path` | `PathStep` | R | 1.. |
| `step_groups` | `StepGroup` | R | 0.. |
| `group_spans` | `GroupSpan` | R | 1.. |
| `terminal` | `TerminalSpan` | O | 0..1 |
| `curve` | `Curve` | O | 0..1 |
| `knots` | `Knot` | O | 0.. |

### `JourneyResult`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `journey` | `Journey` | R | 1..1 |
| `prefix` | `Prefix` | O | 1.. |
| `phases` | `Phase` | R | 0.. |
| `terminal_steps` | `TerminalStep` | O | 2.. |
| `episode` | `Episode` | O | 1..1 |
| `chains` | `Chain` | O | 1..1 |
| `states` | `State` | R | 1.. |
| `edges` | `Edge` | R | 0.. |
| `goals` | `Goal` | R | 1.. |

Every bundle may also carry `sources`, the source references of README §G.1.4.

## Tables

R required, O optional, C conditional, PK part of the key. `—` is dimensionless.

### `State` — P07.T.State

one row = one story state.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `state` | ID | — | R PK |  |

### `Edge` — P07.T.Edge

one row = one allowed step.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `from_state` | ID | — | R PK |  |
| `to_state` | ID | — | R PK |  |

### `Goal` — P07.T.Goal

one row = one goal state.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `state` | ID | — | R PK |  |

### `PathStep` — P07.T.PathStep

one row = one state of the supplied path.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `step_index` | NAT | step | R PK |  |
| `state` | ID | — | R |  |

### `StepGroup` — P07.T.StepGroup

one row = the group one step corresponds to.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `step` | POS | step | R PK |  |
| `row_id` | ID | — | R |  |
| `group_index` | NAT | — | R |  |

### `GroupSpan` — P04.T.GroupSpan

one row = one group seen on Row 1.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `row_id` | ID | — | R PK |  |
| `group_index` | NAT | — | R PK |  |
| `phase` | ENUM(A, B) | — | R |  |
| `span_start` | TIME | u | R |  |
| `span_end` | TIME | u | R |  |
| `start_abs` | INT | abs1 | R |  |
| `end_abs` | INT | abs1 | R |  |
| `start_piece` | INT | piece | R |  |
| `end_piece` | INT | piece | R |  |

### `TerminalSpan` — P04.T.TerminalSpan

one row = the terminal interval or why it has no count.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `status` | ENUM(valid, absent, not-at-finish, off-grid, invalid-span, outside-piece) | — | R PK |  |
| `finish` | TIME | u | R |  |
| `finish_abs` | INT | abs1 | R |  |
| `terminal_start` | TIME | u | C |  |
| `terminal_end` | TIME | u | C |  |
| `start_abs` | INT | abs1 | C |  |
| `end_abs` | INT | abs1 | C |  |
| `start_piece` | INT | piece | C |  |
| `end_piece` | INT | piece | C |  |
| `n1` | POS | cols1 | C |  |
| `reason` | TEXT | — | C |  |

### `Curve` — P05.T.Curve

one row = the terminal transition structure.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `curve_id` | ID | — | R PK |  |
| `n1` | POS | cols1 | R |  |
| `composition` | LIST⟨POS⟩ | cols1 | R | nonempty-list |

### `Knot` — P05.T.Knot

one row = one knot of the curve.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `curve_id` | ID | — | R PK |  |
| `j` | NAT | level | R PK |  |
| `column` | NAT | term | R |  |
| `height` | HEIGHT | — | R |  |

### `Journey` — P07.T.Journey

one row = the status of the path and of the episode.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `journey_id` | ID | — | R PK |  |
| `status` | ENUM(main-journey, not-first-arrival, not-arrived) | — | R |  |
| `first_arrival_index` | NAT | step | C |  |
| `last_index` | NAT | step | R |  |
| `episode_status` | ENUM(produced, journey-not-main, not-arrived, terminal-not-valid, no-terminal-supplied) | — | R |  |

### `Prefix` — P07.T.Prefix

one row = one state of the main journey inside a longer path.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `step_index` | NAT | step | R PK |  |
| `state` | ID | — | R |  |

### `Phase` — P07.T.Phase

one row = one step on Row 1.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `step` | POS | step | R PK |  |
| `phase` | ENUM(A, B) | — | R |  |
| `start_abs` | INT | abs1 | R |  |
| `end_abs` | INT | abs1 | R |  |

### `TerminalStep` — P07.T.TerminalStep

one row = one level of the terminal journey.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `level` | NAT | level | R PK |  |
| `knot_term` | NAT | term | R |  |
| `knot_abs` | INT | abs1 | R |  |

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

### `Chain` — P01.T.Chain

one row = one segmented chain.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `chain_id` | ID | — | R PK |  |
| `n` | POS | cols1 | R |  |
| `cuts` | LIST⟨NAT⟩ | cols1 | R | strictly-increasing |

## References and conditions

- `Edge` (from_state) → `State`
- `Edge` (to_state) → `State`
- `Goal` (state) → `State`
- `PathStep` (state) → `State`
- `Prefix` (state) → `State`
- `Knot` (curve_id) → `Curve`
- `Episode` (journey_id) → `Journey`
- `Episode` (skeleton_chain_id) → `Chain`
- `Journey.first_arrival_index` is present exactly when `status` is main-journey or not-first-arrival
- `TerminalSpan.terminal_start` is present exactly when `status` is valid or not-at-finish or off-grid or invalid-span or outside-piece
- `TerminalSpan.terminal_end` is present exactly when `status` is valid or not-at-finish or off-grid or invalid-span or outside-piece
- `TerminalSpan.start_abs` is present exactly when `status` is valid or invalid-span
- `TerminalSpan.end_abs` is present exactly when `status` is valid or invalid-span
- `TerminalSpan.start_piece` is present exactly when `status` is valid
- `TerminalSpan.end_piece` is present exactly when `status` is valid
- `TerminalSpan.n1` is present exactly when `status` is valid
- `TerminalSpan.reason` is present exactly when `status` is absent or not-at-finish or off-grid or invalid-span or outside-piece

## Limits and names

None beyond the 1 MiB document.

- One request holds one path. Its journey is named `journey`, its episode `episode`, and the chain `skeleton`.
- States, edges, and goals are repeated in the result for edge I-19.
