# Classroom Worksheet Builder

**A Claude Code plugin that helps teachers make, check, and print school worksheets.**

Tell Claude the class, topic, and what students have already learned. It plans the questions with you and produces two separate files: a student worksheet and a teacher answer key.

You do not need to know programming or Direct Instruction to use it.

> **Beta release:** the software checks are tested, but the worksheets still need a teacher's review. Passing the checks does not prove that a worksheet teaches effectively.

## What you can do

| Your request | What the plugin does |
|---|---|
| “Make a worksheet on fractions for Class 4.” | Plans and writes a worksheet, checks it, and prepares printable files. |
| “Check this homework sheet.” | Looks for wrong answers, unclear questions, answer giveaways, and printing problems. |
| “Make Set A and Set B.” | Creates versions with different numbers or answer order where the worksheet supports this. |
| “Make a version with more help.” | Adjusts the support while keeping the intended learning goal clear. |

Designed for Grades 1–12, across subjects, in English, Hindi, or both. Automated answer checking is strongest for supported arithmetic and diagram facts; other subjects need content review.

## Install

You need **Claude Code** and **Python 3.10 or later**. Claude Code is the coding assistant that runs the plugin; a regular Claude chat alone does not load it.

Inside Claude Code, enter these two lines, one at a time:

```text
/plugin marketplace add bijit-create/classroom-worksheet-builder
/plugin install classroom-worksheet-builder@classroom-worksheet-tools
```

If Claude asks you to reload plugins or restart the session, follow that instruction.

For setup help, see [Installation](docs/installation.md).

## Try your first worksheet

After installation, you can simply ask:

> Make a 15-minute worksheet for Class 4 on rounding to the nearest ten. Students have practised with number lines. Use simple English. Include a separate teacher key. Let me review the plan first.

Or use the explicit command:

```text
/classroom-worksheet-builder:make-worksheet Class 4, rounding to the nearest ten, 15 minutes, simple English
```

Claude will help fill in missing details. You do not need to invent a list of student mistakes if you do not have one.

## Three commands

The full names below avoid clashes with other plugins. You can also describe what you need in ordinary language.

| Command | Use it to |
|---|---|
| `/classroom-worksheet-builder:make-worksheet` | Create a worksheet from a topic, chapter, or learning goal. |
| `/classroom-worksheet-builder:check-worksheet` | Review a worksheet you already have. |
| `/classroom-worksheet-builder:make-worksheet-versions` | Make additional sets or versions with different amounts of help. |

## What happens after you ask

1. **Agree on the goal.** What should students be able to do? What have they learned already?
2. **Review the plan.** Claude shows the sections, question types, and any help students will receive.
3. **Check the questions.** The plugin checks answers and uses separate AI reviewers to look for problems.
4. **Approve the content.** You can ask for changes before the printable files are made.
5. **Print and review.** Keep the student sheet and teacher key separate. Check the actual pages before using them.

The full review takes longer than a quick draft because several reviewers inspect different aspects of the worksheet.

## Files you receive

| File | What it is for |
|---|---|
| `learner.html` | Student worksheet. Open it in a browser. |
| `key.html` | Teacher copy with answers, explanations, possible errors, and suggested next steps. |
| `learner.pdf` and `key.pdf` | Printable PDFs, when Chrome or Edge export works. |
| `spec.json` | The saved worksheet plan. Keep it if you want to edit or create more versions. Claude handles this file for you. |

No native Word `.docx` export is included. Word can open the HTML, but its layout may differ.

## How it checks whether a question is useful

Suppose you want to find out whether a student always rounds down:

| Question | Correct rounding | Always rounding down | What you learn |
|---|---:|---:|---|
| Round 34 to the nearest ten. | 30 | 30 | This question cannot tell the two methods apart. |
| Round 36 to the nearest ten. | 40 | 30 | The answers differ, so this question can help you investigate. |

A wrong answer still does not prove what the student believes. The teacher key should suggest a follow-up question before naming the cause.

The plugin also distinguishes **working with help** from **working without help**. A number line can be useful practice support; success with it should not be reported as success without it.

## Read next

- [Start here](docs/start-here.md): a first worksheet, step by step.
- [Common words explained](docs/glossary.md): simple meanings and examples.
- [Installation and troubleshooting](docs/installation.md): what to do if setup or PDF export fails.
- [What changed from Worksheet Forge](docs/changes.md): clearer names and the trial improvements.
- [Testing and limits](docs/testing.md): what has and has not been checked.
- [Developer guide](docs/development.md): source files, tests, and design references.

## Where the design ideas come from

This project continues **Worksheet Forge**, originally attributed to ConveGenius. Its teaching guidance draws on local working notes about Engelmann and Carnine's *Theory of Instruction*, with further engineering choices for worksheet production. The book and private working documents are not included. The [glossary](docs/glossary.md) explains the terms used in the detailed guides.

These ideas guide question design; they do not replace teacher judgement or evidence from students' work.
