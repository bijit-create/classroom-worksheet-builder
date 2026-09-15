---
description: Make Set A and Set B, or versions with more or less help, from a saved worksheet.
argument-hint: <spec.json> [--sets N] [--tiers] [--seed N] [--no-shuffle]
---

# Make worksheet versions

Create the requested versions from the saved worksheet and check each one.

The request is in `$ARGUMENTS`. Use the `adapt-worksheet` skill. Also read and follow
`${CLAUDE_PLUGIN_ROOT}/skills/adapt-worksheet/references/make-worksheet-versions-workflow.md` for the full
workflow. Preserve its checks, applying the trial support/evidence exceptions
and any explicit user instructions.

If only a PDF is available, first use `plan-worksheet` to rebuild the saved worksheet plan.
`--sets N` makes N sets; the default is two. `--tiers` creates support, core, and stretch versions.
`--seed N` makes generated numbers repeatable. `--no-shuffle` preserves question and option order.
Explain what changes and what stays the same. Do not claim that shuffled options are new-number questions.

Use everyday language with the teacher. Say “saved worksheet plan” for “spec,”
“help” for “scaffold,” and “possible explanation” for an unconfirmed misconception.
Explain any technical term that is necessary to understand a decision.
