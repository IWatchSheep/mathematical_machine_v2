# Record of decisions for Assignment 70

## The Author's decision

On 2026-12-31 the Author wrote: "I accept ChatGPT's independent review of Assignments 65–69 and authorize Assignment 70 exactly as proposed." The review's recommendations are therefore recorded as follows. Nothing here says more than the review did.

| Item | Recorded state |
|---|---|
| Assignment 65, as its own snapshot | accepted as an isolated snapshot. Assignment 66 replaces it |
| AM-66-1, earlier refusal before writes | approved |
| AM-66-2, refusal of malformed records | approved |
| AM-66-3, binding of the time limit | goal approved. Technical acceptance waits for D66-01 and D66-02 |
| AM-66-4, AM-66-5, private records | approved in principle. Acceptance waits for D66-03 and the regression |
| AM-67-1, AM-67-2 | approved |
| The four new mathematical cases | confirmed by ChatGPT. The integrated code is not accepted yet |
| ED-3 "no CLI" | amended: the command `machine` is allowed, because §G.5.10 requires it. Its code is not accepted yet |
| Exit 1 for a broken trusted store | approved: a failure of trust, not a mathematical "does not exist" |
| PROJECT-10 executable | none now |
| Producer header of the report | proposed only, `REPORT_PRODUCER_PROPOSAL.md` |

## Engineering decisions, open to review

- **ED-70-1 to ED-70-5.** Identity before opening, comparison before a write, and a result made before the last check.
- **ED-70-6. Strict folder rule.** The review says "config subtree". Claude reads it strictly: the invocation folder may not lie below the folder of the configuration. An operator keeps the configuration in a folder of its own.
- **ED-70-6b. No error file for an unreadable, malformed, or unknown-version configuration.** The protected places are then not known. §F.2.6 E-C asks for an error object "if possible". Here it is not.
- **ED-70-7. File systems without links.** Outside Windows, publishing needs a hard link. Without one the command ends with 1 and writes no `output.json`.
- **ED-70-8. Every skipped test keeps a gate pending.** There is no list of permitted skips. On one computer a full pass is therefore impossible while tests exist that need another system.
- **ED-70-9. Evidence is looked for in `review/`,** which is not part of the commits. Where it is absent the gate says so and stays pending.

## Trust boundary, stated exactly

- **L2.** A change after the last binding check is not noticed. It cannot reach the report or the evidence, because both were complete before that check.
- **L3.** Whoever changes the code, the constants, the configuration before the run starts, the private fields of `RunState` or of the runner, or the frames of the interpreter can defeat every check. Neither a process nor a Python object is a security sandbox (§F.2.6 E-E.6).
- The folder of an invocation is checked at two moments. Someone else who exchanges folders between a check and a write is outside the model of one coordinator and one operator (ED-27).
