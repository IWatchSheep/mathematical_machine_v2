# The master example

**Status: version 1.0.0, shared source of the nine components that the Author accepted on 2027-01-01:** [`docs/ACCEPTANCE_82.md`](../docs/ACCEPTANCE_82.md). README §G.7 and §F.5: one musical-row example M with its twin, its variants, and the values that every project must give for it.

| File | Content |
|---|---|
| `m.py` | the supplied data of M: sounds, piece, story, composition, catalogue |
| `fixtures.py` | the fixture documents: M, the integer twin, `Other`, and the variants of §G.7.3 and §G.8 |
| `expected.py` | the expected values, written from the README, and the comparison with the stored results of a run |
| `run_native.py` | runs fixtures through the real `project10.exe` and writes one record |
| `run_direct.py` | runs single requests through the built programs themselves: counterexamples, refusals, exit statuses, and damaged installations |
| `raw.py` | keeps the raw files of a native run with a manifest, and checks a kept set again without the machine: digests, every stage against its request, result, and ledger entry, complete source keys, refused stages, and the expected values. For the sets of `run_direct.py` it compares recorded exits and digests only; that is no second native run, and no independent proof of which program answered. A report, a record, or a manifest of a wrong shape or with a value of a wrong type gives named problems (R79-02, D80-01). It authenticates nothing |
| `fingerprint.py` | the results of M and its twin with the components in one process, as one digest. Not native evidence |
| `traceability.py` | the ID table of README §G.12, `docs/TRACEABILITY_80.csv`: the code and the tests of each ID, and whether that code ran in those tests |
| `tests/` | each comparison of `expected.py` must be able to fail, and each kind of contradiction in a kept set must be named |
| `evidence/` | records of native runs, `native_*.json` and `direct_*.json`, with the failed ones. Labels with `ck_` are the formal checkpoints |

`m.py` and `fixtures.py` have no expected answer, and `expected.py` has no computation of one.

An abstract example. It contains no sound, and nothing is concluded from it about music or stories.
