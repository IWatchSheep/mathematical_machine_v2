# PROJECT-10 real-mode P01.count binding pins

**Status: Assignment 37 design data.** These identities are independently held pins. They are not inferred from a request or from a supplied manifest. This file does not authorize implementation.

## Installed artifact

| Item | Value |
|---|---|
| Version root, relative | `dist/project01/v1.0.0/` |
| Artifact folder | `project01_v1.0.0` |
| Executable relative path | `project01.exe` |
| Sibling manifest | `manifest.json` |
| Artifact files | 25 |
| Version-root files | 26, including the sibling manifest |
| Version-root directories | 4 |
| Folder digest | `6be4e7c3dd10a5d62a0a1c92c4208d79a0a9bdae301487a1f2c1b43b2f83ac82` |
| Final manifest | 7,802 bytes; `d54a4ec3c7194a44894a948c9fc1e88ac00073ba5d9f99c0b4e780d3f405fc14` |
| Original candidate digest | `44e8a2c913b90ea1f8af8421efbab7cf5ec05f6f7f92c26e0b0303bd8091e89e` — not the runtime pin |
| `project01.exe` | 2,451,416 bytes; `97111f0350e86a87c14ba92860c073c260db49d7341be5b9c640cbec8330a9ee` |
| Component | `P01` |
| Artifact version | `1.0.0` |
| Interface version | `1.0.0` |
| Schema | `project01.io` `1.0.0` |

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

The approved container bytes remain in `project01_ordered_units/integration_design/data/`. This package does not copy or edit them.

## Coordinator container and inventory

| Item | Value |
|---|---|
| Coordinator rules | 15,029; `097581baef26b9c2f3bf2ecaf6a2116f4ee60bda77c56652ca56f1997676f0ee` |
| Coordinator architecture | 14,980; `5bec183fee5864f41f6fc808ed8e8ccb26090647687e736db2964bcf802cfc79` |
| Planned inventory | 6,196; `ae399fa8b2f519e935ffa15b94680ee02afa582311b0c4a6db19a851572bb133` |
| First real position | `P01.count` / `count` / `CountRequest` / `CountResult` |

## Witnesses

| Document | Bytes | SHA-256 |
|---|---|---|
| `count_n6.request.json` | 143 | `a57f3138a8b629f232350520482e23a793c7a1350c7801d9568e9c32160b3216` |
| `count_n6.result.json` | 417 | `36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590` |
| tagged count_n6 request | — | `3e65662b45d1eb7be9d469a23baab045cc9fe966727c873acec2b08e403fee25` |
| sorted count_n6 result | — | `e93f6d71e02ceaefa5861d72f40ee2cc7b643fa0b37a36e780d1b78ba1c313ac` |
| tagged count_n6 result | — | `5259ac8ea4f2cf6cb2c194d4e7f74951199e0f4a1787a984ce2dd99c6e6d8907` |

The Count row is `n = 6`, `partitions = 32`, `equal_partitions = 4`. Result provenance producer is `P01` `1.0.0` / `1.0.0`. Provenance input is `input.json` with the CountRequest digest.

## Design-data reports

The stand-in run identity `aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa` is a design-data stand-in used only to SORT a completed-stage report. It is not a live runner allocation. Later tests assert recorded equality of fresh identities. They do not invent those identities in advance.

Pinned design-data identities are [`data/IDENTITIES.txt`](data/IDENTITIES.txt).
