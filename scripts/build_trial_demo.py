"""Reproduce the diagnostic collision demo; failed specs never render."""
import copy
import json
from pathlib import Path

from wslib import checks, render

ROOT = Path(__file__).resolve().parents[1]


def main():
    output = ROOT / "trial-demo"
    output.mkdir(exist_ok=True)
    base = json.loads((ROOT / "skills/plan-worksheet/references/worked_examples/g4_rounding_nearest_ten.json").read_text(encoding="utf-8"))
    # Clarify an inherited teacher note; these are candidate interpretations.
    base["items"][1]["key_note"] = "Only the ones digit changed. Choosing the lower ten for both may indicate a dropping-the-ones rule; ask for the distances before interpreting it."
    base["items"][1]["error_notes"][0]["respond"] = "Count the gaps on the printed line: 6 back to 30, 4 forward to 40."
    outcomes = {}
    for name, index, number in (("collision", 0, 34), ("separating", 1, 36)):
        spec = copy.deepcopy(base)
        spec["items"][index]["diagnostic_check"] = {
            "tests": "Distinguishes nearest-ten rounding from always choosing the lower ten on this instance.",
            "does_not_test": "Does not establish a stable belief or performance without the printed line.",
            "follow_up": "Ask for the distances to both tens, then retry the original question and a new pair.",
            "alternatives": [{"id": "always_lower_ten", "expression": f"floor({number}/10)*10"}]
        }
        folder = output / name
        folder.mkdir(exist_ok=True)
        (folder / "spec.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
        rep, normal = checks.validate(spec)
        (folder / "validation.json").write_text(json.dumps(rep.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        outcomes[name] = {"passed": rep.passed, "errors": rep.count("ERROR"), "warnings": rep.count("WARN")}
        if rep.passed:
            learner = render.render_learner(normal)
            assert not render.leak_scan(learner, normal)
            (folder / "learner.html").write_text(learner, encoding="utf-8")
            (folder / "key.html").write_text(render.render_key(normal, validation=rep.to_dict()), encoding="utf-8")
    assert outcomes["collision"]["errors"] == 1, outcomes
    assert outcomes["separating"] == {"passed": True, "errors": 0, "warnings": 0}, outcomes
    (output / "results.json").write_text(json.dumps(outcomes, indent=2), encoding="utf-8")
    print(json.dumps(outcomes, indent=2))


if __name__ == "__main__":
    main()
