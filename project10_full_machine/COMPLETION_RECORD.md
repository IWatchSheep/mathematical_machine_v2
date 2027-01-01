# The full machine — completion record

**Status: candidate of Assignments 77 to 79, not accepted.** This record is not an acceptance.

- Version 0.3.0, a candidate. Date 2027-01-01
- Design: five documents in [`design/`](design/), written in the same assignment as the code. The Author's approval is **open**. ChatGPT's own flowchart and comparison are in its reviews of Assignments 77 and 78
- Interface: [`INTERFACE.md`](INTERFACE.md). Traceability: [`TRACEABILITY.md`](TRACEABILITY.md)
- Tests: 167 passed, and 29 of the master example. `python -m unittest discover -t . -s project10_full_machine`
- Program: `project10.exe`, 45 files, PyInstaller 6.22.3, CPython 3.15.2. Not in Git
- SHA-256 of the program: `d2dbd0ad2b867d0bb73f43fa3e7f8b745d2698f5b2a2b3a3ef1d3bca0089b566`
- SHA-256 of its manifest: `87af28d6eebe181099d7ff6870f47af4e279ec3d60f76b8b61b6a14213e722ac`
- Independent review, the Author's decision, a commit: **open**

## Native records

All in `master_example/evidence/`. Labels with `e1_` were made in Assignment 79 with the present programs 0.3.0. They are the complete set for this version. Labels with `d1_`, and `c1_m`, `c1_machine`, `c1_groups`, are from Assignment 78 and the programs 0.2.0. All other labels are from Assignment 77 and the programs 0.1.0. The older ones are historical. The raw files are in the review archive.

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
| `native_trial1.json` | M, Twin, M-Twin | 24 launches, 57 comparisons, 0 differences | passed |

Not run: Linux, a second Windows computer, power loss.
