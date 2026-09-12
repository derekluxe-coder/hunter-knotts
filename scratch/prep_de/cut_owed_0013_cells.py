#!/usr/bin/env python3
"""prep_de 12 Sep: the TWO OWED 0013 cell re-cuts (RUNSHEET step 5).

6l named an '021447' series (0013 'Heinisch Elisabetha' + Heinrich-Andreas
household cells) that is NOT on disk and has NO manifest entries (checked:
0 grep hits) - it was never actually cut. This re-cuts those two cells from
the Sep-2 full-frame read (tk_results/03168_01_0013.page.xml), mirroring the
crop_20260911_015932 row-band convention (full frame width, 2x LANCZOS).

Run only AFTER make_control batches finish (single writer on manifest.jsonl).
"""
import datetime
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
from PIL import Image

SCRATCH = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CROPS = os.path.join(SCRATCH, "mcp_crops")
MANIFEST = os.path.join(CROPS, "manifest.jsonl")
XML = os.path.join(SCRATCH, "tk_results", "03168_01_0013.page.xml")
FRAME = os.path.join(SCRATCH, "matricula", "03168_01_0013.jpg")
SCALE = 2


def lines():
    root = ET.parse(XML).getroot()
    out = []
    for tl in root.iter():
        if not tl.tag.endswith("TextLine"):
            continue
        text = ""
        coords = ""
        for u in tl.iter():
            if u.tag.endswith("Unicode") and u.text:
                text = u.text.strip()
                break
        for c in tl.iter():
            if c.tag.endswith("Coords"):
                coords = c.attrib.get("points", "")
                break
        if not (text and coords):
            continue
        pts = [tuple(int(v) for v in p.split(",")) for p in coords.split()]
        out.append({"text": text,
                    "x0": min(x for x, y in pts), "x1": max(x for x, y in pts),
                    "y0": min(y for x, y in pts), "y1": max(y for x, y in pts)})
    return out


def log(rec):
    with open(MANIFEST, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def main():
    L = lines()
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")

    # -- cell 1: the Heinisch Elisabetha row (refs 21.10.78... in one line)
    hein = [i for i, l in enumerate(L) if re.search(r"heinisch", l["text"], re.I)]
    if not hein:
        print("REFUSED: no Heinisch line found"); return 2
    print("Heinisch line candidates:", [(i, L[i]["text"][:60]) for i in hein])

    # -- cell 2: the Heinrich Andreas household block (head + parents + refs)
    hr = [i for i, l in enumerate(L) if re.search(r"heinrich", l["text"], re.I)]
    if not hr:
        print("REFUSED: no Heinrich line found"); return 2
    print("Heinrich line candidates:", [(i, L[i]["text"][:60]) for i in hr])

    with Image.open(FRAME) as im:
        W, H = im.size

        def band(idx, ypad_before, ypad_after, label, purpose):
            ys0 = min(L[i]["y0"] for i in idx) - ypad_before
            ys1 = max(L[i]["y1"] for i in idx) + ypad_after
            rx0, rx1 = 0, W
            ry0, ry1 = max(0, ys0), min(H, ys1)
            crop = im.crop((rx0, ry0, rx1, ry1))
            dw, dh = crop.width * SCALE, crop.height * SCALE
            crop = crop.resize((dw, dh), Image.LANCZOS)
            fn = os.path.join(CROPS, "crop_%s_%02d.jpg" % (stamp, band.n))
            crop.save(fn, quality=92)
            log({"ts": datetime.datetime.now().isoformat(timespec="seconds"),
                 "base_id": "matricula:03168_01_0013",
                 "region": [rx0, ry0, rx1 - rx0, ry1 - ry0], "scale": SCALE,
                 "native": [rx1 - rx0, ry1 - ry0], "delivered": [dw, dh],
                 "file": fn, "purpose": purpose})
            print("CUT %-28s y%d-%d -> %s" % (
                label, ry0, ry1, os.path.basename(fn)))
            band.n += 1

        band.n = 0
        # cell 1: the Heinisch row alone (+ one line of context above/below)
        i = hein[0]
        band([i], 55, 55, "Heinisch Elisabetha row",
             "prep_de 12 Sep: family-book index H row (0013), Sep-2 read "
             "line=%r - OWED RE-CUT of 6l '021447_00' (never on disk under "
             "that name); Heinisch/Heinlein question. CONFIRM BY EYE BEFORE "
             "USE" % L[i]["text"][:60])
        # cell 2: Heinrich Andreas household block: head line + next 3 lines
        j = hr[0]
        grp = list(range(j, min(len(L), j + 4)))
        band(grp, 45, 45, "Heinrich Andreas household block",
             "prep_de 12 Sep: family-book index household block (0013), "
             "Sep-2 read lines=%s - OWED RE-CUT of 6l '021447_01' (never on "
             "disk under that name); He- exemplar household. CONFIRM BY EYE "
             "BEFORE USE" % " | ".join(L[k]["text"][:22] for k in grp))
    print("DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
