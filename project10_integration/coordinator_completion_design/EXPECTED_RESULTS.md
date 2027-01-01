# Command, demonstration, and verification entry points: expected results

| Situation | Exit | Files beside `input.json` |
|---|---|---|
| Any of the ten approved cases, either plan | 0 | `evidence.json`, `output.json` = the report |
| The process of a stage timed out | 0 | the same, the stage is `failed`, `timeout` |
| `case` null with T01 | 0 | the same, ten stages `not-run` |
| Empty, malformed, or other request | 2 | `problems.csv`, `output.json` = error document |
| Configuration malformed, open, unknown case, wrong place, changed program | 1 | `output.json` = error document |
| Held pair that no longer fits, malformed anchor | 1 | error document, and evidence if there is any |
| An older output, evidence, or CSV file | 1 | unchanged |

| Demonstration | Status | completed | blocked | not-run |
|---|---|---|---|---|
| T28, six fixture stages | complete | 6 | 0 | 0 |
| T05, the producer answers that no value exists | complete-with-nonexistence | 2 | 0 | 0 |
| T01, a real plan, nothing integrated | incomplete | 0 | 0 | 10 |

| Entry point | Today |
|---|---|
| `verify_component("P01")` | passed, if its tests pass |
| `verify_component("P02")` to `("P09")` | pending |
| `verify_connection` of each of the 20 carrying edges | pending |
| `verify_integrated()` | passed, if all tests pass; 20 connections named as pending |
| `verify_complete()` | pending: 16 gates, 20 edges, 8 components |
