# PROJECT-10 with PROJECT-01: checkpoint record

**Status, 2026-12-31: the Author accepted ChatGPT's independent reviews of Assignments 65 to 72, the ten native results of Assignment 72, and the procedural exception P72-01.** The acceptance and the publication of this checkpoint as a whole are a separate decision. The Git history shows whether and when it was published.

**PROJECT-10 is not complete.** It depends on PROJECT-02 to PROJECT-09, which do not exist in this repository. This checkpoint is the coordinator with PROJECT-01 only. A passing test is not a proof.

## What was accepted, and when

| Scope | Accepted | Basis |
|---|---|---|
| `P01.count`, n = 6 | 2026-12-27 | [`PROJECT_10_P01_COUNT_INTEGRATION.md`](PROJECT_10_P01_COUNT_INTEGRATION.md) |
| `P01.count`, n = 1, 4, 12 | 2026-12-28 | [`PROJECT_10_P01_COUNT_EXTENSION.md`](PROJECT_10_P01_COUNT_EXTENSION.md) |
| `P01.describe`, two cases: offline implementation, then native results | 2026-12-28 and 2026-12-29 | Assignments 62 and 63, four launches |
| The fourteen native observations of Assignment 69 | 2026-12-31, **as historical evidence only** | The implementation that made them was corrected afterwards and is superseded. They do not verify the present code |
| The ten native results below | 2026-12-31 | Assignment 72, the present code |

Assignments 65 to 68 and the corrections of 70 and 71 hold the implementation: the same call protection for every operation, `equal-partitions`, `refine`, and `join-meet`, the command `machine`, a demonstration, and the verification entry points. ChatGPT recommended technical acceptance of them in its review of Assignment 71. The designs are in [`../project10_integration/`](../project10_integration/), in the folders that end with `_design`. The state of every requirement is in [`COMPLETION_CHECKLIST.md`](../project10_integration/COMPLETION_CHECKLIST.md).

## The ten launches with the present code

The program was the approved `project01.exe` v1.0.0, SHA-256 `97111f0350e86a87c14ba92860c073c260db49d7341be5b9c640cbec8330a9ee`. Each launch was made once, without a retry, and ended with exit code 0. Each output equals its approved bytes. **All ten authorizations are used.**

| No. | Case | Answer | Plan | Run identity | SHA-256 of the output | Report |
|---|---|---|---|---|---|---|
| 1 | `n1` | `count`, n = 1: 1 partition, 1 equal | R02 | `e0b1e911c72b7bf95b3cfa611519afed` | `79253de753e6d49663568fdd1ca6375997c9a609c8bfe2259ab3a8a9b4cf9460` | incomplete |
| 2 | `n4` | `count`, n = 4: 8 and 3 | R03 | `420a91390982691aace07b3f94c20edb` | `5a20633d39c4642ab89ab667d2a1a81e8aca4663ecc1a314c45bd22ad8675bd7` | complete |
| 3 | `n6` | `count`, n = 6: 32 and 4 | R02 | `b2fd914ba6b80004e224fbed4ddb0779` | `36d4df7eedf32f3be876a5a89173b60f78417dc2726e58fab8ed4b1d1df5d590` | incomplete |
| 4 | `n4_cut2` | `describe` (2, 2): equal, length 2 | D02 | `c89db85e84571dda140c9322ed3fab50` | `ec14ee9bcf3081030839c23a3c079387a4822a08c94f250a35f8af5ca879089b` | incomplete |
| 5 | `comp_31` | `describe` (3, 1): not equal | D03 | `7b8c61be25b3ac17118be2260ae51912` | `a8a63a23a9194dbf0f9f6661c7032a7add055293975edfd68a816e8c33f35ac4` | complete |
| 6 | `equal_n6` | `equal-partitions` of 6: lengths 1, 2, 3, 6 | E02 | `c77272e5991cf755eab5a47cdcab5ebe` | `5322c239c3269cb0cbdee7b3ce043fc13dbbd60b5525fd62fa01242572a450a7` | incomplete |
| 7 | `equal_n4_d3` | `equal-partitions` of 4, length 3: none | E03 | `52e9b0cd28e7c58fa6197dcfdf4564f5` | `4bdd3430068bc2433be2103be9ae75d89347ade154f1e771f041e9554fcd6417` | complete |
| 8 | `refine_n4` | `refine` on 4, one pair | F02 | `3aa0ce0feb8b51dde37f22baef2f2c8a` | `7ea6b17b18430032e7e4575f1e76d05c242b3079545eabbf272eef7a4b76ce77` | incomplete |
| 9 | `joinmeet_n12` | `join-meet` on 12: join cuts 3, 4, 6, 8, 9; meet without cuts | J03 | `88dd8f63c0b3d6d411c3d22bd5c87c3b` | `ef8284ecd0ced9f599a9e0f7ae7397ca34f810c3751ed8611848bb9bbcf73e9e` | complete |
| 10 | `n12` | `count`, n = 12: 2048 and 6 | R03 | `62f932365d02aa3252bcfde66a34a5b7` | `4daccd3e5f12070ac56b18fd72be74cd64e416b8640e5973a87f52f938688d5a` | complete |

Plans ending in 02 are complete plans. Their report is "incomplete", because the stages of the other projects are not-run. Plans ending in 03 are restricted to one stage, and "complete" means that subset only. Launch 10 was `python -m project10_integration machine` as a program of its own. The other nine called `run_machine` from a review script.

The digest of the coordinator's run code was, and is, `5638f9d4e462823cf74d9615d90cc1c4b58e810a4c14dddc80f1a101b8de9bb9` (`verification.run_source`). The whole package as it ran had the digest `15f197b0fd2adef9fa370bdb4a045563fe483111a0d7006a42d843a3b30ff01f`. After the run, `verification.py`, one test file, and documents changed to register this evidence. So the present package as a whole is not byte for byte the one that ran; its run code is.

**Line endings, observation O73-01.** These digests belong to the Author's working copy, where the launches were made. Ten older files of the run code have Windows line endings there. Git stores them with LF. In a clean checkout the run code is therefore the same program text with another digest, `ec31aecb9f1c6a8f686116d3c64fdeffbf8ffdb7cb6338c0e3f39c549362cf4d`, and the verification says "no recorded native run was made with the present source", also when the evidence is there. The ten files were compared: they differ in line endings only and compile to the same code. The gate stays pending in both cases. Whether the verification should disregard line endings is not decided.

## The evidence

The raw evidence is in the review archives, not in Git. It is registered in `verification.EVIDENCE`. In a clone without it, the verification says "absent" and stays pending. That is no failure and no pass.

| Form | SHA-256 of the file list | Who can check it |
|---|---|---|
| Original, 198 files | `024a57b5327faa50db04d1cec718ceb5170122890e6896e2ef1fb9a6b60c5e74` | The Author's computer only. One file names private places |
| Shared and registered, 198 files | `7a72982be653151da145e2a10f48493df7cf393a0871b635535231d389a05ef9` | Anyone with the review archive |

The two forms differ in that one file only, in which thirteen places are masked. This was checked on the Author's computer. ChatGPT did not see the private file.

## The procedural exception P72-01

Part of a rehearsal that was due before the launches was done after them. The record is [`NONCONFORMANCE_P72_01.md`](NONCONFORMANCE_P72_01.md). The Author accepted this one exception. It does not change the rule.

## Limits, and what remains

- Ten named inputs, on one Windows 11 computer. Nothing is shown about any other input.
- With the present code each case ran natively once, with one of its two plans. The other plan has older native evidence and stand-in tests.
- No real crash, timeout, or wrong output of the program was seen. Those are tested with stand-ins.
- PROJECT-10's own report names no producer and no input digest (E-D.5). The Author deferred this until an accepted PROJECT-10 artifact exists. It is not waived.
- There is no PROJECT-10 executable. PROJECT-02 to PROJECT-09 and §F.8 remain blocked.
- Windows now and then refuses for a moment to delete a test program after one test class of the process runner. The cause is not known.

This record does not authorize a commit, a tag, a push, a launch, a rebuild, or another project.
