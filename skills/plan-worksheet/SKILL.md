---
name: plan-worksheet
description: Plan and write a school worksheet from a topic, chapter, or learning goal. Save the questions and teacher key in one worksheet file.
---

# Plan a worksheet

Turn the teacher's request into questions that check the intended learning.

## Before starting

Read `references/detailed-workflow.md` for the complete procedure and its checks.
It preserves the detailed design rules. Follow any explicit user instructions
about scope and approval. File paths in that guide are relative to this skill's
directory unless they explicitly start at the plugin root.

For unfamiliar terms, use `docs/glossary.md` from the plugin root. Explain results
in ordinary classroom language, with an example when useful.

## Main steps

1. Ask for the class, subject, topic, purpose, and what students have learned already. If the teacher has no records of common mistakes, say so.
2. Separate the idea being taught from the action the student will perform. For example, *place value* is an idea; *state the value of a digit* is an action.
3. Show a short plan: what each section asks, how long it should take, and what help is available. Explain any planned comparisons between questions.
4. Write questions, answers, explanations, and possible follow-up questions into `spec.json`. This is a saved worksheet plan; the teacher does not need to edit it by hand.
5. Check the answers and the saved file. Correct errors and explain unresolved warnings.
6. Use `print-worksheet` to make the files. The `/make-worksheet` command also runs separate reviews and asks the teacher to approve the content before printing.

## Help and evidence

Read `skills/plan-worksheet/references/supported-practice-and-evidence.md` from the
plugin root when working with support or diagnostic claims. A task may permit
help, but success with that help must not be described as success without it.
A wrong answer suggests questions to investigate; it does not prove a student's
belief. The teacher key should explain what to check next.
