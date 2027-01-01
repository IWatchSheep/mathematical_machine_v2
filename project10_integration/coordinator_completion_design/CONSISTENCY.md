# Command, demonstration, and verification entry points: consistency

Compared by Claude. ChatGPT's independent comparison is still to come.

| Governing text | Implementation | Agreement |
|---|---|---|
| §G.4.3 invocation `<command> --input <dir>/input.json --output <dir>/output.json` | the same, with one more argument, `--config` | extended. §G.5.10 F gives PROJECT-10 its own trusted configuration, and the common form has no place for it. The request must not carry it (E-E.1) |
| §G.5.10 F: exit 0 with the report when a stage failed | yes | yes |
| §G.5.10 F: exit 1 when the trusted configuration is broken | yes | yes |
| A broken trusted store: the text names no code | exit 1 | Claude's reading: the store and the held pair are part of what the operator trusts |
| §G.4.3 exit 2: error document and problems CSV | yes, one row, columns of the INFRA-03 CSV | yes |
| E-C exit 1: error document if possible | yes | yes |
| E-B.2 temporary name, no older output | yes | yes |
| E-D.5: every output records component, interface, artifact version, and input digest | the report bytes are exactly those of the accepted `run_machine`, without such a header; the digests are in `evidence.json` | **open.** The accepted report schema has no artifact version for PROJECT-10, because no artifact exists. The report was not changed |
| ED-3 "no CLI" | replaced | see REQUIREMENTS, On authority |
| PROGRESSIVE_VERIFICATION 5: library entry points, not a program | library functions, nothing printed | yes |
| the same, 6: gate record | identity, pins, counts, skips, pending. "Proof of actual invocation" is not in the record: native evidence is separate | partly, by design: a verification function must not start the accepted program unasked |
