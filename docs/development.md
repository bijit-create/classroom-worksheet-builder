# Developer guide

## Project structure

| Folder | Contents |
|---|---|
| `.claude-plugin/` | Plugin identity and the GitHub installation list. |
| `commands/` | The three user-facing workflows. |
| `skills/` | Planning, printing, reviewing, and adapting instructions. |
| `agents/` | The seven specialist AI reviewers. |
| `scripts/` | Python checks, file generation, and version generation. |
| `tests/` | Automated tests and deliberately flawed examples. |
| `docs/` | Guides for users and contributors. |

## Run the checks

Use Python 3.10 or later from the repository root:

```text
python -m unittest discover -s tests -p "*.py"
python scripts/build_trial_demo.py
claude plugin validate .claude-plugin/plugin.json
claude plugin validate .claude-plugin/marketplace.json
```

The Python tests do not call an AI model. The demo writes into `trial-demo/`, which is excluded from git.

## Use the scripts directly

```text
python scripts/validate_worksheet.py path/to/spec.json
python scripts/render_worksheet.py path/to/spec.json --out build/example --pdf --pages
python scripts/make_variants.py path/to/spec.json --sets 2 --out build/sets
```

`--pdf` needs a working Chrome or Edge installation. `--pages` also needs PyMuPDF.
Read the export status: this beta can return a zero exit code after an unsuccessful PDF export while still writing HTML.

## Detailed design references

- [Learning goals and skills](../skills/plan-worksheet/references/learning-goals-and-skills.md)
- [Choosing and ordering examples](../skills/plan-worksheet/references/choosing-and-ordering-examples.md)
- [Planning help and challenge](../skills/plan-worksheet/references/planning-help-and-challenge.md)
- [Understanding mistakes](../skills/plan-worksheet/references/understanding-mistakes.md)
- [Supported practice and evidence](../skills/plan-worksheet/references/supported-practice-and-evidence.md)
- [Worksheet file format](../skills/plan-worksheet/references/worksheet-file-format.md)
- [Worked examples](../skills/plan-worksheet/references/worked_examples/README.md)

Keep claims tied to what the checks actually establish. A valid file is not proof of a good teaching sequence. A computed prediction is not an observed student belief.

## Contributing

Describe the classroom problem and give a small example. If changing a check, include a case it should flag and a nearby valid case it should accept. Keep learner and teacher content separate. Preserve the meanings of existing JSON fields unless a documented migration is provided.
