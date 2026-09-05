#!/usr/bin/env python3
"""glyph.py — verify a handwritten surname against confirmed instances of it.

WHY
---
Three times on 31 Aug / 1 Sep 2026, Claude read BRUENNER off a Mechenried page
and the word was something else:

    04_0005   read Bruenner   \u2192  BRUECKNER   (a different family, same village)
    04_0017   read Bruenner   \u2192  BRENNER     (different family, different village)
    04_0035   read Bruenner   \u2192  BRUECKNERIN (the Brueckner family again)

Only 04_0031 was genuinely Bruenner. All four look alike at page scale, and OCR
cannot read cursive at all \u2014 tesseract returns noise from these pages.

But the machine does not need to READ the word. It only needs to answer a
narrower question: DOES THIS WORD LOOK MORE LIKE THE CONFIRMED BRUENNERS OR THE
CONFIRMED BRUECKNERS? The same clerks wrote both surnames many times in the same
books, so reference images exist for each.

WHAT IT DOES
------------
Takes a crop containing one surname, normalises it (greyscale, contrast, fixed
height, ink centred), and scores it against every stored reference by normalised
cross-correlation. It reports the best match per surname and the margin between
them. A narrow margin is itself the finding: it means the word CANNOT be told
apart by shape, and the reading must not be recorded as certain.

RESULT: THIS METHOD DOES NOT WORK. TESTED AND REJECTED, 1 Sep 2026.
-------------------------------------------------------------------
Scored against a reference set of five confirmed words, each test word matched
its own label 4 times out of 4 \u2014 because the test crops WERE the reference
crops. Circular, and worthless.

Run honestly, leave-one-out, with each word scored against every reference
EXCEPT itself:

    bru_1730_magdalena   truth BRUENNER   says BRUECKNER  margin +0.061  MISS
    bru_1730_father      truth BRUENNER   says BRENNER    margin +0.070  MISS
    brk_1691_margaretha  truth BRUECKNER  says BRENNER    margin +0.075  MISS
    brk_1735_anna        truth BRUECKNER  says BRENNER    margin +0.007  MISS
    bre_1716_margaretha  truth BRENNER    says BRUECKNER  margin +0.008  MISS

    0 of 5 correct.

The margins are the finding: 0.007 to 0.075 on a scale where a self-match scores
above 0.85. Every word resembles every other word about equally. These entries
span 1691 to 1735 in different hands, inks and page conditions, so cross-
correlation of the whole word is measuring parchment and pen pressure, not
letters.

THE FILE IS KEPT SO THE METHOD IS NOT REBUILT. If someone tries this again they
should know it was tried, how it was measured, and that the honest number is
zero. A version that might work would need many references PER CLERK and would
compare letter shapes rather than whole words \u2014 that is a different and much
larger piece of work, and it is not pretended here.

WHAT IT IS NOT
--------------
It is not handwriting recognition and does not claim to read the word. It
compares one image to others and reports which it resembles. A confident wrong
answer is possible if the reference set is thin \u2014 so the reference set is
stored, listed, and grows as confirmed readings accumulate.
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
REFS = os.path.join(ROOT, "record", "glyph_refs.json")
REFDIR = os.path.join(ROOT, "record", "glyphs")


def _norm(img, h=64):
    """Greyscale, autocontrast, trim to ink, scale to a fixed height."""
    from PIL import Image, ImageOps
    import numpy as np
    g = ImageOps.autocontrast(img.convert("L"))
    a = np.asarray(g, dtype=float)
    # ink is dark; find its bounding box
    mask = a < (a.mean() - 0.4 * a.std())
    if mask.any():
        ys, xs = mask.nonzero()
        g = g.crop((max(0, xs.min() - 2), max(0, ys.min() - 2),
                    min(g.width, xs.max() + 3), min(g.height, ys.max() + 3)))
    w = max(8, int(g.width * h / max(1, g.height)))
    g = g.resize((w, h), Image.LANCZOS)
    a = np.asarray(g, dtype=float)
    a = (a - a.mean()) / (a.std() + 1e-6)
    return a


def _score(a, b):
    """Normalised cross-correlation of two normalised patches, best over shift."""
    import numpy as np
    if a.shape[1] > b.shape[1]:
        a, b = b, a
    best = -1.0
    for off in range(0, b.shape[1] - a.shape[1] + 1, max(1, (b.shape[1] - a.shape[1]) // 8 or 1)):
        w = b[:, off:off + a.shape[1]]
        best = max(best, float((a * w).mean()))
    return best


def add_reference(image, box, label, ref_id, note=None):
    """Store a confirmed instance of a surname as a reference glyph."""
    from PIL import Image
    src = None
    for base in (os.path.join(os.path.dirname(ROOT), "deploy", "main"),
                 os.path.join(os.path.dirname(ROOT), "mat3"),
                 os.path.join(os.path.dirname(ROOT), "mat4"), ROOT):
        p = os.path.join(base, image) if not os.path.isabs(image) else image
        if os.path.exists(p):
            src = p
            break
    if not src:
        raise SystemExit(f"glyph.py: cannot find {image}")
    im = Image.open(src)
    w, h = im.size
    x0, y0, x1, y1 = box
    c = im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1)))
    os.makedirs(REFDIR, exist_ok=True)
    out = os.path.join(REFDIR, f"{ref_id}.png")
    c.save(out)
    rows = json.load(open(REFS, encoding="utf-8")) if os.path.exists(REFS) else []
    rows = [r for r in rows if r["ref_id"] != ref_id]
    rows.append({"ref_id": ref_id, "label": label, "source_image": image,
                 "box": list(box), "file": f"record/glyphs/{ref_id}.png", "note": note})
    json.dump(rows, open(REFS, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return out


def compare(image, box):
    """Score a crop against every stored reference. Returns ranked results."""
    from PIL import Image
    src = None
    for base in (os.path.join(os.path.dirname(ROOT), "deploy", "main"),
                 os.path.join(os.path.dirname(ROOT), "mat3"),
                 os.path.join(os.path.dirname(ROOT), "mat4"), ROOT):
        p = os.path.join(base, image) if not os.path.isabs(image) else image
        if os.path.exists(p):
            src = p
            break
    if not src:
        raise SystemExit(f"glyph.py: cannot find {image}")
    im = Image.open(src)
    w, h = im.size
    x0, y0, x1, y1 = box
    q = _norm(im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1))))
    rows = json.load(open(REFS, encoding="utf-8")) if os.path.exists(REFS) else []
    out = []
    for r in rows:
        p = os.path.join(ROOT, r["file"])
        if not os.path.exists(p):
            continue
        out.append((r["label"], r["ref_id"], _score(q, _norm(Image.open(p)))))
    out.sort(key=lambda x: -x[2])
    return out


def verdict(results):
    """Best score per label, and the margin between the top two labels."""
    best = {}
    for label, rid, s in results:
        if label not in best or s > best[label][1]:
            best[label] = (rid, s)
        
    order = sorted(best.items(), key=lambda x: -x[1][1])
    if len(order) < 2:
        return order, None
    margin = order[0][1][1] - order[1][1][1]
    return order, margin


if __name__ == "__main__":
    rows = json.load(open(REFS, encoding="utf-8")) if os.path.exists(REFS) else []
    print(f"{len(rows)} reference glyphs stored")
    for r in rows:
        print(f"  {r['label']:14} {r['ref_id']:22} {r['source_image'][:44]}")
