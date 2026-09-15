# Distractors, probes and error notes

## First: a misconception is not an error

These are different things and the sheet must not confuse them.

A **misconception** is a stable, rule-based belief. The child holds a rule, applies it consistently, and it predicts the *same* wrong answer on every new item of that kind. "The bigger the denominator, the bigger the fraction" is a misconception: give the child ten fresh comparisons and you can say in advance which ten answers they will give.

An **error** is a slip. A dropped minus sign, a forgotten second step, a miscount. It is not governed by a rule, it does not repeat predictably, and the same child gets the next item right.

The test, applied to each candidate before you write it down:

> State the rule the child is following. Now predict their answer on three items they have never seen. If you cannot predict all three, it is an error, not a misconception.

Both belong on a sheet, in different fields. A misconception goes in `misconceptions[]` and is probed by a distractor tagged `probes`. An error goes in an option's `reason` or in an `error_note` without `probes`. Calling an error a misconception makes the key promise a diagnosis it cannot deliver: the teacher runs a reteach for a rule the child does not hold.

## Do not invent them

If the curriculum, the Content Master or the teacher supplies documented misconceptions, use those. If nobody supplies any:

- Say plainly that none were supplied. Do not manufacture a list to fill the field.
- You may name a candidate **only** when you can state its rule and predict its answers by the test above, and you must record where it came from in `source` (a named teacher's observation, a chapter's own caution, a source you actually read). "Commonly reported" with nothing behind it is not a source, and a paper found by search but not read is thin evidence: say so, or read it.
- Everything else that a child might get wrong goes in `reason` and `error_notes` as an error. A sheet with three well-observed errors and no misconceptions is honest. A sheet with three invented misconceptions is worse than one with none, because the key sends the teacher after beliefs nobody holds.

## Every distractor is one of two things

- `"probes": "MC2"` — the answer a learner holding documented misconception MC2 would actually give on this item;
- `"reason": "..."` — a plausible wrong route that is not a misconception (a slip, a reversed operation, an attractive surface reading).

The validator warns on any distractor with neither. The correct option carries neither, and that asymmetry is invisible to the learner: only `id` and `text` are printed, so a child cannot tell the key by spotting the option without a tag.

## Build the distractor from the wrong rule, not from the right answer

Do not perturb the right answer ("3/4 → 3/5, 2/4, 3/8"). Instead, run the wrong rule on this item and write down what comes out:

| Misconception (shorthand → full belief) | Item | What the wrong rule produces |
|---|---|---|
| "shaded over unshaded" → writes shaded count over unshaded count | 1 of 4 parts shaded | `1/3` |
| "adds sizes, ignores signs" | 5 + (−3) | `8` |
| "subtracting a negative = subtracting a positive" | 7 − (−2) | `5` |
| "bigger denominator = bigger fraction" | which is bigger, 1/2 or 1/4? | `1/4` |
| "arrowhead is an endpoint" | ray with labelled points | ticks *Yes, it is a segment* |
| "evaporated water has ceased to exist" | where did the puddle go? | *it disappeared / it is gone* |

If two misconceptions produce the same wrong answer on an item, the item cannot tell them apart; change the numbers or the figure until they diverge, or accept that this item probes both and say so in the key.

## Form and length

- Same grammatical form as the key ("It went into the air." / "It soaked into the cloth." not one full sentence and three fragments).
- Same length within a couple of words. The validator flags a sheet where the key is the longest option 70% of the time; you should not need the warning.
- No "all of the above", "none of the above", "both a and b". They test test-wiseness.
- No option that is obviously absurd to a learner who has no idea (a banana among fractions). Zero information.
- Numeric options: either ascending or shuffled; never "the answer is always second-smallest".

## How many options

- Grades 1–2: 3 options, ideally pictures or single numbers; or use true/false with a spoken follow-up instead.
- Grades 3–5: 3 or 4.
- Grades 6+: 4.
- If you cannot find a third *diagnostic* distractor, use three options rather than pad with a throwaway.

## Yes/no and true/false

A two-option item is a coin flip; its value is the follow-up. Design the *set*, not the item:

- include positives that vary in everything irrelevant (orientation, size, labels, position) so the only common thread is the defining feature;
- include negatives that each fail **one** condition (not straight; goes on; unequal parts) so a wrong tick names the missed condition;
- order the answers unpredictably (no alternation, no runs of four, not all the same);
- attach `follow_up: "Show why."` and put in `key_note` what a good reason names.

## Match, order, classify

- **match**: one extra right-hand entry that is wrong for a reason (a dry cloth among examples of water states).
- **order**: include a pair whose surface features mislead (1/8 looks bigger than 1/4 to a learner using "bigger denominator").
- **classify**: one boundary element per category line (dew drops under Liquid; the white cloud from a kettle is *not* gas).

## Error notes: from wrong answer to next move

Where a wrong answer means something, add to the item:

```json
"error_notes": [
  {"probes": "MC1", "looks_like": "Ticks Yes and says 'it has two parts'",
   "means": "counted the parts without checking equal size",
   "respond": "Fold a strip both ways and compare; then redo this item and one new figure."}
]
```

`looks_like` is what the teacher will see on the page. `means` is the hypothesis (a hypothesis, not a diagnosis: one wrong answer has several possible causes). `respond` is the next move: model, test the missed item, return to the original task. The key prints these under each section and tallies misconceptions across the sheet, so the teacher can see a class pattern, not just individual marks.

The misconception itself carries the fuller correction in `misconceptions[].respond`; item-level `respond` can be short and point to it.
