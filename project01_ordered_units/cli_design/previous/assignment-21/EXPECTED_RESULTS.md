# PROJECT-01 command-line expected results

**Status: Assignment 21 design expected results.** These values come from the approved integration witnesses and from a second reading of the runner contract. They are not outputs of a command-line program. No command-line program exists. This file is not revised to match a later program.

The mathematical listings remain those of [`../design/EXPECTED_RESULTS.md`](../design/EXPECTED_RESULTS.md). The library witness identities remain those of [`../integration_design/EXPECTED_RESULTS.md`](../integration_design/EXPECTED_RESULTS.md). `IDENTITIES.json` SHA-256 remains `2fc609a6601b844a88b1c5342e29f34223fddb7e0f0438a247770ce8ce39d0fd`.

## 1. Independent constructions retained

`partitions(n) = 2^(n-1)`. `equal_partitions(n) = τ(n)`. The composition listing for `N = 1` through `8` has 255 lines and SHA-256 `de09f5f9341c9b138a5732d54b77bd9bfd24be93a122aa06d63c91855c4188ad`. The equal-partition listing has 20 lines and SHA-256 `f00a9f6de1db98852416d0b99c7c69802d3e9b5089ea31aac90f6ac57a633704`.

Count `n = 6` remains `partitions = 32`, `equal_partitions = 4`. Count `n = 1` remains `1` and `1`. A positive nondivisor remains `EqualAbsence`, exit 0, reason `d does not divide n`.

## 2. Success witnesses for a later process test

A later process test places each request witness at `input.json` in a fresh directory whose basename is 32 lowercase hex digits, invokes the five-token argv contract, and compares `output.json.partial` with the matching result witness. Result provenance `inputs[0].sha256` equals the raw request-witness SHA-256. Empty `sources` stay omitted.

| Command | Request witness | Request SHA-256 | Result witness | Result SHA-256 | Pin |
|---|---|---|---|---|---|
| `count` | `count_n6.request.json` | `a57f3138a8b629f232350520482e23a793c7a1350c7801d9568e9c32160b3216` | `count_n6.result.json` | `36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590` | `p01.n6` |
| `count` | `count_n1.request.json` | `d7b0dd48ab1f6fe8dd9245c63759c07363e212ba682a54a93616e62c4a10d96c` | `count_n1.result.json` | `79253de753e6d49663568fdd1ca6375997c9a609c8bfe2259ab3a8a9b4cf9460` | `p01.n1` |
| `describe` | `describe_n4_cut2.request.json` | `ff559ce8a147956712c21d3a9e711712eac970446f2a1fa918b76ec973bffaa5` | `describe_n4_cut2.result.json` | `ec14ee9bcf3081030839c23a3c079387a4822a08c94f250a35f8af5ca879089b` | `p01.n4` |
| `describe` | `describe_comp_31.request.json` | `6396c17b16cb87884b75050d4068d15d2ed7cc8a49a2d149fb352b2392708840` | `describe_comp_31.result.json` | `a8a63a23a9194dbf0f9f6661c7032a7add055293975edfd68a816e8c33f35ac4` | `p01.n4` |
| `equal-partitions` | `equal_n6.request.json` | `cd15fcb4a17d06ca44a44a722cb5769514b060e880a5bd868d2752c17267a96c` | `equal_n6.result.json` | `5322c239c3269cb0cbdee7b3ce043fc13dbbd60b5525fd62fa01242572a450a7` | `p01.n6` |
| `equal-partitions` | `equal_n4_d3.request.json` | `b5fc6554fa675eadd59f6f4557631e96db1c2dfa889189fb198b55fbd8fed00f` | `equal_n4_d3.result.json` | `4bdd3430068bc2433be2103be9ae75d89347ade154f1e771f041e9554fcd6417` | `p01.n4` |
| `refine` | `refine_n4.request.json` | `8b6ee48159dd1aa100d10e5b2f7934730a50136ebffb8a78891e2876b102ff37` | `refine_n4.result.json` | `7ea6b17b18430032e7e4575f1e76d05c242b3079545eabbf272eef7a4b76ce77` | `p01.n4` |
| `join-meet` | `joinmeet_n12.request.json` | `a6201859ae7aaac47ae706d94c011c4f2c9a03994546864181596a53ea9c6ec7` | `joinmeet_n12.result.json` | `ef8284ecd0ced9f599a9e0f7ae7397ca34f810c3751ed8611848bb9bbcf73e9e` | `p01.n12` |

`describe_comp_31` is the composition-only case. Its chain size is `3 + 1 = 4`. `equal_n4_d3` is the positive nondivisor. Exit 0. The result contains one `EqualAbsence` row and empty chain tables.

The child does not create `output.json`. A later runner test, not this design stage, publishes that name.

## 3. Argv, command, directory, and path refusals

| Case | Outcome |
|---|---|
| four tokens after the executable | exit 1, nothing trusted written |
| six tokens after the executable | exit 1, nothing trusted written |
| `--output` before `--input` | exit 1, nothing trusted written |
| `--in` or `--out` instead of the exact flags | exit 1, nothing trusted written |
| unknown command `describe-all` with otherwise valid argv and paths | exit 2, error document on the partial path, `problems.csv` present |
| working-directory basename `not-a-run-id` | exit 1, nothing trusted written |
| working-directory basename `ffffffffffffffffffffffffffffffff` | exit 1, nothing trusted written |
| `--output` ending in `output.json` | exit 1, nothing trusted written |
| `--input` ending in `request.json` | exit 1, nothing trusted written |
| input path with a backslash | exit 1, nothing trusted written |
| missing `input.json` | exit 1 |
| preexisting `output.json.partial` | exit 1, no trusted success |
| preexisting `output.json` | exit 1, no trusted success |
| preexisting `problems.csv` | exit 1, no trusted success |
| input path that is a link, where the platform can create one | exit 1 |

Windows symlink privilege refusal is not a pass. A skipped link case is recorded as not run.

## 4. Pin selection and admission

| Case | Outcome |
|---|---|
| count `n = 1` | pin `p01.n1`, exit 0, witness result |
| describe `n = 4` | pin `p01.n4`, exit 0, witness result |
| count `n = 6` | pin `p01.n6`, exit 0, witness result |
| join-meet `n = 12` | pin `p01.n12`, exit 0, witness result |
| describe compositions summing to 4 | pin `p01.n4`, exit 0 |
| count `n = 8` | exit 2, unsupported trusted-container scope, core not called |
| count `n = 333` or `n = 334` under the four production pins | exit 2, unsupported trusted-container scope |
| describe chains with mixed `n = 4` and `n = 6` | exit 2, unsupported trusted-container scope |
| count `n = 0` | exit 2, INFRA-01 `POS` refusal |
| count `n` as JSON `6.0` | exit 2, INFRA-01 float refusal |
| request document of 1,048,577 bytes | exit 2, exchange byte-limit refusal |
| `joinmeet_n12_src` | exit 2, no-source pilot |
| request-supplied digest that does not match a pin | ignored as authority; pin comes from admitted `n` and trusted files |
| missing trusted pin file or digest mismatch | exit 1, wrap not called |

A labeled test-only pin for `n = 333` or `n = 334` is not a production pin and is not admitted by this command-line design.

## 5. Write failures and partial evidence

| Case | Outcome |
|---|---|
| success write to the partial path fails | exit 1, no claimed success |
| input-refusal error-document write fails | exit 1, not claimed as exit 2 |
| input-refusal CSV write fails after the error document was written | exit 1, not claimed as exit 2; partial evidence may remain |
| internal failure with a successful error-document write | exit 1 |
| internal failure with a failed error-document write | exit 1 |
| child asked to treat stdout as the result | stdout is ignored; the partial file is the result |

No case claims a trusted success from a truncated or unpublished document.

## 6. Decode equality used by pin selection

Assignment 21 recorded `review/CLI_ADMISSION_PROBE_21.txt`. The five generated request bundles have the same field types for all four pins. Each of the nine request witnesses, count `n = 0`, count `n = 8`, and a JSON float, decodes to the same Document or Rejection class against all four generated request registries. That observation supports bootstrap decode. It is not command-line acceptance.

## 7. Checks not run because this assignment is design only

Command-line process tests, executable artifact tests, real subprocess invocation through INFRA-02, real `P01.count` publication, I-20, checkpoint A, and §F.8 were not run. That absence is not a pass. Fixture complete is not real complete.
