# Corrections of Assignments 65 to 69: expected results

Fixed before the code. "n" is each of the ten cases, with both plans.

| Case | Expected |
|---|---|
| Ordinary run of n | the same report bytes, evidence, store, and nine binding checks as before |
| D66-01: time limit 7999 in the opened run and the configuration, before the binding; also missing, text, true, or 8000.0 | ConfigurationRefusal "wrong container"; no store entry, no launch |
| The same, exchanged during the opening | the same |
| The bound case exchanged with another case of its operation, with everything that belongs to it | ConfigurationRefusal "<operation> request pin mismatch"; nothing written |
| A root or the anchor exchanged in the configuration after the opening | ConfigurationRefusal "wrong container"; nothing written |
| Exact copies of the values | a run as usual |
| D66-02: held request digest, held case, or whole binding changed or removed after the ninth check | the exact report and evidence of an ordinary run |
| The same before a check | TrustRefusal; no report; no crash |
| D66-03: records seen by the runner | the opened one is never among them, also not at the opening |
| The record of the runner, or the kept one, changed during the opening check | "substituted call metadata"; if the runner has findings, "artifact not approved" |
| D68-01: folder inside or around the program, the store, the anchor, a reserved root, the source, or the configuration's folder; a link; an older file; a configuration that cannot be read | exit 1, a message, and no file changed anywhere |
| A safe folder with a refused request | exit 2, `output.json` and `problems.csv` as before |
| A name that appears during the run | it keeps its bytes; exit 1 |
| D68-02: an expected failure that fails | 1 expected failure, 0 passed, pending |
| The same that passes | failed |
| A child that answers and then ends with 7 | failed |
| Malformed answer, missing, doubled, or foreign test | failed |
| A skipped test | pending, and named |
| Evidence absent; one byte changed | pending; failed |
