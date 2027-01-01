# Amendments and additions, decided on 2027-01-01

**Status: the Author approved AM-78-01 to AM-78-11, AM-78-12 with ChatGPT's correction, and AM-78-13, on 2027-01-01 with the authorization of Assignment 79.** ChatGPT had recommended them in its review of Assignment 78. Approval of an amendment is not acceptance of a component. The original README is not changed by this list. Claude proposed the texts as [`AMENDMENTS_78.md`](AMENDMENTS_78.md), which is kept as it was submitted.

No row changes a theorem, a definition, or an expected value.

## A. Readings of the README

| ID | README | What the candidate does | Why | Decision of the Author |
|---|---|---|---|---|
| AM-78-01 | §G.5.7 gives every step a phase and refuses a step without one. Fixture N-6 goes on after its first arrival | The steps up to the first arrival need a phase. A phase for a later step is refused. A path that never arrives needs a phase for every step. The whole path and its prefix stay two different results | 04a M1 ends the main journey at the first arrival, so a later step belongs to neither phase of it | **approved** |
| AM-78-02 | P09.V4: at least one witness of two objects with one skeleton | A statement about the test fixtures, shown with M and its twin, E1 and E2, and M and `Other`. A request with other fixtures is valid without a witness. Each witness that is given is checked | A rule for every request would refuse a request about one fixture | **approved** |

## B. Columns, tables, and values that §G.5 does not list

All **approved**.

| ID | Addition | Why |
|---|---|---|
| AM-78-03 | `Row1.width`, `Row1.offset` (PROJECT-04) | §G.6 I-21 wants them; §G.5.4 does not list them |
| AM-78-04 | the roles of `Integer`: `row-units`, `cycle-count`, `terminal-count`, `other`; the table `RowPair` (PROJECT-06) | §G.6 I-08, I-09 and U2 need the meaning of a number without a unit |
| AM-78-05 | `FixtureReading.composition`, `Projection.equals_row1`, `Loss.differs` (PROJECT-09) | P09.V2 wants a difference reported, and `preserved` alone hides it |
| AM-78-06 | `Witness.not_compared` (PROJECT-09), new in Assignment 78 | O77-02: a property that the rows cannot compare is not shown to be equal |
| AM-78-07 | the tables `Fixture…` with the fixture in front of each key (PROJECT-09) | §G.5.9 asks for it in `losses`; the same rows are used in `project` |
| AM-78-08 | `FixturePair`, `requires_fixture`, `from_fixture`, `input_sha256`, `output_sha256` (PROJECT-10) | two fixtures meet in PROJECT-09, and a report row names its two documents |
| AM-78-09 | `Contribution.checks_passed` (PROJECT-10), new in Assignment 78 | §G.5.10 has check rows only for edges. The fixture's own rows are checked too, and this records it |

## C. Scope

| ID | Approved | What stays possible later |
|---|---|---|
| AM-78-10 | PROJECT-01 stays as accepted, with n = 1, 4, 6, 12. `correspond` in the full machine has the same limit, L5 in every report | an extension needs a new reviewed PROJECT-01 release |
| AM-78-11 | The optional heights H₁ of §F.3 are not offered. §G.5.5 has no field for them | to add a field, or to leave them out for good |
| AM-78-12 | `correspond` compares the rows it was given, and `holds` is about these rows. It never says that they were published, also when every row names a source: it reads the names and not the documents. In the full machine, PROJECT-10 reads the published documents and reports that separately, in the checks X.V1 to X.V3 of the edges I-13, I-14, and I-20 and in limitation L9. **This is ChatGPT's correction**; the earlier text let the answer say "rows of published results" | — |
| AM-78-13 | **One** external backup device, the `BACKUPS` USB device, is enough for this project. §F.2.6 E-A.5 and §C of the README ask for two verified backups of every accepted version; this is the Author's explicit exception from them. The Toshiba drive is not used | a second device. One device is less safe than two: if this computer and the USB disk are both lost, the work is lost |

## D. Accepted code that is not changed here

| ID | Finding | Proposal |
|---|---|---|
| O78-01 | ChatGPT confirmed this finding. The accepted sorter (`machine_sorter/sort.py`) does not judge a `when` condition whose deciding column is a key column. Example: `TerminalSpan.status` is a key, and `n1` is required exactly when it is `valid`. §G.4.4.1 makes no exception. The rule documents of PROJECT-01 and PROJECT-10 have no such condition, so no accepted result is touched | **Recorded, no change now.** INFRA-03 is frozen and unchanged. The candidates judge these conditions in `machine_component`. A correction of the sorter itself needs its own amendment, a new version, and a new regression |
| L6 | The accepted sorter has the writer kind `edge` only for one pinned edge with one producer. An assembled request has several sources, so the full machine uses the kind `fixture` and says so in every report. `recheck.py` and the contribution rows make up for it | a writer kind for assembled requests, in the same later amendment |
| O73-01 | Line endings of ten files of the published coordinator | as before, open |
