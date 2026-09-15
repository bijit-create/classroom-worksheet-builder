"""Validation rules for a worksheet spec.

Severity contract
  ERROR   blocks rendering: a wrong key, a leaked answer, a broken reference.
  WARN    must be resolved or justified in spec["justifications"] before release.
  INFO    context for the reviewer; never blocks.

A justified WARN is reported as JUSTIFIED so the reviewer can still see it.
Numerical limits are house policy for a prototype, not universal rules.
"""
from __future__ import annotations

import re
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

from . import conditional, figures, markup, oracle, spec as S

IMPERATIVES = {
    "look", "write", "draw", "circle", "tick", "colour", "color", "shade", "find", "count", "match",
    "fill", "show", "name", "measure", "compare", "choose", "underline", "cut", "join", "add", "subtract",
    "solve", "explain", "complete", "read", "say", "point", "label", "mark", "sort", "order", "arrange",
    "list", "describe", "calculate", "estimate", "check", "copy", "trace", "put", "place", "tell", "use",
}
JARGON = {
    "discrimination", "stimulus", "misrule", "positive example", "negative example", "preskill",
    "generalisation", "generalization", "response class", "learning objective", "assessment item",
    "distractor", "formative", "summative", "metacognitive", "scaffold", "scaffolding", "misconception",
    "learning outcome", "cognitive", "prerequisite", "swbat",
}
FIGURE_REF = re.compile(r"\b(the|this|that|each|in the|on the)\s+(picture|figure|diagram|drawing|graph|chart|number line|clock|grid|bar|shape|circle)\b|\bshown\b", re.I)
DEICTICS = {"this", "these", "here", "above", "below"}
TF_TRUE = {"true", "yes", "t", "y"}
TF_FALSE = {"false", "no", "f", "n"}


@dataclass
class Finding:
    code: str
    severity: str
    location: str
    message: str
    justification: str | None = None


class Report:
    def __init__(self):
        self.findings: list[Finding] = []
        self.meta: dict = {}

    def add(self, code: str, severity: str, location: str, message: str):
        self.findings.append(Finding(code, severity, location, message))

    def apply_justifications(self, just: dict):
        used = set()
        for f in self.findings:
            if f.severity != "WARN":
                continue
            for key in (f"{f.code}:{f.location}", f.code):
                if key in just and str(just[key]).strip():
                    f.severity = "JUSTIFIED"
                    f.justification = str(just[key])
                    used.add(key)
                    break
        for key in just:
            if key not in used:
                self.add("JUSTIFICATION_UNUSED", "INFO", "spec", f"justification {key!r} matched no warning")

    def count(self, sev: str) -> int:
        return sum(1 for f in self.findings if f.severity == sev)

    @property
    def passed(self) -> bool:
        return self.count("ERROR") == 0

    @property
    def clean(self) -> bool:
        return self.passed and self.count("WARN") == 0

    def to_dict(self) -> dict:
        order = {"ERROR": 0, "WARN": 1, "JUSTIFIED": 2, "INFO": 3}
        fs = sorted(self.findings, key=lambda f: (order.get(f.severity, 9), f.code, f.location))
        return {
            "passed": self.passed,
            "clean": self.clean,
            "counts": {k: self.count(k) for k in ("ERROR", "WARN", "JUSTIFIED", "INFO")},
            "meta": self.meta,
            "findings": [asdict(f) for f in fs],
        }


# ------------------------------------------------------------------ helpers
def _is_num_text(s: str) -> bool:
    return oracle.parse_value(s) is not None


def _tf_norm(v) -> str | None:
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, str):
        t = v.strip().lower()
        if t in TF_TRUE:
            return "true"
        if t in TF_FALSE:
            return "false"
    return None


def _fact_value(spec: dict, check: dict):
    fid = check.get("figure_id")
    fig = (spec.get("figures") or {}).get(fid)
    if fig is None:
        raise oracle.OracleError(f"figure {fid!r} not found")
    facts = figures.figure_facts(fig)
    name = check.get("fact")
    if name not in facts:
        raise oracle.OracleError(f"figure {fid!r} has no fact {name!r}; available: {sorted(facts)}")
    return facts[name]


def _expected_from_check(spec: dict, item: dict):
    """Return (expected_value, kind) where kind is 'number' | 'bool' | 'text' | 'symbol' | 'list'.

    `equals` turns any check into a yes/no one: the oracle computes the value, compares
    it with the claim, and the item's answer must be that verdict. It is what a
    "Ravi says 1/2 of 14 is 7. Is Ravi right?" item needs.
    """
    check = item.get("check") or {}
    t = check.get("type")
    if t == "arithmetic":
        value = oracle.evaluate(check["expression"])
        if "equals" in check:
            return oracle.values_equal(value, check["equals"], tolerance=check.get("tolerance")), "bool"
        return value, "number"
    if t == "compare":
        a, b = oracle.evaluate(str(check["left"])), oracle.evaluate(str(check["right"]))
        symbol = "<" if a < b else ">" if a > b else "="
        if "equals" in check:
            return symbol == oracle.normalise_compare(str(check["equals"])), "bool"
        return symbol, "symbol"
    if t == "order":
        return oracle.sort_values(check["values"], check.get("direction", "asc")), "list"
    if t == "figure_fact":
        v = _fact_value(spec, check)
        if "equals" in check:
            target = check["equals"]
            if isinstance(v, bool):
                return (v == bool(_tf_norm(target) == "true" if isinstance(target, str) else target)), "bool"
            if isinstance(v, (int, float)) or hasattr(v, "denominator"):
                return oracle.values_equal(v, target), "bool"
            return (str(v).strip().lower() == str(target).strip().lower()), "bool"
        if isinstance(v, bool):
            return v, "bool"
        if isinstance(v, (int, float)) or hasattr(v, "denominator"):
            return v, "number"
        return str(v), "text"
    raise oracle.OracleError(f"unknown check type {t!r}")


def _answer_matches(expected, kind: str, answer, check: dict) -> bool:
    if isinstance(answer, str):
        answer = markup.plain(answer)
    elif isinstance(answer, list):
        answer = [markup.plain(a) if isinstance(a, str) else a for a in answer]
    if kind == "number":
        return oracle.values_equal(answer, expected, tolerance=check.get("tolerance"), unit=check.get("unit"))
    if kind == "bool":
        n = _tf_norm(answer)
        return n is not None and (n == "true") == bool(expected)
    if kind == "symbol":
        return oracle.normalise_compare(answer) == expected
    if kind == "list":
        if not isinstance(answer, list) or len(answer) != len(expected):
            return False
        return all(oracle.values_equal(a, e) for a, e in zip(answer, expected))
    return str(answer).strip().lower() == str(expected).strip().lower()


# --------------------------------------------------------------- validation
def validate(raw: dict, base_dir: Path | None = None) -> tuple[Report, dict]:
    rep = Report()
    if not isinstance(raw, dict):
        rep.add("SPEC_TYPE", "ERROR", "spec", "spec must be a JSON object")
        return rep, {}
    spec = S.normalise(raw)
    _structure(spec, rep)
    if not rep.passed:
        return rep, spec
    if S.has_templates(spec):
        try:
            spec = S.instantiate(spec, seed=1)
            rep.meta["template_seed"] = 1
            rep.add("TEMPLATE_CHECKED", "INFO", "spec", "template items were drawn with seed 1 for checking; every generated set is validated again by make_variants")
        except (S.SpecError, oracle.OracleError) as e:
            rep.add("TEMPLATE_INVALID", "ERROR", "spec", str(e))
            return rep, spec
    _ids_and_refs(spec, rep)
    _figures(spec, rep, base_dir)
    for it in spec["items"]:
        if isinstance(it, dict) and it.get("id"):
            _item(spec, it, rep)
    _cross_item(spec, rep)
    _example_logic(spec, rep)
    _communication(spec, rep)
    _ontology(spec, rep)
    _misconception_model(spec, rep)
    _instructional_units(spec, rep)
    _difficulty_plan(spec, rep)
    conditional.support_policy(spec, rep)
    conditional.diagnostics(spec, rep, _expected_from_check)
    _dangling_references(spec, rep)
    _language(spec, rep)
    rep.meta["estimate_minutes"] = S.estimate_minutes(spec)
    rep.apply_justifications(spec.get("justifications") or {})
    _coverage_claims_name_their_evidence(spec, rep)
    return rep, spec


def _coverage_claims_name_their_evidence(spec: dict, rep: Report):
    """A coverage warning says nothing on the sheet evidences this objective or misconception.
    That is a claim about items, so a justification for it has to name the items.

    "Covered by the table in the instructions and by the expansion items generally" is the
    sentence that lets a mislabelled objective through review: it sounds like coverage, names
    nothing, and cannot be checked. Prose can justify a design choice; it cannot justify the
    absence of evidence. Runs after justifications are applied, and re-opens the ones that
    claim coverage without pointing at it.
    """
    ids = set(S.items_by_id(spec))
    if not ids:
        return
    token = re.compile(r"(?<![\w-])([A-Za-z]{0,4}\d+[A-Za-z]?)(?![\w-])")
    for f in rep.findings:
        if f.severity != "JUSTIFIED" or not f.code.startswith("COVERAGE_"):
            continue
        named = {t for t in token.findall(markup.plain(f.justification or "")) if t in ids}
        if not named:
            f.severity = "WARN"
            f.message += (". The justification given does not name a single item on this sheet: "
                          "coverage is a claim about items, so name the ids that carry it, or drop "
                          "what nothing evidences")
            f.justification = None


def _structure(spec: dict, rep: Report):
    if str(spec.get("spec_version")) != S.SPEC_VERSION:
        rep.add("SPEC_VERSION", "ERROR", "spec", f"spec_version must be {S.SPEC_VERSION!r}")
    wid = spec.get("worksheet_id")
    if not isinstance(wid, str) or not S.ID_RE.match(wid):
        rep.add("BAD_ID", "ERROR", "spec", "worksheet_id must be letters, digits, _ or - (max 40 chars)")
    for k in ("title", "subject"):
        if not isinstance(spec.get(k), str) or not spec[k].strip():
            rep.add("MISSING_FIELD", "ERROR", "spec", f"{k} is required")
    g = spec.get("grade")
    if not isinstance(g, int) or not 1 <= g <= 12:
        rep.add("GRADE_RANGE", "ERROR", "spec", "grade must be an integer from 1 to 12")
        spec["grade"] = 6
    if not isinstance(spec.get("items"), list) or not spec["items"]:
        rep.add("MISSING_FIELD", "ERROR", "spec", "items must be a non-empty list")
    elif not all(isinstance(it, dict) for it in spec["items"]):
        rep.add("ITEM_TYPE", "ERROR", "spec", "every item must be an object")
    if spec.get("purpose") not in S.WORKSHEET_PURPOSES:
        rep.add("PURPOSE", "ERROR", "spec", f"purpose must be one of {S.WORKSHEET_PURPOSES}")
    if spec["page"].get("size") not in S.PAGE_SIZES:
        rep.add("PAGE_SIZE", "ERROR", "spec", f"page.size must be one of {S.PAGE_SIZES}")
    st = spec["provenance"].get("status")
    if st not in S.PROVENANCE_STATUS:
        rep.add("STATUS_CLAIM", "ERROR", "spec", f"provenance.status may only be {S.PROVENANCE_STATUS}; a spec cannot declare itself validated or approved")
    cur = spec.get("curriculum")
    if not isinstance(cur, dict) or cur.get("alignment_status") != "verified_by_user":
        rep.add("ALIGNMENT_UNVERIFIED", "WARN", "spec", "curriculum alignment is not marked verified_by_user; the key will say so. Verify chapter/page against the actual textbook or justify")
    if not isinstance(spec.get("sections"), list) or not spec["sections"]:
        rep.add("SECTIONS", "ERROR", "spec", "sections must be a non-empty list")
    if not isinstance(spec.get("figures"), dict):
        rep.add("FIGURES_TYPE", "ERROR", "spec", "figures must be an object keyed by figure id")
        spec["figures"] = {}


def _ids_and_refs(spec: dict, rep: Report):
    seen: Counter = Counter()

    def check_id(kind, v):
        if not isinstance(v, str) or not S.ID_RE.match(v):
            rep.add("BAD_ID", "ERROR", f"{kind}:{v}", f"{kind} id {v!r} must be letters, digits, _ or -")
            return
        seen[(kind, v)] += 1
        if seen[(kind, v)] == 2:
            rep.add("DUP_ID", "ERROR", f"{kind}:{v}", f"duplicate {kind} id {v!r}")

    for it in spec["items"]:
        check_id("item", it.get("id"))
    for fid in spec["figures"]:
        check_id("figure", fid)
    for sec in spec["sections"]:
        check_id("section", sec.get("id"))
    for o in spec["objectives"]:
        check_id("objective", o.get("id") if isinstance(o, dict) else o)
    for m in spec["misconceptions"]:
        check_id("misconception", m.get("id") if isinstance(m, dict) else m)
        if isinstance(m, dict) and not str(m.get("respond", "")).strip():
            rep.add("MISCONCEPTION_NO_RESPONSE", "WARN", f"misconception:{m.get('id')}", "add `respond`: what the teacher does when this error shows up (model, test, return to the task). A key without a correction route is only a mark sheet")
        if isinstance(m, dict):
            src = str(m.get("source", "")).strip()
            if not src:
                rep.add("MISCONCEPTION_NO_SOURCE", "WARN", f"misconception:{m.get('id')}", "say where this came from in `source` (a named teacher's observation, the Content Master, a chapter caution). A misconception is a stable rule that predicts the same wrong answer on new items; if nobody documented it and it fails that test, it is an error and belongs in an option's `reason` or an error note")
            elif src.lower() in ("common", "commonly reported", "well known", "well-known", "general", "typical", "proposed", "assumed", "unknown", "n/a"):
                rep.add("MISCONCEPTION_THIN_SOURCE", "WARN", f"misconception:{m.get('id')}", f"source {src!r} names nobody and nothing. Attribute it to an observer or a document you actually read, or say in the note that it is proposed and unverified")
    for s in spec["sources"]:
        check_id("source", s.get("id") if isinstance(s, dict) else s)

    items = S.items_by_id(spec)
    placed: Counter = Counter()
    for sec in spec["sections"]:
        for iid in sec.get("items") or []:
            if iid not in items:
                rep.add("SECTION_ITEM_REF", "ERROR", f"section:{sec.get('id')}", f"section lists unknown item {iid!r}")
            placed[iid] += 1
        cols = sec.get("columns", 1)
        if cols not in (1, 2, 3):
            rep.add("SECTION_COLUMNS", "ERROR", f"section:{sec.get('id')}", "columns must be 1, 2 or 3")
        note = sec.get("note")
        if note is not None and not (isinstance(note, str) or (isinstance(note, dict) and "text" in note)):
            rep.add("SECTION_NOTE", "ERROR", f"section:{sec.get('id')}", 'note must be a string, or {"title": ..., "text": ...}')
    for iid in items:
        if placed[iid] == 0:
            rep.add("ITEM_UNPLACED", "ERROR", iid, "item is not listed in any section")
        elif placed[iid] > 1:
            rep.add("ITEM_DUP_PLACED", "ERROR", iid, "item appears in more than one section")

    obj_ids = {o.get("id") if isinstance(o, dict) else o for o in spec["objectives"]}
    mc_ids = {m.get("id") if isinstance(m, dict) else m for m in spec["misconceptions"]}
    src_ids = {s.get("id") if isinstance(s, dict) else s for s in spec["sources"]}
    for it in spec["items"]:
        iid = it.get("id")
        for oid in it.get("objective_ids") or []:
            if oid not in obj_ids:
                rep.add("OBJECTIVE_REF", "ERROR", iid, f"unknown objective {oid!r}")
        for sid in it.get("source_ids") or []:
            if sid not in src_ids:
                rep.add("SOURCE_REF", "WARN", iid, f"source {sid!r} is not declared in sources")
        for o in it.get("options") or []:
            if isinstance(o, dict) and o.get("probes") and o["probes"] not in mc_ids:
                rep.add("MISCONCEPTION_REF", "ERROR", iid, f"option {o.get('id')} probes unknown misconception {o['probes']!r}")
        for e in it.get("error_notes") or []:
            if isinstance(e, dict) and e.get("probes") and e["probes"] not in mc_ids:
                rep.add("MISCONCEPTION_REF", "ERROR", iid, f"error note probes unknown misconception {e['probes']!r}")
        for fid in it.get("figure_ids") or []:
            if fid not in spec["figures"]:
                rep.add("FIGURE_MISSING", "ERROR", iid, f"figure {fid!r} is not defined")


def _figures(spec: dict, rep: Report, base_dir: Path | None):
    used = Counter()
    for it in spec["items"]:
        for fid in it.get("figure_ids") or []:
            used[fid] += 1
    for fid, fig in spec["figures"].items():
        for prob in figures.validate_figure(fig, base_dir):
            sev = "WARN" if "colour" in prob else "ERROR"
            rep.add("FIGURE_COLOUR" if sev == "WARN" else "FIGURE_INVALID", sev, f"figure:{fid}", prob)
        if used[fid] == 0:
            rep.add("FIGURE_UNUSED", "WARN", f"figure:{fid}", "figure is defined but no item uses it")
    _visuals(spec, rep)


# Structural keys that ARE the concept on a figure. A contrast pair is allowed to change exactly
# one of these families; the presentational keys should not move at all.
_FIGURE_FEATURE_FAMILIES = {
    "parts": "how it is cut", "cuts": "how it is cut",
    "a": "position and orientation", "b": "position and orientation", "bend": "position and orientation",
    "points": "the marked points",
}
_FIGURE_META_KEYS = {"id", "labels", "caption", "role", "perceives", "differs_from", "note"}


def _visuals(spec: dict, rep: Report):
    """Visuals as instructional objects.

    A drawing is used when its features do an instructional job, and the whole drawing
    communicates, not the part the author meant. So three things are checked on every sheet:
    that a contrast pair's two figures differ in the one feature the pair is about and nothing
    else (setup principle: I- = I+ minus the critical condition); that no presentational feature
    — size, orientation, whether it is lettered — predicts the answer across a section; and that
    a fact table stays within what a learner can hold. Once any figure declares a `role`, every
    figure must say what job it does and what it makes perceptible.
    """
    figs = {k: v for k, v in (spec.get("figures") or {}).items() if isinstance(v, dict)}
    items = S.items_by_id(spec)
    if not figs and not any(it.get("type") == "table_fill" for it in spec["items"]):
        return

    def one_fig(iid):
        ids = [f for f in (items.get(iid) or {}).get("figure_ids") or [] if f in figs]
        return figs[ids[0]] if len(ids) == 1 else None

    # 1. contrast pairs: the two drawings differ in one thing
    for es in spec.get("example_sets") or []:
        if not isinstance(es, dict):
            continue
        for c in es.get("contrasts") or []:
            ids = (c.get("items") or []) if isinstance(c, dict) else []
            if len(ids) < 2:
                continue
            fa, fb = one_fig(ids[0]), one_fig(ids[1])
            if not (fa and fb):
                continue
            loc = f"section:{es.get('section')}"
            if fa.get("type") != fb.get("type"):
                rep.add("FIGURE_CONTRAST_UNCONTROLLED", "WARN", loc,
                        f"{ids[0]} and {ids[1]} are declared a contrast pair, but one is a {fa.get('type')} and the other a {fb.get('type')}. A pair teaches by changing one thing: the learner cannot tell whether the answer changed because of {markup.plain(str(c.get('differs_in') or 'the declared feature'))[:40]} or because the whole drawing did")
                continue
            moved = set()
            for k in set(fa) | set(fb):
                if k in _FIGURE_META_KEYS or k == "type":
                    continue
                if fa.get(k) != fb.get(k):
                    moved.add(_FIGURE_FEATURE_FAMILIES.get(k, k))
            if len(moved) > 1:
                rep.add("FIGURE_CONTRAST_UNCONTROLLED", "WARN", loc,
                        f"{ids[0]} and {ids[1]} are declared to differ in {markup.plain(str(c.get('differs_in') or ''))[:50]!r}, but their drawings also differ in: {', '.join(sorted(moved))}. Hold everything but the deciding feature — the negative should be the positive with one condition removed, so that only that condition can explain the different answer")

    # 2. presentational cues: does how a figure looks predict the answer?
    for sec in spec["sections"]:
        if not isinstance(sec, dict):
            continue
        rows = []
        for iid in sec.get("items") or []:
            it, fig = items.get(iid), one_fig(iid)
            if not (it and fig) or it.get("type") not in ("true_false", "mcq", "numeric", "short_answer"):
                continue
            ans = it.get("answer")
            if isinstance(ans, (str, int, float)) and str(ans).strip() and str(ans) != "{auto}":
                rows.append((iid, str(ans).strip().lower(), S.presentational_features(fig)))
        groups = Counter(a for _, a, _ in rows)
        if len(groups) < 2 or max(groups.values()) < 2:
            continue
        carriers: dict[tuple, list] = {}
        for iid, ans, feats in rows:
            for f in feats:
                carriers.setdefault(f, []).append((iid, ans))
        for (feat, val), who in carriers.items():
            if len(who) < 2 or len(who) == len(rows):
                continue
            answers = {a for _, a in who}
            if len(answers) == 1:
                rep.add("FIGURE_ANSWER_CUE", "WARN", f"section:{sec.get('id')}",
                        f"every figure with {feat} = {val} ({', '.join(i for i, _ in who)}) belongs to an item whose answer is {next(iter(answers))!r}, and no other figure shares it. A learner can score here by noticing {feat}, never reading the mathematics. Give one item on the other side the same {feat}")

    # 3. a fact table stays readable
    for it in spec["items"]:
        if it.get("type") == "table_fill" and isinstance(it.get("table"), dict):
            rows_ = it["table"].get("rows") or []
            # content cells only: the header row names the categories, it is not another idea per cell
            cells = sum(len(r) for r in rows_ if isinstance(r, list))
            if cells > 16:
                rep.add("TABLE_TOO_DENSE", "WARN", it["id"],
                        f"this table has {cells} content cells. A display of related facts is read as a system only while it stays small — the source's ceiling is about sixteen cells, fewer when the names are new. Split it, or drop what the sheet does not use")

    # 4. roles: once any figure says what it is for, all of them must
    if not S.declares_visual_roles(spec):
        return
    for fid, fig in figs.items():
        loc = f"figure:{fid}"
        role = fig.get("role")
        if not role:
            rep.add("FIGURE_NO_ROLE", "WARN", loc,
                    f"no `role`: say what this drawing is for — one of {S.VISUAL_ROLES}. A visual earns its place by doing an instructional job; one that cannot name its job is decoration")
            continue
        if role not in S.VISUAL_ROLES:
            rep.add("FIGURE_ROLE", "ERROR", loc, f"role must be one of {S.VISUAL_ROLES}")
            continue
        if role == "decorative":
            rep.add("FIGURE_DECORATIVE", "WARN", loc,
                    "this figure declares no instructional function. Then it is not required: remove it, or name what it makes perceptible that the learner would otherwise struggle to see. A topic mentioning apples is not a reason to draw apples")
        elif not str(fig.get("perceives", "")).strip():
            rep.add("FIGURE_NO_JOB", "WARN", loc,
                    "no `perceives`: finish the sentence 'without this visual the learner would have greater difficulty perceiving or producing ___'. If it cannot be finished, the figure is not doing a job")
    if spec.get("knowledge") and figs and not any(k.get("type") == "representation" for k in spec["knowledge"] if isinstance(k, dict)):
        rep.add("REPRESENTATION_UNDECLARED", "INFO", "spec",
                "the sheet draws figures but names no `representation` in `knowledge`. A number line, a fraction bar or a ten frame has a code the learner must already read; if that code is new, the drawing is a second thing to learn, not a help")


def _item(spec: dict, it: dict, rep: Report):
    iid = it["id"]
    t = it.get("type")
    if t not in S.ITEM_TYPES:
        rep.add("ITEM_TYPE", "ERROR", iid, f"type must be one of {S.ITEM_TYPES}")
        return
    stem = it.get("stem")
    if not isinstance(stem, str) or not stem.strip():
        rep.add("STEM_MISSING", "ERROR", iid, "stem is required")
        stem = ""
    if not it.get("objective_ids"):
        rep.add("NO_OBJECTIVE", "WARN", iid, "item is not linked to an objective")
    if it.get("difficulty") not in S.DIFFICULTIES:
        rep.add("DIFFICULTY", "ERROR", iid, f"difficulty must be one of {S.DIFFICULTIES}")
    if it.get("role") not in S.ITEM_ROLES:
        rep.add("ROLE", "ERROR", iid, f"role must be one of {S.ITEM_ROLES}")
    marks = it.get("marks", 1)
    if not isinstance(marks, (int, float)) or marks < 0:
        rep.add("MARKS", "ERROR", iid, "marks must be a non-negative number")
    sp = it.get("answer_space") or {}
    if sp.get("kind") not in S.ANSWER_SPACE_KINDS:
        rep.add("ANSWER_SPACE", "ERROR", iid, f"answer_space.kind must be one of {S.ANSWER_SPACE_KINDS}")
    draws_on_figure = t == "draw" and bool(it.get("figure_ids"))
    if t in S.PRODUCTION_TYPES and t not in ("fill_blank", "table_fill", "label_figure") and sp.get("kind") == "none" and not draws_on_figure:
        rep.add("NO_ANSWER_SPACE", "ERROR", iid, f"a {t} item needs space to answer in (box, lines, inline or grid)")
    if t in ("draw", "show_work") and sp.get("kind") in ("inline", "lines") and not draws_on_figure:
        rep.add("ANSWER_SPACE_SMALL", "WARN", iid, f"{t} usually needs a box or grid, not a single line")
    if not it.get("key_note") and not it.get("rubric"):
        if t in S.OPEN_TYPES and it.get("answer") in (None, ""):
            rep.add("NO_KEY", "ERROR", iid, "an open item needs a rubric or key_note so a teacher can mark it")
        else:
            rep.add("KEY_NOTE_MISSING", "WARN", iid, "add key_note: the reason, not just the answer. The teacher key exists to teach the correction, not to mark")
    answer = it.get("answer")
    if answer in (None, "") and t not in S.OPEN_TYPES:
        rep.add("ANSWER_MISSING", "ERROR", iid, "answer is required")
    # negative stems
    low = markup.plain(stem).lower()
    if re.search(r"\b(not|except|never|cannot|incorrect|false)\b", low) and not re.search(r"\*\*[^*]*\b(not|except|never|cannot|incorrect|false)\b[^*]*\*\*", stem, re.I):
        rep.add("NEGATIVE_STEM", "WARN", iid, "a negative stem should mark the negation in bold (**not**) so a fast reader does not miss it")
    handler = {
        "mcq": _mcq, "true_false": _true_false, "numeric": _numeric, "short_answer": _short, "fill_blank": _fill_blank,
        "match": _match, "order": _order, "classify": _classify, "table_fill": _table_fill,
        "label_figure": _label_figure, "draw": _open, "show_work": _show_work, "long_answer": _open,
    }[t]
    handler(spec, it, rep)
    _leak(it, rep)
    _oracle(spec, it, rep)


def _mcq(spec, it, rep):
    iid = it["id"]
    opts = it.get("options")
    if not isinstance(opts, list) or len(opts) < 2 or not all(isinstance(o, dict) and o.get("id") and o.get("text") is not None for o in opts):
        rep.add("OPTIONS_REQUIRED", "ERROR", iid, "mcq needs at least two options, each {id, text}")
        return
    ids = [o["id"] for o in opts]
    if len(set(ids)) != len(ids):
        rep.add("OPTION_ID_DUP", "ERROR", iid, "option ids repeat")
    texts = [markup.plain(o["text"]).lower() for o in opts]
    if len(set(texts)) != len(texts):
        rep.add("DUP_OPTION", "ERROR", iid, "two options have the same text")
    if len(opts) < 3:
        rep.add("OPTION_COUNT", "WARN", iid, "two options give a 50% guess rate; add a third probed distractor or pair with a follow-up reason")
    correct = S.resolve_mcq_answer(it)
    if correct is None:
        rep.add("ANSWER_NOT_IN_OPTIONS", "ERROR", iid, f"answer {it.get('answer')!r} does not name an option id")
        return
    if correct.get("probes"):
        rep.add("KEY_PROBES", "WARN", iid, "the correct option carries `probes`; only distractors probe a misconception")
    for o in opts:
        if o is correct:
            continue
        if not o.get("probes") and not str(o.get("reason", "")).strip():
            rep.add("UNPROBED_DISTRACTOR", "WARN", iid, f"option ({o['id']}) is a throwaway: say which misconception it probes or give a `reason` a child would choose it")
        if re.match(r"^(all|none|both) of (the |these )?(above|these|them)", markup.plain(o["text"]).lower()):
            rep.add("ALL_OF_ABOVE", "WARN", iid, "'all/none of the above' rewards test-wiseness rather than the skill")
    ctext = markup.plain(correct["text"])
    if ctext and not _is_num_text(ctext) and len(ctext) >= 3 and markup.contains_word(it.get("stem", ""), ctext):
        others = [markup.plain(o["text"]) for o in opts if o is not correct]
        if not any(markup.contains_word(it.get("stem", ""), o) for o in others if o):
            rep.add("ANSWER_CUE", "WARN", iid, "the stem repeats only the correct option's wording")


def _true_false(spec, it, rep):
    iid = it["id"]
    if _tf_norm(it.get("answer")) is None:
        rep.add("TF_ANSWER", "ERROR", iid, "true_false answer must be true/false or yes/no")
    if not it.get("follow_up"):
        rep.add("FOLLOW_UP_MISSING", "INFO", iid, "a yes/no item is stronger evidence with a follow-up such as 'Show why.'")


def _numeric(spec, it, rep):
    iid = it["id"]
    a = it.get("answer")
    if a is not None and not _is_num_text(str(a)) and not it.get("accept"):
        rep.add("ANSWER_NOT_NUMERIC", "WARN", iid, f"numeric answer {a!r} is not a number the oracle can read; use short_answer or add accept")


def _short(spec, it, rep):
    if isinstance(it.get("answer"), list):
        rep.add("ANSWER_SHAPE", "ERROR", it["id"], "short_answer takes one answer string; put alternatives in accept")


def _fill_blank(spec, it, rep):
    iid = it["id"]
    n = S.blanks_in(it.get("stem", ""))
    a = it.get("answer")
    if n == 0:
        rep.add("FILL_BLANK_COUNT", "ERROR", iid, "fill_blank stem needs at least one ____ blank")
    if not isinstance(a, list) or len(a) != n:
        rep.add("FILL_BLANK_COUNT", "ERROR", iid, f"stem has {n} blank(s) but answer lists {len(a) if isinstance(a, list) else 'no'} value(s)")


def _match(spec, it, rep):
    iid = it["id"]
    left, right, a = it.get("left"), it.get("right"), it.get("answer")
    if not (isinstance(left, list) and isinstance(right, list) and len(left) >= 2 and len(right) >= 2):
        rep.add("MATCH_SHAPE", "ERROR", iid, "match needs left and right lists with at least two entries each")
        return
    if not (isinstance(a, list) and all(isinstance(p, list) and len(p) == 2 for p in a)):
        rep.add("MATCH_SHAPE", "ERROR", iid, "match answer is a list of [left, right] pairs")
        return
    ls = [p[0] for p in a]
    if sorted(map(str, ls)) != sorted(map(str, left)):
        rep.add("MATCH_SHAPE", "ERROR", iid, "every left entry needs exactly one pair in answer")
    for l, r in a:
        if r not in right:
            rep.add("MATCH_SHAPE", "ERROR", iid, f"answer pairs {l!r} with {r!r}, which is not in right")
    aligned = [right.index(r) == left.index(l) for l, r in a if r in right and l in left]
    if aligned and all(aligned):
        rep.add("MATCH_IDENTITY", "WARN", iid, "right column is in the same order as the answer; a straight-across line always wins. Reorder right")
    if len(right) == len(left):
        rep.add("MATCH_NO_EXTRA", "INFO", iid, "one extra right-hand entry stops the last match being free")


def _order(spec, it, rep):
    iid = it["id"]
    vals, a = it.get("values"), it.get("answer")
    if not (isinstance(vals, list) and len(vals) >= 3):
        rep.add("ORDER_SHAPE", "ERROR", iid, "order needs at least three values")
        return
    if not (isinstance(a, list) and sorted(map(str, a)) == sorted(map(str, vals))):
        rep.add("ORDER_SHAPE", "ERROR", iid, "answer must be a reordering of values")
        return
    if list(map(str, a)) == list(map(str, vals)):
        rep.add("ORDER_PRESORTED", "WARN", iid, "values are already in the answer order; copying wins")


def _classify(spec, it, rep):
    iid = it["id"]
    cats, els, a = it.get("categories"), it.get("elements"), it.get("answer")
    if not (isinstance(cats, list) and len(cats) >= 2 and isinstance(els, list) and len(els) >= 2):
        rep.add("CLASSIFY_SHAPE", "ERROR", iid, "classify needs categories (>=2) and elements (>=2)")
        return
    if not isinstance(a, dict):
        rep.add("CLASSIFY_SHAPE", "ERROR", iid, "classify answer is {category: [elements]}")
        return
    assigned = Counter()
    for c, lst in a.items():
        if c not in cats:
            rep.add("CLASSIFY_SHAPE", "ERROR", iid, f"answer category {c!r} is not in categories")
        for e in lst or []:
            assigned[str(e)] += 1
    for e in els:
        if assigned[str(e)] != 1:
            rep.add("CLASSIFY_SHAPE", "ERROR", iid, f"element {e!r} must be assigned to exactly one category")
    if len(cats) == 2:
        rep.add("OPTION_COUNT", "INFO", iid, "two categories give a 50% guess rate per element; consider a reason line")


def _table_fill(spec, it, rep):
    iid = it["id"]
    tbl, a = it.get("table"), it.get("answer")
    if not (isinstance(tbl, dict) and isinstance(tbl.get("rows"), list) and tbl["rows"]):
        rep.add("TABLE_SHAPE", "ERROR", iid, "table_fill needs table.rows (use null for cells the learner fills)")
        return
    probs = figures.validate_figure({"type": "table", **tbl})
    for p in probs:
        rep.add("TABLE_SHAPE", "ERROR", iid, p)
    blanks = [(r, c) for r, row in enumerate(tbl["rows"]) for c, cell in enumerate(row) if cell is None]
    if not blanks:
        rep.add("TABLE_SHAPE", "ERROR", iid, "table has no null cells for the learner to fill")
    if not (isinstance(a, list) and len(a) == len(tbl["rows"]) and all(isinstance(r, list) and len(r) == len(tbl["rows"][0]) for r in a)):
        rep.add("TABLE_SHAPE", "ERROR", iid, "answer must be a grid of the same shape as table.rows")
        return
    for r, c in blanks:
        if a[r][c] in (None, ""):
            rep.add("TABLE_ANSWER_MISSING", "ERROR", iid, f"no answer for blank cell row {r + 1}, column {c + 1}")


def _label_figure(spec, it, rep):
    iid = it["id"]
    if not it.get("figure_ids"):
        rep.add("FIGURE_REQUIRED", "ERROR", iid, "label_figure needs a figure")
    blanks, a = it.get("blanks"), it.get("answer")
    if not (isinstance(blanks, list) and blanks and isinstance(a, list) and len(a) == len(blanks)):
        rep.add("LABEL_COUNT", "ERROR", iid, "label_figure needs blanks (labels to fill) and an answer list of the same length")


def _open(spec, it, rep):
    pass


def _show_work(spec, it, rep):
    if it.get("answer") in (None, ""):
        rep.add("ANSWER_MISSING", "ERROR", it["id"], "show_work needs the final answer as well as the working space")


def _leak(it: dict, rep: Report):
    iid = it["id"]
    t = it.get("type")
    if t in ("mcq", "true_false", "match", "order", "classify", "table_fill"):
        return
    visible = " ".join(txt for f, txt in S.learner_texts(it) if f != "option")
    answers = []
    a = it.get("answer")
    answers += [str(x) for x in a] if isinstance(a, list) else ([str(a)] if a not in (None, "") else [])
    answers += [str(x) for x in it.get("accept") or []]
    for ans in answers:
        p = markup.plain(ans)
        if len(p) < 2 or p.lower() in TF_TRUE | TF_FALSE:
            continue
        if markup.contains_word(visible, p):
            single = len(p.split()) == 1 and not _is_num_text(p)
            sev = "WARN" if single else "ERROR"
            rep.add("ANSWER_LEAK", sev, iid, f"the answer {p!r} appears in the learner-visible text" + (" (single word; justify if it is the term being defined)" if single else ""))


def _oracle(spec: dict, it: dict, rep: Report):
    iid = it["id"]
    check = it.get("check")
    if not isinstance(check, dict):
        return
    try:
        expected, kind = _expected_from_check(spec, it)
    except (oracle.OracleError, KeyError, TypeError, ValueError) as e:
        rep.add("CHECK_INVALID", "ERROR", iid, f"check could not be evaluated: {e}")
        return
    t = it.get("type")
    if t == "mcq":
        correct = S.resolve_mcq_answer(it)
        if correct is None:
            return
        if not _answer_matches(expected, kind, correct.get("text"), check):
            rep.add("KEY_MISMATCH", "ERROR", iid, f"oracle computes {_show(expected)} but the keyed option says {correct.get('text')!r}")
        for o in it.get("options") or []:
            if o is not correct and _answer_matches(expected, kind, o.get("text"), check):
                rep.add("DUP_CORRECT", "ERROR", iid, f"option ({o.get('id')}) {o.get('text')!r} is also correct according to the oracle")
        return
    answer = it.get("answer")
    if t == "fill_blank" and isinstance(answer, list) and kind != "list":
        answer = answer[0] if answer else None
    if t == "order":
        answer = it.get("answer")
    if not _answer_matches(expected, kind, answer, check):
        if kind in ("number", "symbol", "bool", "list") or True:
            accepts = it.get("accept") or []
            if any(_answer_matches(expected, kind, acc, check) for acc in accepts):
                rep.add("KEY_MISMATCH", "ERROR", iid, f"oracle computes {_show(expected)}; answer {answer!r} does not match but an accept value does. Make the answer the correct one")
            else:
                rep.add("KEY_MISMATCH", "ERROR", iid, f"oracle computes {_show(expected)} but the key says {answer!r}")


def _show(v) -> str:
    if isinstance(v, list):
        return "[" + ", ".join(map(str, v)) + "]"
    if isinstance(v, bool):
        return "yes" if v else "no"
    try:
        return oracle.format_value(v)
    except Exception:
        return str(v)


def fades_at_outside_note_section(spec: dict, on_items: list, fades) -> bool:
    """True when the scaffold lives in a section that prints a note box and is claimed to
    fade at an item in some other section, so the note is still on the paper there."""
    if not fades:
        return False
    section_of = {}
    for sec in spec.get("sections") or []:
        if isinstance(sec, dict):
            for iid in sec.get("items") or []:
                section_of[iid] = sec
    homes = {section_of[i].get("id") for i in on_items if i in section_of}
    if len(homes) != 1:
        return False
    home = next(iter(homes))
    home_sec = next((s for s in spec["sections"] if isinstance(s, dict) and s.get("id") == home), None)
    if not (home_sec and home_sec.get("note")):
        return False
    fade_sec = section_of.get(fades)
    return fade_sec is not None and fade_sec.get("id") != home


_EQUATION = re.compile(r"^[\sA-Za-z0-9()+\-*/^=.,²³×÷−–]*=[\sA-Za-z0-9()+\-*/^=.,²³×÷−–]*$")


def _first_verbs(text: str) -> list[str]:
    return [w for w in (w.lower().rstrip(".,;:") for w in markup.words(text)) if w in S.PERFORMANCE_VERBS]

_CLAUSE_SPLIT = re.compile(r"\band\b|;|\bthen\b", re.I)


def _joined_performances(text: str) -> list[str]:
    """Verbs that each head a clause of their own.

    Not every conjunction joins two performances. "write the missing number or the two brackets"
    offers two objects of one verb; "right or wrong" is one judgement with two outcomes;
    "straight and two endpoints" is one pair of features. Splitting on the conjunction and asking
    whether the next clause *opens* with a different performance verb separates those from
    "name the states and give an example", which really is two things to be evidenced separately.
    """
    parts = _CLAUSE_SPLIT.split(markup.plain(text))
    if len(parts) < 2:
        return []
    heads = []
    for i, part in enumerate(parts):
        ws = [w.lower().strip(".,;:'\"") for w in markup.words(part)]
        opening = ws[:2] if i else ws[:3]        # a first clause may open "Decide whether ..."
        for w in opening:
            if w in S.PERFORMANCE_VERBS:
                heads.append(w)
                break
    return heads


def _ontology(spec: dict, rep: Report):
    """Keep the two structures apart: knowledge is what ideas mean, performance is what the
    learner does with them.

    The failure this exists to catch is a topic heading, a property, or a whole competency
    written down as though it were one skill. "Commutativity" is an idea; "decide whether an
    equality shows commutativity" is a skill; "choose a property to simplify an unfamiliar
    expression and justify it" coordinates several and is a competency. Worksheets built from
    the first kind of statement cannot say what a wrong answer means.

    Text heuristics run on any sheet. The structural rules run only once a sheet opts in by
    labelling a `level`, so older specs keep working.
    """
    objectives = [o for o in spec.get("objectives") or [] if isinstance(o, dict)]
    know = [k for k in spec.get("knowledge") or [] if isinstance(k, dict)]
    opted_in = S.declares_levels(spec)
    english = str(spec.get("language", "en")).lower().startswith("en")

    know_ids = set()
    for i, k in enumerate(know):
        loc = f"knowledge:{k.get('id', i)}"
        if not k.get("id") or not S.ID_RE.match(str(k["id"])):
            rep.add("KNOWLEDGE_SHAPE", "ERROR", loc, "each knowledge entry needs an id of letters, digits, _ or -")
            continue
        know_ids.add(k["id"])
        if k.get("type") not in S.KNOWLEDGE_TYPES:
            rep.add("KNOWLEDGE_SHAPE", "ERROR", loc, f"type must be one of {S.KNOWLEDGE_TYPES}; a worksheet's ideas are not all concepts")
        if not str(k.get("meaning", "")).strip():
            rep.add("KNOWLEDGE_INCOMPLETE", "WARN", loc, "no `meaning`: a label and a definition are not the idea. Say what is the same across every example of it")
        if k.get("type") == "concept":
            if k.get("concept_kind") not in S.CONCEPT_KINDS:
                rep.add("CONCEPT_KIND", "WARN", loc, f"concept_kind should be one of {S.CONCEPT_KINDS}: a class, a property, a relation, a comparison and a system each need a different arrangement of examples")
            if not (k.get("positive_range") or []):
                rep.add("CONCEPT_NO_RANGE", "WARN", loc, "no `positive_range`: say which kinds of example are inside the concept, or the sheet will teach the narrow case it happens to show")
            if not (k.get("near_nonexamples") or []):
                rep.add("CONCEPT_NO_BOUNDARY", "WARN", loc, "no `near_nonexamples`: a concept without a boundary cannot be told from its near misses, and the negatives on the sheet will be unrelated objects")

    by_id = {o["id"]: o for o in objectives if o.get("id")}
    for o in objectives:
        oid = o.get("id")
        loc = f"objective:{oid}"
        text = str(o.get("text", ""))
        level = S.objective_level(o)
        if o.get("level") and level not in S.OBJECTIVE_LEVELS:
            rep.add("OBJECTIVE_LEVEL", "ERROR", loc, f"level must be one of {S.OBJECTIVE_LEVELS}")
            continue

        if english and text.strip():
            plain = markup.plain(text)
            low = plain.lower()
            verbs = _first_verbs(text)
            # A bare equation is a truth, not a performance. A *sentence* that happens to quote
            # one ("Use the property that a² − b² = …") is a different fault, and one only a
            # reader can judge — so require the statement to be almost all symbols.
            bare_equation = bool(_EQUATION.match(plain.strip())) and len(re.findall(r"[A-Za-z]{3,}", plain)) == 0
            if low.startswith(S.KNOWING_OPENERS) or bare_equation:
                rep.add("KNOWLEDGE_AS_PERFORMANCE", "WARN", loc,
                        f"{plain[:60]!r} states what the learner knows, not what they do. A thing that is true is a fact or a principle: put it in `knowledge` and write the performance that uses it ('decide whether…', 'find the…')")
            elif not verbs:
                rep.add("TOPIC_AS_PERFORMANCE", "WARN", loc,
                        f"{plain[:60]!r} names a topic or an idea, not something a learner can be seen doing. Add the action: an objective is checkable only if you can watch someone do it")
            elif level in ("skill", "subskill"):
                heads = _joined_performances(text)
                if len(set(heads)) > 1:
                    rep.add("COMPOUND_SKILL", "WARN", loc,
                            f"this joins {', '.join(sorted(set(heads))[:3])} in one objective. They are separate performances with separate evidence — a learner can do one and not the other, and one mark cannot say which. Split them, or call this a competency and list the skills it coordinates in `requires`")

        if not opted_in:
            continue

        if level == "learning_outcome" and not str(o.get("source", "")).strip():
            rep.add("LO_UNSOURCED", "WARN", loc, "a learning outcome is a quoted curriculum statement, so say in `source` where this one comes from. A board named on the sheet is not a source for this sentence. Never infer an outcome from the chapter title or from where the exercises cluster — question frequency is not importance")
        if level == "competency":
            reqs = o.get("requires") or []
            if len(reqs) < 2:
                rep.add("COMPETENCY_NOT_COORDINATED", "WARN", loc, "a competency coordinates two or more skills; list them in `requires`. If it is one performance, it is a skill")
            for r in reqs:
                if r not in by_id:
                    rep.add("OBJECTIVE_REF", "ERROR", loc, f"requires unknown objective {r!r}")
                elif S.objective_level(by_id[r]) not in ("skill", "subskill"):
                    rep.add("LEVEL_INVERSION", "ERROR", loc, f"requires {r!r}, which is a {S.objective_level(by_id[r])}; a competency coordinates skills, not the other way round")
        if level in ("skill", "subskill"):
            if not str(o.get("range", "")).strip():
                rep.add("SKILL_NO_RANGE", "WARN", loc, "no `range`: say which kinds of example this must work across (positive and negative, integer and fraction, both orders). A skill without a stated range is a skill nobody can write new items for")
            if o.get("response") and o["response"] not in S.RESPONSE_CLASSES:
                rep.add("SKILL_RESPONSE", "ERROR", loc, f"response must be one of {S.RESPONSE_CLASSES}")
            elif not o.get("response"):
                rep.add("SKILL_NO_RESPONSE", "WARN", loc, "no `response`: naming, producing and explaining the same idea are different performances and need different items. Say which one this is")
        for c in o.get("uses_concepts") or []:
            if c not in know_ids:
                rep.add("CONCEPT_REF", "ERROR", loc, f"uses_concepts names {c!r}, which is not in `knowledge`")

    if not opted_in:
        return

    for it in spec["items"]:
        named = [by_id[oid] for oid in it.get("objective_ids") or [] if oid in by_id]
        higher = [o for o in named if S.objective_level(o) not in S.ITEM_LEVELS]
        if higher and not any(S.objective_level(o) in S.ITEM_LEVELS for o in named):
            lv = S.objective_level(higher[0])
            rep.add("ITEM_LEVEL_MISMATCH", "WARN", it["id"],
                    f"this item names only {higher[0]['id']!r}, which is a {lv}. A {lv} is judged from a body of work, so one mark here cannot confirm or deny it. Name the skill this item is evidence for as well — an item may carry the {lv} alongside it, never instead of it")
        for c in it.get("uses_concepts") or []:
            if c not in know_ids:
                rep.add("CONCEPT_REF", "ERROR", it["id"], f"uses_concepts names {c!r}, which is not in `knowledge`")

    lvls = {S.objective_level(o) for o in objectives}
    if "learning_outcome" in lvls and not ({"skill", "subskill"} & lvls):
        rep.add("LEVEL_GAP", "WARN", "spec", "the sheet names a learning outcome but no skill under it. Items cannot be evidence for an outcome directly; name the skills in between")
    if not know:
        rep.add("NO_KNOWLEDGE_OBJECTS", "WARN", "spec",
                "the sheet names performances but no `knowledge`: nothing says what the ideas behind them mean, which examples fall inside each one, or where each one stops. Without that, 'commutativity', 'reciprocal' and 'number line' get written down as skills and the sheet teaches whichever narrow case its items happen to show")


def _misconception_model(spec: dict, rep: Report):
    """A misconception is a rule that predicts, not a wrong answer and not a difficulty.

    The chain is: wrong answer -> error observation -> candidate explanation -> diagnostic
    probes -> pattern -> confirmed misrule. Never wrong answer -> misconception. So the two
    things checked here on every sheet are whether the statement predicts anything at all, and
    whether this sheet probes it often enough to tell a rule from a slip. The richer record —
    kind, prediction, scope, competing hypotheses — is checked once a sheet opts in.
    """
    mcs = [m for m in spec.get("misconceptions") or [] if isinstance(m, dict) and m.get("id")]
    if not mcs:
        return
    english = str(spec.get("language", "en")).lower().startswith("en")
    opted_in = S.declares_misconception_model(spec)
    item_ids = set(S.items_by_id(spec))

    probes = Counter()
    probing_items: dict[str, set] = {m["id"]: set() for m in mcs}
    for it in spec["items"]:
        for o in it.get("options") or []:
            if isinstance(o, dict) and o.get("probes") in probing_items:
                probes[o["probes"]] += 1
                probing_items[o["probes"]].add(it["id"])
        for e in it.get("error_notes") or []:
            if isinstance(e, dict) and e.get("probes") in probing_items:
                probes[e["probes"]] += 1
                probing_items[e["probes"]].add(it["id"])
            if isinstance(e, dict) and e.get("kind") and e["kind"] not in S.ERROR_KINDS:
                rep.add("ERROR_KIND", "ERROR", it["id"], f"error note `kind` must be one of {S.ERROR_KINDS}")
    # An error note that probes a misconception and names its own kind must agree with the
    # misconception's kind: a note calling something a stipulation while the record it probes
    # says misrule has two diagnoses for one wrong answer.
    _AGREES = {"candidate_misrule": "misrule", "confirmed_misrule": "misrule",
               "stipulation": "stipulation", "false_operation": "false_operation"}
    by_mid = {m["id"]: m for m in mcs}
    for it in spec["items"]:
        for e in it.get("error_notes") or []:
            if not (isinstance(e, dict) and e.get("probes") in by_mid and e.get("kind") in _AGREES):
                continue
            want = by_mid[e["probes"]].get("kind")
            if want and _AGREES[e["kind"]] != want:
                rep.add("ERROR_KIND_MISMATCH", "WARN", it["id"],
                        f"this note calls the error {e['kind']!r} but probes {e['probes']}, whose kind is {want!r}. One wrong answer, two diagnoses: decide which it is")

    for m in mcs:
        mid, loc = m["id"], f"misconception:{m['id']}"
        text = str(m.get("rule") or m.get("text") or "")

        if english and text.strip():
            low = markup.plain(text).lower()
            if low.startswith(S.DESCRIPTION_OPENERS) and not any(p in low for p in S.PREDICTION_MARKERS):
                rep.add("MISCONCEPTION_IS_A_DESCRIPTION", "WARN", loc,
                        f"{markup.plain(text)[:60]!r} describes a difficulty, not a rule. A misconception has to say what the learner does, so that it predicts an answer for items nobody has shown them yet — 'struggles with reciprocals' predicts nothing and cannot be probed. Write the wrong rule the learner is following")

        # One probe cannot separate a rule from a slip: a single wrong answer is consistent with
        # carelessness, a missing preskill, and several different wrong rules at once.
        n = len(probing_items[mid])
        if n == 1:
            rep.add("MISCONCEPTION_SINGLE_PROBE", "WARN", loc,
                    f"only {next(iter(probing_items[mid]))} can reveal this. One wrong answer is an observation, not a pattern: it is equally consistent with a slip, a missing preskill and several different wrong rules. Add a second item this same rule predicts, or record it as an error note instead of a misconception")

        if not opted_in:
            continue

        kind = m.get("kind")
        if kind and kind not in S.MISCONCEPTION_KINDS:
            rep.add("MISCONCEPTION_KIND", "ERROR", loc, f"kind must be one of {S.MISCONCEPTION_KINDS}")
        elif not kind:
            rep.add("MISCONCEPTION_NO_KIND", "WARN", loc,
                    "no `kind`: a wrong determining rule (`misrule`), a right rule held over too narrow a range (`stipulation`) and an unintended operation the instruction implied (`false_operation`) need different corrections. Saying which one this is decides what the teacher does next")

        status = m.get("status")
        if status and status not in S.MISCONCEPTION_STATUS:
            rep.add("MISCONCEPTION_STATUS", "ERROR", loc, f"status must be one of {S.MISCONCEPTION_STATUS}")
        elif status == "confirmed" and not str(m.get("source", "")).strip():
            rep.add("MISCONCEPTION_OVERCLAIMED", "WARN", loc,
                    "marked `confirmed` with no source. Confirmation means the same rule predicted this learner's answers across probes; a sheet that has not been marked yet has not confirmed anything. Use `candidate`, or cite who observed the pattern")

        preds = m.get("predicts") or []
        if not preds:
            rep.add("MISCONCEPTION_NO_PREDICTION", "WARN", loc,
                    "no `predicts`: name the items this rule gets wrong and the answer it produces on each. A rule that does not commit to answers in advance cannot be told apart from a description of the mistake after the fact")
        for p in preds:
            iid = p.get("item") if isinstance(p, dict) else p
            if iid not in item_ids:
                rep.add("MISCONCEPTION_REF", "ERROR", loc, f"predicts names unknown item {iid!r}")
            elif iid not in probing_items[mid]:
                rep.add("MISCONCEPTION_PREDICTION_UNPROBED", "WARN", loc,
                        f"this rule predicts a wrong answer on {iid}, but nothing on {iid} records it: add a distractor or an error note there, or the prediction is never actually tested")

        if not (m.get("competing_hypotheses") or []):
            rep.add("MISCONCEPTION_NO_ALTERNATIVES", "WARN", loc,
                    "no `competing_hypotheses`: the same wrong answer usually fits several rules, and naming the ones this sheet cannot tell apart is what stops the key promising a diagnosis it cannot deliver")
        if not str(m.get("scope_observed", "")).strip():
            rep.add("MISCONCEPTION_NO_SCOPE", "WARN", loc,
                    "no `scope_observed`: say which kinds of example this was actually seen on. A rule seen on positive integers is not thereby known to hold for fractions or negatives, and the key should not imply it is")


def _instructional_units(spec: dict, rep: Report):
    """The instructional-design level: one new thing at a time, and where the sheet sits.

    A skill is a capability; a target is the one new relation being established now. They are
    not the same size. "Select and use a property to simplify an expression" is one skill and
    several targets, and trying to establish it in one go is the commonest way a sheet becomes
    unteachable. A unit is the designed sequence around one target — target, communication
    sequence, response, test — and a worksheet is a delivery format that may carry part of one
    unit, all of one, or pieces of several.

    None of this fires unless a sheet declares `instructional_units`, so older specs are
    unaffected.
    """
    units = [u for u in spec.get("instructional_units") or [] if isinstance(u, dict)]
    if not units:
        return
    by_obj = {o["id"]: o for o in spec.get("objectives") or [] if isinstance(o, dict) and o.get("id")}
    know_ids = {k.get("id") for k in spec.get("knowledge") or [] if isinstance(k, dict)}
    item_ids = set(S.items_by_id(spec))
    sec_ids = {s.get("id") for s in spec["sections"] if isinstance(s, dict)}
    english = str(spec.get("language", "en")).lower().startswith("en")
    seen = set()

    for i, u in enumerate(units):
        uid = u.get("id")
        loc = f"unit:{uid or i}"
        if not uid or not S.ID_RE.match(str(uid)):
            rep.add("UNIT_SHAPE", "ERROR", loc, "each instructional unit needs an id of letters, digits, _ or -")
            continue
        if uid in seen:
            rep.add("UNIT_SHAPE", "ERROR", loc, f"duplicate unit id {uid!r}")
        seen.add(uid)

        target = str(u.get("target", "")).strip()
        if not target:
            rep.add("UNIT_NO_TARGET", "ERROR", loc, "no `target`: say the one new relation or operation this unit establishes. A unit without a target is a topic with activities under it")
        elif english:
            plain = markup.plain(target)
            heads = _joined_performances(target)
            if plain.lower().startswith(S.KNOWING_OPENERS):
                rep.add("TARGET_NOT_A_RELATION", "WARN", loc, f"{plain[:60]!r} states what the learner knows. A target is the new relation being established, written as something the learner does with it")
            elif not _first_verbs(target):
                rep.add("TARGET_IS_A_TOPIC", "WARN", loc, f"{plain[:60]!r} names a topic, not the one new thing. 'Rational number properties' is a chapter heading; 'decide whether swapping the operands changes the value' is a target")
            elif len(set(heads)) > 1:
                rep.add("TWO_NEW_THINGS", "WARN", loc, f"this target joins {', '.join(sorted(set(heads))[:3])}. A unit establishes one new instructional relationship; a second new thing needs its own unit, taught after this one is established")

        if u.get("target_kind") and u["target_kind"] not in S.TARGET_KINDS:
            rep.add("TARGET_KIND", "ERROR", loc, f"target_kind must be one of {S.TARGET_KINDS}")
        elif not u.get("target_kind"):
            rep.add("TARGET_NO_KIND", "WARN", loc, f"no `target_kind`: say which of {S.TARGET_KINDS} is new here. A new label for a relationship the learner already acts on needs a different sequence from a new discrimination")

        # A unit runs establish -> expand -> integrate. One sheet may carry any part of that, so
        # it declares which phases of the unit are on this page, not a single phase for the unit.
        raw = u.get("phases") or u.get("phase") or []
        phases = [raw] if isinstance(raw, str) else list(raw)
        bad = [p for p in phases if p not in S.INSTRUCTIONAL_PHASES]
        if bad:
            rep.add("UNIT_PHASE", "ERROR", loc, f"phases must be drawn from {S.INSTRUCTIONAL_PHASES}; got {bad}")
            phases = [p for p in phases if p in S.INSTRUCTIONAL_PHASES]
        if not phases:
            rep.add("UNIT_NO_PHASE", "WARN", loc, "no `phases`: say which of establish, expand and integrate this sheet carries for this target. The same items mean different things in each")

        for oid in u.get("establishes") or []:
            if oid not in by_obj:
                rep.add("UNIT_REF", "ERROR", loc, f"establishes unknown objective {oid!r}")
            elif S.objective_level(by_obj[oid]) not in S.ITEM_LEVELS:
                rep.add("UNIT_REF", "WARN", loc, f"establishes {oid!r}, which is a {S.objective_level(by_obj[oid])}. A unit serves a skill or a subskill; a competency is reached by integrating several")
        if not (u.get("establishes") or []):
            rep.add("UNIT_SERVES_NOTHING", "WARN", loc, "no `establishes`: name the skill or subskill this target builds towards, or nothing connects the teaching to the curriculum")
        for c in u.get("uses_concepts") or []:
            if c not in know_ids:
                rep.add("CONCEPT_REF", "ERROR", loc, f"uses_concepts names {c!r}, which is not in `knowledge`")
        for s in u.get("sections") or []:
            if s not in sec_ids:
                rep.add("UNIT_REF", "ERROR", loc, f"names unknown section {s!r}")

        tests = [t for t in u.get("test_items") or []]
        for t in tests:
            if t not in item_ids:
                rep.add("UNIT_REF", "ERROR", loc, f"test_items names unknown item {t!r}")
        if not tests:
            rep.add("UNIT_NO_TEST", "WARN", loc, "no `test_items`: name the unprompted new examples that show the target generalised. Practice under the prompt that taught it is not a test of the target")
        elif "establish" in phases:
            prompted = [t for t in tests if t in item_ids and _item_is_prompted(spec, t)]
            if prompted and len(prompted) == len(tests):
                rep.add("UNIT_TEST_STILL_PROMPTED", "WARN", loc, f"every test item ({', '.join(prompted)}) still carries the support that taught the target, so passing shows the prompt works, not that the target generalised. Name at least one unprompted item")

        # D1-D5 are instructional conditions on one capability, so a unit's phase and the stages
        # of its sections have to agree. A section marked D1 inside a unit that says it is
        # integrating means one of the two labels is wrong.
        stage_of = {st.get("section"): st.get("stage") for st in (spec.get("difficulty_plan") or {}).get("stages") or []
                    if isinstance(st, dict)}
        if phases:
            for sid in u.get("sections") or []:
                want = S.STAGE_PHASE.get(stage_of.get(sid))
                if want and want not in phases:
                    rep.add("PHASE_STAGE_MISMATCH", "WARN", loc,
                            f"section {sid!r} is stage {stage_of[sid]}, which {want}s the target, but this unit lists only {', '.join(phases)}. D1 establishes, D2-D3 expand, D4-D5 integrate: fix whichever label is wrong")

        if "establish" in phases and not str(spec.get("preparation", "")).strip():
            rep.add("ESTABLISH_WITHOUT_TEACHING", "WARN", loc,
                    "this unit claims to establish a new target, but the sheet records no teaching before it. A worksheet is a delivery format: on its own it gives practice and evidence, and cannot establish a new discrimination. Record the teaching in `preparation`, or set the phase to what this sheet really does")

    # The scaffold layer and the unit layer both name the item that checks the target with the
    # help off. They were written at different times; make them agree, or the key says two things.
    # Keyed on the objective, not the section: two units may share a section, and a scaffold
    # belongs to the unit whose skill its unprompted-test item is evidence for.
    items_by = S.items_by_id(spec)
    for sc in (spec.get("difficulty_plan") or {}).get("scaffolds") or []:
        if not isinstance(sc, dict) or sc.get("unprompted_test") not in items_by:
            continue
        test_objs = set(items_by[sc["unprompted_test"]].get("objective_ids") or [])
        for u in units:
            if test_objs & set(u.get("establishes") or []) and u.get("test_items")                     and sc["unprompted_test"] not in u["test_items"]:
                rep.add("SCAFFOLD_TEST_NOT_IN_UNIT", "WARN", loc_for(u),
                        f"scaffold {sc.get('id')} says the target is checked unhelped at {sc['unprompted_test']}, but this unit's test_items are {', '.join(map(str, u['test_items']))}. Two answers to one question: which item is the unprompted test?")

    covered = {oid for u in units for oid in u.get("establishes") or []}
    for o in spec.get("objectives") or []:
        if not isinstance(o, dict) or S.objective_level(o) not in S.ITEM_LEVELS:
            continue
        if o.get("id") not in covered:
            rep.add("SKILL_NO_UNIT", "INFO", f"objective:{o['id']}", "no instructional unit on this sheet names this skill; its teaching happens elsewhere")


def loc_for(u: dict) -> str:
    return f"unit:{u.get('id')}"


def _item_is_prompted(spec: dict, item_id: str) -> bool:
    """True when a scaffold is still printed on this item, so it cannot test generalisation."""
    plan = spec.get("difficulty_plan") or {}
    return any(item_id in (sc.get("on_items") or [])
               for sc in plan.get("scaffolds") or [] if isinstance(sc, dict))


def _difficulty_plan(spec: dict, rep: Report):
    """Check the difficulty ladder and the scaffolds hung on it.

    Two ideas from the source do the work here. Support that is never removed is not
    support, it is part of the task: the learner performs with the prompt and nobody
    learns whether they can perform without it (DI27, DI29). And a prompt that makes an
    *irrelevant* feature easy to see buys a right answer without the discrimination, so
    the scaffold must name the feature it points at and the way a learner could beat it.

    The other rule is diagnostic. If two demands rise at the same time and the learner
    fails, nobody can say which one caused it, so the sheet has bought a failure it
    cannot read.
    """
    plan = spec.get("difficulty_plan") or {}
    if not isinstance(plan, dict):
        rep.add("DIFFICULTY_PLAN_SHAPE", "ERROR", "spec", "difficulty_plan must be an object with stages, scaffolds and if_they_fail")
        return
    items = S.items_by_id(spec)
    retained = conditional.retained_support(spec)
    secs = {s.get("id"): s for s in spec["sections"] if isinstance(s, dict)}
    sec_order = [s.get("id") for s in spec["sections"] if isinstance(s, dict)]
    stages = plan.get("stages") or []
    if not isinstance(stages, list):
        rep.add("DIFFICULTY_PLAN_SHAPE", "ERROR", "spec", "difficulty_plan.stages must be a list of {stage, section, demands}")
        return

    seen, prev = [], None
    for i, st in enumerate(stages):
        loc = f"stage:{st.get('stage') if isinstance(st, dict) else i}"
        if not isinstance(st, dict) or st.get("stage") not in S.STAGES:
            rep.add("STAGE_SHAPE", "ERROR", f"stage:{i}", f"each stage needs `stage` from {S.STAGES}")
            continue
        sid = st.get("section")
        if sid is None or sid not in secs:
            rep.add("STAGE_REF", "ERROR", loc, f"stage names unknown section {sid!r}")
            continue
        seen.append((st["stage"], sid, st))
        demands = st.get("demands") or {}
        for axis, value in demands.items():
            if axis not in S.DEMAND_SCALES:
                rep.add("DEMAND_SHAPE", "ERROR", loc, f"unknown demand axis {axis!r}; use {sorted(S.DEMAND_SCALES)}")
            elif S.demand_rank(axis, value) is None:
                rep.add("DEMAND_SHAPE", "ERROR", loc, f"{axis} {value!r} is not one of {S.DEMAND_SCALES[axis]}")
        if prev is not None:
            moved = S.harder_axes(prev[2].get("demands") or {}, demands)
            if len(moved) >= 2:
                rep.add("MULTI_AXIS_JUMP", "WARN", loc, f"{len(moved)} demands rise together from {prev[0]} to {st['stage']} ({', '.join(moved)}). If the learner fails here nobody can say which one caused it. Raise one at a time, or split this stage")
        prev = (st["stage"], sid, st)

    order = [s for s, _, _ in seen]
    if order != sorted(order):
        rep.add("STAGE_ORDER", "WARN", "spec", f"stages are declared out of order ({' → '.join(order)}); the ladder only reads as a fade if support falls as it goes")
    for (stage, sid, st), nxt in zip(seen, seen[1:]):
        if sec_order.index(sid) > sec_order.index(nxt[1]):
            rep.add("STAGE_ORDER", "WARN", f"stage:{stage}", f"section {sid!r} carries {stage} but prints after section {nxt[1]!r}, which carries {nxt[0]}")
    by_stage = {s: st for s, _, st in seen}
    if "D1" in by_stage and "D2" not in by_stage and len(seen) > 1 and not conditional.aided_section(spec, by_stage["D1"].get("section")):
        rep.add("NO_FADE_STAGE", "WARN", "spec", "the sheet opens at D1 with support but never declares a D2 that removes it; a learner who only ever works with the prompt has not been shown to work without it")
    for stage in ("D4", "D5"):
        st = by_stage.get(stage)
        if st and not conditional.aided_section(spec, st.get("section")) and S.demand_rank("support", (st.get("demands") or {}).get("support")) is not None:
            if (st["demands"]["support"] or "").lower() in ("high", "medium"):
                rep.add("STAGE_DEMAND_CONTRADICTION", "WARN", f"stage:{stage}", f"{stage} is meant to be {S.STAGE_PURPOSE[stage].split(':')[0]} but still carries {st['demands']['support']} support; transfer with the prompt still on tests the prompt")

    scaffolds = plan.get("scaffolds") or []
    if not isinstance(scaffolds, list):
        rep.add("SCAFFOLD_SHAPE", "ERROR", "spec", "difficulty_plan.scaffolds must be a list")
        return
    for i, sc in enumerate(scaffolds):
        loc = f"scaffold:{sc.get('id', i) if isinstance(sc, dict) else i}"
        if not isinstance(sc, dict):
            rep.add("SCAFFOLD_SHAPE", "ERROR", loc, "each scaffold is an object")
            continue
        if sc.get("kind") not in S.SCAFFOLD_KINDS:
            rep.add("SCAFFOLD_SHAPE", "ERROR", loc, f"scaffold kind must be one of {S.SCAFFOLD_KINDS}")
        on = sc.get("on_items") or []
        if not isinstance(on, list) or not on:
            rep.add("SCAFFOLD_SHAPE", "ERROR", loc, "a scaffold needs `on_items`: which items carry it")
            on = []
        for iid in on:
            if iid not in items:
                rep.add("SCAFFOLD_REF", "ERROR", loc, f"scaffold is on unknown item {iid!r}")
        for field, why in (
            ("relevant_feature", "name the feature the learner is meant to attend to, or nobody can tell this prompt from one that gives the answer away"),
            ("misrule_risk", "say how a learner could answer this item without attending to that feature"),
        ):
            if not str(sc.get(field, "")).strip():
                rep.add("SCAFFOLD_UNACCOUNTABLE", "WARN", loc, f"no `{field}`: {why}")
        fades = sc.get("fades_at")
        test = sc.get("unprompted_test")
        if not fades and sc.get("id") not in retained:
            rep.add("SCAFFOLD_NEVER_FADED", "WARN", loc, "no `fades_at`: support that is never removed becomes part of the task, and the sheet cannot show the learner performing without it")
        elif fades and fades not in items:
            rep.add("SCAFFOLD_REF", "ERROR", loc, f"fades_at names unknown item {fades!r}")
        elif fades in on:
            rep.add("SCAFFOLD_REF", "ERROR", loc, f"fades_at {fades!r} is itself one of the scaffolded items; it must be an item where the support is gone")
        if not test and sc.get("id") not in retained:
            rep.add("SCAFFOLD_NO_TEST", "WARN", loc, "no `unprompted_test`: name the item that checks the same discrimination with no support at all, or removal was never verified")
        elif test and test not in items:
            rep.add("SCAFFOLD_REF", "ERROR", loc, f"unprompted_test names unknown item {test!r}")
        elif test in on:
            rep.add("SCAFFOLD_REF", "ERROR", loc, f"unprompted_test {test!r} still carries the scaffold")
        # A scaffold that STATES the rule cannot fade inside one printed sheet. A figure
        # under an item is gone at the next item; a note box is still on the paper when the
        # learner reaches the item that is meant to test them without it.
        # Only the kinds that state a rule in words. A figure drawn under each item really is
        # absent at the next one; a sentence printed above the section is still on the paper.
        if on and sc.get("kind") in ("concept", "procedural", "language") and fades_at_outside_note_section(spec, on, fades):
            rep.add("SCAFFOLD_STAYS_VISIBLE", "WARN", loc,
                    "this scaffold is a note printed above its section, and the item it is said to fade at is in a different section of the same sheet. A printed note does not go away: the learner can read it at the later item. Either move what it says off the sheet (it was taught in the lesson), turn it into a worked instance rather than a stated rule, or declare the later stage's support honestly instead of `none`")
        conditional.cue(sc, rep, loc)

    if stages and not scaffolds:
        rep.add("NO_SCAFFOLD_DECLARED", "INFO", "spec", "the sheet declares a difficulty ladder but no scaffolds; that is fine for a sheet that supports nothing, but check that D1 really carries no support")
    for fail in plan.get("if_they_fail") or []:
        if not isinstance(fail, dict):
            rep.add("FALLBACK_SHAPE", "ERROR", "spec", "each if_they_fail entry is {at, check, then}")
            continue
        at = fail.get("at")
        if at and at not in S.STAGES and at not in items:
            rep.add("FALLBACK_REF", "WARN", "spec", f"if_they_fail `at` {at!r} is neither a stage nor an item")
    if len(seen) >= 3 and not (plan.get("if_they_fail") or []):
        rep.add("NO_FALLBACK", "WARN", "spec", "the ladder has three or more stages but no `if_they_fail` route: say, for at least the hardest stage, which demand to check first and what to do. Going back to easier questions is not a diagnosis")


def _dangling_references(spec: dict, rep: Report):
    """Key text often points at another item or figure ("compare with Q5", "put F10 next to").

    Only the existence of the target can be checked here. Whether the comparison is a
    sound one is the accuracy critic's job: pointing a teacher at an item whose answer
    contradicts the claim is a real hazard and no regular expression can see it.
    """
    ids = set(S.items_by_id(spec)) | set(spec.get("figures") or {})
    shapes = {re.escape(i) for i in ids}
    if not shapes:
        return
    # Id shapes a teacher note may point at. The ontology prefixes (SS, COMP, S, K_) belong here
    # as much as the older ones: a key note saying "see S3" after S3 has been split or renumbered
    # dangles in exactly the same way. Longer prefixes are listed first so COMP1 is not read as C.
    token = re.compile(r"(?<![\w-])((?:SS|COMP|LO|MC|Q|F|S)\d+[A-Za-z]?|K_[A-Za-z0-9_]+)(?![\w-])")
    sources = [(f"item:{it['id']}", t) for it in spec["items"] if isinstance(it, dict) for _, t in S.key_texts(it)]
    for m in spec.get("misconceptions") or []:
        if isinstance(m, dict):
            sources.append((f"misconception:{m.get('id')}", str(m.get("respond") or "")))
    for r in (spec.get("key_extras") or {}).get("reteach") or []:
        if isinstance(r, dict):
            sources.append(("key_extras", f"{r.get('if', '')} {r.get('then', '')}"))
    known = ids | {o.get("id") if isinstance(o, dict) else o for o in spec.get("objectives") or []} \
                | {m.get("id") if isinstance(m, dict) else m for m in spec.get("misconceptions") or []} \
                | {k.get("id") for k in spec.get("knowledge") or [] if isinstance(k, dict)}
    for loc, text in sources:
        for ref in set(token.findall(markup.plain(text))):
            if ref not in known:
                rep.add("DANGLING_REF", "WARN", loc, f"teacher note points at {ref!r}, which is not an item, figure, objective or misconception on this sheet")


def _cross_item(spec: dict, rep: Report):
    items = [it for it in spec["items"] if isinstance(it, dict)]
    by_id = S.items_by_id(spec)
    purpose = spec.get("purpose")
    # objective and misconception coverage
    covered_obj = Counter(oid for it in items for oid in it.get("objective_ids") or [])
    for o in spec["objectives"]:
        oid = o.get("id") if isinstance(o, dict) else o
        if covered_obj[oid]:
            continue
        level = S.objective_level(o)
        if level in S.ITEM_LEVELS:
            rep.add("COVERAGE_OBJECTIVE", "WARN", f"objective:{oid}", "no item is linked to this objective")
        elif level == "competency":
            # No item names it, so it can still be reached through the skills it coordinates.
            reqs = o.get("requires") or []
            gaps = [r for r in reqs if not covered_obj[r]]
            if not reqs or gaps:
                rep.add("COVERAGE_OBJECTIVE", "WARN", f"objective:{oid}",
                        "nothing on this sheet evidences this competency: "
                        + ("it lists no skills in `requires` and no item names it"
                           if not reqs else f"no item names it and nothing reaches {', '.join(gaps)}"))
        # A learning outcome is not evidenced by one sheet at all, so silence here is correct.
    probed = Counter()
    for it in items:
        for o in it.get("options") or []:
            if isinstance(o, dict) and o.get("probes"):
                probed[o["probes"]] += 1
        for e in it.get("error_notes") or []:
            if isinstance(e, dict) and e.get("probes"):
                probed[e["probes"]] += 1
    for m in spec["misconceptions"]:
        mid = m.get("id") if isinstance(m, dict) else m
        if probed[mid] == 0:
            rep.add("COVERAGE_MISCONCEPTION", "WARN", f"misconception:{mid}", "no distractor or error note probes this misconception; a child holding it can finish the sheet without revealing it")
    # evidence mix
    types = [it.get("type") for it in items]
    if items and all(t in S.CHOICE_TYPES for t in types) and purpose != "diagnostic":
        rep.add("NO_PRODUCTION", "WARN", "spec", "every item is a choice item; add at least one production item (write, draw, explain) so the evidence is not recognition only")
    tf = [it for it in items if it.get("type") == "true_false"]
    if items and len([it for it in tf if not it.get("follow_up")]) > len(items) / 2:
        rep.add("GUESSING_LOAD", "WARN", "spec", "more than half the items are yes/no without a follow-up; guessing alone scores about 50%")
    if purpose in S.INDEPENDENT_PURPOSES and not str(spec.get("preparation", "")).strip():
        rep.add("PREPARATION_MISSING", "WARN", "spec", "purpose is independent work but `preparation` is empty: record what teaching precedes this sheet. A worksheet alone does not teach a new discrimination")
    # marks and time
    total = sum(it.get("marks", 1) or 0 for it in items)
    if spec.get("total_marks") is not None and spec["total_marks"] != total:
        rep.add("MARKS_TOTAL", "WARN", "spec", f"total_marks is {spec['total_marks']} but items add up to {total}")
    est = S.estimate_minutes(spec)
    declared = spec.get("time_minutes")
    if isinstance(declared, (int, float)) and declared > 0:
        if est > 1.5 * declared:
            rep.add("TIME_ESTIMATE", "WARN", "spec", f"estimated {est} min of work against {declared} min declared; cut items or extend time")
        elif est < 0.5 * declared:
            rep.add("TIME_ESTIMATE", "INFO", "spec", f"estimated {est} min of work against {declared} min declared; there may be room for a production item")
    else:
        rep.add("TIME_ESTIMATE", "INFO", "spec", f"estimated {est} minutes of learner work (house heuristic)")
    if spec.get("grade", 6) <= 2 and len(items) > 12:
        rep.add("EARLY_GRADE_LOAD", "WARN", "spec", f"{len(items)} items for grade {spec['grade']}; early-grade sheets usually stay under 12")
    # duplicate stems
    stems = Counter(markup.plain(it.get("stem", "")).lower() for it in items)
    for s, n in stems.items():
        if n > 1 and s:
            rep.add("DUP_STEM", "WARN", "spec", f"{n} items share the stem {s[:60]!r}; if intended (same task, new figure) justify it")
    # mcq key position and length cues
    mcq = [it for it in items if it.get("type") == "mcq" and S.resolve_mcq_answer(it)]
    if len(mcq) >= 4:
        pos = [next(i for i, o in enumerate(it["options"]) if o is S.resolve_mcq_answer(it)) for it in mcq]
        share = Counter(pos).most_common(1)[0]
        if share[1] / len(pos) > 0.6:
            rep.add("POSITION_BIAS", "WARN", "spec", f"the correct option sits in position {share[0] + 1} in {share[1]} of {len(pos)} mcq items; spread the key positions")
        if len(pos) >= 6 and all(pos[i] == pos[i - 2] for i in range(2, len(pos))) and pos[0] != pos[1]:
            rep.add("POSITION_BIAS", "WARN", "spec", "the key positions alternate in a fixed pattern")
        # Length is only a cue when the options are words. In a numeric set the digits
        # are decided by the arithmetic, and distractors computed from a wrong rule are
        # routinely longer or shorter than the key.
        worded = [it for it in mcq if not all(_is_num_text(markup.plain(o.get("text"))) for o in it["options"])]
        if len(worded) >= 4:
            longest = sum(1 for it in worded if _is_extreme(it, max))
            shortest = sum(1 for it in worded if _is_extreme(it, min))
            if longest / len(worded) >= 0.7:
                rep.add("OPTION_LENGTH_CUE", "WARN", "spec", f"the correct option is the longest in {longest} of {len(worded)} worded mcq items; a test-wise learner picks the longest")
            if shortest / len(worded) >= 0.7:
                rep.add("OPTION_LENGTH_CUE", "WARN", "spec", f"the correct option is the shortest in {shortest} of {len(worded)} worded mcq items")
    # predictable yes/no or key sequences within a section
    for sec in spec["sections"]:
        seq = [by_id[i] for i in sec.get("items") or [] if i in by_id]
        tfs = [_tf_norm(it.get("answer")) for it in seq if it.get("type") == "true_false"]
        tfs = [x for x in tfs if x]
        if len(tfs) >= 4:
            if len(set(tfs)) == 1:
                rep.add("PREDICTABLE_PATTERN", "WARN", f"section:{sec.get('id')}", "every yes/no answer is the same")
            elif all(tfs[i] != tfs[i - 1] for i in range(1, len(tfs))):
                rep.add("PREDICTABLE_PATTERN", "WARN", f"section:{sec.get('id')}", "yes/no answers strictly alternate")
            elif _max_run(tfs) >= 4:
                rep.add("PREDICTABLE_PATTERN", "WARN", f"section:{sec.get('id')}", "four or more identical yes/no answers in a row")
        keys = []
        for it in seq:
            if it.get("type") == "mcq" and S.resolve_mcq_answer(it):
                keys.append(S.resolve_mcq_answer(it).get("id"))
        if len(keys) >= 4 and _max_run(keys) >= 4:
            rep.add("PREDICTABLE_PATTERN", "WARN", f"section:{sec.get('id')}", "four or more mcq keys in a row share the same letter")
        _stipulation(spec, sec, seq, rep)
        _wording_drift(sec, seq, rep)


def _is_extreme(it: dict, fn) -> bool:
    lens = [len(markup.plain(o.get("text"))) for o in it["options"]]
    correct = S.resolve_mcq_answer(it)
    c = len(markup.plain(correct.get("text")))
    ext = fn(lens)
    return c == ext and lens.count(ext) == 1


def _max_run(seq: list) -> int:
    best = run = 1
    for i in range(1, len(seq)):
        run = run + 1 if seq[i] == seq[i - 1] else 1
        best = max(best, run)
    return best if seq else 0


def _stipulation(spec: dict, sec: dict, seq: list, rep: Report):
    """DI14: repeated irrelevant features in the positives teach a false condition."""
    figs = spec["figures"]
    paths = [figs[f] for it in seq for f in it.get("figure_ids") or [] if figs.get(f, {}).get("type") == "path"]
    segs = [p for p in paths if p.get("kind", "segment") == "segment"]
    if len(segs) >= 3 and all(abs(float(p.get("a", [0, .5])[1]) - float(p.get("b", [1, .5])[1])) < 1e-9 for p in segs):
        rep.add("STIPULATION", "WARN", f"section:{sec.get('id')}", "every line segment is horizontal; a learner can learn 'horizontal' as the rule. Vary direction (DI sameness principle)")
    bars = [figs[f] for it in seq for f in it.get("figure_ids") or [] if figs.get(f, {}).get("type") in ("fraction_bar", "fraction_circle")]
    starts = []
    for b in bars:
        for part in b.get("bars") or b.get("circles") or [b]:
            sh = part.get("shaded")
            if isinstance(sh, int) and sh > 0:
                starts.append(0)
            elif isinstance(sh, list) and sh:
                starts.append(min(sh))
    if len(starts) >= 3 and all(s == 0 for s in starts):
        rep.add("STIPULATION", "WARN", f"section:{sec.get('id')}", "every shaded part starts at the left/top; shade non-adjacent or later parts in some figures so 'shaded from the start' is not learnt as the rule")
    _single_case(spec, sec, seq, rep)


_OPS = {"+": "+", "-": "−", "−": "−", "–": "−", "×": "×", "*": "×", "·": "×", "÷": "÷", "/": "÷", "^": "^", "√": "√"}
_ARITH = set("+−×÷^√")


def _op_signature(stem: str) -> str:
    """The sequence of arithmetic operators in a stem, with words, numbers and letters removed.

    'Expand (x-3)^{2}.' and 'Expand (p-9)^{2}.' both give '−^'; 'Expand (x+3)^{2}.' gives '+^'.
    Emphasis marks and stacked fractions are stripped first so `**` and `[[3/4]]` do not count.
    """
    s = re.sub(r"\[\[.*?\]\]", " ", stem or "")
    s = re.sub(r"\*\*|__", "", s)
    return "".join(_OPS[c] for c in s if c in _OPS)


def _single_case(spec: dict, sec: dict, seq: list, rep: Report):
    """DI14 on a symbolic sheet: if every stem in a section carries the same operator pattern,
    the deciding feature (the sign, the operation) never varies, and a learner can answer every
    item without deciding which case it is. A drill section may be like this on purpose; then
    the example set says so and the discrimination happens in another section."""
    sigs = [_op_signature(it.get("stem", "")) for it in seq]
    sigs = [s for s in sigs if s and (set(s) & _ARITH)]
    if len(sigs) >= 3 and len(seq) == len(sigs) and len(set(sigs)) == 1:
        declared = {es.get("section") for es in spec.get("example_sets") or [] if isinstance(es, dict) and es.get("contrasts")}
        if sec.get("id") in declared:
            return
        rep.add("SINGLE_CASE", "WARN", f"section:{sec.get('id')}",
                f"every item in this section has the operator pattern {sigs[0]!r}: the sign or operation never changes, so a learner can answer without deciding which case applies (DI14). Add a neighbouring item that differs only in that feature, or declare the section as massed practice in example_sets and put the discrimination in another section")


def _example_logic(spec: dict, rep: Report):
    """The example set is a declared design, checked for structure here and judged by the example-set critic.

    `example_sets[]` says, per section, what is held constant, what varies, and which neighbouring
    items differ in exactly one deciding feature (DI07 difference, DI08 sameness, DI09 setup).
    `preskills[]` names what the sheet assumes and which item, if any, checks it (DI04).
    """
    items = S.items_by_id(spec)
    secs = {s.get("id"): s for s in spec["sections"] if isinstance(s, dict)}
    mc_ids = {m.get("id") if isinstance(m, dict) else m for m in spec.get("misconceptions") or []}
    sets = spec.get("example_sets") or []
    if not isinstance(sets, list):
        rep.add("EXAMPLE_SET_SHAPE", "ERROR", "spec", "example_sets must be a list of {section, holds, varies, contrasts}")
        return
    covered, any_contrast = set(), False
    for i, es in enumerate(sets):
        if not isinstance(es, dict) or not es.get("section"):
            rep.add("EXAMPLE_SET_SHAPE", "ERROR", f"example_set:{i}", "each example set needs a section id")
            continue
        sid = es["section"]
        loc = f"section:{sid}"
        sec = secs.get(sid)
        if sec is None:
            rep.add("EXAMPLE_SET_REF", "ERROR", loc, f"example set names unknown section {sid!r}")
            continue
        covered.add(sid)
        for k in ("holds", "varies"):
            if not str(es.get(k, "")).strip():
                rep.add("EXAMPLE_SET_INCOMPLETE", "WARN", loc, f"example set has no `{k}`: say what stays the same across the items and what changes, or a reviewer cannot tell design from accident")
        order = list(sec.get("items") or [])
        contrasts = es.get("contrasts") or []
        if not isinstance(contrasts, list):
            rep.add("EXAMPLE_SET_SHAPE", "ERROR", loc, "contrasts must be a list")
            continue
        if contrasts and sec.get("shuffle"):
            rep.add("CONTRAST_SHUFFLED", "WARN", loc, "this section declares a contrast pair but also `shuffle: true`; shuffling for parallel sets will separate the pair. Remove one")
        for c in contrasts:
            if not isinstance(c, dict):
                rep.add("EXAMPLE_SET_SHAPE", "ERROR", loc, "each contrast is {items, differs_in, rules_out}")
                continue
            ids = c.get("items") or []
            if not isinstance(ids, list) or len(ids) < 2:
                rep.add("EXAMPLE_SET_SHAPE", "ERROR", loc, "a contrast needs at least two item ids")
                continue
            ok = True
            for iid in ids:
                if iid not in items:
                    rep.add("EXAMPLE_SET_REF", "ERROR", loc, f"contrast names unknown item {iid!r}")
                    ok = False
                elif iid not in order:
                    rep.add("EXAMPLE_SET_REF", "ERROR", loc, f"contrast item {iid!r} is not in section {sid!r}; a contrast pair sits in one section, side by side")
                    ok = False
            if not str(c.get("differs_in", "")).strip():
                rep.add("EXAMPLE_SET_INCOMPLETE", "WARN", loc, f"contrast {ids} does not say the one feature it differs in")
            ro = c.get("rules_out")
            if isinstance(ro, str) and ro.strip() and mc_ids and ro not in mc_ids and S.ID_RE.match(ro) and " " not in ro and ro.upper().startswith("MC"):
                rep.add("EXAMPLE_SET_REF", "ERROR", loc, f"contrast rules_out {ro!r}, which is not a misconception on this sheet")
            if ok:
                pos = sorted(order.index(i) for i in ids)
                if pos[-1] - pos[0] > len(ids) - 1:
                    rep.add("CONTRAST_SPLIT", "WARN", loc, f"contrast items {ids} are not next to each other in the section; a comparison the learner cannot see side by side is not a contrast (DI09 setup). Reorder, or split the pair into two example sets")
                any_contrast = True
    for sid, sec in secs.items():
        if len([i for i in sec.get("items") or [] if i in items]) >= 3 and sid not in covered:
            rep.add("EXAMPLE_SET_MISSING", "WARN", f"section:{sid}", "no example set is declared for this section: say what the items hold constant, what they vary, and which neighbours differ in one deciding feature. Without it nobody can tell whether the variety is designed or accidental")
    if mc_ids and not any_contrast and spec.get("purpose") != "diagnostic":
        rep.add("NO_CONTRAST", "WARN", "spec", "the sheet lists misconceptions but declares no contrast pair: no two neighbouring items differ in exactly the feature a wrong rule gets wrong. A learner holding the wrong rule can then pass by treating every item as the same case (DI07). Add a pair and record it in example_sets")
    english = str(spec.get("language", "en")).lower().startswith("en")
    for i, p in enumerate(spec.get("preskills") or []):
        loc = f"preskill:{p.get('id', i) if isinstance(p, dict) else i}"
        if not isinstance(p, dict) or not str(p.get("text", "")).strip():
            rep.add("PRESKILL_SHAPE", "ERROR", loc, "each preskill is {id?, text, taught?, gate_item?}")
            continue
        if p.get("id") and not S.ID_RE.match(str(p["id"])):
            rep.add("PRESKILL_SHAPE", "ERROR", loc, "preskill id must be letters, digits, _ or -")
        # A preskill is a subskill the sheet leans on, so it is a performance too. "Know the ten
        # below" names knowledge; "name the ten below" is something a learner can be seen doing.
        if english:
            low = markup.plain(str(p["text"])).lower()
            if low.startswith(S.KNOWING_OPENERS) or not _first_verbs(str(p["text"])):
                rep.add("PRESKILL_NOT_A_PERFORMANCE", "WARN", loc,
                        f"{markup.plain(str(p['text']))[:60]!r} is not written as something a learner does. A preskill is a subskill the sheet leans on, so write the performance ('name the ten below', 'read an arrowhead as going on'), or its failure cannot be seen")
        g = p.get("gate_item")
        if g and g not in items:
            rep.add("PRESKILL_REF", "ERROR", loc, f"gate_item {g!r} is not an item on this sheet")
        elif not g:
            rep.add("PRESKILL_UNGATED", "INFO", loc, f"no item checks the preskill {p['text']!r}; a wrong answer elsewhere cannot be told from a missing preskill")

    # Preskills are declared once and referenced by id everywhere else. A reference that resolves
    # to nothing was, until now, accepted silently and printed on the key as if it meant something.
    targets = S.preskill_targets(spec)
    for o in spec.get("objectives") or []:
        if not isinstance(o, dict):
            continue
        for ref in o.get("preskills") or []:
            if ref not in targets:
                rep.add("PRESKILL_REF", "ERROR", f"objective:{o.get('id')}",
                        f"preskills names {str(ref)[:50]!r}, which is neither an objective nor a `preskills[]` id. Declare it once — as a subskill objective if an item here gates it, in `preskills[]` if it is assumed — and point at it by id")
    for u in spec.get("instructional_units") or []:
        if not isinstance(u, dict):
            continue
        for ref in u.get("preskills") or []:
            if ref not in targets:
                rep.add("PRESKILL_REF", "ERROR", f"unit:{u.get('id')}",
                        f"preskills names {str(ref)[:50]!r}, which is neither an objective nor a `preskills[]` id. A unit leans on subskills the sheet has already named; declare it once and refer to it by id")


def _communication(spec: dict, rep: Report):
    """The example set as a communication: what the learner is meant to infer, the signal held
    constant while the examples move, and the wrong generalisations the set must rule out.

    A communication is examples + signals + arrangement, and its purpose is that the intended
    generalisation is the only reasonable one left. `holds`, `varies` and `contrasts` were always
    the setup, sameness and difference principles; these checks add the wording and the question
    a definition cannot answer — what ELSE is consistent with the examples shown. They run once
    a set declares `target` or `intended_generalisation`.
    """
    sets = [es for es in spec.get("example_sets") or [] if isinstance(es, dict) and es.get("section")]
    if not any(es.get("target") or es.get("intended_generalisation") for es in sets):
        return
    units = S.units_by_id(spec)
    by_obj = {o["id"]: o for o in spec.get("objectives") or [] if isinstance(o, dict) and o.get("id")}
    know = {k["id"]: k for k in spec.get("knowledge") or [] if isinstance(k, dict) and k.get("id")}
    mc_ids = {m.get("id") for m in spec.get("misconceptions") or [] if isinstance(m, dict)}
    items = S.items_by_id(spec)
    secs = {sc.get("id"): sc for sc in spec["sections"] if isinstance(sc, dict)}

    for es in sets:
        if not (es.get("target") or es.get("intended_generalisation")):
            continue
        loc = f"section:{es['section']}"
        target = es.get("target")
        if target and target not in units:
            rep.add("COMMUNICATION_REF", "ERROR", loc, f"target names unknown unit {target!r}")
            target = None
        if not str(es.get("intended_generalisation", "")).strip():
            rep.add("COMMUNICATION_NO_GENERALISATION", "WARN", loc,
                    "no `intended_generalisation`: say in one sentence what a learner is meant to infer from this set. Until that is written down nobody can ask what else they might infer instead")
        wording = str(es.get("wording", "")).strip()
        # Stable wording is an initial-teaching rule. A set that only expands or integrates a target
        # is meant to vary the words, so the learner generalises across instructions too.
        phases = (units[target].get("phases") or [units[target].get("phase")]) if target else ["establish"]
        if not wording and "establish" in phases:
            rep.add("COMMUNICATION_NO_WORDING", "WARN", loc,
                    "no `wording`: record the prompt held constant across the set. If the words and the example both change between neighbours, the learner has to work out which change mattered")
        else:
            # `___` stands for the part that changes; everything else must appear in each stem
            pat = re.compile(".*?".join(re.escape(markup.plain(part).strip().lower())
                                        for part in wording.split("___")), re.S)
            for iid in (secs.get(es["section"]) or {}).get("items") or []:
                stem = markup.plain(str(items.get(iid, {}).get("stem") or "")).strip().lower()
                if stem and not pat.search(stem):
                    rep.add("WORDING_NOT_HELD", "WARN", loc,
                            f"{iid} reads {stem[:50]!r}, which does not fit the declared wording {wording!r}. In initial teaching the words stay put so the example is the only thing that moved; if this section is meant to vary the wording, say so in `varies` and drop `wording`")
        rules = es.get("rules_out") or []
        if not rules:
            rep.add("COMMUNICATION_NO_MISRULES", "WARN", loc,
                    "no `rules_out`: list the wrong generalisations these examples must defeat — documented misconceptions by id, and plausible misrules nobody has documented as the rule itself ('segments are horizontal'). The question is what ELSE is consistent with what the sheet shows")
        # Structural requirement 4: the negatives establish the boundary. If the concept behind
        # this target declares near misses, this communication should show at least one.
        if target:
            concepts = {c for oid in units[target].get("establishes") or [] for c in (by_obj.get(oid) or {}).get("uses_concepts") or []}
            declared = [know[c] for c in concepts if c in know and know[c].get("type") == "concept" and know[c].get("near_nonexamples")]
            if declared and not (es.get("contrasts") or []) and "establish" in (units[target].get("phases") or []) + [units[target].get("phase")]:
                rep.add("BOUNDARY_DECLARED_NOT_SHOWN", "WARN", loc,
                        f"{', '.join(k['id'] for k in declared)} declares near misses, and this set establishes the target, yet it has no contrast pair. A boundary that is declared but never shown is a communication that promised something it does not deliver")


def _wording_drift(sec: dict, seq: list, rep: Report):
    """DI10: juxtaposed items doing the same job should share wording.

    A capitalised opening word is a name ("Ravi says…", "Meera has…"). Varying who is
    in the story is the point, not drift, so those openings are skipped.
    """
    firsts = {}
    for it in seq:
        w = markup.words(it.get("stem", ""))
        if w and not (w[0][:1].isupper() and w[0].lower() not in IMPERATIVES):
            firsts.setdefault(it.get("type"), set()).add(w[0].lower())
    for t, fs in firsts.items():
        if len(fs) >= 3:
            rep.add("WORDING_DRIFT", "INFO", f"section:{sec.get('id')}", f"{t} stems open with {sorted(fs)}; keep wording stable within a section unless the task changes")


def _language(spec: dict, rep: Report):
    b = S.band(spec.get("grade", 6))
    prof = spec.get("language_profile") or {}
    max_words = int(prof.get("max_words_per_sentence") or S.BAND_PROFILE[b]["max_words"])
    rep.meta["band"] = b
    rep.meta["max_words_per_sentence"] = max_words

    def scan(loc: str, field: str, text: str, has_anchor: bool, has_options: bool):
        for sent in markup.sentences(text):
            ws = markup.words(sent)
            if len(ws) > max_words:
                rep.add("LONG_SENTENCE", "WARN", loc, f"{field}: {len(ws)} words > {max_words} for grade band '{b}': {sent[:70]!r}")
            lw = [w.lower() for w in ws]
            verbs = [w for w in lw if w in IMPERATIVES]
            if len(set(verbs)) >= 2 and re.search(r"\b(and|then)\b", sent.lower()):
                rep.add("MULTI_ACTION", "WARN", loc, f"{field}: two actions in one sentence ({', '.join(sorted(set(verbs)))}); give one instruction per sentence")
        low = markup.plain(text).lower()
        for j in JARGON:
            if re.search(r"\b" + re.escape(j) + r"\b", low):
                rep.add("JARGON", "WARN", loc, f"{field}: '{j}' is teacher language; keep it off the learner sheet")
        ws = set(w.lower() for w in markup.words(text))
        if not has_anchor and FIGURE_REF.search(markup.plain(text)):
            rep.add("DEICTIC_UNANCHORED", "WARN", loc, f"{field}: refers to a picture/figure but the item has no figure")
        if not has_anchor and not has_options and ws & DEICTICS:
            rep.add("DEICTIC_UNANCHORED", "WARN", loc, f"{field}: 'this/these/here/above/below' has nothing visible to point at")

    for i, ins in enumerate(spec.get("instructions") or []):
        scan("spec", f"instructions[{i}]", ins, True, True)
    for sec in spec["sections"]:
        if sec.get("instructions"):
            scan(f"section:{sec.get('id')}", "instructions", sec["instructions"], True, True)
        note = sec.get("note")
        if note:
            text = note if isinstance(note, str) else note.get("text", "")
            scan(f"section:{sec.get('id')}", "note", text, True, True)
    for it in spec["items"]:
        anchor = bool(it.get("figure_ids")) or it.get("type") in ("table_fill", "match", "order", "classify")
        opts = bool(it.get("options")) or it.get("type") in ("match", "order", "classify", "fill_blank")
        for field, text in S.learner_texts(it):
            if field in ("stem_alt",):
                continue
            if field in ("option", "left", "right", "values", "categories", "elements", "table", "blanks"):
                low = markup.plain(text).lower()
                for j in JARGON:
                    if re.search(r"\b" + re.escape(j) + r"\b", low):
                        rep.add("JARGON", "WARN", it["id"], f"{field}: '{j}' is teacher language")
                continue
            scan(it["id"], field, text, anchor, opts)
