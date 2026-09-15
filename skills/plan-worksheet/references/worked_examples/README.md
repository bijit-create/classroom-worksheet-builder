# Worked examples

Seven complete specs that validate with zero errors and zero open warnings. Copy the nearest one and change it; do not start from an empty file.

Every one of them also classifies what it is teaching before it teaches it. `knowledge[]` holds the concepts, facts, principles, procedures and representations — each concept with the examples inside it and the near misses just outside — and every objective declares its `level` (`skill`, `subskill`, `competency`, `learning_outcome`) with the response class and example range that go with it. Read `../learning-goals-and-skills.md` before copying one: the commonest way to wreck a sheet is to call a topic, a property or a whole competency a "skill", and no amount of question-writing repairs it afterwards.

Two of them are worth reading for that alone. `g8_algebraic_identities_mixed.json` separates *choosing* an identity from *applying* one, splits judging an expansion from naming its mistake, demotes its three preskill gates to `subskill` so their failure is not recorded as failure of the objective, and keeps one `competency` where the learner picks the split unaided. `g5_evs_water_states.json` shows the same on a non-maths sheet: naming a state, naming a change, giving the states a change runs between, and saying which way the heat goes are four skills, not one, and explaining an observation is the competency above them.

Every one of them declares its example logic in `example_sets`: what each section holds constant, what it varies, and which two neighbouring items differ in exactly one deciding feature. Read those entries before the items; they are the design, the items are its output.

| File | Grade / subject | Purpose | What it shows |
|---|---|---|---|
| `g3_fractions_halves_quarters.json` | 3 · Mathematics | independent practice | figures (`fraction_bar`, `fraction_circle`, `grid`), `figure_fact` checks including yes/no via `equals`, a yes/no section with follow-ups in unpredictable order, MCQ distractors built from three misconceptions, draw-on-figure production items, a reteach table, justified `DUP_STEM` |
| `g6_line_segments.json` | 6 · Mathematics | assessment (exit check) | the DI kit's A1–A8 exit check rebuilt as a sheet: `path` figures (segment/ray/line/bent/curve, internal point), `is_segment` checks, varied orientation to avoid stipulation, production "show why" items, a verified curriculum record with sources, justified `GUESSING_LOAD` |
| `g5_evs_water_states.json` | 5 · EVS (non-maths) | revision | `match` with an extra distractor, `fill_blank` with a Hindi `stem_alt`, `table_fill`, MCQ with named misconceptions, `long_answer` with rubrics, `classify`; no oracle checks (the accuracy critic does the checking) |
| `g7_integers_generated.json` | 7 · Mathematics | homework | template items with `generator`, `{a}` and `{= a - b}` placeholders, `"answer": "{auto}"`, a number line that regenerates, `show_marks`, a shuffled section; run `make_variants.py` on it for Sets A and B |
| `g2_hindi_addition.json` | 2 · गणित | independent practice | a sheet written entirely in Hindi: `"language": "hi"` switches the sheet's own furniture too (grade word, minutes, answer label, footer), Devanagari option letters (क/ख/ग), the early-grade band's larger type and shorter sentence limit, and misconceptions and corrections written for a Hindi-medium teacher; one contrast pair (a sum that does not cross ten beside one that does) |
| `g8_algebraic_identities_mixed.json` | 8 · Mathematics | revision | **the worked case for a sheet with no figures**: four identities on one sheet, a juxtaposition set with the same letter and number where only one feature changes per step (sign → one bracket squared vs two brackets → opposites vs different numbers), a mixed "which identity?" section with a non-example, backwards items, a judged claim that is *right*, expansion items that do not give the split, two preskill gates, and `example_sets` and `preskills` throughout. It replaced four per-identity sheets that every other check had passed |
| `g4_rounding_nearest_ten.json` | 4 · Mathematics | independent practice | **the worked case for difficulty, scaffolding and the instructional-unit layer**: a five-section ladder where exactly one demand rises per step (help removed → numbers vary → other tasks interleave → a word problem that never says "round"), two scaffolds that each name the feature they point at, the item where they come off and the item that checks the discrimination with nothing on, and failure routes that name a distinguishing check rather than "practise more" |

## Run one

```
python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_worksheet.py" g3_fractions_halves_quarters.json
python "${CLAUDE_PLUGIN_ROOT}/scripts/render_worksheet.py" g3_fractions_halves_quarters.json --out /tmp/g3 --pdf --pages
python "${CLAUDE_PLUGIN_ROOT}/scripts/make_variants.py" g7_integers_generated.json --sets 2 --shuffle-options --shuffle-items --out /tmp/g7sets
```

## What they deliberately leave unverified

Six of the seven carry `alignment_status: "unverified"` with a note. That is honest, not lazy: the examples were written from lesson notes, not from an open textbook page, and the key prints that status so a reviewer confirms the chapter before release. Only the line-segment sheet is marked verified, because the NCERT section was inspected for the DI kit's reference lesson.

**Where to look for the instructional-design level.** `g4_rounding_nearest_ten.json` and `g6_line_segments.json` declare `instructional_units`: the one new relation each part of the sheet establishes, expands or integrates, and the unprompted items that test it. g4 shows one target carried across all five stages alongside three smaller ones; g6 shows a sheet that establishes nothing, because it is an assessment and the teaching happened in the lesson.

**Where to look for the fuller misconception record and the communication.** `g4_rounding_nearest_ten.json` and `g8_algebraic_identities_mixed.json` carry misconceptions with `kind`, `rule`, `predicts`, `competing_hypotheses` and `scope_observed`; `g4` and `g6_line_segments.json` declare each section's communication — the unit it serves, the generalisation it is meant to produce, the prompt it holds constant, and the misrules it must rule out.

**Where to look for figures as instructional objects.** Every figure in `g3`, `g4`, `g6`, `g2` and `g7` declares a `role` and a `perceives` sentence. `g6_line_segments.json` is the worked case for difference mode: each contrast pair's negative is the positive with one condition changed — FA5 is FA4 with arrowheads for endpoints and the interior point M kept — and the unlettered figures fall on both sides of the answer so lettering is not a cue.
