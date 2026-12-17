# Extended check

**Date:** 2026-12-17

ChatGPT supplied `PROJECT01_CHATGPT_FINAL_CHECK.zip`. Its integrity check passed. It contains two files, copied here without alteration:

| File | Bytes | SHA-256 |
|---|---|---|
| `extended_check.py` | 1,376 | `d9060509762ec87949b4a1b098423d326798b2054542a37ac2d32651a5969857` |
| `REVIEW_RESULTS.txt` | 595 | `115892bf2cdecb437ba932f18d4de25b3887dc79fa009a4b2cf5d6732f4bb61a` |

The supplied archive is 1,281 bytes, SHA-256 `2c4eb487a672b07860f689cf4403bd927fa4af22ae8eda4c187d0b7cd0d4d5c4`. The archive itself is not part of the proposed commit. These two files are.

## Local run

Command, from the repository root, with `PYTHONPATH` set to that root:

```
python project01_ordered_units/evidence/extended_check.py
```

Interpreter: CPython 3.15.2, recorded in `ENVIRONMENT.txt`.  
Exit code: 0.  
Elapsed time: 1.011 seconds.  
The log is `EXTENDED_CHECK_RUN.txt`.

```
chains 511 pairs 87381
3 targeted boundary rejections passed
```

Failures: none. Skips: none. The script raised no assertion.

`core.py` was not edited. Its SHA-256 after the run is `494505d612b88d87e8101a83a9221a4e099000336167f418088d7963b959896e`, the accepted digest.

## Comparison with ChatGPT

`REVIEW_RESULTS.txt` records ChatGPT's Linux CPython 3.13.5 run: chains 511, pairs 87381, and the three boundary rejections passed. The local counts are the same. The machines and interpreters differ. The preserved script `project01_ordered_units/evidence/independent_check.py` is a different check. It does not import the component.
