<!-- Full command workflow. Resolve CLAUDE_PLUGIN_ROOT at runtime. -->

Review the worksheet in `$ARGUMENTS` using the `review-worksheet` skill from this plugin (the command is named `/check-worksheet` so it does not collide with that skill's name). If no path was given and the user pasted questions, save them verbatim to a file first; if nothing is apparent, ask for the sheet.

Follow the skill's steps in order. Two of them are easy to skip and both matter:

- **Step 1 protects Step 2.** Most hand-made worksheets keep the answer key in the same file. Find the key's heading before you read anything, and read only the learner range. Opening the file whole destroys the blind solve.
- **Step 2 is the blind solve.** Answer every item yourself, computing rather than estimating, before you look at any key. Then compare and report the tally.

Run the independent checkers (Step 4) by default, because a sheet being reviewed is usually a sheet about to be used. Six always apply; `learning-support-checker` applies only to a spec that declares a `difficulty_plan`. Skip them only with `--quick`, and then say in the report that you skipped them. If the agent types are not registered in the session, read their instruction files from `${CLAUDE_PLUGIN_ROOT}/agents/` and follow them in plain subagents. Hand `answer-hint-checker` a learner-only extract and nothing else; tell the others the grade; tell `mistake-checker` and `example-checker` whether a documented misconception list exists, and give `example-checker` the taught example if the user described one. `learning-support-checker` needs the declared stages; without them there is no claim to test, so skip it and say so.

Apply `references/rubric.md` from the skill's folder: critical blockers first, then the eight dimensions with one line of evidence each. Report in the skill's exact shape, including the blind-solve tally, the independent checks, and the limits of the review. Quote the sheet for every finding, and say what you could not see.

Change nothing. At the end, offer either to rebuild the sheet as a spec with the `plan-worksheet` skill, or a marked-up list of line-by-line edits for the original file.
