---
name: adapt-worksheet
description: Make more versions of an existing worksheet, with different numbers or different amounts of help, while keeping the learning goal clear.
---

# Make more versions

Use an existing saved worksheet to make the versions the teacher needs.

## Before starting

Read `references/detailed-workflow.md` for the complete procedure and its checks.
It preserves the detailed design rules. Follow any explicit user instructions
about scope and approval. File paths in that guide are relative to this skill's
directory unless they explicitly start at the plugin root.

For unfamiliar terms, use `docs/glossary.md` from the plugin root. Explain results
in ordinary classroom language, with an example when useful.

## Main steps

1. Find out whether the teacher wants Set A and Set B, more or less help, or both.
2. For new numbers, prepare reusable question patterns that preserve the intended rule and valid answer options. Keep fixed questions unchanged.
3. Generate each set and calculate its answers again. Keep planned comparison pairs together; do not shuffle away their purpose.
4. For more or less help, state what changes and what performance each version can show. Use neutral student-facing titles.
5. Check and print each version. Explain what differs and keep the saved plans so the versions can be rebuilt.

Use `scripts/make_variants.py` from the plugin root. A fixed question does not get new numbers just because its answer options are shuffled.

## Help and evidence

Read `skills/plan-worksheet/references/supported-practice-and-evidence.md` from the
plugin root when working with support or diagnostic claims. A task may permit
help, but success with that help must not be described as success without it.
A wrong answer suggests questions to investigate; it does not prove a student's
belief. The teacher key should explain what to check next.
