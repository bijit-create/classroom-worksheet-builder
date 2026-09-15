"""Optional, explicit evidence contracts for the 1.8 trial.

These checks test declared relationships, not learner mastery or source fidelity.
"""
import html
import re

from . import oracle


def retained_support(spec):
    """Only a complete aided-use declaration can waive local fading requirements."""
    policy = spec.get("support_policy")
    if not isinstance(policy, dict) or policy.get("mode") != "aided_practice":
        return set()
    ids = policy.get("permitted_scaffolds")
    if (not isinstance(ids, list) or not all(isinstance(s, str) for s in ids)
            or not all(isinstance(policy.get(k), str) and policy[k].strip()
                       for k in ("evidence_claim", "limits"))):
        return set()
    return set(ids)


def support_policy(spec, rep):
    if "support_policy" not in spec:
        return
    p = spec["support_policy"]
    if not isinstance(p, dict) or p.get("mode") not in ("aided_practice", "unaided_evidence"):
        rep.add("SUPPORT_POLICY_SHAPE", "ERROR", "spec", "support_policy needs mode aided_practice or unaided_evidence")
        return
    for k in ("evidence_claim", "limits"):
        if not isinstance(p.get(k), str) or not p[k].strip():
            rep.add("SUPPORT_POLICY_SHAPE", "ERROR", "spec", f"support_policy needs {k}")
    ids = p.get("permitted_scaffolds", [])
    if not isinstance(ids, list) or not all(isinstance(s, str) for s in ids):
        rep.add("SUPPORT_POLICY_SHAPE", "ERROR", "spec", "permitted_scaffolds must be a list of scaffold ids")
        return
    plan = spec.get("difficulty_plan") or {}
    scaffolds = (plan.get("scaffolds") or []) if isinstance(plan, dict) else []
    if not isinstance(scaffolds, list):
        return  # the difficulty-plan validator reports the malformed list
    known = {s.get("id") for s in scaffolds if isinstance(s, dict)}
    for sid in ids:
        if sid not in known:
            rep.add("SUPPORT_POLICY_REF", "ERROR", "spec", f"unknown permitted scaffold {sid!r}")
    if p["mode"] == "unaided_evidence" and ids:
        rep.add("SUPPORT_POLICY_CONTRADICTION", "ERROR", "spec", "unaided evidence cannot permit retained scaffolds")
    if p["mode"] == "aided_practice":
        rep.add("AIDED_EVIDENCE", "INFO", "spec", "Results support only the declared aided performance; unaided performance is not established")
    retained_items = {iid for s in scaffolds if isinstance(s, dict) and s.get("id") in retained_support(spec)
                      for iid in s.get("on_items", [])}
    sections = {s["id"]: set(s.get("items", [])) for s in spec["sections"]}
    if isinstance(plan, dict):
        for stage in plan.get("stages") or []:
            if (isinstance(stage, dict) and (stage.get("demands") or {}).get("support") == "none"
                    and sections.get(stage.get("section"), set()) & retained_items):
                rep.add("SUPPORT_POLICY_CONTRADICTION", "ERROR", "spec", "A stage claiming no support contains retained help")
    for unit in spec.get("instructional_units") or []:
        if isinstance(unit, dict) and retained_items.intersection(unit.get("test_items") or []):
            rep.add("SUPPORT_POLICY_CONTRADICTION", "ERROR", "spec", "A unit's unprompted test contains retained help")


def aided_section(spec, section_id):
    """A retained scaffold elsewhere cannot excuse this section's support claim."""
    retained = retained_support(spec)
    section = next((s for s in spec["sections"] if s.get("id") == section_id), {})
    items = set(section.get("items", []))
    relevant = [s for s in (spec.get("difficulty_plan") or {}).get("scaffolds") or []
                if isinstance(s, dict) and items.intersection(s.get("on_items", []))]
    return bool(relevant) and all(s.get("id") in retained for s in relevant)


def cue(sc, rep, loc):
    mechanism = str(sc.get("mechanism", ""))
    role = sc.get("cue_role")
    if role is not None and role not in ("relevant_feature", "answer_code"):
        rep.add("CUE_ROLE", "ERROR", loc, "cue_role must be relevant_feature or answer_code")
    if role == "answer_code":
        rep.add("SCAFFOLD_IRRELEVANT_CUE", "ERROR", loc, "The cue identifies the answer instead of directing attention to the target feature")
    colour = re.search(r"\b(colou?r|red|green|blue|yellow)\b", mechanism, re.I)
    if colour:
        if role is None:
            rep.add("CUE_REVIEW_REQUIRED", "WARN", loc, "Colour alone does not establish leakage. Declare cue_role, relevant_feature and cue_rationale; review what the cue reveals")
        elif role == "relevant_feature":
            if not isinstance(sc.get("cue_rationale"), str) or not sc["cue_rationale"].strip():
                rep.add("CUE_RATIONALE", "ERROR", loc, "Explain why this emphasis preserves the decision the learner must make")
        rep.add("COLOUR_PRINT_REVIEW", "WARN", loc, "The built-in figures print in monochrome. Use a monochrome equivalent or verify the supplied visual at print size")


def diagnostics(spec, rep, expected_from_check):
    for item in spec["items"]:
        if "diagnostic_check" not in item:
            continue
        d = item["diagnostic_check"]
        loc = f"item:{item['id']}"
        if not isinstance(d, dict):
            rep.add("DIAGNOSTIC_SHAPE", "ERROR", loc, "diagnostic_check must be an object")
            continue
        for field in ("tests", "does_not_test", "follow_up"):
            if not isinstance(d.get(field), str) or not d[field].strip():
                rep.add("DIAGNOSTIC_SHAPE", "ERROR", loc, f"diagnostic_check needs {field}")
        alternatives = d.get("alternatives")
        if (not isinstance(alternatives, list) or not alternatives
                or any(not isinstance(a, dict) or not isinstance(a.get("id"), str)
                       or not a["id"].strip() or not isinstance(a.get("expression"), str)
                       for a in alternatives)):
            rep.add("DIAGNOSTIC_SHAPE", "ERROR", loc, "alternatives needs labelled {id, expression} records")
            continue
        if len({a["id"] for a in alternatives}) != len(alternatives):
            rep.add("DIAGNOSTIC_SHAPE", "ERROR", loc, "alternative ids must be unique within the item")
        try:
            # Reuse the item's existing oracle check, so there is no second 'correct answer'.
            expected, kind = expected_from_check(spec, item)
            if kind != "number":
                raise ValueError("trial diagnostic checks require a numeric item check")
            values = []
            for a in alternatives:
                value = oracle.evaluate(a["expression"])
                if oracle.values_equal(value, expected):
                    rep.add("DIAGNOSTIC_COLLISION", "ERROR", loc,
                            f"{a['id']} predicts the correct answer here; this item cannot distinguish that rule")
                for previous, previous_value in values:
                    if oracle.values_equal(value, previous_value):
                        rep.add("DIAGNOSTIC_AMBIGUITY", "WARN", loc,
                                f"{a['id']} and {previous} predict the same response; use a separating follow-up")
                values.append((a["id"], value))
            rep.add("DIAGNOSTIC_SCOPE", "INFO", loc, "Computed predictions concern this numeric instance only; the stem, faulty-rule meaning and learner interpretation still need review")
        except (oracle.OracleError, ValueError, TypeError, KeyError, ZeroDivisionError, OverflowError) as exc:
            rep.add("DIAGNOSTIC_UNCHECKABLE", "ERROR", loc, f"Cannot compute diagnostic predictions: {exc}")


def teacher_block(spec):
    """Teacher-only content; no raw expression is presented as a learner observation."""
    esc = lambda x: html.escape(str(x))
    out = []
    p = spec.get("support_policy")
    if isinstance(p, dict):
        out.append('<div class="keyblock"><h3>What this sheet can show</h3>')
        out.append(f'<p>{esc(p.get("evidence_claim", ""))}</p><p><b>Limits:</b> {esc(p.get("limits", ""))}</p></div>')
    records = [i for i in spec["items"] if isinstance(i.get("diagnostic_check"), dict)]
    if records:
        out.append('<div class="keyblock"><h3>Diagnostic evidence and follow-up</h3><p>Predictions are hypotheses, not observed learner beliefs.</p>')
        for item in records:
            d = item["diagnostic_check"]
            out.append(f'<p><b>{esc(item["id"])}</b> — {esc(d.get("tests", ""))}<br><b>Does not test:</b> {esc(d.get("does_not_test", ""))}<br><b>Check next:</b> {esc(d.get("follow_up", ""))}</p>')
        out.append('</div>')
    return "".join(out)
