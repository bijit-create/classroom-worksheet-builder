<!-- Detailed instructions for the assistant. File paths in this guide are relative to the skill directory unless explicitly rooted at the plugin. -->

# Worksheet render

The spec is the source; the sheet and the key are built from it by a script. You never hand-write the HTML or the PDF, and you never edit them by hand (the next build overwrites them). If something looks wrong on the page, change the spec and rebuild.

## What a build produces

```
<out>/
  learner.html   what learners get: no answers, no notes, no misconception names
  key.html       answers, reasons, "if you see this", misconception tally, reteach routes, build record
  learner.pdf, key.pdf          with --pdf   (headless Chrome or Edge)
  pages/*.png, contact_*.png    with --pages (PyMuPDF; one contact sheet per document)
  learner_p1.png                with --png   (first screen of the learner sheet)
  spec.json, validation.json, build_record.json
```

## Step 1 — Build

```
python "${CLAUDE_PLUGIN_ROOT}/scripts/render_worksheet.py" <spec.json> --out <dir> --pdf --pages
```

Default `--out` is `build/<worksheet_id>/` next to the spec. Validation runs first and **blocks on any ERROR**; go back to the design skill rather than passing `--force` (a forced build is stamped as such in the build record, and a teacher may print it). After writing, the script scans the learner HTML for every answer, accepted alternative, key note and error note; a hit fails the build. Read the whole console output, not just the last line.

## Step 2 — Look at the pages

A successful save is not a visual check. Open `contact_learner.png` and `contact_key.png` with the Read tool (one image each) and go through this list. If `--pages` was skipped because PyMuPDF is missing, read `learner_p1.png` for the first screen and tell the user the page breaks were not inspected.

Learner sheet:
- Header: title, name/class/date lines, time and grade, the instruction panel; marks box only if `show_marks`.
- Every figure legible at print size; labels not clipped; endpoints, arrowheads, shading visible; figures in a contrast set the same size.
- Answer space fits the grade: boxes big enough to write a fraction in grade 3; ruled lines for explanations; a drawing box with grid or dots when the task is to draw.
- Section headers sit with their first item, and no item is split across pages. The CSS asks for this, but it cannot be guaranteed: an item taller than a page will split anyway, so look rather than assume. Shrink the figure or the answer box when it happens.
- The footer prints once, at the end. Only page one carries the header, so tell the user to staple multi-page sheets.
- No near-empty page. If a page has one item, use `columns: 2` for short items, reduce figure `width_mm`, or lower `follow_up_lines`.
- Option letters and tick boxes aligned; long options stacked, short ones inline.
- Bilingual lines under the stem where the spec has them; Devanagari renders (Nirmala UI / Noto Sans are in the font stack).
- Footer shows the worksheet id, never an answer.

Key:
- Every item has an answer or a rubric, and a reason; "Also accept" filled where alternatives exist.
- "If you see this" notes appear under the section; misconception table and class tally present when misconceptions are declared.
- The curriculum line says **NOT verified** unless the spec says `verified_by_user`; the build record lists what was not checked.

## Step 3 — Fix in the spec, then rebuild

Layout knobs live in the spec: `sections[].page_break_before` (start a section on a fresh page — the quickest fix for a section that keeps splitting), `sections[].columns`, figure `width_mm` / `diameter_mm` / `cell_mm`, `answer_space.height_mm` and `lines`, `follow_up_lines`, `font_scale`, `page.size`. Rebuild and look again. Two passes is normal.

Two things that are not worth fighting. A two-column row moves as a unit, so a tall item drags its partner to the next page — put tall items in a one-column section. And a sheet that wants three pages is not a defect: cutting an item or shrinking the writing space to reach two pages costs more than the paper.

## Step 4 — Deliver honestly

Tell the user where the files are and what was checked: validation counts, leak scan result, and that you looked at N pages of the learner sheet and M of the key. Say plainly what was **not** checked: subject correctness beyond the oracle, curriculum alignment if unverified, readability for these particular learners, and learning. A clean build is a specification that rendered, not evidence that the sheet teaches. The status stays `draft` until a person reviews it.

If the user wants an editable Word file: Word opens `learner.html` directly (File → Open); the plugin does not write DOCX in this version.

## When something fails

| Symptom | Cause and fix |
|---|---|
| `render blocked by validation errors` | fix the spec (design skill); never `--force` for a sheet that will be printed |
| `LEAK SCAN FAILED` | an answer or note string is in learner text; reword the stem or the note (a single common word can be justified in validation but still fails the scan if it is the exact answer) |
| `pdf ... FAILED — no Chrome or Edge found` | deliver the HTML and tell the user to print to PDF (A4, default margins); or set `WORKSHEET_BROWSER` to a Chromium path |
| PDF fails with Edge only | Edge hands off to a running window; close Edge or install Chrome |
| `pages ... PyMuPDF not installed` | `pip install pymupdf` if the user agrees; otherwise inspect the PDF yourself and say so |
| Hindi shows boxes in the PDF | the machine lacks a Devanagari font; install Noto Sans Devanagari or Nirmala UI |
| An item is split across pages | it is taller than a page; reduce figure or box size |

If the harness has a Browser pane and the build directory is inside the project folder, it can show `learner.html` for a quick on-screen look; page breaks only show in the PDF or the page images.
