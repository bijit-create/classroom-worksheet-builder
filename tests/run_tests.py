#!/usr/bin/env python3
"""Defect tests for classroom-worksheet-builder scripts.

    python tests/run_tests.py

Every validator rule is tested by planting the fault it should catch. The
worked examples must validate, render, and pass the leak scan. Stdlib only.
"""
from __future__ import annotations

import copy
import json
import re
import sys
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from wslib import checks, figures, markup, oracle, render, spec as S  # noqa: E402

EXAMPLES = sorted((ROOT / "skills" / "plan-worksheet" / "references" / "worked_examples").glob("*.json"))


def load(name: str) -> dict:
    return json.loads((ROOT / "skills" / "plan-worksheet" / "references" / "worked_examples" / name).read_text(encoding="utf-8"))


def codes(spec: dict, severity: str | None = None) -> set[str]:
    rep, _ = checks.validate(spec)
    return {f.code for f in rep.findings if severity is None or f.severity == severity}


def item(spec: dict, iid: str) -> dict:
    return next(i for i in spec["items"] if i["id"] == iid)


class WorkedExamples(unittest.TestCase):
    def test_examples_exist(self):
        self.assertGreaterEqual(len(EXAMPLES), 4)

    def test_examples_validate_render_and_do_not_leak(self):
        for path in EXAMPLES:
            with self.subTest(example=path.name):
                spec = json.loads(path.read_text(encoding="utf-8"))
                rep, norm = checks.validate(spec, path.parent)
                self.assertTrue(rep.passed, f"{path.name}: {[f for f in rep.to_dict()['findings'] if f['severity'] == 'ERROR']}")
                self.assertEqual(rep.count("WARN"), 0, f"{path.name} has open warnings: {[f.code for f in rep.findings if f.severity == 'WARN']}")
                learner = render.render_learner(norm, path.parent)
                key = render.render_key(norm, path.parent, rep.to_dict(), {"generated_at": "t", "spec_sha256": "x" * 64})
                self.assertEqual(render.leak_scan(learner, norm), [])
                key_text = render._visible_text(key)
                numbers = self._printed_numbers(norm)
                for it in norm["items"]:
                    if it.get("key_note"):
                        self.assertNotIn(it["key_note"][:30].lower(), render._visible_text(learner))
                    # every item is traceable on the key: by its own id, or by the printed
                    # question number when the id is just that number (Q7 -> 7)
                    n = numbers[it["id"]]
                    traceable = str(it["id"]) in key or str(it["id"]).lower() in (f"q{n}", str(n))
                    self.assertTrue(traceable, f"{path.name}: {it['id']} not traceable on the key")
                    self.assertIn(f">{n}<", key.replace("<br>", "<"))
                self.assertNotIn("probes", render._visible_text(learner))

    @staticmethod
    def _printed_numbers(spec: dict) -> dict:
        by, n, out = S.items_by_id(spec), 0, {}
        for sec in spec["sections"]:
            if spec.get("numbering") == "per_section":
                n = 0
            for iid in sec.get("items") or []:
                if iid in by:
                    n += 1
                    out[iid] = n
        return out


class Oracle(unittest.TestCase):
    def test_exact_arithmetic(self):
        self.assertEqual(oracle.evaluate("3/4 + 1/8"), oracle.Fraction(7, 8))
        self.assertEqual(oracle.evaluate("0.1 + 0.2"), oracle.Fraction(3, 10))
        self.assertEqual(oracle.evaluate("1 1/2 × 2"), 3)
        self.assertEqual(oracle.evaluate("a - b", {"a": "−3", "b": 5}), -8)

    def test_rejects_unsafe_and_unknown(self):
        for bad in ["__import__('os')", "a.b", "(1,2)", "2**100", "print(1)", "[1]", "x"]:
            with self.assertRaises(oracle.OracleError, msg=bad):
                oracle.evaluate(bad)

    def test_values_and_units(self):
        self.assertTrue(oracle.values_equal("2/4", "1/2"))
        self.assertTrue(oracle.values_equal("₹1,250", "1250"))
        self.assertFalse(oracle.values_equal("5 cm", "5 m"))
        self.assertTrue(oracle.values_equal("−5 °C", "-5", unit="°C"))
        self.assertEqual(oracle.sort_values(["3/4", "1/2", "5/8"], "desc"), ["3/4", "5/8", "1/2"])
        self.assertEqual(oracle.format_value(oracle.Fraction(7, 2), "mixed"), "3 1/2")


class Figures(unittest.TestCase):
    SAMPLES = [
        {"type": "number_line", "min": 0, "max": 10, "points": [{"value": 3, "label": "A"}], "jumps": [{"from": 3, "to": 7}]},
        {"type": "fraction_bar", "parts": 4, "shaded": [1, 3]},
        {"type": "fraction_bar", "cuts": ["0.3"], "shaded": [0]},
        {"type": "fraction_circle", "parts": 3, "shaded": 2},
        {"type": "grid", "rows": 2, "cols": 5, "shaded": 3, "numbers": True},
        {"type": "base_ten", "hundreds": 1, "tens": 2, "ones": 3},
        {"type": "ten_frame", "filled": 6},
        {"type": "clock", "hour": 3, "minute": 30},
        {"type": "path", "kind": "ray", "a": [0.2, 0.5], "b": [0.8, 0.5], "labels": ["A", "B"]},
        {"type": "path", "kind": "polyline", "points": [[0.1, 0.1], [0.5, 0.9], [0.9, 0.1]], "closed": True},
        {"type": "polygon", "regular": {"sides": 6}, "labels": list("ABCDEF")},
        {"type": "angle", "degrees": 90, "labels": ["X", "O", "Y"]},
        {"type": "bar_chart", "categories": ["a", "b"], "values": [3, 5], "y_max": 6, "y_step": 2},
        {"type": "pictograph", "rows": [{"label": "x", "count": 7}], "per": 2},
        {"type": "tally", "count": 12},
        {"type": "shapes_row", "shapes": [{"kind": "star", "count": 4}, {"kind": "heart"}]},
        {"type": "money", "items": [{"kind": "note", "value": 10}, {"kind": "coin", "value": 2}]},
        {"type": "ruler", "length_cm": 6, "objects": [{"from_cm": 1, "to_cm": 4}]},
        {"type": "blank", "style": "grid"},
    ]

    def test_all_types_render_valid_svg(self):
        for fig in self.SAMPLES:
            with self.subTest(type=fig["type"]):
                self.assertEqual(figures.validate_figure(fig), [])
                svg = figures.render_figure(fig)
                ET.fromstring(svg)
                self.assertNotIn("<script", svg)

    def test_table_and_escaping(self):
        html = figures.render_figure({"type": "table", "headers": ["<b>", "y"], "rows": [["1", None]]})
        self.assertIn("&lt;b&gt;", html)
        self.assertIn("fillcell", html)

    def test_rejects_colour_unknown_and_bad_params(self):
        self.assertTrue(any("colour" in p for p in figures.validate_figure({"type": "fraction_bar", "parts": 2, "fill": "red"})))
        self.assertTrue(figures.validate_figure({"type": "pie"}))
        self.assertTrue(figures.validate_figure({"type": "fraction_bar", "parts": 2, "shaded": 3}))
        self.assertTrue(figures.validate_figure({"type": "path", "a": [1.5, 0], "b": [0, 0]}))
        self.assertTrue(figures.validate_figure({"type": "clock", "hour": 13}))
        self.assertTrue(figures.validate_figure({"type": "table", "headers": ["a", "b"], "rows": [["x"]]}))

    def test_facts(self):
        f = figures.figure_facts({"type": "fraction_bar", "parts": 4, "shaded": [0, 2]})
        self.assertEqual(f["shaded_fraction"], oracle.Fraction(1, 2))
        self.assertTrue(f["equal_parts"])
        self.assertFalse(figures.figure_facts({"type": "fraction_bar", "cuts": ["0.3"], "shaded": [0]})["equal_parts"])
        self.assertFalse(figures.figure_facts({"type": "path", "kind": "bent"})["is_segment"])
        self.assertEqual(figures.figure_facts({"type": "path", "kind": "line"})["endpoints"], 0)


class Defects(unittest.TestCase):
    """Each planted fault must be caught by the named code."""

    def setUp(self):
        self.g3 = load("g3_fractions_halves_quarters.json")
        self.g5 = load("g5_evs_water_states.json")
        self.g6 = load("g6_line_segments.json")

    def test_reference_is_clean(self):
        self.assertFalse(codes(self.g3, "ERROR"))

    def test_wrong_option_id(self):
        item(self.g3, "Q10")["answer"] = "z"
        self.assertIn("ANSWER_NOT_IN_OPTIONS", codes(self.g3, "ERROR"))

    def test_wrong_numeric_key(self):
        item(self.g3, "Q1")["answer"] = "1/4"
        self.assertIn("KEY_MISMATCH", codes(self.g3, "ERROR"))

    def test_key_mismatch_on_mcq(self):
        item(self.g3, "Q10")["answer"] = "b"
        self.assertIn("KEY_MISMATCH", codes(self.g3, "ERROR"))

    def test_two_correct_options(self):
        item(self.g3, "Q10")["options"][1]["text"] = "[[2/8]]"
        self.assertIn("DUP_CORRECT", codes(self.g3, "ERROR"))

    def test_duplicate_option_text(self):
        item(self.g3, "Q10")["options"][1]["text"] = "[[1/4]]"
        self.assertIn("DUP_OPTION", codes(self.g3, "ERROR"))

    def test_answer_leak_in_stem(self):
        item(self.g3, "Q1")["stem"] = "What fraction is shaded? It is 1/2."
        self.assertIn("ANSWER_LEAK", codes(self.g3, "ERROR"))

    def test_missing_figure(self):
        item(self.g3, "Q1")["figure_ids"] = ["NOPE"]
        self.assertIn("FIGURE_MISSING", codes(self.g3, "ERROR"))

    def test_unplaced_item(self):
        self.g3["sections"][0]["items"].remove("Q1")
        self.assertIn("ITEM_UNPLACED", codes(self.g3, "ERROR"))

    def test_no_answer_space(self):
        q = item(self.g3, "Q13")
        q["figure_ids"] = []
        q["answer_space"] = {"kind": "none"}
        self.assertIn("NO_ANSWER_SPACE", codes(self.g3, "ERROR"))

    def test_fill_blank_count(self):
        item(self.g5, "Q2")["answer"] = ["melts", "extra"]
        self.assertIn("FILL_BLANK_COUNT", codes(self.g5, "ERROR"))

    def test_match_identity(self):
        q = item(self.g5, "Q1")
        q["right"] = ["an ice cube", "water in a glass", "water vapour in the air", "a dry cloth"]
        self.assertIn("MATCH_IDENTITY", codes(self.g5, "WARN"))

    def test_table_answer_missing(self):
        item(self.g5, "Q5")["answer"][0][2] = None
        self.assertIn("TABLE_ANSWER_MISSING", codes(self.g5, "ERROR"))

    def test_classify_shape(self):
        item(self.g5, "Q11")["answer"]["Gas"] = []
        self.assertIn("CLASSIFY_SHAPE", codes(self.g5, "ERROR"))

    def test_order_presorted_and_shape(self):
        self.g3["items"].append({"id": "QO", "type": "order", "objective_ids": ["LO2"], "stem": "Order from smallest to biggest.",
                                 "values": ["1/4", "1/2", "3/4"], "answer": ["1/4", "1/2", "3/4"], "key_note": "n",
                                 "check": {"type": "order", "values": ["1/4", "1/2", "3/4"]}})
        self.g3["sections"][0]["items"].append("QO")
        self.assertIn("ORDER_PRESORTED", codes(self.g3, "WARN"))
        item(self.g3, "QO")["answer"] = ["3/4", "1/2", "1/4"]
        item(self.g3, "QO")["values"] = ["1/2", "3/4", "1/4"]
        self.assertIn("KEY_MISMATCH", codes(self.g3, "ERROR"))

    def test_unsafe_check_expression(self):
        item(self.g3, "Q15")["check"] = {"type": "arithmetic", "expression": "__import__('os').system('x')"}
        self.assertIn("CHECK_INVALID", codes(self.g3, "ERROR"))

    def test_status_claim(self):
        self.g3["provenance"]["status"] = "field_validated"
        self.assertIn("STATUS_CLAIM", codes(self.g3, "ERROR"))

    def test_predictable_pattern(self):
        for iid in ("Q5", "Q6", "Q7", "Q8", "Q9"):
            q = item(self.g3, iid)
            q["answer"] = "yes"
            q.pop("check", None)
        self.assertIn("PREDICTABLE_PATTERN", codes(self.g3, "WARN"))

    def test_position_bias_and_length_cue(self):
        for iid in ("Q10", "Q11", "Q12"):
            q = item(self.g3, iid)
            q.pop("check", None)
            correct = S.resolve_mcq_answer(q)
            q["options"].remove(correct)
            q["options"].insert(0, correct)
            for i, o in enumerate(q["options"]):
                o["id"] = "abcd"[i]
            q["answer"] = "a"
            correct["text"] = "a much longer correct option text here"
        self.g3["items"].append(copy.deepcopy(item(self.g3, "Q12")) | {"id": "Q16"})
        self.g3["sections"][2]["items"].append("Q16")
        found = codes(self.g3, "WARN")
        self.assertIn("POSITION_BIAS", found)
        self.assertIn("OPTION_LENGTH_CUE", found)

    def test_stipulation_all_horizontal(self):
        for fid in ("FA1", "FA6", "FA8"):
            self.g6["figures"][fid]["a"] = [0.2, 0.5]
            self.g6["figures"][fid]["b"] = [0.8, 0.5]
        self.assertIn("STIPULATION", codes(self.g6, "WARN"))

    def test_language_rules(self):
        item(self.g3, "Q1")["stem"] = "Look at this discrimination stimulus and write down the fraction that is shaded and then circle it please now."
        found = codes(self.g3, "WARN")
        self.assertIn("LONG_SENTENCE", found)
        self.assertIn("JARGON", found)
        self.assertIn("MULTI_ACTION", found)

    def test_deictic_without_figure(self):
        q = item(self.g3, "Q1")
        q["figure_ids"] = []
        q["stem"] = "Look at the picture. What fraction is shaded?"
        q.pop("check")
        self.assertIn("DEICTIC_UNANCHORED", codes(self.g3, "WARN"))

    def test_figure_colour_is_warned(self):
        self.g3["figures"]["F1"]["colour"] = "red"
        self.assertIn("FIGURE_COLOUR", codes(self.g3, "WARN"))

    def test_coverage_warnings(self):
        self.g3["misconceptions"].append({"id": "MC9", "text": "x", "respond": "y"})
        self.g3["objectives"].append({"id": "LO9", "text": "x"})
        found = codes(self.g3, "WARN")
        self.assertIn("COVERAGE_MISCONCEPTION", found)
        self.assertIn("COVERAGE_OBJECTIVE", found)

    def test_preparation_required_for_independent_work(self):
        self.g3.pop("preparation")
        self.assertIn("PREPARATION_MISSING", codes(self.g3, "WARN"))

    def test_justification_turns_warn_into_justified(self):
        self.g3.pop("preparation")
        self.g3["justifications"]["PREPARATION_MISSING"] = "diagnostic use before teaching"
        rep, _ = checks.validate(self.g3)
        sev = {f.code: f.severity for f in rep.findings if f.code == "PREPARATION_MISSING"}
        self.assertEqual(sev.get("PREPARATION_MISSING"), "JUSTIFIED")

    def test_misconception_must_say_where_it_came_from(self):
        """An invented misconception makes the key promise a diagnosis it cannot deliver."""
        self.g3["misconceptions"][0].pop("source")
        self.assertIn("MISCONCEPTION_NO_SOURCE", codes(self.g3, "WARN"))

    def test_thin_attribution_is_flagged(self):
        for thin in ("common", "well known", "Proposed", "typical"):
            spec = load("g3_fractions_halves_quarters.json")
            spec["misconceptions"][0]["source"] = thin
            self.assertIn("MISCONCEPTION_THIN_SOURCE", codes(spec, "WARN"), thin)
        spec = load("g3_fractions_halves_quarters.json")
        spec["misconceptions"][0]["source"] = "Mrs Rao's week-6 running record"
        self.assertNotIn("MISCONCEPTION_THIN_SOURCE", codes(spec, "WARN"))

    def test_dangling_reference_in_a_teacher_note(self):
        item(self.g3, "Q10")["key_note"] = "Compare with Q99, where the bar is cut in two."
        self.assertIn("DANGLING_REF", codes(self.g3, "WARN"))

    def test_live_references_in_notes_are_accepted(self):
        """The worked examples cross-reference constantly; none of it should warn."""
        for path in EXAMPLES:
            rep, _ = checks.validate(json.loads(path.read_text(encoding="utf-8")), path.parent)
            self.assertNotIn("DANGLING_REF", {f.code for f in rep.findings}, path.name)

    def test_bad_ids_and_duplicates(self):
        item(self.g3, "Q1")["id"] = "../escape"
        self.assertIn("BAD_ID", codes(self.g3, "ERROR"))
        self.g3 = load("g3_fractions_halves_quarters.json")
        item(self.g3, "Q2")["id"] = "Q1"
        self.assertIn("DUP_ID", codes(self.g3, "ERROR"))


class ExampleLogic(unittest.TestCase):
    """The example set is a declared design: the validator checks its structure, the critic its sense."""

    def setUp(self):
        self.g6 = load("g6_line_segments.json")

    def test_every_worked_example_declares_its_example_logic(self):
        for path in EXAMPLES:
            spec = json.loads(path.read_text(encoding="utf-8"))
            sets = spec.get("example_sets") or []
            self.assertTrue(sets, f"{path.name} declares no example_sets")
            self.assertTrue(any(es.get("contrasts") for es in sets), f"{path.name} declares no contrast pair")

    def test_missing_example_logic_warns(self):
        self.g6.pop("example_sets")
        found = codes(self.g6, "WARN")
        self.assertIn("EXAMPLE_SET_MISSING", found)
        self.assertIn("NO_CONTRAST", found)

    def test_diagnostic_sheets_need_no_contrast(self):
        self.g6.pop("example_sets")
        self.g6["purpose"] = "diagnostic"
        self.assertNotIn("NO_CONTRAST", codes(self.g6, "WARN"))

    def test_contrast_references_are_checked(self):
        self.g6["example_sets"][0]["contrasts"][0]["items"] = ["A1", "ZZ"]
        self.assertIn("EXAMPLE_SET_REF", codes(self.g6, "ERROR"))
        self.g6 = load("g6_line_segments.json")
        self.g6["example_sets"][0]["contrasts"][0]["items"] = ["A1", "C1"]   # C1 is in another section
        self.assertIn("EXAMPLE_SET_REF", codes(self.g6, "ERROR"))
        self.g6 = load("g6_line_segments.json")
        self.g6["example_sets"][0]["contrasts"][0]["rules_out"] = "MC9"
        self.assertIn("EXAMPLE_SET_REF", codes(self.g6, "ERROR"))

    def test_split_contrast_warns(self):
        self.g6["example_sets"][0]["contrasts"][0]["items"] = ["A1", "A7"]
        self.assertIn("CONTRAST_SPLIT", codes(self.g6, "WARN"))

    def test_contrast_in_a_shuffled_section_warns(self):
        g7 = load("g7_integers_generated.json")
        g7["example_sets"][0]["contrasts"] = [{"items": ["Q1", "Q2"], "differs_in": "which addend is negative", "rules_out": "MC3"}]
        self.assertIn("CONTRAST_SHUFFLED", codes(g7, "WARN"))

    def test_incomplete_example_set_warns(self):
        self.g6["example_sets"][0]["holds"] = ""
        self.g6["example_sets"][0]["contrasts"][0]["differs_in"] = ""
        self.assertIn("EXAMPLE_SET_INCOMPLETE", codes(self.g6, "WARN"))

    def test_preskill_gate_item_must_exist(self):
        self.g6["preskills"][0]["gate_item"] = "NOPE"
        self.assertIn("PRESKILL_REF", codes(self.g6, "ERROR"))
        self.g6 = load("g6_line_segments.json")
        self.assertIn("PRESKILL_UNGATED", codes(self.g6, "INFO"))

    def test_operator_signature(self):
        self.assertEqual(checks._op_signature("Expand (x-3)^{2}."), "−^")
        self.assertEqual(checks._op_signature("Expand **(x+3)**^{2}."), "+^")
        self.assertEqual(checks._op_signature("Which is bigger: [[1/2]] or [[1/4]]?"), "")
        self.assertEqual(checks._op_signature("Ravi says (x−5)^{2} = x^{2}−25."), "−^^−")

    def _symbolic_sheet(self, stems):
        items = [{"id": f"Q{i+1}", "type": "short_answer", "objective_ids": ["LO1"], "stem": s, "answer": f"ans{i}", "key_note": "n"} for i, s in enumerate(stems)]
        return {
            "spec_version": "1.0", "worksheet_id": "SINGLE", "title": "t", "grade": 8, "subject": "Mathematics",
            "purpose": "independent_practice", "preparation": "taught", "objectives": [{"id": "LO1", "text": "Expand."}],
            "misconceptions": [{"id": "MC1", "text": "x", "respond": "y"}],
            "sections": [{"id": "A", "title": "Expand", "items": [it["id"] for it in items]}],
            "items": items, "curriculum": {"alignment_status": "unverified"}, "provenance": {"status": "draft"},
        }

    def test_single_case_section_warns_and_a_contrast_clears_it(self):
        same = self._symbolic_sheet(["Expand (x-3)^{2}.", "Expand (p-9)^{2}.", "Expand (2a-b)^{2}."])
        self.assertIn("SINGLE_CASE", codes(same, "WARN"))
        mixed = self._symbolic_sheet(["Expand (x-3)^{2}.", "Expand (p+9)^{2}.", "Expand (2a-b)^{2}."])
        self.assertNotIn("SINGLE_CASE", codes(mixed, "WARN"))
        declared = self._symbolic_sheet(["Expand (x-3)^{2}.", "Expand (p-9)^{2}.", "Expand (2a-b)^{2}."])
        declared["example_sets"] = [{"section": "A", "holds": "the identity", "varies": "letters", "contrasts": [{"items": ["Q1", "Q2"], "differs_in": "the letter", "rules_out": "MC1"}]}]
        self.assertNotIn("SINGLE_CASE", codes(declared, "WARN"))

    def test_key_prints_the_example_logic_and_preskills(self):
        rep, norm = checks.validate(self.g6)
        key = render._visible_text(render.render_key(norm, None, rep.to_dict(), {"generated_at": "t", "spec_sha256": "x" * 64}))
        self.assertIn("how the examples are built", key)
        self.assertIn("straight against curved", key)
        self.assertIn("assumes learners can already", key)
        learner = render._visible_text(render.render_learner(norm))
        self.assertNotIn("straight against curved", learner)


class DifficultyAndScaffolding(unittest.TestCase):
    """The ladder says what makes each part harder; the scaffolds say what is holding the
    learner up and when it comes off. Both are opt-in: a spec without a plan is unaffected."""

    def setUp(self):
        self.g4 = load("g4_rounding_nearest_ten.json")

    def plan(self):
        return self.g4["difficulty_plan"]

    def test_the_worked_example_raises_one_demand_per_stage(self):
        rep, _ = checks.validate(self.g4)
        self.assertTrue(rep.passed)
        self.assertNotIn("MULTI_AXIS_JUMP", {f.code for f in rep.findings})
        stages = self.plan()["stages"]
        for before, after in zip(stages, stages[1:]):
            moved = S.harder_axes(before["demands"], after["demands"])
            self.assertLessEqual(len(moved), 1, f"{before['stage']}→{after['stage']} moved {moved}")

    def test_two_demands_at_once_is_flagged(self):
        """A failure after a double step cannot be attributed to either demand."""
        self.plan()["stages"][1]["demands"].update(support="none", response="explain")
        self.assertIn("MULTI_AXIS_JUMP", codes(self.g4, "WARN"))

    def test_support_is_read_backwards(self):
        self.assertEqual(S.harder_axes({"support": "high"}, {"support": "none"}), ["support"])
        self.assertEqual(S.harder_axes({"support": "none"}, {"support": "high"}), [])
        self.assertEqual(S.harder_axes({"transfer": "none"}, {"transfer": "wide"}), ["transfer"])
        self.assertEqual(S.harder_axes({"variation": "wide"}, {"variation": "none"}), [])
        self.assertEqual(S.demand_rank("support", "nonsense"), None)

    def test_scaffold_that_never_comes_off(self):
        self.plan()["scaffolds"][0].pop("fades_at")
        self.assertIn("SCAFFOLD_NEVER_FADED", codes(self.g4, "WARN"))

    def test_scaffold_never_checked_without_it(self):
        self.plan()["scaffolds"][0].pop("unprompted_test")
        self.assertIn("SCAFFOLD_NO_TEST", codes(self.g4, "WARN"))

    def test_fade_and_test_items_may_not_carry_the_scaffold(self):
        self.plan()["scaffolds"][0]["fades_at"] = "Q1"
        self.assertIn("SCAFFOLD_REF", codes(self.g4, "ERROR"))
        self.g4 = load("g4_rounding_nearest_ten.json")
        self.plan()["scaffolds"][0]["unprompted_test"] = "Q2"
        self.assertIn("SCAFFOLD_REF", codes(self.g4, "ERROR"))

    def test_colour_scaffold_is_rejected(self):
        """A prompt the learner can sort by without reading the feature buys the answer."""
        self.plan()["scaffolds"][0]["mechanism"] = "the nearer ten is printed in green"
        self.plan()["scaffolds"][0]["cue_role"] = "answer_code"
        self.assertIn("SCAFFOLD_IRRELEVANT_CUE", codes(self.g4, "ERROR"))

    def test_a_printed_rule_cannot_fade_on_the_same_sheet(self):
        """A note box above a section is still on the paper at the later item that is
        supposed to test the learner without it. A figure under an item really is gone."""
        p = self.plan()
        secs = {s["id"]: s for s in self.g4["sections"]}
        secs["A"]["note"] = {"title": "Remember", "text": "A halfway number goes to the higher ten."}
        p["scaffolds"][0]["kind"] = "concept"
        self.assertIn("SCAFFOLD_STAYS_VISIBLE", codes(self.g4, "WARN"))

    def test_a_drawn_scaffold_in_a_noted_section_is_not_flagged(self):
        secs = {s["id"]: s for s in self.g4["sections"]}
        secs["A"]["note"] = "Look at the whole number line first."
        self.assertEqual(self.plan()["scaffolds"][0]["kind"], "representational")
        self.assertNotIn("SCAFFOLD_STAYS_VISIBLE", codes(self.g4, "WARN"))

    def test_a_worded_scaffold_fading_inside_its_own_section_is_not_flagged(self):
        p = self.plan()
        secs = {s["id"]: s for s in self.g4["sections"]}
        secs["A"]["note"] = "A halfway number goes to the higher ten."
        p["scaffolds"][0].update(kind="concept", on_items=["Q1", "Q2"], fades_at="Q4", unprompted_test="Q6")
        self.assertNotIn("SCAFFOLD_STAYS_VISIBLE", codes(self.g4, "WARN"))

    def test_scaffold_must_name_the_feature_and_the_risk(self):
        self.plan()["scaffolds"][0].pop("relevant_feature")
        self.assertIn("SCAFFOLD_UNACCOUNTABLE", codes(self.g4, "WARN"))
        self.g4 = load("g4_rounding_nearest_ten.json")
        self.plan()["scaffolds"][0].pop("misrule_risk")
        self.assertIn("SCAFFOLD_UNACCOUNTABLE", codes(self.g4, "WARN"))

    def test_transfer_stage_may_not_keep_its_support(self):
        self.plan()["stages"][-1]["demands"]["support"] = "high"
        self.assertIn("STAGE_DEMAND_CONTRADICTION", codes(self.g4, "WARN"))

    def test_support_with_no_fade_stage(self):
        p = self.plan()
        p["stages"] = [p["stages"][0], dict(p["stages"][2], stage="D3")]
        self.assertIn("NO_FADE_STAGE", codes(self.g4, "WARN"))

    def test_stages_declared_out_of_order(self):
        p = self.plan()
        p["stages"][0], p["stages"][1] = p["stages"][1], p["stages"][0]
        self.assertIn("STAGE_ORDER", codes(self.g4, "WARN"))

    def test_unknown_axis_or_value(self):
        self.plan()["stages"][0]["demands"]["mood"] = "high"
        self.assertIn("DEMAND_SHAPE", codes(self.g4, "ERROR"))
        self.g4 = load("g4_rounding_nearest_ten.json")
        self.plan()["stages"][0]["demands"]["support"] = "enormous"
        self.assertIn("DEMAND_SHAPE", codes(self.g4, "ERROR"))

    def test_stage_names_a_real_section(self):
        self.plan()["stages"][0]["section"] = "Z"
        self.assertIn("STAGE_REF", codes(self.g4, "ERROR"))

    def test_long_ladder_needs_a_failure_route(self):
        self.plan()["if_they_fail"] = []
        self.assertIn("NO_FALLBACK", codes(self.g4, "WARN"))

    def test_items_inherit_their_stage_from_the_section(self):
        norm = S.normalise(self.g4)
        by = S.items_by_id(norm)
        self.assertEqual(by["Q1"]["stage"], "D1")
        self.assertEqual(by["Q5"]["stage"], "D2")
        self.assertEqual(by["Q15"]["stage"], "D5")

    def test_plan_is_opt_in(self):
        """A sheet with no difficulty_plan must not acquire any of these findings."""
        for name in ("g3_fractions_halves_quarters.json", "g6_line_segments.json"):
            spec = load(name)
            self.assertNotIn("difficulty_plan", spec)
            found = codes(spec)
            for code in ("MULTI_AXIS_JUMP", "SCAFFOLD_NEVER_FADED", "NO_FADE_STAGE", "NO_FALLBACK",
                         "STAGE_ORDER", "DEMAND_SHAPE", "STAGE_DEMAND_CONTRADICTION"):
                self.assertNotIn(code, found, f"{name} picked up {code}")

    def test_ladder_reaches_the_teacher_and_not_the_learner(self):
        rep, norm = checks.validate(self.g4)
        key = render.render_key(norm, None, rep.to_dict(), {"generated_at": "t", "spec_sha256": "x" * 64})
        learner = render.render_learner(norm)
        for want in ("How the sheet gets harder", "Comes off at", "the distance from the number to each of the two tens"):
            self.assertIn(want, key)
        self.assertIn("D1", key)
        text = render._scan_text(learner)
        for leak in ("how the sheet gets harder", "comes off at", "misrule", "scaffold", "d1", "unprompted"):
            self.assertNotIn(leak, text, f"{leak!r} reached the learner sheet")
        self.assertEqual(render.leak_scan(learner, norm), [])


class CurriculumOntology(unittest.TestCase):
    """Knowledge and performance are two structures. The checks stop a topic, a property or a
    whole competency being written down as one skill, which is what makes a mark meaningless.

    The structural rules are opt-in: a spec that declares no `level` gets only the text
    heuristics, so sheets written before the ontology existed keep validating."""

    def setUp(self):
        self.g8 = load("g8_algebraic_identities_mixed.json")
        self.g6 = load("g6_line_segments.json")

    def obj(self, spec, oid):
        return next(o for o in spec["objectives"] if o["id"] == oid)

    # -- the examples themselves ------------------------------------------------
    def test_every_example_declares_levels_and_knowledge(self):
        for path in EXAMPLES:
            spec = json.loads(path.read_text(encoding="utf-8"))
            with self.subTest(example=path.name):
                self.assertTrue(S.declares_levels(spec), "no objective declares a level")
                self.assertTrue(spec.get("knowledge"), "no knowledge objects")
                for o in spec["objectives"]:
                    self.assertIn(o["level"], S.OBJECTIVE_LEVELS)
                    if o["level"] in S.ITEM_LEVELS:
                        self.assertIn(o["response"], S.RESPONSE_CLASSES)
                        self.assertTrue(str(o.get("range", "")).strip())

    def test_every_item_is_evidence_for_a_skill(self):
        for path in EXAMPLES:
            spec = json.loads(path.read_text(encoding="utf-8"))
            levels = {o["id"]: S.objective_level(o) for o in spec["objectives"]}
            for it in spec["items"]:
                with self.subTest(example=path.name, item=it["id"]):
                    named = [levels[o] for o in it["objective_ids"] if o in levels]
                    self.assertTrue(set(named) & set(S.ITEM_LEVELS),
                                    f"{it['objective_ids']} names no skill or subskill")

    def test_concepts_carry_a_range_and_a_boundary(self):
        for path in EXAMPLES:
            spec = json.loads(path.read_text(encoding="utf-8"))
            for k in spec["knowledge"]:
                if k["type"] != "concept":
                    continue
                with self.subTest(example=path.name, concept=k["id"]):
                    self.assertIn(k["concept_kind"], S.CONCEPT_KINDS)
                    self.assertTrue(k["positive_range"])
                    self.assertTrue(k["near_nonexamples"], "no near misses: negatives will be unrelated objects")

    # -- classification of the objective text -----------------------------------
    def test_a_statement_of_knowing_is_not_a_performance(self):
        self.obj(self.g8, "S1")["text"] = "Understand the four algebraic identities."
        self.assertIn("KNOWLEDGE_AS_PERFORMANCE", codes(self.g8, "WARN"))

    def test_a_bare_truth_is_not_a_performance(self):
        self.obj(self.g8, "S1")["text"] = "(a+b)^2 = a^2 + 2ab + b^2"
        self.assertIn("KNOWLEDGE_AS_PERFORMANCE", codes(self.g8, "WARN"))

    def test_a_topic_heading_is_not_a_performance(self):
        self.obj(self.g8, "S1")["text"] = "Algebraic identities and their applications"
        self.assertIn("TOPIC_AS_PERFORMANCE", codes(self.g8, "WARN"))

    def test_two_clauses_with_their_own_verbs_are_two_skills(self):
        self.obj(self.g6, "S1")["text"] = "Name a line segment and draw another one."
        self.assertIn("COMPOUND_SKILL", codes(self.g6, "WARN"))

    def test_a_conjunction_inside_one_clause_is_not_a_compound(self):
        """"write the number or the brackets" offers two objects of one verb, not two
        performances. Flagging it would push authors to split a single skill in half."""
        self.assertEqual(checks._joined_performances(
            "Work an identity backwards: from an expansion, write the missing number or the two brackets."), [])
        self.assertEqual(checks._joined_performances(
            "Give the deciding feature: 'straight and two endpoints' for yes."), ["give"])
        self.assertEqual(sorted(set(checks._joined_performances(
            "Name the three states of water and give an everyday example of each."))), ["give", "name"])

    def test_the_verb_heuristics_are_skipped_for_other_languages(self):
        hi = load("g2_hindi_addition.json")
        found = codes(hi)
        for code in ("TOPIC_AS_PERFORMANCE", "KNOWLEDGE_AS_PERFORMANCE", "COMPOUND_SKILL"):
            self.assertNotIn(code, found, "English verb rules must not fire on a Hindi sheet")

    # -- structure ---------------------------------------------------------------
    def test_a_skill_needs_a_stated_example_range(self):
        self.obj(self.g8, "S1").pop("range")
        self.assertIn("SKILL_NO_RANGE", codes(self.g8, "WARN"))

    def test_a_skill_needs_a_response_class(self):
        self.obj(self.g8, "S1").pop("response")
        self.assertIn("SKILL_NO_RESPONSE", codes(self.g8, "WARN"))
        self.obj(self.g8, "S1")["response"] = "guess"
        self.assertIn("SKILL_RESPONSE", codes(self.g8, "ERROR"))

    def test_a_competency_must_name_the_skills_it_coordinates(self):
        self.obj(self.g8, "COMP1")["requires"] = ["S1"]
        self.assertIn("COMPETENCY_NOT_COORDINATED", codes(self.g8, "WARN"))

    def test_a_competency_may_not_require_a_competency(self):
        self.obj(self.g8, "S2")["level"] = "competency"
        self.assertIn("LEVEL_INVERSION", codes(self.g8, "ERROR"))

    def test_an_item_may_carry_a_competency_beside_a_skill_but_not_instead_of_one(self):
        e1 = item(self.g8, "E1")
        self.assertIn("COMP1", e1["objective_ids"])
        self.assertNotIn("ITEM_LEVEL_MISMATCH", codes(self.g8))
        e1["objective_ids"] = ["COMP1"]
        self.assertIn("ITEM_LEVEL_MISMATCH", codes(self.g8, "WARN"))

    def test_an_outcome_needs_a_source_and_a_skill_beneath_it(self):
        self.g8["objectives"].append({"id": "LO1", "level": "learning_outcome",
                                      "text": "Use algebraic identities to expand products."})
        found = codes(self.g8, "WARN")
        self.assertIn("LO_UNSOURCED", found)
        self.obj(self.g8, "LO1")["source"] = "NCERT Class 8, Chapter 9, curriculum statement"
        self.assertNotIn("LO_UNSOURCED", codes(self.g8, "WARN"))

    def test_coverage_is_asked_of_the_right_level(self):
        """A skill needs its own item. A competency is reached through its skills, and an
        outcome is not evidenced by one sheet at all — demanding direct items for either would
        push an author back into pointing questions at things a question cannot confirm."""
        self.g8["objectives"].append({"id": "LO1", "level": "learning_outcome",
                                      "text": "Use algebraic identities to expand products.",
                                      "source": "NCERT Class 8, Chapter 9"})
        self.assertNotIn("COVERAGE_OBJECTIVE", codes(self.g8, "WARN"))

        # Drop the competency's own items; it is still reached through S1 and S2.
        for it in self.g8["items"]:
            it["objective_ids"] = [o for o in it["objective_ids"] if o != "COMP1"]
        self.assertNotIn("COVERAGE_OBJECTIVE", codes(self.g8, "WARN"))

        # Now cut S2 off too: neither route is left.
        for it in self.g8["items"]:
            it["objective_ids"] = [o for o in it["objective_ids"] if o != "S2"] or ["S1"]
        rep, _ = checks.validate(self.g8)
        gaps = [f.location for f in rep.findings if f.code == "COVERAGE_OBJECTIVE"]
        self.assertIn("objective:S2", gaps)
        self.assertIn("objective:COMP1", gaps, "the competency loses its last route to evidence")

    def test_coverage_justification_must_name_items(self):
        """Prose can justify a design choice, but not the absence of evidence. A coverage
        warning is a claim about items, so waving it away without naming one re-opens it."""
        spec = copy.deepcopy(self.g8)
        spec["objectives"].append({"id": "S9", "level": "skill", "response": "name",
                                   "text": "Name the identity used in an expansion.",
                                   "range": "all four identities"})
        spec["justifications"] = dict(spec.get("justifications") or {},
                                      **{"COVERAGE_OBJECTIVE:objective:S9":
                                         "Covered by the identity table and by the expansion items generally."})
        self.assertIn("COVERAGE_OBJECTIVE", codes(spec, "WARN"))

    def test_coverage_justification_naming_real_items_is_accepted(self):
        spec = copy.deepcopy(self.g8)
        spec["objectives"].append({"id": "S9", "level": "skill", "response": "name",
                                   "text": "Name the identity used in an expansion.",
                                   "range": "all four identities"})
        spec["justifications"] = dict(spec.get("justifications") or {},
                                      **{"COVERAGE_OBJECTIVE:objective:S9":
                                         "Carried by B1 and B6, where the learner writes which identity was used."})
        self.assertNotIn("COVERAGE_OBJECTIVE", codes(spec, "WARN"))

    def test_teacher_notes_pointing_at_ontology_ids_are_checked(self):
        """The dangling-reference scan recognises id *shapes*, so a new id convention is
        invisible to it until its prefix is added. Renaming objectives from LO1 to S1/SS1/COMP1
        would otherwise let "see S3" in a key note rot silently."""
        for ref in ("S9", "SS7", "COMP4", "K_not_a_thing"):
            spec = copy.deepcopy(self.g8)
            item(spec, "A1")["key_note"] = f"Compare with {ref} before reteaching."
            with self.subTest(ref=ref):
                self.assertIn("DANGLING_REF", codes(spec, "WARN"))

    def test_live_ontology_ids_in_teacher_notes_are_not_flagged(self):
        for ref in ("S1", "SS1", "COMP1", "K_identity"):
            spec = copy.deepcopy(self.g8)
            item(spec, "A1")["key_note"] = f"Compare with {ref} before reteaching."
            with self.subTest(ref=ref):
                self.assertNotIn("DANGLING_REF", codes(spec, "WARN"))

    def test_uses_concepts_must_resolve(self):
        self.obj(self.g8, "S1")["uses_concepts"] = ["K_not_here"]
        self.assertIn("CONCEPT_REF", codes(self.g8, "ERROR"))
        self.obj(self.g8, "S1")["uses_concepts"] = []
        item(self.g8, "A1")["uses_concepts"] = ["K_nope"]
        self.assertIn("CONCEPT_REF", codes(self.g8, "ERROR"))

    def test_a_concept_without_a_boundary_is_flagged(self):
        k = next(k for k in self.g8["knowledge"] if k["id"] == "K_identity")
        k.pop("near_nonexamples")
        self.assertIn("CONCEPT_NO_BOUNDARY", codes(self.g8, "WARN"))
        k.pop("positive_range")
        self.assertIn("CONCEPT_NO_RANGE", codes(self.g8, "WARN"))
        k["concept_kind"] = "vibes"
        self.assertIn("CONCEPT_KIND", codes(self.g8, "WARN"))

    def test_performances_without_ideas_behind_them_are_flagged(self):
        self.g8["knowledge"] = []
        found = codes(self.g8)
        self.assertIn("NO_KNOWLEDGE_OBJECTS", found)
        self.assertIn("CONCEPT_REF", found, "the dangling uses_concepts must surface too")

    def test_specs_without_levels_keep_validating(self):
        """Backwards compatibility: the structural rules switch on with the first `level`."""
        plain = copy.deepcopy(self.g8)
        plain.pop("knowledge")
        for o in plain["objectives"]:
            o.pop("level")
            o.pop("range", None)
            o.pop("response", None)
            o.pop("requires", None)
            o.pop("uses_concepts", None)
        for it in plain["items"]:
            it.pop("uses_concepts", None)
        self.assertFalse(S.declares_levels(plain))
        found = codes(plain)
        for code in ("SKILL_NO_RANGE", "SKILL_NO_RESPONSE", "ITEM_LEVEL_MISMATCH",
                     "NO_KNOWLEDGE_OBJECTS", "COMPETENCY_NOT_COORDINATED"):
            self.assertNotIn(code, found)

    # -- the key must show the structure ----------------------------------------
    def test_the_key_prints_the_hierarchy_and_the_ideas_and_the_learner_sheet_does_not(self):
        norm = S.normalise(copy.deepcopy(self.g8))
        key = render.render_key(norm)
        learner = render.render_learner(norm)
        for expected in ("What a mark here is evidence for", "Competency", "Subskill",
                         "The ideas behind this sheet", "Near misses that are outside",
                         "Leans on"):
            self.assertIn(expected, key, f"{expected!r} missing from the key")
        text = render._scan_text(learner)
        for leak in ("near misses that are outside", "the ideas behind this sheet",
                     "what a mark here is evidence for", "leans on"):
            self.assertNotIn(leak, text, f"{leak!r} reached the learner sheet")
        self.assertEqual(render.leak_scan(learner, norm), [])


class CalibrationFixtures(unittest.TestCase):
    """The known-bad sheets a critic checks itself against.

    Their whole value is that the scripts find nothing in them. A fixture that starts failing
    validation stops being evidence that a critic is too loose — it just becomes a broken spec —
    so the mechanical silence is the thing to protect."""

    FIXTURES = sorted((ROOT / "tests" / "fixtures").glob("*.json"))

    def test_fixtures_exist_and_are_referenced_by_a_critic(self):
        self.assertTrue(self.FIXTURES)
        agents = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "agents").glob("*.md"))
        for path in self.FIXTURES:
            with self.subTest(fixture=path.name):
                self.assertIn(path.name, agents, "no critic calibrates against this fixture")

    # What each calibration fixture is allowed to trip mechanically. A fixture earns its keep by
    # planting faults no check can see, so this set stays as near empty as the fixture allows and
    # every entry is a deliberate exception. Asserted as an exact set: a fixture that starts
    # tripping something new has stopped testing what it was built to test, and one that stops
    # tripping a listed code means a check regressed.
    FIXTURE_MECHANICAL_WARNINGS = {
        "g4_rounding_faked_fade.json": set(),
        # The two objectives here are a principle and a representation wearing verbs, so neither
        # can carry an item. Their prose coverage justification used to wave that through; since
        # a coverage claim must now name the items that carry it, the validator re-opens both.
        # The classification errors underneath — topic-as-skill, representation-as-concept, the
        # outcome inferred from a chapter title, the competency flattened to a skill — remain
        # invisible to every mechanical check, which is what the fixture is for.
        "g8_identities_mislabelled.json": {"COVERAGE_OBJECTIVE"},
    }

    def test_fixtures_trip_only_the_mechanical_checks_they_are_meant_to(self):
        for path in self.FIXTURES:
            with self.subTest(fixture=path.name):
                self.assertIn(path.name, self.FIXTURE_MECHANICAL_WARNINGS,
                              "a new fixture must declare which mechanical warnings it trips, and why")
                rep, norm = checks.validate(json.loads(path.read_text(encoding="utf-8")), path.parent)
                self.assertTrue(rep.passed, f"{path.name}: {[f.code for f in rep.findings if f.severity == 'ERROR']}")
                self.assertEqual({f.code for f in rep.findings if f.severity == "WARN"},
                                 self.FIXTURE_MECHANICAL_WARNINGS[path.name],
                                 f"{path.name}: open warnings differ from what the fixture declares")
                self.assertEqual(render.leak_scan(render.render_learner(norm, path.parent), norm), [])

    def test_fixtures_are_not_mistaken_for_worked_examples(self):
        for path in self.FIXTURES:
            with self.subTest(fixture=path.name):
                self.assertNotIn(path.name, {p.name for p in EXAMPLES})
                blurb = json.loads(path.read_text(encoding="utf-8")).get("provenance", {}).get("author", "")
                self.assertIn("fixture", blurb.lower(), "provenance must say this is not a model to copy")


class MisconceptionModel(unittest.TestCase):
    """A misconception is a rule that predicts, not a wrong answer and not a difficulty.

    The two rules that apply to every sheet are that the statement must predict something, and
    that one probe cannot separate a rule from a slip. The richer record is checked once a sheet
    declares `kind`, `predicts` or `status`.
    """

    def setUp(self):
        self.g4 = load("g4_rounding_nearest_ten.json")

    def mc(self, spec, mid):
        return next(m for m in spec["misconceptions"] if m["id"] == mid)

    def test_a_difficulty_is_not_a_misconception(self):
        for text in ("Struggles with rounding.", "Misunderstands place value.",
                     "Cannot round two-digit numbers."):
            spec = copy.deepcopy(self.g4)
            self.mc(spec, "MC1")["rule"] = text
            with self.subTest(text=text):
                self.assertIn("MISCONCEPTION_IS_A_DESCRIPTION", codes(spec, "WARN"))

    def test_a_rule_that_says_what_the_learner_does_is_accepted(self):
        spec = copy.deepcopy(self.g4)
        self.mc(spec, "MC1")["rule"] = "Cannot see past the last digit, so the learner writes the ten below every time."
        self.assertNotIn("MISCONCEPTION_IS_A_DESCRIPTION", codes(spec, "WARN"))

    def test_one_probe_cannot_tell_a_rule_from_a_slip(self):
        """Every worked example must be able to catch each of its misconceptions twice: a single
        wrong answer is equally consistent with carelessness and with several different rules."""
        for path in EXAMPLES:
            spec = load(path.name)
            if not spec.get("misconceptions"):
                continue
            with self.subTest(example=path.name):
                self.assertNotIn("MISCONCEPTION_SINGLE_PROBE", codes(spec, "WARN"))

    def test_single_probe_is_caught(self):
        spec = copy.deepcopy(self.g4)
        for it in spec["items"]:                      # strip every trace but one
            it["error_notes"] = [e for e in it.get("error_notes") or [] if e.get("probes") != "MC2"]
            for o in it.get("options") or []:
                if o.get("probes") == "MC2":
                    o.pop("probes")
        item(spec, "Q1")["error_notes"] = [{"probes": "MC2", "looks_like": "Writes 40"}]
        self.assertIn("MISCONCEPTION_SINGLE_PROBE", codes(spec, "WARN"))

    def test_model_is_inert_until_declared(self):
        spec = copy.deepcopy(self.g4)
        for m in spec["misconceptions"]:
            for f in ("kind", "predicts", "status", "competing_hypotheses", "scope_observed"):
                m.pop(f, None)
        self.assertEqual([c for c in codes(spec, "WARN") if c.startswith("MISCONCEPTION_")
                          and c != "MISCONCEPTION_SINGLE_PROBE"], [])

    def test_prediction_must_be_recorded_on_the_item_it_names(self):
        """A rule that predicts a wrong answer on an item where nothing records it is never
        actually tested — which is how a key comes to promise a diagnosis it cannot deliver."""
        spec = copy.deepcopy(self.g4)
        self.mc(spec, "MC1")["predicts"] = [{"item": "Q1", "answer": "30"}]
        self.assertIn("MISCONCEPTION_PREDICTION_UNPROBED", codes(spec, "WARN"))

    def test_richer_record_is_required_once_declared(self):
        for field, want in (("kind", "MISCONCEPTION_NO_KIND"),
                            ("predicts", "MISCONCEPTION_NO_PREDICTION"),
                            ("competing_hypotheses", "MISCONCEPTION_NO_ALTERNATIVES"),
                            ("scope_observed", "MISCONCEPTION_NO_SCOPE")):
            spec = copy.deepcopy(self.g4)
            self.mc(spec, "MC1").pop(field, None)
            with self.subTest(field=field):
                self.assertIn(want, codes(spec, "WARN"))

    def test_confirmed_needs_a_source(self):
        spec = copy.deepcopy(self.g4)
        m = self.mc(spec, "MC1")
        m["status"] = "confirmed"
        m.pop("source", None)
        self.assertIn("MISCONCEPTION_OVERCLAIMED", codes(spec, "WARN"))

    def test_vocabulary_is_enforced(self):
        spec = copy.deepcopy(self.g4)
        self.mc(spec, "MC1")["kind"] = "confusion"
        self.assertIn("MISCONCEPTION_KIND", codes(spec, "ERROR"))
        spec = copy.deepcopy(self.g4)
        item(spec, "Q1")["error_notes"] = [{"probes": "MC2", "looks_like": "Writes 40", "kind": "silly"}]
        self.assertIn("ERROR_KIND", codes(spec, "ERROR"))

    def test_flagship_examples_carry_the_full_record(self):
        for name in ("g4_rounding_nearest_ten.json", "g8_algebraic_identities_mixed.json"):
            spec = load(name)
            with self.subTest(example=name):
                for m in spec["misconceptions"]:
                    self.assertIn(m.get("kind"), S.MISCONCEPTION_KINDS, f"{m['id']}: kind")
                    self.assertIn(m.get("status"), S.MISCONCEPTION_STATUS, f"{m['id']}: status")
                    self.assertTrue(m.get("predicts"), f"{m['id']}: predicts nothing")
                    self.assertTrue(m.get("competing_hypotheses"), f"{m['id']}: no alternatives")
                    self.assertTrue(m.get("scope_observed"), f"{m['id']}: no scope")


class Coherence(unittest.TestCase):
    """Checks added by the audit that compared the layers against each other.

    Each layer was tested against itself when it went in. These pin the seams: one response
    vocabulary, one place a preskill is declared, agreement between a scaffold's test and its
    unit's, and between an error note's kind and the misconception it probes.
    """

    def setUp(self):
        self.g4 = load("g4_rounding_nearest_ten.json")
        self.g8 = load("g8_algebraic_identities_mixed.json")

    def test_one_response_vocabulary(self):
        """A skill's response class and a stage's response demand were two lists in different
        words. They are now the same six words; the demand scale is merely the ordered form."""
        self.assertEqual(set(S.RESPONSE_CLASSES), set(S.DEMAND_SCALES["response"]))
        for path in EXAMPLES:
            spec = load(path.name)
            for st in (spec.get("difficulty_plan") or {}).get("stages") or []:
                r = (st.get("demands") or {}).get("response")
                if r:
                    with self.subTest(example=path.name, stage=st.get("stage")):
                        self.assertIn(r, S.RESPONSE_CLASSES)

    def test_preskill_references_must_resolve(self):
        for where in ("objective", "unit"):
            spec = copy.deepcopy(self.g4)
            if where == "objective":
                spec["objectives"][0]["preskills"] = ["P99"]
            else:
                spec["instructional_units"][0]["preskills"] = ["Mark a number between two tens"]
            with self.subTest(where=where):
                self.assertIn("PRESKILL_REF", codes(spec, "ERROR"))

    def test_preskill_may_point_at_an_objective_or_a_declared_preskill(self):
        spec = copy.deepcopy(self.g4)
        spec["instructional_units"][0]["preskills"] = ["P1", "S1"]
        self.assertNotIn("PRESKILL_REF", codes(spec, "ERROR"))

    def test_preskill_text_is_a_performance(self):
        spec = copy.deepcopy(self.g4)
        spec["preskills"][0]["text"] = "Know the ten below and the ten above any two-digit number."
        self.assertIn("PRESKILL_NOT_A_PERFORMANCE", codes(spec, "WARN"))

    def test_gated_preskills_are_not_declared_twice(self):
        """g8's three gated preskills are subskill objectives SS1-SS3; the top-level list holds
        only what is assumed. Saying a preskill twice is the duplication the audit found."""
        top = {markup.plain(p["text"]).lower() for p in self.g8["preskills"]}
        for o in self.g8["objectives"]:
            if S.objective_level(o) == "subskill":
                self.assertNotIn(markup.plain(o["text"]).lower(), top)
        self.assertTrue(all(o.get("taught") for o in self.g8["objectives"] if S.objective_level(o) == "subskill"))

    def test_error_note_kind_must_agree_with_the_misconception_it_probes(self):
        spec = copy.deepcopy(self.g4)
        item(spec, "Q4")["error_notes"].append({"probes": "MC1", "kind": "stipulation", "looks_like": "Writes 30"})
        self.assertIn("ERROR_KIND_MISMATCH", codes(spec, "WARN"))

    def test_scaffold_and_unit_agree_on_the_unprompted_test(self):
        spec = copy.deepcopy(self.g4)
        next(u for u in spec["instructional_units"] if u["id"] == "U_nearest")["test_items"] = ["Q5", "Q8"]
        self.assertIn("SCAFFOLD_TEST_NOT_IN_UNIT", codes(spec, "WARN"))
        # a unit that shares the section but not the skill is not asked to list it
        self.assertNotIn("SCAFFOLD_TEST_NOT_IN_UNIT", [f.code for f in checks.validate(copy.deepcopy(self.g4), EXAMPLES[0].parent)[0].findings
                                                       if f.severity == "WARN" and "U_halfway" in f.location])

    def test_no_scaffold_id_collides_with_an_objective_id(self):
        for path in EXAMPLES + list((ROOT / "tests" / "fixtures").glob("*.json")):
            spec = json.loads(path.read_text(encoding="utf-8"))
            objs = {o.get("id") for o in spec.get("objectives") or [] if isinstance(o, dict)}
            for sc in (spec.get("difficulty_plan") or {}).get("scaffolds") or []:
                with self.subTest(spec=path.name, scaffold=sc.get("id")):
                    self.assertNotIn(sc.get("id"), objs)


class Visuals(unittest.TestCase):
    """A drawing is used when its features do an instructional job, and the whole drawing
    communicates. These pin the setup principle on contrast pairs, the visual answer-leak, the
    fact-table ceiling, and the role-and-job declaration."""

    def setUp(self):
        self.g6 = load("g6_line_segments.json")
        self.g3 = load("g3_fractions_halves_quarters.json")

    def test_worked_examples_with_figures_pass_the_visual_checks(self):
        for path in EXAMPLES:
            spec = load(path.name)
            if not spec.get("figures"):
                continue
            with self.subTest(example=path.name):
                self.assertEqual([c for c in codes(spec, "WARN") if c.startswith(("FIGURE_", "TABLE_TOO"))], [])
                for fid, f in spec["figures"].items():
                    self.assertIn(f.get("role"), S.VISUAL_ROLES, f"{fid}: role")
                    self.assertTrue(f.get("perceives"), f"{fid}: perceives")

    def test_contrast_pair_figures_differ_in_one_thing(self):
        """I- = I+ minus the critical condition. A2 with a different slant from A1 gives the
        learner two explanations for the different answer."""
        spec = copy.deepcopy(self.g6)
        spec["figures"]["FA2"]["a"] = [0.2, 0.45]
        spec["figures"]["FA2"]["b"] = [0.8, 0.45]
        self.assertIn("FIGURE_CONTRAST_UNCONTROLLED", codes(spec, "WARN"))

    def test_contrast_pair_may_not_switch_figure_type(self):
        spec = copy.deepcopy(self.g3)
        spec["figures"]["F9"] = {"type": "fraction_bar", "parts": 4, "shaded": [2], "width_mm": 70,
                                 "role": "minimum_difference", "perceives": "x"}
        self.assertIn("FIGURE_CONTRAST_UNCONTROLLED", codes(spec, "WARN"))

    def test_a_change_of_cut_is_one_feature_not_two(self):
        """`parts` and `cuts` are two keys for one thing — how the whole is cut — so a pair that
        swaps them has changed one feature."""
        self.assertNotIn("FIGURE_CONTRAST_UNCONTROLLED", codes(self.g3, "WARN"))

    def test_presentational_feature_may_not_predict_the_answer(self):
        """Lettering is not part of being a segment. If the only unlettered figures are
        segments, 'no letters' scores full marks without the mathematics."""
        spec = copy.deepcopy(self.g6)
        spec["figures"]["FA7"]["labels"] = ["L", "N"]      # undo the fix: unlettered => yes only
        self.assertIn("FIGURE_ANSWER_CUE", codes(spec, "WARN"))
        spec = copy.deepcopy(self.g6)
        for fid in ("FA2", "FA3", "FA5", "FA7"):
            spec["figures"][fid]["width_mm"] = 45          # every negative drawn smaller
        self.assertIn("FIGURE_ANSWER_CUE", codes(spec, "WARN"))

    def test_structural_features_are_allowed_to_predict_the_answer(self):
        """Every 'no' in g3 section B has unequal cuts or one part shaded: that IS the concept
        and is supposed to predict the answer. Only how a figure looks is audited."""
        self.assertNotIn("FIGURE_ANSWER_CUE", codes(self.g3, "WARN"))

    def test_fact_table_has_a_ceiling(self):
        g5 = load("g5_evs_water_states.json")
        spec = copy.deepcopy(g5)
        t = item(spec, "Q5")["table"]
        t["headers"] = t["headers"] + ["Everyday example"]
        t["rows"] = [r + [None] for r in t["rows"]]
        item(spec, "Q5")["answer"] = [r + ["x"] for r in item(spec, "Q5")["answer"]]
        self.assertIn("TABLE_TOO_DENSE", codes(spec, "WARN"))
        self.assertNotIn("TABLE_TOO_DENSE", codes(g5, "WARN"))       # 4 x 4 = 16 is the ceiling

    def test_roles_are_inert_until_declared_then_required_on_all(self):
        spec = copy.deepcopy(self.g6)
        for f in spec["figures"].values():
            f.pop("role", None); f.pop("perceives", None)
        self.assertEqual([c for c in codes(spec, "WARN") if c in ("FIGURE_NO_ROLE", "FIGURE_NO_JOB")], [])
        spec["figures"]["FA1"]["role"] = "example"
        spec["figures"]["FA1"]["perceives"] = "a plain segment"
        self.assertIn("FIGURE_NO_ROLE", codes(spec, "WARN"))
        spec = copy.deepcopy(self.g6)
        spec["figures"]["FA1"].pop("perceives")
        self.assertIn("FIGURE_NO_JOB", codes(spec, "WARN"))

    def test_decoration_is_not_required(self):
        spec = copy.deepcopy(self.g6)
        spec["figures"]["FA6"]["role"] = "decorative"
        self.assertIn("FIGURE_DECORATIVE", codes(spec, "WARN"))
        spec["figures"]["FA6"]["role"] = "ornamental"
        self.assertIn("FIGURE_ROLE", codes(spec, "ERROR"))

    def test_g6_pairs_are_the_positive_minus_one_condition(self):
        F = self.g6["figures"]
        for pos, neg in (("FA1", "FA2"), ("FA4", "FA5"), ("FA7", "FA8")):
            with self.subTest(pair=(pos, neg)):
                self.assertEqual((F[pos]["a"], F[pos]["b"]), (F[neg]["a"], F[neg]["b"]))
        self.assertEqual(F["FA4"].get("internal"), F["FA5"].get("internal"))
        unlettered = {fid for fid, f in F.items() if "labels" in f and not f["labels"]}
        kinds = {F[f]["kind"] == "segment" for f in unlettered}
        self.assertEqual(kinds, {True, False}, "unlettered figures must fall on both sides of the answer")


class Communication(unittest.TestCase):
    """The example set as a communication: what is meant to be inferred, the signal held while
    the examples move, and the wrong generalisations the set must rule out."""

    def setUp(self):
        self.g4 = load("g4_rounding_nearest_ten.json")
        self.g6 = load("g6_line_segments.json")

    def es(self, spec, sid):
        return next(e for e in spec["example_sets"] if e["section"] == sid)

    def test_declared_communications_validate_clean(self):
        for name in ("g4_rounding_nearest_ten.json", "g6_line_segments.json"):
            spec = load(name)
            with self.subTest(example=name):
                self.assertTrue(any(e.get("target") for e in spec["example_sets"]))
                self.assertEqual([c for c in codes(spec, "WARN") if c.startswith(("COMMUNICATION", "WORDING_NOT", "BOUNDARY"))], [])

    def test_inert_until_declared(self):
        spec = copy.deepcopy(self.g6)
        for e in spec["example_sets"]:
            for k in ("target", "intended_generalisation", "wording", "rules_out"):
                e.pop(k, None)
        self.assertEqual([c for c in codes(spec, "WARN") if c.startswith("COMMUNICATION")], [])

    def test_target_must_be_a_unit(self):
        spec = copy.deepcopy(self.g6)
        self.es(spec, "A")["target"] = "U_nope"
        self.assertIn("COMMUNICATION_REF", codes(spec, "ERROR"))

    def test_the_set_must_say_what_is_meant_to_be_inferred_and_what_it_rules_out(self):
        # g4 section A establishes its target, so all three are required there; g6's section C only
        # expands one, and varied wording is the point of expansion (tested separately below).
        for field, want in (("intended_generalisation", "COMMUNICATION_NO_GENERALISATION"),
                            ("wording", "COMMUNICATION_NO_WORDING"),
                            ("rules_out", "COMMUNICATION_NO_MISRULES")):
            spec = copy.deepcopy(self.g4)
            self.es(spec, "A").pop(field)
            with self.subTest(field=field):
                self.assertIn(want, codes(spec, "WARN"))

    def test_wording_is_required_only_while_establishing(self):
        """Stable wording is an initial-teaching rule; a set that only expands a target is meant
        to vary the words so the learner generalises across instructions too."""
        spec = copy.deepcopy(self.g6)
        self.es(spec, "C").pop("wording", None)          # U_naming: phases ["expand"]
        self.assertNotIn("COMMUNICATION_NO_WORDING", codes(spec, "WARN"))

    def test_wording_must_actually_be_held(self):
        """The wording principle: if the words and the example move together, the learner has to
        work out which change mattered."""
        spec = copy.deepcopy(self.g4)
        item(spec, "Q3")["stem"] = "Which ten is 31 nearest to?"
        self.assertIn("WORDING_NOT_HELD", codes(spec, "WARN"))

    def test_wording_placeholder_stands_for_the_part_that_changes(self):
        spec = copy.deepcopy(self.g4)
        self.assertNotIn("WORDING_NOT_HELD", codes(spec, "WARN"))   # "Round ___ to the nearest ten." fits every stem

    def test_a_declared_boundary_must_be_shown_when_establishing(self):
        """Structural requirement 4: the negatives establish the boundary. A concept that declares
        near misses, taught by a set with no contrast, promised a boundary it never draws."""
        spec = copy.deepcopy(self.g4)
        self.es(spec, "A")["contrasts"] = []
        self.assertIn("BOUNDARY_DECLARED_NOT_SHOWN", codes(spec, "WARN"))


class InstructionalUnits(unittest.TestCase):
    """The instructional-design level: one new thing at a time, and what this sheet does with it.

    A skill is a capability and a target is the one new relation being established now; they are
    different sizes, and collapsing them is how a sheet ends up trying to establish five things
    at once. These rules stay silent until a sheet declares `instructional_units`.
    """

    def setUp(self):
        self.g4 = load("g4_rounding_nearest_ten.json")

    def unit(self, spec, uid):
        return next(u for u in spec["instructional_units"] if u["id"] == uid)

    def test_worked_examples_with_units_declare_them_completely(self):
        for name in ("g4_rounding_nearest_ten.json", "g6_line_segments.json"):
            spec = load(name)
            with self.subTest(example=name):
                self.assertTrue(spec.get("instructional_units"), "example should model the unit layer")
                for u in spec["instructional_units"]:
                    self.assertTrue(u.get("target"), f"{u['id']}: no target")
                    self.assertIn(u.get("target_kind"), S.TARGET_KINDS, f"{u['id']}: target_kind")
                    self.assertTrue(u.get("establishes"), f"{u['id']}: serves no skill")
                    self.assertTrue(u.get("test_items"), f"{u['id']}: no generalisation test")
                    for p in u.get("phases") or []:
                        self.assertIn(p, S.INSTRUCTIONAL_PHASES)

    def test_units_are_inert_until_declared(self):
        spec = copy.deepcopy(self.g4)
        spec.pop("instructional_units")
        self.assertEqual([c for c in codes(spec, "WARN") if c.startswith(("UNIT_", "TARGET_", "PHASE_"))], [])

    def test_one_new_thing_per_unit(self):
        spec = copy.deepcopy(self.g4)
        self.unit(spec, "U_nearest")["target"] = "Round a number to the nearest ten and explain why it is nearer."
        self.assertIn("TWO_NEW_THINGS", codes(spec, "WARN"))

    def test_target_may_not_be_a_topic_or_a_state_of_knowing(self):
        for text, want in (("Rounding and estimation.", "TARGET_IS_A_TOPIC"),
                           ("Understand place value in rounding.", "TARGET_NOT_A_RELATION")):
            spec = copy.deepcopy(self.g4)
            self.unit(spec, "U_nearest")["target"] = text
            with self.subTest(target=text):
                self.assertIn(want, codes(spec, "WARN"))

    def test_phase_must_agree_with_the_stage_of_its_sections(self):
        """D1 establishes, D2-D3 expand, D4-D5 integrate. A unit claiming only to integrate
        while owning a D1 section has one of the two labels wrong."""
        spec = copy.deepcopy(self.g4)
        self.unit(spec, "U_nearest")["phases"] = ["integrate"]
        self.assertIn("PHASE_STAGE_MISMATCH", codes(spec, "WARN"))

    def test_a_worksheet_cannot_establish_a_target_with_no_teaching_recorded(self):
        """A worksheet is a delivery format. On its own it gives practice and evidence; it does
        not establish a new discrimination."""
        spec = copy.deepcopy(self.g4)
        spec["preparation"] = ""
        self.assertIn("ESTABLISH_WITHOUT_TEACHING", codes(spec, "WARN"))

    def test_generalisation_test_must_be_unprompted(self):
        spec = copy.deepcopy(self.g4)
        self.unit(spec, "U_nearest")["test_items"] = ["Q1", "Q2"]   # both still carry the number line
        self.assertIn("UNIT_TEST_STILL_PROMPTED", codes(spec, "WARN"))
        spec = copy.deepcopy(self.g4)
        self.unit(spec, "U_nearest")["test_items"] = []
        self.assertIn("UNIT_NO_TEST", codes(spec, "WARN"))

    def test_unit_must_serve_a_skill_not_a_competency(self):
        spec = copy.deepcopy(self.g4)
        self.unit(spec, "U_nearest")["establishes"] = []
        self.assertIn("UNIT_SERVES_NOTHING", codes(spec, "WARN"))
        spec = copy.deepcopy(self.g4)
        spec["objectives"].append({"id": "COMP9", "level": "competency", "text": "Estimate sensibly in shopping.",
                                   "requires": ["S1", "S3"], "range": "money problems"})
        self.unit(spec, "U_nearest")["establishes"] = ["COMP9"]
        self.assertIn("UNIT_REF", codes(spec, "WARN"))

    def test_unit_references_must_resolve(self):
        for field, value, want in (("uses_concepts", ["K_nope"], "CONCEPT_REF"),
                                   ("sections", ["Z"], "UNIT_REF"),
                                   ("test_items", ["Q999"], "UNIT_REF")):
            spec = copy.deepcopy(self.g4)
            self.unit(spec, "U_nearest")[field] = value
            with self.subTest(field=field):
                self.assertIn(want, codes(spec, "ERROR"))


class Templates(unittest.TestCase):
    def setUp(self):
        self.g7 = load("g7_integers_generated.json")

    def test_deterministic_and_varied(self):
        a = S.instantiate(S.normalise(self.g7), seed=3)
        b = S.instantiate(S.normalise(self.g7), seed=3)
        c = S.instantiate(S.normalise(self.g7), seed=4)
        self.assertEqual(json.dumps(a, sort_keys=True), json.dumps(b, sort_keys=True))
        self.assertNotEqual(json.dumps(a, sort_keys=True), json.dumps(c, sort_keys=True))
        placeholder = re.compile(r"\{[=A-Za-z_]")
        for it in a["items"]:
            self.assertIsNone(placeholder.search(json.dumps(it)), "placeholder survived instantiation")
        self.assertIsNone(placeholder.search(json.dumps(a["figures"])))
        rep, _ = checks.validate(a)
        self.assertTrue(rep.passed)

    def test_generated_keys_are_correct(self):
        for seed in range(1, 12):
            inst = S.instantiate(S.normalise(self.g7), seed=seed)
            rep, _ = checks.validate(inst)
            self.assertTrue(rep.passed, f"seed {seed}: {[f.message for f in rep.findings if f.severity == 'ERROR']}")
            q3 = item(inst, "Q3")
            v = q3["generated_from"]["vars"]
            expected = oracle.evaluate(f"{v['a']} - {v['b']}")
            self.assertTrue(oracle.values_equal(S.resolve_mcq_answer(q3)["text"], expected))

    def test_constraints_respected(self):
        for seed in range(1, 30):
            inst = S.instantiate(S.normalise(self.g7), seed=seed)
            v = item(inst, "Q3")["generated_from"]["vars"]
            self.assertGreater(oracle.parse_value(v["a"]), oracle.parse_value(v["b"]))

    def test_shuffle_options_keeps_key(self):
        sys.path.insert(0, str(ROOT / "scripts"))
        import make_variants  # noqa: E402
        import random
        inst = S.instantiate(S.normalise(self.g7), seed=5)
        before = {it["id"]: S.resolve_mcq_answer(it)["text"] for it in inst["items"] if it["type"] == "mcq"}
        make_variants.shuffle_options(inst, random.Random(1))
        after = {it["id"]: S.resolve_mcq_answer(it)["text"] for it in inst["items"] if it["type"] == "mcq"}
        self.assertEqual(before, after)
        rep, _ = checks.validate(inst)
        self.assertTrue(rep.passed)


class Markup(unittest.TestCase):
    def test_two_blanks_do_not_become_an_underline(self):
        """`__underline__` must not pair the tail of one ____ blank with the head of the next."""
        from wslib import markup
        out = markup.inline("A square has ____ equal sides and ____ right angles.")
        self.assertNotIn("<u>", out)
        self.assertEqual(out.count('class="blank"'), 2)
        self.assertIn("equal sides and", out)
        self.assertEqual(markup.plain("A square has ____ equal sides and ____ right angles."),
                         "A square has ___ equal sides and ___ right angles.")

    def test_blank_count_matches_the_validator(self):
        from wslib import markup
        for stem, n in [("____", 1), ("a ____ b ____ c", 2), ("____ ____ ____", 3), ("no blanks", 0)]:
            self.assertEqual(S.blanks_in(stem), n)
            self.assertEqual(markup.inline(stem).count('class="blank"'), n)

    def test_emphasis_still_works_alongside_blanks(self):
        from wslib import markup
        out = markup.inline("Is it **not** ____ ? Write __here__. H_{2}O and cm^{2} and [[3/4]]")
        for frag in ("<b>not</b>", "<u>here</u>", "<sub>2</sub>", "<sup>2</sup>", 'class="frac"', 'class="blank"'):
            self.assertIn(frag, out)

    def test_sentinel_cannot_be_injected(self):
        from wslib import markup
        out = markup.inline("a \x000\x00 b ____")
        self.assertEqual(out.count('class="blank"'), 1)
        self.assertNotIn("\x00", out)


class ClaimChecks(unittest.TestCase):
    """`equals` turns a computed value into a yes/no verdict, for 'X says ... is X right?'."""

    def base(self, answer, check):
        spec = load("g3_fractions_halves_quarters.json")
        q = item(spec, "Q5")
        q.update(type="true_false", stem="Ravi says half of 14 is 7. Is Ravi right?",
                 figure_ids=[], answer=answer, check=check, follow_up="Show why.")
        q.pop("accept", None)
        return spec

    def test_arithmetic_equals_true_and_false(self):
        spec = self.base("yes", {"type": "arithmetic", "expression": "1/2 * 14", "equals": "7"})
        self.assertNotIn("KEY_MISMATCH", codes(spec, "ERROR"))
        spec = self.base("no", {"type": "arithmetic", "expression": "1/2 * 14", "equals": "7"})
        self.assertIn("KEY_MISMATCH", codes(spec, "ERROR"))
        spec = self.base("no", {"type": "arithmetic", "expression": "1/2 * 14", "equals": "8"})
        self.assertNotIn("KEY_MISMATCH", codes(spec, "ERROR"))

    def test_compare_equals(self):
        spec = self.base("yes", {"type": "compare", "left": "3/4", "right": "5/8", "equals": "greater than"})
        self.assertNotIn("KEY_MISMATCH", codes(spec, "ERROR"))
        spec = self.base("yes", {"type": "compare", "left": "1/8", "right": "1/2", "equals": "greater than"})
        self.assertIn("KEY_MISMATCH", codes(spec, "ERROR"))

    def test_plain_checks_still_return_values(self):
        spec = load("g3_fractions_halves_quarters.json")
        self.assertNotIn("KEY_MISMATCH", codes(spec, "ERROR"))


class SectionExtras(unittest.TestCase):
    def spec_with(self, **section_extra):
        spec = load("g3_fractions_halves_quarters.json")
        spec["sections"][1].update(section_extra)
        return spec

    def test_page_break_and_note_render(self):
        spec = self.spec_with(page_break_before=True,
                              note={"title": "Example", "text": "Half of 8 is 4. Share into **2** equal groups."})
        rep, norm = checks.validate(spec)
        self.assertTrue(rep.passed, [f.message for f in rep.findings if f.severity == "ERROR"])
        html = render.render_learner(norm)
        self.assertIn("page-break", html)
        self.assertIn("sec-note", html)
        self.assertIn("Share into <b>2</b> equal groups.", html)
        self.assertEqual(render.leak_scan(html, norm), [])

    def test_note_accepts_a_plain_string(self):
        _, norm = checks.validate(self.spec_with(note="Look at the whole shape first."))
        self.assertIn("Look at the whole shape first.", render.render_learner(norm))

    def test_note_shape_is_validated(self):
        self.assertIn("SECTION_NOTE", codes(self.spec_with(note={"title": "x"}), "ERROR"))

    def test_note_language_is_checked(self):
        spec = self.spec_with(note="Look at the stimulus and then write down every single one of the answers you can find.")
        found = codes(spec, "WARN")
        self.assertIn("JARGON", found)
        self.assertIn("LONG_SENTENCE", found)


class Localisation(unittest.TestCase):
    BASE = {
        "spec_version": "1.0", "worksheet_id": "L10N", "title": "जोड़", "grade": 2, "subject": "गणित",
        "language": "hi", "purpose": "independent_practice", "show_marks": True,
        "preparation": "दो पाठ।",
        "objectives": [{"id": "LO1", "text": "जोड़ना।"}],
        "sections": [{"id": "A", "title": "जोड़ो", "items": ["Q1"]}],
        "items": [{"id": "Q1", "type": "numeric", "objective_ids": ["LO1"], "stem": "7 + 6 = ?",
                   "answer": "13", "check": {"type": "arithmetic", "expression": "7+6"},
                   "key_note": "सात से आगे गिनो।"}],
        "curriculum": {"alignment_status": "unverified"},
        "justifications": {"ALIGNMENT_UNVERIFIED": "जाँच बाकी है।"},
        "provenance": {"status": "draft"},
    }

    def test_hindi_sheet_furniture_is_hindi(self):
        rep, norm = checks.validate(copy.deepcopy(self.BASE))
        self.assertTrue(rep.passed, [f.message for f in rep.findings if f.severity == "ERROR"])
        learner = render.render_learner(norm)
        for want in ("कक्षा 2", "उत्तर:", "अंक:", "छात्र पत्र"):
            self.assertIn(want, learner, want)
        self.assertNotIn("Grade 2", learner)
        self.assertNotIn("Learner sheet", learner)
        self.assertIn("शिक्षक कुंजी", render.render_key(norm))

    def test_english_is_unchanged_and_overridable(self):
        spec = copy.deepcopy(self.BASE)
        spec["language"] = "en"
        learner = render.render_learner(S.normalise(spec))
        self.assertIn("Grade 2", learner)
        self.assertIn("Answer:", learner)
        spec["labels"] = {"answer": "Write here:", "learner": "Pupil copy"}
        learner = render.render_learner(S.normalise(spec))
        self.assertIn("Write here:", learner)
        self.assertIn("Pupil copy", learner)
        self.assertNotIn("Answer:", learner)

    def test_unknown_language_falls_back_to_english(self):
        spec = copy.deepcopy(self.BASE)
        spec["language"] = "ta"
        self.assertIn("Grade 2", render.render_learner(S.normalise(spec)))


class Renderer(unittest.TestCase):
    def test_leak_scan_catches_planted_leak(self):
        spec = load("g6_line_segments.json")
        item(spec, "C1")["stem"] = "Name this line segment. (It is PQ.)"
        norm = S.normalise(spec)
        html = render.render_learner(norm)
        self.assertTrue(render.leak_scan(html, norm))

    def test_leak_scan_numeric_answer_is_scoped_to_its_own_item(self):
        """One item's number appearing under a different question is not a give-away."""
        spec = load("g3_fractions_halves_quarters.json")
        q = item(spec, "Q15")
        q.update(type="numeric", answer="13", stem="How many counters are there?", figure_ids=[])
        q.pop("check"); q.pop("rubric", None)
        q["answer_space"] = {"kind": "inline"}
        other = item(spec, "Q1")
        other["stem"] = "There are 13 beads. What fraction is shaded?"
        norm = S.normalise(spec)
        html = render.render_learner(norm)
        self.assertEqual(render.leak_scan(html, norm), [])          # 13 sits under another question
        q["stem"] = "How many counters are there? There are 13."     # now it is next to its own
        norm = S.normalise(spec)
        self.assertTrue(render.leak_scan(render.render_learner(norm), norm))

    def test_leak_scan_phrase_travels_between_items(self):
        """A worded answer is a give-away wherever it appears."""
        spec = load("g6_line_segments.json")
        q = item(spec, "C1")
        q["answer"] = "two endpoints"
        q["accept"] = []
        q.pop("check", None)
        item(spec, "C3")["stem"] = "Find a straight edge. It has two endpoints. Where are they?"
        norm = S.normalise(spec)
        self.assertTrue(render.leak_scan(render.render_learner(norm), norm))

    def test_leak_scan_ignores_question_numbers_and_marks(self):
        """A numeric answer that equals a question number or a mark count is not a leak."""
        spec = load("g3_fractions_halves_quarters.json")
        spec["show_marks"] = True
        q = item(spec, "Q15")
        q["answer"] = "15"          # Q15 is also printed as the numeral 15
        q["marks"] = 15
        q.pop("check")
        norm = S.normalise(spec)
        html = render.render_learner(norm)
        self.assertNotIn("15.", render._scan_text(html))
        self.assertEqual(render.leak_scan(html, norm), [])

    def test_leak_scan_ignores_figure_text_but_still_reads_prose(self):
        """Figure labels are excluded by design; the surrounding words are not."""
        spec = load("g6_line_segments.json")
        spec["figures"]["FC1"]["labels"] = ["PQ", "Z"]   # answer string inside the SVG
        norm = S.normalise(spec)
        html = render.render_learner(norm)
        self.assertEqual(render.leak_scan(html, norm), [])
        self.assertNotIn("pq", render._scan_text(html))
        self.assertIn("name this line segment", render._scan_text(html))

    def test_scan_text_keeps_instructions_and_options(self):
        spec = load("g5_evs_water_states.json")
        text = render._scan_text(render.render_learner(S.normalise(spec)))
        self.assertIn("use our lesson words", text)
        self.assertIn("water vapour from the air cools on the glass", text)
        self.assertNotIn("g5_evs_water_states_a", text)  # footer id is chrome

    def test_markup_is_escaped(self):
        spec = load("g3_fractions_halves_quarters.json")
        item(spec, "Q1")["stem"] = "<script>alert(1)</script> What fraction is shaded?"
        html = render.render_learner(S.normalise(spec))
        self.assertNotIn("<script>alert", html)
        self.assertIn("&lt;script&gt;", html)

    def test_key_contains_answers_and_build_record(self):
        spec = load("g3_fractions_halves_quarters.json")
        rep, norm = checks.validate(spec)
        key = render.render_key(norm, None, rep.to_dict(), {"generated_at": "now", "spec_sha256": "abc" * 22})
        self.assertIn("Build record", key)
        self.assertIn("NOT verified", key)
        self.assertIn("Class tally", key)
        self.assertIn("MC1", key)

    def test_learner_has_no_key_fields(self):
        spec = load("g5_evs_water_states.json")
        html = render._visible_text(render.render_learner(S.normalise(spec)))
        for word in ("melts", "evaporates", "freezes", "rubric", "probes"):
            self.assertNotIn(word, html)


if __name__ == "__main__":
    unittest.main(verbosity=1)
