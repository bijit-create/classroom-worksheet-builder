# What changed

## Version 1.8.0 beta 1

The plugin is now called **Classroom Worksheet Builder**. It continues the work from Worksheet Forge 1.7.0 and its local 1.8 trial.

### Easier names

| Previous name | New name | Purpose |
|---|---|---|
| Worksheet Forge | Classroom Worksheet Builder | The whole plugin. |
| `/worksheet` | `/make-worksheet` | Create a worksheet. |
| `/worksheet-check` | `/check-worksheet` | Review an existing sheet. |
| `/worksheet-versions` | `/make-worksheet-versions` | Make additional versions. |
| `worksheet-design` | `plan-worksheet` | Plan questions and save the worksheet file. |
| `worksheet-render` | `print-worksheet` | Generate printable files. |
| `worksheet-review` | `review-worksheet` | Review questions and report fixes. |
| `worksheet-variants` | `adapt-worksheet` | Adjust an existing worksheet. |
| `ontology-critic` | `learning-goal-checker` | Check what each question claims to assess. |
| `answer-leak-critic` | `answer-hint-checker` | Look for answer giveaways. |
| `scaffold-critic` | `learning-support-checker` | Check the help supplied to students. |
| `example-set-critic` | `example-checker` | Check the choice and order of examples. |
| `misrule-critic` | `mistake-checker` | Check possible mistakes and follow-up questions. |
| `language-load-critic` | `reading-checker` | Check the wording. |
| `accuracy-critic` | `answer-checker` | Solve questions and check the answers. |

Commands installed as part of the plugin use the full prefix, such as `/classroom-worksheet-builder:make-worksheet`. Old command names are not aliases in this renamed package.

### Clearer explanations

- A new start guide explains the workflow without assuming knowledge of DI or coding.
- A glossary defines specialist terms with classroom examples.
- Command descriptions use ordinary language.
- Detailed reference files have clearer filenames.
- Technical JSON field names stay unchanged so existing saved worksheets remain usable.

### Better checks from the trial

- A worksheet may keep declared help when its purpose is supported practice.
- Highlighting a relevant feature is distinguished from revealing the answer.
- Numeric diagnostic questions can be checked against possible faulty rules.
- The teacher key states what a question does not establish and what to ask next.
- A contrast-pair error is described as a reason to investigate, not proof of a diagnosis.

### Still planned

Choosing checks by teaching form, learner-specific difficulty planning, linked correction routines across worksheets, and review approvals tied to exact output files remain future work. They are not included in this beta.
