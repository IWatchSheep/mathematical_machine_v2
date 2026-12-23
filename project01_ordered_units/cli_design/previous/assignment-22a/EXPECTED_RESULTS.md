# PROJECT-01 command-line expected results

**Status: Assignment 21A design expected results, amended by ED-21A-5.** These values come from the approved integration witnesses and from a second reading of the runner contract. The Assignment 21A originals are preserved in [`previous/assignment-21a/EXPECTED_RESULTS.md`](previous/assignment-21a/EXPECTED_RESULTS.md). ED-21A-5 corrects the overflow composition-sum row and adds the both-alternatives vector. The Author accepted that amendment on 2026-12-23 and authorized Assignment 22.

The mathematical listings remain those of [`../design/EXPECTED_RESULTS.md`](../design/EXPECTED_RESULTS.md). The library witness identities remain those of [`../integration_design/EXPECTED_RESULTS.md`](../integration_design/EXPECTED_RESULTS.md). `IDENTITIES.json` SHA-256 remains `2fc609a6601b844a88b1c5342e29f34223fddb7e0f0438a247770ce8ce39d0fd`.

Each later process vector records exit, files, wrap-call count, and whether mathematics can run. Test-only injections are distinct from real I/O observations.

## 1. Independent constructions retained

`partitions(n) = 2^(n-1)`. `equal_partitions(n) = τ(n)`. The composition listing for `N = 1` through `8` has 255 lines and SHA-256 `de09f5f9341c9b138a5732d54b77bd9bfd24be93a122aa06d63c91855c4188ad`. The equal-partition listing has 20 lines and SHA-256 `f00a9f6de1db98852416d0b99c7c69802d3e9b5089ea31aac90f6ac57a633704`.

Count `n = 6` remains `partitions = 32`, `equal_partitions = 4`. Count `n = 1` remains `1` and `1`. A positive nondivisor remains `EqualAbsence`, exit 0, reason `d does not divide n`.

## 2. Success witnesses for a later process test

A later process test places each request witness at `input.json` in a fresh directory whose basename is 32 lowercase hex digits, invokes the five-token argv contract, and compares `output.json.partial` with the matching result witness. Result provenance `inputs[0].sha256` equals the raw request-witness SHA-256. Empty `sources` stay omitted. Wrap is called once. Mathematics may run.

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

The child does not create `output.json`. After a verified child exit 0, a later runner test, not this design stage, has `Runner.execute` promote that name. `Runner.publish` is a later separate destination write.

## 3. Argv, command, directory, and path refusals

| Case | Exit | Files | Wrap calls | Math |
|---|---|---|---|---|
| four tokens after the executable | 1 | nothing trusted written | 0 | no |
| six tokens after the executable | 1 | nothing trusted written | 0 | no |
| `--output` before `--input` | 1 | nothing trusted written | 0 | no |
| `--in` or `--out` instead of the exact flags | 1 | nothing trusted written | 0 | no |
| unknown command `describe-all` with otherwise valid argv and paths | 2 | error document on the partial path, `problems.csv` present; input unread | 1 | no |
| working-directory basename `not-a-run-id` | 1 | nothing trusted written | 0 | no |
| controlled directory basename `ffffffffffffffffffffffffffffffff` | 1 | nothing trusted written | 0 | no |
| `--output` ending in `output.json` | 1 | nothing trusted written | 0 | no |
| `--input` ending in `request.json` | 1 | nothing trusted written | 0 | no |
| input path with a backslash | 1 | nothing trusted written | 0 | no |
| missing `input.json` | 1 | nothing trusted written | 0 | no |
| preexisting `output.json.partial` | 1 | stale entry preserved; no trusted success | 0 | no |
| preexisting `output.json` | 1 | stale entry preserved; no trusted success | 0 | no |
| preexisting `problems.csv` | 1 | stale entry preserved; no trusted success | 0 | no |
| preexisting dangling name at a write path, where the platform can create one | 1 | stale entry preserved | 0 | no |
| input path that is a link, where the platform can create one | 1 | nothing trusted written | 0 | no |
| hard-linked `input.json`, where the platform can create one | 1 | nothing trusted written | 0 | no |
| parent of `--input` or `--output` is not the working directory | 1 | nothing trusted written | 0 | no |
| native Windows cwd spelling used only for identity, argv still forward-slash | success path if otherwise valid | as the success witness | 1 | yes |
| Windows case alias of the same directory | success path if physical identity matches | as the success witness | 1 | yes |
| linked ancestor, where the platform can create one | 1 | nothing trusted written | 0 | no |
| `file_identity` unavailable | 1 | nothing trusted written | 0 | no |
| path longer than the accepted `MAX_PATH` | 1 | nothing trusted written | 0 | no |

Windows symlink privilege refusal is not a pass. A skipped link case is recorded as not run. A native Windows cwd observation is a real I/O observation. A forced identity-unavailable result is a test-only injection.

The all-`ff` directory is a controlled marker test. It is not evidence that the accepted runner cannot allocate that `RUN`.

## 4. Bounded read

| Case | Read count | Later outcome | Wrap calls | Math |
|---|---|---|---|---|
| ordinary file of exactly 1,048,576 bytes | 1,048,576 | original bytes preserved; wrap and decode classify those bytes | 1 if pin selection returns a pin | only if those bytes are an admitted request |
| request document of 1,048,577 bytes | 1,048,577 | exit 2, exchange byte-limit refusal; no truncated success | 1 | no |
| ordinary file larger than 1,048,577 bytes | 1,048,577 | exit 2, exchange byte-limit refusal; remaining bytes unread | 1 | no |
| accepted `read_ordinary(path, 1048576)` on a 2 MiB ordinary file | not the CLI bound | independent probe observation: 2,097,152 bytes returned | not a CLI run | no |

The 2 MiB `read_ordinary` observation is expected evidence of the difference from the required CLI-local bound. It is not a runner defect to fix.

## 5. Pin selection and admission

| Case | Exit | Pin / wrap | Math |
|---|---|---|---|
| count `n = 1` | 0 | `p01.n1`, wrap 1 | yes |
| describe `n = 4` | 0 | `p01.n4`, wrap 1 | yes |
| count `n = 6` | 0 | `p01.n6`, wrap 1 | yes |
| join-meet `n = 12` | 0 | `p01.n12`, wrap 1 | yes |
| describe compositions summing to 4 | 0 | `p01.n4`, wrap 1 | yes |
| describe two chains both `n = 4` | 0 | one distinct `N`, `p01.n4`, wrap 1 | yes |
| describe chains with mixed `n = 4` and `n = 6` | 2 | bootstrap then wrap 1; unsupported trusted-container scope | no |
| describe empty chain list | 2 | bootstrap then wrap 1 | no |
| describe chains and compositions both present | 2 | wrap 1; both-alternatives refusal | no |
| describe composition whose sum has more than 100 digits | 1 | bootstrap then wrap 1; internal-failure representability guard | no |
| count `n = 8` | 2 | bootstrap then wrap 1; unsupported trusted-container scope | no |
| count `n = 333` or `n = 334` under the four production pins | 2 | wrap 1; unsupported trusted-container scope | no |
| count `n = 0` | 2 | bootstrap then wrap 1; INFRA-01 `POS` refusal | no |
| count `n` as JSON `6.0` | 2 | bootstrap then wrap 1; INFRA-01 float refusal | no |
| unknown metadata field | 2 | decode Rejection, wrap 1 | no |
| `joinmeet_n12_src` | 2 | wrap 1; no-source pilot | no |
| request-supplied digest that does not match a pin | ignored as authority | pin comes from admitted `n` and trusted files; wrap 1 | as the admitted request |
| missing trusted pin file or digest mismatch | 1 | wrap 0 | no |
| failed bootstrap CHECK | 1 | wrap 0 | no |
| failed non-bootstrap CHECK | 1 | wrap 0 | no |
| unknown or missing request registry | 1 | wrap 0 | no |
| bootstrap `RegistryFault` | 1 | wrap 0 | no |
| decode result that is not `Document`, `Rejection`, or `RegistryFault` | 1 | wrap 0 | no |
| `Document` whose payload is not the expected `Tagged` request bundle | 1 | wrap 0 | no |

A labeled test-only pin for `n = 333` or `n = 334` is not a production pin and is not admitted by this command-line design. One observed result does not by itself prove one wrap call. The later test records the wrap-call count.

CHECK, registry, and unexpected-type cases that cannot be produced from the frozen pin files are test-only injections. They are not observations of a defect in the accepted codec or sorter.

## 6. Write failures, outcome shape, and partial evidence

| Case | Exit | Files | Wrap calls | Math |
|---|---|---|---|---|
| success write to the partial path fails | 1 | incomplete bytes may remain; no claimed success; no overwrite | 1 | yes, then write failed |
| success close fails after write | 1 | evidence preserved; no claimed success | 1 | yes, then close failed |
| input-refusal error-document write fails | 1 | not claimed as exit 2 | 1 | no |
| input-refusal CSV write fails after the error document was written | 1 | error document remains; not claimed as exit 2 | 1 | no |
| internal failure with a successful error-document write | 1 | error document present if the factory succeeded | 0 or 1, as the branch | no |
| internal failure with a failed error-document write | 1 | no claimed report | as the branch | no |
| internal failure with no `error_bytes` | 1 | no error document required | as the branch | no |
| malformed `WrapperOutcome` status or missing mandatory bytes | 1 | internal error if possible | as the branch | no further math |
| error-factory failure | 1 | no claimed report | as the branch | no |
| unknown command with preexisting `problems.csv` | 1 | stale entry preserved; path check precedes the unknown-command write | 0 | no |
| child asked to treat stdout as the result | as the file outcome | stdout is ignored; the partial file is the result | as the branch | as the branch |

No case claims a trusted success from a truncated or unpublished document. Write and close failures in this table are later test-only injections unless a real filesystem failure is observed and recorded as such.

## 7. Decode equality used by pin selection

Assignment 21 recorded `review/CLI_ADMISSION_PROBE_21.txt`. ChatGPT's independent Assignment 21 probe compared complete ordered schema structures, including nested descriptors, for all five request bundles across the four pins, and compared exact decode bytes or canonical rejection and CSV equality for 23 samples. Assignment 21A reproduces that probe unchanged. The `read_ordinary` line in that probe is expected evidence of the CLI-local bound difference. These observations support bootstrap decode. They are not command-line acceptance.

## 8. Checks not run because this assignment is design only

Command-line process tests, executable artifact tests, real subprocess invocation through INFRA-02, real `P01.count` publication, I-20, checkpoint A, and §F.8 were not run. That absence is not a pass. Fixture complete is not real complete.

## 9. ED-21A-5 amendment

The Assignment 21A table said a describe composition whose sum has more than 100 digits exits 2. The accepted wrapper returns `internal-failure` with message `composition sum exceeds 100 digits`. ED-21A-4 maps that status to exit 1. The child writes the wrapper's canonical error bytes if safe and does not claim exit 2 or require `problems.csv`. The wrapper is not modified to match the mistaken table. If the input also contains other malformed or mixed fields, the accepted wrapper admission precedence decides.

Describe chains and compositions both present is exit 2, one wrap, no mathematics. Empty collection and mixed `n` remain exit 2. Two valid same-`N` chains remain exit 0. An unknown digest or metadata field is rejected by exact admission.
