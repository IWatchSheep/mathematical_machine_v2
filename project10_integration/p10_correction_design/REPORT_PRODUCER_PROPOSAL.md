# Producer header of the MachineReport (D68-03): proposal

**Status: proposed in Assignment 70, 2026-12-31. Not implemented. It needs a decision of the Author.** Until then the gate E-D.5 stays open, and the report of PROJECT-10 is exactly the accepted one: schema `p10.coordinator.schema` 1.0.0, without a header. `evidence.json` beside it is not a substitute.

## What the README asks

§F.2.6 E-D.5: "Every output records the producing component, interface and artifact versions, and the SHA-256 of each input file."

## What the accepted parts allow

Checked with `review/check_report_producer_70.py`, a model that changes no production code (`review/REPORT_PRODUCER_70.txt`):

- The accepted exchange has a place for the header, `provenance`. All 37 tested reports, ten of them with a failed stage, can carry it. Their contents stay the same.
- The accepted sorter checks such a report but gives it back without the header. The header must therefore be added after SORT, and the contents compared once more.
- A version must have the form `1.0.0`. The words "source" or "unpackaged", and a digest, are refused.
- The exchange checks the form of the input digest, not its truth. PROJECT-10 must compare it with the request bytes.

## Proposed header

| Field | Value |
|---|---|
| `component` | `P10` |
| `interface_version` | `2.0.0`, a reviewed step from interface 1, because readers see a new part |
| `inputs` | exactly one: `input.json` and the SHA-256 of the exact request bytes |
| `artifact_version` | **open, see below** |

The schema of the contents and its rule documents do not change. Old reports and native evidence are not rewritten. Interface 1 reports stay valid as interface 1. New expected report bytes are derived under a change record of their own. Negative tests: a missing, doubled, or foreign input; a wrong digest; a wrong component or version; a header that was lost.

## The open decision

A run from source has no accepted artifact, so it has no artifact version, and the format leaves no honest word for that.

| Option | Consequence |
|---|---|
| **A. Wait for an accepted PROJECT-10 artifact.** The header comes with it and names its real version | Nothing is invented. The gate stays open until then. **Claude recommends this** |
| B. Reserve `0.0.0` by decision, meaning "source, no accepted artifact" | Headers now. A reader who does not know the rule can take it for a version |
| C. Extend the accepted exchange with a source identity | The most exact. It changes accepted INFRA-01 |
