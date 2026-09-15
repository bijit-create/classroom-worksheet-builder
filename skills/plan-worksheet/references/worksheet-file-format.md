# Worksheet spec reference (spec_version 1.0)

Trial 1.8 adds optional `support_policy`, scaffold `cue_role` / `cue_rationale`,
and item `diagnostic_check`. See [supported-practice-and-evidence.md](supported-practice-and-evidence.md)
for their schema, validation and teacher-only rendering. The base spec version
remains 1.0; existing worksheets need no migration.

One JSON object. Ids are letters, digits, `_` or `-` (max 40 chars). Unknown fields are ignored by the tools but keep them out; the six worked examples show every field in use.

## Top level

| Field | Required | Meaning |
|---|---|---|
| `spec_version` | yes | `"1.0"` |
| `worksheet_id` | yes | stable id, used in filenames and footers, e.g. `G3_FRAC_HALF_QUARTER_A` |
| `title`, `subtitle` | title yes | learner-facing |
| `grade` | yes | integer 1–12; sets the reading-load band and print sizes |
| `subject` | yes | e.g. `Mathematics`, `Environmental Studies`, `English` |
| `language` | no | BCP-47 for the `lang` attribute: `en` (default), `hi`, … Also picks the sheet's own furniture (grade word, "min", "Answer:", "Marks:", footer role): `en` and `hi` are built in, anything else falls back to English |
| `labels` | no | override that furniture per sheet: `{"grade": "Class {n}", "answer": "Write here:", "minutes": "{n} min", "marks": "Marks:", "learner": "Learner sheet", "key": "Teacher key"}`. Use it for a language with no built-in table, or house wording |
| `purpose` | yes | one of `guided_practice`, `independent_practice`, `assessment`, `delayed_check`, `homework`, `diagnostic`, `revision` |
| `time_minutes` | no | planned learner time; compared with the house estimate |
| `page` | no | `{"size": "A4"|"Letter", "orientation": "portrait"|"landscape"}` |
| `learner_fields` | no | header blanks, default `["Name", "Class", "Date"]` |
| `show_marks` | no | print `[n]` per item and a marks box in the header |
| `total_marks` | no | if given, must equal the sum of item marks |
| `font_scale` | no | multiply body size, e.g. `1.15` for low vision |
| `numbering` | no | `continuous` (default) or `per_section` |
| `instructions` | no | list of learner-facing lines shown in the header panel |
| `curriculum` | recommended | `{board, book, chapter, section, pages, alignment_status, note}`; `alignment_status` is `verified_by_user` only when a person has checked the page, else `unverified` |
| `sources` | recommended | `[{id, title, locator}]`; items cite them by `source_ids` |
| `preparation` | recommended | the teaching this sheet follows; warned when missing for independent purposes |
| `knowledge` | recommended | `[{id, type, label, meaning, ...}]`: the ideas the questions are about. `type` is `concept` / `fact` / `principle` / `procedure` / `representation`. A concept also takes `concept_kind` (`class` / `property` / `relational` / `comparative` / `structural`), `defining_conditions`, `positive_range`, `near_nonexamples` and `irrelevant_variation`. Without this, nouns get written down as skills. Full guide: `learning-goals-and-skills.md` |
| `instructional_units` | recommended | `[{id, target, target_kind, new_relation?, establishes, uses_concepts?, preskills?, phases, sections?, test_items, note?}]`: the instructional-design level. A **target** is the one new relation being established now — smaller than a skill, and a skill may need several. `target_kind` is `discrimination` / `relationship` / `operation` / `label` / `response` / `conditional`. `phases` is a list drawn from `establish` / `expand` / `integrate` saying what **this sheet** does with the target; it must agree with the D-stages of the unit's sections (D1 establishes, D2–D3 expand, D4–D5 integrate). `test_items` names the unprompted items that show it generalised. A worksheet is a delivery format: if `phases` includes `establish`, `preparation` must record the teaching that came first. Full guide: `learning-goals-and-skills.md` §3 |
| `preskills` | recommended | `[{id?, text, taught?, gate_item?}]`: what the sheet **assumes** and does not teach. A preskill is a subskill the sheet leans on, so `text` is a performance ("name the ten below", not "know the ten below"). Declare each one **once**: as a `subskill`-level objective when an item on this sheet gates it (the gate item's `objective_ids` points at it), or here when it is assumed. `objectives[].preskills` and `instructional_units[].preskills` then refer to it by id — an objective id or a `preskills[]` id — and a reference that resolves to nothing is an error. Ids default to `P1`, `P2`… |
| `objectives` | yes (≥1) | `[{id, level, text, response?, range?, uses_concepts?, requires?, preskills?, source?, skill_codes?}]`. `level` is `learning_outcome` / `competency` / `skill` / `subskill` — optional, defaulting to `skill`, but declaring it on any objective switches the structural checks on for the whole sheet. A **skill** needs a `response` (`point` / `choice` / `name` / `produce` / `construct` / `explain`) and a `range` saying which kinds of example it must work across. A **competency** lists the skills it coordinates in `requires`. A **learning outcome** needs a `source`: it is quoted from a curriculum, never inferred from a chapter title or from where the exercises cluster. `uses_concepts` points into `knowledge` |
| `misconceptions` | recommended | `[{id, text, source?, respond}]`; `respond` is what the teacher does when it appears. A misconception is a rule that predicts a specific wrong answer; a slip goes in an item's `error_notes` without `probes`. Richer record (recommended): `kind` (`misrule` / `stipulation` / `false_operation`), `rule` (the wrong rule, stated so it predicts; the statement of record — `text` stays as the shorter teacher-facing form with its example), `predicts` (`[{item, answer}]` — each named item must actually record it), `competing_hypotheses`, `scope_observed`, `scope_not_tested`, `induced_by` (teaching that could have caused it), `status` (`candidate` / `confirmed`; `confirmed` needs a `source`). Two items must be able to reveal it. Full guide: `understanding-mistakes.md` |
| `preskills` | recommended | `[{text, taught?, gate_item?}]`: what the sheet assumes learners can already do, where it was taught, and the item (if any) that checks it. Printed on the key; `PRESKILL_UNGATED` (INFO) when nothing checks one |
| `example_sets` | recommended | `[{section, holds, varies, contrasts: [{items, differs_in, rules_out}], new_instances?, target?, intended_generalisation?, wording?, rules_out?}]`: the **communication** per section — setup (`holds`), sameness (`varies`), difference (`contrasts`), testing (`new_instances`); and once `target` or `intended_generalisation` is declared, the unit it serves, what the learner is meant to infer, the prompt held constant (`___` marks the part that changes) and the wrong generalisations it must rule out (misconception ids and plain-language misrules). Full guide: `choosing-and-ordering-examples.md`. Warned when a section with three or more items has none |
| `difficulty_plan` | optional | `{target, learner_start?, stages, scaffolds, if_they_fail}`: what makes each part harder and what is propping the learner up. Silent when absent. Add it whenever a sheet builds across sections or puts any help on the page. Full guide: `planning-help-and-challenge.md` |
| `language_profile` | no | `{"max_words_per_sentence": n}` to override the band limit |
| `sections` | yes | see below |
| `figures` | no | object keyed by figure id, see `diagram-options.md`. Each figure also declares `role` (one of `example` / `minimum_difference` / `sameness_variation` / `prompt` / `representation` / `fact_system` / `response_surface` / `decorative`) and `perceives` — the end of the sentence *without this visual the learner would have greater difficulty perceiving or producing ___*. Declaring a role on any figure requires one on all. See `using-pictures.md` |
| `items` | yes | list of items |
| `key_extras` | no | `{"reteach": [{"if", "then"}], "notes": "..."}` printed on the key |
| `justifications` | no | `{"CODE": "reason"}` or `{"CODE:location": "reason"}`; turns a WARN into JUSTIFIED |
| `provenance` | yes | `{author, created, status}`; status is `draft` or `reviewed_prototype` only |

Grade bands and house limits (proposed policy, not a measured reading level):

| Band | Grades | Max words per sentence | Body size |
|---|---|---|---|
| early | 1–2 | 8 | 15 pt |
| primary | 3–5 | 12 | 13 pt |
| middle | 6–8 | 16 | 12 pt |
| secondary | 9–12 | 22 | 11 pt |

## Sections

```json
{"id": "A", "title": "Look and write", "instructions": "What fraction is shaded?", "items": ["Q1", "Q2"],
 "columns": 2, "shuffle": false, "page_break_before": false,
 "note": {"title": "Example", "text": "Half of 8 is 4. Share into **2** equal groups."}}
```

Every item must appear in exactly one section. `columns` 1–3 lays short items in a grid (good for drills). `shuffle: true` lets `make_variants.py --shuffle-items` reorder that section — never set it on a section whose order is pedagogical.

`page_break_before: true` starts the section on a new page. Use it when a section keeps splitting awkwardly, or to put the independent part of a sheet on its own sheet of paper.

`note` prints a boxed panel under the section instructions: the place for a worked example on a practice sheet, or a reminder of the taught wording. It is a string, or `{"title", "text"}` (pass `"title": ""` for no heading). It takes the same inline markup as a stem and is checked for reading load like any learner text. Keep the answer to an actual item out of it.

## Example sets and preskills

The example set is the design of a section written down: what every item keeps the same, what changes on purpose, and which two neighbouring items differ in exactly one deciding feature. It is what lets a reviewer tell designed variety from accident, and it prints on the key as "How the examples are built".

```json
"preskills": [
  {"text": "Add two integers with different signs, e.g. −4 + 9", "taught": "Integers, earlier this year", "gate_item": "G1"}
],
"example_sets": [
  {"section": "A",
   "holds": "the letter x, the number 3, the instruction 'Expand'",
   "varies": "one thing at a time: the sign, then one bracket squared against two brackets, then whether the numbers are opposites",
   "contrasts": [
     {"items": ["A1", "A2"], "differs_in": "the sign between the terms", "rules_out": "MC_ROTE"},
     {"items": ["A2", "A3"], "differs_in": "one bracket squared against two brackets with opposite signs", "rules_out": "MC_CONF"}
   ],
   "new_instances": "The note uses m and 2; no item repeats it with a new letter."}
]
```

- `contrasts[].items` are two or more item ids **in the same section, next to each other** in its `items` order (`CONTRAST_SPLIT` otherwise). A section with a contrast pair must not set `shuffle: true` (`CONTRAST_SHUFFLED`).
- `rules_out` is a misconception id, or free text for a wrong rule that is not in the list (`'a product of two brackets never has a middle term'`). An id-shaped value that is not a misconception on the sheet is an error.
- Every section with three or more items should have an entry (`EXAMPLE_SET_MISSING`); a sheet with misconceptions and no contrast pair anywhere is warned (`NO_CONTRAST`) unless its purpose is `diagnostic`.
- Independently of the declaration, a section whose every stem carries the same operator pattern — `(x-3)^{2}`, `(p-9)^{2}`, `(2a-b)^{2}` all read `−^` — is flagged `SINGLE_CASE`: the sign or operation never changes, so the learner never decides which case applies. Declaring a contrast in that section clears it; otherwise justify it as massed practice and point at the section that mixes the cases.

## Items: common fields

| Field | Notes |
|---|---|
| `id` | unique |
| `type` | see table below |
| `objective_ids` | at least one. Point it at the **skill or subskill** it is evidence for. It may name a competency *alongside* a skill; never instead of one, because one mark cannot confirm a competency |
| `uses_concepts` | no | ids from `knowledge` that this particular item leans on. Printed on the key as *Leans on:*, so a teacher can see what a wrong answer might really be about |
| `role` | `warmup`, `practice`, `gate`, `probe`, `expansion`, `production`, `review` (what job the item does) |
| `difficulty` | `support`, `core`, `stretch` — which learner the item is for, not how hard it is. `adapt-worksheet` uses it for tiers. What makes an item hard lives in `difficulty_plan` |
| `stage` | `D1`–`D5`, inherited from the section's stage in `difficulty_plan`; set it by hand only to override |
| `marks` | default 1 |
| `stem` | learner text with inline markup: `**bold**`, `__underline__`, `[[3/4]]` stacked fraction, `[[1 3/4]]` mixed, `^{2}` `_{2}`, `____` blank, `\n` line break |
| `stem_alt` | optional second-language line printed under the stem (not checked for length) |
| `figure_ids` | figures shown between stem and response |
| `follow_up` | a line printed after the response with ruled space, e.g. `"Show why."` |
| `follow_up_lines` | how many ruled lines the follow-up gets (default 1) |
| `answer_space` | `{"kind": "none"|"inline"|"box"|"lines"|"grid"|"dots", "width_mm", "height_mm", "lines", "label", "style"}`. Defaults per type: `inline` for `numeric` and `short_answer`; `box` for `draw` and `show_work`; `lines` for `long_answer`; `none` for the types that already draw their own response area (`mcq`, `true_false`, `match`, `order`, `classify`, `fill_blank`, `label_figure`, `table_fill`). Set it only to override |
| `answer`, `accept` | canonical answer and genuine alternatives (key only) |
| `check` | oracle check, see below |
| `key_note` | the reason / what to look for (key only) |
| `rubric` | for open items (key only) |
| `error_notes` | `[{probes, looks_like, means, respond}]` (key only). `probes` is optional: use it when the error is a documented misconception, leave it out for a slip worth naming anyway |
| `marks` | printed only when the sheet sets `show_marks: true`, but always summed for `total_marks` and always shown on the key. Set it even on a sheet that hides marks, so a teacher can switch them on |
| `source_ids` | ids from `sources` |
| `generator` | template variables, see Templates |

## Item types

| type | learner sees | required fields | answer shape |
|---|---|---|---|
| `mcq` | lettered options, inline if short | `options: [{id, text, probes?, reason?}]`. Only `id` and `text` are printed; `probes` and `reason` are key-only and never reach the learner, so the correct option carrying neither is invisible on the sheet | option id, e.g. `"b"` |
| `true_false` | two tick boxes (Yes/No if the answer is yes/no, else True/False; or `labels: ["Agree","Disagree"]`) | — | `"yes"/"no"/"true"/"false"` |
| `numeric` | answer box | — | number as text: `"3/4"`, `"−5"`, `"12 cm"` |
| `short_answer` | answer box | — | one string; alternatives in `accept` |
| `fill_blank` | blanks inside the stem | `____` in stem | list, one per blank |
| `match` | left items with brackets, lettered right items | `left`, `right` (pre-shuffled; one extra right entry is good) | `[[left, right], ...]` |
| `order` | chips plus empty boxes | `values` (3+) | the values in correct order |
| `classify` | chips plus an empty table with category columns | `categories`, `elements` | `{category: [elements]}` |
| `table_fill` | table with empty cells | `table: {headers, rows}` with `null` for blanks; optional `col_widths_mm` | full grid, same shape, blanks filled |
| `label_figure` | figure plus "A: ____" lines | `figure_ids`, `blanks: ["A","B"]` | list, one per blank |
| `draw` | box (grid/dots/box) or draw on the figure itself | — | optional; `rubric` required |
| `show_work` | working box plus answer line | — | final answer |
| `long_answer` | ruled lines | — | optional; `rubric` required |

## Checks (the oracle)

The check computes **what the correct answer to this item is**; the validator compares it with `answer` (and with every MCQ option, so two correct options are caught).

```json
{"type": "arithmetic", "expression": "3/4 + 1/8"}                 // exact fractions; also 7 × 8, 2^3, 1 1/2 * 2, sqrt(16)
{"type": "arithmetic", "expression": "8/2", "unit": "squares"}     // unit must match if the answer carries one
{"type": "arithmetic", "expression": "1/3", "tolerance": "0.001"}  // for rounded decimals
{"type": "compare", "left": "3/4", "right": "5/8"}                 // answer <, >, = or words like "greater"
{"type": "order", "values": ["3/4","1/2","5/8"], "direction": "asc"}
{"type": "figure_fact", "figure_id": "F1", "fact": "shaded_fraction"}            // numeric fact
```

**`equals` makes any check a yes/no one.** The oracle computes the value, compares it with the claim, and the item's answer must be that verdict — which is what a "Ravi says … Is Ravi right?" item needs. It works on all three computed types:

```json
{"type": "arithmetic", "expression": "1/2 * 14", "equals": "7"}                  // answer: "yes"
{"type": "compare", "left": "1/8", "right": "1/2", "equals": "greater than"}     // answer: "no"
{"type": "figure_fact", "figure_id": "F5", "fact": "shaded_fraction", "equals": "1/2"}
```

Facts by figure type: `fraction_bar`/`fraction_circle` → `shaded_fraction`, `shaded_count`, `parts`, `equal_parts`; `grid` → `cells`, `shaded_count`, `shaded_fraction`; `shapes_row`/`ten_frame`/`tally` → `count`; `base_ten`/`money` → `value`; `clock` → `time` (`"4:35"`); `angle` → `degrees`; `path` → `is_segment`, `endpoints`, `straight`.

Allowed expression grammar: numbers (integers, decimals, fractions `a/b`, mixed `1 1/2`, unicode ½), `+ - * / // % ^`, brackets, `abs min max frac sqrt round floor ceil gcd lcm pct`. No names other than template variables. Anything else is `CHECK_INVALID`.

## Templates (parallel sets)

An item with a `generator` is a template. The validator draws it once (seed 1) to check it; `make_variants.py` draws it per set.

```json
"generator": {
  "vars": {"a": [3, 9], "b": {"choices": ["1/2", "1/4"]}, "c": {"range": [0, 2], "step": "0.5"}, "d": {"expr": "a * 2"}},
  "constraints": ["a > b", "a != d"]
}
```

In every string of the item (and of figures it references): `{a}` inserts a variable; `{= a - b}` inserts a computed value; `{=mixed: a/b}` / `{=decimal: ...}` / `{=integer: ...}` choose the format. `"answer": "{auto}"` with an `arithmetic` check fills the answer from the check. Negative results print with a true minus sign; the oracle reads both. A figure with placeholders must be referenced by exactly one template item.

## Justifications

```json
"justifications": {
  "DUP_STEM": "Same question, new figure each time: wording stays stable on purpose.",
  "LONG_SENTENCE:Q9": "The quoted speech is read aloud by the teacher for this class."
}
```

Keys are `CODE` (all locations) or `CODE:location` (item id, `figure:F1`, `section:A`, `spec`). Only WARNs can be justified; ERRORs must be fixed.

## Validator codes worth knowing

### Classification (`learning-goals-and-skills.md`)

| Code | What it means |
|---|---|
| `KNOWLEDGE_AS_PERFORMANCE` | the objective says what the learner *knows*, or states a bare truth. Move it to `knowledge` and write the performance that uses it |
| `TOPIC_AS_PERFORMANCE` | no performance verb: it is a topic heading, not something anyone can be seen doing |
| `COMPOUND_SKILL` | two verbs each heading their own clause, so one mark is claimed for two abilities |
| `SKILL_NO_RANGE` / `SKILL_NO_RESPONSE` | nobody could write new items for it, or it does not say which response class it is |
| `COMPETENCY_NOT_COORDINATED` | a competency listing fewer than two skills in `requires` is a skill |
| `LEVEL_INVERSION` | a competency requiring a competency or an outcome |
| `ITEM_LEVEL_MISMATCH` | an item naming only a competency or an outcome |
| `LO_UNSOURCED` | a learning outcome with no `source` |
| `CONCEPT_NO_RANGE` / `CONCEPT_NO_BOUNDARY` / `CONCEPT_KIND` | a concept with no stated range, no near misses, or no kind |
| `CONCEPT_REF` | `uses_concepts` naming something not in `knowledge` |
| `NO_KNOWLEDGE_OBJECTS` | performances listed with no ideas behind them |
| `COVERAGE_OBJECTIVE` | a skill with no item; or a competency neither named by an item nor reached through its skills. An outcome never triggers this |
| `PRESKILL_REF` | a `gate_item`, or a `preskills` reference on an objective or unit, that resolves to nothing |
| `PRESKILL_NOT_A_PERFORMANCE` | preskill text written as knowledge ("know…") or as a topic |
| `ERROR_KIND_MISMATCH` | an error note's `kind` disagrees with the `kind` of the misconception it probes |
| `FIGURE_CONTRAST_UNCONTROLLED` | the two figures in a declared contrast pair differ in more than one feature family, or are different kinds of figure |
| `FIGURE_ANSWER_CUE` | a presentational feature (size, orientation, lettered or not) appears only on figures whose items share an answer |
| `TABLE_TOO_DENSE` | a fact table over sixteen content cells (headers not counted) |
| `FIGURE_NO_ROLE` / `FIGURE_NO_JOB` / `FIGURE_DECORATIVE` | once roles are declared: a figure with none, with no `perceives`, or with no instructional function |
| `REPRESENTATION_UNDECLARED` | INFO: figures drawn but no `representation` named in `knowledge` |
| `SCAFFOLD_TEST_NOT_IN_UNIT` | a scaffold's `unprompted_test` is not among its unit's `test_items`: two answers to "which item checks it unhelped?" |

### Instructional design (`learning-goals-and-skills.md` §3) — only when `instructional_units` is declared

| Code | Meaning |
|---|---|
| `TWO_NEW_THINGS` | one target introducing two new relations. The second needs its own unit |
| `TARGET_IS_A_TOPIC` / `TARGET_NOT_A_RELATION` | the target names a topic, or says what the learner *knows* |
| `TARGET_NO_KIND` | no `target_kind`, so a new label gets designed like a new discrimination |
| `PHASE_STAGE_MISMATCH` | the unit's phases contradict the D-stage of its own sections |
| `ESTABLISH_WITHOUT_TEACHING` | the sheet claims to establish a target with nothing in `preparation` |
| `UNIT_NO_TEST` / `UNIT_TEST_STILL_PROMPTED` | no unprompted test named, or every named test still carries the scaffold that taught it |
| `UNIT_SERVES_NOTHING` / `UNIT_REF` | the unit names no skill, or names a competency instead |
| `UNIT_NO_TARGET` / `UNIT_SHAPE` / `TARGET_KIND` / `UNIT_PHASE` | ERROR: missing target, bad id, unknown kind or phase |
| `SKILL_NO_UNIT` | INFO: a skill whose teaching happens on another sheet |


ERROR: `KEY_MISMATCH`, `DUP_CORRECT`, `ANSWER_NOT_IN_OPTIONS`, `DUP_OPTION`, `ANSWER_LEAK` (multi-word or numeric answer in the learner text), `FIGURE_MISSING`, `FIGURE_INVALID`, `ITEM_UNPLACED`, `NO_ANSWER_SPACE`, `NO_KEY`, `FILL_BLANK_COUNT`, `MATCH_SHAPE`, `ORDER_SHAPE`, `CLASSIFY_SHAPE`, `TABLE_SHAPE`, `TABLE_ANSWER_MISSING`, `CHECK_INVALID`, `STATUS_CLAIM`, `TEMPLATE_INVALID`, `BAD_ID`, `DUP_ID`, `EXAMPLE_SET_REF`, `EXAMPLE_SET_SHAPE`, `PRESKILL_REF`, `PRESKILL_SHAPE`.

WARN: `POSITION_BIAS`, `OPTION_LENGTH_CUE`, `PREDICTABLE_PATTERN`, `UNPROBED_DISTRACTOR`, `ALL_OF_ABOVE`, `ANSWER_CUE`, `ANSWER_LEAK` (single word), `MATCH_IDENTITY`, `ORDER_PRESORTED`, `OPTION_COUNT`, `GUESSING_LOAD`, `NO_PRODUCTION`, `COVERAGE_OBJECTIVE`, `COVERAGE_MISCONCEPTION`, `MISCONCEPTION_NO_RESPONSE`, `PREPARATION_MISSING`, `KEY_NOTE_MISSING`, `STIPULATION`, `SINGLE_CASE`, `EXAMPLE_SET_MISSING`, `EXAMPLE_SET_INCOMPLETE`, `NO_CONTRAST`, `CONTRAST_SPLIT`, `CONTRAST_SHUFFLED`, `LONG_SENTENCE`, `MULTI_ACTION`, `DEICTIC_UNANCHORED`, `JARGON`, `NEGATIVE_STEM`, `DUP_STEM`, `TIME_ESTIMATE`, `MARKS_TOTAL`, `ALIGNMENT_UNVERIFIED`, `FIGURE_UNUSED`, `FIGURE_COLOUR`, `SOURCE_REF`, `EARLY_GRADE_LOAD`.

INFO: `TIME_ESTIMATE`, `FOLLOW_UP_MISSING`, `WORDING_DRIFT`, `MATCH_NO_EXTRA`, `TEMPLATE_CHECKED`, `JUSTIFICATION_UNUSED`, `PRESKILL_UNGATED`.
