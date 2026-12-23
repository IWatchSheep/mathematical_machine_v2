# PROJECT-01 command-line design acceptance record

**Status: Assignment 22 append-only acceptance record.** On 2026-12-23 the Author accepted the amended PROJECT-01 CLI design and authorized Assignment 22, the command-line adapter implementation. This file registers ED-21A-5 and the implementation-reading clarifications. It does not rewrite the independent flowchart or the independent consistency originals. It does not authorize packaging, an executable, runner or coordinator binding, I-20, PROJECT-02, a commit, or a push.

## Received approval

The supplied archive is `PROJECT01_CHATGPT_ASSIGNMENT21A_DESIGN_APPROVAL.zip`. ChatGPT recommended technical acceptance of the revised four-pin/no-source CLI design with the explicit ED-21A-5 amendment. The Author accepted that amended design.

## Preserved Assignment 21A originals

The Assignment 21A working design is preserved in [`previous/assignment-21a/`](previous/assignment-21a/).

| File | Bytes | SHA-256 |
|---|---|---|
| `REQUIREMENTS.md` | 20,893 | `7cee47fe5af8ede6490592863bf158faff85b39674b46b16d85713913b2ffc00` |
| `PSEUDOCODE.md` | 12,550 | `a04f70f7a7954af69555c1429dd74622747f7f27b765d4742ad2686de36d2a5b` |
| `EXPECTED_RESULTS.md` | 12,423 | `eb6779ab1f71996e3fb8c10492de54f2a4b87627a9954a88e6c1456739d3bccd` |
| `GOVERNING_PASSAGES.md` | 12,679 | `790a648ec1e40b38e8841eccd3424357cfb34054ed1fcf68cf4106554cb252b1` |
| `API_MAPPING.md` | 4,374 | `0690981923c3efb2abf15ec2ae1235f6a59b523f12071a086ad8619a9b2ada7f` |
| `TRACEABILITY.md` | 2,535 | `a9b0b5a41315730cf630c9b5dadd2c2331cd4cd9084bafffe16598fef39e7c26` |
| `PLANNED_STAGES.md` | 1,640 | `583a6e7b2578c29e0c6c6b73201252b13f3f1fe4b1c8bd405950411695248034` |
| `FLOWCHART.md` | 5,569 | `66bff03fddd6871aaf684a6a9cef33781d3f4fbfdc8a13acd621782601e9497c` |
| `CONSISTENCY.md` | 9,905 | `6cf610ae6a84328b0d38663ba228119fc655265293ba609809b9aa5c32007efb` |

`REQUIREMENTS.md`, `PSEUDOCODE.md`, `GOVERNING_PASSAGES.md`, `API_MAPPING.md`, and `PLANNED_STAGES.md` remain those Assignment 21A bytes. `EXPECTED_RESULTS.md` receives the explicit ED-21A-5 row correction and the both-alternatives vector. `TRACEABILITY.md` is updated for the source adapter. ChatGPT's Assignment 21A `CONSISTENCY.md` review is adopted. Independent flowchart and consistency prefixes are unchanged.

## ED-21A-5

The Assignment 21A expected-results row "describe composition whose sum has more than 100 digits" said exit 2. The accepted wrapper returns `internal-failure` with message `composition sum exceeds 100 digits`. No core call. ED-21A-4 maps `internal-failure` to exit 1. The amended expected row is:

| describe composition whose sum has more than 100 digits | 1 | bootstrap then wrap 1; internal-failure representability guard | no |

The child writes the wrapper's canonical error bytes if safe and does not claim exit 2 or require `problems.csv`. The error document's category string does not determine the process exit. The wrapper is not modified. If the input contains other malformed or mixed fields, the accepted wrapper admission precedence decides.

Describe chains and compositions both present: exit 2, one wrap, no mathematics. Empty collection: exit 2. Mixed `n`: exit 2. Two valid same-`N` chains: exit 0. An unknown digest or metadata field is rejected by exact admission. A request digest cannot establish pin authority.

## Implementation-reading clarifications

These clarifications specify existing fail-closed intent. They do not add mathematical requirements or change accepted pins.

- Store the initial physical directory identity in the bound path context. Recheck that original identity and the required parents and ancestor checks at each I/O boundary.
- Use the actual opened descriptor ordinary-file and single-link check before reading, and handle close.
- Guard the absent final name throughout. Before the CSV write, recheck that CSV is absent and that the partial name is the already-created error evidence, not absent again.
- Recheck directory identity at every create. Fail closed on unknown stat. Only actual not-found is absence.
- No claim of protection against arbitrary concurrent hostile parent-directory replacement.
- The all-`ff` pilot decision remains.
- Check exact supported outcome types and fields. Mandatory result, error, and CSV bytes must be nonempty. Do not decode or re-encode a successful result merely to write it.
- If an unexpected outcome or byte shape occurs, exit 1 and attempt error evidence only when safe.
- Catch expected filesystem and trusted-API admission exceptions at the appropriate boundaries, including a missing registry `KeyError`. Error-factory failure terminates at exit 1 without recursive retry.
- Preserve the accepted `create_exclusive` API and handle close errors from it. Do not change `paths.py`.

## Source invocation

The Assignment 22 source entry point is:

```
python -m project01_ordered_units.cli <command> --input <absolute-input.json> --output <absolute-output.json.partial>
```

The five tokens after the module are the CLI contract. This is not a packaged executable. The child writes only the runner partial and, on input refusal, `problems.csv`. The child never writes `output.json`. Source process tests use fresh 32-hex directories. A source process result is not `Runner.execute` acceptance.

## Assignment 22A implementation corrections

On 2026-12-23 the Author authorized Assignment 22A. The accepted design, including ED-21A-5, is unchanged. Assignment 22 source and test originals are preserved in [previous/assignment-22/](previous/assignment-22/). The corrections keep the existing fail-closed intent:

- Restrict OS cwd separator conversion to native Windows spelling. On POSIX, refuse an unadmissible native cwd spelling rather than reinterpret a literal backslash. Do not rewrite argv paths. Do not change runner path rules.
- Guard incomplete trusted CHECK, Document, Tagged, Rejection, registry, and declared-N shapes at the existing admission boundaries. Authentic Rejection still selects bootstrap for one wrap.
- Read WrapperOutcome fields once under a guard and require an exact supported status string before comparison or writing.

These notes are not implementation acceptance.

## Assignment 22B implementation corrections

On 2026-12-23 the Author authorized Assignment 22B. The accepted design, including ED-21A-5, is unchanged. Assignment 22A source and test originals are preserved in [previous/assignment-22a/](previous/assignment-22a/). The corrections keep the existing fail-closed intent:

- Guard extraction and shape validation of the complete error-factory Rejection, including present required fields and nonempty error and CSV bytes. A malformed returned record is factory failure. Do not call the factory a second time.
- Validate each trusted pin declared N against the independent four-pin identities before constructing or selecting pins. Validate all four even when not selected.
- Check internal-failure result, error, and CSV fields before writing. Preserve legitimate absent error or CSV and valid optional CSV. Do not write CSV for exit 1. Do not re-encode valid bytes.

These notes are not implementation acceptance.
