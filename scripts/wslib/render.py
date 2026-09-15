"""Render a validated spec to a learner sheet and a separate answer key (HTML), and to PDF.

The learner document is built only from learner-visible fields. Key-only fields
(answer, accept, key_note, rubric, error_notes, probes, reasons) are never read
by the learner renderer, and `leak_scan` proves it after the fact by searching
the learner HTML for every key string.
"""
from __future__ import annotations

import base64
import datetime as _dt
import hashlib
import html
import math
import os
import platform
import re
import shutil
import subprocess
import tempfile
from html.parser import HTMLParser
from pathlib import Path

from . import conditional, figures, markup, oracle, spec as S
from .markup import inline

INK, ACCENT, PANEL, RULE, LIGHT = "#183042", "#247783", "#F5F5F0", "#D8E0E5", "#7C8F9A"
FONT = "Arial, 'Segoe UI', 'Nirmala UI', 'Noto Sans', 'Noto Sans Devanagari', sans-serif"
NOT_CHECKED = [
    "Whether the rendered pages look right: open the PDF and check clipping, figure size and page breaks.",
    "Whether a figure gives the answer away: the leak scan reads the sheet's words, not the drawings.",
    "Subject correctness beyond what the arithmetic oracle and figure facts could compute.",
    "Whether the wording is readable for these particular learners: the word limits are house policy, not a measured level.",
    "Learning: a clean build is not evidence that learners learn from the sheet.",
]


# The few words the renderer supplies itself. Everything else on a sheet comes from
# the spec, so a Hindi worksheet is already Hindi; without these its own furniture
# would stay English. Override any of them per sheet with a top-level "labels" object.
LABELS = {
    "en": {"grade": "Grade {n}", "minutes": "{n} min", "marks": "Marks:", "answer": "Answer:",
           "learner": "Learner sheet", "key": "Teacher key"},
    "hi": {"grade": "कक्षा {n}", "minutes": "{n} मिनट", "marks": "अंक:", "answer": "उत्तर:",
           "learner": "छात्र पत्र", "key": "शिक्षक कुंजी"},
}


def label(spec: dict, name: str, **fmt) -> str:
    lang = str(spec.get("language", "en")).split("-")[0].lower()
    table = {**LABELS["en"], **LABELS.get(lang, {}), **(spec.get("labels") or {})}
    return table[name].format(**fmt)


# ----------------------------------------------------------------------- CSS
def css(spec: dict) -> str:
    b = S.band(spec.get("grade", 6))
    prof = S.BAND_PROFILE[b]
    size = spec["page"].get("size", "A4")
    orient = spec["page"].get("orientation", "portrait")
    body_pt = float(spec.get("font_scale", 1.0)) * prof["body_pt"]
    line_mm = prof["line_mm"]
    return f"""
@page {{ size: {size} {orient}; margin: 14mm; }}
html {{ font-size: {body_pt}pt; }}
body {{ font-family: {FONT}; color: {INK}; margin: 0; line-height: 1.45; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.sheet-head {{ border-bottom: 2px solid {ACCENT}; padding-bottom: 3mm; margin-bottom: 4mm; }}
.title-row {{ display: flex; justify-content: space-between; align-items: flex-end; gap: 6mm; }}
h1 {{ font-size: 1.7em; margin: 0; line-height: 1.15; }}
.subtitle {{ margin: 1mm 0 0; color: #4b5d68; }}
.meta {{ color: {ACCENT}; font-size: .8em; letter-spacing: .05em; text-transform: uppercase; text-align: right; white-space: nowrap; }}
.fields {{ display: flex; flex-wrap: wrap; gap: 3mm 8mm; margin-top: 3mm; font-size: .95em; }}
.fieldline {{ display: inline-block; border-bottom: 1px solid {INK}; min-width: 38mm; height: 1.1em; vertical-align: bottom; }}
.marksbox {{ display: inline-block; border: 1px solid {INK}; border-radius: 1.5mm; padding: 0 3mm; min-width: 16mm; text-align: center; }}
.instructions {{ background: {PANEL}; padding: 2mm 4mm; border-radius: 2mm; margin-top: 3mm; }}
.instructions ol {{ margin: 0; padding-left: 5mm; }}
.ws-section {{ margin-top: 5mm; }}
.sec-head {{ break-after: avoid; page-break-after: avoid; break-inside: avoid; }}
.ws-section h2 {{ font-size: 1.15em; margin: 0 0 1mm; }}
.items > .item:first-child {{ break-before: avoid; page-break-before: avoid; }}
.sec-letter {{ display: inline-block; background: {INK}; color: white; border-radius: 50%; width: 1.6em; height: 1.6em; text-align: center; line-height: 1.6em; margin-right: 2mm; font-size: .85em; }}
.sec-instr {{ margin: 0 0 2mm; }}
.items {{ display: block; }}
.items.cols-2 {{ display: grid; grid-template-columns: 1fr 1fr; column-gap: 8mm; }}
.items.cols-3 {{ display: grid; grid-template-columns: 1fr 1fr 1fr; column-gap: 6mm; }}
.item {{ display: grid; grid-template-columns: 2.3em 1fr auto; column-gap: 1.5mm; padding: 2.5mm 0; break-inside: avoid; page-break-inside: avoid; border-top: 1px dotted {RULE}; }}
.items.cols-1 > .item:first-child {{ border-top: none; }}
.qnum {{ font-weight: bold; }}
.qbody {{ min-width: 0; }}
.marks {{ color: {LIGHT}; font-size: .85em; white-space: nowrap; padding-left: 2mm; }}
.stem-alt {{ font-size: .92em; color: #4b5d68; margin-top: .5mm; }}
.figs {{ margin: 2mm 0; display: flex; flex-wrap: wrap; gap: 5mm; align-items: flex-start; }}
.fig {{ display: block; max-width: 100%; }}
figure.figwrap {{ margin: 0; }}
figcaption {{ font-size: .85em; text-align: center; }}
.options {{ list-style: none; padding: 0; margin: 2mm 0 0; }}
.options.inline li {{ display: inline-block; margin: 0 9mm 1mm 0; }}
.options.stack li {{ margin: 1mm 0; }}
.opt-id {{ display: inline-block; min-width: 1.9em; font-weight: bold; }}
.tf {{ display: inline-block; margin: 2mm 10mm 0 0; }}
.cb {{ display: inline-block; width: 1em; height: 1em; border: 1.5px solid {INK}; border-radius: 2px; vertical-align: -.15em; margin-right: 1.5mm; }}
.ans-inline {{ margin-top: 2mm; }}
.ansbox {{ display: inline-block; border: 1px solid {INK}; border-radius: 1.5mm; height: 1.9em; vertical-align: middle; min-width: 40mm; }}
.ansbox-block {{ border: 1px dashed {INK}; border-radius: 1.5mm; margin-top: 2mm; }}
.ansbox-block.grid {{ background-image: linear-gradient(to right, {RULE} .35mm, transparent .35mm), linear-gradient(to bottom, {RULE} .35mm, transparent .35mm); background-size: 5mm 5mm; }}
.ansbox-block.dots {{ background-image: radial-gradient({INK} .35mm, transparent .45mm); background-size: 5mm 5mm; background-position: 2.5mm 2.5mm; }}
.ansline {{ border-bottom: 1px solid #8fa1ab; height: {line_mm}mm; }}
.blank {{ display: inline-block; border-bottom: 1.2px solid {INK}; height: 1.15em; vertical-align: baseline; margin: 0 1mm; }}
.frac {{ display: inline-flex; flex-direction: column; align-items: center; vertical-align: middle; font-size: .82em; line-height: 1.1; margin: 0 .25em; }}
.frac .num {{ border-bottom: 1.2px solid currentColor; padding: 0 .2em; }}
.frac .den {{ padding: 0 .2em; }}
.mixed {{ white-space: nowrap; }}
.ws-table {{ border-collapse: collapse; margin: 2mm 0; }}
.ws-table th, .ws-table td {{ border: 1px solid {INK}; padding: 1.5mm 3mm; vertical-align: top; text-align: left; }}
.ws-table th {{ background: {PANEL}; font-weight: bold; }}
.ws-table caption {{ caption-side: top; text-align: left; font-weight: bold; padding-bottom: 1mm; }}
.fillcell {{ min-width: 24mm; }}
.ws-table.wide {{ width: 100%; }}
.ws-table tr {{ break-inside: avoid; page-break-inside: avoid; }}
.match {{ display: grid; grid-template-columns: 1fr 1fr; gap: 1.5mm 12mm; margin-top: 2mm; }}
.match .bracket {{ display: inline-block; width: 2.6em; text-align: center; }}
.chips {{ display: flex; flex-wrap: wrap; gap: 3mm; margin: 2mm 0; }}
.chip {{ border: 1px solid {INK}; border-radius: 1.5mm; padding: .3mm 3mm; }}
.orderboxes {{ display: flex; gap: 2mm; margin-top: 2mm; align-items: center; flex-wrap: wrap; }}
.orderboxes > span {{ display: inline-block; width: 18mm; height: 9mm; border: 1px solid {INK}; border-radius: 1.5mm; }}
.orderboxes > span.arrow {{ width: auto; height: auto; border: none; color: {LIGHT}; }}
.follow {{ margin-top: 2mm; }}
.labels-list {{ margin: 1mm 0 0; padding-left: 0; list-style: none; }}
.labels-list li {{ display: inline-block; margin-right: 8mm; }}
/* Static, not fixed. A position:fixed footer repeats on every printed page but
   reserves no space in the flow, so the last lines of each page print underneath it;
   pushing it into the margin instead confuses Chrome's paginator. The sheet is
   identified in the header on page one and here at the end. */
.sheet-foot {{ font-size: .7em; color: {LIGHT}; display: flex; justify-content: space-between; gap: 6mm; border-top: 1px solid {RULE}; padding-top: 1mm; margin-top: 8mm; break-inside: avoid; }}
.run-id {{ display: none; }}
@media print {{ .run-id {{ display: block; position: running(runid); }} }}
@media screen {{
  body {{ max-width: 182mm; margin: 10mm auto; padding: 10mm 14mm 16mm; box-shadow: 0 0 10px #c9d3da; background: white; }}
}}
.page-break {{ break-before: page; page-break-before: always; }}
.sec-note {{ border: 1px solid {RULE}; border-left: 3px solid {ACCENT}; background: {PANEL}; padding: 2mm 4mm; margin: 0 0 2.5mm; break-inside: avoid; }}
.sec-note .sec-note-title {{ font-weight: bold; color: {ACCENT}; font-size: .85em; text-transform: uppercase; letter-spacing: .04em; }}
/* key */
.key-banner {{ background: {INK}; color: white; padding: 2mm 4mm; border-radius: 2mm; font-weight: bold; margin: 3mm 0; }}
.key-table {{ width: 100%; font-size: .92em; }}
.key-table td.ans {{ font-weight: bold; white-space: nowrap; }}
.tally td, .tally th {{ height: 8mm; min-width: 11mm; text-align: center; }}
.tally th.rowhead {{ text-align: left; min-width: 50mm; font-weight: normal; }}
.small {{ font-size: .85em; color: #4b5d68; }}
h3 {{ font-size: 1.05em; margin: 4mm 0 1mm; break-after: avoid; page-break-after: avoid; }}
.keyblock {{ break-inside: auto; }}
.keyblock.small-block {{ break-inside: avoid; page-break-inside: avoid; }}
.key-table thead {{ display: table-header-group; }}
.note-list {{ margin: 0; padding-left: 5mm; }}
"""


# ------------------------------------------------------------------- helpers
def _head(spec: dict, title: str) -> str:
    return (
        f'<!doctype html><html lang="{html.escape(spec.get("language", "en"))}"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(title)}</title>'
        f"<style>{css(spec)}</style></head>"
    )


def _fig_html(spec: dict, fid: str, base_dir: Path | None) -> str:
    fig = spec["figures"].get(fid)
    if fig is None:
        return ""
    return figures.render_figure(fig, base_dir)


def _answer_space(item: dict, spec: dict) -> str:
    sp = item.get("answer_space") or {}
    kind = sp.get("kind", "none")
    b = S.band(spec.get("grade", 6))
    prof = S.BAND_PROFILE[b]
    if kind == "none":
        return ""
    if kind == "inline":
        w = sp.get("width_mm", 45 if b != "early" else 55)
        text = sp.get("label", label(spec, "answer"))
        return f'<div class="ans-inline">{inline(text)} <span class="ansbox" style="min-width:{w}mm"></span></div>'
    if kind in ("box", "grid", "dots"):
        h = sp.get("height_mm", prof["box_mm"] * 2)
        style = kind if kind != "box" else sp.get("style", "")
        cls = f" {style}" if style in ("grid", "dots") else ""
        return f'<div class="ansbox-block{cls}" style="height:{h}mm"></div>'
    if kind == "lines":
        n = int(sp.get("lines", 3))
        return "".join('<div class="ansline"></div>' for _ in range(n))
    return ""


def _section_letter(i: int) -> str:
    return chr(ord("A") + i) if i < 26 else str(i + 1)


def _tf_labels(item: dict) -> list[str]:
    labels = item.get("labels")
    if isinstance(labels, list) and len(labels) == 2:
        return [str(x) for x in labels]
    a = str(item.get("answer", "")).strip().lower()
    return ["Yes", "No"] if a in ("yes", "no", "y", "n") else ["True", "False"]


# ------------------------------------------------------------- item bodies
def _body_mcq(item, spec):
    opts = item.get("options") or []
    longest = max((len(markup.plain(o.get("text"))) for o in opts), default=0)
    cls = "inline" if longest <= 16 and len(opts) <= 5 else "stack"
    lis = "".join(f'<li><span class="opt-id">({html.escape(str(o.get("id")))})</span>{inline(o.get("text"))}</li>' for o in opts)
    return f'<ol class="options {cls}">{lis}</ol>'


def _body_true_false(item, spec):
    a, b = _tf_labels(item)
    return f'<div><span class="tf"><span class="cb"></span>{inline(a)}</span><span class="tf"><span class="cb"></span>{inline(b)}</span></div>'


def _body_match(item, spec):
    left, right = item.get("left") or [], item.get("right") or []
    cells = []
    n = max(len(left), len(right))
    for i in range(n):
        l = f'<div><span class="bracket">(&nbsp;&nbsp;&nbsp;)</span> {inline(left[i])}</div>' if i < len(left) else "<div></div>"
        r = f'<div><span class="opt-id">({chr(97 + i)})</span>{inline(right[i])}</div>' if i < len(right) else "<div></div>"
        cells.append(l + r)
    return f'<div class="match">{"".join(cells)}</div>'


def _body_order(item, spec):
    """Chips to copy from, then empty boxes joined by arrows to write the order into."""
    vals = item.get("values") or []
    chips = "".join(f'<span class="chip">{inline(v)}</span>' for v in vals)
    boxes = '<span class="arrow">&#8594;</span>'.join("<span></span>" for _ in vals)
    return f'<div class="chips">{chips}</div><div class="orderboxes">{boxes}</div>'


def _body_classify(item, spec):
    cats, els = item.get("categories") or [], item.get("elements") or []
    chips = "".join(f'<span class="chip">{inline(e)}</span>' for e in els)
    rows = max(2, math.ceil(len(els) / max(1, len(cats))) + 1)
    b = S.band(spec.get("grade", 6))
    rh = S.BAND_PROFILE[b]["line_mm"]
    tbl = figures.html_table({"headers": cats, "rows": [[None] * len(cats) for _ in range(rows)], "row_height_mm": rh})
    tbl = tbl.replace('<table class="ws-table">', '<table class="ws-table wide">', 1)
    return f'<div class="chips">{chips}</div>{tbl}'


def _body_table_fill(item, spec):
    tbl = dict(item.get("table") or {})
    tbl.setdefault("row_height_mm", S.BAND_PROFILE[S.band(spec.get("grade", 6))]["line_mm"])
    return figures.html_table(tbl)


def _body_label_figure(item, spec):
    blanks = item.get("blanks") or []
    return '<ul class="labels-list">' + "".join(f"<li>{inline(b)}: <span class=\"blank\" style=\"min-width:28mm\"></span></li>" for b in blanks) + "</ul>"


def _body_show_work(item, spec):
    sp = dict(item.get("answer_space") or {})
    box = _answer_space({"answer_space": sp}, spec)
    w = sp.get("width_mm", 45)
    return box + f'<div class="ans-inline">Answer: <span class="ansbox" style="min-width:{w}mm"></span></div>'


_BODIES = {
    "mcq": _body_mcq, "true_false": _body_true_false, "match": _body_match, "order": _body_order,
    "classify": _body_classify, "table_fill": _body_table_fill, "label_figure": _body_label_figure,
    "show_work": _body_show_work,
}


def _item_html(spec: dict, item: dict, number: int, base_dir: Path | None) -> str:
    t = item.get("type")
    parts = [f'<div class="stem">{inline(item.get("stem"))}</div>']
    if item.get("stem_alt"):
        parts.append(f'<div class="stem-alt">{inline(item["stem_alt"])}</div>')
    figs = "".join(_fig_html(spec, f, base_dir) for f in item.get("figure_ids") or [])
    if figs:
        parts.append(f'<div class="figs">{figs}</div>')
    body = _BODIES.get(t)
    if body:
        parts.append(body(item, spec))
    if t not in ("show_work",):
        parts.append(_answer_space(item, spec))
    if item.get("follow_up"):
        n = int((item.get("follow_up_lines") or 1))
        parts.append(f'<div class="follow">{inline(item["follow_up"])}</div>' + "".join('<div class="ansline"></div>' for _ in range(n)))
    marks = ""
    if spec.get("show_marks"):
        m = item.get("marks", 1)
        marks = f'<div class="marks">[{m:g}]</div>' if isinstance(m, (int, float)) else ""
    return (
        f'<article class="item" data-id="{html.escape(str(item.get("id")))}"><div class="qnum">{number}.</div>'
        f'<div class="qbody">{"".join(parts)}</div>{marks}</article>'
    )


# -------------------------------------------------------------- learner sheet
def render_learner(spec: dict, base_dir: Path | None = None) -> str:
    spec = S.normalise(spec)
    by_id = S.items_by_id(spec)
    total = sum((it.get("marks", 1) or 0) for it in spec["items"])
    meta = [label(spec, "grade", n=spec.get("grade")), spec.get("subject", "")]
    if spec.get("time_minutes"):
        meta.append(label(spec, "minutes", n=spec["time_minutes"]))
    fields = "".join(f'<span>{inline(f)}: <span class="fieldline"></span></span>' for f in spec.get("learner_fields") or [])
    if spec.get("show_marks"):
        fields += f'<span>{inline(label(spec, "marks"))} <span class="marksbox">&nbsp;/ {total:g}</span></span>'
    instr = ""
    if spec.get("instructions"):
        instr = '<div class="instructions"><ol>' + "".join(f"<li>{inline(i)}</li>" for i in spec["instructions"]) + "</ol></div>"
    out = [
        _head(spec, spec.get("title", "Worksheet")),
        f'<body class="learner band-{S.band(spec.get("grade", 6))}">',
        '<header class="sheet-head"><div class="title-row"><div>',
        f'<h1>{inline(spec.get("title"))}</h1>',
        f'<p class="subtitle">{inline(spec["subtitle"])}</p>' if spec.get("subtitle") else "",
        f'</div><div class="meta">{" · ".join(html.escape(str(m)) for m in meta if m)}</div></div>',
        f'<div class="fields">{fields}</div>{instr}</header>',
    ]
    number = 0
    for si, sec in enumerate(spec["sections"]):
        items = [by_id[i] for i in sec.get("items") or [] if i in by_id]
        if not items:
            continue
        if spec.get("numbering") == "per_section":
            number = 0
        cols = int(sec.get("columns", 1) or 1)
        head = ""
        if sec.get("title") or len(spec["sections"]) > 1:
            head = f'<h2><span class="sec-letter">{_section_letter(si)}</span>{inline(sec.get("title"))}</h2>'
        sinstr = f'<p class="sec-instr">{inline(sec["instructions"])}</p>' if sec.get("instructions") else ""
        sec_head = f'<div class="sec-head">{head}{sinstr}</div>' if (head or sinstr) else ""
        note = ""
        if sec.get("note"):
            n = sec["note"] if isinstance(sec["note"], dict) else {"text": sec["note"]}
            title = f'<div class="sec-note-title">{inline(n.get("title", "Example"))}</div>' if n.get("title") != "" else ""
            note = f'<div class="sec-note">{title}{inline(n.get("text"))}</div>'
        cls = "ws-section page-break" if sec.get("page_break_before") else "ws-section"
        out.append(f'<section class="{cls}">{sec_head}{note}<div class="items cols-{cols}">')
        for it in items:
            number += 1
            out.append(_item_html(spec, it, number, base_dir))
        out.append("</div></section>")
    out.append(
        f'<footer class="sheet-foot"><span>{html.escape(str(spec.get("worksheet_id", "")))}</span>'
        f'<span>{inline(spec.get("title"))}</span><span>{inline(label(spec, "learner"))}</span></footer></body></html>'
    )
    return "".join(out)


# ------------------------------------------------------------------ answer key
def _probe_summary(item: dict) -> str:
    bits = []
    for o in item.get("options") or []:
        if isinstance(o, dict) and o.get("probes"):
            bits.append(f"({o.get('id')}) → {o['probes']}")
    for e in item.get("error_notes") or []:
        if isinstance(e, dict) and e.get("probes") and not any(e["probes"] in b for b in bits):
            bits.append(e["probes"])
    return "; ".join(bits)


_DEMAND_WORDS = {
    "support": "help on the page",
    "interference": "other tasks in between",
    "similarity": "how alike the wrong choices are",
    "response": "what they have to produce",
    "variation": "how much the look changes",
    "transfer": "how far from the lesson",
}


_LEVEL_WORDS = {
    "learning_outcome": ("Learning outcome", "the curriculum's own statement. No single question confirms it"),
    "competency": ("Competency", "several skills brought together, with the learner choosing what to use"),
    "skill": ("Skill", "one performance over one range of examples. This is what a question is evidence for"),
    "subskill": ("Subskill", "a smaller performance the skill above leans on"),
}
_RESPONSE_WORDS = {
    "point": "points at it", "choice": "picks from given options", "name": "names or writes it",
    "produce": "works it out", "construct": "makes or draws it", "explain": "explains it",
}
_KNOWLEDGE_WORDS = {
    "concept": "concept", "fact": "fact", "principle": "principle",
    "procedure": "procedure", "representation": "representation",
}


def _objectives_block(spec: dict, inline) -> str:
    """The two structures, on the key.

    A teacher reading a mark needs to know what it is evidence for. A question can confirm a
    skill; it cannot confirm a competency or a curriculum outcome, and printing them all as one
    flat list of "objectives" is what hides that.
    """
    objs = [o for o in spec["objectives"] if isinstance(o, dict)]
    names = S.preskill_targets(spec)
    if not S.declares_levels(spec):
        return "<li><b>Objectives:</b><ul>" + "".join(
            f"<li><b>{html.escape(str(o.get('id')))}</b> {inline(o.get('text'))}"
            + (f" <span class=\"small\">({', '.join(o.get('skill_codes'))})</span>" if o.get("skill_codes") else "")
            + "</li>" for o in objs) + "</ul></li>"

    rows = []
    for level in S.OBJECTIVE_LEVELS:
        here = [o for o in objs if S.objective_level(o) == level]
        if not here:
            continue
        word, gloss = _LEVEL_WORDS[level]
        rows.append(f'<li><b>{word}</b> <span class="small">— {gloss}</span><ul>')
        for o in here:
            bits = []
            if o.get("response") in _RESPONSE_WORDS:
                bits.append(_RESPONSE_WORDS[o["response"]])
            if o.get("range"):
                bits.append("across " + markup.plain(str(o["range"])))
            if o.get("requires"):
                bits.append("brings together " + ", ".join(map(str, o["requires"])))
            if o.get("preskills"):
                bits.append("leans on " + ", ".join(
                    f"{p} ({markup.plain(names[p])[:40]})" if p in names else str(p) for p in o["preskills"]))
            if o.get("source"):
                bits.append("from " + markup.plain(str(o["source"])))
            if o.get("skill_codes"):
                bits.append(", ".join(o["skill_codes"]))
            tail = f' <span class="small">({inline(" · ".join(bits))})</span>' if bits else ""
            rows.append(f"<li><b>{html.escape(str(o.get('id')))}</b> {inline(o.get('text'))}{tail}</li>")
        rows.append("</ul></li>")
    return "<li><b>What a mark here is evidence for:</b><ul>" + "".join(rows) + "</ul></li>"


def _knowledge_block(spec: dict, inline) -> str:
    """The ideas the sheet's questions are about, with where each one stops.

    A concept is not its word and not its definition: it is what stays the same across every
    example of it. A teacher who knows the boundary can tell a learner who has the idea from
    one who has learnt the particular pictures on this page.
    """
    know = [k for k in spec.get("knowledge") or [] if isinstance(k, dict)]
    if not know:
        return ""
    out = ['<div class="keyblock"><h3>The ideas behind this sheet</h3>'
           '<p class="small">What each idea means, which examples fall inside it, and which near misses fall outside. '
           'A learner who gets the questions right but cannot place a near miss has learnt these pictures, not the idea.</p>'
           '<table class="ws-table key-table"><thead><tr><th>Idea</th><th>What it means</th>'
           '<th>Inside it</th><th>Near misses that are outside</th><th>Does not matter</th></tr></thead><tbody>']
    for k in know:
        kind = _KNOWLEDGE_WORDS.get(k.get("type"), str(k.get("type") or ""))
        if k.get("type") == "concept" and k.get("concept_kind"):
            kind += f", {k['concept_kind']}"
        label = markup.plain(str(k.get("label") or k.get("id")))
        name = f'<b>{inline(label)}</b><br><span class="small">{html.escape(kind)}</span>'
        cells = []
        for field in ("positive_range", "near_nonexamples", "irrelevant_variation"):
            vals = [str(v) for v in k.get(field) or []]
            cells.append(inline("; ".join(vals)) if vals else '<span class="small">—</span>')
        out.append(f"<tr><td>{name}</td><td>{inline(k.get('meaning') or '')}</td>"
                   f"<td>{cells[0]}</td><td>{cells[1]}</td><td class=\"small\">{cells[2]}</td></tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


_VISUAL_ROLE_WORDS = {
    "example": "shows an instance",
    "minimum_difference": "differs from its neighbour in one thing",
    "sameness_variation": "changes what does not matter",
    "prompt": "makes the deciding feature easier to see, and comes off later",
    "representation": "a model the learner must already know how to read",
    "fact_system": "a display of related facts",
    "response_surface": "where the learner acts",
    "decorative": "no instructional job",
}
_MC_KIND_WORDS = {
    "misrule": "a wrong rule: what decides the answer has been learnt wrongly",
    "stipulation": "a right rule held too narrowly: correct, but not known to reach this far",
    "false_operation": "the wrong operation: a routine is being carried out instead of the decision",
}


_PHASE_WORDS = {
    "establish": "establishes it — the first controlled meeting with the new thing",
    "expand": "expands it — the same thing with the help gone or the range wider",
    "integrate": "integrates it — used among other tasks, or away from the lesson",
}
_TARGET_KIND_WORDS = {
    "discrimination": "a new thing to tell apart",
    "relationship": "a new relationship",
    "operation": "a new operation",
    "label": "a new name for something already understood",
    "response": "a new way of answering",
    "conditional": "a new rule for a special case",
}


def _units_block(spec: dict, inline, by_sec: dict) -> str:
    """What this sheet is actually doing, target by target.

    A worksheet is a delivery format, not a unit of instruction. One sheet may carry the first
    controlled meeting with one target, practice of a second, and transfer of a third; a teacher
    who cannot see which is which will reteach the wrong one when a column of marks goes wrong.
    """
    units = [u for u in spec.get("instructional_units") or [] if isinstance(u, dict)]
    if not units:
        return ""
    out = ['<div class="keyblock"><h3>What this sheet teaches, and what it only practises</h3>'
           '<p class="small">Each row is one new thing. A sheet does not establish a new idea on its own — that '
           'happens in the lesson — so the phase says what this page is doing with each one. When a column of marks '
           'goes wrong, reteach the target, not the page.</p>'
           '<table class="ws-table key-table"><thead><tr><th>The one new thing</th><th>What kind</th>'
           '<th>What this sheet does with it</th><th>Builds towards</th><th>Checked unhelped by</th></tr></thead><tbody>']
    for u in units:
        phases = u.get("phases") or u.get("phase") or []
        if isinstance(phases, str):
            phases = [phases]
        does = "<br>".join(_PHASE_WORDS.get(p, str(p)) for p in phases) or '<span class="small">not stated</span>'
        where = [f"{_section_letter(by_sec[s][0])}" for s in u.get("sections") or [] if s in by_sec]
        if where:
            does += f' <span class="small">(section{"s" if len(where) > 1 else ""} {", ".join(where)})</span>'
        kind = _TARGET_KIND_WORDS.get(u.get("target_kind"), str(u.get("target_kind") or ""))
        tests = ", ".join(map(str, u.get("test_items") or [])) or '<span class="small">nothing unhelped</span>'
        target = f"<b>{inline(u.get('target') or u.get('id'))}</b>"
        if u.get("new_relation"):
            target += f'<br><span class="small">{inline(u["new_relation"])}</span>'
        out.append(f"<tr><td>{target}</td><td class=\"small\">{inline(kind)}</td><td>{does}</td>"
                   f"<td class=\"small\">{inline(', '.join(map(str, u.get('establishes') or [])))}</td>"
                   f"<td class=\"small\">{inline(tests) if not tests.startswith('<') else tests}</td></tr>")
        if u.get("note"):
            out.append(f'<tr><td colspan="5" class="small">{inline(u["note"])}</td></tr>')
    out.append("</tbody></table></div>")
    return "".join(out)


def _evidence_block(spec: dict, inline) -> str:
    """What a clean set of marks here would, and would not, show.

    Learning is a change in what the learner can do that reaches past the taught example, so a
    sheet gives evidence of acquisition and — where its items are genuinely new — generalisation.
    It gives none at all about retention, and a key that does not say so invites the reading that
    a full-marks sheet means the thing is learnt. Assembled from what the spec already holds:
    prior state from the preskills, the change from each target, evidence from the unprompted
    items, the range from the skill, and the support from the sheet's own stages.
    """
    units = [u for u in spec.get("instructional_units") or [] if isinstance(u, dict) and u.get("target")]
    if not units:
        return ""
    by_obj = {o["id"]: o for o in spec.get("objectives") or [] if isinstance(o, dict) and o.get("id")}
    rows = []
    for u in units:
        tests = [str(t) for t in u.get("test_items") or []]
        if not tests:
            continue
        ranges = [str(by_obj[o].get("range")) for o in u.get("establishes") or []
                  if o in by_obj and by_obj[o].get("range")]
        names = S.preskill_targets(spec)
        pre = [markup.plain(names.get(str(p), str(p))) for p in u.get("preskills") or []]
        rows.append(
            f"<li><b>{inline(u['target'])}</b><br>"
            + f'<span class="small">Full marks on {inline(", ".join(tests))} would show this working '
            + (f"across {inline('; '.join(ranges))}" if ranges else "on the items shown")
            + (f", for a learner who could already {inline('; '.join(pre).lower())}" if pre else "")
            + ". It would not show that the learner still has it next week, or that it reaches "
            + "beyond that range.</span></li>")
    if not rows:
        return ""
    return ('<div class="keyblock small-block"><h3>What a clean set of marks here would show</h3>'
            '<ul class="note-list">' + "".join(rows) + "</ul>"
            '<p class="small">A finished sheet is a record of responses. Learning is the change behind them, and it '
            'is claimed only where the items were new to the learner and the help was off.</p></div>')


def _difficulty_block(spec: dict, by_sec: dict) -> str:
    """Teacher-facing: what makes each part harder, what is propping the learner up,
    when it comes off, and what to check first when they fail. Key only, never printed
    on the learner sheet."""
    plan = spec.get("difficulty_plan") or {}
    stages = [s for s in (plan.get("stages") or []) if isinstance(s, dict) and s.get("stage")]
    scaffolds = [s for s in (plan.get("scaffolds") or []) if isinstance(s, dict)]
    fails = [f for f in (plan.get("if_they_fail") or []) if isinstance(f, dict)]
    if not (stages or scaffolds):
        return ""
    out = ['<div class="keyblock"><h3>How the sheet gets harder</h3>'
           '<p class="small">The same question is easy or hard depending on what is around it and how much help is on the page. '
           'Each part below changes one of those things on purpose, so that a wrong answer tells you which one the learner could not carry.</p>']
    if stages:
        out.append('<table class="ws-table key-table"><thead><tr><th>Part</th><th>What it is for</th><th>What makes it harder here</th></tr></thead><tbody>')
        prev = None
        for st in stages:
            idx, sec = by_sec.get(st.get("section"), (None, {}))
            name = (f"{_section_letter(idx)} " if idx is not None else "") + str(sec.get("title") or st.get("section") or "")
            purpose = S.STAGE_PURPOSE.get(st["stage"], "")
            purpose = purpose.split(":", 1)[1].strip() if ":" in purpose else purpose
            demands = st.get("demands") or {}
            if prev is None:
                moved = "the starting point"
            else:
                axes = S.harder_axes(prev, demands)
                moved = ", ".join(_DEMAND_WORDS.get(a, a) for a in axes) if axes else "nothing new; more practice at the same level"
            # Only the demands that are actually doing something. Index 0 on every scale is
            # the absent case (no help, no interference, no transfer), and printing all six
            # on every row buries the one that changed, which is the column a teacher acts on.
            detail = "; ".join(
                f"{_DEMAND_WORDS.get(k, k)}: {v}"
                for k, v in demands.items()
                if S.demand_rank(k, v) not in (None, 0)
            )
            detail_html = f'<br><span class="small">{html.escape(detail)}</span>' if detail else ""
            out.append(
                f'<tr><td><b>{html.escape(st["stage"])}</b> {inline(name)}</td>'
                f'<td>{html.escape(purpose)}</td>'
                f'<td>{html.escape(moved)}{detail_html}</td></tr>'
            )
            prev = demands
        out.append("</tbody></table>")
    if scaffolds:
        out.append('<p class="small"><b>Help on the page.</b> Retained help is part of the permitted task. Success with it does not establish unaided performance. Temporary help needs a withdrawal check.</p>')
        out.append('<table class="ws-table key-table"><thead><tr><th>Help</th><th>On</th><th>What the learner should be looking at</th><th>Comes off at</th><th>Checked without it at</th></tr></thead><tbody>')
        for sc in scaffolds:
            out.append(
                f'<tr><td>{inline(sc.get("what_it_supports") or sc.get("kind") or "")}'
                f'<br><span class="small">{html.escape(str(sc.get("kind", "")))}: {inline(sc.get("mechanism") or "")}</span></td>'
                f'<td class="small">{html.escape(", ".join(map(str, sc.get("on_items") or [])))}</td>'
                f'<td>{inline(sc.get("relevant_feature") or "")}'
                + (f'<br><span class="small">Watch for: {inline(sc["misrule_risk"])}</span>' if sc.get("misrule_risk") else "")
                + f'</td><td class="ans">{html.escape(str(sc.get("fades_at") or "never"))}</td>'
                f'<td class="ans">{html.escape(str(sc.get("unprompted_test") or "not checked"))}</td></tr>')
        out.append("</tbody></table>")
    if fails:
        out.append('<p class="small"><b>If they fail a part, find out which demand did it before you reteach.</b> Going back to easier questions is not a diagnosis.</p><ul class="note-list">')
        for f in fails:
            out.append(f"<li><b>{html.escape(str(f.get('at', '')))}</b>: {inline(f.get('check') or '')}"
                       + (f" <i>Then:</i> {inline(f['then'])}" if f.get("then") else "") + "</li>")
        out.append("</ul>")
    out.append("</div>")
    return "".join(out)


def render_key(spec: dict, base_dir: Path | None = None, validation: dict | None = None, build: dict | None = None) -> str:
    spec = S.normalise(spec)
    by_id = S.items_by_id(spec)
    title = f"Answer key and teacher notes: {spec.get('title', '')}"
    out = [_head(spec, title), '<body class="key">']
    out.append(
        f'<header class="sheet-head"><div class="title-row"><div><h1>Answer key and teacher notes</h1>'
        f'<p class="subtitle">{inline(spec.get("title"))}{(" · " + inline(spec["subtitle"])) if spec.get("subtitle") else ""}</p></div>'
        f'<div class="meta">{inline(label(spec, "grade", n=spec.get("grade")))} · {html.escape(spec.get("subject", ""))} · {html.escape(str(spec.get("purpose", "")).replace("_", " "))}</div></div></header>'
    )
    out.append('<div class="key-banner">Teacher copy. Keep it away from learners during independent work. Record first attempts before helping.</div>')

    # Before you use this sheet
    out.append('<div class="keyblock"><h3>Before you use this sheet</h3><ul class="note-list">')
    if spec.get("preparation"):
        out.append(f"<li><b>What comes before it:</b> {inline(spec['preparation'])}</li>")
    else:
        out.append("<li><b>What comes before it:</b> not recorded. A worksheet alone does not teach a new discrimination; note the teaching that precedes it.</li>")
    if spec.get("time_minutes"):
        out.append(f"<li><b>Time:</b> {spec['time_minutes']} minutes planned; house estimate {S.estimate_minutes(spec)} minutes of learner work.</li>")
    if spec.get("objectives"):
        out.append(_objectives_block(spec, inline))
    cur = spec.get("curriculum") or {}
    if cur:
        status = cur.get("alignment_status", "unverified")
        loc = ", ".join(str(cur[k]) for k in ("board", "book", "chapter", "section", "pages") if cur.get(k))
        flag = "verified by the author against the textbook" if status == "verified_by_user" else "<b>NOT verified</b> against the textbook; confirm chapter and pages before release"
        out.append(f"<li><b>Curriculum:</b> {inline(loc)} — {flag}." + (f" {inline(cur['note'])}" if cur.get("note") else "") + "</li>")
    else:
        out.append("<li><b>Curriculum:</b> no curriculum record; alignment is unverified.</li>")
    if spec.get("sources"):
        out.append("<li><b>Sources:</b> " + "; ".join(
            f"<b>{html.escape(str(s.get('id')))}</b> {inline(s.get('title'))}" + (f" ({inline(s.get('locator'))})" if s.get("locator") else "")
            for s in spec["sources"] if isinstance(s, dict)) + "</li>")
    # A preskill is a subskill the sheet leans on. It is declared once: as a subskill-level
    # objective when an item here gates it, or in `preskills[]` when it is assumed. Both belong in
    # the same list, or a teacher reads two lists and wonders which one is complete.
    rows = []
    gated_by = {}
    for it in spec["items"]:
        for oid in it.get("objective_ids") or []:
            gated_by.setdefault(oid, []).append(str(it.get("id")))
    for o in spec["objectives"]:
        if isinstance(o, dict) and S.objective_level(o) == "subskill":
            rows.append(f"<li><b>{html.escape(str(o.get('id')))}</b> {inline(o.get('text'))}"
                        + (f" <span class=\"small\">(taught: {inline(o['taught'])})</span>" if o.get("taught") else "")
                        + (f" — checked by <b>{html.escape(', '.join(gated_by[o['id']]))}</b>" if gated_by.get(o.get("id"))
                           else " — <b>not checked</b> on this sheet; a wrong answer may be this, not the objective")
                        + "</li>")
    for p in spec.get("preskills") or []:
        if isinstance(p, dict) and p.get("text"):
            rows.append(f"<li><b>{html.escape(str(p.get('id', '')))}</b> {inline(p['text'])}"
                        + (f" <span class=\"small\">(taught: {inline(p['taught'])})</span>" if p.get("taught") else "")
                        + (f" — checked by <b>{html.escape(str(p['gate_item']))}</b>" if p.get("gate_item")
                           else " — <b>not checked</b> on this sheet; a wrong answer may be this, not the objective")
                        + "</li>")
    if rows:
        out.append("<li><b>This sheet assumes learners can already:</b><ul>" + "".join(rows) + "</ul></li>")
    out.append("</ul></div>")

    out.append(conditional.teacher_block(spec))
    out.append(_knowledge_block(spec, inline))
    know_label = {k["id"]: markup.plain(str(k.get("label") or k["id"]))
                  for k in spec.get("knowledge") or [] if isinstance(k, dict) and k.get("id")}

    # Example logic: what the items hold constant, what they vary, which neighbours differ in one feature
    by_sec = {s.get("id"): (i, s) for i, s in enumerate(spec["sections"]) if isinstance(s, dict)}
    sets = [es for es in spec.get("example_sets") or [] if isinstance(es, dict) and es.get("section")]
    if sets:
        out.append('<div class="keyblock"><h3>The communication: how the examples are built</h3>'
                   '<p class="small">What a section teaches is not its wording but its whole set of examples: what is held the same, what is made to vary, and which neighbours differ in exactly one feature. '
                   'Held things say &ldquo;nothing else moved&rdquo;; varied things say &ldquo;this does not matter&rdquo;; a one-feature pair says &ldquo;this is what matters&rdquo;. '
                   'If learners get the first of a pair right and the second wrong, investigate that feature alongside other explanations; the pair alone does not establish a diagnosis.</p>'
                   '<table class="ws-table key-table"><thead><tr><th>Section</th><th>Stays the same</th><th>Changes</th><th>Side-by-side pairs, and the wrong rule each one catches</th></tr></thead><tbody>')
        mc_text = {m["id"]: markup.plain(str(m.get("rule") or m.get("text") or "")) for m in spec.get("misconceptions") or [] if isinstance(m, dict) and m.get("id")}
        for es in sets:
            idx, sec = by_sec.get(es["section"], (None, {}))
            name = (f"{_section_letter(idx)} " if idx is not None else "") + str(sec.get("title") or es["section"])
            pairs = []
            for c in es.get("contrasts") or []:
                if isinstance(c, dict) and c.get("items"):
                    line = f"<b>{html.escape(' · '.join(map(str, c['items'])))}</b>"
                    if c.get("differs_in"):
                        line += f" differ in {inline(c['differs_in'])}"
                    if c.get("rules_out"):
                        line += f" → catches <b>{inline(str(c['rules_out']))}</b>"
                    pairs.append(line)
            if es.get("new_instances"):
                pairs.append(f"<span class=\"small\">{inline(es['new_instances'])}</span>")
            head = inline(name)
            if es.get("intended_generalisation"):
                head += f'<br><span class="small"><i>Meant to be inferred:</i> {inline(es["intended_generalisation"])}</span>'
            if es.get("wording"):
                head += f'<br><span class="small"><i>Words held:</i> &ldquo;{inline(es["wording"])}&rdquo;</span>'
            rules = [str(r) for r in es.get("rules_out") or []]
            if rules:
                shown = [f"{r} ({mc_text[r][:50]}…)" if r in mc_text and len(mc_text[r]) > 50 else (f"{r} ({mc_text[r]})" if r in mc_text else r) for r in rules]
                pairs.append('<span class="small"><i>Must rule out:</i> ' + inline("; ".join(shown)) + "</span>")
            out.append(f"<tr><td>{head}</td><td>{inline(es.get('holds') or '')}</td><td>{inline(es.get('varies') or '')}</td><td>{'<br>'.join(pairs) or '<span class=\"small\">none: massed practice of one case</span>'}</td></tr>")
        out.append("</tbody></table></div>")

    out.append(_units_block(spec, inline, by_sec))
    out.append(_evidence_block(spec, inline))
    out.append(_difficulty_block(spec, by_sec))

    # Answers per section
    number = 0
    for si, sec in enumerate(spec["sections"]):
        items = [by_id[i] for i in sec.get("items") or [] if i in by_id]
        if not items:
            continue
        if spec.get("numbering") == "per_section":
            number = 0
        out.append(f'<div class="keyblock"><h3><span class="sec-letter">{_section_letter(si)}</span>{inline(sec.get("title") or "Answers")}</h3>')
        any_accept = any(it.get("accept") for it in items)
        acc_head = "<th>Also accept</th>" if any_accept else ""
        out.append(f'<table class="ws-table key-table"><thead><tr><th>Q</th><th>Answer</th>{acc_head}<th>Why / what to look for</th><th>Probes</th></tr></thead><tbody>')
        for it in items:
            number += 1
            ans = S.answer_display(it)
            acc = f'<td>{inline(", ".join(str(a) for a in it.get("accept") or []))}</td>' if any_accept else ""
            why = inline(it.get("key_note") or "")
            if it.get("rubric"):
                why += ("<br>" if why else "") + "<i>Rubric:</i> " + inline(it["rubric"])
            leans = [know_label[c] for c in it.get("uses_concepts") or [] if c in know_label]
            if leans:
                why += ("<br>" if why else "") + '<span class="small"><i>Leans on:</i> ' + inline("; ".join(leans)) + "</span>"
            for fid in it.get("figure_ids") or []:
                fig = (spec.get("figures") or {}).get(fid) or {}
                if fig.get("role"):
                    job = _VISUAL_ROLE_WORDS.get(fig["role"], str(fig["role"]))
                    line = f"<i>Figure {html.escape(str(fid))}:</i> {html.escape(job)}"
                    if fig.get("perceives"):
                        line += f" — lets the learner see {inline(fig['perceives'])}"
                    why += ("<br>" if why else "") + f'<span class="small">{line}</span>'
            qid = html.escape(str(it.get("id")))
            label_cell = f"{number}" if qid.lower() in (f"q{number}", str(number)) else f'{number}<br><span class="small">{qid}</span>'
            out.append(
                f'<tr><td>{label_cell}</td><td class="ans">{inline(ans)}</td>{acc}'
                f'<td>{why}</td><td class="small">{inline(_probe_summary(it))}</td></tr>'
            )
        out.append("</tbody></table>")
        notes = [(it, e) for it in items for e in it.get("error_notes") or [] if isinstance(e, dict)]
        if notes:
            out.append('<p class="small"><b>If you see this:</b></p><ul class="note-list small">')
            for it, e in notes:
                out.append(
                    f"<li><b>{html.escape(str(it.get('id')))}</b>: {inline(e.get('looks_like', ''))}"
                    + (f" → likely {inline(e.get('means'))}" if e.get("means") else "")
                    + (f" [{html.escape(str(e['probes']))}]" if e.get("probes") else "")
                    + (f". <i>Do:</i> {inline(e.get('respond'))}" if e.get("respond") else "")
                    + "</li>"
                )
            out.append("</ul>")
        out.append("</div>")

    # Misconceptions and tally
    mcs = [m for m in spec.get("misconceptions") or [] if isinstance(m, dict)]
    if mcs:
        probing: dict[str, list[str]] = {m["id"]: [] for m in mcs}
        for it in spec["items"]:
            for o in it.get("options") or []:
                if isinstance(o, dict) and o.get("probes") in probing:
                    probing[o["probes"]].append(f"{it['id']}({o.get('id')})")
            for e in it.get("error_notes") or []:
                if isinstance(e, dict) and e.get("probes") in probing and it["id"] not in " ".join(probing[e["probes"]]):
                    probing[e["probes"]].append(it["id"])
        out.append('<div class="keyblock"><h3>Misconceptions this sheet can reveal</h3><table class="ws-table key-table"><thead><tr><th>Id</th><th>What the learner may believe</th><th>Where it shows</th><th>What to do</th></tr></thead><tbody>')
        for m in mcs:
            belief = inline(m.get("rule") or m.get("text"))
            if m.get("rule") and m.get("text") and markup.plain(m["rule"]) != markup.plain(m["text"]):
                belief += f'<br><span class="small">{inline(m["text"])}</span>'
            kind = _MC_KIND_WORDS.get(m.get("kind"))
            if kind:
                belief += f'<br><span class="small"><i>{html.escape(kind)}</i></span>'
            where = inline(", ".join(probing[m["id"]]) or "not probed on this sheet")
            preds = [p for p in m.get("predicts") or [] if isinstance(p, dict)]
            if preds:
                where += ('<br><span class="small"><i>predicts:</i> '
                          + inline("; ".join(f"{p.get('item')} → {p.get('answer')}" for p in preds)) + "</span>")
            if len(probing[m["id"]]) < 2:
                where += ('<br><span class="small"><b>one item only</b>: a single wrong answer here is not yet a '
                          'pattern, so treat it as something to watch, not as a diagnosis</span>')
            todo = inline(m.get("respond") or "")
            alts = [str(a) for a in m.get("competing_hypotheses") or []]
            if alts:
                todo += ('<br><span class="small"><i>Before concluding this, rule out:</i> ' + inline("; ".join(alts))
                         + "</span>")
            if m.get("scope_observed"):
                todo += f'<br><span class="small"><i>Seen over:</i> {inline(m["scope_observed"])}'
                if m.get("scope_not_tested"):
                    todo += f'. <i>Not tested:</i> {inline(m["scope_not_tested"])}'
                todo += "</span>"
            if m.get("induced_by"):
                todo += ('<br><span class="small"><i>May be caused by the teaching, not the learner:</i> '
                         + inline(m["induced_by"]) + "</span>")
            status = m.get("status")
            sid = html.escape(m["id"])
            if status:
                sid += f'<br><span class="small">{html.escape(status)}</span>'
            out.append(f"<tr><td>{sid}</td><td>{belief}</td><td class=\"small\">{where}</td><td>{todo}</td></tr>")
        out.append("</tbody></table>"
                   '<p class="small">A wrong answer is an observation, not a diagnosis. It counts as evidence of a '
                   'rule only when the same rule predicted the learner&rsquo;s answer on more than one item; one '
                   'wrong answer is equally consistent with a slip, a missing preskill, and several of the rules '
                   'listed above.</p></div>')
        out.append('<div class="keyblock small-block"><h3>Class tally (one stroke per learner who shows the error)</h3><table class="ws-table tally"><thead><tr><th class="rowhead">Misconception</th><th>Tally</th><th>Total</th><th class="rowhead">Learners to follow up</th></tr></thead><tbody>')
        for m in mcs:
            short = markup.plain(m.get("rule") or m.get("text") or "")
            if len(short) > 60:
                short = short[:57].rsplit(" ", 1)[0] + "…"
            out.append(f'<tr><th class="rowhead">{html.escape(m["id"])}: {inline(short)}</th><td style="min-width:45mm"></td><td></td><td style="min-width:45mm"></td></tr>')
        out.append("</tbody></table><p class=\"small\">Full wording of each misconception is in the table above.</p></div>")

    extras = spec.get("key_extras") or {}
    if extras.get("reteach"):
        out.append('<div class="keyblock small-block"><h3>If many learners miss the same thing</h3><ul class="note-list">')
        for r in extras["reteach"]:
            if isinstance(r, dict):
                out.append(f"<li><b>If</b> {inline(r.get('if'))} <b>then</b> {inline(r.get('then'))}</li>")
        out.append("</ul></div>")
    if extras.get("notes"):
        out.append(f'<div class="keyblock"><h3>Notes</h3><p>{inline(extras["notes"])}</p></div>')

    # Build record
    out.append('<div class="keyblock small-block"><h3>Build record</h3><ul class="note-list small">')
    out.append(f"<li><b>Worksheet id:</b> {html.escape(str(spec.get('worksheet_id')))} · <b>status:</b> {html.escape(str(spec['provenance'].get('status')))}"
               + (f" · <b>author:</b> {inline(spec['provenance'].get('author'))}" if spec["provenance"].get("author") else "") + "</li>")
    if build:
        out.append(f"<li><b>Generated:</b> {html.escape(build.get('generated_at', ''))} · <b>spec sha256:</b> {html.escape(build.get('spec_sha256', '')[:16])}…</li>")
    if validation:
        c = validation.get("counts", {})
        codes = sorted({f["code"] for f in validation.get("findings", []) if f["severity"] in ("WARN", "JUSTIFIED")})
        out.append(f"<li><b>Automatic checks:</b> {c.get('ERROR', 0)} errors, {c.get('WARN', 0)} open warnings, {c.get('JUSTIFIED', 0)} justified" + (f" ({', '.join(codes)})" if codes else "") + ".</li>")
    out.append("<li><b>Not checked by this build:</b><ul>" + "".join(f"<li>{html.escape(n)}</li>" for n in NOT_CHECKED) + "</ul></li>")
    out.append("</ul></div>")
    out.append(f'<footer class="sheet-foot"><span>{html.escape(str(spec.get("worksheet_id", "")))}</span><span>{inline(spec.get("title"))}</span><span>{inline(label(spec, "key"))}</span></footer></body></html>')
    return "".join(out)


# ------------------------------------------------------------------ leak scan
_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}
# Page furniture, not content: question numbers and mark counts collide with numeric
# answers ("15" is both an answer and a question number), and the header fields and
# footer repeat the title. Excluding them keeps the scan's signal high.
_CHROME_CLASSES = {"qnum", "marks", "sheet-foot", "fields", "meta"}


class _Text(HTMLParser):
    def __init__(self, skip_tags: set[str], skip_classes: set[str]):
        super().__init__(convert_charrefs=True)
        self.skip_tags, self.skip_classes = skip_tags, skip_classes
        self.parts: list[str] = []
        self.stack: list[bool] = []
        self.skipping = 0

    def handle_starttag(self, tag, attrs):
        classes = set((dict(attrs).get("class") or "").split())
        skip = tag in self.skip_tags or bool(classes & self.skip_classes)
        if tag not in _VOID:
            self.stack.append(skip)
        if skip:
            self.skipping += 1
        elif tag in _VOID:
            self.parts.append(" ")

    def handle_startendtag(self, tag, attrs):
        self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag in _VOID or not self.stack:
            return
        if self.stack.pop():
            self.skipping = max(0, self.skipping - 1)
        self.parts.append(" ")

    def handle_data(self, data):
        if not self.skipping:
            self.parts.append(data)

    def text(self) -> str:
        return re.sub(r"\s+", " ", "".join(self.parts)).strip().lower()


def _extract(doc: str, skip_tags: set[str], skip_classes: set[str]) -> str:
    p = _Text(skip_tags, skip_classes)
    p.feed(doc)
    p.close()
    return p.text()


def _visible_text(doc: str) -> str:
    """Everything a reader sees, minus stylesheets and scripts."""
    return _extract(doc, {"style", "script", "title"}, set())


def _scan_text(doc: str) -> str:
    """Learner-visible prose for the leak scan: no page furniture, no figure text.

    Figure text is excluded on purpose. A number line legitimately prints the value
    that is also the answer, so scanning SVG produces false alarms that would teach
    people to ignore the check. Figures are covered by looking at the rendered pages
    and by the answer-leak critic instead, and the build record says so.
    """
    return _extract(doc, {"style", "script", "title", "svg"}, _CHROME_CLASSES)


_ARTICLE = re.compile(r'<article class="item" data-id="([^"]+)">(.*?)</article>', re.S)


def _blocks(learner_html: str) -> tuple[dict[str, str], str, str]:
    """(text per item id, text outside every item, text of the whole sheet)."""
    per = {mid: _scan_text(body) for mid, body in _ARTICLE.findall(learner_html)}
    return per, _scan_text(_ARTICLE.sub(" ", learner_html)), _scan_text(learner_html)


def _present(needle: str, haystack: str) -> bool:
    return re.search(r"(?<![\w/])" + re.escape(needle) + r"(?![\w/])", haystack) is not None


def leak_scan(learner_html: str, spec: dict) -> list[str]:
    """Report key-only strings a learner could read instead of working the answer out.

    Scope matters more than the search. A **number** is only a give-away where it is
    attached to its own question, so numeric answers are looked for in that item's own
    block and in the shared instructions — otherwise every arithmetic sheet trips on
    another item's numbers and people learn to ignore the scan. A **phrase** carries its
    own meaning wherever it lands, so multi-word answers and note text are looked for
    across the whole sheet, which is where answers really do travel between items.
    """
    per_item, outside, whole = _blocks(learner_html)
    problems = []
    policy = spec.get("support_policy")
    if isinstance(policy, dict):
        for field in ("evidence_claim", "limits"):
            value = markup.plain(str(policy.get(field, ""))).lower()
            if len(value) >= 25 and value[:40] in whole:
                problems.append(f"support_policy: {field} is visible on the learner sheet")
    for it in S.normalise(spec)["items"]:
        t = it.get("type")
        own = per_item.get(it["id"], "")
        near = own + " " + outside
        for field, val in S.key_texts(it):
            p = markup.plain(val).lower()
            if field in ("answer", "accept"):
                if t in ("mcq", "true_false", "match", "order", "classify", "table_fill", "label_figure", "fill_blank"):
                    continue
                if len(p) < 2 or p in ("yes", "no", "true", "false"):
                    continue
                numeric = oracle.parse_value(p) is not None
                where, scope = (near, "next to its own question") if numeric else (whole, "on the learner sheet")
                if _present(p, where):
                    single = len(p.split()) == 1 and not numeric
                    sev = " (single word; justify if it is the term being defined)" if single else ""
                    problems.append(f"{it['id']}: {field} {val!r} is visible {scope}{sev}")
            else:
                if len(p) >= 25 and p[:40] in whole:
                    problems.append(f"{it['id']}: {field} text is visible on the learner sheet")
    return problems


# ------------------------------------------------------------------- PDF/PNG
def find_browser() -> str | None:
    env = os.environ.get("WORKSHEET_BROWSER")
    if env and Path(env).exists():
        return env
    names = ["chrome", "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "msedge", "microsoft-edge"]
    for n in names:
        p = shutil.which(n)
        if p:
            return p
    fixed = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expandvars(r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
    ]
    for p in fixed:
        if p and Path(p).exists():
            return p
    return None


def _run_browser(browser: str, make_args, url: str, target: Path, timeout: int = 120) -> tuple[bool, str]:
    """`make_args(target)` builds the browser flags. `target` is always absolute: the
    browser runs with its own working directory, so a relative output path lands
    somewhere else and the file silently never appears where the caller expects it."""
    profile = tempfile.mkdtemp(prefix="wsf_")
    name = Path(browser).name
    try:
        last = ""
        for headless in ("--headless=new", "--headless"):
            cmd = [browser, headless, "--disable-gpu", "--no-first-run", "--disable-extensions", "--hide-scrollbars",
                   f"--user-data-dir={profile}", *make_args(target), url]
            try:
                proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
                last = (proc.stderr or "").strip()[-400:]
            except subprocess.TimeoutExpired:
                last = f"{name} timed out after {timeout}s"
                continue
            if target.exists() and target.stat().st_size > 0:
                return True, f"written by {name}"
        hint = " Close any running Edge window, or install Chrome." if "edge" in name.lower() else ""
        return False, f"{name} ran but wrote no file.{hint} {last}".strip()
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def _prepare(path) -> Path:
    path = Path(path).resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        path.unlink()
    return path


def html_to_pdf(html_path: Path, pdf_path: Path, browser: str | None = None) -> tuple[bool, str]:
    browser = browser or find_browser()
    if not browser:
        return False, "no Chrome or Edge found; open the HTML in a browser and print to PDF (A4, default margins)"
    target = _prepare(pdf_path)
    return _run_browser(browser, lambda p: ["--no-pdf-header-footer", f"--print-to-pdf={p}"],
                        Path(html_path).resolve().as_uri(), target)


def html_to_png(html_path: Path, png_path: Path, width: int = 900, height: int = 1273, browser: str | None = None) -> tuple[bool, str]:
    browser = browser or find_browser()
    if not browser:
        return False, "no Chrome or Edge found"
    target = _prepare(png_path)
    return _run_browser(browser, lambda p: [f"--window-size={width},{height}", f"--screenshot={p}"],
                        Path(html_path).resolve().as_uri(), target)


def pdf_pages_to_png(pdf_path: Path, out_dir: Path, zoom: float = 1.4) -> tuple[bool, str, list[Path]]:
    """Rasterise every PDF page for visual review. Uses PyMuPDF when installed; otherwise says how to look instead."""
    try:
        import pymupdf  # type: ignore
    except ImportError:
        try:
            import fitz as pymupdf  # type: ignore
        except ImportError:
            return False, "PyMuPDF not installed (pip install pymupdf); open the PDF in a viewer and check every page instead", []
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    files = []
    with pymupdf.open(str(pdf_path)) as doc:
        stem = Path(pdf_path).stem
        for i, page in enumerate(doc, 1):
            pix = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
            p = out_dir / f"{stem}_p{i}.png"
            pix.save(str(p))
            files.append(p)
    return True, f"{len(files)} page(s)", files


def contact_sheet(page_pngs: list[Path], out_png: Path, cols: int = 3, thumb_px: int = 480) -> tuple[bool, str]:
    """Tile page images into one PNG (via a data-URI HTML page and a headless screenshot)."""
    if not page_pngs:
        return False, "no pages"
    rows = math.ceil(len(page_pngs) / cols)
    imgs = []
    for p in page_pngs:
        data = base64.b64encode(Path(p).read_bytes()).decode("ascii")
        imgs.append(f'<figure><img src="data:image/png;base64,{data}" style="width:{thumb_px}px"><figcaption>{html.escape(Path(p).name)}</figcaption></figure>')
    doc = (
        '<!doctype html><meta charset="utf-8"><style>body{margin:0;padding:12px;background:#e9edf0;font-family:Arial;font-size:12px}'
        f'.g{{display:grid;grid-template-columns:repeat({cols},{thumb_px}px);gap:12px}}figure{{margin:0;background:white;box-shadow:0 0 4px #aab}}'
        'figcaption{text-align:center;padding:3px;color:#456}</style>' + f'<div class="g">{"".join(imgs)}</div>'
    )
    tmp = Path(out_png).with_suffix(".sheet.html")
    tmp.write_text(doc, encoding="utf-8")
    thumb_h = int(thumb_px * 1.414) + 30
    ok, msg = html_to_png(tmp, Path(out_png), width=cols * (thumb_px + 12) + 24, height=rows * (thumb_h + 12) + 24)
    try:
        tmp.unlink()
    except OSError:
        pass
    return ok, msg


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).replace(microsecond=0).isoformat()


def environment() -> dict:
    return {"python": platform.python_version(), "platform": platform.platform(), "browser": find_browser()}
