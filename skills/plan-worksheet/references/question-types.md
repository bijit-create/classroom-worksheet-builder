# Item types: what each one is evidence of

Two families. **Choice** items (tick, circle, match, order, sort) show that a learner can *recognise* the right thing among supplied alternatives; they are quick to mark and easy to guess. **Production** items (write, draw, explain, work out) show that a learner can *produce* it; they are slower and harder to mark but far stronger evidence. A worksheet needs both unless it is a two-minute diagnostic. Writing "yes" or "no" is still a choice item, however the box looks.

Field details for every type are in `worksheet-file-format.md`. This file is about *when* and *how well*.

| Type | Best for | Evidence | Watch out for |
|---|---|---|---|
| `mcq` | one decision with 2–3 known wrong routes | recognition; the distractor chosen is diagnostic | throwaway options, longest-is-right, fixed key position, "all of the above" |
| `true_false` | fast classification runs (is it a segment? is it a half?) | weak alone (50% guess); strong with `follow_up: "Show why."` | alternating or same-answer patterns; one-feature-only sets |
| `numeric` | any computed or read value | production; oracle-checkable | units and forms (2/4 vs 1/2) → use `accept`; box big enough for the grade |
| `short_answer` | a name, a word, a phrase | production | spelling as a barrier: `accept` variants; keep to one expected string |
| `fill_blank` | vocabulary in context, procedure steps | production, tightly scoped | the blank must be determined by the sentence; avoid two-word blanks for early grades |
| `match` | pairing terms with examples or definitions | recognition; one extra right-hand entry stops the last free match | right column in answer order (identity); more than 6 pairs |
| `order` | sequences, magnitudes, steps | recognition with structure; oracle-checkable for numbers | values already in order; only three values (two swaps do it) |
| `classify` | sorting examples into categories | recognition; reveals boundary confusions | two categories = coin flip per element; give 5–8 elements |
| `table_fill` | relations across several cases (from/to/heat-or-cool) | production inside a scaffold | too many blanks per row; a row that copies the row above |
| `label_figure` | parts of a figure, names of points | production, low reading load | blanks that the figure itself already labels |
| `draw` | construction, shading, showing a quantity | production, strongest for concepts like "half" | scoring pencil control as concept failure; no rubric |
| `show_work` | multi-step calculation, word problems | production; working shows the route | box too small; answer line missing |
| `long_answer` | explanation, reason, prediction | production of reasoning | more than 3–4 lines for grades 3–5; "explain" with no rubric |

## Choosing the mix

- **Skill being checked = item type.** If the objective says "name", ask for a name; if it says "decide", ask for a decision; if it says "explain", give lines. Do not check "shade one half" with an MCQ about shading.
- **Early grades (1–2):** fewer words, more doing: `draw`, `numeric` with figures, `true_false` with pictures and a spoken follow-up, `match` with at most four pairs, `classify` with pictures. Keep the sheet under 12 items.
- **Grades 3–5:** all types; explanations of 2–3 lines; MCQ with 3 options is fine.
- **Grades 6+:** 4-option MCQ, `show_work`, `order`, `table_fill`; explanations of 3–4 lines.
- **Assessment / exit check:** only formats the class has used before. Every item a new instance.
- **Diagnostic:** MCQ and true/false with every distractor probing a named misconception; speed matters more than production here.

## Per-type notes

### mcq
Options are `{id, text, probes?, reason?}`. Letter ids `a`–`d`. Inline layout is automatic when every option is short. Put the correct option in different positions across the sheet; the validator flags a position used in more than 60% of items. Keep options the same length and grammatical form. Numeric options: ascending order is fine (it does not reveal anything); random is fine too; never a pattern.

### true_false
Answer `yes`/`no` renders Yes/No boxes; `true`/`false` renders True/False; `labels` overrides. Almost always add `follow_up` ("Show why." / "Point to the part that decided it.") — the follow-up is where the evidence is. Do not run more than 8 in a row; break with a production item.

### numeric
The answer is text the oracle can read: `"3/4"`, `"−5"`, `"1 1/2"`, `"₹ 45"`, `"12 cm"`. Use `check` to prove it. Put equivalent forms in `accept` and say in `key_note` which form you expect and why either is acceptable.

### fill_blank
Use `____` (4+ underscores; more underscores = a wider blank). One idea per blank. The answer is a list in blank order. The sentence around the blank must determine the word: "Ice ____ when heated" admits only melts; "Water is ____" admits anything.

### match
`left` is the fixed column (with brackets to write letters into); `right` is lettered and must be pre-shuffled by you. Add one extra distractor on the right that matches nothing plausible-but-wrong.

### order
`values` as shown; `answer` as the correct order; add `check: {"type": "order", ...}` for numbers so the oracle proves it. Show at least four values.

### classify
`categories` become table columns; `elements` are shown as chips to be written into the table. Give 5–8 elements including at least one per category and one boundary case (dew drops: liquid, though "it appears from air").

### table_fill
`table.rows` uses `null` where the learner writes. Each row a different case; each column a different attribute. The `answer` is the completed grid. Set `col_widths_mm` when a column needs space to write in.

### label_figure
`blanks` are the labels to supply (`["A", "B"]`); rendered as "A: ____" lines under the figure. Use with `polygon`, `angle`, `path`, `clock`, `number_line`.

### draw
If the learner draws *on* the figure (shade a part, cut a rectangle), set `answer_space: {"kind": "none"}` and give `figure_ids`. If the learner draws in a box, use `box` with `style: "grid"` or `"dots"` and a height in mm. Always a `rubric`. Say in the rubric what is acceptable variation and what to score separately (pencil control).

### show_work
Renders a working box then an answer line. `answer` is the final value; `check` proves it. Marks usually 2: one for the route, one for the answer.

### long_answer
`answer_space.lines` sets the ruled lines (3 for grades 3–5, 4–5 for older). `rubric` says what earns full credit and what the usual partial answers are. If the objective is a *decision with a reason*, prefer `true_false` + `follow_up` over a bare explanation.
