<!-- Detailed instructions for the assistant. File paths in this guide are relative to the skill directory unless explicitly rooted at the plugin. -->

# Worksheet review

You did not write this sheet. Your job is to find what would go wrong in a classroom, with evidence, and to say what would fix it. You change nothing; you may offer to rebuild afterwards.

"Class N" in Indian schools means grade N; the band table below and the critics use grade numbers.

## Step 1 — Get the sheet in front of you *without* seeing the key

Step 2 depends on you answering the items before you see any answers, and **most hand-made worksheets keep the key in the same file, a few lines below the last item.** Opening such a file whole destroys the blind solve before you reach it, and you cannot un-see it. So find the key first, then read around it.

```
grep -n -i -E "answer key|answers|teacher copy|marking scheme|solutions" <file>
```

Read only the learner range (`sed -n '1,64p' <file>`, the PDF's learner pages, the DOCX paragraphs before the key). If you do read the key by accident, say so in the report and mark the blind solve as compromised — that is a smaller failure than pretending.

| Input | How to read it |
|---|---|
| `spec.json` | the learner and key fields are already separate. Run `python "${CLAUDE_PLUGIN_ROOT}/scripts/validate_worksheet.py" <spec> --json <report.json>`, then read the spec — skipping `answer`, `accept`, `key_note`, `rubric`, `error_notes` until Step 2 is done |
| Markdown, text, HTML | locate the key heading as above and read the learner range only |
| PDF | Read tool with `pages`; stop at the page where the key starts. Note figures you can see only as images |
| DOCX | `python "${CLAUDE_PLUGIN_ROOT}/scripts/extract_docx_text.py" <file>`; images are listed, not interpreted: say so |
| image / scan | Read tool; transcribe the items before judging them |
| pasted text | save it verbatim to a file so the review has a stable reference, then treat it as Markdown |

**Only a `spec.json` gets mechanical checks.** For every other input there is no validator, no leak scan and no oracle: the review is entirely a human read, and you must say so under NOT INSPECTED. Do not imply that a script passed a sheet it never saw.

Record what you could not see (a figure that did not survive extraction, a cropped page, pages nobody has rendered). "Not inspected" is a finding category, never a pass.

## Step 2 — Solve it blind

Answer every item yourself from the stem and figure alone. Compute; do not estimate; use Bash with Python for fractions and arithmetic. Note where you hesitated: those are ambiguities a learner will hit too. Only then read the key and compare, item by item. Every disagreement is a blocker until resolved, and you must say which side you believe and why. Count the agreements too — the report has a line for the tally, because a reader cannot otherwise tell whether you solved the sheet or skimmed it.

## Step 3 — Apply the rubric

Open `references/rubric.md` from this skill's own folder. Check the **critical blockers** first; any one of them makes the sheet not printable as it stands. Then score the eight dimensions 0–3 with one line of evidence each. Do not average across a blocker.

Look specifically for what a designer misses about their own sheet:

- the answer key printed on, or attached to, the learner's own copy;
- an answer visible in a stem or an earlier item;
- the longest option is the key, or the only option carrying an explanation, or the key sits in the same position all the way down;
- yes/no answers that alternate or run;
- every positive example alike in some irrelevant way (all horizontal, all shaded from the left, all the same size, every expression the same sign pattern);
- one case per sheet: every item is (a−b)², or every drawing is a segment, so the learner never decides which case applies and the page has done the deciding;
- no two neighbouring items that differ in exactly the feature a documented wrong rule gets wrong, so a wrong answer cannot be traced to a feature;
- items that are the worked example with a new letter, and application items whose stem gives the split, names the rule or marks the feature;
- a preskill the sheet leans on (signed numbers, squaring a coefficient, a notation) that nothing checks, so its failure looks like the objective's;
- a misconception list that names slips ("drops a sign") as if they were rules that predict an answer;
- a distractor no child would choose, or two options that are both correct;
- the same item twice, or a mark scheme that does not add up;
- a new format or a new method appearing for the first time in the assessed section;
- sentences beyond the grade band, pronouns pointing at nothing, negation without emphasis, synonyms drifting within a section;
- a key that only lists answers: no reasons, no likely errors, no next move;
- claims of alignment or approval nobody has checked.

## Step 4 — Independent checks

Run these **whenever the sheet is going to be used with learners** — which includes every hand-made sheet about to be printed, and any review the user calls thorough. Skip them only for a quick opinion on a draft, and say that you skipped them.

Launch the checkers in parallel. If they are not registered as agent types in your session, read the instruction file and follow it in a plain subagent instead:

| Checker | File | In plain words |
|---|---|---|
| `answer-hint-checker` | `${CLAUDE_PLUGIN_ROOT}/agents/answer-hint-checker.md` | could a child score well by reading the test instead of knowing the topic? |
| `learning-goal-checker` | `${CLAUDE_PLUGIN_ROOT}/agents/learning-goal-checker.md` | is each thing here the kind of thing it is labelled as: is what is called a skill one performance, or a topic, a property or a whole competency in disguise; do the concepts have a boundary; is each item evidence for the skill it names; and, where the sheet declares instructional units, is the one new thing per unit really one thing, and does the sheet honestly say whether it establishes, expands or integrates it? |
| `example-checker` | `${CLAUDE_PLUGIN_ROOT}/agents/example-checker.md` | could this set of examples teach the right rule and only the right rule: do neighbours differ in one feature, does anything never vary, does the learner ever have to decide which case it is? |
| `learning-support-checker` | `${CLAUDE_PLUGIN_ROOT}/agents/learning-support-checker.md` | does the difficulty ladder do what it says: is a section that claims no help really unhelped, does each prop point at the deciding feature, does the help come off and get checked without it? **Only when the sheet has a `difficulty_plan`**; skip it otherwise and say so |
| `mistake-checker` | `${CLAUDE_PLUGIN_ROOT}/agents/mistake-checker.md` | can the documented mistakes actually be made here, and would a wrong rule still score? |
| `reading-checker` | `${CLAUDE_PLUGIN_ROOT}/agents/reading-checker.md` | do the words ask the intended question, at a load this grade can read? |
| `answer-checker` | `${CLAUDE_PLUGIN_ROOT}/agents/answer-checker.md` | is every answer and every teacher note true? |

Most of them are written for a `spec.json`. On any other input you must hand them what the spec would have supplied:

- **the grade**, since there is no `grade` field to read;
- **the taught example**, if the user described the lesson, so `example-checker` can tell a new instance from the worked example re-lettered;
- **the misconception list**, if the user gave one. If nobody supplied one, say so explicitly when you brief `mistake-checker` and `example-checker`; the misrule critic may then name **candidates** — rules it can state and whose answers it can predict on unseen items — labelled CANDIDATE, and its verdict rests only on the shortcut-rule half of its check. A candidate cannot fail the sheet: a critic graded against a list it wrote is not independent evidence.
- **learner-only material** for `answer-hint-checker`: extract the learner range to its own file (`learner_only.md` or the learner pages) and give it that path and nothing else. Never hand it the key.

Each returns PASS, PASS WITH NOTES or FAIL, and tags findings BLOCKER, DEFECT or NOTE. Merge them into the report's INDEPENDENT CHECKS section, kept separate from your own. Where they agree with you, say that is independent confirmation rather than counting one finding twice. Describe each check in plain words, not by agent name.

Do not change the sheet while they are reading it: checkers reading different versions give verdicts you cannot compare. Wait for all of them, then act once.

Weigh what they say rather than passing it on. A checker sees one dimension: it can flag a distractor as implausible when it is the documented misconception's own answer, or ask for the opposite change to the one another checker wants. Where you disagree with a finding, say so and give the reason. A checker's FAIL is evidence for your verdict, not your verdict.

## Step 5 — Report

Use this shape. `BLIND SOLVE` and `INDEPENDENT CHECKS` are omitted only when you genuinely did not do them, and then you say why.

```
VERDICT: printable as is | printable after the listed fixes | needs redesign

BLIND SOLVE: <n> of <m> keys agree; disagreements at <ids>; <compromised, if you saw the key first>

BLOCKERS   each: where · what I saw (quote) · why it matters · the fix · how to re-check
MAJOR      each: where · what I saw (quote) · the fix
MINOR      one line each: where · what · the fix
NOT INSPECTED (what, and why)

INDEPENDENT CHECKS (one short paragraph per checker: what it checked, its verdict, what it found
                    that you did not, and where it confirmed you)

SCORES — eight lines, one per dimension, each "name — n — evidence":
  source fidelity · task and scope · example logic · language preservation and load ·
  assessment evidence · print and visual quality · key and correction · reproducibility

LIMITS OF THIS REVIEW (the rubric is an authored prototype, not a validated instrument; and the
                       human reviews still required: subject and curriculum, language against the
                       actual learners, the printed pages from the actual printer)

WHAT THE SHEET DOES WELL (two or three lines; a teacher should know what to keep)
```

Choosing the verdict: **printable as is** when no blocker stands. **Printable after the listed fixes** when the blockers are local edits — a wrong key, a leaked stem, a reordering. **Needs redesign** when fixing them would change more than half the items, or when the sheet's evidence base is wrong (it cannot reveal the mistakes it is meant to catch, or it can be passed without the skill).

Plain words. Quote the sheet; do not paraphrase a problem you cannot point to. Separate what you verified (computed, saw) from what you infer. Do not say a sheet "works" or "is aligned"; say what you checked.

Then offer, without doing it unprompted: rebuild the sheet as a spec with the `plan-worksheet` skill so the mechanical checks and the separate key apply, or a marked-up list of line-by-line edits for the original file.
