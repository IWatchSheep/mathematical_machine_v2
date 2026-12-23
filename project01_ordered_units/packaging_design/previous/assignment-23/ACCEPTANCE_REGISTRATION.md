# PROJECT-01 source CLI acceptance registration

**Status: Assignment 23 registration.** On 2026-12-23 ChatGPT recommended technical acceptance of the PROJECT-01 source command-line adapter. The Author accepted that source CLI and authorized Assignment 23. This registration records that decision. It is not packaged-artifact acceptance.

## Decision

| Item | Record |
|---|---|
| ChatGPT review | Recommend technical acceptance of the source command-line adapter |
| Author decision | Source CLI accepted; Assignment 23 authorized |
| Scope of acceptance | Source process adapter around the accepted wrapper |
| Not accepted | Executable packaging, a real `Runner.execute` result, coordinator integration, PROJECT-02, §F.8 |

## Accepted fingerprints

| File | Bytes | SHA-256 |
|---|---|---|
| `project01_ordered_units/cli.py` | 22,504 | `5b6e586e8c3d00b00a77d0c453a2906dd88d2fd4a314f411db8bfc8e76b73c34` |
| `project01_ordered_units/tests/test_cli.py` | 50,925 | `50148959fb720b4fdfade9a356969ebec19cad4822c73f50a39c2915cdd1ebac` |
| `project01_ordered_units/core.py` | 21,482 | `494505d612b88d87e8101a83a9221a4e099000336167f418088d7963b959896e` |
| `project01_ordered_units/wrapper.py` | 36,715 | `0c2726d036bccd868da41b397d7019d1644abf08e57a681157f57081527ac253` |
| `project01_ordered_units/tests/test_wrapper.py` | 21,956 | `e55750311724bb3a95c0c18f8149752b843153633b6bf5087b404f1fd9b37cc1` |
| `project01_ordered_units/tests/test_assignment_20a.py` | 12,378 | `9df2fa55c6e5ac2b9f71f2b18280e940f32abfc9e55382e608eb264e8bf46313` |
| `project01_ordered_units/integration_design/data/IDENTITIES.json` | 7,731 | `2fc609a6601b844a88b1c5342e29f34223fddb7e0f0438a247770ce8ce39d0fd` |

The reviewed Assignment 22B archive was 1,698 entries, 4,938,333 bytes, SHA-256 `9fff88982812d22d911faa2224f6599dfd4caf4d3fa528ee5a8f106324ba7e01`.

Published HEAD remains `07d22b437ecfb104957cde2c5c331576dacc2d12`, tree `31ba877b6827497833bc725c19a67baa515e68ad`. That commit does not contain the accepted wrapper or CLI.

## Source invocation retained

```
python -m project01_ordered_units.cli <command> --input <absolute-input.json> --output <absolute-output.json.partial>
```

The later artifact invocation remains the accepted five-token contract after `project01.exe`. The child writes `output.json.partial`. The child does not publish `output.json`.

## Remaining boundary

Source CLI acceptance does not authorize a build. The next separately authorizable step after design approval is the source-checkpoint proposal, then a later build authorization.
