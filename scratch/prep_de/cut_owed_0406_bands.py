#!/usr/bin/env python3
"""prep_de 12 Sep: the owed 04_0006L/R target bands (RUNSHEET step 8).

04_0006L (p.152 household head) and 04_0006R (p.152 children columns) had
ZERO crops in the manifest - step 8 could not have run a blind read at all.
This cuts the head block, the spouse block (0006L) and the children band
(0006R) from the fresh _titan reads, same row-band standard as the 11 Sep
series (full live-page width, 2x LANCZOS, manifest-logged).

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
SCALE = 2

# (stem, frame, [regex anchors for band lines], label, purpose)
JOBS = [
    ("03168_04_0006L_titan", "matricula/03168_04_0006L.jpg",
     [r"^Caspar Endres$", r"^v\. Bergrheinfeld$", r"^Eltern$",
      r"^Jacob et Elisabetha$", r"^Copulations$", r"^am$", r"^1761$",
      r"^1772 June$"],
     "0006L head block",
     "prep_de 12 Sep: table p.152 HEAD block (0006L, the ref-152 household "
     "head 6o queued) - OWED target band for RUNSHEET step 8. CONFIRM BY EYE "
     "BEFORE USE"),
    ("03168_04_0006L_titan", "matricula/03168_04_0006L.jpg",
     [r"^Der Hausmutter$", r"^Barbara M.*ller$", r"^Sabaldus et Barbara$",
      r"^Margaretha Schneider$", r"^v\. Beckertshausen$"],
     "0006L spouse block",
     "prep_de 12 Sep: table p.152 SPOUSE block (0006L) - OWED target band "
     "for RUNSHEET step 8. CONFIRM BY EYE BEFORE USE"),
    ("03168_04_0006R_titan", "matricula/03168_04_0006R.jpg",
     [r"^Verh", r"^Geburt$", r"^Name$", r"^Margaretha$", r"^Anna Maria$",
      r"^Maria Magdalena$", r"^Maria Francisca$", r"^Johannes Georg$",
      r"^Johann Georg$", r"^Eva Catharina$"],
     "0006R children band",
     "prep_de 12 Sep: table p.152 CHILDREN columns (0006R, Kaspar's ref-152 "
     "page) - OWED target band for RUNSHEET step 8. CONFIRM BY EYE BEFORE USE"),
]


def lines(xml_path):
    root = ET.parse(xml_path).getroot()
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


def main():
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    n = 0
    cache = {}
    for stem, frame_rel, anchors, label, purpose in JOBS:
        if stem not in cache:
            cache[stem] = lines(os.path.join(SCRATCH, "tk_results",
                                             stem + ".page.xml"))
        L = cache[stem]
        idx = [i for i, l in enumerate(L)
               if any(re.search(a, l["text"]) for a in anchors)]
        if not idx:
            print("REFUSED: no anchor lines matched for %s" % label)
            return 2
        lo, hi = min(idx), max(idx)
        ys0 = L[lo]["y0"] - 40
        ys1 = L[hi]["y1"] + 40
        img = os.path.join(SCRATCH, frame_rel)
        with Image.open(img) as im:
            W, H = im.size
            ry0, ry1 = max(0, ys0), min(H, ys1)
            crop = im.crop((0, ry0, W, ry1))
            dw, dh = crop.width * SCALE, crop.height * SCALE
            crop = crop.resize((dw, dh), Image.LANCZOS)
        fn = os.path.join(CROPS, "crop_%s_%02d.jpg" % (stamp, n))
        crop.save(fn, quality=92)
        with open(MANIFEST, "a", encoding="utf-8") as f:
            f.write(json.dumps({
                "ts": datetime.datetime.now().isoformat(timespec="seconds"),
                "base_id": "matricula:" + stem.replace("_titan", ""),
                "region": [0, ry0, W, ry1 - ry0], "scale": SCALE,
                "native": [W, ry1 - ry0], "delivered": [dw, dh], "file": fn,
                "purpose": purpose + " lines=%d..%d of %s" % (
                    lo, hi, L[lo]["text"][:30])}) + "\n")
        print("CUT %-22s y%d-%d -> %s" % (label, ry0, ry1,
                                          os.path.basename(fn)))
        n += 1
    print("DONE", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
