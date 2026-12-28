# PROJECT-10 integration record: native P01.count, n = 6

**Status: accepted on 2026-12-27. The source is published as commit `0b58b3299a796190ae7e795804c3b7eeecc9597d`.** ChatGPT recommended acceptance of Assignment 39 after independent review, and the Author accepted it. It was the only accepted native integration when this record was written. On 2026-12-28 the Author also accepted `n` = 1, 4, and 12, with its own record, [`PROJECT_10_P01_COUNT_EXTENSION.md`](PROJECT_10_P01_COUNT_EXTENSION.md). This record covers `n = 6` only. PROJECT-10 is not complete, and the Mathematical Machine is not complete. A passing test is not a proof.

The accepted review archive has 4,643 entries, 10,150,687 bytes, and SHA-256 `64b819b7727093255a37d544e3a13e8d02e18b05e53ca50dbd5969fea157fa18`.

## Accepted mathematical operations

- The PROJECT-01 core, as a Python library: ordered partitions, cut sets and their inverse, equal-partition classification, and refinement. Its contract is [`../project01_ordered_units/INTERFACE.md`](../project01_ordered_units/INTERFACE.md). It was accepted on 2026-12-17.
- Through the coordinator in real mode: `P01.count` for `n = 6` only. There are 32 ordered partitions of 6, and 4 of them are equal partitions.

Acceptance of the core library is not acceptance of its other operations through the coordinator.

## Accepted native integration

The coordinator launched the approved `project01.exe` twice. Both authorized launches are used. Any further launch needs a new authorization.

| Case | Launches | Result |
|---|---|---|
| R01, unbound control | 0 | Ten stages not run. Status `incomplete` |
| R02, full plan | 1 | `P01.count` completed, nine stages unavailable. Status `incomplete` |
| R03, subset plan | 1 | `P01.count` completed. Status `complete`, for the subset only |

| Identity | Bytes | SHA-256 |
|---|---|---|
| `project01.exe` | 2,451,416 | `97111f0350e86a87c14ba92860c073c260db49d7341be5b9c640cbec8330a9ee` |
| Its manifest | 7,802 | `d54a4ec3c7194a44894a948c9fc1e88ac00073ba5d9f99c0b4e780d3f405fc14` |
| CountRequest | 143 | `a57f3138a8b629f232350520482e23a793c7a1350c7801d9568e9c32160b3216` |
| CountResult | 417 | `36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590` |

| Regression | Tests | Passed | Skipped | Failed |
|---|---|---|---|---|
| Windows, Claude | 474 | 460 | 14 | 0 |
| Linux, ChatGPT | 474 | 469 | 5 | 0 |

The binding is described in [`../project10_integration/P01_BINDING.md`](../project10_integration/P01_BINDING.md).

## Remaining unsupported operations

- `P01.count` for any `n` other than 1, 4, 6, and 12, and any other PROJECT-01 operation, through the coordinator
- `P02.fit-rows`, `P03.merge`, `P04.row1`, `P05.trajectory`, `P05.census`, `P06.arithmetic`, `P07.journey`, `P08.outcome`, and `P09.correspond` in real mode. Their projects are not started in this repository

## Remaining engineering limitations

- Only one coordinator may use a given work root, section root, and anchor. The binding has no lock of its own, and concurrent use is not verified.
- The approved program is a Windows executable. It has run natively on one Windows 11 host. The Linux regression does not run it.
- A bind mount of a directory inside a protected root is not detected.
- The runner does not retain the program's standard output and error.
- Durability against power loss is not claimed.

## Future work that needs a design and the Author's approval

- Any other input or operation of PROJECT-01 through the coordinator
- PROJECT-02 through PROJECT-09, and their integration
- I-20 and §F.8, which remain later gates

This record does not authorize a commit, a tag, a push, a launch, a rebuild, or the next integration.
