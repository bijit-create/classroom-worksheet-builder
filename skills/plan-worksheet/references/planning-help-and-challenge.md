# Difficulty and scaffolding

**Trial amendment:** [supported-practice-and-evidence.md](supported-practice-and-evidence.md) takes
precedence over the blanket fading and colour statements below. Explicitly
permitted retained support is part of an aided task. Colour prompts require
functional review and a separate printing check; colour words alone do not prove
an answer leak. D1–D5 and response-demand rankings remain prototype conventions,
not established universal scales of learner difficulty.

## Difficulty is not a property of the question

The same item is easy or hard depending on who meets it and what surrounds it. "Is this a line segment? Explain." is trivial for a learner who has just done five of them with the endpoints marked, and hard for one who has been working on rays, has no prompt, and must answer in a second language. The drawing did not change.

So a sheet must not carry a single label. `difficulty: hard` tells a teacher nothing they can act on, and it tells a model nothing except to use bigger numbers and longer sentences, which is not what makes a task hard.

Record two things instead:

- the **stage**, which says what job this part of the sheet does in the ladder;
- the **demands**, which say which conditions make it hard there.

Then "harder" always has a reason attached, and when a learner fails you know which condition to check.

## The six demands

| Axis | What it means | Easiest → hardest |
|---|---|---|
| `support` | help on the page: a model, a reminder, a frame, a highlighted feature | `high` → `medium` → `low` → `none` |
| `interference` | other tasks between one target item and the next | `none` → `one` → `several` → `mixed` |
| `similarity` | how alike the competing answers or figures are | `low` → `medium` → `high` |
| `response` | what the learner has to produce | `point` → `choice` → `name` → `produce` → `explain` → `construct` — the same six words as a skill's `response` class, so the two can be compared directly |
| `variation` | how much the irrelevant features change | `none` → `some` → `wide` |
| `transfer` | how far the setting is from where it was taught | `none` → `near` → `wide` |

Support is the one that runs backwards: more support is an easier item. The validator uses that asymmetry, so do not invert it by hand.

Interference is the axis people forget. The source is explicit that a target repeated immediately is easier than one interrupted by a familiar task, which is easier again than one recovered after several. The skill never changed; the surroundings did.

## The five stages

| Stage | Job | Typical demands |
|---|---|---|
| **D1** | establish: meet the discrimination with the relevant feature made plain | support high, interference none, similarity low |
| **D2** | fade: the same knowledge with the temporary support gone | support drops, everything else held |
| **D3** | vary: irrelevant features change, close non-examples appear, near transfer | variation up, similarity up |
| **D4** | integrate: other known tasks interleave, competitors get more similar | interference up, response up |
| **D5** | transfer: a new setting or representation, support at zero | transfer up, support none |

### What the five stages are stages *of*

Not of difficulty, and not of five different skills. They are the instructional conditions on
**one target** — the one new relation being established — as it is established, expanded and
integrated:

```
ONE TARGET
      INITIAL TEACHING  →  D1   establish
      EXPANSION         →  D2   fade the prompt
                           D3   vary what does not matter
      INTEGRATION       →  D4   interleave with other tasks
                           D5   transfer to a new setting
```

This is why a ladder that climbs D1 → D5 while the target keeps changing is not a ladder at all:
each stage would be establishing something new rather than loosening the conditions on one thing.
If your sections genuinely cover several targets, say so — declare a unit per target in
`instructional_units` and give each the phases it actually occupies. The validator compares the
two and reports `PHASE_STAGE_MISMATCH` when a unit's phase contradicts the stage of its own
sections.

The consequence for D1: a worksheet cannot *establish* a target by itself. Initial teaching is
where the learner first meets the new relation under control; a sheet's D1 section is the first
written practice of something already taught. If a unit's `phases` include `establish`, the
teaching that precedes it must be recorded in `preparation`. See
`learning-goals-and-skills.md` §3 for the target and unit objects.

D1 to D2 is the important one and the one most sheets skip. The difficulty rises because the *help* was removed, not because the content changed. A sheet that never does this has taught the learner to work with the prompt.

## Raise one demand at a time

If a stage removes the prompt **and** introduces a close competitor **and** demands an explanation **and** moves to a photograph, and the learner fails, you have learned nothing. It could be any of the four, or their combination. The sheet bought a failure it cannot read.

The validator warns (`MULTI_AXIS_JUMP`) when two or more axes rise between consecutive stages. That is a house rule, not a law: sometimes two move together for a good reason, and you can justify it. But the default is one, because the point of a ladder is that a fall tells you which rung gave way.

## Hard is not the same as badly designed

Two traps sit on opposite sides.

**Too easy for too long.** Every item the same case, every positive the same orientation, the prompt always on. The learner succeeds because the page tells them what to do, and learns a rule narrower than the one you meant. The source calls the mechanism stipulation.

**Too hard too early.** Several demands raised at once, before the discrimination is established. The learner fails and the failure is uninterpretable.

And note the third thing, which people get backwards: a *minimum-difference* contrast is harder for the learner and better for the teaching. A segment against a circle is easy and uninformative. A segment against a ray is hard and tells you exactly what the learner has not got. Do not sort items by how hard they feel and call that a sequence. High similarity is often exactly what you want.

So: **do not simply delay every hard example.** Often the better move is to keep the hard example's essential structure and scaffold away the difficulty that is *not* the point. A classroom photograph is a far transfer task with high visual noise. Crop it, and the transfer survives while the noise goes.

## Scaffolding is not one thing

| Kind | Supports | Example |
|---|---|---|
| `perceptual` | noticing the relevant feature | the arrowhead drawn larger |
| `concept` | recalling the defining relationship | "straight, and two endpoints" printed above the set |
| `procedural` | carrying out the steps | "First check straightness. Now check the ends." |
| `response` | producing the answer | "It is / is not a line segment because ______" |
| `language` | understanding the wording | the word *endpoint* glossed once |
| `context` | reducing interference | all the target items grouped together |
| `representational` | a cleaner stand-in for the real thing | a diagram before a photograph |

These fade on different schedules and for different reasons. A language scaffold may stay long after a perceptual one has gone. Collapsing them into "scaffolding" loses the only thing that makes the decision tractable.

## Every scaffold must account for itself

A scaffold is a claim: *this help makes the right feature easier to notice, and it will come off.* The spec makes you state both, because a model left alone will add arrows, boxes, colours and hints that look supportive and quietly do the learner's work.

```json
{"id": "SC1", "kind": "perceptual",
 "what_it_supports": "noticing that the path keeps going",
 "mechanism": "the arrowhead is drawn at twice the usual size",
 "relevant_feature": "the path continues past the marked point",
 "misrule_risk": "a learner could pick the odd-looking one without reading the arrow at all",
 "on_items": ["A2", "A3"],
 "fades_at": "A6",
 "unprompted_test": "B1"}
```

Two fields carry the weight.

**`relevant_feature`** is what the learner is meant to attend to. Green for segments and red for rays may let learners answer by colour without examining endpoints. Highlighting the relevant operation sign has a different function. Declare and review the cue's role under `supported-practice-and-evidence.md`; built-in figures remain monochrome, and user-supplied visuals need a separate printing check.

**`fades_at`** and **`unprompted_test`** are what make it support rather than furniture. Support that never comes off is part of the task. Name the item where it is gone, and the item that checks the same discrimination with nothing on at all.

## A printed rule cannot fade on the same sheet

This is the trap that caught this plugin's own worked example, and it is worth stating plainly.

A figure drawn under each item genuinely goes away: the learner reaches the next item and there is no picture. But a **rule stated in words** — a Remember box above a section, a method in a section instruction — is still on the paper three sections later. Declaring that it fades at item 5 is fiction. The learner who gets the "unprompted" item right may simply have read the box.

So:

- A `perceptual` or `representational` scaffold attached to items can fade within one sheet.
- A `concept`, `procedural` or `language` scaffold that states the rule cannot. The validator warns (`SCAFFOLD_STAYS_VISIBLE`) when one is printed as a section note and claims to fade in another section.

Three ways out, in order of preference:

1. **Keep the rule off the sheet.** It was taught in the lesson; the sheet does not need to restate it. Rehearse the case with a *figure* instead, so the support is the picture and the picture fades.
2. **Make it an instance, not a rule.** A worked example showing 35 landing on the halfway mark supports the same learning without printing a rule the learner can reapply verbatim.
3. **Declare the later stage honestly.** If the box must stay, that stage's support is not `none`, and a teacher should not read a correct answer there as unaided.

The general form: ask what the learner can still see when they reach the item you are calling unhelped.

## When they fail, find the demand before you reteach

Going back to easier questions is not a diagnosis. The route is: name which demand the learner could not carry, put back only that support, confirm the response, take it off again, and return to the item they failed.

```json
"if_they_fail": [
  {"at": "D3",
   "check": "was it the new orientation, the wording, or having to write the reason? Ask them the same item aloud with the old wording.",
   "then": "if they get it aloud, the barrier is the writing, not the geometry: keep the sentence frame two more items and re-test at D3."}
]
```

The validator asks for at least one of these on any ladder with three or more stages.

## What to write in the spec

```json
"difficulty_plan": {
  "target": "decide whether a whole drawing is one line segment",
  "learner_start": "knows straight from bent; has met the arrow convention",
  "stages": [
    {"stage": "D1", "section": "A",
     "demands": {"support": "high", "interference": "none", "similarity": "low",
                 "response": "choice", "variation": "none", "transfer": "none"}},
    {"stage": "D2", "section": "B",
     "demands": {"support": "none", "interference": "none", "similarity": "low",
                 "response": "choice", "variation": "none", "transfer": "none"}}
  ],
  "scaffolds": [ ... ],
  "if_they_fail": [ ... ]
}
```

Items inherit their stage from the section, so you rarely set `stage` on an item by hand.

`difficulty_plan` is optional, and every rule here is silent without it. Add it whenever a sheet is meant to build across sections rather than drill one thing, and always on a sheet that props the learner up anywhere.

Keep it separate from the `difficulty` field on an item, which means something else: `support` / `core` / `stretch` is the tier for a mixed-ability class and drives `adapt-worksheet`. A stretch item and a D5 item are different ideas. One says which child, the other says which rung.

## The key prints all of it

The teacher gets a table of what makes each part harder, what is propping the learner up, when it comes off, where it is checked without help, and what to check first when someone fails. None of it reaches the learner sheet.
