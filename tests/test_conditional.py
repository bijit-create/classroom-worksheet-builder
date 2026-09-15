"""Run with python -m unittest discover -s tests -p 'test_*.py'."""
import copy
import unittest

from run_tests import load, codes, checks, render


class ConditionalChecks(unittest.TestCase):
    def setUp(self):
        self.s = load("g4_rounding_nearest_ten.json")
        self.sc = self.s["difficulty_plan"]["scaffolds"][0]

    def aided(self):
        self.s["support_policy"] = {
            "mode": "aided_practice", "permitted_scaffolds": [self.sc["id"]],
            "evidence_claim": "Can round using the supplied number line.",
            "limits": "Does not establish unaided rounding."
        }
        self.sc.pop("fades_at", None)
        self.sc.pop("unprompted_test", None)

    def test_aided_practice_can_retain_help(self):
        self.aided()
        found = codes(self.s)
        self.assertNotIn("SCAFFOLD_NEVER_FADED", found)
        self.assertNotIn("SCAFFOLD_NO_TEST", found)
        self.assertIn("AIDED_EVIDENCE", found)

    def test_unaided_claim_cannot_retain_help(self):
        self.aided()
        self.s["support_policy"]["mode"] = "unaided_evidence"
        self.assertIn("SUPPORT_POLICY_CONTRADICTION", codes(self.s, "ERROR"))
        self.assertIn("SCAFFOLD_NO_TEST", codes(self.s))

    def test_incomplete_policy_does_not_waive_fading(self):
        self.aided()
        del self.s["support_policy"]["limits"]
        self.assertIn("SUPPORT_POLICY_SHAPE", codes(self.s, "ERROR"))
        self.assertIn("SCAFFOLD_NO_TEST", codes(self.s))

    def test_permitted_scaffold_must_exist(self):
        self.aided()
        self.s["support_policy"]["permitted_scaffolds"] = ["missing"]
        self.assertIn("SUPPORT_POLICY_REF", codes(self.s, "ERROR"))
        self.assertIn("SCAFFOLD_NO_TEST", codes(self.s))

    def test_retained_help_cannot_be_in_support_none_stage(self):
        self.aided()
        self.s["difficulty_plan"]["stages"][0]["demands"]["support"] = "none"
        self.assertIn("SUPPORT_POLICY_CONTRADICTION", codes(self.s, "ERROR"))

    def test_existing_bad_fade_reference_still_fails(self):
        self.aided()
        self.sc["fades_at"] = "missing"
        self.assertIn("SCAFFOLD_REF", codes(self.s, "ERROR"))

    def test_colour_without_classification_requires_review(self):
        self.sc["mechanism"] = "Highlight the sign in blue"
        found = codes(self.s)
        self.assertIn("CUE_REVIEW_REQUIRED", found)
        self.assertNotIn("SCAFFOLD_IRRELEVANT_CUE", found)

    def test_relevant_highlight_is_not_an_answer_code(self):
        self.sc.update(mechanism="Highlight the sign in blue", cue_role="relevant_feature",
                       cue_rationale="The sign is present in the terminal task; the learner must still choose and execute the operation.")
        self.assertNotIn("SCAFFOLD_IRRELEVANT_CUE", codes(self.s))
        self.assertIn("COLOUR_PRINT_REVIEW", codes(self.s, "WARN"))

    def test_answer_code_rejected_without_colour(self):
        self.sc.update(mechanism="Put a star beside the correct option", cue_role="answer_code")
        self.assertIn("SCAFFOLD_IRRELEVANT_CUE", codes(self.s, "ERROR"))

    def test_relevant_colour_requires_rationale(self):
        self.sc.update(mechanism="Highlight the sign in blue", cue_role="relevant_feature")
        self.assertIn("CUE_RATIONALE", codes(self.s, "ERROR"))

    def diagnostic(self, correct="(2+3)^2", wrong="2^2+3^2"):
        i = self.s["items"][0]
        i.update(type="numeric", stem="Calculate (2 + 3) squared.", answer="25",
                 check={"type": "arithmetic", "expression": correct})
        i["diagnostic_check"] = {
            "tests": "Distinguishes squaring the sum from squaring each addend.",
            "does_not_test": "Does not establish a stable belief or symbolic expansion.",
            "follow_up": "Ask for two equal brackets and the four products, then retry a new example.",
            "alternatives": [{"id": "separate_squares", "expression": wrong}]
        }
        return i

    def test_separating_instance_passes(self):
        self.diagnostic()
        found = codes(self.s)
        self.assertNotIn("DIAGNOSTIC_COLLISION", found)
        self.assertNotIn("DIAGNOSTIC_UNCHECKABLE", found)

    def test_zero_case_cannot_diagnose_missing_cross_term(self):
        self.diagnostic("(0+3)^2", "0^2+3^2")
        self.assertIn("DIAGNOSTIC_COLLISION", codes(self.s, "ERROR"))

    def test_two_wrong_rules_need_separating_follow_up(self):
        i = self.diagnostic()
        i["diagnostic_check"]["alternatives"].append({"id": "other_rule", "expression": "13"})
        self.assertIn("DIAGNOSTIC_AMBIGUITY", codes(self.s, "WARN"))

    def test_unknown_expression_does_not_pass(self):
        self.diagnostic(wrong="unknown+2")
        self.assertIn("DIAGNOSTIC_UNCHECKABLE", codes(self.s, "ERROR"))

    def test_missing_item_oracle_is_not_silently_accepted(self):
        i = self.diagnostic()
        del i["check"]
        self.assertIn("DIAGNOSTIC_UNCHECKABLE", codes(self.s, "ERROR"))

    def test_missing_followup_fails(self):
        i = self.diagnostic()
        del i["diagnostic_check"]["follow_up"]
        self.assertIn("DIAGNOSTIC_SHAPE", codes(self.s, "ERROR"))

    def test_bad_shapes_report_errors(self):
        for value in (None, [], "aided", {"mode": "aided_practice", "permitted_scaffolds": [[]]}):
            with self.subTest(value=value):
                self.s["support_policy"] = value
                self.assertIn("SUPPORT_POLICY_SHAPE", codes(self.s, "ERROR"))
        i = self.diagnostic()
        for value in (None, [], "rule", {"alternatives": [None]}):
            i["diagnostic_check"] = value
            self.assertIn("DIAGNOSTIC_SHAPE", codes(self.s, "ERROR"))

    def test_teacher_only_fields_render_and_leak_scan_detects_injection(self):
        self.aided()
        i = self.diagnostic()
        rep, normal = checks.validate(self.s)
        teacher = render.render_key(normal, validation=rep.to_dict())
        learner = render.render_learner(normal)
        note = i["diagnostic_check"]["follow_up"]
        self.assertIn(note, teacher)
        self.assertNotIn(note, learner)
        self.assertNotIn(self.s["support_policy"]["limits"], learner)
        self.assertTrue(render.leak_scan(learner.replace('</body>', note + '</body>'), normal))
        claim = self.s["support_policy"]["limits"]
        self.assertTrue(render.leak_scan(learner.replace('</body>', claim + '</body>'), normal))


if __name__ == "__main__":
    unittest.main()
