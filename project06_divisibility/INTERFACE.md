# PROJECT-06 interface

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). Interface version 1.0.0, schema `project06.io` 1.0.0.

## Python

`from project06_divisibility import …`: `Arithmetic`, `analyse(value)`, `pair_check(m, n)`, `factorize(value)`, `products(prime_powers)`, `coprime_splits(value, prime_powers)`, `VALUE_LIMIT`, `DIVISOR_LIMIT`.

The functions take `int` and `fractions.Fraction`. `ValueError` and `TypeError` report malformed arguments. A mathematical absence is a returned value.

## Program

    project06 <command> --input <dir>/input.json --output <dir>/output.json.partial

The working directory is `<dir>`, and its name is the 32-hex run identifier. From source: `python -m project06_divisibility.cli`.

| Exit | Meaning | Files written |
|---|---|---|
| 0 | the answer, also when it says that something does not exist | `output.json.partial` |
| 2 | malformed or unsupported input | `output.json.partial` with the error report, `problems.csv` |
| 1 | a wrong call, or a defect of the program | nothing, or an error report |

An answer is published only after every check P06.V passed on its own rows. The program reads and writes canonical documents of the accepted exchange, at most 1 MiB.

## Commands

| Command | Request | Result |
|---|---|---|
| `arithmetic` | `ArithmeticRequest` | `ArithmeticResult` |

### `ArithmeticRequest`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `integers` | `Integer` | R | 1.. |
| `pairs` | `RowPair` | O | 0.. |

### `ArithmeticResult`

| Field | Table or type | Presence | Rows |
|---|---|---|---|
| `integers` | `Integer` | R | 1.. |
| `divisors` | `Divisor` | R | 1.. |
| `prime_powers` | `PrimePower` | R | 0.. |
| `classes` | `Class` | R | 1.. |
| `factor_pairs` | `FactorPair` | R | 1.. |
| `coprime_pairs` | `CoprimePair` | R | 1.. |
| `square_factors` | `SquareFactor` | R | 1.. |
| `affine_structures` | `AffineStructure` | R | 1.. |
| `pair_checks` | `PairCheck` | O | 0.. |

Every bundle may also carry `sources`, the source references of README §G.1.4.

## Tables

R required, O optional, C conditional, PK part of the key. `—` is dimensionless.

### `Integer` — P06.T.Integer

one row = one positive integer and its role.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `integer_id` | ID | — | R PK |  |
| `value` | POS | — | R |  |
| `role` | ENUM(terminal-count, cycle-count, row-units, other) | — | R |  |

### `RowPair` — P06.T.RowPair

one row = one requested pair of integers.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `pair_id` | ID | — | R PK |  |
| `m_id` | ID | — | R |  |
| `n_id` | ID | — | R |  |

### `Divisor` — P06.T.Divisor

one row = one divisor of one integer.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `integer_id` | ID | — | R PK |  |
| `d` | POS | — | R PK |  |

### `PrimePower` — P06.T.PrimePower

one row = one prime of one integer.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `integer_id` | ID | — | R PK |  |
| `p` | POS | — | R PK |  |
| `exponent` | POS | — | R |  |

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

### `FactorPair` — P06.T.FactorPair

one row = one ordered factor pair.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `integer_id` | ID | — | R PK |  |
| `a` | POS | — | R PK |  |
| `b` | POS | — | R |  |

### `CoprimePair` — P06.T.CoprimePair

one row = one ordered coprime factor pair.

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

### `AffineStructure` — P06.T.AffineStructure

one row = J equal transitions of c columns.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `integer_id` | ID | — | R PK |  |
| `J` | POS | transition | R PK |  |
| `c` | POS | — | R |  |

### `PairCheck` — P06.T.PairCheck

one row = the answer for one requested pair.

| Column | Type | Unit | Presence | Constraints |
|---|---|---|---|---|
| `pair_id` | ID | — | R PK |  |
| `m_id` | ID | — | R |  |
| `n_id` | ID | — | R |  |
| `coprime` | BOOL | — | R |  |
| `product` | POS | — | R |  |
| `product_integer_id` | ID | — | O |  |
| `is_coprime_pair_of_product` | BOOL | — | O |  |

## References and conditions

- `RowPair` (m_id) → `Integer`
- `RowPair` (n_id) → `Integer`
- `Divisor` (integer_id) → `Integer`
- `PrimePower` (integer_id) → `Integer`
- `Class` (integer_id) → `Integer`
- `FactorPair` (integer_id) → `Integer`
- `CoprimePair` (integer_id) → `Integer`
- `SquareFactor` (integer_id) → `Integer`
- `AffineStructure` (integer_id) → `Integer`
- `PairCheck` (m_id) → `Integer`
- `PairCheck` (n_id) → `Integer`
- `PairCheck` (product_integer_id) → `Integer`, optional

## Limits and names

Values up to 10¹² with at most 240 divisors. Trial division of a prime near 10¹² takes about a third of a second.

- P06.V2 recomputes `squarefree` by search only for τ < 50; above it the equality B = τ decides, which is R5.
