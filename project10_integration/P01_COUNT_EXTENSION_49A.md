# P01.count extension: Assignment 49A amendment and corrections

**Status: approved by the Author on 2026-12-28 as offline work, implemented, awaiting independent review and the Author's acceptance.** Written by Claude. This record adds to the frozen design in [`p01_count_extension_design/`](p01_count_extension_design/). That folder is unchanged. Only native `P01.count` for `n = 6` is accepted. PROJECT-10 is not complete. A passing test is not a proof.

## 1. The Author's decisions

| Item | Decision |
|---|---|
| T14.10 | Amended: the longest output STORE path is **187** characters, not 196. The input stays 200, and the overall maximum stays 200 |
| R49-1 | Confirmed. An unapproved record before the plan is admitted is `ConfigurationRefusal`, `wrong container` |
| R49-2 | Confirmed. Changed request bytes are `count request pin mismatch`, with no extra field |
| R49-3 | Confirmed. A binding fault after a refused report encoding is returned instead of `report admission failed` |
| D49-01 | Correct it |
| D49A-01 | Found by Claude during this assignment, before any code change. Claude stopped and asked. The Author decided to include it |

T14.10 was Claude's error in the design. An output STORE uses shorter temporary names than Claude assumed. The section root limits do not change.

## 2. D49-01, incomplete binding of the view

ChatGPT found that the check compared the digests recorded in the view, but not the bytes and the index themselves. The view can be changed in place, so changed content could pass.

The check now uses `real_config.approved_view(case, view)`. It returns a private copy of the view, or nothing. Nothing is a refusal.

```
PROCEDURE approved_view(case, view)
    # BC-48A-1, item 2: the view must agree with the original binding.
    IF case is not approved OR view is not exactly a RealContainerView: RETURN none
    IF rule bytes or architecture bytes are not exactly of type bytes: RETURN none
    IF ruleset id or a recorded digest differs from the case: RETURN none
    IF the SHA-256 of the actual rule or architecture bytes differs from the case: RETURN none
    index := the index read again from the approved rule bytes
    IF the index of the view differs in a type, value, length, or order: RETURN none
    RETURN a new view with the same bytes and the new index
```

| Point | Behavior |
|---|---|
| Every binding check of BC-48A-1 | Uses the new check. The number, place, and order of the checks are unchanged |
| Before the plan is admitted | `ConfigurationRefusal`, `wrong container` |
| After the plan is admitted | `TrustRefusal`, `count case not approved`, field `view` |
| Input and output STORE | Get the private copy, for the write and for the inspection after it. A change of the original view during a STORE cannot disturb the commit. The next check then refuses |
| Earlier refusals, installed and held-state failures, no established pair | Unchanged. They stay first |

## 3. D49A-01, type of the request bytes

The same check computed the SHA-256 of `opened.request_bytes` without checking the type. `None` or text raised `TypeError`, and the evidence of the run was lost. A `bytearray` with equal content was admitted at most points. The check now requires the exact type `bytes`. The refusal is the confirmed one of R49-2.

## 4. Engineering decisions

| Id | Decision | Reason |
|---|---|---|
| ED-49A-1 | The index is read again at each check. No reference copy is kept | A kept copy could itself be changed. Bytes with an approved digest cannot |
| ED-49A-2 | The order inside the index is compared too | The accepted sorter reads some parts of the index in order |
| ED-49A-3 | The reference sets the depth of the comparison | A malformed or endless index is refused and cannot raise |

No mathematics, pin, accepted file, or accepted test changes.
