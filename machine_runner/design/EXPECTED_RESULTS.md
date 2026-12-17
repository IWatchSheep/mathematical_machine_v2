# Process runner expected results

**Status: frozen for Assignment 11.** The Author approved the path-policy amendment and authorized implementation on 2026-12-17. The Assignment 10B text is preserved in [`previous/assignment-10b/`](previous/assignment-10b/). These rows are a second construction from the governing README, from [`REQUIREMENTS.md`](REQUIREMENTS.md), and from ChatGPT's independent cases. They are not copied from an implementation. A later program that disagrees with a row here is wrong.

Sections 1 through 3 are the Assignment 10A vectors. Their bytes, digests, seals, and both CSV transcripts are unchanged. Section 7 is the Assignment 10B operational cases. Section 8 is the Assignment 11 path amendment.

ChatGPT recomputed the fixture digests in `previous/chatgpt-assignment-10/VERIFICATION.txt`. Those five digests are unchanged. The HMAC vectors below use a test-only key. A live runner does not generate that key and does not store it.

## 1. Fixture bytes

The file `run` is the three bytes `run`.

| File | Bytes | SHA-256 |
|---|---|---|
| `run` | 3 | `acba25512100f80b56fc3ccd14c65be55d94800cda77585c5f41a887e398f9be` |
| `xxx` | 3 | `cd2eb0837c9b4c962c22d2ff8b5441b7b45805887f051d39bf133b583baf6860` |
| `run!` | 4 | `12a0f00cc6726d584c0c9df97fe16e8ab8e0150e4aadc36412d20115f7ba8b24` |

The sibling manifest is 401 bytes and no trailing newline. Its digest is `fb5ab9c8510a16407a7cc7ff96f657a6ca5c7e7c2400768c761d14224f8abfe7`.

The input is the 152-byte witness W1. Its digest is `9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3`.

The valid exit-0 output is 366 bytes. Its digest is `35316971acceffa1cf244297a91affd5d30eccb31a46c4a959b7674dd41dda46`. The producer is `fixture`. The input list is exactly one pair, `input.json` and the 152-byte digest.

A nested ordinary file `nested/run` with the same three bytes has this 408-byte manifest, digest `6d35ee8215fa5d99e0c7a63793fbafb98e760000e8721b867d618af510afdf2d`:

```
{"artifact_version":"1.0.0","build_recipe":"fixture","bundled":[],"component":"fixture","files":[{"path":"nested/run","sha256":"acba25512100f80b56fc3ccd14c65be55d94800cda77585c5f41a887e398f9be","size":3}],"interface_version":"1.0.0","packaging_tool_version":"none","python_version":"fixture","source_commit":"0000000000000000000000000000000000000000000000000000000000000000","verification_results":"fixture"}
```

The directory `nested` is traversed and is not a file row. The inventory accepts this manifest.

## 2. Call record and seals

The test-only HMAC key is the 32 bytes `000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f`.

The call record is 364 bytes. Its digest is `377941ddc2c8c6ca68b4bd3034505c1916a8276792e3dd239784b11f18dfaa2f`.

```
{"approved_root":"/approved","artifact_path":"/approved/artifact","artifact_version":"1.0.0","command":"run","component":"fixture","executable_path":"run","interface_version":"1.0.0","manifest_path":"/approved/manifest.json","manifest_sha256":"fb5ab9c8510a16407a7cc7ff96f657a6ca5c7e7c2400768c761d14224f8abfe7","schema":"witness-sample.io","schema_version":"1.0.0"}
```

The sealed invocation uses `run_id` `0123456789abcdef0123456789abcdef`, which is a vector identifier, not a live draw. `record_sha256` is `ce866ca84596a31e0aecf44f96c2d32ad09e0ea12d8fa4864cb1d7332f941091`. The invocation seal is `59d37017ab0b0647bc2b2ba9dd973b01ec9e4a4c9113bbaa56a55565be192e6e`.

```
{"artifact_path":"/approved/artifact","artifact_version":"1.0.0","call_manifest_sha256":"377941ddc2c8c6ca68b4bd3034505c1916a8276792e3dd239784b11f18dfaa2f","command":"run","component":"fixture","executable_path":"run","input_sha256":"9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3","interface_version":"1.0.0","manifest_path":"/approved/manifest.json","manifest_sha256":"fb5ab9c8510a16407a7cc7ff96f657a6ca5c7e7c2400768c761d14224f8abfe7","record_sha256":"ce866ca84596a31e0aecf44f96c2d32ad09e0ea12d8fa4864cb1d7332f941091","record_version":"1","run_id":"0123456789abcdef0123456789abcdef","schema":"witness-sample.io","schema_version":"1.0.0","timeout_ms":1000,"work_directory":"/approved/work/0123456789abcdef0123456789abcdef"}
```

The `ok` result adds exit code 0, the 366-byte digest, both completion flags true, and status `ok`. `record_sha256` is `4782406364da7abad43ce5c465795a0593cad0a5bc3730e0952a84cb79d5bfd9`. The result seal is `30dba8217acb5a6023b4ed920655162df72c4bb9c8f3d49b7623e58a47b51a30`.

The timeout result omits `exit_code` and `output_sha256`. Status is `timeout`. `verification_completed` is false. `recording_completed` is true. `record_sha256` is `3ede60541c680a2ec1715b3a8a2095dbccaa7279601e2a67e97e0bcdd29a07cf`. The result seal is `4393e5fc8241c2677f6e4b1aee2eff3780f9793613cf096bb9d108f2ea7a3397`.

The message is `MMV2-INFRA-02`, a zero byte, the domain, a zero byte, and the canonical bytes of the record that already contains `record_sha256` and does not contain `seal`. The domain is `invocation` or `result`. A seal made with any other key, including another runner instance, does not match.

## 3. Publication evidence

When the offered bytes are the 366-byte snapshot, all 23 rows match. The CSV is:

```
field,expected,actual,match,reason
run_id,0123456789abcdef0123456789abcdef,0123456789abcdef0123456789abcdef,true,match
component,fixture,fixture,true,match
interface_version,1.0.0,1.0.0,true,match
artifact_version,1.0.0,1.0.0,true,match
command,run,run,true,match
call_manifest_sha256,377941ddc2c8c6ca68b4bd3034505c1916a8276792e3dd239784b11f18dfaa2f,377941ddc2c8c6ca68b4bd3034505c1916a8276792e3dd239784b11f18dfaa2f,true,match
manifest_sha256,fb5ab9c8510a16407a7cc7ff96f657a6ca5c7e7c2400768c761d14224f8abfe7,fb5ab9c8510a16407a7cc7ff96f657a6ca5c7e7c2400768c761d14224f8abfe7,true,match
input_sha256,9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3,9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3,true,match
schema,witness-sample.io,witness-sample.io,true,match
schema_version,1.0.0,1.0.0,true,match
invocation_seal,59d37017ab0b0647bc2b2ba9dd973b01ec9e4a4c9113bbaa56a55565be192e6e,59d37017ab0b0647bc2b2ba9dd973b01ec9e4a4c9113bbaa56a55565be192e6e,true,match
result_seal,30dba8217acb5a6023b4ed920655162df72c4bb9c8f3d49b7623e58a47b51a30,30dba8217acb5a6023b4ed920655162df72c4bb9c8f3d49b7623e58a47b51a30,true,match
record_sha256,4782406364da7abad43ce5c465795a0593cad0a5bc3730e0952a84cb79d5bfd9,4782406364da7abad43ce5c465795a0593cad0a5bc3730e0952a84cb79d5bfd9,true,match
status,ok,ok,true,match
exit_code,0,0,true,match
verification_completed,true,true,true,match
recording_completed,true,true,true,match
output_sha256,35316971acceffa1cf244297a91affd5d30eccb31a46c4a959b7674dd41dda46,35316971acceffa1cf244297a91affd5d30eccb31a46c4a959b7674dd41dda46,true,match
output_schema,witness-sample.io,witness-sample.io,true,match
output_schema_version,1.0.0,1.0.0,true,match
output_producer,"[""fixture"",""1.0.0"",""1.0.0""]","[""fixture"",""1.0.0"",""1.0.0""]",true,match
output_inputs,"[[""input.json"",""9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3""]]","[[""input.json"",""9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3""]]",true,match
canonical_output,true,true,true,match
```

When the offered bytes are the single byte `x`, SHA-256 `2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881`, rows 18 and 23 fail and the destination is not written. Rows 19 through 22 still describe the sealed snapshot. They do not parse `x`.

```
field,expected,actual,match,reason
run_id,0123456789abcdef0123456789abcdef,0123456789abcdef0123456789abcdef,true,match
component,fixture,fixture,true,match
interface_version,1.0.0,1.0.0,true,match
artifact_version,1.0.0,1.0.0,true,match
command,run,run,true,match
call_manifest_sha256,377941ddc2c8c6ca68b4bd3034505c1916a8276792e3dd239784b11f18dfaa2f,377941ddc2c8c6ca68b4bd3034505c1916a8276792e3dd239784b11f18dfaa2f,true,match
manifest_sha256,fb5ab9c8510a16407a7cc7ff96f657a6ca5c7e7c2400768c761d14224f8abfe7,fb5ab9c8510a16407a7cc7ff96f657a6ca5c7e7c2400768c761d14224f8abfe7,true,match
input_sha256,9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3,9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3,true,match
schema,witness-sample.io,witness-sample.io,true,match
schema_version,1.0.0,1.0.0,true,match
invocation_seal,59d37017ab0b0647bc2b2ba9dd973b01ec9e4a4c9113bbaa56a55565be192e6e,59d37017ab0b0647bc2b2ba9dd973b01ec9e4a4c9113bbaa56a55565be192e6e,true,match
result_seal,30dba8217acb5a6023b4ed920655162df72c4bb9c8f3d49b7623e58a47b51a30,30dba8217acb5a6023b4ed920655162df72c4bb9c8f3d49b7623e58a47b51a30,true,match
record_sha256,4782406364da7abad43ce5c465795a0593cad0a5bc3730e0952a84cb79d5bfd9,4782406364da7abad43ce5c465795a0593cad0a5bc3730e0952a84cb79d5bfd9,true,match
status,ok,ok,true,match
exit_code,0,0,true,match
verification_completed,true,true,true,match
recording_completed,true,true,true,match
output_sha256,35316971acceffa1cf244297a91affd5d30eccb31a46c4a959b7674dd41dda46,2d711642b726b04401627ca9fbac32f5c8530fb1903cc4db02258717921a4881,false,mismatch
output_schema,witness-sample.io,witness-sample.io,true,match
output_schema_version,1.0.0,1.0.0,true,match
output_producer,"[""fixture"",""1.0.0"",""1.0.0""]","[""fixture"",""1.0.0"",""1.0.0""]",true,match
output_inputs,"[[""input.json"",""9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3""]]","[[""input.json"",""9f364f3b9743d8b4d16cc4a786e112235d4aa7717fcb978d31148fcc6a2582c3""]]",true,match
canonical_output,true,false,false,mismatch
```

Each of the other 21 rows, changed alone, also refuses publication and leaves the destination unchanged. A destination that fails the safe-path rules is not written even when all 23 rows match. A failure before `os.replace` leaves the destination unchanged. A read-back that differs after `os.replace` is `publication-evidence` and is not reported as an unchanged destination.

## 4. Verification, prepare, and one attempt

| Case | Outcome |
|---|---|
| Unchanged fixture | no findings |
| One manifest byte differs | `manifest-digest-mismatch`, manifest not treated as verified |
| Call digest differs from the call fields | caller fault, no `run_id` |
| Digest matches and a required manifest field is absent | `manifest-record` |
| Two file rows share a path, or differ only by case | `duplicate-path` or `case-collision` |
| Artifact version `1.0.1` | `wrong-artifact-version` |
| Interface version `9.9.9` while the call record says `1.0.0` | `interface-version-mismatch` |
| `run` absent | `missing-file` and `missing-exe` |
| `run` is `xxx` | `modified-file` only |
| Extra ordinary file | `unexpected-file` |
| `nested/run` listed, ordinary directory `nested` | accepted |
| Symbolic link, junction, hard-linked regular file, fifo, or linked ancestor | the matching refusal kind. The target is not opened or hashed |
| `../escape` or a backslash in a manifest path | `unsafe-path`, before the filesystem is asked to resolve it |
| Two prepares of the same input | two identifiers and two directories |
| Timeout, including a timeout that leaves no partial file, then `execute` of that same identifier | no second launch |
| Input bytes change after prepare | `stale-output`, finding `input-changed`, no launch |
| Artifact bytes change after prepare | `artifact-refused`, no launch |
| Boolean timeout, timeout 0, or a 63-digit digest | caller fault, no `run_id` |
| A list presented as a stored file tuple, or size `true` | caller fault |

## 5. Exit classes

| Case | Status | Exit code field | Trusted result bytes |
|---|---|---|---|
| Exit 0 and the 366-byte output | `ok` | 0 | the snapshot |
| Exit 0 and a valid document a later project calls non-existence, with the same schema and provenance checks | `ok` | 0 | that snapshot. The runner does not inspect the payload |
| Exit 0 and an extra provenance input | `invalid-output` | 0 | none |
| Exit 0 and schema version `9.9.9` | `invalid-output` | 0 | none |
| Exit 0 and `not-json` | `invalid-output` | 0 | none |
| Exit 0 and no partial file | `missing-output` | 0 | none |
| Exit 0 and a symlink partial, or an `output.json` the runner did not rename | `invalid-output` | 0 | not read |
| Exit 2 and an accepted `machine-exchange.error` document | `input-error` | 2 | evidence only, not published |
| Exit 2 and a success-schema document, or no file, or a rejected file | `invalid-output` | 2 | none |
| Exit 1 and no file | `internal-error` | 1 | none |
| Exit 1 and an accepted error document | `internal-error` | 1 | evidence only |
| Exit 9 | `abnormal-termination` | 9 | none |
| Timeout | `timeout` | omitted | none. Cleanup is recorded as completed or `cleanup-incomplete` |
| Signal death with no integer code | `abnormal-termination` | omitted | none |

A second `execute` after any of these results is a caller fault. The sealed result is unchanged.

## 6. What these rows do not claim

They do not implement the runner. They do not assert that the ten spellings or the twenty-three names appear in the README. They do not give a live HMAC key. They do not count PROJECT-01 partitions. Section 7 does not add a status, a comparison, or a seal.

## 7. Operational cases

These cases use the sealed invocation and the `ok` result in section 2 when they need a ledger row. They do not change those digests or seals. Paths are the lexical form, with `/` separators.

### Post-execution input

The pre-launch change in section 4 stays `stale-output` and does not launch. The rows below are after the process has ended and descendant cleanup has completed.

| Case | Status | Exit code field | What is read |
|---|---|---|---|
| Exit 0, the 366-byte partial is a valid ordinary file, and `input.json` is still the 152-byte witness | `ok` | 0 | the snapshot. This is the section 5 success row |
| Exit 0, that same partial, and `input.json` bytes differ | `invalid-output` | 0 | neither file is accepted. Finding `input-changed`. The partial is not renamed |
| Exit 0, that same partial, and `input.json` is absent | `invalid-output` | 0 | the partial is not read. Finding `input-changed` |
| Exit 2, an accepted error document, and `input.json` bytes differ or are absent | `invalid-output` | 2 | the error file is not accepted as evidence. Finding `input-changed` |

A removed input is not `missing-output`. That status is only the absent partial file after exit 0 when the input still matches.

### Process lifecycle

| Case | Outcome |
|---|---|
| One stream emits more than 1,048,576 bytes and the output file is the valid 366-byte document | status stays `ok`. The finding is `capture-truncated`. The extra bytes are discarded while reading continues. The deadline is not extended |
| The deadline expires while a read is still in progress | the process group or job is signaled without waiting for that read to finish. Status `timeout`. Exit code omitted. No output is trusted |
| Linux `setpgid` fails before `exec`, or Windows job assignment fails before the primary thread runs | the executable is not running. Status `start-failed`. Exit code omitted |
| Linux wait status is a signal, and this was not the timeout kill | `abnormal-termination`. Exit code omitted. The signal number is not stored as an exit code and not as 128 plus that number |
| The timeout kill is itself a Linux signal | `timeout`. Exit code omitted. The signal number is not stored |
| Exit 0 and every descendant is gone within 5,000 milliseconds | cleanup completed. The output may then be judged |
| Exit 0 and a descendant is still present after 5,000 milliseconds | `abnormal-termination`, finding `cleanup-incomplete`. The partial file is not read |
| Timeout, and a descendant is still present after 5,000 milliseconds | status remains `timeout`, with finding `cleanup-incomplete`. The partial file is not read |
| A descendant leaves the process group, or breaks away from the job | outside this control. The runner does not claim to contain it |

### Publication ledger

The twenty-three rows stay the section 3 transcripts when their inputs are those transcripts. Membership is a separate gate.

| Case | Destination |
|---|---|
| The invocation and the result are the ledger rows, the canonical bytes and seals are equal, all 23 rows match, and the destination is allowed | the 366-byte snapshot may be written |
| The presented result is not the ledger row, even if every comparison would match and both seals would recompute | not written. Finding `ledger-mismatch`. The 23 evidence rows are still recorded |
| The presented invocation's canonical bytes differ from the ledger invocation | not written. Finding `ledger-mismatch`. The 23 evidence rows are still recorded |
| All 23 rows match and the ledger gate was not applied | not a passing publication. The comparisons do not replace membership |

### Destination boundaries

The approved root in the vector is `/approved`. The artifact directory is `/approved/artifact`. The manifest is `/approved/manifest.json`. The work directory is `/approved/work/0123456789abcdef0123456789abcdef`.

| Path | Result |
|---|---|
| `/approved/public/out.json`, all 23 rows match, ordinary file or absent | allowed. Segment containment holds |
| `/approved-evil/out.json` | refused. It is not inside `/approved`. A string prefix of `/approved` would be the wrong test |
| `/approved/manifest.json` | refused. The sibling manifest is protected even though it is outside `/approved/artifact` |
| `/approved/artifact/replaced.json` | refused. It is inside the artifact directory |
| `/approved/work/0123456789abcdef0123456789abcdef/output.json` | refused. It is inside the work directory |
| `C:/approved/public/out.json` with root `C:/approved` | allowed on Windows |
| `C:/approved-evil/out.json` with root `C:/approved` | refused on Windows |
| `C:/Approved/Artifact/out.json` when the artifact directory is `C:/approved/artifact` | refused on Windows. ASCII case does not make a second path |
| `/approved/Artifact/out.json` when the artifact directory is `/approved/artifact` | allowed on Linux when the other destination rules pass. The spelling differs and Linux identity is exact |

A refused destination is unchanged. The temporary segment `.<run_id>.publish-partial` is not the segment `.`.

### Ordinary files outside the inventory

The input in these rows still matches the sealed digest, except the fifo row, which is the input itself. The post-execution input check runs before the output object is opened, so a changed input is the row in the input table and the output is not classified further.

| Case | Outcome |
|---|---|
| The manifest is a hard link | `hard-link`. The file is not opened and not hashed |
| The executable is a symbolic link at the moment of exec | not executed. Finding `link-entry`. Status `artifact-refused` |
| `input.json` is a fifo | `special-file`. The file is not opened |
| Exit 0 and the partial file is a hard-linked regular file | `invalid-output`. Finding `hard-link`. The file is not read |
| Exit 2 and the error file is a reparse point | `invalid-output`. Finding `link-entry`. The file is not read |
| The publication destination is a symbolic link, a dangling link, or a hard link | not replaced. The destination bytes are unchanged |
| The publication temporary entry is not a new ordinary single-link file | not replaced. The destination bytes are unchanged |

These checks apply to the manifest, the executable, the input, the successful output, the error evidence, and the publication target. The artifact inventory is not the only place they apply.

## 8. Path amendment

Segment containment is unchanged: `/approved` contains `/approved/public/out.json` and does not contain `/approved-evil/out.json`. The manifest file and every publication destination stay strictly inside a root. The manifest's parent may equal a root.

| Case | Result |
|---|---|
| Root `/approved`, manifest `/approved/manifest.json` | allowed. The parent equals the root. The file is strictly inside the root. This is the section 2 vector |
| Root `/approved/tree`, manifest `/approved/tree/nested/manifest.json` | allowed. The parent is strictly inside the root |
| Publication destination `/approved` | refused. The destination is the root, not a path inside it |
| Manifest path `/approved` | refused. A manifest file must be strictly inside a root |
| Manifest parent `/approved-evil` with root `/approved` | refused |
| Relative segment `AUX` and absolute segment `C:/approved/AUX/out.json` | both refused. The reserved-name rule is the same |
| Relative segment `CON.txt` and absolute segment `C:/work/CON.txt` | both refused. The name before the dot is reserved |
| Segment `notes.txt` | not reserved |
| A segment containing `~`, including `C:/approved/MANIFE~1.JSON` | refused before any short name is resolved |
| A path containing `\` | refused. The backslash is not treated as `/` |
| An existing destination whose file identity equals `/approved/manifest.json` | refused, even when the spelling differs |
| An existing path whose file identity cannot be read | refused |
| Windows `C:/Approved/public/out.json` with root `C:/approved` | allowed. ASCII case folds for containment |
| Linux `/approved/Artifact/out.json` with artifact directory `/approved/artifact` | allowed when the other destination rules pass. Identity is exact |

The section 2 call record still uses manifest `/approved/manifest.json` under root `/approved`. Its digest and seal are unchanged.
