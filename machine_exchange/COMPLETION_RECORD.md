# INFRA-01 completion record

**Status: accepted and published.** A passing test is not a proof. The Author approved the INFRA-01 design and authorized Assignment 08 on 2026-12-17. Assignments 08A and 08B are corrections of that implementation. ChatGPT gave independent technical acceptance on 2026-12-17. The Author accepted the implementation the same day and authorized its publication. EX-01 through EX-06 are closed. The publication commit adds this component, and its parent is `5840e1a9927460993178adb9d2cbfa02b7cfff4b`. This record does not authorize a process runner, a sorter, a command-line program, an executable, or PROJECT-02.

## 1. Identity

- Component: INFRA-01 exact exchange
- Interface version: `1` of this repository. This is not the wire format version `1.0.0`
- Directory: `machine_exchange/`
- Date of this record: 2026-12-17

## 2. What was implemented

`core.py` translates `design/PSEUDOCODE.md` and follows `design/FLOWCHART.md`, including the Assignment 07A and 07B revision notes. The map is `TRACEABILITY.md`. The Python names are `INTERFACE.md`.

The component admits strict UTF-8 and one JSON object, checks a caller registry, keeps exact integers and rationals distinct from Booleans and floats, writes one canonical spelling, and packages the 14 wire kinds. The five resource bounds are the input size, the canonical size, the 100-digit bound, the depth bound, and the rejection-report bound.

No project schema is built in. Witness schemas are supplied by the caller.

## 3. Approved design

The five design documents were fingerprinted before this implementation and were not revised to match the program. The same digests match after it:

| File | Bytes | SHA-256 |
|---|---|---|
| `REQUIREMENTS.md` | 21801 | `9de1b70d15b7fe1759b39bf64df3301e4065e8bfdcf5c0483d616b3487554f09` |
| `PSEUDOCODE.md` | 17963 | `37f5242323b1112bb329ec3fa9034372193f2218b454cec6d99b775fee5edadd` |
| `FLOWCHART.md` | 11431 | `eb3d432e117a2b56fba30a09ead0f40c74ac1da0109f778f077802adc2030e52` |
| `CONSISTENCY.md` | 15225 | `5c0d2053c835e6ceaa2553e5059eac55ad09e558bf20064b5671abe6e8257921` |
| `EXPECTED_RESULTS.md` | 32149 | `1f4f557e065015616f54a14a7d4fffb63d6302489dc36db0ba85710d4e32c9bb` |

The copy is `evidence/DESIGN_FINGERPRINTS.txt`.

## 4. Checks

The expected bytes are in `tests/oracle.py`, which does not import this component, and in `design/EXPECTED_RESULTS.md`. The suite compares the program with those bytes. The program is not the oracle.

On 2026-12-17, CPython 3.15.2, Windows 10.0.19045, from the repository root:

- `python -m unittest machine_exchange.tests.test_exchange` — 37 tests in 3.340 seconds, OK. Failures: 0. Skips: 0. The process elapsed 3.637 seconds.
- `python -m machine_exchange.demo` — the printed fingerprints match the fixed witnesses. Exit 0. Elapsed 0.104 seconds.
- `python -m unittest project01_ordered_units.tests.test_project01` — 38 tests in 0.514 seconds, OK. Failures: 0. Skips: 0. The process elapsed 0.756 seconds.
- `python -m project01_ordered_units.demo` — agrees with the fixed examples. Exit 0. Elapsed 0.125 seconds.
- `python project01_ordered_units/evidence/extended_check.py` — `chains 511 pairs 87381` and `3 targeted boundary rejections passed`. Exit 0. Elapsed 1.118 seconds.
- `python project01_ordered_units/evidence/independent_check.py` and `python review/witness_check.py`, run on the complete Assignment 08B archive before this correction preserved it — both exit 0. The same two commands on the sealed archive are reported with the handover. They are not entries in the archive they check.

One earlier correction stayed inside the program. A typed string in a rational field is `wrong-type`. A wire fraction string is still parsed.

Assignment 08A made four further corrections, recorded before the change in `review/FAILURES_08A.txt`. A typed unpaired surrogate is `unpaired-surrogate`, and the error document and CSV stay UTF-8. `canonical_bytes` and `fingerprint` repeat the resource and field checks and refuse a forged spelling. An incomplete or cyclic registry record is `RegistryFault` before document admission. A repeated typed field is `duplicate-key` and writes no successful document.

Assignment 08B, recorded before the change in `review/FAILURES_08B.txt`, checks the whole public record before spelling. A forged format literal is not replaced by the exchange constants. A stored schema is refused unless it is the complete indexed snapshot. An incomplete fault is refused before an error document is written. The matrix is `review/RECORD_VALIDATION_MATRIX.md`. The design documents were not changed.

The same assignment then corrected the two remaining contract violations. A present fault line or column is a 1-based integer of at most 100 digits, and that check runs before an error document is spelled. A stored field table, nested array, or provenance input collection is a tuple. A caller list is still copied at construction. The design documents were not changed.

## 5. Not claimed

This record does not claim a mathematical proof or protection against arbitrary Python runtime modification. The runner, the sorter, a command-line program, an executable, and PROJECT-02 were not started. The fresh-clone rerun is reported with the publication handover.

## 6. Review

- Independent technical acceptance: ChatGPT, 2026-12-17, of the archive with 221 entries, 532,643 bytes, and SHA-256 `7da0395098743e6d0cc81fcc7e5f0a118a79d37676ca1813a1e25b5c7f42c3d3`. Assignment 08B is accepted. EX-01 through EX-06 are closed. The five design documents, the error vocabulary, the resource limits, and the canonical witnesses were unchanged in that review.
- ChatGPT's reported execution, CPython 3.13.5, Linux: exchange tests 37/37; PROJECT-01 tests 38/38; combined suite 75/75 in 2.347 seconds; both demonstrations passed; extended check 511 chains, 87,381 pairs, and three targeted boundary rejections; both mathematical listing fingerprints matched; six canonical witnesses matched; six explicit token positions matched; 48 additional coordinate and record-validation checks passed; six decode, encode, and fingerprint round-trips matched.
- Author's decision: the Author explicitly accepted the INFRA-01 exact exchange on 2026-12-17, after ChatGPT's technical acceptance, and authorized publication.

## 7. Publication

The file list is [`../docs/INFRA_01_PUBLICATION.md`](../docs/INFRA_01_PUBLICATION.md). The accepted bytes of `core.py` and the five design documents are in `evidence/ACCEPTED_FINGERPRINTS.txt`. `evidence/PUBLISHED_FINGERPRINTS.txt` records the working-tree digest and the Git blob digest. A blob is either identical to the working tree or that byte string with each CRLF reduced to LF. `.gitattributes` already requires LF in the repository and LF on checkout. `core.py` and the five design documents are not edited for publication.

`tests/test_exchange.py` accepts either of those two byte strings for the five design documents and for `core.py`. That comparison is the same line-ending relation Assignment 06A recorded for PROJECT-01. The exchange behavior is unchanged. The witness comparisons are unchanged.
