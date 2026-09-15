# Installation and troubleshooting

## What you need

- Claude Code, installed and signed in.
- Python 3.10 or later for the worksheet checks and file generation.
- Chrome or Edge for automatic PDF export.
- Optional: PyMuPDF for page images used during visual review.
- A Hindi font, such as Nirmala UI or Noto Sans Devanagari, if you print Hindi text.

This plugin does not require its own API key. Claude usage follows your Claude Code account and plan. The Python scripts use the standard library, apart from the optional preview package.

## Install from GitHub

In a Claude Code conversation, run:

```text
/plugin marketplace add bijit-create/classroom-worksheet-builder
/plugin install classroom-worksheet-builder@classroom-worksheet-tools
```

A **marketplace** here is a small list telling Claude where to find the plugin. This repository supplies its own list. It is not a separate paid service.

Follow any reload or restart instruction shown by Claude. Then type `/` and look for `classroom-worksheet-builder:make-worksheet`.

These instructions follow the [official Claude Code plugin guide](https://code.claude.com/docs/en/plugins) and [marketplace guide](https://code.claude.com/docs/en/plugin-marketplaces).

## Try a downloaded copy

For developers, open a terminal in the downloaded repository and run:

```text
claude --plugin-dir .
```

This loads the plugin for that session. It does not replace an older installed plugin.

## If something does not work

| Problem | What to try |
|---|---|
| The commands do not appear. | Check the install result, reload plugins if requested, or start a new Claude Code session. Use the full command name. |
| Python is not found. | Install Python or give Claude the path to your Python executable. On some systems the command is `python3`; on Windows it may be `py`. |
| PDFs are missing. | Read the export message. Open `learner.html` and `key.html` in a browser and print them to PDF. Do not assume a successful HTML build also made PDFs. |
| Chrome or Edge crashes during export. | Use browser Print as a fallback. The beta has encountered this on Windows. Review the resulting pages. |
| Hindi text appears as boxes. | Install a font that supports Devanagari, then rebuild the files. |
| No page preview images appear. | PyMuPDF may be missing. You can inspect the PDF directly or install it with `python -m pip install pymupdf`. |
| A question is blocked by a check. | Ask Claude to explain the finding and fix the worksheet plan. Do not bypass an incorrect answer to get a printable file. |
| Set B has the same numbers. | The questions need reusable number patterns before new values can be generated. Ask Claude to prepare them. |

## If you already use Worksheet Forge

This plugin has a new name and clearer command names. Your existing worksheet JSON files still use the same field names. Keep the old plugin until you have tried this one. If both are enabled, use the full `classroom-worksheet-builder:` command so Claude uses the intended plugin.

The repository is published for installation; publication does not automatically install it on your computer.
