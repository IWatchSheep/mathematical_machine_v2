# PROJECT-01 packaging design acceptance registration

**Status: Assignment 24 registration.** On 2026-12-23 ChatGPT recommended Author approval of the amended packaging design, including the explicit resolutions and amendments in the independent consistency review. The Author accepted that amended design and authorized Assignment 24. This registration records that decision. It is not packaged-artifact acceptance.

## Decision

| Item | Record |
|---|---|
| ChatGPT review | Recommend Author approval of the packaging design including all explicit resolutions and amendments in `CONSISTENCY.md` |
| Author decision | Amended packaging design accepted; Assignment 24 authorized |
| Scope of acceptance | Packaging design, approved decisions, recipe and lock proposal, source-checkpoint proposal |
| Not accepted | Source-checkpoint commit, packaging-tool installation, a real executable, a real `Runner.execute` result, coordinator integration, PROJECT-02, §F.8 |

## Adopted independent review

| File | Independent bytes | Independent SHA-256 |
|---|---|---|
| `FLOWCHART.md` prefix | 4,128 | `5c99b2fce8e321b1cfba34c5d61cf7ea92e21b7f25b9d3f0ae9d7da4618a14f5` |
| `CONSISTENCY.md` prefix | 10,263 | `be771d306878abd7962f6ebb467c9ca0a1f367a7e618a89e3bbda11393d19c8b` |

Those independent bytes are adopted unchanged. Assignment 24 notes are appended after those prefixes. The original Assignment 23 design is preserved in [`previous/assignment-23/`](previous/assignment-23/).

## Approved decisions

| Decision | Approved resolution |
|---|---|
| OD-23-1 | onedir only for V2; new comparative onefile trial waived on historical E-G.3 basis |
| OD-23-2 | 64-hex SHA-256 of the uncompressed native SHA-1 Git commit object |
| OD-23-3 | bundled packaging labels `1.0.0` for accepted `INTERFACE_VERSION` `"1"` |
| OD-23-4 | documented frozen `PIN_DIR` plan; later observation required |
| OD-23-5 | candidate digest during tests; finalize `verification_results` after completed outcomes |

## Accepted source fingerprints retained

| File | Bytes | SHA-256 |
|---|---|---|
| `project01_ordered_units/cli.py` | 22,504 | `5b6e586e8c3d00b00a77d0c453a2906dd88d2fd4a314f411db8bfc8e76b73c34` |
| `project01_ordered_units/tests/test_cli.py` | 50,925 | `50148959fb720b4fdfade9a356969ebec19cad4822c73f50a39c2915cdd1ebac` |
| `project01_ordered_units/core.py` | 21,482 | `494505d612b88d87e8101a83a9221a4e099000336167f418088d7963b959896e` |
| `project01_ordered_units/wrapper.py` | 36,715 | `0c2726d036bccd868da41b397d7019d1644abf08e57a681157f57081527ac253` |
| `project01_ordered_units/tests/test_wrapper.py` | 21,956 | `e55750311724bb3a95c0c18f8149752b843153633b6bf5087b404f1fd9b37cc1` |
| `project01_ordered_units/tests/test_assignment_20a.py` | 12,378 | `9df2fa55c6e5ac2b9f71f2b18280e940f32abfc9e55382e608eb264e8bf46313` |
| `project01_ordered_units/integration_design/data/IDENTITIES.json` | 7,731 | `2fc609a6601b844a88b1c5342e29f34223fddb7e0f0438a247770ce8ce39d0fd` |

The reviewed Assignment 23 archive was 1,744 entries, 5,082,364 bytes, SHA-256 `e0aa1c42b1de56cde5bcd7fdfd3d09f2c24760d82af7d99a3d44ae8d975b0ca5`.

Published HEAD remains `07d22b437ecfb104957cde2c5c331576dacc2d12`, tree `31ba877b6827497833bc725c19a67baa515e68ad`. That commit does not contain the accepted wrapper or CLI.

## Remaining boundary

Packaging design acceptance does not authorize a commit or a build. The next separately authorizable step after this proposal is the source-checkpoint commit, then a verified checkpoint, then a later build authorization.
