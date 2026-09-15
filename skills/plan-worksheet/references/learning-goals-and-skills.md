# Ontology: what kind of thing is this, and what is being taught?

Before anything can be taught or tested, it has to be classified. A worksheet built on a
mislabelled object cannot be fixed later by better questions.

The commonest failure is to read a chapter, pull out a list, call every line a "skill", and
start writing items. That list will mix a curriculum outcome, a set of competencies, a handful
of skills, several subskills, some concepts, a property, a procedure and a few exercise types —
all at the same indent. Everything downstream then goes wrong in the same way: items get written
for things that are not performances, a wrong answer cannot be traced to anything, and the sheet
practises whichever narrow case its examples happened to show.

**This is a hard constraint, not a style preference. Classify first. Design second.**

---

## 1. Two structures, not one ladder

There are two hierarchies. They are connected, but they are not the same hierarchy and neither
one sits inside the other.

```
KNOWLEDGE — what the ideas mean          PERFORMANCE — what the learner does with them
  Domain                                   Learning outcome
    ├── Concepts                             └── Competencies
    ├── Facts                                      └── Skills
    ├── Principles / properties                          └── Subskills
    ├── Procedures / operations                                └── Tasks / items
    └── Representations
```

The link between them runs one way: **a skill is an action performed over a knowledge
structure.** So a skill names the concepts it uses (`uses_concepts`); a concept never names a
skill. "Commutativity" sits on the left. "Decide whether an equality shows commutativity" sits
on the right. They are different objects and they are recorded differently.

A sheet that lists only performances has hidden its own subject matter. A sheet that lists only
ideas has nothing to mark.

---

## 2. Vocabulary

| Object | What it is | What it is not | Test |
|---|---|---|---|
| **Concept** | A meaning, category, property or relationship that stays the same across a class of examples, and lets the learner treat some instances as the same in a relevant way | Not a word, not a definition, not a skill | Can you produce a positive example and a near miss that differ in one thing? |
| **Fact** | A particular true statement that is not derived | Not a principle (it does not generalise) | Does it apply to one case only? |
| **Principle / property** | A relationship that holds across a class of cases | Not a skill: nobody can *do* a principle | Can you write it as a sentence that is true or false? Then it is knowledge |
| **Procedure / operation** | An ordered method that yields a result | Not a skill by itself: a skill is a procedure applied over a stated range | Can you write it as numbered steps? |
| **Representation** | A way of showing an idea (number line, ten frame, area model, table) | Not the idea it shows | Could the same idea be shown another way? |
| **Subskill** | A smaller performance a skill leans on | Not a smaller topic | Would its failure look like failure of the skill above? |
| **Skill** | One performance, one operation, one response class, one stated example range | Not a topic, not a property, not a chapter heading | See the skill test below |
| **Competency** | Several skills coordinated in a situation where the learner chooses what to apply | Not a big skill | See the competency test below |
| **Learning outcome** | The curriculum's own statement of what a learner should be able to do by the end | Not something you infer | See the LO test below |
| **Task / item** | One question. Evidence for a skill | Not an objective | Does it produce one mark? |

---

## 3. Three levels, not one

The two structures say what things *are*. They do not say how anything gets taught, and they
cannot: a skill is a capability, not a lesson. That is a third level with its own objects, and
it must not be folded into either of the other two.

```
CURRICULUM LEVEL              what the learner is owed, and what counts as evidence
  Learning outcome
    └── Competencies
          └── Skills
                └── Subskills

INSTRUCTIONAL DESIGN LEVEL    how a capability actually gets established
  Skill analysis
    └── Instructional TARGETS            ← the atomic object
          └── Instructional UNITS
                └── Initial-teaching, expansion and integration sequences
                      └── Examples, tasks, responses

DELIVERY LEVEL                the container the learner meets
  Lesson · Worksheet · Activity · Assessment · Slide deck · Interactive
```

A worksheet sits at the bottom level. It is a **delivery format**, not a unit of instruction,
and it must never be allowed to define one. "What goes in the 40-minute lesson" and "what goes
on this sheet" are scheduling questions; they are not the question of what is being taught.

### The definition

> **One instructional unit is the smallest coherent piece of teaching designed to establish one
> new generalisable learner performance, together with the examples, responses, checks and
> corrections needed to establish it.**

```
instructional unit  =  one target  +  communication  +  learner response  +  test
```

The **communication** is the middle term and the centre of the method: the arranged examples,
signals and juxtapositions that make the target's relation inferable and no other. It is a
separate object from the target (what is to be learnt) and from scaffolding (temporary help),
and it lives in `example_sets[]` — see `choosing-and-ordering-examples.md`.

### A skill and a unit are not the same size

*Determine the additive inverse of a rational number* may be established in one unit.

*Select and use an appropriate property to simplify a rational-number expression* cannot. It
needs additive inverses, the identity, commutativity, associativity, possibly distributivity,
the decision about which is useful, and the execution. Each is a separate target:

```
COMPETENCY  simplify expressions strategically
  ├── SKILL A  recognise additive inverses      → unit(s)
  ├── SKILL B  recognise and use the identity   → unit(s)
  ├── SKILL C  use commutativity                → unit(s)
  ├── SKILL D  use associativity                → unit(s)
  └── INTEGRATION  choose among them
```

So: **a skill may require one or several units**, and **one unit introduces only one genuinely
new instructional relationship**. A target can also sit *below* a skill — "divide rational
numbers" needs separate targets for the reciprocal relationship, for when a reciprocal is
defined, for converting division to multiplication, for sign handling, and for the routine as a
whole. That is why the target, not the skill, is the atomic object of design.

### What counts as "one new thing"

The new thing is a relation, not a topic. It comes in kinds, and the kind decides the sequence:

| `target_kind` | The new thing | Example |
|---|---|---|
| `discrimination` | Tell this from that | Distinguish a line segment from a non-segment |
| `relationship` | Two things stand in a relation | *a* and *−a* are additive inverses because their sum is zero |
| `operation` | Given this, produce that | Given *p/q*, produce *q/p* |
| `label` | A name for a relationship already acted on | "We call this commutativity" |
| `response` | A new way of answering a capability already held | Pointing at a segment → saying "it is a line segment" |
| `conditional` | A rule for a special case | If the denominator is zero, it is not a rational number |

A `label` target needs far less than a `discrimination` target: the learner is not learning what
the thing is, only what to call it. Recording the kind is what stops all six being designed alike.

### Establish → Expand → Integrate, and where D1–D5 live

Initial teaching is not complete teaching. Engelmann and Carnine's pattern is initial teaching,
then expansion, then cumulative review — because the initial sequence necessarily contains
prompting and stipulation that later activity has to remove.

```
ONE TARGET
      INITIAL TEACHING  →  D1   establish
      EXPANSION         →  D2   fade the prompt
                           D3   vary what does not matter
      INTEGRATION       →  D4   interleave with other tasks
                           D5   transfer to a new setting
```

**D1–D5 are not five skills and not five difficulties.** They are different instructional
conditions on the same capability. This is why the validator checks a unit's `phases` against
the stages of its sections: a section marked D1 inside a unit that says it is integrating means
one of the two labels is wrong.

An initial-teaching sequence can be very short — a minute for a basic discrimination, with
expansion immediately afterwards to counteract the stipulation it introduced. So:

```
initial-teaching sequence  ≠  full lesson  ≠  instructional unit  ≠  worksheet
```

### A worksheet cannot establish a target on its own

This follows directly. A sheet delivers practice and produces evidence; the first controlled
meeting with a new discrimination happens in teaching. A unit whose `phases` include
`establish` must therefore record the teaching that precedes it in `preparation`, and the
validator says so if it does not.

### Terminology — keep these distinct

| Term | Meaning |
|---|---|
| **Instructional target** | The one new relationship or performance being established now |
| **Initial-teaching sequence** | The tightly controlled example sequence that first establishes it |
| **Expansion sequence** | New setups, wording, response forms and range |
| **Integration / review sequence** | The target mixed with previously learned capabilities |
| **Instructional unit** | The complete package connecting those phases for one target |
| **Lesson / session** | A time container; may hold several units, or parts of them |
| **Worksheet** | A delivery format; may draw on one unit, part of one, or several |

### The seven questions — ask these before designing a unit

1. What ONE new thing is being established? *"Rational number properties"* is too broad;
   *"decide whether swapping the operands changes the value"* is a target.
2. What must already be known? (preskills)
3. What examples show the intended sameness? (positive variation)
4. What examples isolate the critical difference? (minimum-difference contrasts)
5. What learner response demonstrates the new learning?
6. What unprompted new examples test it? (the generalisation test)
7. What happens immediately after successful initial teaching? (expansion, fading)

If those seven cannot be specified, the unit has not been analysed finely enough — which nearly
always means it contains more than one new thing.

---

## 4. The three tests

### The skill test — all five must hold

1. **One operation.** Can it be done by one method, not by choosing between methods?
2. **One response class.** `point`, `choice`, `name`, `produce`, `construct` or `explain` — one
   of them, not two. Naming a change of state and explaining why it happened are different
   skills even though they are about the same idea.
3. **One example range you can state.** You can say which kinds of example it must work across:
   positive and negative, both orders, the letter first and the number first. If you cannot
   state the range, nobody can write new items for it.
4. **Practisable on its own.** A learner could get better at exactly this.
5. **Failable identifiably.** A wrong answer points at something. If a wrong answer could mean
   four different things, it is not one skill.

Failing (1) or (2) usually means a **compound**: split it, or call it a competency.
Failing (3) usually means a **topic**: it is knowledge, not a performance.

### The competency test — all four must hold

1. It coordinates **two or more skills** (name them in `requires`).
2. The situation is non-routine or varied.
3. **The learner chooses** what to apply; the question does not say which.
4. It is judged over a body of work, not by one mark.

If a thing is one performance in a fixed situation, it is a skill, however important it sounds.

### The LO test

A learning outcome is a **quoted curriculum statement with a source**. You do not derive it.

> Never infer the learning outcome from the chapter title, and never from where the exercises
> cluster. **Question frequency is not importance.** A textbook may spend forty exercises on the
> easiest-to-print case and one on the one the curriculum actually names.

If you have no source, say so. A skill list with an honest "no outcome statement available" is
worth more than an invented outcome that later shapes every item on the sheet.

---

## 5. Concepts need a range and a boundary

Recording a concept as a label and a definition is not recording the concept. A definition is a
sentence *about* the concept; the concept is what stays the same across its examples. Keep these
five apart:

| | Example |
|---|---|
| **Label** | "line segment" |
| **Definition** | "a straight path with two endpoints" |
| **Concept** | what is the same across every line segment and absent from everything else |
| **Example** | this particular drawing |
| **Skill** | deciding whether a drawing is one |

So each concept records four things beyond its meaning:

- `defining_conditions` — what must hold, all of it, together
- `positive_range` — the kinds of example inside it, **varied on what does not matter**
- `near_nonexamples` — the near misses outside it, each differing in *one* defining condition
- `irrelevant_variation` — what changes without changing membership

The near misses are the part that gets skipped, and skipping them is what produces a sheet whose
negatives are unrelated objects. For "line segment", the useful non-examples are a curve with two
endpoints (has the endpoints, is not straight) and a ray (is straight, does not stop) — not a
circle, which differs in everything and so teaches nothing.

### Five kinds of concept, five example arrangements

| Kind | What it is | What the examples must do |
|---|---|---|
| `class` | membership in a category (line segment, mammal, state of water) | vary the irrelevant features widely; put the near misses one feature outside |
| `property` | a feature something has (equal parts, even, symmetrical) | show it holding across different carriers; show a carrier that nearly has it |
| `relational` | one thing in relation to another (one half, nearest ten, factor of) | vary the *other* term: half of a big roti and half of a small one |
| `comparative` | more/less along a dimension (greater than, denser) | pairs that reverse; pairs that are equal |
| `structural` | a system or an arrangement (place value, identity, the number line) | show the structure with its parts changed; show a thing with the same surface and a different structure |

A sheet that treats a relational concept as a class concept teaches a fixed amount: learners come
away thinking "half" means "four things", because every example on the page was half of eight.

---

## 6. The classification gate

Run this **before** designing anything. It is Step 0b of `plan-worksheet`.

**Do not** start from "read the chapter and extract the skills." That instruction guarantees the
mixed list. Start from this:

1. **Extract the content objects without labelling them as skills.** Just list what is there.
2. **Classify each one** as exactly one primary type: concept, fact, principle/property,
   procedure/operation, representation, curricular outcome, task, or example.
3. **Derive learner performances** from those objects — what a learner would be seen doing.
4. **Group performances into skills** only when they share the same operation, the same response
   class, and the same example range.
5. **Identify which combinations of skills form competencies**, and name the skills each one
   coordinates.
6. **Take the learning outcome from the curriculum document**, with its source, or record that
   there is none.
7. **Split each skill into instructional targets** — the separate new relations it needs. One
   target is one new thing. If a skill needs four, it needs four units, taught in order.
8. **Say what this sheet does with each target**: establish, expand or integrate. A sheet that
   claims to establish one must record the teaching that comes before it.

Only then write items.

Note what is *not* on that list: nothing is inferred from a chapter title, from a heading, or
from where the exercises cluster. Question frequency is not importance.

---

## 7. A worked reclassification

A list pulled from a Grade 8 rational-numbers chapter, as it usually arrives:

| As given | What it actually is |
|---|---|
| "Rational numbers" | **concept** (class) — not a skill |
| "Closure property" | **principle** — not a skill |
| "Commutativity" | **principle** — not a skill |
| "The role of zero" | **principle** (identity element) — not a skill |
| "Reciprocal" | **concept** (relational) — not a skill |
| "Representing on the number line" | **skill**, over the **representation** "number line" |
| "Rational numbers between two rational numbers" | **skill** (`produce`) |
| "Word problems" | **task type**, not a skill; the skill is whatever performance the problems demand |
| "Exercise 1.1" | **task set** |

Nothing in the left column can carry a mark. The performances derived from it — "decide whether
a given equality shows commutativity", "find the reciprocal of a rational number, including a
negative one", "place a negative rational number on the number line between two marked points" —
are what items are written for, and each of them names the concepts on the left that it uses.

---

## 8. What the validator enforces

These fire from `_ontology()` in `scripts/wslib/checks.py`.

| Finding | What it means |
|---|---|
| `KNOWLEDGE_AS_PERFORMANCE` | the objective says what the learner *knows*, or states a truth. Move it to `knowledge` and write the performance that uses it |
| `TOPIC_AS_PERFORMANCE` | no performance verb: it is a topic heading |
| `COMPOUND_SKILL` | two verbs each heading their own clause: two performances, one mark |
| `SKILL_NO_RANGE` / `SKILL_NO_RESPONSE` | the skill cannot be written new items for, or does not say which response class it is |
| `COMPETENCY_NOT_COORDINATED` | a competency that lists fewer than two skills in `requires` is a skill |
| `LEVEL_INVERSION` | a competency requiring a competency or an outcome |
| `ITEM_LEVEL_MISMATCH` | an item naming only a competency or an outcome. It may carry one *alongside* a skill, never instead of one |
| `LO_UNSOURCED` | a learning outcome with no source |
| `CONCEPT_NO_RANGE` / `CONCEPT_NO_BOUNDARY` | a concept with no stated range, or no near misses |
| `CONCEPT_KIND` | no `concept_kind`, so the example arrangement cannot be checked |
| `CONCEPT_REF` | `uses_concepts` naming something not in `knowledge` |
| `NO_KNOWLEDGE_OBJECTS` | performances listed with no ideas behind them |

Declaring `level` on any objective switches the structural checks on. A spec that declares none
still gets the text heuristics, so older sheets keep working; the English heuristics are skipped
for other languages.

These fire from `_instructional_units()`, and only when a sheet declares `instructional_units`:

| Finding | What it means |
|---|---|
| `TWO_NEW_THINGS` | one target introducing two new relations. The second needs its own unit |
| `TARGET_IS_A_TOPIC` | the target names a topic, not the new relation |
| `TARGET_NOT_A_RELATION` | the target says what the learner *knows* |
| `TARGET_NO_KIND` | no `target_kind`, so a new label gets designed like a new discrimination |
| `PHASE_STAGE_MISMATCH` | the unit's phase contradicts the D-stage of its own sections |
| `ESTABLISH_WITHOUT_TEACHING` | the sheet claims to establish a target with no teaching recorded in `preparation` |
| `UNIT_NO_TEST` | no unprompted items named, so nothing shows the target generalised |
| `UNIT_TEST_STILL_PROMPTED` | every named test item still carries the scaffold that taught it |
| `UNIT_SERVES_NOTHING` / `UNIT_REF` | the unit names no skill, or names a competency instead |
| `SKILL_NO_UNIT` (info) | a skill whose teaching happens on some other sheet |

---

## 9. Spec shape

```json
"knowledge": [
  {
    "id": "K_line_segment",
    "type": "concept",
    "concept_kind": "class",
    "label": "line segment",
    "meaning": "A straight path with two endpoints. Both conditions must hold together.",
    "defining_conditions": ["straight all the way", "exactly two endpoints, so it stops at both ends"],
    "positive_range": ["horizontal, vertical and slanted", "long and short", "one side of a longer figure"],
    "near_nonexamples": ["a curve with two endpoints", "a ray", "two straight pieces meeting at a corner"],
    "irrelevant_variation": ["how it is turned", "its length", "its thickness"]
  }
],
"objectives": [
  {
    "id": "S1",
    "level": "skill",
    "text": "Decide whether a whole drawing is one line segment.",
    "response": "choice",
    "range": "straight and curved; stopping and going on; horizontal, vertical and slanted",
    "uses_concepts": ["K_line_segment", "K_endpoint"],
    "preskills": ["SS1"]
  },
  {
    "id": "COMP1",
    "level": "competency",
    "text": "Explain an everyday observation by working out which change of state accounts for it.",
    "requires": ["S1", "S2", "S3", "S4"],
    "response": "explain",
    "range": "observations where water appears and where it seems to vanish"
  }
]
```

Items point at the skill they are evidence for, and may name the concepts they lean on:

```json
{ "id": "Q7", "objective_ids": ["S1"], "uses_concepts": ["K_two_quarters_make_a_half"] }
```

And the instructional-design level — what this sheet is actually doing, target by target:

```json
"instructional_units": [
  {
    "id": "U_halfway",
    "target": "Round a number that ends in 5 to the higher ten.",
    "target_kind": "conditional",
    "new_relation": "closeness cannot decide a tie, so a rule is agreed instead: a stipulation, not something the number line shows",
    "establishes": ["S2"],
    "uses_concepts": ["K_halfway_rule", "K_nearest_ten"],
    "preskills": ["Find the halfway mark between two tens"],
    "phases": ["establish", "expand"],
    "sections": ["A", "C"],
    "test_items": ["Q9"],
    "note": "Separate from U_nearest because it is a different kind of new thing: every other case is settled by distance, this one by agreement."
  }
]
```

`phases` is a list because one sheet may carry the first meeting with a target, practice of it,
and its integration. `test_items` must name items the scaffold has come off, or the test shows
only that the prompt works.

A preskill is a subskill the sheet leans on, and it is declared **once**: as a `subskill`-level
objective when an item on the sheet gates it, or in top-level `preskills[]` (with an id, `P1`…)
when it is assumed and not checked here. `objectives[].preskills` and
`instructional_units[].preskills` refer to it by id; a reference that resolves to nothing is an
error, and preskill text is held to the same performance test as an objective.

Use id prefixes that show the level at a glance: `SS` subskill, `S` skill, `COMP` competency,
`LO` learning outcome, `K_` knowledge, `U_` instructional unit, `SC` scaffold, `P` assumed preskill. Labelling every
objective `LO1…LOn` is the habit this whole reference exists to break.

---

## 10. What this buys you

- A wrong answer means something, because the item is evidence for exactly one performance.
- Items can be written fresh, because the range says what counts as another example.
- The negatives on the sheet are near misses rather than unrelated objects, because the concept
  has a boundary.
- A teacher reading the key can tell what one mark confirms and what it cannot.
- A learner who passes has the idea rather than the pictures, because the irrelevant variation
  was varied on purpose.
