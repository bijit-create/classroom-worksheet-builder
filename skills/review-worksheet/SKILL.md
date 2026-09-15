---
name: review-worksheet
description: Review an existing worksheet for wrong answers, unclear questions, answer giveaways, and print problems. Report fixes without changing the original.
---

# Review a worksheet

Explain what needs fixing and show the evidence from the worksheet.

## Before starting

Read `references/detailed-workflow.md` for the complete procedure and its checks.
It preserves the detailed design rules. Follow any explicit user instructions
about scope and approval. File paths in that guide are relative to this skill's
directory unless they explicitly start at the plugin root.

For unfamiliar terms, use `docs/glossary.md` from the plugin root. Explain results
in ordinary classroom language, with an example when useful.

## Main steps

1. Find where the teacher answers start. Read only the student questions first.
2. Solve the questions before reading the key. Then compare the answers. If you saw the key first, say that the independent solve was compromised.
3. Check the review criteria in `references/rubric.md`. A serious error cannot be cancelled out by good formatting or a high average score.
4. For a full review or classroom use, run the separate checkers described in the detailed workflow. Give the answer-hint checker only the student material.
5. Report problems, evidence, suggested fixes, and anything you could not inspect. Do not change the source worksheet during a review.

Only the saved JSON worksheet format receives the automatic checks. A PDF, photograph, or Word file needs a reading and visual review; do not claim it passed checks that did not run.

## Help and evidence

Read `skills/plan-worksheet/references/supported-practice-and-evidence.md` from the
plugin root when working with support or diagnostic claims. A task may permit
help, but success with that help must not be described as success without it.
A wrong answer suggests questions to investigate; it does not prove a student's
belief. The teacher key should explain what to check next.
