#!/usr/bin/env python3
"""tworead.py — read every load-bearing crop TWICE, and let code compare them.

WHY
---
Derek's point, 1 Sep 2026: tesseract cannot read 18th-century German hand or
weathered carving, but Claude can — Claude read the Latin correctly all night.
So the reader that works should be used, and the CHECK should be built around
it rather than around an OCR engine that fails.

THE FAILURE THIS ADDRESSES
--------------------------
Claude read a gravestone as 1839; it says 1829. One reading, no comparison,
published. The 4x/6x/8x rule made a second look mandatory, but nothing compared
the two looks — Claude could quietly replace the first reading with the second
and no record would show they had ever differed.

HOW THIS WORKS
--------------
A crop is prepared TWICE with different processing — different scale, contrast,
inversion, threshold. Claude reads each and records the text WITHOUT the
comparison being made by Claude. `compare()` then does it: it extracts the
load-bearing tokens (digits, capitalised names) from both and reports any
disagreement.

A disagreement is not an error, it is AMBIGUITY MADE VISIBLE — and ambiguity
that is visible cannot be published as certain. The Jones stone's death years
disagree between passes, and they are recorded as ranges because of it.

WHAT IT DOES NOT DO
-------------------
If Claude reads the same crop wrongly in the SAME WAY twice, this passes. That
is a real gap. Different processing makes it less likely — the 1829 only became
legible under one particular enlargement — but it does not make it impossible.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
STORE = os.path.join(ROOT, "record", "tworead.json")

VARIANTS = {
    "A": {"scale": 4, "invert": False, "threshold": None, "note": "plain enlargement, autocontrast"},
    "B": {"scale": 8, "invert": True, "threshold": 128, "note": "inverted and thresholded at 8x"},
}


def prepare(image, box, variant, out):
    """Write one processed version of a crop, ready to be read."""
    from PIL import Image, ImageOps, ImageFilter
    src = None
    for base in (os.path.join(os.path.dirname(ROOT), "deploy", "main"), ROOT):
        p = os.path.join(base, image)
        if os.path.exists(p):
            src = p
            break
    if not src:
        raise SystemExit(f"tworead.py: cannot find {image}")
    v = VARIANTS[variant]
    im = Image.open(src).convert("L")
    w, h = im.size
    x0, y0, x1, y1 = box
    c = im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1)))
    c = c.resize((int(c.width * v["scale"]), int(c.height * v["scale"])), Image.LANCZOS)
    c = ImageOps.autocontrast(c).filter(ImageFilter.SHARPEN)
    if v["invert"]:
        c = ImageOps.invert(c)
    if v["threshold"]:
        c = c.point(lambda p: 255 if p > v["threshold"] else 0)
    c.thumbnail((3000, 3000))
    c.save(out)
    return out


def _load():
    return json.load(open(STORE, encoding="utf-8")) if os.path.exists(STORE) else {}


def save_reading(reading_id, variant, text, image=None, box=None):
    rows = _load()
    r = rows.setdefault(reading_id, {"image": image, "box": box, "readings": {}})
    if image:
        r["image"] = image
    if box:
        r["box"] = box
    r["readings"][variant] = text
    json.dump(rows, open(STORE, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return r


def tokens(text):
    """The parts of a reading that carry weight: years, day numbers, names."""
    t = text or ""
    years = set(re.findall(r"\b(1[5-9]\d\d|20\d\d)\b", t))
    nums = set(re.findall(r"\b(\d{1,3})\b", t)) - years
    names = {w for w in re.findall(r"\b[A-Z\u00c4\u00d6\u00dc][a-z\u00e4\u00f6\u00fc\u00df]{3,}\b", t)}
    return years, nums, names


def compare():
    """Compare the two readings of every crop. Returns the disagreements."""
    out = []
    for rid, r in _load().items():
        rd = r.get("readings", {})
        if len(rd) < 2:
            out.append((rid, "ONLY ONE READING", "a second, differently processed pass is required"))
            continue
        (ya, na, ma), (yb, nb, mb) = tokens(rd.get("A", "")), tokens(rd.get("B", ""))
        if ya != yb:
            out.append((rid, "YEARS DIFFER", f"A={sorted(ya)}  B={sorted(yb)}"))
        if ma != mb:
            only_a, only_b = sorted(ma - mb), sorted(mb - ma)
            if only_a or only_b:
                out.append((rid, "NAMES DIFFER", f"only in A={only_a}  only in B={only_b}"))
        if na != nb:
            out.append((rid, "NUMBERS DIFFER", f"A={sorted(na)}  B={sorted(nb)}"))
    return out


if __name__ == "__main__":
    if len(sys.argv) >= 5 and sys.argv[1] == "--prepare":
        # --prepare <image> <x0,y0,x1,y1> <variant> [out]
        box = tuple(float(x) for x in sys.argv[3].split(","))
        out = sys.argv[5] if len(sys.argv) > 5 else f"/tmp/tworead_{sys.argv[4]}.png"
        print(prepare(sys.argv[2], box, sys.argv[4], out))
    else:
        bad = compare()
        rows = _load()
        print(f"TWO-READ COMPARISON \u2014 {len(rows)} crops\n")
        # 4 Sep 2026: with no store on disk this printed "every crop read twice,
        # both passes agree" over an empty set, every publish, for weeks. Say
        # what is true. The reading engine (rule 26) is where second reads now
        # live; report its ledger here so the gate line means something.
        if not rows:
            print("  NOTHING has been read twice through this tool"
                  + ("" if os.path.exists(STORE) else " (record/tworead.json does not exist)"))
        elif not bad:
            print("  every crop read twice, both passes agree on years, numbers and names")
        _eng = os.path.join(ROOT, "scratch", "vision_test", "engine", "runs.json")
        if os.path.exists(_eng):
            _runs = json.load(open(_eng, encoding="utf-8"))
            _votes = {}
            for _r in _runs:
                if _r.get("controls_ok"):
                    _votes.setdefault(_r["target_id"], set()).add(_r["reader"])
            _two = sum(1 for v in _votes.values() if len(v) >= 2)
            print(f"  reading engine: {len(_votes)} targets with a passing controlled read, "
                  f"{_two} with two or more independent passing readers")
        else:
            print("  reading engine ledger not present in this workspace")
        for rid, kind, detail in bad:
            print(f"  {kind:18} {rid}")
            print(f"     {detail}")
        sys.exit(1 if any(k != "ONLY ONE READING" for _, k, _ in bad) else 0)
