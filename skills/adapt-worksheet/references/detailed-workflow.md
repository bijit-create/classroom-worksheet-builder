<!-- Detailed instructions for the assistant. File paths in this guide are relative to the skill directory unless explicitly rooted at the plugin. -->

# Worksheet variants

Two different jobs share this skill. Decide which one the user means; they can want both.

## A. Parallel sets (same sheet, different numbers)

Goal: two or more sheets that are the same in every way that matters (objectives, item types, misconceptions probed, wording, figure styles, difficulty) and different in the numbers and the option order.

1. **Make items regenerate.** An item regenerates when it has a `generator`. For each item whose numbers should change, decide which numbers are variables, the range that keeps the concept (and the misconception) alive, and the constraints that keep the item well-formed:

   ```json
   "generator": {"vars": {"a": [3, 9], "b": [1, 9]}, "constraints": ["a > b"]},
   "stem": "{a} + (−{b}) = ?",
   "options": [{"id": "a", "text": "{= a - b}"}, {"id": "b", "text": "{= a + b}", "probes": "MC1"}, ...],
   "answer": "a", "check": {"type": "arithmetic", "expression": "{a} - {b}"}
   ```

   Write distractors as expressions of the wrong rule (`{= a + b}` for "adds the sizes"), so they stay diagnostic in every set. For open answers use `"answer": "{auto}"` with an arithmetic check. Figures that carry numbers (a number line's `points`, a bar chart's `values`) take `{a}` placeholders too, as long as only one template item references that figure. Items that must not change (a word problem with a hand-drawn figure) simply have no generator. Details: `plan-worksheet/references/worksheet-file-format.md` → Templates; example: `g7_integers_generated.json`.

   Keep ranges honest: a range that lets `a = b` may produce duplicate options (the validator's `DUP_CORRECT` will catch it) or a trivial item; add a constraint.

2. **Generate.**

   ```
   python "${CLAUDE_PLUGIN_ROOT}/scripts/make_variants.py" <spec.json> --sets 2 --shuffle-options --shuffle-items --out <dir>
   ```

   `--shuffle-options` reorders MCQ options per set and re-letters them (the key follows). `--shuffle-items` reorders items inside sections marked `"shuffle": true`; pass it twice to shuffle every section (do not shuffle a section whose order is pedagogical, such as guided-before-independent). Each set is validated; fix the template if any set fails.

3. **Render each set** with the render skill and look at both. Check the two keys differ where they should and that no set drew an awkward instance (a zero, a negative where the grade has not met them, a number line that runs off the end). Tighten a range if so and regenerate with the same `--seed`.

4. **Report**: what differs between sets, what is identical, and the seed, so the same sets can be rebuilt.

## B. Tiers (support / core / stretch)

Goal: three sheets a teacher can hand to different groups in the same lesson, on the same objective.

What **stays the same** across tiers: objectives, the misconceptions probed, section structure, wording style, figure style, the key format. If the support tier stops probing a misconception, it has stopped checking the thing that goes wrong.

What **changes**:

| | Support | Core | Stretch |
|---|---|---|---|
| Numbers | smaller, friendlier (halves and quarters; sums within 20) | as taught | larger, mixed, less friendly (thirds and sixths; crossing zero) |
| Scaffolds | a worked example as item 1; figures on every item; blanks with the first step done; one action per line | figures where taught | fewer figures; the learner draws the model |
| Steps | one step per item | one or two | multi-step, combine two ideas |
| Production | draw and show; short spoken reasons via a follow-up | write reasons | explain, generalise, find a counterexample, make up an item for a friend |
| Count / time | fewer items, same time | as planned | same count, harder items; or an extension section |

Make three specs from the core one: `<id>_SUPPORT`, `<id>_CORE`, `<id>_STRETCH`, each with its own `subtitle`. Change only what the table says. Validate and render all three. Do not label the tiers on the learner sheet in a way that ranks children ("Easy", "Group C"); use neutral subtitles or colours of paper.

## Report

Plain words: what versions exist, what differs, what is the same, where the files are, and what a person still has to check. Remind the teacher that a support tier is a route into the same objective, not a different objective.
