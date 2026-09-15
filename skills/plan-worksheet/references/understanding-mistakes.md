# Learning, evidence, and what a misconception actually is

Two definitions that decide what a worksheet can honestly claim. Both are easy to state and
easy to violate, and violating either turns the answer key into a set of promises it cannot keep.

---

## 1. Learning

> **Learning is a durable change in what the learner can discriminate, produce or apply — and
> the change must extend beyond the exact taught example.**

The second half is the whole of it. A change that covers only the taught instance is not
learning of the intended thing; it is one remembered answer.

### What learning is not

| Not learning | Why |
|---|---|
| Exposure | Seeing `3/5 → −3/5` is an instructional event. Instruction happened; learning is what may follow |
| One correct answer | Shown `●────●` and asked "is this a line segment?", a learner answering yes may be following "anything with two black dots" |
| Completing a worksheet | A finished sheet is a record of responses, not of change |
| Hearing a good explanation | Same reason |
| "Understanding" | Too vague to record. Replace it with the performances that would show it |

So `correct response on one example ≠ evidence of the intended learning`. Evidence comes from
**new** examples, presented unpredictably, that the intended rule gets right and the plausible
wrong rules get wrong.

### Teaching and learning are different objects

```
teaching  =  what the instruction does
learning  =  the resulting change in the learner
evidence  =  new performance that shows the change
```

A worksheet sits on the teaching side and produces the evidence. It cannot contain the learning,
and the key must never say it does.

### Do not collapse these

| Term | What it claims |
|---|---|
| **Acquisition** | performs the target under supportive conditions |
| **Generalisation** | performs correctly on new examples across the intended range |
| **Fluency / firmness** | consistent, reasonably quick, resistant to interference |
| **Retention** | still there after a delay |
| **Transfer** | used appropriately in a new context |

A sheet rendered today gives evidence of acquisition and, where its items are genuinely new,
generalisation. It gives none at all about retention, and the key says so.

### Generalisation is not a bonus section

Because learning *is* the generalisation, the items that test new instances are not "challenge
questions" at the end. They are the evidence. A sheet whose novel items are optional extras has
put its only evidence in the part learners skip.

### Write learning claims, not "understands X"

```json
"learning_claim": {
  "prior_state":          "can add signed numbers; has not met the additive inverse",
  "target_change":        "given a rational number, produces the number that makes zero with it",
  "evidence":             "Q3, Q7, Q11 — new numbers, no worked model on the page",
  "generalisation_range": "positive and negative; fractions and integers; zero",
  "support_condition":    "no number line, no worked example visible"
}
```

Every field is checkable. "Understands rational numbers" is not.

---

## 2. Misconception

> **A misconception is a systematic but incorrect generalisation, relationship or operation that
> controls the learner's responses across a class of examples, such that it predicts a pattern of
> errors on new examples.**

The source's term is **misrule**, and it treats it as a misgeneralisation: instruction implied a
false basis for deciding, and the learner generalised it faithfully.

```
misconception  =  a wrong rule that generalises
              ≠  a wrong answer
```

### The chain — never skip a link

```
wrong answer
   → error observation
      → candidate explanation(s)
         → diagnostic probes
            → pattern across probes
               → confirmed misrule
```

Never `wrong answer → misconception`. A learner who writes `5/3` for the reciprocal of `−3/5`
has produced **one observation**. It is equally consistent with: a slip; not noticing the sign;
believing reciprocals are always positive; believing inversion removes the sign; a copying error.
The sheet cannot tell these apart from one item, and the key must not pretend it can.

### A misconception must predict

State it so that it commits to answers in advance:

| Weak | Why it fails | Strong |
|---|---|---|
| "Struggles with reciprocals" | predicts nothing, cannot be probed | — |
| "Drops negative signs" | describes the error after the fact | — |
| — | — | "When a negative fraction is inverted, the negative sign disappears" |

The strong form immediately yields probes: `−2/7 → 7/2`, `−4 → 1/4`, `3/8 → 8/3`. If the learner
produces exactly that pattern, the hypothesis is strong. If not, the first error was something
else. That is what `predicts` is for in the spec, and the validator checks that each predicted
item actually records the prediction.

### It is successful learning of the wrong thing

If every vehicle shown moves, "anything that moves is a vehicle" is a faithful generalisation
from the examples given. The mechanism worked; the example set was at fault. So before blaming
the learner, **look at the instruction**:

- every triangle drawn point-up → "triangles point up"
- every line segment horizontal → "segments are horizontal"
- every shaded fraction shaded from the left → "the shaded part is on the left"

Record that in `induced_by` when it is plausible. A misconception the sheet itself teaches is
not a learner problem.

### Three different things, three different corrections

| `kind` | What it is | Example | What fixes it |
|---|---|---|---|
| `misrule` | the wrong determining rule | "any straight path is a segment, even one that goes on" | contrast pairs differing only in the deciding feature |
| `stipulation` | the right rule over too narrow a range | accepts horizontal segments, rejects slanted ones | widen the positive range; vary what does not matter |
| `false_operation` | an unintended operation the instruction implied | "rounding is deleting the last digit" | teach the decision, not the routine |

Collapsing these into one word loses the remedy.

### What else a wrong answer might be

Use `kind` on an error note to say which of these you think it is. None of them is a
misconception, and treating them as one sends the teacher to the wrong correction.

| `kind` | Meaning |
|---|---|
| `isolated` | one wrong response, cause unknown |
| `knowledge_gap` | the fact or concept simply is not there — *"I don't know what reciprocal means"* |
| `discrimination` | relevantly different cases are not being told apart |
| `response_production` | knows what is wanted, cannot produce it — the relation may be intact and only the notation wrong |
| `candidate_misrule` | the error suggests a systematic wrong rule |
| `confirmed_misrule` | the same rule predicted the answers across probes |
| `stipulation` | correct rule, range too narrow |
| `false_operation` | an unintended operation is being carried out |
| `context_dependent` | available in one context, not another |

### Scope: a rule is only known where it was seen

A learner who treats subtraction as commutative on positive integers has not been shown to do
it with fractions, negatives or zero. Record `scope_observed` and `scope_not_tested`, and the key
prints both, so nobody reads two items as a claim about a whole topic.

### Competing hypotheses, and probes that separate them

One error usually fits several rules. `(2/3)^(−1) = −3/2` fits at least three:

1. "the −1 exponent means make it negative and invert";
2. additive inverse confused with reciprocal;
3. the minus in the exponent read as a minus on the number.

Keep them in `competing_hypotheses`, and where you can, choose probes whose predictions
**diverge** — an item where hypothesis 1 and hypothesis 2 give different wrong answers is worth
more than three items where they agree. Where the sheet cannot separate them, the key says so
rather than naming one.

### A worksheet produces evidence; it does not confirm

`status` is `candidate` until a pattern has actually been observed in a learner's work. A sheet
that has not been marked yet has confirmed nothing. `confirmed` requires a `source` — who saw
the pattern, and over what.

---

## 3. What the validator enforces

Always, on any sheet with misconceptions:

| Finding | Meaning |
|---|---|
| `MISCONCEPTION_IS_A_DESCRIPTION` | a difficulty, not a rule: it predicts nothing and cannot be probed |
| `MISCONCEPTION_SINGLE_PROBE` | only one item can reveal it, so a rule cannot be told from a slip |

Once a sheet declares `kind`, `predicts` or `status` on any record:

| Finding | Meaning |
|---|---|
| `MISCONCEPTION_NO_KIND` | misrule, stipulation and false operation need different corrections |
| `MISCONCEPTION_NO_PREDICTION` | no committed answers, so nothing can be tested |
| `MISCONCEPTION_PREDICTION_UNPROBED` | a predicted item records nothing, so the prediction is never tested |
| `MISCONCEPTION_NO_ALTERNATIVES` | no competing hypotheses named |
| `MISCONCEPTION_NO_SCOPE` | no `scope_observed` |
| `MISCONCEPTION_OVERCLAIMED` | `confirmed` with no source |

`g4_rounding_nearest_ten.json` and `g8_algebraic_identities_mixed.json` carry the full record.

---

## 4. How this connects to everything else

```
Concept              what the meaning or relationship IS
   ↓
Skill                the generalisable capability over it
   ↓
Instructional target the particular new relation being established now
   ↓
Communication        the arranged examples, signals and juxtapositions that make it inferable
   ↓
Scaffolding          temporary support for processing or performing the communication (fades)
   ↓
Learning             the actual change in the learner's repertoire
   ↓
Evidence             new performance showing the change
   ↓
Generalisation       evidence that it is not tied to the taught example
```

A misconception is a change in the repertoire too — of the wrong rule. That is why it is
diagnosed the same way learning is: by what it predicts on examples nobody has shown yet.
