# Visuals: a drawing is used when its features do an instructional job

The source discusses illustrations, diagrams, visual-spatial displays, visual prompts, worksheet
graphics and manipulatives. It never says "every page needs a picture" or "image left, text
right". Its position is functional:

> **Use a visual only when its features perform an instructional job.**

The question is never *would an image make this engaging?* It is:

> **What information must this visual make perceptible — and what unintended information might it
> communicate?**

That second half is the communication framework applied to pictures. The whole drawing
communicates, not the part the author meant.

---

## 1. "Image" is not one field

Visuals do different jobs, and the job decides how the drawing must be built.

| `role` | Job | On a worksheet |
|---|---|---|
| `example` | instantiates the concept or discrimination | the segment `●────●`; the bar with one of two parts shaded |
| `minimum_difference` | makes the critical difference observable | the ray `●────→` **beside** that segment, everything else held |
| `sameness_variation` | shows what may change while the concept stays | the same segment upright, slanted, short, unlettered |
| `prompt` | temporarily makes a relevant feature easier to notice | the number line drawn under a rounding item; it comes off later |
| `representation` | a model of a relationship or structure | number line, ten frame, area model — a code the learner must already read |
| `fact_system` | a spatial display of related facts | a table whose position encodes the relation |
| `response_surface` | where the learner acts | the bar they shade, the circle they cut, the line they draw the jump on — the paper manipulative |
| `decorative` | no instructional function | flagged; not required |

Every figure declares its `role` and finishes this sentence in `perceives`:

> *Without this visual, the learner would have greater difficulty perceiving or producing ______.*

If the sentence cannot be finished meaningfully, do not add the figure. Once any figure on a
sheet declares a role, every figure must (`FIGURE_NO_ROLE`, `FIGURE_NO_JOB`, `FIGURE_DECORATIVE`).

## 2. When a visual is warranted

When the thing to be learned is genuinely visible in it. For *line segment* the geometry is
visual: `●────●` is not decoration, it is the example through which the concept is communicated,
and the ray beside it carries the critical difference.

**Not because the topic mentions an object.** A photograph of four apples beside `3/4 + 1/4`
adds nothing if it is not part of the representation, the reasoning, the discrimination, the
operation or the response. The source repeatedly restricts information to what is relevant;
for displays specifically it says to select what the immediate application needs rather than
exhaust the subject.

```
no instructional function  ⇒  visual not required
```

## 3. Difference mode: the drawing obeys the setup principle

For a minimum-difference contrast the negative is the positive with one condition removed:

```
I⁻  =  I⁺  −  critical condition
```

Hold: placement, orientation, scale, line weight, ink, object identity, label format.
Change: the critical feature and nothing else.

A positive that is small, centred and outlined beside a negative that is large, tilted and
filled has introduced five uncontrolled differences; the learner cannot tell which one changed
the answer. The validator compares the two figures in every declared contrast pair and reports
`FIGURE_CONTRAST_UNCONTROLLED` when more than one feature family moved, or when the two are
different kinds of figure altogether.

Letters are exempt — two drawings on one page need different names — but *whether* a figure is
lettered is a presentational feature and is checked (see §7).

## 4. Sameness mode: do the opposite, on purpose

After the boundary is clear, vary the non-essential features deliberately: horizontal,
vertical, diagonal, long, short, lettered, unlettered, differently placed — all treated as
*segment*. Now the variation itself says *these properties do not control the concept*.

So a figure generator has two very different modes, and "create five different segment images"
is neither of them:

| | Difference mode | Sameness mode |
|---|---|---|
| Control | maximum | deliberately loosened |
| Changes | one critical feature | several irrelevant features |
| Validator | `FIGURE_CONTRAST_UNCONTROLLED` | `STIPULATION` — every path horizontal, every shading from the left |

## 5. Every variation has a reason

Do not ask for "five different line-segment images". Ask for:

```
FA1  change: none                    role: example
FA2  change: straightness            role: minimum_difference   (pair with FA1)
FA4  change: orientation + a point M role: sameness_variation
FA6  change: orientation + letters   role: sameness_variation
FA5  change: continuation            role: minimum_difference   (pair with FA4)
```

Then the `perceives` sentence writes itself, and a figure with no reason has nowhere to hide.

## 6. Prompts: visual guides that fade

A prompt is a detail added to an example that makes a relevant feature more obvious — an arrow,
a size change, an extra marking, a number line drawn under the item. It is for initial teaching
and is then removed. In the spec a visual prompt is a `perceptual` (or `representational`)
scaffold in `difficulty_plan.scaffolds[]`, with `on_items`, `fades_at` and `unprompted_test`.

Two kinds, as in the source:

- **difference prompt** — makes a hard distinction more perceptible (the arrowhead drawn larger);
- **sameness prompt** — makes a common relationship across examples visible (aligned components
  that expose one transformation).

Two rules:

- **A prompt must not become an alternative solution path.** If segments are drawn green and
  rays red, the learner classifies by colour and never reads the ends. Ask of every prompt:
  *could the learner answer correctly using the guide without processing the mathematical
  feature?* If yes, reject it. The validator refuses colour outright (`SCAFFOLD_IRRELEVANT_CUE`);
  position, size, border and style are yours to check.
- **Artificial prompts are removed, not shrunk.** A prompt that is part of the natural final
  representation can be modified gradually toward it. A box, an added arrow or a marker that
  will not exist in the final form may still be leaned on when made smaller; the source says
  such prompts may need to be removed at once rather than faded by degrees.

## 7. The visual answer-leak

Images can become spurious prompts by accident. If every correct fraction representation is on
the left, larger, more detailed, or unlettered, and every incorrect one is not, the learner has
several cues and needs none of the mathematics.

Audit every section for correlation between correctness and: colour · position · size ·
complexity · orientation · border · label style · salience · animation (on screen). The
validator does the mechanical part for presentational features it can read — size, orientation,
whether a figure is lettered, captions, dots — and reports `FIGURE_ANSWER_CUE` when one value
appears only on figures whose items share an answer. It deliberately ignores structural
features (the cut, the shading, the kind of path), because those *are* the concept and are
supposed to predict the answer. The answer-leak critic does the rest by eye.

## 8. Manipulatives, on paper

A manipulative task asks the learner to **produce an example of the concept through a
non-verbal response** — hold the block *over* the table; shade `3/5`; move the ray until the
angle is acute. On a worksheet that is the production item: *shade one quarter*, *cut this bar
into halves*, *draw the jump*. The figure is then a `response_surface`: representation,
example, response and diagnostic source at once.

Three rules from the source:

- **Interaction is not manipulation.** Clicking the correct segment is a choice response.
  Dragging an apple into a basket while learning fractions is interaction. A manipulative makes
  the learner's action *instantiate the relation*.
- **Manipulatives are expansion activities.** They follow successful initial teaching of the
  discrimination; they do not replace it. Expect them at D2–D4, not D1, and keep the first step
  small — learner performance tells you when the gap was too wide.
- **The success state must require the relation.** Learners asked to point to things "under"
  could simply point to the named object. *Drag a square onto the highlighted slot* does not
  require area; *cover this rectangle completely with unit squares and count them* does.

And never infer a missing concept from a poor drawing: a learner may know what a quarter is and
still cut a circle badly. That is a response-production problem (`error_notes[].kind`).

## 9. Fact systems and tables

For a system of related facts the source recommends a visual-spatial display whose **layout is
the meaning**: subordinate members below their category, smaller structures inside larger ones,
sequence left to right, magnitude by position or length. Layout is semantic, never decorative.

Limits from the source: about **sixteen cells** at most, nearer eleven when many names are new;
**one idea per cell**; parallel wording for parallel cells; lines and cell design to show
subordination; coordinate things in coordinate positions; no spurious visual cues. The
validator warns at seventeen content cells (`TABLE_TOO_DENSE`); the header row that names the
columns is not counted.

**The learner must already know the code.** Arrows, cells, nesting and axes are conventions; if
they are new, the display is a second new concept, not a help. Name the representation in
`knowledge[]` as `type: representation`, or the sheet is leaning on a preskill nobody checked
(`REPRESENTATION_UNDECLARED`).

Text beside a display is a **script**, not a caption: it uses the display's own wording, adds
the general category before the specifics, and carries only what the display cannot show —
function where the picture shows position. Complementary, never accidentally redundant.

## 10. Where does the picture go?

The source gives no generic layout rule. What it gives is **semantic placement**:

- things whose relationship must be *seen* go together — minimum-difference pairs are
  juxtaposed (`CONTRAST_SPLIT` catches a pair separated by a page break or a column);
- things whose similarity would confuse are kept apart — highly similar displays are not
  introduced side by side;
- position encodes relation — coordinate things in coordinate positions, subordinate below.

Our one synthesis for print (ours, not the source's): the instruction, the figure and the answer
space form **one perceptual unit** — the learner should never have to search for which drawing
belongs to which question. The renderer keeps them in one item block for that reason.

## 11. What the source does not establish

From *Theory of Instruction* alone we do not claim rules for: photographs versus vector drawings,
realistic versus schematic imagery, exact placement, colour palettes, animation timing,
image-to-text ratios, icon design, visual hierarchy in modern interfaces, tablet layout,
seductive-details effects, dual coding, concreteness fading, or whether realistic manipulatives
outperform abstract ones. Those need Mayer, Sweller, DeLoache/Uttal/McNeil, Fyfe, Goldstone and
others. The source gives the **instructional logic** of visuals — what a drawing must
communicate, what must stay invariant, what should vary, which cues are dangerous, and how the
drawing ties to response and generalisation — not a visual-interface theory.

## 12. The spec

```json
"figures": {
  "FA4": {"type": "path", "kind": "segment", "a": [0.15, 0.5], "b": [0.85, 0.5],
          "labels": ["G", "H"], "internal": {"t": 0.55, "label": "M"}, "width_mm": 55,
          "role": "sameness_variation",
          "perceives": "a segment lying flat with a marked point M on it, so an extra dot inside is shown not to make two segments"},
  "FA5": {"type": "path", "kind": "line",    "a": [0.15, 0.5], "b": [0.85, 0.5],
          "labels": ["J", "K"], "internal": {"t": 0.55, "label": "M"}, "width_mm": 55,
          "role": "minimum_difference",
          "perceives": "FA4 with both ends replaced by arrowheads and nothing else changed, including M"}
}
```

FA5 is FA4 minus one condition. That is the whole of difference mode.

The chain, for any visual:

```
target → information required → visual role → example design → juxtaposition
       → prompt if necessary → learner action → prompt fading → unprompted test → transfer
```
