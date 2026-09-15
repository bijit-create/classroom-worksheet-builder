#!/usr/bin/env python3
"""Make parallel forms (Set A, Set B, ...) from one spec.

    python make_variants.py spec.json [--sets 2] [--seed 7] [--labels A,B,C]
                            [--shuffle-options] [--shuffle-items] [--out DIR]

For each set:
  * items with a `generator` are re-drawn with a seed derived from --seed and the set index,
    `{var}` and `{= expr}` placeholders are filled, and answers recomputed by the oracle;
  * with --shuffle-options, mcq options are reordered (ids re-lettered, the answer follows);
  * with --shuffle-items, items are reordered inside each section that has "shuffle": true
    (or every section when the flag is given twice: --shuffle-items --shuffle-items);
  * the worksheet_id gets a _A/_B suffix and the subtitle gets "Set A"/"Set B".

Every set is validated. Sets with ERRORs are still written (so you can see why) but
reported, and the exit code is 1.
"""
from __future__ import annotations

import argparse
import copy
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from wslib import checks, spec as S  # noqa: E402

for _stream in (sys.stdout, sys.stderr):
    if hasattr(_stream, "reconfigure"):
        _stream.reconfigure(encoding="utf-8", errors="replace")


def shuffle_options(spec: dict, rng: random.Random) -> None:
    for it in spec.get("items", []):
        if it.get("type") != "mcq" or not isinstance(it.get("options"), list):
            continue
        correct = S.resolve_mcq_answer(it)
        opts = list(it["options"])
        rng.shuffle(opts)
        letters = [o.get("id") for o in it["options"]]
        for o, new_id in zip(opts, letters):
            o["id"] = new_id
        it["options"] = opts
        if correct is not None:
            it["answer"] = correct["id"]


def shuffle_items(spec: dict, rng: random.Random, every: bool) -> None:
    for sec in spec.get("sections", []):
        if every or sec.get("shuffle"):
            ids = list(sec.get("items") or [])
            rng.shuffle(ids)
            sec["items"] = ids


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--sets", type=int, default=2)
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--labels", default="A,B,C,D,E,F")
    ap.add_argument("--shuffle-options", action="store_true")
    ap.add_argument("--shuffle-items", action="count", default=0, help="once: sections marked shuffle:true; twice: every section")
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    try:
        raw, base = S.load(a.spec)
    except S.SpecError as e:
        print(f"cannot read spec: {e}", file=sys.stderr)
        return 2
    labels = [x.strip() for x in a.labels.split(",") if x.strip()]
    if a.sets > len(labels):
        print(f"need {a.sets} labels, have {len(labels)}; pass --labels", file=sys.stderr)
        return 2
    out = Path(a.out) if a.out else base / "variants"
    out.mkdir(parents=True, exist_ok=True)
    failed = 0
    for i in range(a.sets):
        label = labels[i]
        seed = a.seed * 1000 + i
        s = S.normalise(raw)
        try:
            s = S.instantiate(s, seed=seed) if S.has_templates(s) else s
        except S.SpecError as e:
            print(f"set {label}: {e}")
            failed += 1
            continue
        rng = random.Random(seed + 17)
        if a.shuffle_options:
            shuffle_options(s, rng)
        if a.shuffle_items:
            shuffle_items(s, rng, every=a.shuffle_items >= 2)
        s["worksheet_id"] = f"{raw.get('worksheet_id', 'worksheet')}_{label}"
        s["subtitle"] = (f"{raw.get('subtitle')} · " if raw.get("subtitle") else "") + f"Set {label}"
        s.setdefault("provenance", {})["variant"] = {"set": label, "seed": seed, "from": raw.get("worksheet_id")}
        rep, _ = checks.validate(s, base)
        d = rep.to_dict()
        path = out / f"{s['worksheet_id']}.json"
        path.write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
        state = "ok" if d["passed"] else f"{d['counts']['ERROR']} ERROR(s)"
        print(f"set {label}: {path.name} — validation {state}, {d['counts']['WARN']} open warning(s)")
        for f in d["findings"]:
            if f["severity"] == "ERROR":
                print(f"    [{f['code']}] {f['location']}: {f['message']}")
        if not d["passed"]:
            failed += 1
    print(f"\n{a.sets - failed} of {a.sets} sets valid. Render each with render_worksheet.py.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
