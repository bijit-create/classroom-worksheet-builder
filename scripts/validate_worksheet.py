#!/usr/bin/env python3
"""Validate a worksheet spec.

    python validate_worksheet.py spec.json [--json report.json] [--strict] [--quiet]

Exit 0 when there are no ERRORs (or, with --strict, no ERRORs and no open WARNs).
Exit 1 otherwise. Exit 2 for an unreadable spec.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wslib import checks, spec as S  # noqa: E402

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")


def print_report(rep: dict, quiet: bool = False) -> None:
    order = ["ERROR", "WARN", "JUSTIFIED", "INFO"]
    c = rep["counts"]
    print(f"validation: {'PASSED' if rep['passed'] else 'FAILED'} — {c['ERROR']} error(s), {c['WARN']} open warning(s), {c['JUSTIFIED']} justified, {c['INFO']} info")
    meta = rep.get("meta", {})
    if meta:
        bits = [f"band={meta.get('band')}", f"max words/sentence={meta.get('max_words_per_sentence')}", f"estimated={meta.get('estimate_minutes')} min"]
        if meta.get("template_seed") is not None:
            bits.append(f"templates drawn with seed {meta['template_seed']}")
        print("  " + " · ".join(bits))
    for sev in order:
        rows = [f for f in rep["findings"] if f["severity"] == sev]
        if not rows or (quiet and sev in ("INFO", "JUSTIFIED")):
            continue
        print(f"\n{sev} ({len(rows)})")
        for f in rows:
            just = f" — justified: {f['justification']}" if f.get("justification") else ""
            print(f"  [{f['code']}] {f['location']}: {f['message']}{just}")
    if not rep["passed"]:
        print("\nFix every ERROR before rendering. Resolve or justify each WARN in spec.justifications, e.g. {\"CODE:Q3\": \"reason\"}.")
    elif c["WARN"]:
        print("\nNo errors. Resolve or justify the open warnings before release.")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--json", dest="json_out", help="write the full report as JSON")
    ap.add_argument("--strict", action="store_true", help="open warnings also fail")
    ap.add_argument("--quiet", action="store_true", help="hide INFO and already-justified lines")
    a = ap.parse_args(argv)
    try:
        raw, base = S.load(a.spec)
    except S.SpecError as e:
        print(f"cannot read spec: {e}", file=sys.stderr)
        return 2
    rep, _ = checks.validate(raw, base)
    d = rep.to_dict()
    if a.json_out:
        Path(a.json_out).write_text(json.dumps(d, indent=2, ensure_ascii=False), encoding="utf-8")
    print_report(d, a.quiet)
    if not d["passed"]:
        return 1
    if a.strict and d["counts"]["WARN"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
