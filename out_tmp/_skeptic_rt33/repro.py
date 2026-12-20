"""Independent reproduction of the claimed sheet-remainder clearance search."""
import json, sys, cv2, numpy as np
from PIL import Image

SRC = "scratch/rt33_cap_a.jpg"
PEN, ANY, REACH = 110, 175, 70
BAND = (470, 2080, 1660, 2610)

full = Image.open(SRC).convert("L")
g = np.asarray(full)
pen = g < PEN
any_ink = g < ANY
H, W = g.shape
print("sheet", W, "x", H)

def clearance(own, x1, y1, x2, y2):
    foreign = any_ink & ~own
    out = {}
    d = REACH
    for k in range(1, REACH+1):
        if y1-k < 0: break
        if foreign[y1-k, x1:x2].any(): d = k-1; break
    out["top"] = d
    d = REACH
    for k in range(1, REACH+1):
        if y2+k >= H: break
        if foreign[y2+k, x1:x2].any(): d = k-1; break
    out["bottom"] = d
    d = REACH
    for k in range(1, REACH+1):
        if x1-k < 0: break
        if foreign[y1:y2, x1-k].any(): d = k-1; break
    out["left"] = d
    d = REACH
    for k in range(1, REACH+1):
        if x2+k >= W: break
        if foreign[y1:y2, x2+k].any(): d = k-1; break
    out["right"] = d
    return out

ZONES = [("right", 1700, 0, 3980, 3260), ("bottom", 0, 2830, 3980, 3260)]
recs = []
for zname, zx1, zy1, zx2, zy2 in ZONES:
    sub = pen[zy1:zy2, zx1:zx2].astype(np.uint8)
    d = cv2.dilate(sub, np.ones((5,21), np.uint8), iterations=1)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(d, connectivity=8)
    for i in range(1, n):
        x, y, w, h, area = stats[i]
        if not (120 <= w <= 620 and 38 <= h <= 170): continue
        own_sub = (lab == i) & (sub > 0)
        ys, xs = np.nonzero(own_sub)
        if len(xs) < 300: continue
        ax1, ax2 = zx1+int(xs.min()), zx1+int(xs.max())+1
        ay1, ay2 = zy1+int(ys.min()), zy1+int(ys.max())+1
        if not (ax2 < BAND[0] or ax1 > BAND[2] or ay2 < BAND[1] or ay1 > BAND[3]):
            continue
        own_full = np.zeros_like(pen)
        own_full[zy1:zy2, zx1:zx2] = own_sub
        cl = clearance(own_full, ax1, ay1, ax2, ay2)
        recs.append(dict(zone=zname, box=[ax1,ay1,ax2,ay2],
                         ink_px=int(own_sub.sum()), clearance=cl,
                         min_clear=min(cl.values())))
recs.sort(key=lambda r: -r["min_clear"])
print("TOTAL candidates:", len(recs))
print("non-zero min_clear:", sum(1 for r in recs if r["min_clear"] > 0))
for r in recs[:12]:
    b = r["box"]
    print(f"  ({b[0]:4d},{b[1]:4d},{b[2]:4d},{b[3]:4d}) zone={r['zone']:7s} minclr={r['min_clear']:3d} {r['clearance']}")
json.dump(recs, open("out_tmp/_skeptic_rt33/repro_hits.json","w"), indent=1)

CLAIMED = [(1725,418,2130,464,39),(2382,547,2615,587,31),(1772,1546,1935,1581,25),(2735,1230,2924,1267,6)]
print("\n--- claimed boxes vs reproduction (tolerance +/-6 px on each corner) ---")
for cx1,cy1,cx2,cy2,cm in CLAIMED:
    hit = [r for r in recs if all(abs(a-b)<=6 for a,b in zip(r["box"],[cx1,cy1,cx2,cy2]))]
    if hit:
        print(f"  ({cx1},{cy1},{cx2},{cy2}) claimed minclr {cm} -> FOUND minclr {hit[0]['min_clear']}")
    else:
        near = sorted(recs, key=lambda r: abs(r["box"][0]-cx1)+abs(r["box"][1]-cy1))[:2]
        print(f"  ({cx1},{cy1},{cx2},{cy2}) claimed minclr {cm} -> NOT REPRODUCED; nearest {[ (r['box'],r['min_clear']) for r in near]}")
