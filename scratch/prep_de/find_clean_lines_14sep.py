#!/usr/bin/env python
"""Rank TextLines on the step-1 frame by how ISOLATED they are, so a control
card can be cut with full ascender/descender headroom instead of a tight
x-height strip.

Why: every 194702_* ink-segmented card is ~50-70 px tall on a page where the
one control that both families read correctly (Ibidem, 175857_01) is 197 px
tall.  A cursive Latin token stripped to its x-height is a minim run; its
identity is then recoverable only from the transcript, which is exactly what a
control must NOT depend on.

Excludes anything overlapping the step-1 target band, per 22.14(8).
Writes nothing outside scratch/prep_de/.
"""
import xml.etree.ElementTree as ET

XML = "scratch/tk_results/216_folio97_1777.page.xml"
TARGET = [1840, 1015, 980, 245]          # step 1 band, x y w h
TX0, TY0, TX1, TY1 = TARGET[0], TARGET[1], TARGET[0] + TARGET[2], TARGET[1] + TARGET[3]


def bbox(el):
    coords = next((c for c in el if c.tag.endswith("Coords")), None)
    if coords is None:
        return None
    pts = [tuple(int(v) for v in pt.split(",")) for pt in coords.get("points", "").split()]
    if not pts:
        return None
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


root = ET.parse(XML).getroot()
lines = []
for tl in root.iter():
    if not tl.tag.endswith("TextLine"):
        continue
    b = bbox(tl)
    if b is None:
        continue
    txt = ""
    for te in tl.iter():
        if te.tag.endswith("Unicode") and te.text:
            txt = te.text
    lines.append({"box": b, "text": txt, "id": tl.get("id")})

print(f"{len(lines)} TextLines on the frame")

inside = [l for l in lines if l["box"][2] >= TX0 and l["box"][0] <= TX1
          and l["box"][3] >= TY0 and l["box"][1] <= TY1]
print(f"{len(inside)} overlap the step-1 target band {TARGET} -- excluded (22.14(8))")

cands = [l for l in lines if l not in inside]

# vertical clearance: nearest line that shares this line's columns
for l in cands:
    x0, y0, x1, y1 = l["box"]
    above = below = 10_000
    for o in lines:
        if o is l:
            continue
        ox0, oy0, ox1, oy1 = o["box"]
        if ox1 < x0 or ox0 > x1:          # no shared columns
            continue
        if oy1 <= y0:
            above = min(above, y0 - oy1)
        elif oy0 >= y1:
            below = min(below, oy0 - y1)
        else:
            above = below = -1            # vertically INTERLEAVED -- unusable
    l["above"], l["below"] = above, below
    l["clear"] = min(above, below)
    l["h"] = y1 - y0

good = [l for l in cands if l["clear"] >= 0]
good.sort(key=lambda l: (-l["clear"], -l["h"]))

print(f"\n{len(good)} of {len(cands)} candidate lines are NOT vertically interleaved.")
print("Top isolated lines (clearance = px to nearest line sharing its columns):\n")
print(f"{'clear':>6} {'h':>5} {'box':>28}  text")
for l in good[:25]:
    x0, y0, x1, y1 = l["box"]
    print(f"{l['clear']:6d} {l['h']:5d}  [{x0:5d},{y0:5d},{x1 - x0:5d},{y1 - y0:4d}]  {l['text'][:64]!r}")

interleaved = [l for l in cands if l["clear"] < 0]
print(f"\n{len(interleaved)} candidate lines are INTERLEAVED with a neighbour "
      f"(cannot be box-cut at any headroom; 22.12-era root cause).")
