<!-- Full command workflow. Resolve CLAUDE_PLUGIN_ROOT at runtime. -->

You are building **one worksheet** with the classroom-worksheet-builder pipeline. Three stages, two human decisions. Do not skip a checkpoint and do not decide on the human's behalf.

Input is in `$ARGUMENTS`: a brief in words, a path (chapter PDF, skill rows, an existing worksheet), or pasted rows. Flags: `--no-critics` skips the independent checks (for a rough draft only), `--sets N` also produces N parallel sets, `--tiers` also produces support/core/stretch versions, `--letter` uses Letter paper.

**One worksheet, even for several skills.** If the brief names several skills of one family (the four algebraic identities, the operations on integers, the states of water), the default is one sheet with a mixed section where the learner must decide which skill applies — not one sheet per skill. Say this to the user before planning; separate sheets remove the discrimination, and only the user can decide to accept that.

---

# Stage 1 — Brief, blueprint and example logic, then the human cuts

**1a.** Invoke the `plan-worksheet` skill and follow its Step 0a. If the brief lacks grade, purpose, what was taught before (including the worked example the class saw), what the sheet assumes learners can already do, or the documented misconceptions, ask for all of them in **one** message. Documented misconceptions live in the Content Master (`Common Misconceptions (Error Stories)`) or the teacher's notes; do not infer them when real ones exist. **If none exist, say so and build the sheet without them** rather than inventing a list: a misconception is a stable rule that predicts the same wrong answer on new items, and anything that fails that test is an error, which belongs in an option's `reason` or an error note.

**1b.** Run the skill's **Step 0b classification gate** before any blueprint, and show its table. Every extracted thing is labelled as exactly one primary type — concept, fact, principle/property, procedure/operation, representation, curricular outcome, task, or example — and only then are learner performances derived from it and grouped into skills. Do not ask for "the skills in the chapter": that question produces a list mixing an outcome, some competencies, some concepts and some exercise types, all called skills, and no later fix repairs it. Never infer the learning outcome from the chapter title or from where the exercises cluster; question frequency is not importance.

**1c.** Produce the two tables from Steps 1a–1c of the skill and show both:

- the **blueprint**: section, objective, item type, count, tier, which misconception each item can reveal, the item's job;
- the **difficulty ladder** (skill Step 1c), when the sheet builds across sections or puts help on the page: which one demand rises per section, what is propping the learner up, where it comes off and where the skill is checked without it;
- the **instructional targets** (skill Step 0c): one line per unit — the one new thing, whether this sheet establishes, expands or integrates it, and which items test it with the help off;
- the **communication** (the example set, skill Step 1b): per section, what is held constant, what varies, which two neighbouring items differ in exactly one deciding feature and which wrong rule that pair rules out, the prompt held constant, what the learner is meant to infer, and what else they could infer from these examples that the set must defeat. Then the two sheet-level answers: where on the sheet the learner must decide *which case* an item is, and what the sheet leans on that it does not teach.

Add one line on time and one on what will be unverified (textbook alignment, candidate misconceptions nobody has yet watched a learner hold, misconceptions found by search but not read).

> **STOP — you choose.** Ask plainly: *"Here is the plan for the sheet, and what each pair of neighbouring questions is meant to tell apart. Change anything — the mix, the count, the order, the pairs, what it should catch — before I write the questions?"* Then wait for a real answer. Do not proceed on a guess.

---

# Stage 2 — Write, validate, and let the independent checks vote

**2a.** Write the spec (skill Steps 2–3), including `example_sets` and `preskills` from the tables the user approved. Save it as `worksheets/<worksheet_id>/spec.json` unless the user named a place.

**2b.** Validate:

```
python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_worksheet.py" worksheets/<id>/spec.json
```

Fix every ERROR. Resolve or justify every WARN with a reason a reviewer would accept. A `SINGLE_CASE` or `NO_CONTRAST` warning is a design finding, not a formatting one: go back to the example-set table before justifying it. Re-run until clean.

**2c.** Render a learner-only copy for the leak check (no key on disk yet):

```
python "${CLAUDE_PLUGIN_ROOT}/scripts/render_worksheet.py" worksheets/<id>/spec.json --out worksheets/<id>/precheck --no-key
```

**2d.** Unless `--no-critics`, launch the checkers **in parallel** (six always; `learning-support-checker` as a seventh when the spec has a `difficulty_plan`). Each sees only what it needs. If they are not registered as agent types in your session, read the matching file in `${CLAUDE_PLUGIN_ROOT}/agents/` and follow it in a plain subagent.

- `answer-hint-checker` → give it `worksheets/<id>/precheck/learner.html` **and nothing else** → *"could a child score well by reading the test instead of knowing the maths?"*
- `learning-goal-checker` → give it the spec → *"is each thing here the kind of thing it is labelled as — is what is called a skill one performance, or a topic, a property or a whole competency in disguise; do the concepts have a real boundary; is each item evidence for the skill it names; and, where the sheet declares instructional units, is the one new thing per unit really one thing, and does the sheet honestly say whether it establishes, expands or integrates it?"*
- `example-checker` → give it the spec, the taught example if the user described one, and say whether the misconceptions are documented or candidates you named → *"could this set of examples teach the right rule and only the right rule — do neighbours differ in one feature, does anything never vary, does the learner ever have to decide which case it is?"*
- `learning-support-checker` → **only if the spec has a `difficulty_plan`** → give it the spec → *"does the ladder do what it says — is the section that claims no help really unhelped, does each prop point at the deciding feature, and does the help actually come off?"*
- `mistake-checker` → give it the spec, and say whether the misconceptions in it are the user's documented ones or candidates you named → *"can a child actually make the mistakes the curriculum expects, and would a wrong rule — including 'everything here is the same case' — still score?"*
- `reading-checker` → give it the spec → *"do the words ask exactly the intended question, at a reading load this grade can carry?"*
- `answer-checker` → give it the spec and any source passage → *"is every answer and every teacher note true?"*

When you report their results, describe what each checked in plain words, not by agent name.

**Do not edit the spec while they are reading it.** Checkers reading different versions produce verdicts you cannot compare, and a finding may already be fixed or may never have existed. Wait for all of them, then edit once.

**2e.** Read the verdicts. Each checker returns PASS, PASS WITH NOTES, or FAIL, and tags every finding BLOCKER, DEFECT or NOTE. Only a BLOCKER can fail a sheet.

- **No FAIL** → the sheet is ready for rendering. Apply the DEFECT fixes that clearly improve it, say which you took and which you left and why, and move on. Do not chase NOTEs.
- **One FAIL** → apply its `WHAT WOULD FIX IT` for the BLOCKER, re-validate, and re-run **only that checker**. If it fails twice, escalate to the human with both attempts.
- **Two or more FAIL**, or a FAIL from the example-set check → do not patch item by item. Go back to the example-set table for the affected section(s), redesign, and re-run them all. If Stage 2 fails a second full round, stop and show the human what keeps failing.

Judge the fixes before you apply them; a checker sees one dimension and can be wrong. If two checkers want opposite changes to the same item, or a fix would remove a distractor that probes a documented misconception, or would break up a contrast pair, keep the sheet as it is and say so in your report with the reason. You are the one who can see the whole design.

**2f.** Show the sheet in plain words: what it asks, in what order, which neighbouring questions differ in one thing and what that tells the teacher, where the learner has to decide which case an item is, which misconceptions it can reveal and where, what it assumes learners can already do, what the key will give the teacher, and what remains unverified.

> **STOP — you approve.** Ask plainly: *"Here are the questions and what the checks found. Happy with this, or should I change anything before I make the printable files?"* Then wait.

---

# Stage 3 — Render, look, deliver

**3a.** Invoke the `print-worksheet` skill:

```
python "${CLAUDE_PLUGIN_ROOT}/scripts/render_worksheet.py" worksheets/<id>/spec.json --out worksheets/<id>/build --pdf --pages
```

Delete the `precheck` folder. Read the console: validation, PDF status, leak scan.

**3b.** Look at `contact_learner.png` and `contact_key.png` and go through the render skill's checklist. Check that each contrast pair actually landed side by side on the printed page (two columns can separate a pair across a row; a page break can separate it across pages). Fix layout problems in the spec (columns, figure sizes, box heights, `page_break_before`) and rebuild. Do not hand-edit the HTML.

**3c.** If `--sets N`: invoke the `adapt-worksheet` skill, make the sets, render each, and check the keys differ and that no shuffled section carried a contrast pair. If `--tiers`: produce the three tier specs, validate and render each.

---

# Finish

Report briefly, **in plain words a teacher could read cold.** No internal names: do not write "spec", "MC2", "validator", "critic" or an agent's name. Say what happened:

- what the sheet asks, section by section, in one line each
- which neighbouring questions differ in exactly one thing, and what a learner getting the first right and the second wrong tells the teacher
- where the learner has to decide which case a question is, and the non-example if there is one
- which common mistakes it is built to catch, and which questions catch them
- what the sheet assumes learners can already do, and which question checks that
- what the teacher key gives: answers with reasons, how the examples are built, what a wrong answer means, what to do next, the class tally
- what the checks found, one sentence each, and what you changed because of them
- what a person still has to check: textbook chapter and page if unverified, any candidate (not documented) misconception, any misconception found by search and not read, the printed pages on the school printer
- where the files are: learner sheet, teacher key (keep them apart), the source spec to edit and rebuild

Offer, without doing it: parallel sets or tiers (`/make-worksheet-versions`), a Hindi or bilingual version, or a review pass with the full rubric once a colleague has looked at it (`/check-worksheet`).

## Cost note

This flow spawns six or seven checkers per sheet, and twice that if a section is redesigned. That is the price of an independent judge; a skill asking itself "did I pass?" always passes. For a quick draft, invoke the `plan-worksheet` skill directly instead, or pass `--no-critics`.
