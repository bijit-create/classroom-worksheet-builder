---
description: Create a school worksheet and separate teacher answer key. Review the plan and questions before printing.
argument-hint: <class, topic, and teaching context> [--no-critics] [--sets N] [--tiers] [--letter]
---

# Make a worksheet

Plan the worksheet with the teacher, write and check the questions, then make separate student and teacher copies.

The request is in `$ARGUMENTS`. Use the `plan-worksheet` skill. Also read and follow
`${CLAUDE_PLUGIN_ROOT}/skills/plan-worksheet/references/make-worksheet-workflow.md` for the full
workflow. Preserve its checks, applying the trial support/evidence exceptions
and any explicit user instructions.

Explain the process as: agree on the goal, review the plan, check the questions, approve the content, then print.
Use the detailed workflow's two checkpoints unless the user has explicitly authorised proceeding.
`--no-critics` skips the separate AI reviews for a rough draft. `--sets N` makes additional sets;
`--tiers` makes versions with different help or demands; `--letter` changes the paper size.
When support is explicitly permitted, apply the supported-practice exception described in the planning skill.

Use everyday language with the teacher. Say “saved worksheet plan” for “spec,”
“help” for “scaffold,” and “possible explanation” for an unconfirmed misconception.
Explain any technical term that is necessary to understand a decision.
