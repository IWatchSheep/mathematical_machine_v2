# Acceptance of PROJECT-02 to PROJECT-10, version 1.0.0

**Note of 2027-01-02:** the text below is from 2027-01-01, before the formal checkpoints. They have passed since, and the Author accepted the complete abstract machine: [`COMPLETION_84.md`](COMPLETION_84.md).

**The Author accepted these nine components on 2027-01-01.** ChatGPT had recommended each of them in its independent review of Assignment 81. **The complete abstract machine is not accepted, and README §F.8 is not met.**

The Author's words:

> I accept the nine reviewed components, PROJECT-02 through PROJECT-10, version 1.0.0.
>
> I approve Assignment 82, Phase 1, including updating the amendment, verifying and committing the corrections, backing up to my BACKUPS USB disk only, and publishing the accepted source to GitHub.
>
> I confirm one combined independent review for checkpoints A–F, in order, stopping at the first unexpected failure.
>
> No Toshiba drive access. Formal checkpoint launches require separate authorization after publication.

## 1. What is accepted, and the exact programs

Each component in the functional scope that ChatGPT reviewed, with the limits in its own completion record. These digests freeze the version: another file is not the accepted program.

| Component | Decision | Bytes of the program | SHA-256 of the program | SHA-256 of `manifest.json` | Files |
|---|---|---|---|---|---|
| PROJECT-02, uniform fitting | **accepted** | 2,465,652 | `2c053efa679873d0ed10a919abd96de1448131647c5f793d356bb0d2de62c082` | `674a84883c13f2970a891a583e598df18645ac94e5d8a768cce450287c749cfd` | 19 |
| PROJECT-03, subdivisions and cycles | **accepted** | 2,465,825 | `dcfd2ab88d4bd5c1b99f4be76d53c50690bad83d079202f5dd2494f789c5de51` | `fa1ca312419949a9a7ed29b0f72a093eb75efd975bbe97bae5d9a30c1aa8cb38` | 19 |
| PROJECT-04, Row 1 | **accepted** | 2,469,999 | `51963b968a5a846ca6ab89338a7b90f8f729d21e024ec0b82e0ef0144adf958e` | `39a7e6977ef71c012adb31fafed85b7ef4141f26f0f2ba2bdf2e0d644a298d19` | 19 |
| PROJECT-05, trajectories | **accepted** | 2,458,575 | `553c74e87ab3da90e69849fc68d7b8c2bbd7be41059aebb5334f31a3bb2926f9` | `a7b51cb73e35a1e8c6c23a7e2e3b31e1c3b0e632a7442cd51d72a3bfc51424cc` | 19 |
| PROJECT-06, divisibility | **accepted** | 2,443,890 | `e44a8158d79d2c7b4806c1de4b02cd9b574ad642f852c1ff60f923181c915e47` | `37299869ec89984342c5163b433ff99e142942d6c1851c21cc90ac5bd13057d9` | 19 |
| PROJECT-07, journeys | **accepted** | 2,464,506 | `5c814a30a3ffd4f01ad08397951fdbce3bf65ca05e0c36b9a933e6502ae7619a` | `50453d6731d08e2f0029325283833f13dd81fc745322c79f5f9c60ca5fa76b09` | 19 |
| PROJECT-08, outcomes and logic | **accepted** | 2,444,685 | `837c570787d07aab8c7d9c271669e9520b814693a1248f0aa62d96d7b1bc50d4` | `a51e9866523f5691342a4aa125ae730f0f6e7b92f6c612a31347129f9934dc51` | 19 |
| PROJECT-09, common language | **accepted** | 2,472,855 | `648b28b156f75ee3e716408531dfdf2174f129b31c2dfcc19358de6a149ebf2e` | `d95ded9fbf3d3c17c787b8e8efd2130ece0d0ac9fbd7f98fee3eade19e650c9d` | 19 |
| PROJECT-10, the full machine, as a component | **accepted** | 2,635,761 | `4241be2553f31b77db95efb71ae93a7f1d7da62b562661f8e47e8b9a311a08eb` | `e6af24ee5190b88bb33afe14641fd0d6bc018439dae33e908431dc678680b59f` | 45 |

- Every file of every program was compared with its manifest again in Assignment 82, and the sources with the commits they were built from. Nothing was built again.
- The programs are not in Git and are not published as files. There is no tag. Both would need a decision of their own.
- PROJECT-01 and its program, the exchange, the runner, the sorter, and the coordinator keep their earlier acceptance and are unchanged.
- `machine_component/`, `master_example/`, `packaging_candidates/`, and `run_all_checks.py` are shared source and were part of the same review. The Author's message does not name them separately.

## 2. The commits

| Commit | Content | ID |
|---|---|---|
| candidate checkpoint | candidate 0.3.0 | `6249c75a00449809ab182c1f3fcc85f6d4a80a78` |
| release preparation | version 1.0.0; PROJECT-02 to PROJECT-09 are built from it | `787958b954e2736ca9a9e3817de21c45e539738b` |
| pins | the manifest digests; PROJECT-10 is built from it | `f9b1764134102df2745db9edf38c01df3827ed72` |
| evidence | records of Assignment 80 | `ab9aee687e4bdf059e6412fdac4781f45ff05453` |
| verification | Assignment 81, exactly the tree that ChatGPT reviewed, `54d2bc71e05358c9d72bec7ded3fcbd47ab00e4f` | `6e23e66a22574b58ec41c2ffea514b771747b853` |
| acceptance | this document and status texts, no source, no evidence, no expected value | the commit that adds this file |

## 3. The tests

| Environment | Runs | Tests | Passed | Skipped | Failed |
|---|---|---|---|---|---|
| Windows 11, CPython 3.15.2, by Claude | 2 | 1,516 | 1,503 | 13 | 0 |
| Linux, by ChatGPT | 2 | 1,516 | 1,511 | 5 | 0 |

Both have the same fingerprints: mathematics `df2a9e5b4e43532730f7ee8d4c8375f9e7c52bd767a681183cad8b7eb9ccb1ea`, list of tests `0d4ab06706e612dbf1dc15b3c16f9d8808e479bedf513a625cec8769a516647f`. A skip is not a pass, and a passing test is not a proof. ChatGPT had no access to the programs themselves, to the USB disk, or to GitHub.

## 4. README §F.8

| Criterion | State |
|---|---|
| 1, 1a ten accepted and published components with frozen programs | accepted and frozen; the publication of the source is authorized, and the history of `main` on GitHub shows it |
| 2 interfaces | reviewed by ChatGPT; no accepted component was changed |
| 3 checkpoints A to F | **open** |
| 4 every named value and negative result | reproduced natively and checked by ChatGPT, except N-3 in the exact form of §G.8, a sound *start* written as 0.5. It is planned for checkpoint A |
| 5 repeated tests in two environments | met for the source of Assignment 81 |
| 6 to 9 assumptions, limits, scope | confirmed by ChatGPT |

What is missing: the formal checkpoints A to F after the publication, with a separate authorization for their launches; one independent review of all six; the Author's final decision. The plan is in [`VERIFICATION_81.md`](VERIFICATION_81.md) section 5, the rules in [`AMENDMENTS_81.md`](AMENDMENTS_81.md). The earlier runs of these values are not formal checkpoints.

**Completing the abstract machine is not completing an audio, visual, or storytelling system.** No conclusion about music, emotion, or stories is drawn, and nothing is claimed about the Riemann hypothesis.

## 5. Limits that stay

O78-01, O73-01, L6, and L11 as recorded. PROJECT-01 for n = 1, 4, 6, and 12 only. No optional heights H₁. Some crashes and timeouts were tested with stand-ins only. Both builds of each program were made on one computer. One external backup device, by the Author's decision AM-78-13: if this computer and that disk are both lost, the work is lost.
