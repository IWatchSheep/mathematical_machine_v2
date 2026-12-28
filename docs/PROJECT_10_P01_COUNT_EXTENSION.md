# PROJECT-10 integration record: native P01.count, n = 1, 4, and 12

**Status: accepted by the Author on 2026-12-28, after ChatGPT's independent review of Assignment 50.** The acceptance covers `P01.count` for `n` = 1, 4, and 12 only. It stands beside the earlier acceptance for `n = 6`, whose record is [`PROJECT_10_P01_COUNT_INTEGRATION.md`](PROJECT_10_P01_COUNT_INTEGRATION.md). PROJECT-10 is not complete. A passing test is not a proof.

**One procedural exception belongs to this acceptance.** Assignment 50 did not fully follow its procedure. The Author accepted the deviation P50-01 as a documented exception. It does not authorize similar deviations. The record is [`NONCONFORMANCE_P50_01.md`](NONCONFORMANCE_P50_01.md).

## What is accepted, and how it was shown

| Scope | State | Basis |
|---|---|---|
| Native `P01.count`, `n` = 1, 4, 12, through the coordinator | Accepted 2026-12-28 | Six native launches, Assignment 50 |
| Native `P01.count`, `n = 6` | Accepted 2026-12-27, unchanged | Two native launches, Assignment 39 |
| The offline implementation, with its refusals, changed bindings, and recovery | Accepted 2026-12-28 | Assignments 49 and 49A, stand-in processes only |
| Everything else in PROJECT-10 | Not accepted, not started | See the last section |

The design is [`../project10_integration/p01_count_extension_design/`](../project10_integration/p01_count_extension_design/). It was frozen before the code. The map from design to code is [`../project10_integration/P01_COUNT_EXTENSION.md`](../project10_integration/P01_COUNT_EXTENSION.md), with the amendment in [`../project10_integration/P01_COUNT_EXTENSION_49A.md`](../project10_integration/P01_COUNT_EXTENSION_49A.md). Those two files keep the wording they had when they were reviewed, which says that acceptance is still open. This record gives the current state.

## Mathematical results

| n | Ordered partitions | Equal partitions | Request, bytes and SHA-256 | Result, bytes and SHA-256 |
|---|---|---|---|---|
| 1 | 1 | 1 | 143, `d7b0dd48ab1f6fe8dd9245c63759c07363e212ba682a54a93616e62c4a10d96c` | 416, `79253de753e6d49663568fdd1ca6375997c9a609c8bfe2259ab3a8a9b4cf9460` |
| 4 | 8 | 3 | 143, `717f0e07531c9c4d6e7046a5c9791dc76c37930be3140a1129760ec6cee994fb` | 416, `5a20633d39c4642ab89ab667d2a1a81e8aca4663ecc1a314c45bd22ad8675bd7` |
| 12 | 2048 | 6 | 144, `05e1efd85a2e3ec53b90bad3e4d5400cd63052a49f0242d2c05c6b05d90c2f02` | 420, `4daccd3e5f12070ac56b18fd72be74cd64e416b8640e5973a87f52f938688d5a` |

Claude and ChatGPT each listed the partitions independently and found the same counts.

## The six launches

The program was the approved `project01.exe`, 2,451,416 bytes, SHA-256 `97111f0350e86a87c14ba92860c073c260db49d7341be5b9c640cbec8330a9ee`. The launches were made one after the other. Each one returned exit code 0, without findings. **All six authorizations are used.** Any further launch needs a new one.

| Launch | n | Request | Run identity | Machine status |
|---|---|---|---|---|
| 1 | 1 | R02, full plan | `7966c6c110347cf122a7aa82364cc043` | `incomplete`: one stage completed, nine unavailable |
| 2 | 1 | R03, subset | `9aad76f75b7567de311a48b9032f876f` | `complete`, for the subset only |
| 3 | 4 | R02, full plan | `d93769925d931eb922ce0e0680830221` | `incomplete`: one stage completed, nine unavailable |
| 4 | 4 | R03, subset | `b97b03dd20c2ba5b2f42a4b0c2dfea6b` | `complete`, for the subset only |
| 5 | 12 | R02, full plan | `1113d2abbb2b589a7c69ecf0f6ace602` | `incomplete`: one stage completed, nine unavailable |
| 6 | 12 | R03, subset | `828bc00a31b59013f9889e769ed23559` | `complete`, for the subset only |

An unbound control ran first. It started no process and gave the exact approved report.

## Stores and recovery

The Author chose one store per case. R02 started with an empty store. R03 was given the pair held from R02 and continued that store.

| n | After R02: entries, head | After R03: entries, head |
|---|---|---|
| 1 | 2, `1fdb9764227031910fc519c83ccd593b6000df687d1081ec0c0cc57363b0ea25` | 4, `1734e331686cb1ccb3b0687215107da6ea502236c6f09bab4aa0e62cb27beb91` |
| 4 | 2, `1f4722c3982e934d3c7b9a3cda441b1ec48ce531557fa9884af1c4576938af56` | 4, `1a1285d63767152f1a2da2f0dde19d7127f5096c60b7ab6f214d3ac55f801e08` |
| 12 | 2, `ba886f6d52d04a5c3d96317465de0f07022d20a09ce230fd67f7cef401f81aa1` | 4, `dd554b4f2cd19ac6aaa47d2cb40ec7b029c61b5474b9989c21af70653ed16441` |

Each R03 left the earlier entries and stored sections unchanged. After every launch the held pair, the anchor file, and the ledger agreed, and `recover_count` returned the exact bytes of every stored section. A store named as another case was refused.

## Independent review

ChatGPT checked the saved evidence with its own script, 385 checks, and repeated recovery on copies of the six stores: 18 sections recovered exactly and 36 requests under another case refused. It did not observe the Windows processes or the installed program directly.

| Reference | Bytes | SHA-256 |
|---|---|---|
| Reviewed Assignment 50 archive, 7,839 entries | 20,140,032 | `e86c8ad27a05503c4428f200ae72ca542f364daea594032fe268a08189ddcc7d` |
| Reviewed Assignment 49A archive, 7,650 entries | 19,870,861 | `a27a6b19df473bea72eb41e9d8dce817bf8cf57c47756de927bdde9ea93aa8a4` |
| ChatGPT's Assignment 50 review package | 31,262 | `9207635c98b06b0ec0d11ec3f6a00716ceb477f2bc0a1debae3b4b319dafb9e7` |
| `INDEPENDENT_REVIEW_50.md` in that package | 6,964 | `b09f99e2cbcc136e10f46394cd7ee1cb4927810e687fdac32084739fb2bd9b30` |

The raw evidence is in the review archives. It is not in Git.

| Regression | Tests | Passed | Skipped | Failed |
|---|---|---|---|---|
| Windows, Claude | 609 | 595 | 14 | 0 |
| Linux, ChatGPT | 609 | 604 | 5 | 0 |

The regression uses stand-in processes. It does not run the approved program.

## Limits, and what remains

- Each new case was run natively twice, on one Windows 11 host.
- No other `n`, no prime `n`, and no concurrent use has been shown.
- The runner does not keep the program's standard output and error.
- The engineering limits in the `n = 6` record also apply here.
- Every other PROJECT-01 operation through the coordinator, PROJECT-02 through PROJECT-09 and their integration, I-20, and §F.8 remain open. Each needs its own design and the Author's approval.

This record does not authorize a commit, a tag, a push, a launch, a rebuild, or the next integration.
