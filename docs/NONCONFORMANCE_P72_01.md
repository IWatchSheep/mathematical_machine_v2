# Nonconformance record P72-01

**Status: recorded by ChatGPT in its review of Assignment 72, and accepted by the Author on 2026-12-31 as a documented procedural exception. This does not change the rule for a later assignment.** Written by Claude, which made the deviation. This record is permanent.

## What happened

Assignment 72 asked that the order of the launches and the refusal of bad conditions be rehearsed **before** the ten native launches. Before them, Claude had rehearsed the clean run, fifteen faults at a launch, and the real command line without an integrated case. It had not rehearsed the refusal of bad conditions at the start, such as a changed source file, a changed older record, or a used evidence folder.

Claude noticed this after the ten launches and said so in its report. It then tested thirteen such conditions on disposable copies, with the unchanged script and without a launch. Each was refused, and the clean control passed.

## Effect

- The order required by the instruction was not kept. The later test cannot repair that.
- The real conditions themselves were checked before the first launch: source, program, older evidence, Git state, unused stores, and budget. All were as required.
- No launch was repeated, and no result was changed.

## The rule that stays

A rehearsal that is due before a launch is done before it. An incomplete one is a reason to stop. This event is no permission to do otherwise. The rules in [`NONCONFORMANCE_P50_01.md`](NONCONFORMANCE_P50_01.md) apply.
