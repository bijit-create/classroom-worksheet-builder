<!-- Full command workflow. Resolve CLAUDE_PLUGIN_ROOT at runtime. -->

<!-- Command name deliberately differs from the adapt-worksheet skill it invokes: a command and a skill sharing one name collide in the same namespace. -->


Make variants of the worksheet spec in `$ARGUMENTS` using the `adapt-worksheet` skill from this plugin. If no spec path was given, ask for it; if the user has only a finished sheet and no spec, tell them to build the spec first with `/make-worksheet` or the `plan-worksheet` skill.

- `--sets N` (default 2 when no flag is given): parallel sets. Convert the items whose numbers should change into templates as the skill describes, keeping distractors as expressions of the wrong rule, then run:

  ```
  python "${CLAUDE_PLUGIN_ROOT}/scripts/make_variants.py" <spec> --sets N --shuffle-options --shuffle-items --out <dir>/sets
  ```

  Drop `--shuffle-options`/`--shuffle-items` if `--no-shuffle` was passed; pass `--seed` through. Fix the template if any set fails validation. Render every set with the `print-worksheet` skill and check the keys differ where they should.

- `--tiers`: produce `<id>_SUPPORT`, `<id>_CORE`, `<id>_STRETCH` specs following the skill's table (what changes, what stays), validate and render each.

Finish in plain words: which versions exist, what differs and what is identical, the seed, where the files are, and what a person still has to check.
