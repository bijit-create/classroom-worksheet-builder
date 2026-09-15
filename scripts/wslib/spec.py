"""Worksheet spec: loading, defaults, vocabulary, and template instantiation.

A spec is one JSON object. The learner sheet and the answer key are rendered
from the same object, so nothing can be on the key that is not in the spec and
nothing marked key-only can reach the learner sheet.
"""
from __future__ import annotations

import copy
import json
import random
import re
from fractions import Fraction
from pathlib import Path

from . import oracle

SPEC_VERSION = "1.0"

ITEM_TYPES = (
    "mcq", "true_false", "numeric", "short_answer", "fill_blank", "match", "order", "classify",
    "table_fill", "label_figure", "draw", "show_work", "long_answer",
)
CHOICE_TYPES = {"mcq", "true_false", "match", "order", "classify"}
PRODUCTION_TYPES = set(ITEM_TYPES) - CHOICE_TYPES
OPEN_TYPES = {"draw", "long_answer", "show_work"}  # a rubric/key_note may stand in for an exact answer
WORKSHEET_PURPOSES = (
    "guided_practice", "independent_practice", "assessment", "delayed_check", "homework",
    "diagnostic", "revision",
)
INDEPENDENT_PURPOSES = {"independent_practice", "assessment", "delayed_check", "homework"}
ITEM_ROLES = ("warmup", "practice", "gate", "probe", "expansion", "production", "review")
DIFFICULTIES = ("support", "core", "stretch")

# Two connected structures, not one ladder. Knowledge is what the ideas mean; performance is
# what the learner does with them. Collapsing them is how "commutativity" or "reciprocal" —
# which are ideas — end up written down as skills.
#
#   knowledge:    concept / fact / principle / procedure / representation
#   performance:  learning_outcome > competency > skill > subskill > (items)
#
# A skill is an action over a knowledge structure, so a skill points at the concepts it uses.
OBJECTIVE_LEVELS = ("learning_outcome", "competency", "skill", "subskill")
LEVEL_ORDER = {lvl: i for i, lvl in enumerate(OBJECTIVE_LEVELS)}
ITEM_LEVELS = ("skill", "subskill")           # what an item may be evidence for, directly
KNOWLEDGE_TYPES = ("concept", "fact", "principle", "procedure", "representation")
# Concept kinds need different example arrangements, so the kind is recorded rather than assumed.
CONCEPT_KINDS = ("class", "property", "relational", "comparative", "structural")
RESPONSE_CLASSES = ("point", "choice", "name", "produce", "explain", "construct")
# The same six words serve as the `response` demand axis (DEMAND_SCALES), in this order from
# lightest to heaviest. One vocabulary, so a skill's response class and a stage's response
# demand can be compared directly.

# A performance statement needs a verb the learner can be seen doing. These are the verbs the
# house style accepts; a statement with none of them is a topic, not a performance.
PERFORMANCE_VERBS = {
    "decide", "write", "draw", "name", "identify", "recognise", "recognize", "classify", "sort",
    "match", "compare", "order", "place", "locate", "mark", "shade", "colour", "color", "circle",
    "tick", "count", "measure", "find", "produce", "generate", "calculate", "compute", "add",
    "subtract", "multiply", "divide", "round", "expand", "factorise", "factorize", "simplify",
    "solve", "rewrite", "transform", "convert", "complete", "fill", "label", "explain", "justify",
    "show", "state", "give", "say", "select", "choose", "check", "judge", "determine", "work",
    "read", "list", "describe", "estimate", "predict", "build", "make", "answer", "apply", "use",
    "square", "cube", "double", "halve", "triple", "cut", "fold", "split", "separate", "group",
    "arrange", "join", "plot", "sketch", "copy", "continue", "extend", "correct", "fix", "prove",
    "test", "sum", "total", "share", "change", "reduce", "increase", "point", "underline",
    "highlight", "cross", "put", "tell", "distinguish", "differentiate", "spot", "notice",
}
# Openings that describe a state of knowing rather than an observable performance.
KNOWING_OPENERS = ("know", "knows", "understand", "understands", "be aware", "appreciate",
                   "realise", "realize", "be familiar", "grasp", "learn", "learns", "remember")


# A third level, between the curriculum's objects and the delivered sheet.
#
#   curriculum:           learning outcome > competency > skill > subskill
#   instructional design: skill analysis > instructional TARGET > instructional UNIT > sequences
#   delivery:             lesson, worksheet, activity, assessment
#
# The atomic object is the TARGET: the one new relation or operation being established now.
# A skill may need several targets — "select and use a property to simplify an expression" needs
# inverses, identity, commutativity, associativity and the choice among them — and a target may
# sit below a skill rather than beside it. A UNIT is the designed sequence that establishes one
# target and begins to generalise it: target + communication sequence + response + test.
#
# A lesson is a time container and a worksheet is a delivery format. Neither is a unit of
# instruction, and neither should be allowed to define one.
INSTRUCTIONAL_PHASES = ("establish", "expand", "integrate")
TARGET_KINDS = (
    "discrimination",   # tell this from that
    "relationship",     # a and -a sum to zero
    "operation",        # given p/q, produce q/p
    "label",            # a name for a relationship the learner already acts on
    "response",         # a new way of answering for a capability already held
    "conditional",      # if the denominator is zero, this is not a rational number
)
# Where each difficulty stage sits in establish -> expand -> integrate. D1-D5 are not five
# skills and not five difficulties: they are instructional conditions on one capability.
STAGE_PHASE = {"D1": "establish", "D2": "expand", "D3": "expand", "D4": "integrate", "D5": "integrate"}


# A misconception is not a wrong answer. It is a systematic but incorrect generalisation,
# relationship or operation that CONTROLS responses across a class of examples, and it earns the
# name only by predicting a pattern on new items. The closest term in the source is a misrule.
#
# Three different things get called "misconception" and they need different remedies:
MISCONCEPTION_KINDS = (
    "misrule",          # the wrong determining rule: "anything that moves is a vehicle"
    "stipulation",      # the right rule over too narrow a range: "segments are horizontal"
    "false_operation",  # the learner performs an unintended operation the instruction implied
)
MISCONCEPTION_STATUS = ("candidate", "confirmed")

# What a wrong answer may actually be. One error does not identify any of these on its own; the
# point of the list is to stop every wrong answer being filed as a misconception.
ERROR_KINDS = (
    "isolated",             # one wrong response, cause unknown
    "knowledge_gap",        # a needed fact or concept is simply not there
    "discrimination",       # relevantly different cases are not being told apart
    "response_production",  # knows what is wanted, cannot produce it correctly
    "candidate_misrule",    # the error suggests a systematic wrong rule
    "confirmed_misrule",    # the same rule predicts responses across probes
    "stipulation",          # correct rule, range too narrow
    "false_operation",      # an unintended operation is being carried out
    "context_dependent",    # available in one context, not in another
)

# Wording that describes a difficulty instead of stating a rule. "Struggles with reciprocals"
# predicts nothing and cannot be probed; "when a negative fraction is inverted the sign
# disappears" predicts an answer for every new item.
DESCRIPTION_OPENERS = (
    "struggles", "struggle", "misunderstands", "misunderstand", "does not understand",
    "doesn't understand", "has trouble", "has difficulty", "is confused", "is weak",
    "cannot", "can't", "fails to", "is careless", "makes mistakes", "poor at", "weak at",
    "does not know", "doesn't know", "is unable",
)
# Marks that a statement says what the learner actually does or answers, so it predicts.
PREDICTION_MARKERS = (
    "writes", "write", "gives", "give", "answers", "answer", "says", "say", "counts", "count",
    "becomes", "become", "goes to", "expects", "expect", "treats", "treat", "reads", "read",
    "adds", "add", "drops", "drop", "picks", "pick", "chooses", "choose", "→", "->", "so ",
    "accepts", "accept", "believes", "believe", "thinks", "think", "applies", "apply",
    "ignores", "ignore", "uses", "use", "pastes", "paste", "rejects", "reject",
)


# A visual is used when its features perform an instructional job, and "image" is not one
# field. The role says what the drawing is FOR; `perceives` finishes the sentence "without this
# visual the learner would have greater difficulty perceiving or producing ___". A figure that
# cannot finish it is decoration, and the source treats decoration as no category at all.
VISUAL_ROLES = (
    "example",             # instantiates the concept or discrimination
    "minimum_difference",  # makes the critical difference observable, beside its partner
    "sameness_variation",  # varies what does not matter while the concept stays
    "prompt",              # temporarily makes a relevant feature easier to notice; fades
    "representation",      # a model of a relationship or structure (number line, ten frame)
    "fact_system",         # a spatial display of related facts: a table, a hierarchy
    "response_surface",    # where the learner acts: shades, draws, marks (the paper manipulative)
    "decorative",          # no instructional function: flagged, never required
)
# Presentational features a figure carries that have nothing to do with the concept. If any of
# them predicts the answer across a section, a learner can score without reading the mathematics.
PRESENTATIONAL_FIGURE_KEYS = ("width_mm", "diameter_mm", "bar_height_mm", "cell_mm", "dots", "caption")


def path_orientation(fig: dict) -> str | None:
    """H, V or D for a path drawn between `a` and `b`; None for anything else."""
    try:
        (ax, ay), (bx, by) = fig["a"], fig["b"]
    except (KeyError, TypeError, ValueError):
        return None
    if abs(float(ay) - float(by)) < 0.05:
        return "H"
    if abs(float(ax) - float(bx)) < 0.05:
        return "V"
    return "D"


def presentational_features(fig: dict) -> list[tuple[str, str]]:
    """(feature, value) pairs that describe how a figure LOOKS rather than what it shows."""
    out = []
    for k in PRESENTATIONAL_FIGURE_KEYS:
        if k in fig:
            out.append((k, str(fig[k])))
    if fig.get("type") == "path":
        o = path_orientation(fig)
        if o:
            out.append(("orientation", o))
        if "labels" in fig:
            out.append(("labelled", "yes" if fig.get("labels") else "no"))
    return out


def declares_visual_roles(spec: dict) -> bool:
    return any(isinstance(f, dict) and f.get("role") for f in (spec.get("figures") or {}).values())


def objective_level(o) -> str:
    return (o.get("level") or "skill") if isinstance(o, dict) else "skill"


def declares_misconception_model(spec: dict) -> bool:
    """True when the sheet has opted in to the fuller misconception record."""
    return any(isinstance(m, dict) and (m.get("kind") or m.get("predicts") or m.get("status"))
               for m in spec.get("misconceptions") or [])


def preskill_targets(spec: dict) -> dict:
    """Everything a `preskills` reference may point at, id -> display text.

    A preskill is a subskill the sheet leans on. It is declared once: as a `subskill`-level
    objective when an item on the sheet gates it, or as a top-level `preskills[]` entry when it is
    assumed and not checked here. Objectives at any level are accepted too, since a target may
    lean on a skill the same sheet also practises.
    """
    out = {}
    for p in spec.get("preskills") or []:
        if isinstance(p, dict) and p.get("id"):
            out[p["id"]] = str(p.get("text") or p["id"])
    for o in spec.get("objectives") or []:
        if isinstance(o, dict) and o.get("id"):
            out[o["id"]] = str(o.get("text") or o["id"])
    return out


def units_by_id(spec: dict) -> dict:
    return {u["id"]: u for u in spec.get("instructional_units") or []
            if isinstance(u, dict) and u.get("id")}


def declares_units(spec: dict) -> bool:
    """True when the sheet says which instructional targets it serves."""
    return bool(units_by_id(spec))


def declares_levels(spec: dict) -> bool:
    """True when the sheet has opted in to the ontology by labelling any objective's level."""
    return any(isinstance(o, dict) and o.get("level") for o in spec.get("objectives") or [])

# Difficulty is not a property of a question. The same item is easy or hard depending on
# what the learner already has, what surrounds it, and how much support is present. So the
# sheet records two separate things: the STAGE (what job this part of the ladder does) and
# the DEMANDS (which conditions make it hard). "Hard" then has a reason attached.
STAGES = ("D1", "D2", "D3", "D4", "D5")
STAGE_PURPOSE = {
    "D1": "establish: the learner meets the discrimination with the relevant feature made plain",
    "D2": "fade: the same knowledge with the temporary support removed",
    "D3": "vary: irrelevant features change, near transfer, close non-examples",
    "D4": "integrate: other known tasks interleave and competitors get more similar",
    "D5": "transfer: a new setting or representation, support at zero",
}
# Each scale runs from the least demanding to the most. Support is the one that falls as
# difficulty rises; every other axis rises. That asymmetry is what MULTI_AXIS_JUMP uses.
DEMAND_SCALES = {
    "support": ("none", "low", "medium", "high"),
    "interference": ("none", "one", "several", "mixed"),
    "similarity": ("low", "medium", "high"),
    # the ordered form of RESPONSE_CLASSES: naming is the lightest production, constructing the heaviest
    "response": ("point", "choice", "name", "produce", "explain", "construct"),
    "variation": ("none", "some", "wide"),
    "transfer": ("none", "near", "wide"),
}
SUPPORT_FALLS = "support"  # more support means an easier item, so its axis is read backwards
SCAFFOLD_KINDS = (
    "perceptual",      # make the relevant feature easier to notice
    "concept",         # recall the defining relationship
    "procedural",      # carry out the steps
    "response",        # produce the answer (a sentence frame)
    "language",        # understand the wording
    "context",         # reduce interference: group like items together
    "representational",  # a cleaner stand-in for the real thing
)


def demand_rank(axis: str, value) -> int | None:
    """Position of a demand value on its scale, or None if it is not a known value."""
    scale = DEMAND_SCALES.get(axis)
    if not scale or not isinstance(value, str):
        return None
    v = value.strip().lower()
    return scale.index(v) if v in scale else None


def harder_axes(before: dict, after: dict) -> list[str]:
    """Which demand axes got harder between two stages. Support counts when it falls."""
    moved = []
    for axis in DEMAND_SCALES:
        a, b = demand_rank(axis, (before or {}).get(axis)), demand_rank(axis, (after or {}).get(axis))
        if a is None or b is None:
            continue
        if (a > b) if axis == SUPPORT_FALLS else (b > a):
            moved.append(axis)
    return moved
ANSWER_SPACE_KINDS = ("none", "inline", "box", "lines", "grid", "dots")
PROVENANCE_STATUS = ("draft", "reviewed_prototype")
ALIGNMENT_STATUS = ("verified_by_user", "unverified")
PAGE_SIZES = ("A4", "Letter")

ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,39}$")

# House policy for reading load by grade band. Proposed limits, not a measured reading level.
BAND_PROFILE = {
    "early": {"grades": (1, 2), "max_words": 8, "body_pt": 15, "line_mm": 12, "box_mm": 22, "time_factor": 1.6},
    "primary": {"grades": (3, 5), "max_words": 12, "body_pt": 13, "line_mm": 10, "box_mm": 18, "time_factor": 1.25},
    "middle": {"grades": (6, 8), "max_words": 16, "body_pt": 12, "line_mm": 9, "box_mm": 16, "time_factor": 1.0},
    "secondary": {"grades": (9, 12), "max_words": 22, "body_pt": 11, "line_mm": 8, "box_mm": 14, "time_factor": 0.9},
}
# Minutes a typical learner needs per item type before the band factor. Prototype policy.
ITEM_MINUTES = {
    "mcq": 0.75, "true_false": 0.5, "numeric": 1.0, "short_answer": 1.25, "fill_blank": 1.0, "match": 2.0,
    "order": 1.5, "classify": 2.0, "table_fill": 2.5, "label_figure": 1.5, "draw": 3.0, "show_work": 3.0,
    "long_answer": 5.0,
}


class SpecError(ValueError):
    pass


def band(grade: int) -> str:
    for name, prof in BAND_PROFILE.items():
        lo, hi = prof["grades"]
        if lo <= int(grade) <= hi:
            return name
    return "secondary"


def load(path: str | Path) -> tuple[dict, Path]:
    p = Path(path)
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SpecError(f"spec not found: {p}")
    except json.JSONDecodeError as e:
        raise SpecError(f"{p.name} is not valid JSON: line {e.lineno} col {e.colno}: {e.msg}")
    if not isinstance(data, dict):
        raise SpecError("spec must be a JSON object")
    return data, p.parent


def normalise(spec: dict) -> dict:
    """Fill defaults without changing meaning. Returns a deep copy."""
    s = copy.deepcopy(spec)
    s.setdefault("spec_version", SPEC_VERSION)
    s.setdefault("subtitle", "")
    s.setdefault("language", "en")
    s.setdefault("page", {})
    s["page"].setdefault("size", "A4")
    s["page"].setdefault("orientation", "portrait")
    s.setdefault("learner_fields", ["Name", "Class", "Date"])
    s.setdefault("purpose", "independent_practice")
    s.setdefault("instructions", [])
    s.setdefault("objectives", [])
    s.setdefault("misconceptions", [])
    s.setdefault("sources", [])
    s.setdefault("figures", {})
    s.setdefault("items", [])
    s.setdefault("numbering", "continuous")
    s.setdefault("show_marks", False)
    s.setdefault("justifications", {})
    s.setdefault("labels", {})
    s.setdefault("example_sets", [])
    s.setdefault("preskills", [])
    for i, p in enumerate(s["preskills"]):
        if isinstance(p, dict) and not p.get("id"):
            p["id"] = f"P{i + 1}"
    s.setdefault("knowledge", [])
    s.setdefault("instructional_units", [])
    s.setdefault("difficulty_plan", {})
    if isinstance(s["difficulty_plan"], dict):
        s["difficulty_plan"].setdefault("stages", [])
        s["difficulty_plan"].setdefault("scaffolds", [])
        s["difficulty_plan"].setdefault("if_they_fail", [])
    s.setdefault("key_extras", {})
    s.setdefault("provenance", {})
    s["provenance"].setdefault("status", "draft")
    if isinstance(s.get("instructions"), str):
        s["instructions"] = [s["instructions"]]
    items = s["items"]
    if not s.get("sections"):
        s["sections"] = [{"id": "S1", "title": "", "items": [it.get("id") for it in items if isinstance(it, dict)]}]
    for sec in s["sections"]:
        if isinstance(sec, dict):
            sec.setdefault("title", "")
            sec.setdefault("instructions", "")
            sec.setdefault("items", [])
            sec.setdefault("columns", 1)
            sec.setdefault("page_break_before", False)
    for it in items:
        if not isinstance(it, dict):
            continue
        it.setdefault("objective_ids", [])
        it.setdefault("figure_ids", [])
        it.setdefault("difficulty", "core")
        it.setdefault("role", "practice")
        it.setdefault("marks", 1)
        it.setdefault("accept", [])
        it.setdefault("error_notes", [])
        it.setdefault("source_ids", [])
        it.setdefault("answer_space", default_answer_space(it))
    stage_of = {}
    for st in (s.get("difficulty_plan") or {}).get("stages") or []:
        if isinstance(st, dict) and st.get("section") and st.get("stage"):
            stage_of[st["section"]] = st["stage"]
    for sec in s["sections"]:
        if isinstance(sec, dict) and sec.get("id") in stage_of:
            for iid in sec.get("items") or []:
                it = next((x for x in items if isinstance(x, dict) and x.get("id") == iid), None)
                if it is not None:
                    it.setdefault("stage", stage_of[sec["id"]])
    return s


def default_answer_space(item: dict) -> dict:
    """Types that draw their own response area (boxes, brackets, blanks) get `none`;
    an extra "Answer:" line under them is a second place to write the same thing."""
    t = item.get("type")
    if t in ("mcq", "true_false", "match", "classify", "order", "label_figure", "fill_blank"):
        return {"kind": "none"}
    if t in ("numeric", "short_answer"):
        return {"kind": "inline"}
    if t == "show_work":
        return {"kind": "box", "height_mm": 35}
    if t == "draw":
        return {"kind": "box", "height_mm": 45}
    if t == "long_answer":
        return {"kind": "lines", "lines": 4}
    if t == "table_fill":
        return {"kind": "none"}
    return {"kind": "inline"}


def items_by_id(spec: dict) -> dict:
    return {it.get("id"): it for it in spec.get("items", []) if isinstance(it, dict)}


def blanks_in(text: str) -> int:
    return len(re.findall(r"_{4,}", text or ""))


def learner_texts(item: dict) -> list[tuple[str, str]]:
    """Every string a learner will see for this item, with a field label."""
    out = []
    for k in ("stem", "stem_alt", "follow_up", "instructions"):
        if item.get(k):
            out.append((k, item[k]))
    for o in item.get("options") or []:
        if isinstance(o, dict) and o.get("text") is not None:
            out.append(("option", str(o["text"])))
    for k in ("left", "right", "values", "categories", "elements"):
        for v in item.get(k) or []:
            out.append((k, str(v)))
    for k in ("blanks", "prompts"):
        for v in item.get(k) or []:
            out.append((k, str(v)))
    tbl = item.get("table")
    if isinstance(tbl, dict):
        for h in tbl.get("headers") or []:
            out.append(("table", str(h)))
        for r in tbl.get("rows") or []:
            for c in r:
                if c is not None:
                    out.append(("table", str(c)))
    return out


def key_texts(item: dict) -> list[tuple[str, str]]:
    out = []
    diagnostic = item.get("diagnostic_check")
    if isinstance(diagnostic, dict):
        for field in ("tests", "does_not_test", "follow_up"):
            if diagnostic.get(field):
                out.append(("diagnostic_note", str(diagnostic[field])))
    a = item.get("answer")
    if isinstance(a, list):
        for v in a:
            out.append(("answer", str(v)))
    elif a is not None:
        out.append(("answer", str(a)))
    for v in item.get("accept") or []:
        out.append(("accept", str(v)))
    if item.get("key_note"):
        out.append(("key_note", str(item["key_note"])))
    if item.get("rubric"):
        out.append(("rubric", str(item["rubric"])))
    for e in item.get("error_notes") or []:
        for k in ("looks_like", "means", "respond"):
            if e.get(k):
                out.append(("error_note", str(e[k])))
    return out


def resolve_mcq_answer(item: dict) -> dict | None:
    opts = item.get("options") or []
    a = item.get("answer")
    for o in opts:
        if isinstance(o, dict) and (o.get("id") == a or (a is not None and str(o.get("text")) == str(a))):
            return o
    return None


def answer_display(item: dict) -> str:
    t = item.get("type")
    a = item.get("answer")
    if t == "mcq":
        o = resolve_mcq_answer(item)
        return f"({o.get('id')}) {o.get('text')}" if o else str(a)
    if t == "true_false":
        return str(a).capitalize() if isinstance(a, str) else ("True" if a else "False")
    if t == "match":
        return "; ".join(f"{l} → {r}" for l, r in (a or []))
    if t in ("order", "fill_blank", "label_figure", "classify"):
        if isinstance(a, dict):
            return "; ".join(f"{k}: {', '.join(map(str, v))}" for k, v in a.items())
        return ", ".join(map(str, a)) if isinstance(a, list) else str(a)
    if t == "table_fill":
        if isinstance(a, list):
            return "; ".join(", ".join("" if c is None else str(c) for c in r) for r in a)
        return str(a)
    if a is None:
        return "(see note)"
    return str(a)


# ------------------------------------------------------------ template items
_VAR = re.compile(r"\{([A-Za-z_][A-Za-z0-9_]*)\}")
_EVAL = re.compile(r"\{=\s*(?:(auto|decimal|mixed|integer|fraction)\s*:)?\s*([^{}]+?)\s*\}")
_CMP = re.compile(r"(<=|>=|==|!=|<|>)")


def has_templates(spec: dict) -> bool:
    return any(isinstance(it, dict) and it.get("generator") for it in spec.get("items", []))


def _draw_vars(gen: dict, rng: random.Random) -> dict:
    out = {}
    for name, rule in (gen.get("vars") or {}).items():
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
            raise SpecError(f"generator variable {name!r} is not a valid name")
        if isinstance(rule, list) and len(rule) == 2 and all(isinstance(x, int) for x in rule):
            out[name] = Fraction(rng.randint(rule[0], rule[1]))
        elif isinstance(rule, dict) and "choices" in rule:
            choice = rng.choice(rule["choices"])
            f = oracle.parse_value(choice)
            out[name] = f if f is not None else choice
        elif isinstance(rule, dict) and "range" in rule:
            lo, hi = (Fraction(oracle._to_fraction(x)) for x in rule["range"])
            step = Fraction(oracle._to_fraction(rule.get("step", 1)))
            n = int((hi - lo) / step)
            out[name] = lo + step * rng.randint(0, max(0, n))
        elif isinstance(rule, dict) and "expr" in rule:
            out[name] = oracle.evaluate(rule["expr"], out)
        else:
            raise SpecError(f"generator variable {name!r} needs [min,max], {{choices}}, {{range,step}} or {{expr}}")
    return out


def _constraints_ok(gen: dict, env: dict) -> bool:
    for c in gen.get("constraints") or []:
        parts = _CMP.split(c, maxsplit=1)
        if len(parts) != 3:
            raise SpecError(f"constraint {c!r} needs one comparison operator")
        left, op, right = parts
        a, b = oracle.evaluate(left, env), oracle.evaluate(right, env)
        ok = {"<": a < b, "<=": a <= b, ">": a > b, ">=": a >= b, "==": a == b, "!=": a != b}[op]
        if not ok:
            return False
    return True


def _typeset(s: str) -> str:
    """Use a real minus sign for negative numbers in learner-facing text (the oracle reads both)."""
    return re.sub(r"(?<![\w)])-(?=\d)", "−", s)


def _fmt_var(v) -> str:
    return _typeset(oracle.format_value(v)) if isinstance(v, Fraction) else str(v)


def substitute(obj, env: dict, default_format: str = "auto"):
    """Replace {var} and {= expr} inside every string of obj (recursively)."""
    if isinstance(obj, str):
        def _var(m):
            if m.group(1) == "auto":
                return "{auto}"  # filled from the check after substitution
            if m.group(1) not in env:
                raise SpecError(f"unknown template variable {{{m.group(1)}}}")
            return _fmt_var(env[m.group(1)])

        def _ev(m):
            fmt = m.group(1) or default_format
            return _typeset(oracle.format_value(oracle.evaluate(m.group(2), env), fmt))

        s = _EVAL.sub(_ev, obj)
        s = _VAR.sub(_var, s)
        return s
    if isinstance(obj, list):
        return [substitute(v, env, default_format) for v in obj]
    if isinstance(obj, dict):
        return {k: substitute(v, env, default_format) for k, v in obj.items()}
    return obj


def instantiate(spec: dict, seed: int = 1, max_tries: int = 300) -> dict:
    """Return a copy with every template item drawn concretely (deterministic per seed)."""
    s = copy.deepcopy(spec)
    rng = random.Random(seed)
    figures = s.get("figures") or {}
    for it in s.get("items", []):
        gen = it.get("generator") if isinstance(it, dict) else None
        if not gen:
            continue
        env = None
        for _ in range(max_tries):
            cand = _draw_vars(gen, rng)
            if _constraints_ok(gen, cand):
                env = cand
                break
        if env is None:
            raise SpecError(f"item {it.get('id')}: no variable draw satisfied the constraints in {max_tries} tries")
        fmt = it.get("answer_format", "auto")
        keep = {k: v for k, v in it.items() if k != "generator"}
        new = substitute(keep, env, fmt)
        check = new.get("check")
        if isinstance(check, dict) and check.get("type") == "arithmetic" and (new.get("answer") in (None, "{auto}", "auto")):
            new["answer"] = _typeset(oracle.format_value(oracle.evaluate(check["expression"]), fmt))
        new["generated_from"] = {"seed": seed, "vars": {k: _fmt_var(v) for k, v in env.items()}}
        it.clear()
        it.update(new)
        for fid in new.get("figure_ids") or []:
            if fid in figures:
                figures[fid] = substitute(figures[fid], env, fmt)
    return s


def _item_minutes(it: dict) -> float:
    t = it.get("type")
    if t == "long_answer":
        lines = int((it.get("answer_space") or {}).get("lines", 4) or 4)
        return 1.0 + 0.9 * lines
    if t in ("mcq", "true_false") and it.get("follow_up"):
        return ITEM_MINUTES[t] + 0.75
    return ITEM_MINUTES.get(t, 1.5)


def estimate_minutes(spec: dict) -> float:
    factor = BAND_PROFILE[band(spec.get("grade", 6))]["time_factor"]
    return round(sum(_item_minutes(it) for it in spec.get("items", []) if isinstance(it, dict)) * factor, 1)


def slug(text: str) -> str:
    return re.sub(r"[^A-Za-z0-9]+", "_", str(text)).strip("_")[:60] or "worksheet"
