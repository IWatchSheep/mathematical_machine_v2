# The full machine — completion record

**Status: version 1.0.0, accepted by the Author on 2027-01-01 after ChatGPT's review of Assignment 81:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). The complete abstract machine was accepted on 2027-01-02: [`docs/COMPLETION_84.md`](../docs/COMPLETION_84.md). This record describes the component PROJECT-10 1.0.0.

- Version 1.0.0. Date 2027-01-01
- Design: five documents in [`design/`](design/), written in the same assignment as the code. The Author gave no separate approval of it and accepted the reviewed component; the amendments are approved. ChatGPT's own flowchart and comparison are in its reviews of Assignments 77 to 80
- Interface: [`INTERFACE.md`](INTERFACE.md). Traceability: [`TRACEABILITY.md`](TRACEABILITY.md)
- Tests: 167 passed, and 42 of the master example. `python -m unittest discover -t . -s project10_full_machine`
- Requirements, code, tests, and native evidence: the rows PROJECT-10 of [`../docs/EVIDENCE_LINKS_81.csv`](../docs/EVIDENCE_LINKS_81.csv), and every named value of README §F.5 in [`../docs/NAMED_VALUES_81.csv`](../docs/NAMED_VALUES_81.csv)
- Program: `project10.exe`, 45 files, PyInstaller 6.22.3, CPython 3.15.2. Not in Git
- SHA-256 of the program: `4241be2553f31b77db95efb71ae93a7f1d7da62b562661f8e47e8b9a311a08eb`
- SHA-256 of its manifest: `e6af24ee5190b88bb33afe14641fd0d6bc018439dae33e908431dc678680b59f`
- Built from a fresh checkout of the local commit `f9b1764134102df2745db9edf38c01df3827ed72`, which only adds the pins to the commit that PROJECT-02 to PROJECT-09 were built from. `source_commit`: `914056c0343d939396d359764867bf7af14eb8532af6435161d2c79f2dfe6728`. A second fresh checkout gave the same files, byte for byte
- Independent review: ChatGPT recommended the acceptance of this component in its review of Assignment 81. The Author accepted it on 2027-01-01 and authorized the publication of the source. The formal checkpoints A to F passed on 2027-01-01, in two runs. After ChatGPT's combined review the Author accepted the complete abstract machine under README §F.8 on 2027-01-02: [`../docs/COMPLETION_84.md`](../docs/COMPLETION_84.md)

## Native records

All in `master_example/evidence/`. Labels with `ck_` are the formal checkpoints of 2027-01-01 with the accepted programs 1.0.0. Labels with `f1_` were made in Assignment 80 with the present programs 1.0.0. They are the complete set for this version, together with `direct_g1_supplement.json`, the ten launches of Assignment 81 with the same programs. Labels with `e1_` are from Assignment 79 and the programs 0.3.0. Labels with `d1_`, and `c1_m`, `c1_machine`, `c1_groups`, are from Assignment 78 and the programs 0.2.0. All other labels are from Assignment 77 and the programs 0.1.0. The older ones are historical. The raw files are in the review archive.

| Record | Content | Size | Result |
|---|---|---|---|
| `direct_c1_a.json` | fit, merge | 10 cases, 1 failed | **failed**, kept |
| `direct_c1_b.json` | shape, integer, logic | 15 cases, 0 failed | passed |
| `direct_c1_f_a.json` | fit, merge | 10 cases, 0 failed | passed |
| `direct_c1_f_b.json` | shape, integer, logic | 15 cases, 0 failed | passed |
| `direct_c1_f_m.json` | machine | 8 cases, 0 failed | passed |
| `direct_c1_groups.json` | fit, merge, shape, integer, logic, join | 34 cases, 1 failed | **failed**, kept |
| `direct_c1_m.json` | machine | 8 cases, 0 failed | passed |
| `direct_c1_machine.json` | machine | 16 cases, 0 failed | passed |
| `direct_c2_a.json` | fit, merge | 10 cases, 0 failed | passed |
| `direct_c2_b.json` | shape, integer, logic | 15 cases, 0 failed | passed |
| `direct_c2_machine.json` | machine | 8 cases, 0 failed | passed |
| `direct_d1_groups.json` | fit, merge, shape, integer, logic, join | 34 cases, 0 failed | passed |
| `direct_d1_machine.json` | machine | 16 cases, 0 failed | passed |
| `direct_e1_groups.json` | fit, merge, shape, integer, logic, join | 34 cases, 0 failed | passed |
| `direct_e1_machine.json` | machine | 16 cases, 0 failed | passed |
| `direct_f1_groups.json` | fit, merge, shape, integer, logic, join | 34 cases, 0 failed | passed |
| `direct_f1_machine.json` | machine | 16 cases, 0 failed | passed |
| `direct_g1_supplement.json` | supplement | 10 cases, 0 failed | passed |
| `native_c1_bound.json` | Mprime, Gap, E5 | 26 launches, 10 comparisons, 0 differences | passed |
| `native_c1_f_bound.json` | Mprime, Gap, E5 | 26 launches, 10 comparisons, 0 differences | passed |
| `native_c1_f_m.json` | M, Twin, M-Twin | 24 launches, 69 comparisons, 0 differences | passed |
| `native_c1_f_noterm.json` | N4, N5a, N5b | 21 launches, 18 comparisons, 0 differences | passed |
| `native_c1_f_other.json` | M, Other, M-Other | 24 launches, 70 comparisons, 0 differences | passed |
| `native_c1_f_path.json` | N6, N7, N10 | 24 launches, 8 comparisons, 0 differences | passed |
| `native_c1_f_shift.json` | S1, S2, S1c | 27 launches, 30 comparisons, 0 differences | passed |
| `native_c1_f_story.json` | E2, E3, E4 | 27 launches, 12 comparisons, 0 differences | passed |
| `native_c1_m.json` | M, Twin, M-Twin | 24 launches, 69 comparisons, 0 differences | passed |
| `native_c1_noterm.json` | N4, N5a, N5b | 21 launches, 18 comparisons, 0 differences | passed |
| `native_c1_other.json` | M, Other, M-Other | 24 launches, 58 comparisons, 0 differences | passed |
| `native_c1_path.json` | N6, N7, N10 | 24 launches, 8 comparisons, 0 differences | passed |
| `native_c1_shift.json` | S1, S2, S1c | 27 launches, 30 comparisons, 0 differences | passed |
| `native_c1_story.json` | E2, E3, E4 | 27 launches, 12 comparisons, 0 differences | passed |
| `native_c2_bound.json` | Mprime, Gap, E5 | 26 launches, 10 comparisons, 0 differences | passed |
| `native_c2_m.json` | M, Twin, M-Twin | 24 launches, 69 comparisons, 0 differences | passed |
| `native_c2_noterm.json` | N4, N5a, N5b | 21 launches, 18 comparisons, 0 differences | passed |
| `native_c2_other.json` | M, Other, M-Other | 24 launches, 70 comparisons, 0 differences | passed |
| `native_c2_path.json` | N6, N7, N10 | 24 launches, 8 comparisons, 0 differences | passed |
| `native_c2_shift.json` | S1, S2, S1c | 27 launches, 30 comparisons, 0 differences | passed |
| `native_c2_story.json` | E2, E3, E4 | 27 launches, 12 comparisons, 0 differences | passed |
| `native_d1_bound.json` | Mprime, Gap, E5 | 26 launches, 10 comparisons, 0 differences | passed |
| `native_d1_m.json` | M, Twin, M-Twin | 24 launches, 69 comparisons, 0 differences | passed |
| `native_d1_noterm.json` | N4, N5a, N5b | 21 launches, 18 comparisons, 0 differences | passed |
| `native_d1_other.json` | M, Other, M-Other | 24 launches, 70 comparisons, 0 differences | passed |
| `native_d1_path.json` | N6, N7, N10 | 24 launches, 8 comparisons, 0 differences | passed |
| `native_d1_shift.json` | S1, S2, S1c | 27 launches, 30 comparisons, 0 differences | passed |
| `native_d1_story.json` | E2, E3, E4 | 27 launches, 12 comparisons, 0 differences | passed |
| `native_e1_bound.json` | Mprime, Gap, E5 | 26 launches, 10 comparisons, 0 differences | passed |
| `native_e1_m.json` | M, Twin, M-Twin | 24 launches, 69 comparisons, 0 differences | passed |
| `native_e1_noterm.json` | N4, N5a, N5b | 21 launches, 18 comparisons, 0 differences | passed |
| `native_e1_other.json` | M, Other, M-Other | 24 launches, 70 comparisons, 0 differences | passed |
| `native_e1_path.json` | N6, N7, N10 | 24 launches, 8 comparisons, 0 differences | passed |
| `native_e1_shift.json` | S1, S2, S1c | 27 launches, 30 comparisons, 0 differences | passed |
| `native_e1_story.json` | E2, E3, E4 | 27 launches, 12 comparisons, 0 differences | passed |
| `native_f1_bound.json` | Mprime, Gap, E5 | 26 launches, 10 comparisons, 0 differences | passed |
| `native_f1_m.json` | M, Twin, M-Twin | 24 launches, 69 comparisons, 0 differences | passed |
| `native_f1_noterm.json` | N4, N5a, N5b | 21 launches, 18 comparisons, 0 differences | passed |
| `native_f1_other.json` | M, Other, M-Other | 24 launches, 70 comparisons, 0 differences | passed |
| `native_f1_path.json` | N6, N7, N10 | 24 launches, 8 comparisons, 0 differences | passed |
| `native_f1_shift.json` | S1, S2, S1c | 27 launches, 30 comparisons, 0 differences | passed |
| `native_f1_story.json` | E2, E3, E4 | 27 launches, 12 comparisons, 0 differences | passed |
| `native_trial1.json` | M, Twin, M-Twin | 24 launches, 57 comparisons, 0 differences | passed |
| `direct_ck_direct_A.json` | checkpoint A | 10 cases, 0 failed | passed |
| `direct_ck_direct_B.json` | checkpoint B | 34 cases, 0 failed | passed |
| `direct_ck_direct_C.json` | checkpoint C | 51 cases, 0 failed | passed |
| `direct_ck_direct_D.json` | checkpoint D | 77 cases, 0 failed | passed |
| `direct_ck_direct_E.json` | checkpoint E | 83 cases, 0 failed | passed |
| `direct_ck_direct_F.json` | checkpoint F | 83 cases, 0 failed | passed |
| `direct_ck_machine.json` | checkpoint F, machine | 16 cases, 0 failed | passed |
| `native_ck_bound.json` | checkpoint F: Mprime, Gap, E5 | 26 launches, 10 comparisons, 0 differences | passed |
| `native_ck_m.json` | checkpoint F: M, Twin, M-Twin | 24 launches, 69 comparisons, 0 differences | passed |
| `native_ck_noterm.json` | checkpoint F: N4, N5a, N5b | 21 launches, 18 comparisons, 0 differences | passed |
| `native_ck_other.json` | checkpoint F: M, Other, M-Other | 24 launches, 70 comparisons, 0 differences | passed |
| `native_ck_path.json` | checkpoint F: N6, N7, N10 | 24 launches, 8 comparisons, 0 differences | passed |
| `native_ck_shift.json` | checkpoint F: S1, S2, S1c | 27 launches, 30 comparisons, 0 differences | passed |
| `native_ck_story.json` | checkpoint F: E2, E3, E4 | 27 launches, 12 comparisons, 0 differences | passed |

Linux: the source of Assignments 80 and 81, by ChatGPT, twice each, with the fingerprints of Windows. Not run: the programs on a second Windows computer, power loss.
