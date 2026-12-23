# PROJECT-01 command-line API mapping

**Status: Assignment 21A design corrections.** This file names the accepted APIs a later command-line adapter would use. No command-line Python is written in this assignment.

## Accepted PROJECT-01 library

| API | Use |
|---|---|
| `wrap` | One call after pin selection, or one call for an unknown command. Returns `WrapperOutcome` |
| `WrapperOutcome` | Exact `status`, and the matching byte fields |
| `TrustedPin` | Explicit container identity, bytes, and digests |
| `NormalizationContext` | Runner `run_id` from the working-directory segment |
| `APPROVED_PINS` | Read-only four-pin inventory of declared `N` and trusted digests |
| `LOCAL_MARKER` | `ffffffffffffffffffffffffffffffff`. Refused as a runner `run_id` by ED-21-2 |

The adapter does not import `core.py` for mathematics. The wrapper remains the only mathematical adapter.

## INFRA-01

| API | Use |
|---|---|
| `decode_document` | Bootstrap admission used only to obtain request `n` values. Exact `Document`, `Rejection`, or `RegistryFault` |
| `Document.payload` | Must be exactly `Tagged` of the expected request bundle |
| `fault` / `rejection_package` | Pre-wrap internal reports: `fault("type-constraint", "/cli", message=<stable safe text>)`. Never `fault("registry", ...)` |
| `BYTE_LIMIT` | Exchange oversize refusal, 1,048,576. The CLI-local read cap is 1,048,577 |

The adapter does not encode a successful result. The wrapper returns canonical result bytes.

## INFRA-02

| API | Use |
|---|---|
| `Runner.prepare` | Fresh directory, `input.json`, 32-hex `run_id`. Allocation does not exclude all-`ff` |
| `Runner.execute` | Child argv, then after verified exit 0 promotes `output.json.partial` to run-directory `output.json` |
| `Runner.publish` | Later sealed snapshot write to a separate permitted destination. Not the run-directory promotion. Work-directory destinations are forbidden |
| `lexical_absolute` | Untouched argv spellings and generated forward-slash paths |
| `parent_path` | Parent of a lexical absolute path |
| `file_identity` | Physical identity tuple, `None`, or `UNKNOWN`. Requires a `lexical_absolute` string |
| `same_identity` | Lexical comparison only. Not the physical parent check |
| `inspect_path` / `walk_ancestors` / `open_ordinary` | Ordinary directory and file checks. `open_ordinary` does not open |
| CLI-local bounded read | Length-limited binary read up to 1,048,577. Not `read_ordinary` |
| `create_exclusive` | `None` on success, finding string otherwise. Does not itself check ancestors |

The child arguments after the executable are five tokens. Standard output and standard error are not the result. The child calls neither `Runner.execute` nor `Runner.publish`. Child exit 0 is not runner `ok`.

Native Windows cwd may contain backslashes. The adapter converts only that OS spelling to forward slashes for identity comparison. Argv paths are not rewritten.

## INFRA-03

| API | Use |
|---|---|
| `check` | All four pins. Success is exactly `CheckReport` with `passed is True` |
| `read_rules` | Bootstrap rule bytes. Success is exactly `Document` |
| `generate` | Mapping of bundle name to schema |
| `registry_for` | One-schema registry for the command request bundle |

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
