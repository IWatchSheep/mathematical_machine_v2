# Last boundary corrections: expected results

Written before the code. No mathematical answer is concerned.

| Situation | Before | Required |
|---|---|---|
| case or view absent, empty, an object, or a text, after the opening or while binding; ten cases, both plans | crash | `ConfigurationRefusal`, "wrong container"; nothing written or started |
| `base` the same; the whole opened record foreign | crash | the same |
| request bytes missing | crash | the pin reason of the operation, as for wrong request bytes |
| `runner` absent or foreign, a registry absent | crash, `runner` after a store write | "wrong container"; nothing written or started |
| another approved case, wrong view, wrong request, wrong limit, wrong selection | defined reasons | the same reasons |
| a malformed opening together with a selection for another operation | selection mismatch | the same |
| test passes, `tearDownClass` or `tearDownModule` is skipped | gate passed | 1 passed, one event, gate **pending** |
| test passes, the ending raises an error | failed | failed, 1 passed, one event |
| set-up skipped, no test started | skipped | skipped, one event, pending |
| one test missing, ending skipped | skipped | not-run, **failed** |
| event of another class or module, unknown phase, set-up event after a started test | accepted | invalid answer, not-run, **failed** |
| system identity in a new interpreter, Windows and Linux | Linux starts a process | no process |
