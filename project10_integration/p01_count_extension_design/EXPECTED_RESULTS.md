# P01.count extension: expected results

**Status: approved by the Author on 2026-12-28, with binding clarifications BC-48A-1 and BC-48A-2, and frozen before implementation. Written by Claude. Fixed before implementation.** A later output is compared with this file. This file is not changed to match an output. The bytes are in [`data/`](data/), with fingerprints in [`data/IDENTITIES.txt`](data/IDENTITIES.txt).

## 1. The four cases

| Case | n | Ordered | Equal | Rules SHA-256 | Architecture SHA-256 |
|---|---|---|---|---|---|
| `p01.n1` | 1 | 1 | 1 | `4ed8728253e2d95d960529ff6ec9609eef6b6a10b4fa34c7314fa95b5622c0a5` | `6311cb60b8ecfba1e202396ece63488d59e986d766d2847ef0890e704db8e4a0` |
| `p01.n4` | 4 | 8 | 3 | `2b7ee82c12ffc1289688604322a89a351a590a1f0d282ee4a17fd5838d4e88f4` | `178e905e1bc63ca574950f48d5a4ad62d483d98ffc3a83969c227896b66e163b` |
| `p01.n6`, accepted | 6 | 32 | 4 | `6421f9f09db02abd8263fbbbea59bb6f154723a800bf65a2d80c72af75b081ee` | `8106058f0463d4ee508afd5445529140019f4e4388bf6dbfe0a07679efefb1bb` |
| `p01.n12` | 12 | 2,048 | 6 | `1873cb80940eb3e2cc09172bb66c32c2af65c6ff164a94df8bc1df5e0c1cb385` | `ae2852ce4854f695b8c2aa1612cb7122fe078fb48efb43f2e12dc3ae93142226` |

| Case | Request bytes and SHA-256 | Result bytes and SHA-256 |
|---|---|---|
| `p01.n1` | 143; `d7b0dd48ab1f6fe8dd9245c63759c07363e212ba682a54a93616e62c4a10d96c` | 416; `79253de753e6d49663568fdd1ca6375997c9a609c8bfe2259ab3a8a9b4cf9460` |
| `p01.n4` | 143; `717f0e07531c9c4d6e7046a5c9791dc76c37930be3140a1129760ec6cee994fb` | 416; `5a20633d39c4642ab89ab667d2a1a81e8aca4663ecc1a314c45bd22ad8675bd7` |
| `p01.n6` | 143; `a57f3138a8b629f232350520482e23a793c7a1350c7801d9568e9c32160b3216` | 417; `36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590` |
| `p01.n12` | 144; `05e1efd85a2e3ec53b90bad3e4d5400cd63052a49f0242d2c05c6b05d90c2f02` | 420; `4daccd3e5f12070ac56b18fd72be74cd64e416b8640e5973a87f52f938688d5a` |

The rules are 13,929 bytes and the architecture 13,969 bytes, except for `p01.n12`: 13,941 and 13,981. The `n = 1` result fingerprint equals the one that the executable returned in the Assignment 28 and 30 records.

## 2. Reports

A report names stages, not counts. It holds no `n` and no container name. So for every case:

- a completed full plan gives the accepted R02 report, with one completed stage, nine unavailable, and status `incomplete`;
- a completed subset gives the accepted R03 report, with status `complete` for the subset only;
- the 38 pinned failure reports of the accepted design apply unchanged. All 38 were searched, and none contains an `n`, a container name, or an `n = 6` fingerprint.

A live report differs from the pinned one only in the fields that the accepted design names, such as the run identity. The run's trusted evidence identifies the case by `count_request_sha256`.

## 3. Refusals before any write or launch

Each result is `ConfigurationRefusal`.

| Input | Reason |
|---|---|
| No container pair, or half of one | `incomplete trusted configuration` |
| A pair and any key of another case, or halves of two pairs | `unexpected trusted configuration field` |
| Container bytes that are not the approved bytes of the selected case | `ruleset-not-approved` |
| The request of another approved case | `count request pin mismatch` |
| `n` = 2, 3, 5, 7, 8, 13, 333, or 334 | `count request pin mismatch` |
| `n` = 0 or negative, text, a fraction, no `n`, or a request with sources | `count request pin mismatch` |
| The approved request with different spacing | `count request pin mismatch` |
| A section root of 109 characters with `p01.n12` | `unsafe path` |
| A new case with a section root or anchor that is not in that case's own folder, empty or not | `unsafe path` |
| A new case inside another case folder, or below a folder with a `ledger` or `sections` entry | `unsafe path` |
| `n = 6` inside the folder of a new case, ED-48A-2 | `unsafe path` |
| A `reserved_roots` member that is not text | `malformed trusted configuration` |

The request is trusted configuration, so an unsupported `n` and an invalid `n` get the same reason. The mathematics still distinguishes them: 5 is a valid input that is not supported, and 0 is not a valid input.

## 4. Results that are refused after a launch

| Output for the selected case | Execution | Reason |
|---|---|---|
| The genuine result of another case | `invalid-output` | `publication not attempted`. The runner already refuses it, because it names another request |
| A count of 0, for example one less than the correct 1 for `n = 1` | `invalid-output` | `publication not attempted`. A count must be positive |
| Another case's count row, with this case's request named | `ok` | `count row mismatch` |
| Any other wrong positive count, no row, or two rows | `ok` | `count row mismatch` |
| The correct row in a valid but different document, such as an added empty `sources` | `ok` | `output witness mismatch` |

The coordinator's own provenance check stays as a second check. The other failures and their order are those of the accepted design, N01 to N11.

### A case, request, or view that changes during a run, BC-48A-1

| Change | Before the plan is admitted | Afterwards |
|---|---|---|
| Another approved case | `ConfigurationRefusal`, `count request pin mismatch` | `TrustRefusal`, `count request pin mismatch` |
| A record that is not approved | `ConfigurationRefusal`, `wrong container` | `TrustRefusal`, `count case not approved` |
| Another container view | `ConfigurationRefusal`, `wrong container` | `TrustRefusal`, `count case not approved` |

No later STORE, prepare, or execute follows, and no report is returned. Entries that were already verified stay. An earlier refusal keeps its reason.

## 5. Stores

| Event | Expected |
|---|---|
| First run of a case in an empty store | Two entries: request, then result |
| Second run of the same case | Four entries. Earlier bytes unchanged |
| A new case pointed at another case's store, empty or used | `ConfigurationRefusal`, `unsafe path`, no launch, nothing written |
| Another case's entries inside a correctly named folder | `TrustRefusal`, `cross-mode or foreign ledger`, no launch, nothing written |
| Another case's anchor copied into a correctly named folder | `TrustRefusal`: the pair does not match the ledger |

### Recovery

| Call | Accepted `recover`, unchanged | `recover_count` |
|---|---|---|
| Own case, sections requested | The stored bytes | The same bytes |
| Own case, nothing requested | An empty list | An empty list, after the whole ledger was checked against the case |
| Another case, a section requested | `TrustRefusal` | Refused |
| **Another case, nothing requested** | **An empty list. This proves nothing about the case** | **Refused** |
| An unknown case name | Not applicable | `ConfigurationRefusal`, `wrong container` |

The Assignment 48 text said that recovery with another case's view is always refused. That was wrong, as ChatGPT showed and `review/RECOVERY_PROBE_48A.txt` confirms.

## 6. Design check

These expectations were fixed first and then compared with the accepted Python code. The fingerprints of each case were put in memory only, and a stand-in supplied the output. No process was started and no project file was changed. All four cases gave the expected reports, stores, second runs, recoveries, and refusals. The comparison corrected two statements of the first draft: section 4 now says that the runner refuses another case's result first, and that a count of 0 is `invalid-output`. This is not an implementation and not a native verification.
