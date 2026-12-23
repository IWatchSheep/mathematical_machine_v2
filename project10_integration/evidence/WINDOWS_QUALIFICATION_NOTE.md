# Windows qualification note

**Status: publication evidence. Not a pass.**

On Windows, `independent_review_14c.py` still exits 1 on S14C-01b. The untouched script's temporary path contains a backslash, so the approved lexical policy returns `unsafe-path`. That exit is not a pass. On WSL the same script exits 0 and S14C-01b returns `accepted`.

On Windows, P17-06 and the Assignment 17 independent probe at P17-06 are not executed because symlink privilege is unavailable, WinError 1314. Those skips and that probe exit 1 are not passes. On WSL, P17-06 returns `TrustRefusal`.

The Windows S14-01 skip is the same privilege limit and is not a pass.
