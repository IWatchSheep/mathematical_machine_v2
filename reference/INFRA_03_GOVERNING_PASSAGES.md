# INFRA-03 governing passages

**Status: citation record.** The Author approved the Assignment 14 amendment and authorized the implementation on 2026-12-17. Assignment 14C corrects the direct-edge and contribution-kind boundaries from the Assignment 14B review. The Author approved the ED-25 amendment, including the four engineering clarifications, and authorized Assignment 14D on 2026-12-18. On 2026-12-18 ChatGPT recommended acceptance of the INFRA-03 implementation, archive 473 entries, 1,429,371 bytes, SHA-256 `5fb3758acdac33501a79392bc7d7f33c6bbf4bc7bd4dd8bc7fcdef69cc10db9f`, and the Author accepted it. It is published as commit `1f4160b6feecd831975e5ad2f7a2c68d187f3f50`, whose parent is `59ab6b891e69b81302906a5c113db6144f41e15d`. This file does not authorize a commit, a push, PROJECT-10, a command-line program, or an executable.

The original README is the governing text. Size 541,060 bytes. SHA-256 `7e8cf5a9951339df2f4f1049026642aecf66f4db343fd5df20deb47cde4d0e78`. Where §G.4.4.14 and earlier §G.4.4 wording differ, §G.4.4.14 governs. Historical acceptance, the frozen fingerprint, and the original-machine commit ids are history. They are not an instruction to copy code into this repository.

Quotations are verbatim. A note under a quotation is not part of it.

## Precedence inside §G.4.4

```
**Status:** accepted in principle by ChatGPT (review of revision 3); this is revision 4 of the section. **Built, independently verified and frozen (2026-11-28).** How the implementation reads this section, the accepted corrections, the frozen fingerprint and the known limits are in **§G.4.4.14**, which takes precedence where the two differ in wording.
```

**Note, not part of the quotation.** "Built, independently verified and frozen" is the original machine's status. The precedence sentence is the reading rule for this design.

## One sorter

```
The Author's method, in brief: **describe the mathematics, the rows, the columns and their relationships; agree on them; then write code that references them.** One universal sorter, following approved rules, organizes the data of every executable into independently owned job sections, kept as separate sealed files.
```

```
| INFRA-03 | universal tagged-data sorter + rule checker (Author's proposal, §G.4.4) | library (`check`, `sort`, `tag`, `route`, `assemble`, `store`, `load`) | §G.4.4 | INFRA-01; uses INFRA-02 for routing published outputs | all executables' CLIs; P10 | INFRA-01, INFRA-02 | rule language 1.1.0; frozen code fingerprint `e24a99c1…5dd7` (§G.4.4.14) / bundled | verified (independent Linux regression: 405 tests, 402 passed, 3 skipped) | **[A]** frozen, `c35056c` |
```

**Note, not part of the quotation.** The fingerprint, the test count, and commit `c35056c` belong to the original machine. The operation names, the dependency on INFRA-01 and INFRA-02, and rule language 1.1.0 are the requirements.

## What routing is

```
**Honest limit (ChatGPT):** routing replaces hand-written *data transfer* only where every transformation can be expressed in the rule language of §G.4.4.4: selection, joins, copying and key mapping. **Any computation is an operation of an executable, never of routing.** PROJECT-10 keeps hand-written *scheduling* (order, invocation, recording).
```

```
**Built on, not duplicating:** INFRA-01 provides every document, exact number, canonical form and error; INFRA-02 provides every run and publication.
```

## Round trip and order

```
| S.V2 | **round trip, payload level, on the canonical order:** SORT(TAG(p)) = **normalize(p)**, where normalize sorts every table's rows by the canonical order of S.V3 and leaves everything else unchanged (scalars, empty tables, absent optional fields, SourceRef rows, list contents). For payloads already in canonical order, which **every published result is**, because executables emit their results through the generator's canonical encoder, this is byte-for-byte equality of payloads. Whole-document equality is not claimed (the envelope is regenerated) |
| S.V3 | **canonical table order:** rows are sorted by primary key under the typed order: key parts compared in key order; INT and NAT numerically; RAT numerically; TEXT, ID and ENUM by code point; BOOL false < true. Mathematically meaningful order is never carried by row position: it lives in index key columns (for example `group_index`, `step_index`) or in LIST values, both preserved. Shuffling the records gives the same payload |
```

## The two S.K11 wordings

§G.4.4.7:

```
| S.K11 | **sections:** every bundle has exactly one SectionRule, whose `command` is one of the rule set's commands; an output section has exactly one SectionWriter, of kind job, with component = owner (the rule set's executable) and command = the section's command; input writers are `fixture` or edges whose `to_bundle` is this bundle; no two commands share a section; the listed operations exist (§G.4.4.12) |
```

§G.4.4.12, the SectionWriter table:

```
| `kind` | ENUM(job, fixture, edge) | R | | **output sections have exactly one writer, of kind `job`**, which is (owner, command). Input sections have `fixture` and/or `edge` writers |
```

§G.4.4.12, the later checker paragraph:

```
- an output section's only SectionWriter row is its `owner` (writer kind `invocation`), and `owner` is the executable of the rule set (§G.4.4.7; revision 8 replaced the earlier `writers` list with SectionWriter rows);
```

§G.4.4.14:

```
| F-10 | the S.K11 wording in §G.4.4.12 (corrected above) |
```

**Note, not part of the quotation.** F-10 selects the §G.4.4.12 wording over §G.4.4.7. Inside §G.4.4.12 the table says `job` and the later paragraph says `invocation`. The design records this as Ambiguity A-1 and does not choose a token. WriterContext is specified separately.

## Writer context

```
**Writer identity ≠ provenance (ChatGPT, review of revision 7).** SourceRef rows record **where values came from**: fixtures and earlier runs. They are kept in a result, and they never grant permission to write. **The writer is the trusted context of the whole document**, handed to the sorter by its trusted caller (the INFRA-02 runner or the P10 coordinator), and never read from the records:
```

```
| `kind` | ENUM(invocation, fixture, edge, assembled) | R | `assembled` (revision 9): an input section built by ASSEMBLE; it carries `contributors`, the list of the individual fixture and edge contexts, each already authorized |
```

```
**Output check:** kind = invocation; component = owner; **command = the section's command** (so two jobs of one executable cannot write each other's outputs); the bundle = that command's result bundle; `ruleset_sha256` = the approved rule set; and the instance ID will be the invocation's `run_id`.
```

## Publication boundary

```
*Revision 7 said that replacing a sealed output was "impossible". That was wrong:* INFRA-02's `publish` writes with `os.replace`, which **can** replace an existing file (its accepted contract, unchanged), and its HMAC seal only proves which verified bytes belonged to which run **within one process**. Sections therefore use the section store of §G.4.4.13.
```

```
**INFRA-02's `publish` contract is not changed;** it stays available for person-named destinations, where replacement is intended.
```

```
**The stored section is exactly the verified output document's bytes.** Sorting a published output (TAG → SORT) is a **validation only** (S.V2): if it would give different bytes → `normalization-mismatch`, and nothing is stored; no derived document is ever stored under the original result identity.
```

```
5. `os.link(temp, final)` (no-overwrite), then remove the temp;
```

```
| S.OP.LOAD | (1) the ledger chain is intact from entry 1 to the head; (2) a ledger entry exists for the section → otherwise `section-unrecorded`; (3) the file's SHA-256 and size equal the entry → otherwise **`section-modified`**; (4) if the caller supplies a **trusted head digest**, the head equals it → otherwise `ledger-mismatch`. Only then are the bytes decoded (INFRA-01) and used. **Loading never writes** |
```

```
| SS-1 | **one ledger writer at a time:** an append first creates `ledger/.lock` exclusively (O_EXCL), and removes it afterwards. A lock that already exists → `ledger-busy`: refuse, never break it automatically, and report it for the person to resolve |
```

```
- Without an anchor, LOAD reports `chain-intact-unanchored`. That is accepted for ordinary-error protection, and says nothing about someone who rewrites both files and ledger.
- **Without an independently trusted head digest, a hash chain cannot detect that its final entries were removed** (truncation). Only the anchor detects that (ChatGPT).
```

**Note, not part of the quotation.** The sentence that names INFRA-02 safe-path and no-links rules does not state those rules. The accepted path policy of this repository's runner is the policy the design applies. `os.link`, the ledger, and the section rejection names belong to this component. `publish` stays the accepted runner operation.

## Known limits

```
- The sorter checks **structure, not meaning** (§G.4.4.10).
- Lists hold scalars only.
- Column conditions depend on one same-row column, and field conditions on one controller value.
- Durability against power loss is not claimed.
- An unanchored ledger rewrite is detected only with the trusted ledger head.
- Support is claimed **only for the verified rule language 1.1.0**, not for structures outside it.
```
