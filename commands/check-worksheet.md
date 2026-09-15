---
description: Check an existing worksheet and explain what needs fixing. Keep the original unchanged.
argument-hint: <worksheet file or pasted questions> [--quick]
---

# Check a worksheet

Review the student's questions before looking at the answers, then explain the findings in plain language.

The request is in `$ARGUMENTS`. Use the `review-worksheet` skill. Also read and follow
`${CLAUDE_PLUGIN_ROOT}/skills/review-worksheet/references/check-worksheet-workflow.md` for the full
workflow. Preserve its checks, applying the trial support/evidence exceptions
and any explicit user instructions.

Use the full review by default. `--quick` skips the separate AI reviewers and must be reported as a limited review.
The full review uses six checkers, plus the learning-support checker when there is a plan for support.
Quote or point to each problem. State the fix and what could not be checked. Do not edit the original worksheet.

Use everyday language with the teacher. Say “saved worksheet plan” for “spec,”
“help” for “scaffold,” and “possible explanation” for an unconfirmed misconception.
Explain any technical term that is necessary to understand a decision.
