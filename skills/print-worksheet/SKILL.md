---
name: print-worksheet
description: Turn a saved worksheet file into separate student and teacher copies in HTML and, when available, PDF. Inspect the printed layout.
---

# Make printable files

Build the student sheet and teacher answer key from the same saved plan.

## Before starting

Read `references/detailed-workflow.md` for the complete procedure and its checks.
It preserves the detailed design rules. Follow any explicit user instructions
about scope and approval. File paths in that guide are relative to this skill's
directory unless they explicitly start at the plugin root.

For unfamiliar terms, use `docs/glossary.md` from the plugin root. Explain results
in ordinary classroom language, with an example when useful.

## Main steps

1. Read the saved `spec.json` file. Run the checks before generating files.
2. Generate `learner.html` and `key.html`. Request PDF files and page images when the required tools are available.
3. Read every export message. HTML success does not mean PDF export succeeded.
4. Look at the actual pages. Check labels, writing space, page breaks, and missing or clipped text. Fix the saved plan and rebuild if needed.
5. Keep the student sheet and teacher copy separate. Report which checks ran and which checks could not be completed.

Use `scripts/render_worksheet.py` from the plugin root. Never use a forced build to bypass a wrong answer for classroom use.

## Help and evidence

Read `skills/plan-worksheet/references/supported-practice-and-evidence.md` from the
plugin root when working with support or diagnostic claims. A task may permit
help, but success with that help must not be described as success without it.
A wrong answer suggests questions to investigate; it does not prove a student's
belief. The teacher key should explain what to check next.
