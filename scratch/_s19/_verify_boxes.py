import os, re
from xml.etree import ElementTree as ET
ROOT = r"C:\users\derek\hunter-knotts"
TK = os.path.join(ROOT, "scratch", "tk_results")

want = {
    "216_folio97_1777": ["tr_4_tl_23", "tr_4_tl_24"],
    "225_folio43_1779": ["tr_2_tl_15", "tr_2_tl_16"],
}
for stem, ids in want.items():
    xp = os.path.join(TK, stem + ".page.xml")
    print("==", stem, "xml exists:", os.path.exists(xp))
    if not os.path.exists(xp):
        continue
    root = ET.parse(xp).getroot()
    found = {}
    for el in root.iter():
        if not el.tag.endswith("TextLine"):
            continue
        lid = el.get("id")
        if lid not in ids:
            continue
        pts = None
        txt = ""
        for c in el.iter():
            if c.tag.endswith("Coords") and pts is None:
                pts = c.get("points")
            if c.tag.endswith("Unicode") and not txt:
                txt = (c.text or "")
        xs, ys = [], []
        for p in (pts or "").split():
            a, b = p.split(",")
            xs.append(int(a)); ys.append(int(b))
        if xs:
            bx = (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))
        else:
            bx = None
        found[lid] = (bx, txt)
    for lid in ids:
        if lid in found:
            bx, txt = found[lid]
            print(f"   {lid}: box(x,y,w,h)={bx}  text={txt!r}")
        else:
            print(f"   {lid}: *** NOT PRESENT IN XML ***")
