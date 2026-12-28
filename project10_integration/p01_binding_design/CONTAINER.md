# PROJECT-10 real-mode P01.count binding pins

**Status: Assignment 37C design data.** These identities are independently held pins. They are constants of the coordinator binding under ED-37B-3. They are not inferred from a request, a supplied manifest, or the caller's configuration. This file does not authorize implementation. The earlier originals are preserved in [`previous/assignment-37/`](previous/assignment-37/), [`previous/assignment-37a/`](previous/assignment-37a/), and [`previous/assignment-37b/`](previous/assignment-37b/). Success witness bytes are unchanged.

## Installed artifact

| Item | Value |
|---|---|
| Version root, relative | `dist/project01/v1.0.0/` |
| Artifact folder | `project01_v1.0.0` |
| Executable relative path | `project01.exe` |
| Sibling manifest | `manifest.json` |
| Artifact files | 25 |
| Version-root files | 26, including the sibling manifest |
| Version-root directories | 4: `project01_v1.0.0/`, `_internal/`, `_internal/integration_design/`, `_internal/integration_design/data/` |
| Version-root members | 30 |
| Folder digest | `6be4e7c3dd10a5d62a0a1c92c4208d79a0a9bdae301487a1f2c1b43b2f83ac82`; SHA-256 of the canonical JSON array, sorted by path, of `path`, `sha256`, and `size` for the 25 artifact files |
| Final manifest | 7,802 bytes; `d54a4ec3c7194a44894a948c9fc1e88ac00073ba5d9f99c0b4e780d3f405fc14` |
| Original candidate digest | `44e8a2c913b90ea1f8af8421efbab7cf5ec05f6f7f92c26e0b0303bd8091e89e` — not the runtime pin |
| `project01.exe` | 2,451,416 bytes; `97111f0350e86a87c14ba92860c073c260db49d7341be5b9c640cbec8330a9ee` |
| Component | `P01` |
| Artifact version | `1.0.0` |
| Interface version | `1.0.0` |
| Schema | `project01.io` `1.0.0` |

Membership includes every ancestor directory. The Assignment 36 first verifier omitted `_internal/integration_design/` and is not the membership rule.

## Trusted roots

| Root | Role |
|---|---|
| Work root | ignored `dist/`, containing the installed version |
| Exclusive real section root | distinct directory outside the version root |
| Real anchor | distinct path outside the section root |
| Fixture section root and anchor | distinct from the real roots; listed in `reserved_roots` |
| Longest `section_root` | 109 characters |
| Longest `work_root` | 106 characters |

The call `approved_root` is the work root. Artifact and manifest lie strictly inside that work root. A fresh run directory is a child of the work root and stays outside the version root.

## p01.n6 container

| Item | Value |
|---|---|
| Ruleset | `p01.n6` |
| Declared N | 6 |
| Rules | 13,929 bytes; `6421f9f09db02abd8263fbbbea59bb6f154723a800bf65a2d80c72af75b081ee` |
| Architecture | 13,969 bytes; `8106058f0463d4ee508afd5445529140019f4e4388bf6dbfe0a07679efefb1bb` |
| CountRequest writer | `in-count`, kind `fixture` |
| CountResult writer | `out-count`, kind `invocation`, component `P01`, command `count` |
| CountRequest section | role `input`, owner `P01`, command `count` |
| CountResult section | role `output`, owner `P01`, command `count` |
| Input ledger stage | `P01.count` |
| Output ledger stage | absent, because the invocation writer has no `to_stage` |
| Contributor sibling and `contributors_sha256` | absent for both sections |
| Input instance id | `in-` plus 32 lowercase hex, allocated by STORE |
| Output instance id | sealed invocation `run_id` |

The approved container bytes remain in `project01_ordered_units/integration_design/data/`. This package does not copy or edit them. Real STORE receives the four container arguments. Real inspection and recover receive the byte-bearing view below, not `p10-test`, not the coordinator container, and not the sorter's `Container` object.

### Byte-bearing view

| Attribute | Value |
|---|---|
| `rule_bytes` | the 13,929 approved bytes |
| `architecture_bytes` | the 13,969 approved bytes |
| `rules_sha256` | the rules digest above |
| `architecture_sha256` | the architecture digest above |
| `index` | `index` of the ready `Container` opened from those bytes |
| `ruleset_id` | `p01.n6` |

## Coordinator container and inventory

| Item | Value |
|---|---|
| Coordinator rules | 15,029; `097581baef26b9c2f3bf2ecaf6a2116f4ee60bda77c56652ca56f1997676f0ee` |
| Coordinator architecture | 14,980; `5bec183fee5864f41f6fc808ed8e8ccb26090647687e736db2964bcf802cfc79` |
| Planned inventory | 6,196; `ae399fa8b2f519e935ffa15b94680ee02afa582311b0c4a6db19a851572bb133` |
| First real position | `P01.count` / `count` / `CountRequest` / `CountResult` |
| Bound request identities | R02 `db81af5f5e6d72daff0848eec54070cc0dc51ea0d6e8d6c14b2a739c2ec88bc2`; R03 `72b6de14fcf915bb4de038f6b54aaba0ea2cb5188e9392dc3e96d7e13c5b6fed` |

The coordinator container encodes `MachineReport`. It is not used to recover real `p01.n6` component records.

## Witnesses

| Document | Bytes | SHA-256 |
|---|---|---|
| `count_n6.request.json` | 143 | `a57f3138a8b629f232350520482e23a793c7a1350c7801d9568e9c32160b3216` |
| `count_n6.result.json` | 417 | `36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590` |
| tagged count_n6 request | — | `3e65662b45d1eb7be9d469a23baab045cc9fe966727c873acec2b08e403fee25` |
| sorted count_n6 result | — | `e93f6d71e02ceaefa5861d72f40ee2cc7b643fa0b37a36e780d1b78ba1c313ac` |
| tagged count_n6 result | — | `5259ac8ea4f2cf6cb2c194d4e7f74951199e0f4a1787a984ce2dd99c6e6d8907` |

The Count row is `n = 6`, `partitions = 32`, `equal_partitions = 4`. Result provenance producer is `P01` `1.0.0` / `1.0.0`. Provenance input is `input.json` with the CountRequest digest. The published result is the 417-byte native witness. The sorted CountResult digest is not the published result.

## Design-data reports

The stand-in run identity `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` is a design-data stand-in used only to SORT a completed-stage report. It is not a live runner allocation. Later tests assert recorded equality of fresh identities. They do not invent those identities in advance.

Pinned design-data identities are [`data/IDENTITIES.txt`](data/IDENTITIES.txt). The 38 negative stand-in reports are pinned in [`negative/IDENTITIES.txt`](negative/IDENTITIES.txt).
