# PROJECT-04 interface

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Interface version 1.0.0, schema `project04.io` 1.0.0.

## Python

`from project04_row1 import …`: `Piece`, `Alignment`, `GroupSpan`, `TerminalSpan`, `Row1`, `build_row1(lattice, mode, rows, piece)`, `terminal(lattice, piece, finish)`, `finish_line(piece, rows)`, `on_line(lattice, t, what)`, `COLUMN_LIMIT`.

The functions take `int` and `fractions.Fraction`. `ValueError` and `TypeError` report malformed arguments. A mathematical absence is a returned value.

## Program

    project04 <command> --input <dir>/input.json --output <dir>/output.json.partial

The working directory is `<dir>`, and its name is the 32-hex run identifier. From source: `python -m project04_row1.cli`.

| Exit | Meaning | Files written |
|---|---|---|
| 0 | the answer, also when it says that something does not exist | `output.json.partial` |
| 2 | malformed or unsupported input | `output.json.partial` with the error report, `problems.csv` |
| 1 | a wrong call, or a defect of the program | nothing, or an error report |

An answer is published only after every check P04.V passed on its own rows. The program reads and writes canonical documents of the accepted exchange, at most 1 MiB.

## Commands

| Command | Request | Result |
|---|---|---|
| `row1` | `Row1Request` | `Row1Result` |

### `Row1Request`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `lattice` | `Lattice` | R | 1..1 |
| `fit_mode` | ENUM | R |  |
| `rows` | `Row` | R | 1.. |
| `sounds` | `Sound` | R | 1.. |
| `groups` | `Group` | R | 1.. |
| `piece` | `Piece` | R | 1..1 |

### `Row1Result`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `row1` | `Row1` | R | 1..1 |
| `columns` | `Column` | R | 1.. |
| `alignments` | `Alignment` | R | 2.. |
| `group_spans` | `GroupSpan` | R | 1.. |
| `terminal` | `TerminalSpan` | R | 1..1 |

Every bundle may also carry `sources`, the source references of README §G.1.4.

## Tables

R required, O optional, C conditional, PK part of the key. `—` is dimensionless.

### `Lattice` — P02.T.Lattice

one row = the M1 lattice received from the merger.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `lattice_id` | ID | — | R PK |  |
| `width` | RAT | u | R | nonneg, nonzero |
| `offset` | RAT | u | R | nonneg |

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

### `Group` — P02.T.Group

one row = one group with its span.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `row_id` | ID | — | R PK |  |
| `group_index` | NAT | — | R PK |  |
| `span_start` | TIME | u | R |  |
| `span_end` | TIME | u | R |  |

### `Piece` — P04.T.Piece

one row = the piece.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `piece_id` | ID | — | R PK |  |
| `span_start` | TIME | u | R |  |
| `span_end` | TIME | u | R |  |
| `finish` | TIME | u | O |  |
| `terminal_start` | TIME | u | O |  |
| `terminal_end` | TIME | u | O |  |

### `Row1` — P04.T.Row1

one row = Row 1 over the piece.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `row1_id` | ID | — | R PK |  |
| `fit_mode` | ENUM(G, S) | — | R |  |
| `start_abs` | INT | abs1 | R |  |
| `column_count` | POS | cols1 | R |  |
| `width` | RAT | u | R | nonneg, nonzero |
| `offset` | RAT | u | R | nonneg |

### `Column` — P04.T.Column

one row = one Row 1 column.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `piece_index` | NAT | piece | R PK |  |
| `abs_index` | INT | abs1 | R |  |
| `start` | TIME | u | R |  |
| `end` | TIME | u | R |  |

### `Alignment` — P04.T.Alignment

one row = one source boundary seen on Row 1.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `row_id` | ID | — | R PK |  |
| `kind` | ENUM(group, sound) | — | R PK |  |
| `boundary_index` | NAT | — | R PK |  |
| `t` | TIME | u | R |  |
| `required` | BOOL | — | R |  |
| `status` | ENUM(aligned, non-aligned) | — | R |  |
| `abs_index` | INT | abs1 | C |  |
| `piece_index` | INT | piece | C |  |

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

## References and conditions

- `Sound` (row_id) → `Row`
- `Group` (row_id) → `Row`
- `Alignment.abs_index` is present exactly when `status` is aligned
- `Alignment.piece_index` is present exactly when `status` is aligned
- `TerminalSpan.terminal_start` is present exactly when `status` is valid or not-at-finish or off-grid or invalid-span or outside-piece
- `TerminalSpan.terminal_end` is present exactly when `status` is valid or not-at-finish or off-grid or invalid-span or outside-piece
- `TerminalSpan.start_abs` is present exactly when `status` is valid or invalid-span
- `TerminalSpan.end_abs` is present exactly when `status` is valid or invalid-span
- `TerminalSpan.start_piece` is present exactly when `status` is valid
- `TerminalSpan.end_piece` is present exactly when `status` is valid
- `TerminalSpan.n1` is present exactly when `status` is valid
- `TerminalSpan.reason` is present exactly when `status` is absent or not-at-finish or off-grid or invalid-span or outside-piece
- `Lattice`: offset < width
- `Row1`: offset < width
- `Piece`: span_start < span_end
- `Column`: start < end

## Limits and names

At most 5,000 columns.

- The group rows of the request are compared with the spans of its sounds; a difference is a refused input.
- `Row1` carries `width` and `offset` for edge I-21.
