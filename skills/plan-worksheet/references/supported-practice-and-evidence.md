# Conditional evidence trial

This 1.8.0-trial.1 extension supersedes blanket requirements that every support must
fade on the same worksheet or that mentioning colour proves an answer leak.
Existing specs retain the original fading checks unless they explicitly opt in.

## Declare the permitted performance

For supported independent practice, add:

```json
"support_policy": {
  "mode": "aided_practice",
  "permitted_scaffolds": ["SC1"],
  "evidence_claim": "Can round with the supplied number line.",
  "limits": "Does not establish rounding without a number line."
}
```

Only named scaffolds receive the exception to local `fades_at` and
`unprompted_test` requirements. Other supports still need those fields. Existing
references remain checked. A stage declaring support `none`, or a unit's
`test_items` claiming unprompted evidence, cannot contain retained help.
`mode: unaided_evidence` cannot list retained scaffolds. A future unaided sheet
is a separate assessment; this trial does not represent cross-sheet test links.
Claims and limits print only in the teacher key. Review that the claimed
performance matches the items: the validator cannot prove a prose claim true.

## Review the function of a cue

Use `cue_role: relevant_feature` for emphasis on a feature present in the terminal
task. For coloured emphasis, supply `cue_rationale` explaining the decision the
learner must still perform. Use `cue_role: answer_code` when styling supplies the
answer; this is a blocking defect, even without colour.

Colour without a classification requires review, not an automatic verdict of
leakage. Built-in figures remain monochrome. A separate printing warning requires
a monochrome equivalent or inspection of a user-supplied visual. A declared role
is not proof: reviewers must inspect the actual display for shortcut strategies.

## Compute diagnostic predictions where supported

For a numeric item, the existing `check` is the source of the intended answer.
Add `diagnostic_check` to compare it with explicit candidate-rule predictions:

```json
"diagnostic_check": {
  "tests": "Distinguishes rounding from always choosing the lower ten on this instance.",
  "does_not_test": "Does not establish a stable belief or unaided mastery.",
  "follow_up": "Compare 34 and 36, ask for distances to each ten, then try another pair.",
  "alternatives": [
    {"id": "always_lower_ten", "expression": "floor(36/10)*10"}
  ]
}
```

If the item's check computes 40, this prediction of 30 distinguishes the rules.
If both compute 30, the claimed diagnostic contrast is blocked. The item may
still be valid practice: remove the unsupported diagnostic claim or choose a
separating instance. When two faulty rules predict the same wrong response,
the validator warns that follow-up is needed to distinguish them.

Expressions use the existing safe arithmetic evaluator, never Python eval.
Only concrete numeric predictions are supported in this trial. Symbolic,
language, diagram interpretation and actual learner diagnosis require review;
do not fake numeric checks for them. Review the link between each expression,
stem, candidate rule and taught range. One computed instance does not establish
a rule across a family of problems.

The teacher key prints the evidence limits and follow-up. Those fields are
included in the existing learner-text leak scan.

## Source and scope

Engineering synthesis from the supplied DI Framework Working Logbook sections
7.1, 8.7–8.8 and 9, and the worksheet critique in All materiasl.docx. These JSON
fields and severities are proposed implementation choices, not quotations or
universal prescriptions from Theory of Instruction. The underlying book was
not re-audited for this trial.

Teaching-form routing, learner-specific demand scales, full correction routines,
cross-sheet scheduling and file-bound review approval are subsequent work. This
trial does not claim to implement the entire proposed upgrade.
