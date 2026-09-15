# Communication: the examples, the signals, and how they sit next to each other

In Engelmann and Carnine a *communication* is not an explanation. It is **the designed
arrangement of examples, signals and their sequence that makes one sameness, difference,
relationship or operation unambiguous to the learner** — unambiguous meaning that the intended
generalisation is the only reasonable one left.

```
communication  =  examples  +  signals (the wording, the yes/no)  +  arrangement (what sits next to what)

purpose        =  cause the learner to infer the intended generalisation, and no other
```

A definition can be *part* of a communication. It is never the communication. In the spec, the
communication for a section is its `example_sets[]` entry: `holds`, `varies`, `contrasts`,
`wording`, `intended_generalisation`, `rules_out`, `new_instances`.

---

## 1. Where it sits

```
knowledge to be taught  →  instructional target  →  COMMUNICATION  →  learner response  →  learning
```

A concept says what is true. A target says which new relation is being established now. The
communication is the information-design problem in between: **what must the learner be shown so
that the intended relation is inferable and the plausible wrong ones are not?**

For *line segment*, the communication must let the learner arrive at `straight + two bounded
endpoints` while ruling out: horizontal only, two dots only, this length only, anything straight,
anything without an arrow.

## 2. The communication is not the words

> "A line segment is straight and has two endpoints."

Correct. But if every example shown is `●────────●` — horizontal, one length, one ink — the
*total* communication also says: segments are horizontal, segments have black dots, segments are
about this long. Those features were systematically present too, and the learner has no way to
know they were accidental. Every concrete example has many qualities; a single example cannot
teach a concept, and the sentence cannot cancel what the pictures repeat.

So the question the plugin asks is never "is what the sheet says correct?" It is:

> **What generalisations are logically consistent with the examples this sheet shows?**

If more than one is, the communication is faulty — whatever the wording says.

## 3. Two sets of rules, kept apart

**A. Five structural requirements** — what a complete communication must accomplish:

1. Positive examples are distinguished by the intended quality.
2. Positives and negatives carry unambiguous, different signals.
3. The examples demonstrate the **range** over which the learner is expected to generalise.
4. The negatives establish the **boundaries** of positive variation.
5. **New** test examples determine whether the intended generalisation occurred.

Requirements 3 and 4 are what the concept record in `knowledge[]` already declares —
`positive_range` and `near_nonexamples`. A boundary declared there and never shown on the sheet
is a communication that promised something it does not deliver (`BOUNDARY_DECLARED_NOT_SHOWN`).

**B. Five juxtaposition principles** — how to arrange the examples so the requirements are met.

## 4. The five juxtaposition principles

```
wording  →  setup  →  difference  →  sameness  →  testing
```

| Principle | Rule | Controls | What it tells the learner | Spec field |
|---|---|---|---|---|
| **Wording** (DI10) | Same wording, or as near as possible, on juxtaposed examples | the signal | Do not read a change of words as a change of concept | `wording` |
| **Setup** (DI09) | Juxtapose examples sharing the greatest number of features | irrelevant features | Nothing else moved, so nothing else can explain it | `holds` |
| **Difference** (DI07) | Minimally different examples, treated differently | the boundary | *This* changed feature is what matters | `contrasts[]` |
| **Sameness** (DI08) | Substantially different examples, treated the same | the range | *These* changing features do not matter | `varies` |
| **Testing** (DI12) | New examples, in an order that predicts nothing | cues from sequence | Can you use the relation on your own? | `new_instances`, and the position-bias and run checks |

Difference and sameness together define the boundary. One says what matters; the other says
what does not. A sheet with only one of them has drawn half a line.

**Wording is stable in initial teaching, not forever.** Ask *"Is this one line segment?"* of
every example while the discrimination is being established; vary the wording later, because
eventually the learner must generalise across instructions too. That is why `WORDING_DRIFT` is
information and `DUP_STEM` is expected inside a section.

## 5. A worked communication — additive inverse

Relation to establish: `a + b = 0`, so *b* is the additive inverse of *a*.

- **Wording:** *"Which number combines with this number to make zero?"* — the same every time.
- **Setup:** symbolic fractions throughout at first; no word problems, no number lines yet.
- **Difference:** `3/5 + (−3/5) = 0` beside `3/5 + 3/5 ≠ 0` — only the sign moved. And to split
  inverse from reciprocal: `3/5 → −3/5` beside `3/5 → 5/3`.
- **Sameness:** `3/5 ↔ −3/5`, `−2/7 ↔ 2/7`, `4 ↔ −4`, `0 ↔ 0` — surface forms vary widely; the
  invariant is *the two sum to zero*.
- **Test:** `−7/8, 5, 0, 11/3, −9`, mixed, learner produces the inverse.

Now the misrule this communication must rule out is visible: if every example runs
positive → negative (`3 → −3`, `5 → −5`, `2/3 → −2/3`) and never `−4/7 → 4/7`, the
communication says *"add a minus sign"*, which is not the relation. Record it in `rules_out` and
make sure a sameness example defeats it.

## 6. Where misconceptions come from

A misconception is successful learning of the wrong generalisation, and the communication is
usually where it was learnt. Every triangle point-up teaches *up*. Every segment horizontal
teaches *horizontal*. The `induced_by` field on a misconception and the `rules_out` list on a
communication are the two ends of the same fact.

## 6b. When the examples are drawings

Everything above applies to figures, and more strictly, because a drawing carries many more qualities than a
sentence. A contrast pair of drawings must differ in one feature family and nothing else; a set of positives must
vary orientation, size and lettering on purpose; and no presentational feature may predict the answer. Each figure
names its `role` in the communication — `example`, `minimum_difference`, `sameness_variation`, `prompt`,
`representation`, `fact_system`, `response_surface` — and finishes the sentence *without this visual the learner
would have greater difficulty perceiving or producing ___*. See `using-pictures.md`.

## 7. Communication is not scaffolding

| | Communication | Scaffolding |
|---|---|---|
| Asks | What information must the learner receive to infer the relation? | What temporary support lets the learner process or perform it? |
| Lives in | `example_sets[]` | `difficulty_plan.scaffolds[]` |
| Example | the ray `●────→` is contrasted with the segment `●────●` because continuation is the deciding feature | the arrowhead is drawn larger, or a note says *"look at whether the path stops"* |
| Fades? | No — it *is* the teaching | Yes — by design, at a named item |

The example relation is communication. The temporary help is scaffolding. A sheet can have a
sound communication and a dishonest scaffold, or the reverse; they are judged by different
critics for that reason.

## 8. The object in the spec

```json
{
  "section": "A",
  "target": "U_segment",
  "intended_generalisation": "a path is a line segment when it is straight and stops at both ends; either condition alone is not enough",
  "wording": "Is it one line segment?",
  "holds": "the question, the ink, the figure width, the whole drawing as the referent",
  "varies": "slant, length, position, letters or none, an extra marked point inside",
  "contrasts": [
    {"items": ["A1", "A2"], "differs_in": "straight against curved; both have two endpoints", "rules_out": "MC1"},
    {"items": ["A4", "A5"], "differs_in": "two endpoints against two arrowheads; both straight", "rules_out": "MC2"}
  ],
  "rules_out": ["MC1", "MC2", "line segments must be horizontal", "line segments need lettered endpoints"],
  "new_instances": "none of the eight drawings is a lesson slide re-lettered"
}
```

`target` names the unit this communication serves. `rules_out` lists both documented
misconceptions (by id) and plausible misrules nobody has documented (as the rule itself) — the
answers to *"what else is consistent with what I have shown?"*. `wording` is the prompt held
constant; `___` stands for the part that changes (`"Round ___ to the nearest ten."`).

## 9. What the validator enforces

Always: `EXAMPLE_SET_INCOMPLETE`, `NO_CONTRAST`, `CONTRAST_SPLIT`, `CONTRAST_SHUFFLED`,
`POSITION_BIAS`, and `WORDING_DRIFT` as information.

Once a set declares `target` or `intended_generalisation`:

| Finding | Meaning |
|---|---|
| `COMMUNICATION_REF` | `target` names no unit |
| `COMMUNICATION_NO_GENERALISATION` | the set does not say what the learner is meant to infer, so nobody can ask what else they might |
| `COMMUNICATION_NO_WORDING` | no held prompt recorded |
| `WORDING_NOT_HELD` | a stem in the section does not fit the declared wording — the signal moved while the example moved |
| `COMMUNICATION_NO_MISRULES` | no `rules_out`: the question "what else is consistent with these examples?" was not asked |
| `BOUNDARY_DECLARED_NOT_SHOWN` | the concept this target uses declares near misses, but the communication has no contrast that shows one |

The example-set critic judges the rest: whether the declared contrast is real, whether the
invariant is the concept or an accident, and whether a learner who has learnt only what the page
repeats would still score.
