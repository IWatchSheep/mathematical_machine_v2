# Call protection of every native operation: requirements

**Status: Assignment 66. Designed and implemented by Claude on 2026-12-31 under the Author's master authorization of that day. Not yet reviewed by ChatGPT.** It continues `../p01_count_call_binding_design/`, which stays as approved.

**Corrected in Assignment 70.** ChatGPT's review found defects in this design and its code. Where they differ, [`../p10_correction_design/`](../p10_correction_design/) governs. The text below is unchanged.

It contains no mathematics. It changes no byte that is given to PROJECT-01 and none that is accepted from it.

| ID | Requirement | Governing source |
|---|---|---|
| E66.1 | Every rule of E64A.1 to E64A.9 and ED-64B-1 to ED-64B-4 holds for every native operation, not for a count only. The reason names the operation. Closes O64-2 and O64A-1 | README §F.2.6 E-E.1, E-E.3, E-E.7; §G.5.10 F |
| E66.2 | The time limit is read once, when the configuration is opened. The number that was checked then is the number given to the runner, compared with the sealed records, and written into the evidence. Closes O64-1 | README §F.2.6 E-B.4; P10.V1 |
| E66.3 | A later change of the time limit in the configuration or in the opened run is refused at the next binding check, with field `timeout_ms` | the same |
| E66.4 | The runner never holds the record that the run trusts. It gets a new record, made from the approved constants and the admitted work root, for each use. Closes L1 and L4 | README §F.2.6 E-E.1, E-E.7 |
| E66.5 | The record that the runner holds is compared with the constants directly before `execute` and directly after it | the same |
| E66.6 | `machine_runner`, `machine_exchange`, `machine_sorter`, and PROJECT-01 are not changed | README §F.8 item 2 |

## What is still trusted

These are assumptions, not defects that this component could repair.

- **L2.** A change after the ninth and last binding check is not seen. It cannot reach the report or the evidence any more, because both use the values held by the run.
- **L3.** Whoever can change the constants, the code, the state object, or the private fields of the runner can defeat every check. A process is not a security sandbox (§F.2.6 E-E.6), and neither is a Python object.
- One coordinator at a time uses a work root, section root, and anchor. Several threads in one run are not supported.
