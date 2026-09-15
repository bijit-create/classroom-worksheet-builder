#!/usr/bin/env python3
"""Print the text of a .docx (paragraphs and tables) using only the standard library.

    python extract_docx_text.py worksheet.docx [--json]

Used by the review skill to read an existing Word worksheet without extra packages.
Images are listed by name but not interpreted; describe them from the rendered file.
"""
from __future__ import annotations

import argparse
import json
import sys
import zipfile
from xml.etree import ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def _text(el) -> str:
    parts = []
    for node in el.iter():
        if node.tag == W + "t" and node.text:
            parts.append(node.text)
        elif node.tag == W + "tab":
            parts.append("\t")
        elif node.tag in (W + "br", W + "cr"):
            parts.append("\n")
    return "".join(parts)


def extract(path: str) -> dict:
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml")
        media = [n for n in z.namelist() if n.startswith("word/media/")]
    root = ET.fromstring(xml)
    body = root.find(W + "body")
    blocks = []
    for child in body:
        if child.tag == W + "p":
            t = _text(child).strip()
            if t:
                blocks.append({"kind": "paragraph", "text": t})
        elif child.tag == W + "tbl":
            rows = []
            for tr in child.iter(W + "tr"):
                rows.append([_text(tc).strip() for tc in tr.iter(W + "tc")])
            blocks.append({"kind": "table", "rows": rows})
    return {"blocks": blocks, "images": media}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("docx")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        data = extract(a.docx)
    except (zipfile.BadZipFile, KeyError, FileNotFoundError) as e:
        print(f"cannot read {a.docx}: {e}", file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0
    for b in data["blocks"]:
        if b["kind"] == "paragraph":
            print(b["text"])
        else:
            print("[table]")
            for r in b["rows"]:
                print("  | " + " | ".join(r) + " |")
    if data["images"]:
        print(f"\n[{len(data['images'])} image(s): {', '.join(m.split('/')[-1] for m in data['images'])}] — not interpreted; check them in the rendered file")
    return 0


if __name__ == "__main__":
    sys.exit(main())
