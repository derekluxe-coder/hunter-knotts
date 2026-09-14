"""14 Sep staging: pixel-md5 dedup helper for control-card pools.

Compares two named card sets (old vs new) by DECODED-pixel md5 (the C2PA
lesson: never byte md5) and prints SAME/DIFFERENT per word.
Usage: python scratch/prep_de/dedup_check_14sep.py
"""
import hashlib
import json
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
CROPS = ROOT / "scratch" / "mcp_crops"
MANIFEST = CROPS / "manifest.jsonl"


def pmd5(path):
    im = Image.open(path).convert("L")
    return hashlib.md5(im.tobytes()).hexdigest()[:10]


def manifest_cards():
    out = []
    for line in MANIFEST.open(encoding="utf-8"):
        if not line.strip():
            continue
        e = json.loads(line)
        f = e.get("file", "")
        if f.startswith("ctrl_") and not f.endswith("_clahe.jpg"):
            m = re.search(r"word=(\S+)", e.get("purpose", ""))
            out.append({"file": f, "base": e.get("base_id"),
                        "word": m.group(1) if m else None,
                        "ts": e.get("delivered", "")})
    return out


if __name__ == "__main__":
    pairs = [
        ("nata", "ctrl_20260911_185419_00.jpg", "ctrl_20260913_220632_00.jpg"),
        ("Joannes", "ctrl_20260911_185419_01.jpg", "ctrl_20260913_220632_01.jpg"),
        ("Georgius", "ctrl_20260911_185419_02.jpg", "ctrl_20260913_220632_02.jpg"),
        ("conjugum", "ctrl_20260911_185419_03.jpg", "ctrl_20260913_220632_03.jpg"),
    ]
    for word, old_f, new_f in pairs:
        po, pn = pmd5(CROPS / old_f), pmd5(CROPS / new_f)
        verdict = "SAME-INK" if po == pn else "DIFFERENT-INK"
        print(f"{word:10s} old {old_f} {po}  new {new_f} {pn}  {verdict}")
