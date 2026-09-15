<!-- Detailed instructions for the assistant. File paths in this guide are relative to the skill directory unless explicitly rooted at the plugin. -->

# Worksheet design

## Trial extension — read before designing

Read `references/supported-practice-and-evidence.md` when planning supports or diagnostic
claims. Its explicit aided-use contract overrides the local fading requirement
for named retained supports. Judge cues by what they reveal, not by colour words.
For numeric diagnostic items, compare the correct answer with candidate-rule
predictions. Print what the item does not establish and the follow-up needed.
Existing rules continue to apply where this extension grants no exception.

**One brief in → one validated `spec.json` out.** The spec is the whole worksheet: objectives, misconceptions, preskills, the example logic, figures, items, answers, teacher notes. Scripts turn it into the learner sheet and the answer key (see the `print-worksheet` skill), so you never hand-write a PDF and the key can never leak onto the learner sheet.

Why a spec and not prose: a worksheet has to be *right* in ways a fluent paragraph hides. Keys must match the maths. Distractors must come from real errors. Answers must not sit in the stem. The order must not be guessable. Reading load must fit the grade. And — the part a fluent sheet hides best — **the set of examples must let a learner learn the right rule and nothing else.** The validator checks the mechanical half of this list; you own the other half. Writing the spec forces every decision into the open.

## Read this first

Open `references/worked_examples/README.md` and then the one example closest to your job. Seven complete, validated specs are there (Grade 3 fractions with figures; Grade 6 line segments as an exit check; Grade 5 EVS non-maths; Grade 7 integers as a regenerating template; Grade 2 addition written entirely in Hindi; Grade 8 algebraic identities as one mixed discrimination sheet; Grade 4 rounding as a five-stage fade ladder). Copy the nearest one and change it. An exemplar moves your output more than a rule does.

For any sheet that props the learner up anywhere, or that is meant to build across its sections, read `g4_rounding_nearest_ten.json`: it shows a ladder that raises one demand per step and support that actually comes off.

For any sheet whose items are expressions, numbers or sentences rather than drawings, read `g8_algebraic_identities_mixed.json` even if the topic is different: it shows how the difference and sameness principles look when there is no figure to vary.

Open the other references only when a step sends you to them:

| Reference | Open when |
|---|---|
| `references/learning-goals-and-skills.md` | **Steps 0b and 0c, every time.** What counts as a concept, a skill, a competency and an outcome, the tests that tell them apart, and the instructional target and unit layer beneath them |
| `references/understanding-mistakes.md` | **Step 0a, whenever the brief names misconceptions,** and before writing any `error_notes`. What learning is, what a misconception is (a rule that predicts, not a wrong answer), the three kinds, and what else a wrong answer may be |
| `references/choosing-and-ordering-examples.md` | **Step 1b, every time.** The example set *is* the communication: examples + signals + arrangement, judged by what else a learner could infer from it. The five juxtaposition principles and how they map to the spec |
| `references/teaching-principles.md` | **Step 1b, every time.** The example-set table is built from it |
| `references/worksheet-file-format.md` | writing or debugging any field of the spec |
| `references/question-types.md` | choosing item types for the blueprint, or writing an item type you have not used |
| `references/writing-wrong-options.md` | writing MCQ options, true/false pairs, or error notes |
| `references/clear-language.md` | writing any learner-facing sentence, especially grades 1–5 or bilingual |
| `references/using-pictures.md` | **before adding any figure.** When a drawing is warranted and what job it does; difference mode (hold everything, change one thing) against sameness mode (vary on purpose); prompts that fade; the paper manipulative; tables as fact systems; the visual answer-leak |
| `references/diagram-options.md` | any figure: number lines, fraction bars, shapes, clocks, charts, tables — the *how to draw*, once `using-pictures.md` has settled the *whether* |
| `references/planning-help-and-challenge.md` | **Step 1c.** Any sheet that builds across sections, or puts any help on the page |

---

## Step 0a — Get the brief straight

Collect these before designing. Ask for what is missing in **one compact message**; assume sensible defaults for the rest and say what you assumed.

| Need | Why it matters | If missing |
|---|---|---|
| Grade, subject, topic or objective(s) | sets the band, the vocabulary, the item types | ask |
| Purpose: guided practice, independent practice, homework, assessment/exit check, delayed check, diagnostic, revision | decides whether teaching has already happened, and how strict the no-cue rules are | ask if unclear; default `independent_practice` |
| What was taught before this sheet (`preparation`), including the worked example the class saw | a worksheet does not teach a new discrimination; it practises or checks one. You also need the taught example so that your items are *new instances*, not the taught example with a new letter | ask; for a diagnostic, note that nothing preceded it |
| What the sheet assumes learners can already do (`preskills`) | a sheet on (2p−5)² leans on squaring 2p and on signed numbers. If a preskill is missing, the sheet fails for a reason that is not the objective, and the key cannot tell the two apart | name each; give it a one-item gate at the top of the sheet, or say honestly that it is unchecked |
| Documented misconceptions | distractors and error notes are built from them; invented ones make the key promise a diagnosis it cannot deliver | ask for the Content Master column *Common Misconceptions (Error Stories)*, the teacher's notes, or the chapter's own cautions. **If none exist, say so plainly and do not manufacture a list.** A misconception is a stable rule that predicts the same wrong answer on new items; a slip is an error and belongs in `reason` or an `error_note` instead. **Say which kind it is** — a wrong rule (`misrule`), a right rule held too narrowly (`stipulation`), or an unintended routine the teaching implied (`false_operation`) — because each needs a different correction. See `references/understanding-mistakes.md` and `references/writing-wrong-options.md` before writing any |
| Source: textbook, chapter, pages, or a pasted passage | the key cites it; alignment is `unverified` until someone has actually looked at the page | mark `alignment_status: "unverified"` and say so |
| Length and time, page size, language, bilingual lines, marks shown or not | layout and load | defaults: fit the time, A4, English, no marks |

When you write `misconceptions[].text`, state the belief and the answer it predicts. If you found a misconception by web search and did not read the source, say so in `source`; a citation you have not read is not a documented misconception.

State it so that it commits to answers **before** you write the items: a rule that predicts is a
rule that can be probed, and `"struggles with rounding"` predicts nothing. Then record what it
predicts (`predicts`), what else would produce the same wrong answer (`competing_hypotheses`),
the range it was actually seen over (`scope_observed`), and whether it is a `candidate` or has
been `confirmed` by someone who watched the pattern. Two items must be able to reveal it: one
wrong answer is an observation, not a pattern, and the validator says so.

And before blaming the learner, look at your own example set. If every positive on the page
shares the feature the wrong rule names — every segment horizontal, every shaded part on the
left — the sheet is teaching the misconception it claims to catch. Record that in `induced_by`
and fix the examples.

**Several skills in one brief.** When the brief names several skills of one family — the four algebraic identities, the four operations on integers, the three states of water — the default is **one sheet**, with a short massed block per skill if needed and a **mixed block where the learner must decide which skill applies**. Four separate sheets, one per identity, remove the discrimination entirely: on the (a−b)² sheet every answer has the form a²−2ab+b² and the page has done the deciding. Make separate sheets only when the user insists after you have said this, and then put a small mixed section on each, or pair them with a mixed sheet.

If the user pastes skill rows (skill code, SWBAT, child-friendly line, misconception), each SWBAT becomes an objective and each misconception entry becomes a `misconceptions[]` row with its shorthand expanded into a full belief.

If the user gives a chapter PDF, read the relevant pages yourself (the Read tool reads PDFs) before writing items. Record the pages you actually looked at in `curriculum.pages` and `sources[].locator`. Do not cite pages you did not open.

## Step 0b — Classify before you design

**This gate is not optional and it comes before the blueprint.** Open
`references/learning-goals-and-skills.md` and work through it.

A chapter, a skill list or a pasted set of rows arrives as a flat list with everything at the
same indent: a curriculum outcome, some competencies, some skills, a few subskills, several
concepts, a property or two, a procedure, and some exercise types. Calling all of them "skills"
is the single mistake that cannot be repaired later by writing better questions — items get
written for things nobody can perform, and a wrong answer ends up meaning nothing.

Do **not** start from "read the chapter and extract the skills." That instruction produces the
mixed list every time. Start from this:

1. **List the content objects without labelling them as skills.** Just say what is there.
2. **Classify each as exactly one primary type:** concept, fact, principle/property,
   procedure/operation, representation, curricular outcome, task, or example.
3. **Derive learner performances** — what someone would be *seen doing*.
4. **Group performances into skills** only when they share the same operation, the same response
   class and the same example range.
5. **Identify which combinations of skills form competencies**, and name the skills each one
   coordinates.
6. **Take the learning outcome from the curriculum document with its source**, or record that
   there is none.

> Never infer the learning outcome from the chapter title, and never from where the exercises
> cluster. **Question frequency is not importance.** If there is no outcome statement, say so —
> an honest gap is better than an invented outcome that then shapes every item.

Nouns are the trap. "Commutativity", "reciprocal", "rational number", "the number line" and
"place value" are concepts, principles and representations. None of them is a skill. The skill is
the performance over them: *decide whether this equality shows commutativity*, *find the
reciprocal of a negative rational number*, *place a negative rational number between two marked
points*.

Then show the user a short classification table before the blueprint:

| What the source says | Type | If a performance: level, response, example range |
|---|---|---|

Record the result in the spec:

- **`knowledge[]`** — every concept, fact, principle, procedure and representation. Each concept
  needs `concept_kind`, `meaning`, `defining_conditions`, `positive_range`, `near_nonexamples`
  and `irrelevant_variation`. The near misses matter most: each should differ from a positive in
  exactly one defining condition, which is what stops the sheet's negatives being unrelated
  objects.
- **`objectives[]`** — each with `level` (`learning_outcome` / `competency` / `skill` /
  `subskill`), and for a skill a `response` and a `range`, and `uses_concepts` pointing into
  `knowledge[]`. A competency lists the skills it coordinates in `requires`. Prefix ids by level
  — `K_`, `SS1`, `S1`, `COMP1`, `LO1` — so the level is visible at a glance.
- **Items** point at the **skill or subskill** they are evidence for. An item may name a
  competency *alongside* a skill; never instead of one. One question cannot confirm a competency.

Apply the three tests from the reference before you accept any label:

- **Skill:** one operation, one response class, one statable example range, practisable alone,
  failable identifiably. Two verbs each heading their own clause means two skills — *"name the
  change and say whether heating or cooling causes it"* is two performances and one mark cannot
  say which the learner has.
- **Competency:** coordinates two or more skills, non-routine, the learner chooses what to apply,
  judged over a body of work.
- **Learning outcome:** quoted from the curriculum, with a source.

The validator enforces this mechanically once any objective declares a `level`. Expect
`KNOWLEDGE_AS_PERFORMANCE`, `TOPIC_AS_PERFORMANCE`, `COMPOUND_SKILL`, `SKILL_NO_RANGE`,
`ITEM_LEVEL_MISMATCH`, `CONCEPT_NO_BOUNDARY` and `LO_UNSOURCED` to fire on a first draft: each
one names a classification you have not made yet, not a formatting problem.

## Step 0c — Name the one new thing, and say what this sheet does with it

Classification says what the objects *are*. It does not say what is being taught, and a skill is
not the right size for that. *"Select and use a property to simplify an expression"* is one
skill and five new relations; trying to establish it in one go produces a sheet nobody can
teach from. The atomic object of design is the **instructional target**: the one new relation or
operation being established now. Read `references/learning-goals-and-skills.md` §3.

For each skill, ask what genuinely new relations it needs, and write one **instructional unit**
per target in `instructional_units[]`:

- **`target`** — the one new thing, as something the learner does. One per unit. If it needs an
  "and", it is two targets and the second gets its own unit.
- **`target_kind`** — `discrimination`, `relationship`, `operation`, `label`, `response` or
  `conditional`. A new *name* for something the learner already does needs far less than a new
  discrimination; recording the kind is what stops them being designed alike.
- **`establishes`** — the skill or subskill it builds towards.
- **`phases`** — which of `establish`, `expand`, `integrate` **this sheet** carries. D1
  establishes, D2–D3 expand, D4–D5 integrate, so this must agree with your stages.
- **`test_items`** — the unprompted new examples that show the target generalised. Items still
  carrying the scaffold that taught it do not count.

> **A worksheet is a delivery format, not a unit of instruction.** It gives practice and produces
> evidence; it does not establish a new discrimination on its own. If a unit's `phases` include
> `establish`, the teaching that came first must be in `preparation`. A lesson is a *time
> container* and may hold several units or parts of them — never let either define what is taught.

Say in the plan, in one line per unit: *what the new thing is, whether this sheet establishes,
expands or integrates it, and which items test it without help.* `TWO_NEW_THINGS`,
`PHASE_STAGE_MISMATCH`, `ESTABLISH_WITHOUT_TEACHING` and `UNIT_TEST_STILL_PROMPTED` fire when
this has not been thought through.

## Step 1a — Blueprint before items

Write a blueprint table and show it. This and Step 1b are the decisions that matter most and the cheapest place to change course.

| Section | Objective | Item type | Count | Tier | Probes (misconception) | Job of the item |
|---|---|---|---|---|---|---|

The **Tier** column is `support` / `core` / `stretch`: which learner the item is for. It is not how hard the item is. What makes an item hard is decided in Step 1c.

Rules for the blueprint (reasons in `references/teaching-principles.md`):

- **Every objective gets items; every documented misconception gets at least one item where a child holding it would give a specific, recognisable wrong answer.** A sheet that cannot reveal the error the curriculum warns about is not testing the hard part.
- **Mix choice and production.** Ticking and circling show recognition; writing, drawing and explaining show production. Both kinds of evidence, unless the purpose is a quick diagnostic.
- **Practice before independence.** For a practice sheet, open with a short guided or worked section using the taught wording; the independent section comes after. For an assessment or exit check, there is no guided section, and every item is a *new* instance, not one seen in teaching.
- **Unpredictable order in independent sections.** No alternating yes/no, no runs of four, no "the answer is always (c)".
- **One new thing at a time.** Do not introduce an untaught item format on the same sheet as new content. Grade 1–2 learners meeting a match-the-columns layout for the first time are being tested on the layout.
- **Two-option items (yes/no, true/false) always carry a follow-up** ("Show why.") or sit next to a production item that asks for the reason. And at least one claim the learner judges must be *right*, or "always tick No" scores the section.
- **Expansion items leave the deciding step to the learner.** "Find 103² without long multiplication" is expansion; "Find 103² using (100+3)²" is substitution. A stem that gives the split, names the identity or marks the feature has moved the skill off the page.
- **Fit the time.** Minutes per item before the band factor: true/false ½ (1¼ with a follow-up), mcq ¾, numeric and fill-in-the-blank 1, short answer 1¼, order 1½, label a figure 1½, match and sort 2, complete a table 2½, draw and show-your-working 3, explain 1 + ~1 per ruled line. Then ×1.6 for grades 1–2, ×1.25 for grades 3–5, ×0.9 for 9–12. The validator prints the total.
- **Fit the page.** On A4 a one-line numeric item with an inline box runs about 15 mm, an MCQ with a wrapped stem about 45 mm, and a word problem with a working box about 75 mm. Roughly 12 short items or 4 long ones per page. Use `columns: 2` for short items, and `page_break_before` on a section rather than fighting the flow.

## Step 1b — The example set: what is held, what varies, what sits side by side

The blueprint says how many items of what kind. It does not say what the items *show*. That is decided here, section by section, and it is the part of a worksheet that teaches a wrong rule when nobody looks. Open `references/teaching-principles.md` and write this table for every section with three or more items:

| Section | Holds constant | Varies (the irrelevant) | Contrast pairs (side by side, differ in ONE feature) | Rules out | New instances? |
|---|---|---|---|---|---|

How to fill it:

- **Holds constant** — the concept, the wording, the setup: the same question, the same figure width, the same letter and numbers across a contrast set. Name it so a reader can check it.
- **Varies** — the features that do *not* decide the answer: orientation, length, position, labels, which letter, number first or second, a coefficient, two letters. Positives that vary these teach that they do not matter (sameness principle, DI08). Positives that all share one of them teach that it does (stipulation, DI14): six horizontal segments teach "horizontal"; six squares of a sum teach "squares are sums".
- **Contrast pairs** — two neighbouring items that are the same in everything except the one feature that decides the answer (difference principle, DI07; setup, DI09). (x+3)² next to (x−3)²: only the sign moved. (x−3)² next to (x+3)(x−3): only "one bracket squared" became "two brackets, opposite signs". Straight next to bent with the same endpoints. Two equal parts next to two unequal parts, one shaded in each. **This is where a documented misconception is actually caught:** the learner who holds it gets the first right and the second wrong, and the teacher can see which feature they have not learnt. Write the pair's ids, the one feature, and the misconception or wrong rule it rules out. A pair that also changes the letter and the numbers is a weaker contrast; say so or fix it.
- **New instances** — how the items differ from the worked example in the section note or in `preparation` (generalisation, DI11). An item that is the taught example with a new letter is rehearsal. Some rehearsal is fine on a practice sheet; a whole section of it is not evidence on an assessment.

Then ask the two sheet-level questions:

1. **Which cases must a learner choose between on this topic, and where on the sheet is the choice forced?** If every section is one case, the sheet cannot tell a learner who has learnt "everything here is (a−b)²" from one who can discriminate. Add a mixed section, and where the topic has a natural *non-example* (a product that is not an identity; a drawing that is not a segment), put one in.
2. **What does the sheet lean on that it does not teach?** Signed addition, squaring a coefficient, reading an arrowhead. Name each in `preskills`, and either gate it with one item at the top or say it is unchecked.

The table goes into the spec as `example_sets[]` and `preskills[]`, and the key prints it, so the teacher can read the design: "if a learner gets A1 right and A2 wrong, the sign is what they have not learnt." The validator checks the structure (the pairs exist, sit side by side, name a real misconception; every section with three or more items has an entry; a symbolic section whose every stem has the same sign pattern is flagged as one case). The example-set critic checks the sense.

## Step 1c — Say what makes it harder, and what is holding the learner up

Skip this only for a flat drill of one thing with no help on the page. Otherwise open `references/planning-help-and-challenge.md` and add a third short table.

The rule it exists to enforce: **difficulty is not a property of a question.** The same item is easy after five like it and hard after a page of something else. So do not label items easy, medium and hard. Say which *condition* changes, section by section:

| Stage | Section | What it is for | Which demand rises here |
|---|---|---|---|
| D1 | A | establish, with the feature made plain | the starting point |
| D2 | B | fade: same questions, help removed | help on the page |
| D3 | C | vary: orientation, numbers, close non-examples | how much the look changes |

Three rules decide whether the ladder is any use:

- **One demand at a time.** If a section removes the prompt *and* adds a close competitor *and* asks for an explanation, a failure there tells you nothing. The validator warns; you may justify a deliberate double step.
- **Every scaffold names the feature it points at, and when it comes off.** Support that never comes off is part of the question. A prompt that makes the *wrong* thing easy to see buys a right answer without the skill: colour-coding the answer is the classic, and the validator rejects it.
- **A rule printed in words does not fade.** A figure under an item is gone at the next item; a Remember box above a section is still on the paper three sections later, so the "unhelped" item is not unhelped. Keep the rule off the sheet, or rehearse the case with a figure instead.
- **Hard is not bad.** A segment against a ray is harder than a segment against a circle, and far more informative. Do not order items by how hard they feel.

Write it into the spec as `difficulty_plan` with `stages`, `scaffolds` and `if_they_fail`. The key prints the whole ladder for the teacher, including which demand to check first when a learner falls off.

Then stop and ask, plainly: *"Here is the plan for the sheet, what each pair of neighbouring items is meant to tell apart, and how the help comes off. Change anything before I write the questions?"* When you are running inside the `/make-worksheet` command, the command tells you where the checkpoints are; when invoked directly, present the tables and continue if the user has already said to go ahead.

## Step 2 — Write the spec

Start from `assets/spec_template.json` or a worked example. Fill in this order: header and curriculum → objectives, preskills and misconceptions (with `respond`) → `example_sets` from your Step 1b table → figures → items → key fields → justifications. Field-by-field reference: `references/worksheet-file-format.md`.

Write the file with a file-writing tool, not a shell heredoc. Teacher-facing text is full of apostrophes and quotation marks, and shell quoting mangles them.

Four things bite people writing their first spec, so decide them before you write items:

- **Numbers repeat.** After the build, the learner sheet is searched for every answer: a worded answer anywhere on the sheet is a leak, and a numeric answer counts as a leak when it sits next to its own question. Keep an item's own answer out of its own stem, options and figure caption.
- **`equals` turns any check into a yes/no.** `{"type": "arithmetic", "expression": "1/2 * 14", "equals": "7"}` checks "Ravi says half of 14 is 7. Is Ravi right?" — you do not need a figure to check a claim.
- **A worked example goes in a section `note`, not in the instructions.** `"note": {"title": "Example", "text": "..."}` prints a boxed panel under the section heading. Use numbers and a letter that no item repeats. `page_break_before: true` starts a section on a fresh page.
- **A contrast pair is two items in a row.** Put them next to each other in the section's `items` list, keep that section to one column if the chain matters, and do not set `shuffle: true` on it.

Per item, in this order:

1. **Stem** in learner language (`references/clear-language.md`): one action per sentence, within the grade band's word limit, technical words kept but shown, negation in bold (`**not**`), every "this/here/above" pointing at a figure the item actually has. Use `[[3/4]]` for stacked fractions, `____` for blanks, `**bold**`, `^{2}` and `_{2}` for indices.
2. **Figure**, from the primitive library only (`references/diagram-options.md`). No colours: figures are one ink and one neutral shade so styling can never encode the answer. Give every figure its own id and reference it from the item.
3. **Type-specific fields** (`references/question-types.md`). For MCQ: 3–4 options; every distractor is either `probes: "MCn"` or has a `reason` a child would pick it; the correct option carries neither. Numeric distractors are the numbers a child using the wrong rule *would actually produce* on this item, so compute them.
4. **Answer** in canonical form, `accept` for genuine alternatives (2/4 and 1/2; PQ and QP), never for wrong-but-close.
5. **`check`** whenever the answer is computable: `arithmetic` (an expression the oracle evaluates), `figure_fact` (shaded fraction, count, endpoints…), `compare`, `order`. The check computes *the item's own answer*; the validator compares. This is what stops a wrong key reaching a classroom.
6. **`key_note`**: the reason and what to look for, not a restatement of the answer. For the second item of a contrast pair, say what "first right, second wrong" means. Rubric for open items.
7. **`error_notes`** where a wrong answer means something: `{probes, looks_like, means, respond}`. Leave `probes` out for a slip.

Numbers that should change between parallel sets go in a `generator` (see `g7_integers_generated.json` and `worksheet-file-format.md` → Templates). Write `{a}` in text, `{= a - b}` for computed values, and `"answer": "{auto}"`.

## Step 3 — Write a key that teaches

The key is for the teacher's next ten minutes, not for marking alone. Make sure the spec has:

- `preparation`: the teaching this sheet follows (the validator warns when independent work has none).
- `preskills`: what the sheet assumes, and which item checks it. The key prints "not checked on this sheet" for the rest.
- `example_sets`: the key prints them as "How the examples are built", so the teacher reads the contrast pairs as a story: A1 right and A2 wrong means the sign.
- `misconceptions[].respond`: what to do when the error shows up. Model, test the missed item, return to the original task. Not "explain again".
- `key_extras.reteach`: if-then routes at class level ("if three or more learners get A1 right and A2 wrong, then…").
- Honest `curriculum.alignment_status` and `sources`. The key prints "NOT verified" until a person has checked the page. Never mark `verified_by_user` on the user's behalf.
- `provenance.status` stays `draft` or `reviewed_prototype`. The spec cannot declare itself approved or validated; the validator rejects that.

## Step 4 — Validate, then fix or justify

```
python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_worksheet.py" <spec.json>
```

Read the whole report. ERRORs block the build: wrong keys, leaked answers, broken references, unsafe checks, a contrast pair naming an item that is not there. Fix the spec, not the check. WARNs are real design smells (position bias, an unprobed distractor, a 15-word sentence for grade 3, an all-horizontal set of segments, a section whose every stem has the same sign pattern, a sheet with misconceptions but no contrast pair). Either change the design or add a justification a reviewer would accept:

```json
"justifications": {"SINGLE_CASE:section:A": "Massed practice of (a−b)² on purpose; section B mixes all four identities and forces the choice."}
```

A justification is a reason, not a way to silence the tool. "Fine as is" is not a justification. Re-run until there are no ERRORs and every WARN is resolved or justified. INFO lines are context; read them once.

## Step 5 — Hand off

Save the spec next to the user's other files (or in `worksheets/<worksheet_id>/spec.json` if they have no preference) and go to the `print-worksheet` skill for the learner sheet, key, PDF and page check. Inside the `/make-worksheet` command the separate checkers run before rendering.

---

## What goes wrong most often

- **One case per sheet.** Every item on the page is (a−b)², or every drawing is a segment, so the learner never decides which case it is. The page did the deciding. Add the mixed section; add the non-example.
- **A contrast that is not one.** The "pair" changes the sign *and* the letter *and* the numbers, so when the learner gets the second item wrong nobody knows which change beat them. Hold everything but the deciding feature.
- **The worked example re-lettered.** The note shows (m+2)²; the items are (x+2)², (y+2)², (p+2)². That is rehearsal; on an assessment it is evidence of nothing.
- **The stem does the deciding step.** "Find 98² using (100−2)²" tests substitution, not the choice of identity. Leave the split to the learner.
- **A slip listed as a misconception.** "Forgets the 2 in 2ab" predicts no particular answer and cannot be probed. State the belief and the answer it predicts, or file it as an error note.
- **An unchecked preskill.** (2p−5)² fails because the learner writes 2p² for (2p)²; the key blames the identity. Name the preskill; gate it with one item.
- **Answer in the stem** ("Shade one half. What fraction is shaded?"). The validator catches exact repeats; you must catch paraphrases.
- **Throwaway distractors** ("banana" in a fractions item). Every wrong option is a diagnosis or it is noise.
- **The longest option is the answer.** Write the distractors to the same length and form as the key.
- **Positives that all look alike.** Six horizontal segments teach "horizontal". Six bars shaded from the left teach "left". Six squares of a sum teach "the middle term is always positive".
- **Testing the format instead of the skill.** A new layout on an assessment sheet.
- **"Understands fractions" as an objective.** Objectives are what the learner will *do*: write, decide, shade, name.
- **Simplifying the words and changing the maths.** "Two points" is not "two endpoints"; "short" is not "bounded". Keep every quantifier, condition and negation.
- **A key that only says the answer.** The teacher needs the reason, the likely wrong answers and the next move.
- **Claiming alignment or approval you have not checked.** Say "unverified" and let the key print it.

## Your message to the user

Plain words a teacher could read cold. Do not use internal names (no "spec fields", "MC2", "validator codes") in the summary; describe things: "the questions that catch the equal-parts mistake", "the two neighbouring questions that differ only in the sign", "one warning about sentence length, fixed". Report: what the sheet asks and in what order, which pairs of neighbouring questions tell which mistake apart, where the learner has to decide which case a question is, which misconceptions it can reveal and where, what the sheet assumes learners can already do and whether it checks that, what the key gives the teacher, what is unverified and needs a person to check, and where the file is.
