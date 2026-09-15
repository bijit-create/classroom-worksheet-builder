#!/usr/bin/env python3
"""Render a worksheet spec to a learner sheet and a separate answer key.

    python render_worksheet.py spec.json [--out DIR] [--pdf] [--pages] [--png] [--force] [--no-key]

Writes into DIR (default: <spec dir>/build/<worksheet_id>/):
    learner.html   the sheet learners get (no answers, no notes)
    key.html       answers, reasons, misconception tally, reteach routes, build record
    validation.json, build_record.json
    learner.pdf / key.pdf     with --pdf (needs Chrome or Edge)
    pages/*.png, contact_*.png  with --pages (needs --pdf and PyMuPDF): every page, plus
                              one contact sheet per document for a quick visual review
    learner_p1.png            with --png (first screen of the learner sheet)

Validation runs first. ERRORs block the render unless --force is given, and a
forced build is stamped as such in the build record. After rendering, the
learner HTML is scanned for every key-only string; any hit fails the build.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wslib import checks, render, spec as S  # noqa: E402
from validate_worksheet import print_report  # noqa: E402  (also switches the console to UTF-8)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--out", help="output directory")
    ap.add_argument("--pdf", action="store_true", help="also write PDFs with headless Chrome/Edge")
    ap.add_argument("--png", action="store_true", help="also write a first-page PNG preview of the learner sheet")
    ap.add_argument("--pages", action="store_true", help="with --pdf: rasterise every PDF page into pages/ for review (needs PyMuPDF)")
    ap.add_argument("--force", action="store_true", help="render even with validation errors (stamped in the build record)")
    ap.add_argument("--no-key", action="store_true", help="do not write the answer key")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args(argv)

    try:
        raw, base = S.load(a.spec)
    except S.SpecError as e:
        print(f"cannot read spec: {e}", file=sys.stderr)
        return 2
    rep, spec = checks.validate(raw, base)
    vd = rep.to_dict()
    print_report(vd, quiet=True)
    if not vd["passed"] and not a.force:
        print("\nrender blocked by validation errors (use --force to render a draft anyway)")
        return 1

    wid = spec.get("worksheet_id") or S.slug(spec.get("title", "worksheet"))
    out = Path(a.out) if a.out else base / "build" / wid
    out.mkdir(parents=True, exist_ok=True)
    spec_copy = out / "spec.json"
    shutil.copyfile(a.spec, spec_copy)

    learner_html = render.render_learner(spec, base)
    leaks = render.leak_scan(learner_html, spec)
    (out / "learner.html").write_text(learner_html, encoding="utf-8")
    build = {
        "worksheet_id": wid,
        "generated_at": render.now_iso(),
        "spec_sha256": render.sha256_file(a.spec),
        "spec_path": str(Path(a.spec).resolve()),
        "forced": bool(a.force and not vd["passed"]),
        "validation": vd["counts"],
        "leak_scan": leaks,
        "environment": render.environment(),
        "outputs": {},
        "not_checked": render.NOT_CHECKED,
        "status": spec.get("provenance", {}).get("status", "draft"),
    }
    if not a.no_key:
        key_html = render.render_key(spec, base, vd, build)
        (out / "key.html").write_text(key_html, encoding="utf-8")
    (out / "validation.json").write_text(json.dumps(vd, indent=2, ensure_ascii=False), encoding="utf-8")

    files = ["learner.html"] + ([] if a.no_key else ["key.html"])
    if a.pdf:
        for f in files:
            ok, msg = render.html_to_pdf(out / f, out / f.replace(".html", ".pdf"))
            build["outputs"][f.replace(".html", ".pdf")] = msg if not ok else "ok"
            print(f"  pdf {f.replace('.html', '.pdf')}: {'ok' if ok else 'FAILED — ' + msg}")
            if ok and a.pages:
                pok, pmsg, pfiles = render.pdf_pages_to_png(out / f.replace(".html", ".pdf"), out / "pages")
                build["outputs"][f"pages/{f.replace('.html', '')}"] = pmsg
                print(f"  pages for {f.replace('.html', '.pdf')}: {pmsg}" + ("" if pok else " (skipped)"))
                if pok:
                    sheet = out / f"contact_{f.replace('.html', '')}.png"
                    cok, cmsg = render.contact_sheet(pfiles, sheet)
                    build["outputs"][sheet.name] = "ok" if cok else cmsg
                    print(f"  contact sheet {sheet.name}: {'ok' if cok else 'FAILED — ' + cmsg}")
    if a.png:
        ok, msg = render.html_to_png(out / "learner.html", out / "learner_p1.png")
        build["outputs"]["learner_p1.png"] = "ok" if ok else msg
        print(f"  png learner_p1.png: {'ok' if ok else 'FAILED — ' + msg}")
    for f in files:
        build["outputs"][f] = "ok"
    for f in list(build["outputs"]):
        p = out / f
        if p.exists():
            build.setdefault("hashes", {})[f] = render.sha256_file(p)
    (out / "build_record.json").write_text(json.dumps(build, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"\nwrote {out}")
    for f in sorted(p.name for p in out.iterdir()):
        print(f"  {f}")
    if leaks:
        print("\nLEAK SCAN FAILED — key text found on the learner sheet:")
        for l in leaks:
            print(f"  {l}")
        return 1
    print("\nleak scan: clean (no answer or note text on the learner sheet)")
    print("Next: open learner.html (or the PDF) and look at every page before calling it done.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
