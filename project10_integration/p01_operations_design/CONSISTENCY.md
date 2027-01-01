# Native equal-partitions, refine, and join-meet: consistency

Compared by Claude. ChatGPT's independent comparison is still to come.

| Governing text | Design | Code | Agreement |
|---|---|---|---|
| Bijection 3.1 | `equal_n6` has the four divisors of 6; `equal_n4_d3` has none | constants in `real_pins`; `Mathematics` enumerates all 32 and all 8 cut sets | yes |
| Definition 3.2, refinement | `refine_n4` | `Mathematics` compares blocks, not cut sets | yes |
| Definition 3.2, join and meet | `joinmeet_n12` | `Mathematics` searches all 2,048 cut sets of 12 | yes |
| 05a P2 | the join here is the union, not the gcd partition, which has blocks of 1 | {3,4,6,8,9}, not all eleven cuts | yes |
| §F.2.6 E-C | an absence is exit 0 and `completed` | no special branch | yes |
| P10.V3 "a non-existence result blocks dependants" | these plans have no dependant of the stage that consumes the absence | nothing to block. The rule itself was verified with fixtures (T04, T05) | not tested with real data |
| §G.2 commands of PROJECT-01 | five | five bound | yes |
| §G.4.3 invocation and bundle names | `EqualPartitionsRequest`, `RefineRequest`, `JoinMeetRequest` and results | `Operation` records | yes |
| §F.8 item 2 | no accepted component changed | only `project10_integration` | yes |

| Amendment | Before | Now |
|---|---|---|
| AM-67-1 | The four new folder names were possible names for the folder of an accepted `n = 6` count store | They are refused for every other case, as AM-61-2 and AM-61-3 did for describe. No accepted store has such a name |
| AM-67-2 | A describe or count configuration with only `equal-partitions`, `refine`, or `join-meet` as `integrated`: `foreign integrated command` | Still a `ConfigurationRefusal` with nothing written, but the reason is the one that the configuration already gets when it does not fit the selected command: `operation selection mismatch`, or that of its missing keys. This follows from the integration itself, as AM-61-1 did. Two commands together stay `foreign integrated command`. The Assignment 62 test `Selection.test_forbidden_operations` was changed for these three and says so |
