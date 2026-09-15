# Testing and current limits

This beta contains software checks and AI review instructions. These are different from testing with students.

## Software checks

The renamed package passes **195 Python tests**: the previous 189 checks, including the seven bundled example worksheets and 18 trial checks, plus six checks for install metadata, renamed commands, skill references, and documentation links. Both the plugin manifest and the installation-list manifest pass the Claude Code validator.

Run the full suite with:

```text
python -m unittest discover -s tests -p "*.py"
```

The tests cover answer calculation, some answer giveaways, file structure, references, question patterns, and the separation of student and teacher content. The repository's GitHub Actions workflow runs the same suite on pushes and pull requests.

## Small diagnostic demonstration

Run `python scripts/build_trial_demo.py`.

- The “round 34” case is blocked when presented as a way to detect always rounding down. Both rules predict 30.
- The “round 36” case passes that comparison. The intended answer is 40 and always rounding down predicts 30.
- The passing case produces separate student and teacher HTML files and runs the text leak scan.

The demo is a software example, not evidence from students. It also corrects a direction error in an inherited teacher note within the demo copy.

## What remains unverified

- Classroom effectiveness and suitability for particular learners.
- Subject correctness beyond the supported calculations and diagram facts.
- Faithfulness of a candidate-rule expression to the actual question and proposed explanation.
- Reliability of every AI reviewer on new topics.
- Textbook alignment unless the stated source was actually checked.
- Final page appearance, pagination, and the school's printed copies.

PDF export was attempted in the local trial, but Chrome crashed and no PDFs were produced. HTML output and its leak scan succeeded. This beta reports that limitation; it does not claim a successful PDF preview or visual approval.

Publishing the plugin does not make an unchecked worksheet ready for classroom use.
