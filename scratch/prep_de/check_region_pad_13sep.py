"""Why did the re-framed single-entry region still deliver three entries?

reading_engine's --pad defaults to max(14, 35% of the short side) and is applied
around the requested region. This measures the region ACTUALLY rendered into
t1.jpg and counts the TextLines inside it.
"""
import xml.etree.ElementTree as ET

STEM = '216_folio97_1777'
REQ = (1840, 995, 980, 285)          # what certify_steps.json asks for
SCALE = 4
INTENT = (1015, 1260)                 # y-range the region_note claims

pad = max(14, int(0.35 * min(REQ[2], REQ[3])))
px, py = REQ[0] - pad, REQ[1] - pad
pw, ph = REQ[2] + 2 * pad, REQ[3] + 2 * pad
print("requested region : x%d y%d %dx%d" % REQ)
print("pad (35%% of short side %d) : %d px each side" % (min(REQ[2], REQ[3]), pad))
print("rendered region  : x%d y%d %dx%d" % (px, py, pw, ph))
print("at scale %d      : %dx%d px  (t1.jpg is 4720x1940)" % (
    SCALE, pw * SCALE, ph * SCALE))
print("intended entry   : y%d-%d (%d px tall)" % (
    INTENT[0], INTENT[1], INTENT[1] - INTENT[0]))
print("rendered y-span  : y%d-%d (%d px tall) -- %.1fx the intended entry\n" % (
    py, py + ph, ph, ph / (INTENT[1] - INTENT[0])))

root = ET.parse('scratch/tk_results/%s.page.xml' % STEM).getroot()
ns = root.tag.split('}')[0].strip('{')
hits = []
for tl in root.iter('{%s}TextLine' % ns):
    pts = [tuple(map(int, q.split(',')))
           for q in tl.find('.//{%s}Coords' % ns).get('points').split()]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x1, y1, x2, y2 = min(xs), min(ys), max(xs), max(ys)
    if x2 < px or x1 > px + pw or y2 < py or y1 > py + ph:
        continue
    te = tl.find('.//{%s}TextEquiv/{%s}Unicode' % (ns, ns))
    txt = ((te.text or '') if te is not None else '').strip()
    frac = (min(y2, py + ph) - max(y1, py)) / max(1, y2 - y1)
    hits.append((y1, frac, txt))
hits.sort()
print("TextLines inside the RENDERED region: %d   (readers reported 13)" % len(hits))
for y1, frac, txt in hits:
    mark = 'INTENDED' if INTENT[0] <= y1 <= INTENT[1] else '  extra '
    print("  %s y%4d  %3.0f%% in  | %s" % (mark, y1, frac * 100, txt[:52]))

inside = [h for h in hits if INTENT[0] <= h[0] <= INTENT[1]]
print("\nlines belonging to the intended entry : %d" % len(inside))
print("lines the padding dragged in          : %d" % (len(hits) - len(inside)))
