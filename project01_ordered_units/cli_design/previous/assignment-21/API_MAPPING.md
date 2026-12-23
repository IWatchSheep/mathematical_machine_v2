# PROJECT-01 command-line API mapping

**Status: Assignment 21 design only.** This file names the accepted APIs a later command-line adapter would use. No command-line Python is written in this assignment.

## Accepted PROJECT-01 library

| API | Use |
|---|---|
| `wrap` | One call after pin selection. Returns `WrapperOutcome` |
| `TrustedPin` | Explicit container identity, bytes, and digests |
| `NormalizationContext` | Runner `run_id` from the working-directory segment |
| `APPROVED_PINS` | Read-only four-pin inventory of declared `N` and trusted digests |
| `LOCAL_MARKER` | `ffffffffffffffffffffffffffffffff`. Refused as a runner `run_id` |

The adapter does not import `core.py` for mathematics. The wrapper remains the only mathematical adapter.

## INFRA-01

| API | Use |
|---|---|
| `decode_document` | Bootstrap admission used only to obtain request `n` values |
| `fault` / `rejection_package` | Unknown-command and internal error documents, through the wrapper outcome or the same factory |
| `BYTE_LIMIT` | Bounded read and oversize refusal, 1,048,576 |

The adapter does not encode a successful result. The wrapper returns canonical result bytes.

## INFRA-02

| API | Use |
|---|---|
| `Runner.prepare` | Fresh directory, `input.json`, 32-hex `run_id` |
| `Runner.execute` | Child argv: executable, command, `--input`, input path, `--output`, partial path |
| `lexical_absolute` / `open_ordinary` / `create_exclusive` / directory identity | Path contract, bounded ordinary read, exclusive writes |
| `Runner.publish` | Later publication of `output.json`. The child does not publish |

The child arguments after the executable are five tokens. Standard output and standard error are not the result.

## INFRA-03

| API | Use |
|---|---|
| `check` / `generate` / `registry_for` | Bootstrap request registry for pin selection |
| `read_rules` | Admit trusted rule bytes before GENERATE |

TAG, SORT, and result registries remain inside `wrap`.

## Trusted pin files

| Declared N | Rule set | Rules SHA-256 | Architecture SHA-256 |
|---|---|---|---|
| 1 | `p01.n1` | `4ed8728253e2d95d960529ff6ec9609eef6b6a10b4fa34c7314fa95b5622c0a5` | `6311cb60b8ecfba1e202396ece63488d59e986d766d2847ef0890e704db8e4a0` |
| 4 | `p01.n4` | `2b7ee82c12ffc1289688604322a89a351a590a1f0d282ee4a17fd5838d4e88f4` | `178e905e1bc63ca574950f48d5a4ad62d483d98ffc3a83969c227896b66e163b` |
| 6 | `p01.n6` | `6421f9f09db02abd8263fbbbea59bb6f154723a800bf65a2d80c72af75b081ee` | `8106058f0463d4ee508afd5445529140019f4e4388bf6dbfe0a07679efefb1bb` |
| 12 | `p01.n12` | `1873cb80940eb3e2cc09172bb66c32c2af65c6ff164a94df8bc1df5e0c1cb385` | `ae2852ce4854f695b8c2aa1612cb7122fe078fb48efb43f2e12dc3ae93142226` |

The design-data files remain `../integration_design/data/p01.nN.rules.json` and `p01.nN.architecture.json`. Packaging, when later authorized, copies those trusted bytes. It does not invent new pins.

## PROJECT-10

Real `P01.count` binding remains a later coordinator extension. T01 is unchanged. The coordinator does not import the PROJECT-01 core.
